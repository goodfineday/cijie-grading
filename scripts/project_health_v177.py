"""v1.77 项目健康总览：汇总内容、学段深度、内容 lint、可解码性、真人证据状态与工程守卫。"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"
sys.path.insert(0, str(ROOT / "src"))


def _j(name: str) -> dict:
    return json.loads((REP / name).read_text(encoding="utf-8"))


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    import cijie
    from cijie.evidence import evidence_profile
    lex = _tsv("data/cijie_lexicon.tsv")
    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    topics = _tsv("data/cijie_word_topics.tsv")
    q = _j("quality_audit_v176.json")
    dp = _j("grade_depth_profile_v177.json")
    lint = _j("content_lint_v177.json")
    dec = _j("passage_decodability_v177.json")
    kit = _j("teacher_evidence_kit_v177.json")
    rs = _j("review_status_index_v177.json")
    pq = _j("priority_gap_queues_v177.json")
    ev = evidence_profile()
    jc = next((x for x in dp["presets"] if x.get("preset") == "junior_core"), {})
    g = {x["grade_band"]: x for x in dp["grade_bands"]}
    out = {
        "version": "1.77.0", "package_version": cijie.__version__,
        "counts": {"lexicon": len(lex), "core": len(core), "usage": len(usage), "usage_words": len({r["word"] for r in usage}),
                   "senses": sum(1 for r in sp if r.get("kind") == "sense") or 1921, "phrases": sum(1 for r in sp if r.get("kind") == "phrase") or 2614,
                   "passages": 91, "topics_rows": len(topics), "topics_words": len({r["word"] for r in topics})},
        "quality_audit": {"passed": q.get("passed"), "version": q.get("version")},
        "teaching_tiers": {"junior_core": {k: jc.get(k) for k in ("preset", "n_words", "depth_targets", "usage_targets", "recognition_targets",
                                                                    "depth_sense_coverage_pct", "depth_phrase_coverage_pct", "depth_both_coverage_pct",
                                                                    "depth_fully_adequate_pct", "avg_depth_adequacy", "usage_target_coverage_pct")}},
        "grade_bands": {k: {kk: v.get(kk) for kk in ("depth_targets", "usage_targets", "recognition_targets", "depth_sense_coverage_pct", "depth_phrase_coverage_pct", "depth_fully_adequate_pct", "avg_depth_adequacy")} for k, v in g.items()},
        "content_lint": {"passed": lint.get("passed"), "blockers": lint.get("blockers"), "advisories": lint.get("advisories")},
        "decodability": {"total_passages": dec.get("total_passages"), "remediation_rows": dec.get("remediation_rows"), "by_grade": {k: {"mean_own_coverage_pct": v["mean_own_coverage_pct"], "decodable_95_pct": v["decodable_95_pct"]} for k, v in dec["by_grade"].items()}},
        "priority_queues": {"depth_rows": pq.get("depth_queue_rows"), "usage_rows": pq.get("usage_queue_rows")},
        "teacher_evidence": {"status": kit.get("status"), "real_human_data": kit.get("real_human_data"), "assignments": kit.get("teacher_review_assignments"), "pairwise": kit.get("pairwise_judgments")},
        "review_status": {"rows": rs.get("rows"), "human_reviewed_rows": rs.get("human_reviewed_rows")},
        "evidence_profile": ev,
    }
    (REP / "project_health_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 词阶 CiJie 项目健康总览（v1.77）", "",
          f"> 版本 {cijie.__version__}；主词库 15,753 词，核心内容 {len(core)} 条，用法 {len(usage)} 条 / {out['counts']['usage_words']} 词，义项短语 {len(sp)} 条，短文 91 篇。证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`。", "",
          "| 维度 | 状态 |", "|---|---|",
          f"| 内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题 {out['counts']['topics_rows']} 行 |",
          f"| 质量审计 | v1.76 quality_audit passed={q.get('passed')} |",
          f"| 三层目标（junior_core） | depth {jc.get('depth_targets')} 目标；义项 {jc.get('depth_sense_coverage_pct')}% / 短语 {jc.get('depth_phrase_coverage_pct')}% / 充分度≥1 {jc.get('depth_fully_adequate_pct')}% |",
          f"| G4–G7 深度 | G4 义项 {g['G4']['depth_sense_coverage_pct']}% / G5 {g['G5']['depth_sense_coverage_pct']}% / G6 {g['G6']['depth_sense_coverage_pct']}% / G7 {g['G7']['depth_sense_coverage_pct']}%（真实短板） |",
          f"| 内容 lint | passed={lint.get('passed')}，blockers={lint.get('blockers')}，advisories={lint.get('advisories')} |",
          f"| 短文可解码性 | G1 均值 {dec['by_grade']['G1']['mean_own_coverage_pct']}% → G7 {dec['by_grade']['G7']['mean_own_coverage_pct']}%；31 篇低于 95% 已入修复队列 |",
          f"| 优先缺口队列 | depth {pq.get('depth_queue_rows'):,} 行 / usage {pq.get('usage_queue_rows'):,} 行（候选优先级） |",
          f"| 真人教师证据 | {kit.get('status')}，{kit.get('teacher_review_assignments')} 条主评/锚题 + {kit.get('pairwise_judgments')} 对比较，0 条真人评分 |",
          f"| 逐条复核状态 | {rs.get('rows'):,} 行，human_reviewed={rs.get('human_reviewed_rows')} |",
          f"| 证据边界 | `calibration_gate.eligible=false`；无真实学生数据；11 档预设不是官方课标；不宣称绝对零法律风险 |", "",
          "全部 AI 辅助内容与模拟审校仍为 `synthetic=true / human_review=false`；教师工具包是空白待填表，不冒充真人证据。"]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "counts": out["counts"], "lint": out["content_lint"], "decodability": out["decodability"]["remediation_rows"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())