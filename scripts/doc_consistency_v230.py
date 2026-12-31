# -*- coding: utf-8 -*-
"""v2.3 文档/元数据/报告/数据契约一致性检查（四层口径、词族、功能词螺旋、拼写变体、短语补充、主题初筛、负荷模拟、出口与选修四层口径）。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402

R = ROOT / "reports" / "v1.18"
checks: list[dict] = []


def chk(name: str, ok: bool, detail=None) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": "" if detail is None else str(detail)[:300]})


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


def check(write: bool = False) -> dict:
    checks.clear()
    chk("version_1_94_0", cijie.__version__ == "2.3.0", cijie.__version__)
    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "2.3.0"' in py)
    chk("pyproject_desc", all(t in py for t in [
        "学习应用 7.3", "150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500", "267 个加速自学周",
        "11,483", "synthetic=true / human_review=false", "CET-4", "CET-6", "5,418", "5,858", "5,341",
        "258", "5,083", "1,000", "60.4", "68.1"]))
    chk("pyproject_package_data", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 2.3.0" in ci and "Version 2.0 keeps" in ci)
    chk("citation_tokens", all(t in ci for t in [
        "5,600 content words", "5,083 word families", "267 accelerated", "5,418", "CET-4", "CET-6",
        "human_review=false", "not an official curriculum", "5858", "5341", "60.4"]))
    zen = json.loads(_read(".zenodo.json"))
    zdesc = zen.get("description", "").replace(",", "")
    chk("zenodo", zen.get("version") == "2.3.0" and "Version 2.0 keeps" in zdesc and "5341" in zdesc and "5858" in zdesc)

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v2.3.0" in nt and "dist_data/cijie-2.3.0" in nt and "学习端 v2.3 产物新增" in nt)
    chk("notice_copy_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("notice_tokens", all(t in nt for t in [
        "小学低 150", "初中 1,020", "高中 1,400", "大学英语四级 CET-4", "大学英语六级 CET-6",
        "267 个加速自学周", "5,858", "5,341", "258", "1,058", "1,000", "144/144", "20/20",
        "synthetic=true / human_review=false", "真实学生数据 0"]))

    rd = _read("README.md")
    chk("readme_current", "> **v2.3 当前版本" in rd and "> **v1.93 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in [
        "八学段", "5,600 个内容词目", "5,083 词族", "267 个加速自学周", "5,858", "5,341", "258",
        "1,058", "1,000", "学习应用 7.3", "四层口径", "synthetic=true / human_review=false",
        "CET-4", "CET-6", "5,418", "144/144", "20/20"]))
    cl = _read("CHANGELOG.md")
    chk("changelog", "## [2.3.0]" in cl and "四层口径" in cl and "5,341" in cl and "144/144" in cl and "## [1.92.0]" in cl)
    rm = _read("docs/ROADMAP.md")
    chk("roadmap", "v2.3 更新" in rm and "v1.93 历史更新" in rm and "四层口径" in rm)
    mc = _read("docs/MODEL_CARD.md")
    dc = _read("docs/DATA_CARD.md")
    chk("model_data_card", "（v2.3）" in mc and "v2.3 当前版本" in mc and "（v2.3）" in dc and "v2.3 当前版本" in dc)
    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk", "v2.3 更新" in sdk and "build_learning_pack_v230" in sdk and "2.3.0" in sdk
        and "learning_loop_v230" in sdk and "spelling_variants" in sdk and "compute_pathway_plan_v230" in sdk)
    lex = _read("docs/LEXICON.md")
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("lexicon_grade", "v2.3 更新" in lex and "v2.3 更新" in ga and "LEARNING_LOOP_v2.3.md" in ga
        and "5,341" in ga and "cet4_core" in ga)

    doc = _read("docs/LEARNING_LOOP_v2.3.md")
    chk("learning_doc_tokens", all(t in doc for t in [
        "150", "240", "250", "140", "1,020", "1,400", "900", "1,500", "267 周", "5,083", "5,341",
        "5,858", "205", "490", "777", "935", "2,005", "3,425", "4,343", "258", "1,058", "1,000",
        "5,418", "647 词", "68.1", "60.4", "55/45/37/18/50/20/18/15", "synthetic=true / human_review=false"]))
    chk("learning_doc_no_stale", "共 175 周" not in doc and "181 周" not in doc and "665 词" not in doc)
    un = _read("docs/UPGRADE_NOTES_v2.3.md")
    chk("upgrade_notes_tokens", all(t in un for t in [
        "v2.3", "四层口径", "词族", "5,083", "5,341", "144/144", "20/20", "synthetic=true / human_review=false"]))
    hp = _read("docs/PROJECT_HEALTH_v2.3.md")
    chk("health_doc_tokens", all(t in hp for t in [
        "v2.3.0", "5,858", "5,341", "5,083", "258", "1094", "1475", "1000", "5,600", "267",
        "144/144", "20/20", "synthetic=true / human_review=false"]))
    rp = _read("reports/v1.18/RELEASE_REPORT_v2.3.0.md")
    chk("release_report_tokens", all(t in rp for t in [cijie.__version__, str(_j("learning_app_build_v230.json")["html_bytes"]), "144/144", "20/20", "5,341", "1,000"]))
    tp = _read("reports/v1.18/SYNTHETIC_TEACHER_PANEL_v2.3.md")
    chk("panel_doc_tokens", all(t in tp for t in ["AI 模拟", "synthetic=true / human_review=false", "小学", "初中", "高中", "CET", "需真人复核"]))

    pack = _j("learning_pack_v230.json")
    build = _j("learning_app_build_v230.json")
    audit = _j("learning_app_audit_v230.json")
    vol = _j("curriculum_volume_v230.json")
    health = _j("project_health_v230.json")
    chk("pack_schema", pack["schema"] == "cijie-learning-pack-v230-1.0" and pack["app_schema"] == "cijie-learning-app-v230-1.0" and pack["version"] == "2.3.0")
    chk("volume_schema", vol["schema"] == "cijie-curriculum-volume-v230-1.0" and vol["total_words"] == 5600 and vol["total_weeks"] == 267)
    chk("build_hash_present", build["html_sha256"] in nt and build["html_sha256"] in rd and build["html_sha256"] in cl
        and build["html_sha256"] in doc and build["html_sha256"] in un)
    chk("html_file_hash", hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v2.3.html").read_bytes()).hexdigest() == build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 144 and audit["failed"] == 0, audit.get("passed"))
    e2e = _j("pwa_e2e_v230.json")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 20 and e2e["failed"] == 0, e2e.get("passed"))
    chk("health_all", health["ok"] and health["passed"] == health["total"] and health["audit"] == "144/144" and health["e2e"] == "20/20")
    dd = ROOT / "dist_data" / "cijie-2.3.0"
    chk("dist_data_present", (dd / "manifest.json").is_file() and (dd / "stage_packs" / "manifest.json").is_file())
    if (dd / "manifest.json").is_file():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_version", m.get("lexicon_version") == "2.3.0" and sp.get("version") == "2.3.0", [m.get("lexicon_version"), sp.get("version")])
        chk("dist_data_notice_sync", (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        chk("dist_data_notice_current", "当前发行版：v2.3.0" in (dd / "NOTICE").read_text(encoding="utf-8"))
    tpl = _read("src/cijie/templates/learning_loop_v230.html")
    eng = _read("src/cijie/learning_loop_v230.py")
    chk("no_stale_template", "共 175 周" not in tpl and "181 周" not in tpl and "665 词" not in tpl
        and "第 10 周" not in tpl and "5,088" not in tpl and "5,346" not in tpl)
    chk("engine_boundary", "synthetic" in eng and "human_review" in eng and "spelling_variants" in eng
        and "load_simulation_v230" in eng and "phrase_supplement_v230" in eng
        and "REFERENCE_TARGETS_v230" in eng and "compute_pathway_plan_v230" in eng and "595 个派生词目" in eng)

    stages = vol["stages"]
    chk("four_layer_targets", vol["total_words"] == 5600 and vol["total_word_families"] == 5083
        and vol["total_family_equivalent_words"] == 5341 and vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in stages] == [205, 490, 777, 935, 2005, 3425, 4343, 5858]
        and [s["family_equivalent_total"] for s in stages] == [205, 487, 769, 922, 1933, 3204, 4036, 5341]
        and [s["word_families_cumulative"] for s in stages] == [150, 387, 632, 767, 1728, 2979, 3793, 5083])
    spiral = vol["function_word_spiral"]
    chk("function_words_258", spiral["total_unique_words"] == 258 and len(vol["function_word_inventory"]["words"]) == 258
        and spiral["cumulative_introduced_by_stage"] == {"primary_low": 55, "primary_mid": 100, "primary_high": 137, "bridge": 155, "junior": 205, "senior": 225, "cet4": 243, "cet6": 258}
        and spiral["policy"]["introduce_quota_by_stage"] == {"primary_low": 55, "primary_mid": 45, "primary_high": 37, "bridge": 18, "junior": 50, "senior": 20, "cet4": 18, "cet6": 15}
        and spiral["grade_band_alignment"]["late_beyond_window_count"] == 0)
    chk("function_words_primary_low_head", spiral["introduced_by_stage"]["primary_low"][:6] == ["hello", "hi", "goodbye", "please", "thank", "thanks"])
    sv = vol["spelling_variant_accounting_v230"]
    chk("spelling_variants", sv["groups_total"] == 30 and sv["variants_removed_from_course_pools"] == 26
        and len(sv["removed_words"]) == 26 and {"colour", "centre", "theatre", "practise", "defence", "mould", "plough", "catalogue"} <= set(sv["removed_words"]))
    fo = vol["family_ordering_v230"]
    chk("family_ordering", fo["families_reordered"] == 44 and fo["within_stage_position_fixes"] == 44
        and fo["remaining_violations"] == 36 and fo["cross_stage_deferred_count"] == 35
        and len(fo["cross_stage_deferred_examples"]) == 12 and fo["whole_word_first_only_family_count"] == 78
        and fo.get("anchor_preview_count", 0) > 0)
    ph = vol["phrase_inventory"]
    psup = vol["phrase_supplement_v230"]
    pq = vol["phrase_quota_policy"]
    chk("phrases_1058_quota_1000", ph["total_phrase_entries"] == 1094 and ph["unique_phrases"] == 1094
        and pq["total_required_target"] == 1000 and pq["total_actual_entries"] == 1094
        and pq["total_supplement_added"] == 381 and pq["total_unique_available"] == 1475
        and psup["total_supplement_added"] == 381 and psup["all_required_targets_fit"] is True
        and all(x.get("fits_required_target") is True for x in psup["by_stage"].values())
        and {k: x["supplement_added"] for k, x in psup["by_stage"].items()}["senior"] == 73
        and {k: x["supplement_added"] for k, x in psup["by_stage"].items()}["cet4"] == 140
        and {k: x["supplement_added"] for k, x in psup["by_stage"].items()}["cet6"] == 168)
    ls = vol["load_simulation_v230"]
    chk("load_simulation", ls["all_fit_daily_cap"] is True and ls["all_fit_weekly_cap"] is True
        and ls.get("all_fit_full_daily_cap") is False and ls.get("all_fit_full_weekly_cap") is False
        and "weekly_cap_basis" in ls["assumptions"] and len(ls["by_stage"]) == 8
        and all("full_learning" in x and "recommended_weekly_new_words_for_full_cap" in x["full_learning"] for x in ls["by_stage"].values()))
    jd = vol["junior_exit_dual_track_v230"]
    chk("junior_dual_track", jd["standard_exit_reference_lines"] == {"junior_3": 1600, "junior_3plus_base": 1800}
        and jd["enriched_exit"]["content_words"] == 1800 and jd["enriched_exit"]["word_families"] == 1728
        and jd["enriched_exit"]["headword_equivalent"] == 2005 and jd["enriched_exit"]["family_equivalent"] == 1933)
    bp = vol["primary_start_bridge_pack_v230"]
    chk("bridge_pack_150", bp["word_count"] == 150 and len(bp["words"]) == 150
        and bp["before_bridge"] == {"content_words": 490, "word_families": 484, "headword_equivalent": 627, "family_equivalent": 621}
        and bp["after_bridge"] == {"content_words": 640, "word_families": 632, "headword_equivalent": 777, "family_equivalent": 769})
    cetbp = {b["code"]: b for b in vol.get("cet_bridge_packs_v230", [])}
    chk("cet_bridge_packs", set(cetbp) == {"cet4_bridge_optional", "cet6_bridge_optional"}
        and (cetbp["cet4_bridge_optional"]["new_word_count"], cetbp["cet4_bridge_optional"]["family_review_count"]) == (9, 111)
        and (cetbp["cet4_bridge_optional"]["after_bridge"]["family_equivalent"], cetbp["cet4_bridge_optional"]["after_bridge"]["residual_family_gap"]) == (4044, 103)
        and (cetbp["cet6_bridge_optional"]["new_word_count"], cetbp["cet6_bridge_optional"]["family_review_count"]) == (8, 77)
        and (cetbp["cet6_bridge_optional"]["after_bridge"]["family_equivalent"], cetbp["cet6_bridge_optional"]["after_bridge"]["residual_family_gap"]) == (5348, 70))
    sp_core = pack["stage_course_packs"]
    sp_adv = pack["stage_advanced_packs"]
    chk("support_content", sum(len(w.get("function_words") or []) for p in (sp_core, sp_adv) for s in p for w in p[s]["weeks"]) == 258
        and sum(len(w.get("phrase_supplement") or []) for p in (sp_core, sp_adv) for s in p for w in p[s]["weeks"]) == 381)
    tm = vol["theme_matrix_v230"]
    weighted = sum(x["general_or_unlabeled"] for x in tm["by_stage"].values()) / 5600 * 100
    chk("theme_matrix", abs(weighted - 60.4) <= 0.2 and tm["synthetic"] is True and tm["human_review"] is False
        and tm["by_stage"]["primary_low"]["general_share_pct"] == 31.3
        and tm["by_stage"]["cet6"]["general_share_pct"] == 68.4)
    chk("reference_lines_10", len(vol["reference_attainment_v230"]["targets"]) == 10)
    chk("dual_load_age", vol["dual_target_policy"]["stage_targets"]["cet6"]["production_range"] == [2800, 3200]
        and vol["learning_load_policy"]["accelerated_mode_default"] is False
        and vol["age_gate_policy"]["recommended_min_age_by_stage"]["cet4"] == 16)
    chk("theme_panel", vol["synthetic_teacher_panel"]["reviewer_count"] == 6
        and vol["synthetic_teacher_panel"].get("synthetic") is True and vol["synthetic_teacher_panel"].get("human_review") is False)
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in stages)
        and all(s.get("attainment_position") for s in stages if s["stage"] in vol["attainment_positions"]))
    chk("pathways_4", len(vol["grade_pathways"]) == 4 and {p["code"] for p in vol["grade_pathways"]} == {"six_three_first_grade", "six_three_third_grade", "five_four_first_grade", "five_four_third_grade"})
    ob = vol["optional_branches"][0]
    chk("optional_branch_four_layer", len(vol["optional_branches"]) == 1 and ob["additional_words"] == 647 and ob["weeks"] == 50 and ob["accelerated_weeks"] == 26
        and ob["four_layer"]["content_words"]["target"] == 3847 and ob["four_layer"]["word_families"]["target"] == 3566
        and ob["four_layer"]["headword_equivalent"]["target"] == 4072 and ob["four_layer"]["family_equivalent"]["target"] == 3791)
    chk("mastery_targets", [s["mastery_adjusted_target"]["stable_content_words_target"] for s in stages] == [128, 332, 544, 663, 1530, 2720, 3485, 4760]
        and vol["mastery_policy"]["retention_assumption"] == 0.85)
    chk("pos_quotas", (stages[0]["pos"].get("verb"), stages[0]["pos"].get("adj"), stages[0]["pos"].get("noun")) == (28, 28, 94)
        and (stages[1]["pos"].get("verb"), stages[1]["pos"].get("adj"), stages[1]["pos"].get("noun")) == (42, 43, 155)
        and stages[2]["pos"].get("verb") == 39)
    chk("first_week_pos", all(s["first_week_pos_count"] >= 3 for s in stages))
    fw = vol["ordering_policy"]["first_week_preview"]
    chk("cet_first_week", fw["cet4"][0] == "amendment" and "simultaneously" in fw["cet6"][:10]
        and not (set(fw["cet4"][:10]) & {"mare", "earl", "mirth", "clan", "stark"}))
    chk("readers_precheck", pack["reader_precheck_summary"]["flagged"] == 0 and pack["reader_precheck_summary"]["readers"] == 267)
    chk("alignment", vol["preset_alignment"]["cet4_vs_cet4_core"]["eligible_coverage_pct"] == 99.0
        and vol["preset_alignment"]["cet6_vs_cet6_core"]["eligible_coverage_pct"] == 99.6
        and vol["preset_alignment"]["cet6_vs_cet4_core"]["eligible_coverage_pct"] == 100.0)
    chk("pwa_cache", build["pwa_contract"]["cache_name"] == "cijie-pwa-v2.3.0" and build["pwa"]["cache_name"] == "cijie-pwa-v2.3.0")
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"].get("cet4") == 44 and pack["placement"]["scoring_thresholds"].get("cet6") == 50)
    stage_gb = {p["code"]: p["grade_bands"] for p in pack["stage_paths"]}
    chk("stage_paths_grade_bands", stage_gb.get("primary_low") == ["1–2 年级（预备/启航）"]
        and stage_gb.get("primary_mid") == ["3–4 年级"] and stage_gb.get("primary_high") == ["5–6 年级"]
        and all(p.get("grade_bands") != p.get("lexicon_grade_bands") for p in pack["stage_paths"]))
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("real_student_data") is False
        and build.get("synthetic") is True and vol.get("synthetic") is True and vol.get("human_review") is False)

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-doc-consistency-v230-1.0", "version": "2.3.0", "total": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "issues": [c["name"] for c in checks if not c["ok"]], "checks": checks}
    if write:
        (R / "doc_consistency_v230.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    out = check(write=True)
    print(f"doc_consistency_v230: {out['passed']}/{out['total']} passed")
    for c in out["checks"]:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())