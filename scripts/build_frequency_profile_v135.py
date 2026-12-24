"""构建 v1.32 自有词频画像（CiJie-Original-Frequency-1.1）。

输入（全部自有/公版统计结果，不含任何第三方词频表）：
- data/own_corpus/own_pd_zipf_v129.tsv：公版文本 + 早期原创语料的自有计数；
- data/own_corpus/manifest.tsv 中 source_type=original_modern_supplement 的原创现代语料；
- data/cijie_lexicon.tsv：仅用于确定覆盖缺口与形态回退候选，不引入外部数值。

输出：
- data/own_corpus/own_frequency_profile.tsv（word,zipf,source）
  source ∈ {own_profile, own_modern_supplement, own_morph_backoff}
- reports/v1.18/own_frequency_v132.json

说明：
- own_profile：公版 + 早期原创语料实测；
- own_modern_supplement：仅在本项目原创现代语料中出现，置信度 medium；
- own_morph_backoff：词表缺口词的弱先验（由自有词基词频减派生惩罚），置信度 low，
  只作为“无实测证据时的保守占位”，不应当当作实测频率使用。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")

PREFIXES = tuple(sorted({
    "anti", "auto", "bio", "co", "counter", "cross", "cyber", "de", "dis", "eco",
    "electro", "en", "ex", "geo", "hydro", "hyper", "hypo", "im", "in", "inter",
    "intra", "ir", "macro", "mal", "micro", "mid", "mini", "mis", "mono", "multi",
    "neo", "neuro", "non", "omni", "out", "over", "pan", "para", "poly", "post",
    "pre", "pro", "proto", "pseudo", "quasi", "re", "retro", "semi", "sub", "super",
    "tele", "thermo", "trans", "tri", "ultra", "un", "under", "up",
}, key=len, reverse=True))

SUFFIXES = tuple(sorted({
    "ability", "ibility", "ization", "isation", "ification", "ationally", "ically",
    "ically", "ology", "ography", "ometry", "phobia", "science", "graphy", "cracy",
    "archy", "vorous", "genic", "form", "like", "less", "ward", "wise", "ship",
    "hood", "ment", "ness", "tion", "sion", "ation", "ition", "ivity", "ity",
    "age", "ize", "ise", "ify", "ism", "ist", "ance", "ence", "ant", "ent", "ary",
    "ory", "ate", "ive", "ous", "ful", "able", "ible", "al", "ic", "ical",
    "ular", "ally", "ly", "er", "or",
}, key=len, reverse=True))


def zipf_of(count: float, total: float) -> float:
    if count <= 0 or total <= 0:
        return 0.0
    return round(math.log10(count / total * 1_000_000.0) + 3.0, 4)


def load_tsv_counts(path: Path) -> Counter:
    out: Counter = Counter()
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = (row.get("word") or "").strip().lower()
            c = int(float(row.get("count") or 0))
            if w and c > 0:
                out[w] += c
    return out


def load_modern_counts() -> tuple[Counter, int, int]:
    counts: Counter = Counter()
    docs = tokens = 0
    manifest = ROOT / "data" / "own_corpus" / "manifest.tsv"
    text_root = ROOT / "data" / "own_corpus" / "texts"
    with manifest.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if (row.get("source_type") or "").strip() != "original_modern_supplement":
                continue
            p = text_root / (row.get("file_path") or "")
            if not p.is_file():
                continue
            toks = WORD_RE.findall(p.read_text(encoding="utf-8").lower())
            counts.update(toks)
            docs += 1
            tokens += len(toks)
    return counts, docs, tokens


def morph_candidates(word: str, lookup: dict[str, float], lexicon_words: set[str]) -> list[tuple[str, str, float]]:
    """返回 (base_word, rule, penalty) 候选；仅接受 base 在本项目词库与自有词频表中的情况。"""

    def eligible(base: str) -> bool:
        return base in lookup and base in lexicon_words and len(base) >= 4

    cands: list[tuple[str, str, float]] = []
    w = word.lower()
    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 4:
            base = w[len(p):]
            if eligible(base):
                cands.append((base, f"prefix:{p}", 0.55))
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 4:
            base = w[: -len(s)]
            if eligible(base):
                penalty = 0.85 if s in {"ly", "er", "or"} else 0.75
                cands.append((base, f"suffix:{s}", penalty))
            # 处理 -ability -> -able / -ibility -> -ible 词基
            if s in {"ability", "ibility"}:
                alt = base + ("able" if s == "ability" else "ible")
                if eligible(alt):
                    cands.append((alt, f"suffix:{s}->{alt}", 0.80))
    # 严格复合词：左右两段都必须是本项目词库中的词，且各不少于 4 个字母。
    for cut in range(4, len(w) - 3):
        left, right = w[:cut], w[cut:]
        if left in lookup and right in lookup and left in lexicon_words and right in lexicon_words:
            cands.append((left, f"compound:{left}+{right}", 0.70))
            cands.append((right, f"compound:{left}+{right}", 0.70))
    return cands


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, default=ROOT / "data/own_corpus/own_pd_zipf_v129.tsv")
    ap.add_argument("--out", type=Path, default=ROOT / "data/own_corpus/own_frequency_profile.tsv")
    ap.add_argument("--report", type=Path, default=ROOT / "reports/v1.18/own_frequency_v135.json")
    ap.add_argument("--lexicon", type=Path, default=ROOT / "data/cijie_lexicon.tsv")
    args = ap.parse_args()

    base = load_tsv_counts(args.base)
    modern, modern_docs, modern_tokens = load_modern_counts()
    total = float(sum(base.values()) + sum(modern.values()))

    modern_n = float(sum(modern.values())) if modern else 0.0
    # v1.34 现代语料收缩：只在现代语料出现的词，不再按 2.5 亿 token 的混合总池计算
    # （那会把 1 次出现的 zipf 压到 1 以下），而是按现代子语料自身的 zipf 向保守先验 2.0
    # 做经验贝叶斯收缩： z = 2.0 + w*(z_modern - 2.0), w = N_m/(N_m + 10000)。
    MODERN_PRIOR_ZIPF = 2.0
    MODERN_SHRINK_K = 10000.0
    modern_w = modern_n / (modern_n + MODERN_SHRINK_K) if modern_n else 0.0

    profile: dict[str, tuple[float, str]] = {}
    for w, c in base.items():
        profile[w] = (zipf_of(c + modern.get(w, 0), total), "own_profile")
    for w, c in modern.items():
        if w not in profile:
            z_m = zipf_of(c, modern_n)
            z_shrunk = round(MODERN_PRIOR_ZIPF + modern_w * (z_m - MODERN_PRIOR_ZIPF), 4)
            profile[w] = (z_shrunk, "own_modern_supplement")

    lex = list(csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    lex_words = [r["word"].strip().lower() for r in lex]
    lex_set = set(lex_words)
    lookup = {w: z for w, (z, _s) in profile.items()}

    # 仅为词库中尚未覆盖的词生成弱先验；不放宽到词表外，也不覆盖已有实测词。
    morph_added = 0
    unresolved = 0
    morph_samples = []
    for w in lex_words:
        if w in profile:
            continue
        cands = [(base_w, rule, pen) for base_w, rule, pen in morph_candidates(w, lookup, lex_set)]
        if not cands:
            unresolved += 1
            continue
        # 选 base zipf 最高且惩罚后的估计最大者；同分按规则字典序稳定。
        scored = []
        for base_w, rule, pen in cands:
            est = max(1.0, min(lookup[base_w] - pen, 6.0))
            scored.append((est, -pen, rule, base_w))
        scored.sort(key=lambda x: (-x[0], x[2]))
        est, _neg, rule, base_w = scored[0]
        est = round(1.0 + 0.5 * (est - 1.0), 4)
        profile[w] = (est, "own_morph_backoff")
        morph_added += 1
        if len(morph_samples) < 40:
            morph_samples.append({"word": w, "base": base_w, "rule": rule, "zipf": round(est, 4)})

    rows = sorted(profile.items())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as fh:
        wtr = csv.writer(fh, delimiter="\t", lineterminator="\n")
        wtr.writerow(["word", "zipf", "source"])
        for w, (z, src) in rows:
            wtr.writerow([w, f"{z:.4f}", src])

    src_counts = Counter(profile[w][1] for w in lex_words if w in profile)
    covered = sum(1 for w in lex_words if w in profile)
    report = {
        "framework": "CiJie-Original-Frequency-1.4",
        "modern_shrinkage": {
            "prior_zipf": MODERN_PRIOR_ZIPF,
            "k": MODERN_SHRINK_K,
            "weight": round(modern_w, 4),
            "formula": "z = prior + w*(zipf_modern - prior); w = N_modern/(N_modern + k)",
        },
        "uses_wordfreq": False,
        "uses_third_party_frequency_table": False,
        "base": {"path": str(args.base.relative_to(ROOT)), "tokens": int(sum(base.values())), "types": len(base)},
        "modern_original_supplement": {
            "docs": modern_docs,
            "tokens": modern_tokens,
            "types": len(modern),
            "license": "ORIGINAL（本项目独立撰写，见 data/own_corpus/manifest.tsv）",
        },
        "corpus": {"total_tokens": int(total), "n_types": len(profile)},
        "lexicon": {
            "total": len(lex_words),
            "covered": covered,
            "coverage_ratio": round(covered / len(lex_words), 4) if lex_words else 0.0,
            "source_counts": dict(src_counts),
            "unresolved": unresolved,
        },
        "morph_backoff": {
            "shrinkage": 0.5,
            "added": morph_added,
            "rule_count": len(PREFIXES) + len(SUFFIXES),
            "samples": morph_samples,
            "caveat": "形态回退仅用于填补词表外无实测证据的弱先验（zipf = 词基 zipf − 惩罚），不应当作实测词频或与 own_profile 等价使用。",
        },
        "caveats": [
            "现代原创语料共 53 篇、约 1 万词，只补充现代语域证据，不构成平衡通用语料；单次出现的补充词仅是“语料中可见 + 强收缩”，统计不确定性仍高。",
            "词频数值为项目自行统计；公版语料文本不入库，仅保留聚合计数与来源清单。",
            "词库 Tier 证据字段（frequency_evidence / zipf_confidence）会区分 corpus_measured / supplemental_corpus / morphological_backoff / missing。",
        ],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "total_tokens": int(total),
        "modern_docs": modern_docs,
        "modern_tokens": modern_tokens,
        "lexicon_covered": covered,
        "source_counts": dict(src_counts),
        "unresolved": unresolved,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()