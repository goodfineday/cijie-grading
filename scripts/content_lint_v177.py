"""v1.77 多维内容质量 lint（可解释的阻断项与提示项）。

在原有“非空/唯一/短语逐字”审计之上增加：
- 中文译文自然度启发式（是否含中文、长度比、异常标点、未翻译拉丁片段）；
- 例句长度与学段适龄提示；
- 模板化开头集中度；
- 跨层共享例句政策分类（同词复现 vs 跨词意外重复）；
- 元数据覆盖层与短语逐字复核。
仅作内部工程筛查，不替代真人审校，不将启发式分数冒充质量证据。
"""
from __future__ import annotations
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.lexical_overrides import LEXICAL_OVERRIDES  # noqa: E402

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    core = rows(ROOT / "data" / "cijie_core_content.tsv")
    usage = rows(ROOT / "data" / "cijie_usage_notes.tsv")
    sp = rows(ROOT / "data" / "cijie_senses_phrases.tsv")
    blockers, advisories = [], []
    layers = {"core": (core, "word", "example_original", "example_zh"), "usage": (usage, "word", "example_original", "example_zh"),
              "sense": ([r for r in sp if r["type"] == "sense"], "text", "example_original", "example_zh"),
              "phrase": ([r for r in sp if r["type"] == "phrase"], "text", "example_original", "example_zh")}
    layer_stats = {}
    for name, (rs, word_col, en_col, zh_col) in layers.items():
        en = [r[en_col].strip() for r in rs if r.get(en_col, "").strip()]
        zh = [r.get(zh_col, "").strip() for r in rs]
        empty = sum(1 for x in zh if not x)
        dup_en = len(en) - len(set(en)); dup_zh = len(zh) - len(set(zh)) if all(zh) else None
        no_cjk = sum(1 for x in zh if x and not CJK_RE.search(x))
        bad_len, latin_heavy = 0, 0
        for r in rs:
            z = r.get(zh_col, "").strip(); e = r.get(en_col, "").strip()
            if not z: continue
            if CJK_RE.search(z):
                ratio = len(z) / max(1, len(WORD_RE.findall(e)))
                if ratio < 0.35 or ratio > 5.5: bad_len += 1
                latin = len(re.findall(r"[A-Za-z]", z)) / max(1, len(z))
                if latin > 0.45: latin_heavy += 1
        if empty or dup_en or no_cjk:
            blockers.append({"layer": name, "empty_zh": empty, "duplicate_example": dup_en, "zh_without_cjk": no_cjk})
        if bad_len or latin_heavy:
            advisories.append({"layer": name, "zh_length_or_latin_suspect": bad_len, "zh_latin_heavy": latin_heavy})
        layer_stats[name] = {"rows": len(rs), "empty_zh": empty, "duplicate_example": dup_en, "duplicate_zh_strict": dup_zh, "zh_no_cjk": no_cjk, "zh_length_suspect": bad_len, "zh_latin_heavy": latin_heavy}
    # phrase verbatim policy: v1.76+ 新增短语必须逐字出现；历史短语允许屈折形态，仅作提示
    bad_phrase = [r["text"] for r in layers["phrase"][0] if r["text"].strip().lower() not in r["example_original"].lower()]
    recent_bad = [r["text"] for r in layers["phrase"][0]
                  if r["text"].strip().lower() not in r["example_original"].lower()
                  and ("v1.76" in str(r.get("origin", "")) or "v1.77" in str(r.get("origin", "")))]
    if recent_bad:
        blockers.append({"layer": "phrase", "recent_verbatim_missing": recent_bad[:20], "count": len(recent_bad)})
    if bad_phrase:
        advisories.append({"layer": "phrase", "legacy_non_verbatim_or_inflected": len(bad_phrase), "policy": "historical_advisory_only"})
    # sentence length by grade band
    lens = defaultdict(list)
    for name, (rs, _, en_col, _) in layers.items():
        for r in rs:
            g = r.get("grade_band", "?") or "?"; lens[g].append(len(WORD_RE.findall(r.get(en_col, ""))))
    long_sent = {g: {"max": max(v), "over30": sum(1 for x in v if x > 30), "n": len(v)} for g, v in sorted(lens.items())}
    if long_sent.get("G1", {}).get("max", 0) > 14 or long_sent.get("G2", {}).get("max", 0) > 16:
        advisories.append({"layer": "sentence_length", "note": "low_grade_long_sentence_advisory", "detail": {k: long_sent[k] for k in ("G1", "G2") if k in long_sent}})
    # template openings
    openings = Counter()
    for rs, _, en_col, _ in layers.values():
        for r in rs:
            toks = [t.lower() for t in WORD_RE.findall(r.get(en_col, ""))]
            if len(toks) >= 2: openings[" ".join(toks[:2])] += 1
    total_sent = sum(openings.values())
    top_open = openings.most_common(10)
    top_share = round(sum(c for _, c in top_open) / max(1, total_sent), 4)
    if top_share > 0.25:
        advisories.append({"layer": "template", "top10_opening_share": top_share, "top": top_open[:5]})
    # cross-layer shared policy
    layer_sets = {}
    for name, (rs, word_col, en_col, _) in layers.items():
        m = defaultdict(set)
        for r in rs:
            m[r[en_col].strip()].add(r[word_col].strip().lower())
        layer_sets[name] = m
    all_en = set().union(*[set(m) for m in layer_sets.values()])
    shared = []
    for ex in sorted(all_en):
        present = [(ln, layer_sets[ln][ex]) for ln in layer_sets if ex in layer_sets[ln]]
        if len(present) > 1:
            words = set().union(*[w for _, w in present])
            wl = sorted(words)
            related = len(words) == 1 or any(a in b or b in a for a in wl for b in wl if a != b)
            shared.append({"example": ex, "layers": [ln for ln, _ in present], "words": wl,
                           "same_headword": len(words) == 1, "related_headword": related})
    cross_word = [x for x in shared if not x["same_headword"] and not x["related_headword"]]
    related_form = [x for x in shared if x["related_headword"] and not x["same_headword"]]
    policy = {"shared_examples": len(shared), "same_headword_reinforcement": len(shared) - len(cross_word) - len(related_form),
              "related_form_reinforcement": len(related_form),
              "cross_headword_unrelated": len(cross_word), "cross_headword_examples": cross_word[:10]}
    if cross_word:
        advisories.append({"layer": "cross_layer", "cross_headword_unrelated": len(cross_word), "policy": "advisory_not_blocker"})
    # overrides sanity: all override words exist in lexicon
    lex_words = {r["word"].strip().lower() for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    missing_override = sorted(set(LEXICAL_OVERRIDES) - lex_words)
    if missing_override:
        blockers.append({"layer": "lexical_overrides", "missing_words": missing_override})
    out = {
        "version": "1.77.0", "kind": "multidimensional_content_lint_heuristic", "synthetic": True, "human_review": False,
        "passed": not blockers,
        "layers": layer_stats,
        "phrase_verbatim_missing": len(bad_phrase),
        "sentence_length_by_band": long_sent,
        "template_top_openings": top_open, "template_top10_share": top_share,
        "cross_layer_policy": policy,
        "overrides_count": len(LEXICAL_OVERRIDES),
        "blockers": blockers, "advisories": advisories,
        "note": "启发式 lint 仅用于定位工程风险；零阻断不等于内容已获真人认可，也不构成效度证据。",
    }
    rep = ROOT / "reports" / "v1.18"
    (rep / "content_lint_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 多维内容质量 lint v1.77.0", "", f"> 结论：`passed={out['passed']}`（阻断项 {len(blockers)}，提示项 {len(advisories)}）。启发式 lint 不替代真人审校。", "",
          "## 分层审计", "", "| 层 | 条数 | 缺译文 | 重复例句 | 严格重复译文 | 无中文译文 | 译文长度可疑 | 拉丁占比偏高 |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, v in layer_stats.items():
        md.append(f"| {k} | {v['rows']} | {v['empty_zh']} | {v['duplicate_example']} | {v['duplicate_zh_strict']} | {v['zh_no_cjk']} | {v['zh_length_suspect']} | {v['zh_latin_heavy']} |")
    md += ["", f"- 短语逐字缺失：{len(bad_phrase)}（其中 v1.76+ 新增阻断项 {len(recent_bad)}；历史允许屈折形态，仅作提示）",
           f"- 模板化开头 Top10 占比：{top_share}（提示阈值 0.25）",
           f"- 跨层共享例句：{policy['shared_examples']}（同词 {policy['same_headword_reinforcement']}、词族相关 {policy['related_form_reinforcement']}、无关跨词 {policy['cross_headword_unrelated']}）", "", "## 阻断项", ""]
    md += ["- 无" if not blockers else json.dumps(blockers, ensure_ascii=False)]
    md += ["", "## 提示项", ""]
    md += ["- 无" if not advisories else "\n".join("- " + json.dumps(a, ensure_ascii=False) for a in advisories)]
    (ROOT / "docs" / "CONTENT_LINT_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": out["passed"], "blockers": len(blockers), "advisories": len(advisories), "template_top10_share": top_share, "shared": len(shared), "cross_word": len(cross_word), "layers": layer_stats}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())