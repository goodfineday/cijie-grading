# -*- coding: utf-8 -*-
"""v1.98 项目健康总览：四层词量口径、词族归一、动态参考线、双目标、螺旋/配额、负荷门控、主题矩阵与验证状态。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v198 import build_learning_pack_v198  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"
checks: list[dict] = []


def chk(name: str, ok: bool, detail=None) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": "" if detail is None else str(detail)[:400]})


def load(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v198.json")
    build = load("learning_app_build_v198.json")
    e2e = load("pwa_e2e_v198.json")
    hg = load("history_guard_v198.json") if (R / "history_guard_v198.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v198.json")
    pack = build_learning_pack_v198()

    chk("version_1_94_0", cijie.__version__ == "1.98.0", cijie.__version__)
    html_file = ROOT / "dist" / "cijie-learning-loop-v1.98.html"
    chk("html_exists", html_file.is_file() and html_file.stat().st_size == build["html_bytes"], html_file.stat().st_size if html_file.is_file() else 0)
    chk("html_hash", hashlib.sha256(html_file.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 137 and audit["failed"] == 0, f"{audit['passed']}/{audit['total']}")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 19 and e2e["failed"] == 0, f"{e2e['passed']}/{e2e['total']}")
    chk("history_guard", hg.get("ok") is True and hg.get("passed", 0) == hg.get("total", 0), f"{hg.get('passed')}/{hg.get('total')}")
    chk("pack_version", pack["version"] == "1.98.0" and pack["schema"] == "cijie-learning-pack-v198-1.0", pack["version"])
    chk("eight_stages", list(pack["stage_course_packs"].keys()) == list(pack["stage_advanced_packs"].keys())
        and len(pack["stage_course_packs"]) == 8, list(pack["stage_course_packs"].keys()))
    chk("content_words_5600", pack["course_summary"]["total_course_words"] == 5600 and pack["course_summary"]["total_weeks"] == 267,
        pack["course_summary"]["total_course_words"])
    chk("four_layer_targets", vol["total_words"] == 5600 and vol["total_word_families"] == 5083
        and vol["total_family_equivalent_words"] == 5341 and vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in vol["stages"]] == [205, 490, 777, 935, 2005, 3425, 4343, 5858]
        and [s["family_equivalent_total"] for s in vol["stages"]] == [205, 487, 769, 922, 1933, 3204, 4036, 5341]
        and [s["word_families_cumulative"] for s in vol["stages"]] == [150, 387, 632, 767, 1728, 2979, 3793, 5083],
        {"words": vol["total_words"], "families": vol["total_word_families"]})
    chk("function_spiral_258", vol["function_word_spiral"]["policy"]["introduce_quota_by_stage"] ==
        {"primary_low": 55, "primary_mid": 45, "primary_high": 37, "bridge": 18, "junior": 50, "senior": 20, "cet4": 18, "cet6": 15}
        and [s["function_words_cumulative"] for s in vol["stages"]] == [55, 100, 137, 155, 205, 225, 243, 258]
        and vol["function_word_inventory"]["total_unique_words"] == 258, vol["function_word_inventory"]["total_unique_words"])
    chk("phrase_quota_1000", vol["phrase_quota_policy"]["total_required_target"] == 1000
        and vol["phrase_inventory"]["total_phrase_entries"] == 1034
        and vol["phrase_inventory"]["unique_phrases_with_supplement"] == 1475, vol["phrase_quota_policy"]["total_required_target"])
    refs = {t["key"]: t for t in vol["reference_attainment_v198"]["targets"]}
    chk("reference_lines_10", len(refs) == 10
        and refs["cet4_official"]["reached_headword_equivalent"]["stage_week"] == 29
        and refs["cet6_official"]["reached_headword_equivalent"]["stage_week"] == 36
        and refs["cet6_official"]["family_reached_within_course"] is False, list(refs))
    chk("dual_targets_and_load", vol["dual_target_policy"]["stage_targets"]["cet6"]["production_range"] == [2800, 3200]
        and vol["learning_load_policy"]["accelerated_mode_default"] is False
        and vol["age_gate_policy"]["recommended_min_age_by_stage"]["cet4"] == 16,
        vol["dual_target_policy"]["stage_targets"]["cet6"])
    tm_rows = vol["theme_matrix_v198"]["by_stage"]
    resolved_share = sum(x["general_or_unlabeled"] for x in tm_rows.values()) / 5600 * 100
    lexicon_share = sum(x["lexicon_general_share_pct"] * s["total_words"] for s, x in zip(vol["stages"], tm_rows.values())) / 5600
    chk("theme_matrix_audit", abs(resolved_share - 60.4) <= 0.5 and abs(lexicon_share - 68.1) <= 0.5,
        {"resolved": round(resolved_share, 1), "lexicon": round(lexicon_share, 1)})
    chk("synthetic_panel_6", vol["synthetic_teacher_panel"]["reviewer_count"] == 6
        and vol["synthetic_teacher_panel"]["synthetic"] is True and vol["synthetic_teacher_panel"]["human_review"] is False,
        vol["synthetic_teacher_panel"]["reviewer_count"])
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in vol["stages"]),
        {s["stage"]: s["position_label"] for s in vol["stages"]})
    chk("pathways_4", len(vol["grade_pathways"]) == 4, [p["code"] for p in vol["grade_pathways"]])
    chk("mastery_adjusted", all(s.get("mastery_adjusted_target", {}).get("stable_content_words_target") == round(s["cumulative_words"] * 0.85) for s in vol["stages"]),
        [s["mastery_adjusted_target"]["stable_content_words_target"] for s in vol["stages"]])
    chk("pos_balanced", vol["stages"][0]["pos"].get("verb") == 28 and vol["stages"][0]["pos"].get("adj") == 28
        and vol["stages"][0]["pos"].get("noun") == 94 and vol["stages"][1]["pos"].get("verb") == 42
        and vol["stages"][2]["pos"].get("verb", 0) >= 30,
        [vol["stages"][i]["pos"] for i in range(3)])
    chk("first_week_pos_diverse", all(s.get("first_week_pos_count", 0) >= 3 for s in vol["stages"]),
        {s["stage"]: s["first_week_pos_count"] for s in vol["stages"]})
    chk("readers_precheck", pack["reader_precheck_summary"]["flagged"] == 0
        and pack["reader_precheck_summary"]["readers"] == 267 and pack["audio_manifest_summary"]["rows"] == 11483,
        pack["reader_precheck_summary"]["readers"])
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.98.0"
        and len(pack["pwa_contract"]["icons"]) == 2, pack["pwa_contract"]["cache_name"])
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v198_state_"
        and pack["storage_contract"]["profiles_key"] == "cijie_learning_loop_v192_profiles"
        and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True,
        pack["storage_contract"]["local_storage_prefix"])
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and vol.get("synthetic") is True,
        {"pack": pack.get("synthetic"), "vol": vol.get("synthetic")})
    spv = vol.get("spelling_variant_accounting_v198") or {}
    chk("spelling_variants_30", spv.get("groups_total") == 30 and spv.get("variants_removed_from_course_pools") == 26
        and {"mould", "plough", "catalogue"} <= set(spv.get("removed_words") or []),
        {"groups": spv.get("groups_total"), "removed": spv.get("variants_removed_from_course_pools")})
    bpp = vol.get("primary_start_bridge_pack_v198") or {}
    chk("start_bridge_150", bpp.get("word_count") == 150 and (bpp.get("after_bridge") or {}).get("content_words") == 640
        and (bpp.get("after_bridge") or {}).get("headword_equivalent") == 777
        and (bpp.get("after_bridge") or {}).get("family_equivalent") == 769,
        {"words": bpp.get("word_count"), "after": bpp.get("after_bridge")})
    cetbp = {b.get("code"): b for b in (vol.get("cet_bridge_packs_v198") or [])}
    chk("cet_bridge_packs", set(cetbp) == {"cet4_bridge_optional", "cet6_bridge_optional"}
        and cetbp["cet4_bridge_optional"]["new_word_count"] == 9
        and cetbp["cet4_bridge_optional"]["family_review_count"] == 111
        and cetbp["cet4_bridge_optional"]["after_bridge"]["family_equivalent"] == 4044
        and cetbp["cet4_bridge_optional"]["after_bridge"]["residual_family_gap"] == 103
        and cetbp["cet4_bridge_optional"]["reference_line_positioning"] == "near_reference_line_not_full_coverage"
        and cetbp["cet6_bridge_optional"]["new_word_count"] == 8
        and cetbp["cet6_bridge_optional"]["family_review_count"] == 77
        and cetbp["cet6_bridge_optional"]["after_bridge"]["family_equivalent"] == 5348
        and cetbp["cet6_bridge_optional"]["after_bridge"]["residual_family_gap"] == 70,
        list(cetbp))
    sp_core = pack["stage_course_packs"]
    sp_adv = pack["stage_advanced_packs"]
    fw_cards = sum(len(w.get("function_words") or []) for sp in (sp_core, sp_adv) for s in sp for w in sp[s]["weeks"])
    ph_cards = sum(len(w.get("phrase_supplement") or []) for sp in (sp_core, sp_adv) for s in sp for w in sp[s]["weeks"])
    chk("support_content_attached", fw_cards == 258 and ph_cards == 441
        and sum((sp_core[s].get("function_word_pack") or {}).get("count", 0) for s in sp_core) == 258
        and sum((sp_core[s].get("phrase_supplement_pack") or {}).get("count", 0) for s in sp_core) == 441,
        {"function_word_week_cards": fw_cards, "phrase_supplement_week_cards": ph_cards})
    ls = vol.get("load_simulation_v198") or {}
    full_vals = {k: (v.get("full_learning") or {}).get("steady_peak_daily_minutes") for k, v in (ls.get("by_stage") or {}).items()}
    chk("load_full_scenario", len(full_vals) == 8 and all(v is not None for v in full_vals.values())
        and ls.get("all_fit_full_daily_cap") is False
        and all((v.get("full_learning") or {}).get("recommended_weekly_new_words_for_full_cap") for v in ls["by_stage"].values()),
        {"full_peak": full_vals, "all_fit_full": ls.get("all_fit_full_daily_cap")})
    od = (vol.get("ordering_policy") or {}).get("diagnostics") or {}
    chk("ordering_diagnostics_present", len((od.get("by_stage") or {})) == 8
        and all(x.get("first_week_below_stage_avg") is False for x in od["by_stage"].values())
        and od.get("total_adjacent_later_easier_pairs") == 0, od.get("total_adjacent_later_easier_pairs"))
    ssr = vol.get("stage_structure_report_v198") or {}
    sst = ssr.get("totals") or {}
    chk("stage_structure_four_books", sst.get("course_covered_words") == 5600 and sst.get("band_new_words") == 2428
        and sst.get("gap_fill_words") == 1526 and sst.get("review_words") == 1646 and sst.get("band_new_pct") == 43.4
        and sst.get("kpi_mode") == "descriptive_only" and sst.get("hard_kpi_active") is False
        and set(sst.get("stages_below_legacy_kpi") or []) == {"junior", "senior", "cet4", "cet6"}, sst)
    cal = vol.get("calendar_normalization_v198") or {}
    ca = cal.get("school_sync_calendar_audit") or {}
    chk("calendar_normalization", cal.get("modes", {}).get("school_sync", {}).get("years_by_base", {}).get("school_calendar_36") == 14.5
        and cal.get("modes", {}).get("standard_sustainable", {}).get("years_by_base", {}).get("self_study_48") == 9.71
        and cal.get("modes", {}).get("accelerated_sprint", {}).get("years_by_base", {}).get("all_year_52") == 5.13
        and ca.get("real_school_college_weeks_reference") == 522 and ca.get("school_sync_weeks") == 522
        and ca.get("excess_weeks_vs_reference") == 0 and ca.get("exceeds_real_school_calendar") is False
        and ca.get("aligned_with_real_school_calendar") is True
        and ca.get("bridge_weeks_counted") == 0 and ca.get("college_weeks") == 90, ca)
    tm7 = (vol.get("topic_multilabel_v198") or {}).get("by_stage") or {}
    phc = vol.get("primary_high_cleanup_v198") or {}
    chk("primary_cleanup_and_topic", phc.get("child_eligible_pct") == 87.2 and phc.get("minimum_replacements_for_95pct") == 20
        and len(phc.get("words_for_review") or []) == 32 and tm7.get("junior", {}).get("general_primary_share_pct") == 58.2
        and tm7.get("junior", {}).get("general_target_status") == "needs_manual_review"
        and phc.get("productive_core_count") == 218 and phc.get("receptive_only_count") == 27
        and phc.get("defer_to_bridge_count") == 5 and phc.get("academic_or_formal_effective_pct") == 0.0
        and phc.get("meets_productive_target") is True and phc.get("meets_recognition_target") is True
        and (vol.get("topic_multilabel_v198") or {}).get("policy", {}).get("general_share_target_pct") == 50.0,
        {"cleanup": phc.get("minimum_replacements_for_95pct"), "general": tm7.get("junior", {}).get("general_primary_share_pct")})
    html_txt = html_file.read_text(encoding="utf-8") if html_file.is_file() else ""
    chk("v198_panels_rendered", all(k in html_txt for k in (
        "学段结构四本账：覆盖 / 带位新增 / 前置补漏 / 循环复习（v1.98 新增）",
        "学年口径折算与学校同步审计（v1.98 新增）",
        "小学高适龄性清理清单（v1.98 新增）",
        "主题多标签初筛与 general 目标（v1.98 新增）",
        "v1.98 诊断入口 / 校历校准 / 带位纯度天花板 / 文本覆盖率",
        "读前支撑词")), "panels")
    dp = (vol.get("diagnostic_entry_plans_v198") or {}).get("by_stage") or {}
    chk("diagnostic_entry_plans", dp.get("junior", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 626
        and dp.get("cet4", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 387
        and dp.get("cet6", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 515
        and dp.get("junior", {}).get("profiles", {}).get("school_baseline", {}).get("known_skip_words") == 394,
        {k: v.get("profiles", {}).get("school_baseline", {}).get("effective_new_words") for k, v in dp.items()})
    bf = vol.get("band_purity_feasibility_v198") or {}
    chk("band_purity_feasibility", bf.get("cet6_g7_supply_words") == 588 and bf.get("cet6_supply_only_ceiling_pct") == 39.2
        and bf.get("total_ceiling_band_new_words") == 4227 and bf.get("total_ceiling_pct") == 75.5
        and bf.get("infeasible_legacy_kpis") == ["cet6"]
        and (bf.get("by_stage") or {}).get("cet6", {}).get("legacy_kpi_feasible_under_ceiling") is False,
        {"cet6": bf.get("cet6_supply_only_ceiling_pct"), "total": bf.get("total_ceiling_pct")})
    tc = (vol.get("text_coverage_v198") or {}).get("by_stage") or {}
    chk("text_coverage_audit", tc.get("primary_low", {}).get("coverage_pct") == 65.2
        and tc.get("primary_high", {}).get("coverage_pct") == 90.6
        and tc.get("junior", {}).get("coverage_pct") == 96.5
        and tc.get("cet6", {}).get("coverage_pct") == 98.0
        and set((vol.get("text_coverage_v198") or {}).get("stages_below_target") or []) == {"primary_low", "primary_mid", "primary_high", "bridge", "cet4"}
        and all("support_glossary_v198" in wk for s in pack["stage_course_packs"] for wk in pack["stage_course_packs"][s]["weeks"]),
        {k: v.get("coverage_pct") for k, v in tc.items()})
    pht = vol.get("primary_high_tier_v198") or {}
    chk("primary_high_three_tier", pht.get("productive_core_count") == 218 and pht.get("receptive_only_count") == 27
        and pht.get("defer_to_bridge_count") == 5 and pht.get("register_override_count") == 10
        and pht.get("recognition_age_appropriate_pct") == 98.0 and pht.get("academic_or_formal_effective_pct") == 0.0
        and pht.get("meets_productive_target") is True, {k: pht.get(k) for k in ("productive_core_count", "receptive_only_count", "defer_to_bridge_count")})

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v198-1.0", "version": "1.98.0", "kind": "project_health_v198",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "stages": list(pack["stage_course_packs"].keys()), "total_course_words": 5600, "total_weeks": 267,
           "total_word_families": 5083, "total_equivalent_words": 5858, "total_family_equivalent_words": 5341,
           "function_words_total_unique": 258, "phrase_entries_total": 1034, "phrase_required_total": 1000,
           "spelling_variant_groups": 30, "support_function_word_cards": 258, "support_phrase_cards": 441,
           "cet6_family_equivalent_after_bridge": 5349, "all_fit_full_daily_cap": False,
           "html": build["html_path"], "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
           "pwa_cache": "cijie-pwa-v1.98.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
           "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           "synthetic": True, "human_review": False, "real_student_data": False,
           "checks": checks}
    (R / "project_health_v198.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fam_cum = " / ".join(f"{s['word_families_cumulative']:,}" for s in vol["stages"])
    eq_cum = " / ".join(f"{s['total_equivalent_words']:,}" for s in vol["stages"])
    feq_cum = " / ".join(f"{s['family_equivalent_total']:,}" for s in vol["stages"])
    content_cum = " / ".join(f"{s['cumulative_words']:,}" for s in vol["stages"])
    quota_seq = "/".join(str(v) for v in vol["function_word_spiral"]["policy"]["introduce_quota_by_stage"].values())
    func_cum_seq = "→".join(str(s["function_words_cumulative"]) for s in vol["stages"])
    pq = vol["phrase_quota_policy"]
    phrase_seq = "/".join(str(v) for v in pq["policy"]["required_target_by_stage"].values())
    mastery_seq = " / ".join(f"{s['mastery_adjusted_target']['stable_content_words_target']:,}" for s in vol["stages"])
    ref_rows_md = "\n".join(
        f"| {t['label']} | {t['target']:,} | " +
        (f"{t['reached_headword_equivalent']['stage_name_zh']} 第 {t['reached_headword_equivalent']['stage_week']} 周" if t.get('reached_headword_equivalent') else "课程末未到达") + " | " +
        (f"{t['reached_family_equivalent']['stage_name_zh']} 第 {t['reached_family_equivalent']['stage_week']} 周" if t.get('reached_family_equivalent') else f"课程末未到达（差 {t.get('family_gap_at_course_end')}）") + " |"
        for t in vol["reference_attainment_v198"]["targets"]
    )
    health_md = f"""# 词阶 CiJie 项目健康报告（v1.98.0）

> 版本 `1.98.0`（2026-12-30）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标、官方考试大纲或标准化测评。

## 总览

- 主词库 15,753 词；八学段课程仍为 **5,600 内容词目 / 267 个加速自学周**（150/240/250/140/1,020/1,400/900/1,500），拼写变体归并后在同池顺延补位。
- **四层词量口径**：
  - 内容词目累计：{content_cum}；
  - 词族累计：{fam_cum}（5,600 内容词目 = 5,083 词族；595 个派生词目并入基础词，另 78 个仅含派生词的词族整词先学）；
  - 内容词目等效（内容词目 + 功能词/封闭类）：**{eq_cum}**；
  - 词族等效（词族 + 功能词）：**{feq_cum}**，最接近官方“派生词不单列”统计。
- 功能词按学段螺旋首次引入 {quota_seq}（累计 {func_cum_seq}），并校正为词库 grade_band 窗口内 258/258 对齐。
- 短语必学配额 {pq['total_required_target']} 条（{phrase_seq}），词卡既有短语 {pq['total_actual_entries']} 条 + 自有短语补充 {pq['total_supplement_added']} 条 = {pq['total_unique_available']} 条可用。
- 稳定掌握目标（累计内容词 × 0.85，规划假设）：{mastery_seq}。
- 单文件：`dist/cijie-learning-loop-v1.98.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.98/`，缓存 `cijie-pwa-v1.98.0`；单文件与 PWA 共用同一份学习包数据。

## 动态参考达标线（首次到达周次：内容词目等效 / 词族等效）

| 参考线 | 目标 | 内容词目等效 | 词族等效 |
|---|---:|---|---|
{ref_rows_md}

- **课程走完 ≠ 学段达标**：课程走完指基础段+提升段学完；参考线由逐周累计动态计算，家长报告默认先显示词族等效，再并列内容词目等效。
- 定位：小学出口 777/769 位于义教二级 605–805 约 86%/82% 的区间上部（不是满配上限）；初中 2,005/1,933 接近三级+满配 2,000；高中 3,425/3,204 词族口径对齐选择性必修上限；CET-4 4,343/4,036；CET-6 5,858/5,341（词族口径相对 5,418 差 -77 / -1.4%）。

## v1.98 治理要点（新增）

- **诊断驱动入口方案**：每张词卡有学习角色，展示层使用可读别名：`first_time/enrichment -> on_band_new`、`gap_fill -> below_band_1`、`review -> below_band_2plus`。低带词先经起点诊断：已会跳过（diagnostic_known_skip），不会的 below_band_1 进补漏包、below_band_2plus 进复习检测。按规划假设 school_baseline（低1带 60% 已会、低2带+ 80% 已会）：初中实际新学 626 词（可跳过 394）、高中 830、CET-4 387（可跳过 338）、CET-6 515（可跳过 472）；零起点档案下才分别按 1,020/1,400/900/1,500 全量处理。以上已会比例为 synthetic 规划假设，应用需用真实诊断结果替换。
- **学校同步校历校准为 522 周**：v1.97 的 630 周 = 小学 216 + 衔接 18 + 初中 108 + 高中 108 + 大学 180；v1.98 衔接段 18 周不占正式校历（可选暑期/嵌入初中前 18 周），大学段改为 CET-4 36 周 + CET-6 54 周 = 90 周，总周数 = 522（14.5 学年，36 周/年），与参考线 `excess_weeks=0` 对齐；五四制同为 522 周。school_sync 周新词按 school_baseline 新学词计算：小学 2.1/3.3/3.5，衔接按 18 周 7.8，初中 5.8，高中 6.8，CET-4 10.8（含复习检测约 12.7），CET-6 9.5（含复习检测约 12.5），全部不超过可持续建议值。标准可持续 466 周约 12.94 学年，加速 267 周约 7.42 学年（36 周制）仍保留。
- **带位纯度降为描述指标 + 数学可行性天花板**：5,600 词的带位分布为 G1 256 / G2 349 / G3 1,467 / G4 1,101 / G5 1,051 / G6 788 / G7 588。即使忽略预设、排序、主题约束任意重排，带位新增总数上限 4,227/5,600（75.5%）；**CET-6 目标带位 G7 只有 588 个词，带位纯度上限 39.2%，旧 50% KPI 数学上不可达**；初中/高中/CET-4 理论上界分别为 100.0%/75.1%/87.6%。因此 v1.98 将带位纯度从硬 KPI 改为 `kpi_mode=descriptive_only`，改用诊断后新学占比、适龄/适级率、文本覆盖率与真实试点保持率。
- **小学高 250 词三层处理与 register 误标修正**：不机械替换 20 词，而是分为产出核心 218（child-eligible，要求四维掌握）、认读扩展 27（time/life/way/thing 等高频抽象词只要求认读/听辨）、后移衔接 5（quite/whole/perhaps/rather/however 标记后移到衔接段，本版不改冻结词库）。产出适龄率 100%、认读适龄率 98.0%、学术/正式语体有效占比 0.0%。主题矩阵原报 4.0% academic/formal 是 10 个具体名词（butterfly/playground/restaurant/vegetable/chocolate/expensive/strawberry/classroom/watermelon/supermarket）的 register 误标；课程统计层覆写为 everyday/school，不写回冻结词库。
- **文本覆盖率审计与读前支撑词**：按“累计内容词 + 累计功能词”统计每周读本/例句运行词覆盖率：小学低 65.2%、小学中 80.0%、小学高 90.6%、衔接 91.9%、初中 96.5%、高中 97.2%、CET-4 97.7%（考试段目标 98%）、CET-6 98.0%。低龄段裸覆盖率低于 95% 已如实标为 `stages_below_target`，并为 267 周读本各生成最多 12 个越级词的读前中文支撑词表（不计入 5,600 词量口径）；v1.99 再评估简化早期读本/例句。
- **主题多标签初筛与 general 目标**：按自有规则给每学段补充最多 3 个二级主题标签（初筛不写回词库）；初中多标签占 5.2%，general 仍占 58.2%（bridge 53.6%、高中 61.1%、CET-4 66.4%、CET-6 68.4%），均标 `needs_manual_review`，目标 general ≤ 50%，待真人教研逐条确认。
- 单文件：`dist/cijie-learning-loop-v1.98.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）；PWA `dist/cijie-pwa-v1.98/`，缓存 `cijie-pwa-v1.98.0`。
- 学习应用审计 **137/137**、真实浏览器 E2E **19/19**、历史守卫 {hg.get('passed')}/{hg.get('total')}、项目健康 {passed}/{len(checks)}。

## 双目标、负荷封顶与年龄门控

- 认读/产出双目标（规划假设）：150/[60,90]、390/[150,220]、640/[300,400]、780/[400,500]、1,800/[900,1,100]、3,200/[1,600,1,900]、4,100/[2,200,2,500]、5,600/[2,800,3,200]。
- 每日总时长封顶：15/20/25/25/30/35/35/40 分钟；每周总分钟封顶：75/100/125/125/150/175/175/200；加速模式默认不开启；小学低/中加速需监护人确认。
- 年龄门控建议：5/8/10/11/12/15/16/18 岁；低于建议或跳前置时提示并由家长/教师确认，不做永久硬封锁。

## 主题适龄矩阵与待办

- 课程词中 theme 为 general/未标注的占比：词库原值 **68.1%**（小学低 32.0% → 六级 78.3%）→ 规则初筛后 **60.4%**（小学低 31.3% → 六级 68.4%）；仍为 AI 规则结果（synthetic=true / human_review=false），不写回冻结词库，后续版本继续补主题多标签、中文文化表达标签并做真人抽检。
- 中国文化表达不另造封闭词表，优先在既有主题（food/nature/arts/family/history/society/festival 等）中通过原创例句、读本与输出任务承载。

## 路径估算与 AI 模拟教研面板

- `compute_pathway_plan_v198()` 支持起始学段、目标学段、已掌握词抵扣、加速/学校同步与年龄门控；示例：初中→CET-6 抵扣 300 词、加速模式总周数 178。
- AI 模拟教研面板 6 个角色（小学/初中/高中/四六级/儿童发展与负荷/语言测量与证据），全部标注 AI 模拟（synthetic=true / human_review=false），附共识与需真人复核清单。

## 验证

- 学习应用审计：**{audit['passed']}/{audit['total']}**。
- 项目健康检查：**{passed}/{len(checks)}**。
- 真实浏览器 E2E（桌面 Edge 无头）：**{e2e['passed']}/{e2e['total']}**，覆盖 Service Worker、缓存 `cijie-pwa-v1.98.0`、v1.98 状态键、v1.85 旧键迁移、自动快照/恢复、损坏恢复、14 天洞察、离线回退与 v1.98 面板渲染。
- 历史守卫：{hg.get('passed')}/{hg.get('total')}（v1.92–v1.83 冻结 HTML 与报告哈希固定，v1.93 冻结进入 v1.98 基线）。

## 边界

全部内容为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据 0、真人教师评分 0、人工复核 0；仍需真人教师复核、真实学生试点与真实手机浏览器矩阵。四六级量级仅作常见备考参考；2016 年四六级大纲词表共 5,418 个词目、六级词加星，本项目未复制官方词表；`cet4_core` / `cet6_core` 为自有累计预设。IPA 按用户要求暂不作为完全自有版权阻塞项；不宣称提分或绝对零法律风险。
"""
    (D / "PROJECT_HEALTH_v1.98.md").write_text(health_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 6.8 使用指南（v1.98.0）

## 打开方式

1. 打开 `dist/cijie-learning-loop-v1.98.html`（单文件离线），或按 `dist/cijie-pwa-v1.98/安装说明.txt` 部署/安装 PWA。
2. 首次使用建议完成 54 题起点诊断；它只是起点建议，不是标准化考试、不是词汇量测量，也不验证前置学段全部词汇，可从任意学段开始并用第 1 周补漏。
3. 每学段分「基础段」「提升段」两包。**课程走完 = 基础段 + 提升段，但课程走完 ≠ 学段达标**；参考达标线与缺口由动态参考线按周单列。

## 四层词量口径怎么读

- 内容词目：5,600 个可入课实词，累计 150→390→640→780→1,800→3,200→4,100→5,600。
- 词族：按自有 word_family_id 归并派生词，累计 {fam_cum}。
- 内容词目等效：内容词目 + 按学段螺旋首次引入的功能词，累计 {eq_cum}。
- 词族等效：词族 + 功能词，累计 {feq_cum}；对外报告默认先显示词族等效，再并列内容词目等效。
- 稳定掌握目标：累计内容词 × 0.85（128/332/544/663/1,530/2,720/3,485/4,760，规划假设，不是测评常模）。

## 学段定位、动态参考线与双目标

- 小学高：777/769 位于义教二级 605–805 约 86%/82% 的区间上部，不是满配上限；义教二级下限 605 在小学高第 8/9 周到达，上限 805 在小初衔接第 1/2 周到达。
- 初中：第 31/33 周到达三级 1,600，第 41/44 周到达三级+基础 1,800；出口 2,005/1,933 接近三级+满配 2,000（拔高出口词族口径差 67），距高中必修 2,100 参考线差 95/167。
- 高中：第 3/8 周到达必修 2,100，第 39/48 周到达选择性必修下限 3,000，第 47/56 周/四级第 1 周到达上限 3,200；选修提高 647 词默认 50 周（13 词/周，加速 26 周可选）为独立可选分支，四层口径内容词目等效 4,072、词族等效 3,791（词族口径距 4,000 差 209，不宣称达标）。
- CET-4：4,343/4,036（参考 4,147，四级第 29 周 / 六级第 4 周到达），可选 CET-4 衔接复习包新增 9 词并复习 111 个词族（补强后 4,044，剩余严格缺口 103）；CET-6：5,858/5,341（参考 5,418，六级第 36 周到达内容词目等效，词族口径课程末差 77），可选 CET-6 衔接复习包新增 8 词并复习 77 个词族（补强后 5,348，剩余严格缺口 70）。衔接复习包定位为参考线附近可选复习，不是官方词表逐词覆盖。
- 认读/产出双目标为规划假设（约为认读的 40%–55%，低龄更低），用于家长/教师设定要求，不是心理测量常模。

## 学制、节奏与负荷封顶

- 六三制/五四制 × 一年级/三年级起点四条路径；三年级起点出口 490 内容词目 / 484 词族 / 627 内容词目等效 / 621 词族等效；可选三年级起点衔接补强包 150 词（使用后 777/769，与一年级起点持平）。
- 三档节奏：学校同步 **522 周校准版**（小学 216 + 初中 108 + 高中 108 + 大学 90 = 522，14.5 学年；小初衔接 18 周不占正式校历，作为暑期/嵌入初中前 18 周；CET-4 36 周 + CET-6 54 周，按诊断基准周新学约 10.8 / 9.5 词）、自学默认标准可持续 466 周（约 12.94 学年 / 9.71 学年按 48 周）、加速 267 周（约 7.42 学年 / 5.13 学年按 52 周，仅显式可选，不是默认作业负担）。
- 每日总时长封顶 15/20/25/25/30/35/35/40 分钟，每周总时长封顶 75/100/125/125/150/175/175/200 分钟；小学低/中不默认加速，需监护人确认。
- 年龄门控建议 5/8/10/11/12/15/16/18 岁；低于建议或跳前置只提示并要求家长/教师确认，不永久硬封锁。
- 路径估算器支持已掌握词抵扣：如初中→CET-6 抵扣 300 词、加速模式总周数 178。

## 功能词螺旋、短语配额与练习

- 功能词 258 个按学段螺旋首次引入 {quota_seq}（累计 {func_cum_seq}），已校正为 grade_band 窗口内 258/258 对齐；后续两个学段 + 所在学段出口复习；低龄以听读/句型跟读为主，不要求孤立拼写。
- 短语必学配额 {pq['total_required_target']} 条（{phrase_seq}），词卡既有 {pq['total_actual_entries']} 条 + 项目自有补充 {pq['total_supplement_added']} 条；每周词性均匀交错，小学低/中/高首周均含名词、动词、形容词。v1.98 起每周页面直接展示“本周功能词螺旋”（累计 258 张）与“本周必学短语”（补充 441 条），可点击发音，不再只是清单里的数字；v1.98 起每周读本附“读前支撑词”（最多 12 个越级词中文提示，不计入 5,600 词量）；并新增诊断驱动入口方案（已会跳过/补漏/复习）、522 周校历校准、带位纯度数学天花板与描述化、小学高 218 产出核心 / 27 认读扩展 / 5 后移衔接三层处理（register 误标覆写 10 词）、文本覆盖率审计与主题多标签初筛面板。
- 负荷提示：简化场景（只看新词 + 间隔复习）全部学段通过；完整学习日（再加阅读/听说/拼写/错词/测评）多数中后学段会超出每日封顶，页面会如实标“超出”并给出“建议每周新词”，请按建议降速而不是硬撑。
- 练习与复习：认读/听辨/拼写/运用四维间隔掌握；4 级需跨至少 3 个不同日期成功；四维均 ≥3 为稳定、均为 4 为掌握。
- 本机记录：localStorage + IndexedDB 镜像 + 最近 5 份快照；状态键升级到 v1.98，档案/当前档案键保留 v1.92 名称，旧状态前缀自动迁移；换设备用导出/导入 JSON。

## 边界

`dist/cijie-learning-loop-v1.98.html` 全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟教研面板 6 角色不代表真人教师意见；不是官方课标或标准化测评；不宣称提分或绝对零法律风险；随包音频 0，朗读仅调用设备本地 speechSynthesis。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.98.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v198: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())