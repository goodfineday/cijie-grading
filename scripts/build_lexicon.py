"""从原创候选词构建 CGF-1.4 轻量分级词库（可复现）。

用法：
    PYTHONPATH=src python scripts/build_lexicon.py \
        --src-dir data/lexicon_src \
        --out data/cijie_lexicon.tsv \
        --summary reports/lexicon_v1/summary.json \
        --samples 300

依赖（仅构建时需要）：
    data/own_corpus/own_frequency_profile.tsv （默认 F 维度 zipf：本项目自建公版+原创语料词频，默认即启用，不调用 wordfreq）
    eng-to-ipa       （基于 CMUdict 生成 IPA 标注）
    misaki==0.7.4    （可选：Apache-2.0 英语发音词典，为 CMUdict 未收录词提供 IPA 参考）
    未命中词典的词由 cijie.g2p 的原创拼写变体、词缀组合与手写规则补齐，不再依赖 eSpeak。
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
import warnings
from collections import Counter
from pathlib import Path

from cijie import __algorithm_version__
from cijie.autolabel import auto_annotate
from cijie.grade_alignment import enrich_rows as enrich_grade_rows
from cijie.entry_structure import structure_summary
from cijie.metadata_v122 import metadata_summary
from cijie.grade_alignment import grade_summary
from cijie.provenance import CONTENT_LICENSE
from cijie.semantics_extra import CURATED_WORDS
from cijie.manual_ipa import MANUAL_IPA
from cijie.ipa import batch_cmu_pronunciations, choose_cmu_pronunciation, cmu_line_to_ipa, normalize_ipa_style
from cijie.scoring import analyze, estimate_uncertainty
from cijie.senses_phrases import content_seed_summary
from cijie.themes import theme_counts

# 极少数 CMU 词典返回了逐字母读法/展开读法，按常用词典读法人工校正。
MANUAL_IPA_OVERRIDES = {
    "cod": "kɑd",
    "tv": "ˌtiˈvi",
}

COLUMNS = [
    "word",
    "ipa",
    "ipa_source",
    "pos",
    "register",
    "concreteness",
    "opacity",
    "zipf",
    "zipf_source",
    "frequency_evidence",
    "zipf_confidence",
    "stage_code",
    "stage_name_zh",
    "stage_name_en",
    "cji",
    "cji_low",
    "cji_high",
    "stage_probability",
    "probability_model",
    "confidence",
    "evidence_ratio",
    "auto_annotated",
    "profile",
    "source",
    "review_status",
    "gai",
    "gai_ease",
    "gai_missing",
    "gai_margin",
    "grade_band",
    "grade_band_zh",
    "grade_band_en",
    "grade_span",
    "grade_rank",
    "l2_zh_load",
    "theme",
    "content_flag",
    "lemma_id",
    "syllable_count",
    "phoneme_count",
    "level",
    "level_label_zh",
    "level_label_en",
    "lemma",
    "pos_secondary",
    "child_eligible",
    "child_tier",
    "child_score",
    "child_reasons",
    "entry_type",
    "word_family_id",
    "family_method",
    "family_size",
    "register_est",
    "register_method",
    "register_conf",
    "themes",
    "theme_method",
    "opacity_est",
    "opacity_method",
]


def load_candidates(src_dir: Path) -> tuple[list[str], int]:
    seen = set()
    words: list[str] = []
    duplicates = 0
    invalid = 0
    for path in sorted(src_dir.glob("*.txt")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip().lower()
            if not line or line.startswith("#"):
                continue
            if not re.fullmatch(r"[a-z]+", line) or len(line) > 18:
                invalid += 1
                continue
            if line in seen:
                duplicates += 1
                continue
            seen.add(line)
            words.append(line)
    words.sort()
    return words, duplicates


def _load_zipf_map(path: Path | None) -> dict[str, tuple[float, str]]:
    if path is None:
        return {}
    out: dict[str, tuple[float, str]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        sample = fh.read(2048)
        fh.seek(0)
        delim = "\t" if "\t" in sample.splitlines()[0] else ","
        for row in csv.DictReader(fh, delimiter=delim):
            w = str(row.get("word", "")).strip().lower()
            z = row.get("zipf", "")
            src = str(row.get("source", "") or "own_profile").strip() or "own_profile"
            if w and str(z).strip() != "":
                out[w] = (float(z), src)
    return out


def _zipf_entry(value) -> tuple[float, str]:
    """兼容 dict[str, float] 与 dict[str, (zipf, source)] 两种输入。"""
    if isinstance(value, tuple) and len(value) == 2:
        return float(value[0]), str(value[1])
    return float(value), "own_profile"


def build_lexicon(
    words: list[str],
    *,
    samples: int,
    seed: int,
    zipf_map: dict[str, float] | dict[str, tuple[float, str]] | None = None,
    zipf_fallback: float = 1.0,
    zipf_source_label: str = "",
) -> tuple[list[dict[str, str]], dict]:
    zipf_map = zipf_map or {}
    if not zipf_map:
        # v1.30 起默认构建只用自有词频画像；不再导入或回退到 wordfreq。
        raise RuntimeError(
            "构建词库必须提供自有词频表（默认 data/own_corpus/own_frequency_profile.tsv）；"
            "本版本已移除 wordfreq 回退路径。"
        )

    # 映射未覆盖的词使用保守回退值（默认 1.0），保证构建物不含第三方派生数值。
    def zipf_frequency(_w: str, _lang: str = "en") -> float:
        return float(zipf_fallback)
    try:
        import eng_to_ipa
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("构建 IPA 列需要 eng-to-ipa") from exc
    warnings.filterwarnings("ignore")

    # 第一遍：先建立 CMUdict/eng-to-ipa 的可信 IPA 表。
    # 对 CMUdict 未收录的词，优先使用 Misaki（Apache-2.0）英语词典及本项目
# 词素组合规则生成 IPA（misaki_lexicon_ipa / cijie_morph_ipa / cijie_rule_ipa）；
# 不再使用 eSpeak NG。若仍不可用，再回退到保守词缀合成。
    # v1.59：直接读取 CMUdict ARPAbet 并按标准美式 IPA 映射（AH→ʌ/ə、ER→ɜr/ər、补主重音），
    # 多读音词采用首个 citation 变体，修正旧版 eng_to_ipa 把重读 AH/ER 压成 ə 及取末尾变体的问题。
    cmu_rows = batch_cmu_pronunciations(words)
    cmu_ipa: dict[str, str] = {}
    for word, lines in zip(words, cmu_rows):
        line = choose_cmu_pronunciation(lines or [])
        if line:
            converted = cmu_line_to_ipa(line)
            if converted and " " not in converted and "*" not in converted:
                cmu_ipa[word] = converted

    # 英式拼写 -> 美式拼写归一化（仅在归一词确实存在于 CMU 表时采用），
    # 用于恢复 authorise/calibre/flavour 等词的 CMU 音标。
    def spelling_variants(word: str) -> list[str]:
        out: list[str] = []

        def add(candidate: str) -> None:
            if candidate != word and candidate in cmu_ipa:
                out.append(candidate)

        for a, b in (
            ("isations", "izations"),
            ("isation", "ization"),
            ("isers", "izers"),
            ("iser", "izer"),
            ("ised", "ized"),
            ("ises", "izes"),
            ("ising", "izing"),
            ("ise", "ize"),
            ("ysed", "yzed"),
            ("ysing", "yzing"),
            ("yse", "yze"),
        ):
            if word.endswith(a):
                add(word[: -len(a)] + b)
        if "our" in word:
            add(word.replace("our", "or"))
        if word.endswith("re"):
            add(word[:-2] + "er")
        if "ae" in word:
            add(word.replace("ae", "e"))
        if "oe" in word:
            add(word.replace("oe", "e"))
        if word.endswith("ogue"):
            add(word[:-4] + "og")
        if word.endswith("mme"):
            add(word[:-1])
        for a, b in (
            ("defence", "defense"),
            ("offence", "offense"),
            ("pretence", "pretense"),
        ):
            add(word.replace(a, b))
        return list(dict.fromkeys(out))

    cmu_variant: dict[str, tuple[str, str]] = {}
    for word in words:
        if word in cmu_ipa:
            continue
        for variant in spelling_variants(word):
            cmu_variant[word] = (variant, cmu_ipa[variant])
            break

    from cijie.g2p import generate_ipa, load_ipa_lexicon

    g2p_lexicon = load_ipa_lexicon()

    IPA_ALLOWED_RE = re.compile(r"[a-zʤʧəɪɛæʌʊɑɔˈˌŋθðʃʒɜ]+")

    affix_rules: list[tuple[str, str]] = [
        ("ability", "əˈbɪləti"),
        ("ibility", "əˈbɪləti"),
        ("ization", "aɪˈzeɪʃən"),
        ("isation", "aɪˈzeɪʃən"),
        ("ment", "mənt"),
        ("ness", "nəs"),
        ("less", "ləs"),
        ("able", "əbəl"),
        ("ible", "əbəl"),
        ("ship", "ʃɪp"),
        ("hood", "hʊd"),
        ("ward", "wərd"),
        ("wise", "waɪz"),
        ("like", "laɪk"),
        ("proof", "pruːf"),
        ("ful", "fəl"),
        ("ism", "ɪzəm"),
        ("ist", "ɪst"),
        ("dom", "dəm"),
        ("ly", "li"),
        ("er", "ər"),
        ("or", "ər"),
    ]

    def compose_ipa(word: str) -> str:
        for suffix, suffix_ipa in affix_rules:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                base = word[: -len(suffix)]
                if base in cmu_ipa:
                    return cmu_ipa[base] + suffix_ipa
        return ""

    rows: list[dict[str, str]] = []
    stage_counts: Counter = Counter()
    confidence_counts: Counter = Counter()
    ipa_available = 0
    ipa_variant = 0
    ipa_misaki = 0
    ipa_composed = 0
    pos_available = 0
    register_available = 0
    concreteness_available = 0
    opacity_available = 0
    cji_values: list[float] = []
    evidence_values: list[float] = []

    for word in words:
        if word in zipf_map:
            zipf, raw_src = _zipf_entry(zipf_map[word])
            norm_src = {
                "own_pd": "own_profile",
                "own_corpus": "own_profile",
                "own_profile": "own_profile",
                "own_modern_supplement": "own_modern_supplement",
                "own_morph_backoff": "own_morph_backoff",
            }.get(raw_src, raw_src)
            zipf_source = norm_src
            if norm_src == "own_modern_supplement":
                frequency_evidence = "supplemental_corpus"
                zipf_confidence = "medium"
            elif norm_src == "own_morph_backoff":
                frequency_evidence = "morphological_backoff"
                zipf_confidence = "low"
            else:
                frequency_evidence = "corpus_measured"
                zipf_confidence = "high"
        else:
            zipf = float(zipf_fallback)
            zipf_source = f"fallback_{float(zipf_fallback):g}"
            frequency_evidence = "missing"
            zipf_confidence = "none"
        ipa_source = ""
        if word in MANUAL_IPA_OVERRIDES:
            ipa = MANUAL_IPA_OVERRIDES[word]
            ipa_source = "cijie_manual_ipa"
        elif word in cmu_ipa:
            ipa = cmu_ipa[word]
            ipa_source = "cmudict_ipa"
        elif word in cmu_variant:
            ipa = cmu_variant[word][1]
            ipa_source = "cmudict_spelling_variant"
        elif word in MANUAL_IPA:
            ipa = normalize_ipa_style(MANUAL_IPA[word])
            ipa_source = "cijie_manual_ipa"
        else:
            ipa, ipa_source = generate_ipa(word, g2p_lexicon)
            ipa = normalize_ipa_style(ipa)
            if not ipa:
                ipa = normalize_ipa_style(compose_ipa(word))
                ipa_source = "affix_composed_approx" if ipa else ""
        if ipa:
            ipa_available += 1
        if ipa_source == "cmudict_spelling_variant":
            ipa_variant += 1
        if ipa_source in {
            "misaki_lexicon_ipa",
            "cijie_morph_ipa",
            "cijie_rule_ipa",
            "cijie_manual_ipa",
        }:
            ipa_misaki += 1
        if ipa_source == "affix_composed_approx":
            ipa_composed += 1
        auto = auto_annotate(word, zipf)
        pos = auto.pos or ""
        register = auto.register or ""
        concreteness = "" if auto.concreteness is None else f"{float(auto.concreteness):g}"
        opacity = "" if auto.opacity is None else f"{float(auto.opacity):g}"
        if pos:
            pos_available += 1
        if register:
            register_available += 1
        if concreteness:
            concreteness_available += 1
        if opacity:
            opacity_available += 1

        res = analyze(word, ipa=ipa or None, zipf=zipf, auto_annotate=True)
        unc = estimate_uncertainty(
            res,
            n_samples=samples,
            seed=seed,
            calibrate_probabilities=True,
        )
        stage = res["stage"]
        p_detail = res.get("dimensions", {}).get("P", {}).get("detail", {})
        syllable_count = p_detail.get("syllables")
        phoneme_count = p_detail.get("phoneme_count")
        stage_counts[stage["code"]] += 1
        confidence_counts[res["confidence"]] += 1
        cji_values.append(float(res["cji"]))
        evidence_values.append(float(res["evidence_ratio"]))
        rows.append(
            {
                "word": word,
                "ipa": ipa,
                "ipa_source": ipa_source,
                "pos": pos,
                "register": register,
                "concreteness": concreteness,
                "opacity": opacity,
                "zipf": f"{zipf:.2f}",
                "zipf_source": zipf_source,
                "frequency_evidence": frequency_evidence,
                "zipf_confidence": zipf_confidence,
                "stage_code": stage["code"],
                "stage_name_zh": stage["name_zh"],
                "stage_name_en": stage["name_en"],
                "cji": f"{res['cji']:.1f}",
                "cji_low": f"{unc['low']:.1f}",
                "cji_high": f"{unc['high']:.1f}",
                "stage_probability": ",".join(
                    f"{k}:{v:.4f}" for k, v in unc["stage_probability"].items()
                ),
                "probability_model": unc["probability_model"],
                "confidence": res["confidence"],
                "evidence_ratio": f"{res['evidence_ratio']:.4f}",
                "auto_annotated": ",".join(
                    k for k, v in res.get("auto_annotated", {}).items() if v
                ),
                "profile": res["profile"],
                "source": "original_curated_v1",
                "review_status": (
                    "curated_overrides_unreviewed"
                    if word in CURATED_WORDS
                    else "auto_assisted_unreviewed"
                ),
                "syllable_count": "" if syllable_count is None else str(syllable_count),
                "phoneme_count": "" if phoneme_count is None else str(phoneme_count),
            }
        )

    n = len(rows)
    rows = enrich_grade_rows(rows)
    g_summary = grade_summary(rows)
    l2_values = [float(r["l2_zh_load"]) for r in rows if r.get("l2_zh_load") not in ("", None)]
    summary = {
        "algorithm_version": __algorithm_version__,
        "n_words": n,
        "samples": samples,
        "seed": seed,
        "ipa_coverage": round(ipa_available / n, 4) if n else 0.0,
        "syllable_count_mean": round(
            sum(int(r["syllable_count"]) for r in rows if r["syllable_count"] != "") / n, 2
        ) if n else None,
        "phoneme_count_mean": round(
            sum(int(r["phoneme_count"]) for r in rows if r["phoneme_count"] != "") / n, 2
        ) if n else None,
        "ipa_cmudict_count": sum(1 for r in rows if r["ipa_source"] == "cmudict_ipa"),
        "ipa_cmudict_spelling_variant_count": ipa_variant,
        "ipa_misaki_count": sum(1 for r in rows if r["ipa_source"] == "misaki_lexicon_ipa"),
        "ipa_cijie_morph_count": sum(1 for r in rows if r["ipa_source"] == "cijie_morph_ipa"),
        "ipa_cijie_rule_count": sum(1 for r in rows if r["ipa_source"] == "cijie_rule_ipa"),
        "ipa_affix_composed_count": ipa_composed,
        "pos_coverage": round(pos_available / n, 4) if n else 0.0,
        "register_coverage": round(register_available / n, 4) if n else 0.0,
        "concreteness_coverage": round(concreteness_available / n, 4) if n else 0.0,
        "opacity_coverage": round(opacity_available / n, 4) if n else 0.0,
        "curated_override_words": sum(1 for w in words if w in CURATED_WORDS),
        "stage_counts": {k: stage_counts[k] for k in sorted(stage_counts)},
        "confidence_counts": dict(confidence_counts),
        "cji_mean": round(sum(cji_values) / n, 2) if n else None,
        "cji_min": round(min(cji_values), 1) if cji_values else None,
        "cji_max": round(max(cji_values), 1) if cji_values else None,
        "evidence_ratio_mean": round(sum(evidence_values) / n, 4) if n else None,
        "word_selection": "original curated candidate lists (data/lexicon_src), not from textbooks/dictionaries/commercial word lists",
        "ipa_notice": "IPA from CMU Pronouncing Dictionary via eng-to-ipa (BSD-style; acknowledge Carnegie Mellon University) where available; British-to-American spelling variants recovered from CMU are marked cmudict_spelling_variant; remaining words use Misaki English lexicon (Apache-2.0, build-time only) marked misaki_lexicon_ipa, with project-owned spelling-variant/compound rules (cijie_morph_ipa) and a small hand-written fallback table (cijie_rule_ipa); no eSpeak dependency. See docs/LEXICON.md",
        "annotation": "cijie autolabel heuristics (pos/register/concreteness) + own frequency profile (public-domain texts + original corpus, self-computed; no wordfreq); 312 advanced words carry curated semantic overrides (concreteness/opacity) and curated POS/register, marked curated_overrides_unreviewed",
        "zipf_source": (
            zipf_source_label
            or "own_frequency_profile (Project Gutenberg public-domain texts, children-weighted, + CiJie original corpus; self-computed; texts not redistributed)"
        ),
        "zipf_fallback": (float(zipf_fallback) if zipf_map else None),
        "zipf_map_covered": (sum(1 for w in words if w in zipf_map) if zipf_map else None),
        "zipf_source_counts": {
            k: sum(1 for r in rows if r["zipf_source"] == k)
            for k in sorted({str(r["zipf_source"]) for r in rows})
        },
        "frequency_evidence_counts": {
            k: sum(1 for r in rows if r["frequency_evidence"] == k)
            for k in ("corpus_measured", "supplemental_corpus", "morphological_backoff", "missing")
        },
        "zipf_confidence_counts": {
            k: sum(1 for r in rows if r["zipf_confidence"] == k)
            for k in ("high", "medium", "low", "none")
        },
        "grade_framework": g_summary["framework"],
        "grade_counts": g_summary["grade_counts"],
        "cumulative_grade_counts": g_summary["cumulative_counts"],
        "level_counts": g_summary.get("level_counts"),
        "level_cuts": g_summary.get("level_cuts"),
        "school_presets": g_summary.get("school_presets"),
        "child_pool_eligible": sum(1 for r in rows if str(r.get("child_eligible")) == "1"),
        "child_bands_eligible": sum(1 for r in rows if str(r.get("child_eligible")) == "1" and str(r.get("child_tier")) in {"0", "1", "2"}),
        "pos_secondary_filled": sum(1 for r in rows if str(r.get("pos_secondary", "")).strip()),
        "lemma_linked": sum(1 for r in rows if str(r.get("lemma", "")) and str(r.get("lemma")) != str(r.get("word"))),
        "entry_structure": structure_summary(rows),
        "metadata_v122": metadata_summary(rows),
        "gai_mean": g_summary["gai_mean"],
        "gai_min": g_summary["gai_min"],
        "gai_max": g_summary["gai_max"],
        "l2_zh_load_mean": round(sum(l2_values) / len(l2_values), 2) if l2_values else None,
        "theme_counts": theme_counts([r["word"] for r in rows]),
        "content_flags": g_summary.get("content_flags"),
        "core_content": content_seed_summary(rows),
        "grade_quota_note": "G1–G7 为原创学段适配带（G1/G2 儿童池 + L1–L7 绝对 GAI 层 + 内容敏感最低学段地板），不是任何官方课标或教材的官方对应；可用 school-presets 导出累计上限。",
        "data_license": f"{CONTENT_LICENSE} (original word list, annotations, templates; commercial use permitted with attribution; third-party components remain under their own terms)",
    }
    return rows, summary


def main() -> int:
    ap = argparse.ArgumentParser(description="构建 CGF 轻量分级词库")
    ap.add_argument("--src-dir", default="data/lexicon_src")
    ap.add_argument("--out", default="data/cijie_lexicon.tsv")
    ap.add_argument("--summary", default="reports/lexicon_v1/summary.json")
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--zipf-map",
        default="data/own_corpus/own_frequency_profile.tsv",
        help="自有语料词频表 CSV/TSV（列：word,zipf）；默认即用本项目自有词频画像，构建不依赖 wordfreq",
    )
    ap.add_argument("--zipf-fallback", type=float, default=1.0, help="--zipf-map 未覆盖词的保守回退 zipf（默认 1.0）")
    ap.add_argument(
        "--zipf-source-label",
        default="CiJie-Original-Frequency-1.4 (Project Gutenberg public-domain texts, children-weighted + 65 original texts; self-computed; no third-party frequency data)",
        help="写入 summary 的 zipf 来源说明",
    )
    args = ap.parse_args()

    words, duplicates = load_candidates(Path(args.src_dir))
    zmap = _load_zipf_map(Path(args.zipf_map)) if args.zipf_map else {}
    rows, summary = build_lexicon(words, samples=args.samples, seed=args.seed, zipf_map=zmap, zipf_fallback=args.zipf_fallback, zipf_source_label=args.zipf_source_label)
    summary["duplicates_removed"] = duplicates
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    # 同步随包副本，避免根目录与 src/cijie/data 的字节漂移。
    try:
        pkg_copy = Path(__file__).resolve().parents[1] / "src" / "cijie" / "data" / "cijie_lexicon.tsv"
        if pkg_copy.parent.exists() and pkg_copy.resolve() != out_path.resolve():
            pkg_copy.write_bytes(out_path.read_bytes())
    except OSError:
        pass
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已生成 {len(rows)} 词 → {out_path}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())