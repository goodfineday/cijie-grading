"""v1.77 真人教师证据工具包（第一阶段，不涉及学生个人数据）。

产出：
1. teacher_review_worksheet_v177.tsv：240 条主评 + 24 条重叠锚题，分派给 T1/T2/T3，全部评分列留空；
2. teacher_pairwise_difficulty_v177.tsv：40 对 G2/G3/G1 词目难度成对比较，全部作答列留空；
3. teacher_evidence_kit_v177.json：样本框、分派、状态（awaiting_human_data）。
本脚本只生成真实可用的空白工具，不伪造任何真人填写数据。
"""
from __future__ import annotations
import csv, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main() -> int:
    ws = rows(REP / "human_review_worksheet_v176.tsv")
    if not ws:
        raise SystemExit("missing base worksheet")
    # deterministic stratified sample: 240 items, proportional by item_type with >=20 each
    by_type = defaultdict(list)
    for r in ws:
        by_type[r["item_type"]].append(r)
    for k in by_type:
        by_type[k].sort(key=lambda r: h("v177|" + r["item_id"]))
    alloc = {"core": 84, "usage": 60, "sense": 32, "phrase": 32, "passage": 32}
    # adapt to actual available types
    total_alloc = sum(alloc.values())
    selected = []
    for t, n in alloc.items():
        pool = by_type.get(t, [])
        if not pool:
            continue
        take = min(n, len(pool))
        selected.extend(pool[:take])
    # fill to 240 from remaining deterministic pool
    used = {r["item_id"] for r in selected}
    rest = sorted([r for r in ws if r["item_id"] not in used], key=lambda r: h("v177|fill|" + r["item_id"]))
    selected.extend(rest[:max(0, 240 - len(selected))])
    selected = selected[:240]
    # prioritize G4/G5 in display is handled by stable sort but keep stratification; record distribution
    # 24 overlap anchors (10%): every 10th item
    anchors = selected[::10][:24]
    rows_out = []
    fields = ["assignment_id", "teacher_slot", "is_overlap", "item_id", "item_type", "source_id", "grade_band", "text_en", "text_zh", "meta",
              "teacher_id", "accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5", "error_tags", "comment", "review_date"]
    n = 0
    for i, r in enumerate(selected):
        slot = f"T{(i % 3) + 1}"
        n += 1
        rows_out.append({"assignment_id": f"T177-{n:03d}", "teacher_slot": slot, "is_overlap": "false", **{k: r.get(k, "") for k in ("item_id", "item_type", "source_id", "grade_band", "text_en", "text_zh", "meta")},
                         "teacher_id": "", "accuracy_1_5": "", "naturalness_1_5": "", "age_fit_1_5": "", "translation_1_5": "", "error_tags": "", "comment": "", "review_date": ""})
    # overlap anchors go to a different teacher than original
    for j, r in enumerate(anchors):
        n += 1
        orig_idx = selected.index(r)
        orig_slot = f"T{(orig_idx % 3) + 1}"
        other = "T2" if orig_slot == "T1" else "T1"
        rows_out.append({"assignment_id": f"T177-{n:03d}", "teacher_slot": other, "is_overlap": "true", **{k: r.get(k, "") for k in ("item_id", "item_type", "source_id", "grade_band", "text_en", "text_zh", "meta")},
                         "teacher_id": "", "accuracy_1_5": "", "naturalness_1_5": "", "age_fit_1_5": "", "translation_1_5": "", "error_tags": "", "comment": "", "review_date": ""})
    with (REP / "teacher_review_worksheet_v177.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows_out)
    # pairwise difficulty judgments: 30 G2-vs-G3 + 10 G1-vs-G2 anchors
    lex = rows(ROOT / "data" / "cijie_lexicon.tsv")
    by_band = defaultdict(list)
    for r in lex:
        if r.get("entry_type", "base") in ("inflected", "proper_name", "abbreviation"):
            continue
        if r.get("content_flag", "none") in ("medium", "high"):
            continue
        by_band[r.get("grade_band", "")].append(r)
    pairs = []
    for (a_band, b_band, count) in (("G2", "G3", 30), ("G1", "G2", 10)):
        A = sorted(by_band.get(a_band, []), key=lambda r: h(f"pairA|{a_band}|{r['word']}"))
        B = sorted(by_band.get(b_band, []), key=lambda r: h(f"pairB|{b_band}|{r['word']}"))
        for i in range(min(count, len(A), len(B))):
            # deterministic pairing, avoid same headword
            a = A[i]; b = B[(i * 7 + 3) % len(B)]
            if a["word"] == b["word"]:
                b = B[(i * 7 + 4) % len(B)]
            pairs.append((a, b, a_band, b_band))
    pfields = ["pair_id", "stratum", "word_a", "band_a", "meaning_a", "zipf_a", "word_b", "band_b", "meaning_b", "zipf_b",
               "teacher_id", "harder_word_A_or_B_or_equal", "confidence_1_3", "comment", "review_date"]
    core_zh = {}
    with (ROOT / "data" / "cijie_core_content.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            core_zh[r["word"].strip().lower()] = r.get("meaning_zh", "")
    prows = []
    for i, (a, b, ab, bb) in enumerate(pairs, 1):
        prows.append({"pair_id": f"P177-{i:03d}", "stratum": f"{ab}_vs_{bb}", "word_a": a["word"], "band_a": a["grade_band"], "meaning_a": core_zh.get(a["word"], ""), "zipf_a": a.get("zipf", ""),
                      "word_b": b["word"], "band_b": b["grade_band"], "meaning_b": core_zh.get(b["word"], ""), "zipf_b": b.get("zipf", ""),
                      "teacher_id": "", "harder_word_A_or_B_or_equal": "", "confidence_1_3": "", "comment": "", "review_date": ""})
    with (REP / "teacher_pairwise_difficulty_v177.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=pfields, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(prows)
    kit = {
        "version": "1.77.0", "kind": "human_teacher_evidence_kit_stage1", "synthetic": False, "human_review": False, "real_human_data": False,
        "status": "awaiting_human_data", "teacher_review_assignments": len(rows_out), "primary_items": len(selected), "overlap_anchors": len(anchors),
        "teacher_slots": sorted({r["teacher_slot"] for r in rows_out}), "type_distribution": dict(Counter(r["item_type"] for r in rows_out)),
        "grade_distribution": dict(sorted(Counter(r["grade_band"] for r in rows_out).items())),
        "pairwise_judgments": len(prows), "pairwise_strata": dict(Counter(p["stratum"] for p in prows)),
        "teacher_review_tsv": "reports/v1.18/teacher_review_worksheet_v177.tsv", "pairwise_tsv": "reports/v1.18/teacher_pairwise_difficulty_v177.tsv",
        "analysis_script": "scripts/analyze_teacher_review_v177.py",
        "protocol": "每位教师约 80–88 条主评（3 位）；10% 重叠锚题用于评分者一致性；先做教师判断（不涉及学生个人数据），完成后再决定是否进入学校匿名学生试点。",
        "note": "当前为空白工具包，0 条真人评分；不得把 AI 模拟评分或本文件当作真人证据。",
    }
    (REP / "teacher_evidence_kit_v177.json").write_text(json.dumps(kit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 真人教师证据工具包 v1.77.0（第一阶段）", "", "> 状态：`awaiting_human_data`，0 条真人评分。本工具包不涉及学生个人数据，先把“真人教师是否认可”这一层证据做起来，再考虑学生匿名试点。", "",
          "## 1. 分层内容复核", "", f"- 工作表：`reports/v1.18/teacher_review_worksheet_v177.tsv`，共 {len(rows_out)} 条分派 = 240 条主评 + 24 条重叠锚题（10%）。",
          "- 分派：T1/T2/T3 三位教师，每人约 80–88 条；重叠锚题交叉分派用于一致性估计。",
          "- 维度（1–5）：准确性、自然度、年龄适宜性、译文质量；错误标签可选 `meaning/grammar/naturalness/translation/age/sensitive/other`。", "",
          "## 2. 词目难度成对比较", "", f"- 工作表：`reports/v1.18/teacher_pairwise_difficulty_v177.tsv`，共 {len(prows)} 对（G2 vs G3 30 对，G1 vs G2 10 对）。",
          "- 用途：在不采集学生数据的前提下，先检验“学段越高词越难”的先验是否得到教师判断支持，为 G2/G3 均值倒挂审计提供外部参照。", "",
          "## 3. 回收与分析", "", "```bash", "python scripts/analyze_teacher_review_v177.py", "```", "",
          "分析脚本会先检查真填写数量；未填写时如实输出 `awaiting_human_data`，填写后才计算均分、通过率、重叠一致率与成对比较一致率。"]
    (ROOT / "docs" / "TEACHER_EVIDENCE_KIT_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"assignments": len(rows_out), "primary": len(selected), "overlap": len(anchors), "pairs": len(prows), "types": kit["type_distribution"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())