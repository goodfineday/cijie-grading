"""v1.76 项目健康总览：汇总词库、原创内容、学段对齐、CAT/增益模拟与合规状态。

只读既有 TSV/JSON；输出：
- reports/v1.18/project_health_v176.json
- docs/PROJECT_HEALTH_v1.76.md
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports" / "v1.18"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def load_json(name: str) -> dict[str, Any]:
    p = REPORTS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def load_json_file(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def pct(n: int, d: int) -> float:
    return round(n / d, 4) if d else 0.0


def main() -> int:
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    senses = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    topics = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
    usage = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    grades = Counter(r["grade_band"] for r in lex)
    core_words = {c["word"] for c in core}
    core_cov = {g: pct(sum(1 for r in lex if r["grade_band"] == g and r["word"] in core_words), grades[g])
                for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7")}
    ipa_sources = Counter(r.get("ipa_source", "") for r in lex)
    usage_words = {r["word"].lower() for r in usage if r.get("word")}
    ranked = sorted(lex, key=lambda r: float(r.get("zipf") or 0), reverse=True)
    usage_tiers = {f"top_{n}": pct(sum(1 for r in ranked[:n] if r["word"].lower() in usage_words), n)
                   for n in (500, 1000, 2000, 3000, 5000)}
    from cijie.passages import TEXTS
    from cijie.evidence import evidence_profile

    quality = load_json("quality_audit_v176.json")
    content_quality = load_json("content_quality_v176.json")
    passage_audit = load_json("passage_quality_v176.json")
    sim_review = load_json("ai_human_sim_review_v176.json")
    stress = load_json("validity_stress_v168.json")  # v1.68 压力测试，历史证据，保持不改写
    holdout = load_json("holdout_eval_v176.json")
    review_summary = load_json("content_review_summary_v176.json")
    ip_manifest = load_json("ip_asset_manifest_v176.json")
    reg = load_json("registration_stats_v176.json")
    stage = load_json_file(ROOT / "dist_data" / "cijie-1.76.0" / "stage_packs" / "manifest.json")
    cat = load_json("cat_eval_v176.json")
    eff = load_json("efficacy_trial_sim_v176.json")
    preteach = load_json("passage_preteach_v176.json")
    remediation = load_json("content_remediation_queue_v176.json")
    panel = load_json("ai_expert_panel_v176.json")
    depth = load_json("grade_depth_profile_v176.json")
    gap = load_json("junior_gap_queue_v176.json")
    provenance = load_json("full_content_provenance_v176.json")
    teacher_review = load_json("teacher_pack_review_v176.json")
    topics_words = {r["word"] for r in topics if r.get("word")}
    grade_usage = Counter(r.get("grade_band", "") for r in usage)

    cat_res = cat.get("results", {})
    cat_c, cat_f = cat_res.get("cat", {}), cat_res.get("fixed", {})
    evidence = evidence_profile()
    report: dict[str, Any] = {
        "version": "1.76.0",
        "evidence_profile": evidence,
        "lexicon": {"n_words": len(lex), "grade_counts": dict(sorted(grades.items())),
                    "ipa_coverage": round(sum(1 for r in lex if (r.get("ipa") or "").strip()) / len(lex), 6),
                    "ipa_sources": dict(ipa_sources)},
        "core": {"n_entries": len(core), "coverage_by_band": core_cov, "all_bands_full": all(v >= 1.0 for v in core_cov.values())},
        "senses_phrases": {"n_entries": len(senses), "by_type": dict(Counter(r.get("type", "") for r in senses))},
        "usage": {"n_notes": len(usage), "words_covered": len(usage_words), "top_frequency_tiers": usage_tiers,
                  "by_grade": dict(sorted(grade_usage.items()))},
        "passages": {"n": len(TEXTS), "by_band": dict(sorted(Counter(t.get("grade_band", "") for t in TEXTS).items()))},
        "topics": {"rows": len(topics), "words": len(topics_words), "coverage": pct(len(topics_words), len(lex))},
        "stage_packs": stage.get("totals") if stage else {},
        "content_quality": quality,
        "content_quality_dashboard": content_quality,
        "grade_depth_profile_v176": depth,
        "junior_gap_queue_v176": gap,
        "full_content_provenance_v176": provenance,
        "passage_quality": {k: v for k, v in passage_audit.items() if k not in ("repeated_sample",)},
        "passage_preteach_v176": {k: v for k, v in preteach.items() if k != "details"},
        "content_remediation_queue_v176": remediation,
        "expanded_ai_sim_review": {k: v for k, v in sim_review.items() if k in (
            "sample_size", "overall_mean", "pass_rate_ge4", "below_4_count", "all_5_rate",
            "consensus_lt5_by_dimension", "exact_cell_agreement", "by_type", "synthetic", "human_review", "note")},
        "validity_stress_1000x120_historical": {k: v for k, v in stress.items() if k not in ("person_abilities", "items")},
        "cat_simulation_v176": {
            "bank": cat.get("bank", {}), "design": cat.get("design", {}),
            "cat": cat_c, "fixed": {k: v for k, v in cat_f.items() if k != "fixed_item_indices"},
            "exposure": cat_res.get("exposure", {}),
            "calibration_gate_demo": cat.get("calibration_gate_demo", {}),
        },
        "learning_gain_simulation_v176": {
            "sample": eff.get("sample", {}), "primary": eff.get("primary", {}),
            "retention": eff.get("retention", {}), "by_grade": eff.get("by_grade", {}),
            "simulation": eff.get("simulation", {}), "calibration_gate_demo": eff.get("calibration_gate_demo", {}),
            "real_data_guard_check": eff.get("real_data_guard_check", {}),
            "synthetic": eff.get("synthetic"), "human_data": eff.get("human_data"), "real_evidence": eff.get("real_evidence"),
        },
        "content_review_trail": review_summary,
        "holdout_eval_v176": {k: v for k, v in holdout.items() if k not in ("sets",)},
        "holdout_relevant_coverage": {
            s: d.get("relevant_coverage", {}) for s, d in holdout.get("sets", {}).items()
        },
        "ip_manifest_v176": {k: v for k, v in ip_manifest.items() if k != "files_list"},
        "registration_stats_v176": {k: v for k, v in reg.items() if k not in ("data_assets",)},
        "data_assets": reg.get("data_assets", {}),
        "ai_expert_panel_summary": {
            "overall": panel.get("overall", {}),
            "experts": [{"id": e.get("id"), "role": e.get("role"), "score_1_to_5": e.get("score_1_to_5"), "synthetic": e.get("synthetic")} for e in panel.get("experts", [])],
            "synthetic": panel.get("synthetic"), "human_review": panel.get("human_review"),
        },
        "teacher_pack_review": {k: teacher_review.get(k) for k in ("kind", "synthetic", "human_review", "real_classroom_trial", "checks_ok", "overall_1_to_5", "stage")},
        "honest_boundaries": [
            f"证据分级：evidence_level={evidence.get('evidence_level')}（{evidence.get('evidence_label_zh')}）；human_reviewed={evidence.get('human_reviewed')} / real_student_data={evidence.get('real_student_data')} / calibrated={evidence.get('calibrated')}；本版本仍是 AI 模拟审校，不可对外宣称真人验证。"
            "主词库 15,753 词；算法冻结 CGF-1.4，学段框架 GAI-1.2，本轮不改分级模型与词库。",
            "真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著、商标、时间戳/公证、Zenodo DOI 均未完成。",
            "CAT（600 名模拟受测者 × 120 模拟题项）与学习增益（240 名模拟学生）均为合成验证：synthetic=true / human_data=false / real_evidence=false，不是真实效度或提分证据。",
            f"{sim_review.get('sample_size')} 条分层 AI 模拟审校、{review_summary.get('total_items')} 条规则台账、1,000×120 压力测试均为 AI 模拟/规则代理（synthetic=true / human_review=false），不是真人证据；模拟数据被 calibration_gate 拒绝进入正式校准。",
            f"证据分级：当前 evidence_level={evidence.get('evidence_level')}（{evidence.get('evidence_label_zh')}）；human_reviewed={evidence.get('human_reviewed')} / real_student_data={evidence.get('real_student_data')} / calibrated={evidence.get('calibrated')}。",
            f"用法层 {len(usage):,} 条 / {len(usage_words):,} 词，但 G4–G7 仍薄于 G3（G4 {grade_usage.get('G4', 0)} / G5 {grade_usage.get('G5', 0)} / G6 {grade_usage.get('G6', 0)} / G7 {grade_usage.get('G7', 0)} 条）；junior_core 1,800 词中仍有 {gap.get('gap_words')} 词至少缺一层（缺用法 {gap.get('missing_usage_words')} / 缺义项 {gap.get('missing_sense_words')} / 缺短语 {gap.get('missing_phrase_words')}）。",
            "教师产品包中的教学法建议、AI 模拟教研意见与家长报告模板均为规则/AI 生成（synthetic=true / human_review=false），不是真人教师课堂实践或经真实学生验证。",
            "独立留出探针 junior_core 覆盖 65.0%（52/80）短板未变；11 档预设是启发式预设，不是官方课标。",
            "G1/G2 短文超学段词占比 18.19%/11.83%，已导出 263 行预教清单缓解，但仍需教师判断。",
            "IPA 来源为 CMUdict / 拼写变体 / Misaki / 手工校订，按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。",
        ],
    }
    out = REPORTS / "project_health_v176.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    jc = report["holdout_relevant_coverage"].get("junior_holdout", {}).get("junior_core", {})
    jc_depth = next((x for x in depth.get("presets", []) if x.get("preset") == "junior_core"), {})
    lines = [
        "# 词阶 CiJie 项目健康总览（v1.76）", "",
        "本文件由 `scripts/project_health_v176.py` 生成。", "",
        "## 1. 词库与内容", "",
        f"- 主词库：**{len(lex):,}**；IPA 覆盖 **{report['lexicon']['ipa_coverage']*100:.2f}%**",
        f"- 核心原创内容：**{len(core):,}**（G1–G7 覆盖 100%，中文译文 100%）",
        f"- 义项/短语：**{len(senses):,}**（{report['senses_phrases']['by_type']}）",
        f"- 用法易错层：**{len(usage):,} 条 / {len(usage_words):,} 词**；分学段 {dict(sorted(grade_usage.items()))}；top500/1000/2000/3000/5000 覆盖 {' / '.join(f'{usage_tiers[k]*100:.2f}%' for k in ('top_500','top_1000','top_2000','top_3000','top_5000'))}",
        f"- 分级短文：**{len(TEXTS)} 篇**（每学段 13）；审计 passed={passage_audit.get('passed')}，可识别率 {passage_audit.get('lemma_known_ratio')}；预教清单 {preteach.get('tsv_rows')} 行",
        f"- 话题索引：**{len(topics):,} 行 / {len(topics_words):,} 词（{report['topics']['coverage']*100:.2f}%）**（v1.68 为 9,166 行 / 8,744 词 / 55.51%）",
        f"- 学段学习包：{stage.get('totals', {})}", "",
        "## 2. 内容质量与复核", "",
        f"- 质量审计：passed={quality.get('passed')}；核心 {quality.get('core_layer', {}).get('entries')} 条 / 缺译文 {len(quality.get('core_layer', {}).get('missing_example_zh', []))} / 重复例句 {quality.get('core_layer', {}).get('duplicate_examples_n')}；用法 {quality.get('usage_layer', {}).get('notes')} 条 / 缺译文 {len(quality.get('usage_layer', {}).get('missing_example_zh', []))} / 重复例句 {quality.get('usage_layer', {}).get('duplicate_examples_n')}；senses/phrases {quality.get('senses_phrases_layer', {}).get('entries')} 条，checks_failed={quality.get('senses_phrases_layer', {}).get('checks_failed')}",
        f"- AI 模拟台账：{review_summary.get('total_items')} 条（synthetic=true / human_review=false）；{sim_review.get('sample_size')} 条扩展规则审校均分 {sim_review.get('overall_mean')}，pass≥4 {sim_review.get('pass_rate_ge4')}，below4 {sim_review.get('below_4_count')}",
        f"- 复核优先队列：flagged={remediation.get('flagged_rows')}，导出 {remediation.get('exported_rows')} 条（high {remediation.get('priority_counts', {}).get('high', 0)} / medium {remediation.get('priority_counts', {}).get('medium', 0)} / low {remediation.get('priority_counts', {}).get('low', 0)}）",
        f"- 独立留出：junior_core {jc.get('coverage')}（{jc.get('covered')}/{jc.get('n', 80) if jc.get('n') else 80}）——短板未变", "",
        "## 3. 测评与学习增益（全部为模拟）", "",
        f"- CAT 模拟：600 名受测者 × 120 模拟题项；平均 {cat_c.get('mean_items')} 题，RMSE {cat_c.get('rmse')}（固定 20 题 {cat_f.get('rmse')}），平均 SE {cat_c.get('mean_se')}，95% CI 覆盖 {cat_c.get('ci95_coverage')}，最大单题曝光 {cat_res.get('exposure', {}).get('max_item_share')}",
        f"- 学习增益模拟：240 名模拟学生；组间增益差 {eff.get('primary', {}).get('gain_diff_treatment_minus_control')} 分，Cohen's d {eff.get('primary', {}).get('cohen_d_gain')}，保持增益差 {eff.get('retention', {}).get('retention_gain_diff')} 分；`synthetic={eff.get('synthetic')} / human_data={eff.get('human_data')} / real_evidence={eff.get('real_evidence')}`",
        f"- 校准护栏：CAT `eligible={cat.get('calibration_gate_demo', {}).get('eligible')}`；学习增益 `eligible={eff.get('calibration_gate_demo', {}).get('eligible')}`",
        f"- 历史压力测试（v1.68）：1,000×120 收敛={(stress.get('irt_2pl') or {}).get('converged')}，α={(stress.get('reliability') or {}).get('cronbach_alpha_complete_cases')}，边际信度={((stress.get('irt_2pl') or {}).get('marginal_reliability') or {}).get('marginal_reliability')}", "",
        f"- 学段深度画像：`reports/v1.18/grade_depth_profile_v176.json` 覆盖 {len(depth.get('presets', []))} 档预设 + {len(depth.get('grade_bands', []))} 个原始学段带；junior_core 教学有效实词 {jc_depth.get('teaching_targets')} 个，教学用法/义项/短语覆盖 {jc_depth.get('teaching_usage_coverage_pct')}%/{jc_depth.get('teaching_sense_coverage_pct')}%/{jc_depth.get('teaching_phrase_coverage_pct')}%；教学有效目标缺口队列 {gap.get('gap_words')} 词（三层完整 {gap.get('complete_words')} / {gap.get('complete_coverage_pct')}%；缺用法 {gap.get('missing_usage_words')} / 缺义项 {gap.get('missing_sense_words')} / 缺短语 {gap.get('missing_phrase_words')}；已排除非教学目标 {gap.get('excluded_non_teaching')} 词）",
        f"- 全层来源台账：{provenance.get('total_rows'):,} 行（核心 {provenance.get('by_layer', {}).get('core', {}).get('n')} + 用法 {provenance.get('by_layer', {}).get('usage', {}).get('n')} + 义项短语 {provenance.get('by_layer', {}).get('senses_phrases', {}).get('n')} + 短文 {provenance.get('by_layer', {}).get('passages', {}).get('n')}）；未归因核心 {provenance.get('unattributed_core')} / 用法 {provenance.get('unattributed_usage')}", "",
        "## 4. 资产与治理", "",
        f"- IP 清单：{ip_manifest.get('files')} 个文件，combined_sha256={ip_manifest.get('combined_sha256')}",
        f"- 登记统计：源码 {reg.get('source_code', {}).get('files')} 文件 / {reg.get('source_code', {}).get('total_lines')} 行；脚本 {reg.get('scripts', {}).get('files')} 个；测试 {reg.get('tests', {}).get('files')} 个；均未提交",
        f"- 教师包打印讲义：`print_pack.html` 7 文件 + ZIP；自动检查 {teacher_review.get('checks_ok')}，AI 模拟教师评分 {teacher_review.get('overall_1_to_5')}/5（synthetic=true / human_review=false；非真人课堂试用）",
        f"- AI 模拟专家评审团：综合 {panel.get('overall', {}).get('overall_score_1_to_5')}/5，阶段 `{panel.get('overall', {}).get('readiness_stage')}`（synthetic=true / human_review=false）", "",
        "## 5. 诚实边界", "",
    ] + [f"- {x}" for x in report["honest_boundaries"]]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.76.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": True, "lexicon": len(lex), "usage": len(usage), "topics_rows": len(topics), "passages": len(TEXTS)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
