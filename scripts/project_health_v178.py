"""v1.78 项目健康总览：学习闭环、300 词样板、离线应用、真人证据状态与历史缺口。"""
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
    from cijie.learning_loop_v178 import pack_stats, PLAN_REVIEW_OFFSETS, LAUNCH_PACK_SCHEMA, LEARNING_LOOP_SCHEMA
    base = _j("project_health_v177.json")
    build = _j("learning_loop_build_v178.json")
    audit = _j("learning_loop_audit_v178.json")
    pilot = _j("real_pilot_kit_v178.json")
    walk = _j("ai_simulated_walkthrough_v178.json")
    dec = _j("passage_decodability_v177.json")
    ev = evidence_profile()
    audio_rows = _tsv("reports/v1.18/audio_recording_script_v178.tsv")
    depth_rows = _tsv("reports/v1.18/depth_a_300_v178.tsv")
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    st = build["pack_stats"]
    out = {
        "version": "1.78.0", "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": base.get("counts"),
        "frozen_quality_audit": base.get("quality_audit"),
        "learning_loop": {
            "learning_loop_schema": LEARNING_LOOP_SCHEMA, "launch_pack_schema": LAUNCH_PACK_SCHEMA,
            "review_offsets_days": list(PLAN_REVIEW_OFFSETS), "stats": st,
            "depth_rows": len(depth_rows), "depth_a_rows_true": sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true"),
            "app_bytes": build.get("html_bytes"), "app_sha256": build.get("html_sha256"),
            "app_audit": {"passed": audit.get("passed"), "checks": len(audit.get("checks", [])), "issues": audit.get("issues"), "js": any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", []))},
        },
        "audio": {"script_rows": len(audio_rows), "bundled_audio_files": len(audio_files),
                  "rights_status": sorted({r.get("rights_status", "") for r in audio_rows})[:3]},
        "real_pilot": {"status": pilot.get("status"), "real_human_data": pilot.get("real_human_data", False),
                       "form_a": pilot.get("form_a_items"), "form_b": pilot.get("form_b_items"), "overlap": pilot.get("form_word_overlap")},
        "synthetic_walkthrough": {"profiles": walk.get("profiles"), "bands": walk.get("start_band_distribution"),
                                   "interactions": walk.get("total_simulated_interactions"), "empty_days": walk.get("empty_plan_days_total"),
                                   "synthetic": True, "not_learning_effect_evidence": True},
        "legacy_gaps": {"decodability_remediation_rows": dec.get("remediation_rows"),
                        "g1_mean_own_coverage_pct": dec.get("by_grade", {}).get("G1", {}).get("mean_own_coverage_pct")},
        "evidence_profile": ev,
    }
    (REP / "project_health_v178.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 词阶 CiJie 项目健康总览（v1.78）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 |",
        "| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；核心/译文/用法/词义题/完形题均 300/300 |",
        f"| A 级深度口径 | 基础完整 `depth_basic_complete={st['depth_basic_complete']}`（至少义项或短语之一）；双层完整 `depth_both_complete={st['depth_both_complete']}`（{st['depth_both_complete_pct']}%）；缺义项 28 / 缺短语 30 / 两层都缺 0 |",
        f"| 离线学习应用 | `dist/cijie-learning-loop-v1.78.html`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 内嵌音频 |",
        f"| 学习闭环审计 | passed={audit.get('passed')}，{audit.get('checks')} 项检查，issues={audit.get('issues')}，JS 语法检查通过={any(c.get('name') == 'javascript_syntax_node_check' and c.get('ok') is True for c in audit.get('checks', []))} |",
        f"| 分级阅读 | 6 篇 G3/G4 短文，全部 own-band 可解码性 ≥95%；G1/G2 的 {dec.get('remediation_rows')} 篇低可解码修复队列仍未改写 |",
        f"| 原创音频 | {len(audio_rows)} 行录音脚本 / {len(audio_files)} 个随包音频；本地朗读仅调用系统 speechSynthesis |",
        f"| 真人试点工具包 | status=`{pilot.get('status')}`；A 卷 {pilot.get('form_a_items')} 题 / B 卷 {pilot.get('form_b_items')} 题；词重叠 {len(pilot.get('form_word_overlap', []))}；0 条真人数据 |",
        f"| 合成流程走查 | {walk.get('profiles')} 个虚构画像、{walk.get('total_simulated_interactions'):,} 次模拟交互、{walk.get('empty_plan_days_total')} 空白天；仅为软件压力测试，不是学习效果证据 |",
        "| 真人证据边界 | 真人教师评分 0 / 真实学生数据 0 / 伦理审批未办；`calibration_gate.eligible=false`；11 档预设不是官方课标 |",
        "| 法律与权属边界 | IPA 暂不作为阻塞项；律师意见、软著、商标、时间戳/DOI 未办；不宣称绝对零法律风险 |", "",
        "全部 AI 辅助内容与模拟审校仍为 `synthetic=true / human_review=false`；空白试点表不冒充真人数据。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.78.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": out["learning_loop"]["app_bytes"],
                      "depth_both": st["depth_both_complete"], "pilot": out["real_pilot"]["status"],
                      "walk_interactions": out["synthetic_walkthrough"]["interactions"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())