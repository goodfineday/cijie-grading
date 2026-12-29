# -*- coding: utf-8 -*-
"""v1.93 文档/元数据/报告/数据契约一致性检查（四层口径、词族、动态参考线、双目标、螺旋/配额、负荷门控、主题矩阵）。"""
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


def check() -> dict:
    checks.clear()
    chk("version_1_93_0", cijie.__version__ == "1.93.0", cijie.__version__)
    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.93.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习应用 6.3", "150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500", "267 个加速自学周", "11,483", "synthetic=true / human_review=false", "CET-4", "CET-6", "5,418", "5,858", "258", "5,088", "5,346", "68.1"]))
    chk("pyproject_package_data", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.93.0" in ci and "Version 1.93 keeps" in ci)
    chk("citation_tokens", all(t in ci for t in ["5,600 content words", "5,088 word families", "267 accelerated", "5,418", "CET-4", "CET-6", "human_review=false", "not an official curriculum", "5858", "5346"]))
    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo", zen.get("version") == "1.93.0" and "Version 1.93 keeps" in zen.get("description", "") and "5346" in zen.get("description", "").replace(",", ""))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.93.0" in nt and "dist_data/cijie-1.93.0" in nt and "学习端 v1.93 产物新增" in nt)
    chk("notice_copy_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("notice_tokens", all(t in nt for t in ["小学低 150", "初中 1,020", "高中 1,400", "大学英语四级 CET-4", "大学英语六级 CET-6", "267 个加速自学周", "5,858", "5,346", "258", "1,031", "535", "107/107", "19/19", "synthetic=true / human_review=false", "真实学生数据 0"]))

    rd = _read("README.md")
    chk("readme_current", "> **v1.93 当前版本" in rd and "> **v1.92 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["八学段", "5,600 个内容词目", "5,088 词族", "267 个加速自学周", "5,858", "5,346", "258", "1,031", "535", "学习应用 6.3", "四层口径", "动态参考线", "synthetic=true / human_review=false", "CET-4", "CET-6", "5,418", "107/107", "19/19"]))
    cl = _read("CHANGELOG.md")
    chk("changelog", "## [1.93.0]" in cl and "四层词量口径" in cl and "5,346" in cl and "107/107" in cl and "## [1.92.0]" in cl)
    rm = _read("docs/ROADMAP.md")
    chk("roadmap", "v1.93 更新" in rm and "v1.92 历史更新" in rm and "四层词量口径" in rm)
    mc = _read("docs/MODEL_CARD.md"); dc = _read("docs/DATA_CARD.md")
    chk("model_data_card", "（v1.93）" in mc and "v1.93 当前版本" in mc and "（v1.93）" in dc and "v1.93 当前版本" in dc)
    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk", "v1.93 更新" in sdk and "build_learning_pack_v193" in sdk and "1.93.0" in sdk and "learning_loop_v193" in sdk and "dynamic_pathway" in sdk and "compute_pathway_plan_v193" in sdk)
    lex = _read("docs/LEXICON.md"); ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("lexicon_grade", "v1.93 更新" in lex and "v1.93 更新" in ga and "LEARNING_LOOP_v1.93.md" in ga and "5,346" in ga and "cet4_core" in ga)

    doc = _read("docs/LEARNING_LOOP_v1.93.md")
    chk("learning_doc_tokens", all(t in doc for t in ["150", "240", "250", "140", "1,020", "1,400", "900", "1,500", "267 周", "5,088", "5,346", "5,858", "195", "470", "755", "910", "1,985", "3,415", "4335", "258", "1,031", "535", "5,418", "665 词", "68.1", "45/35/35/15/55/30/20/23", "synthetic=true / human_review=false"]))
    chk("learning_doc_no_stale", "共 175 周" not in doc and "181 周" not in doc)
    un = _read("docs/UPGRADE_NOTES_v1.93.md")
    chk("upgrade_notes_tokens", all(t in un for t in ["v1.93", "四层口径", "词族", "动态参考线", "双目标", "负荷封顶", "68.1", "107/107", "19/19"]))
    hp = _read("docs/PROJECT_HEALTH_v1.93.md")
    chk("health_doc_tokens", all(t in hp for t in ["v1.93.0", "5,858", "5,346", "5,088", "258", "1,031", "535", "5,600", "267", "107/107", "19/19", "synthetic=true / human_review=false"]))
    rp = _read("reports/v1.18/RELEASE_REPORT_v1.93.0.md")
    chk("release_report_tokens", all(t in rp for t in ["v1.93.0", "5,885,010", "107/107", "19/19", "5,346", "535"]))
    tp = _read("reports/v1.18/SYNTHETIC_TEACHER_PANEL_v1.93.md")
    chk("panel_doc_tokens", all(t in tp for t in ["AI 模拟", "synthetic=true / human_review=false", "小学", "初中", "高中", "CET", "需真人复核"]))

    pack = _j("learning_pack_v193.json"); build = _j("learning_app_build_v193.json")
    audit = _j("learning_app_audit_v193.json"); vol = _j("curriculum_volume_v193.json")
    health = _j("project_health_v193.json")
    chk("pack_schema", pack["schema"] == "cijie-learning-pack-v193-1.0" and pack["app_schema"] == "cijie-learning-app-v193-1.0" and pack["version"] == "1.93.0")
    chk("volume_schema", vol["schema"] == "cijie-curriculum-volume-v193-1.0" and vol["total_words"] == 5600 and vol["total_weeks"] == 267)
    chk("build_hash_present", build["html_sha256"] in nt and build["html_sha256"] in rd and build["html_sha256"] in cl and build["html_sha256"] in doc and build["html_sha256"] in un)
    chk("html_file_hash", hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.93.html").read_bytes()).hexdigest() == build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 107 and audit["failed"] == 0)
    e2e = _j("pwa_e2e_v193.json")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 19 and e2e["failed"] == 0)
    chk("health_all", health["ok"] and health["passed"] == health["total"] and health["audit"] == "107/107" and health["e2e"] == "19/19")
    dd = ROOT / "dist_data" / "cijie-1.93.0"
    chk("dist_data_present", (dd / "manifest.json").is_file() and (dd / "stage_packs" / "manifest.json").is_file())
    if (dd / "manifest.json").is_file():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_version", m.get("lexicon_version") == "1.93.0" and sp.get("version") == "1.93.0", [m.get("lexicon_version"), sp.get("version")])
        chk("dist_data_notice_sync", (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        chk("dist_data_notice_current", "当前发行版：v1.93.0" in (dd / "NOTICE").read_text(encoding="utf-8"))
    tpl = _read("src/cijie/templates/learning_loop_v193.html"); eng = _read("src/cijie/learning_loop_v193.py")
    chk("no_stale_template", "共 175 周" not in tpl and "181 周" not in tpl and "学习应用 6.1" not in tpl and "学习应用 6.2" not in tpl)
    chk("engine_boundary", "synthetic" in eng and "human_review" in eng and "5,346" in eng and "REFERENCE_TARGETS_V193" in eng and "compute_pathway_plan_v193" in eng)

    chk("four_layer_targets", vol["total_words"] == 5600 and vol["total_word_families"] == 5088 and vol["total_family_equivalent_words"] == 5346 and vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in vol["stages"]] == [195, 470, 755, 910, 1985, 3415, 4335, 5858]
        and [s["family_equivalent_total"] for s in vol["stages"]] == [195, 467, 747, 897, 1914, 3196, 4029, 5346]
        and [s["word_families_cumulative"] for s in vol["stages"]] == [150, 387, 632, 767, 1729, 2981, 3794, 5088])
    chk("function_words_258", vol["function_word_inventory"]["total_unique_words"] == 258 and len(vol["function_word_inventory"]["words"]) == 258
        and [s["function_words_cumulative"] for s in vol["stages"]] == [45, 80, 115, 130, 185, 215, 235, 258])
    chk("phrases_1031_quota_535", vol["phrase_inventory"]["total_phrase_entries"] == 1031 and vol["phrase_inventory"]["unique_phrases"] == 1031
        and vol["phrase_quota_policy"]["total_required_target"] == 535)
    chk("reference_lines_10", len(vol["reference_attainment_v193"]["targets"]) == 10)
    chk("dual_load_age", vol["dual_target_policy"]["stage_targets"]["cet6"]["production_range"] == [2800, 3200]
        and vol["learning_load_policy"]["accelerated_mode_default"] is False
        and vol["age_gate_policy"]["recommended_min_age_by_stage"]["cet4"] == 16)
    chk("theme_panel", abs(sum(x["general_or_unlabeled"] for x in vol["theme_matrix_v193"]["by_stage"].values()) / 5600 * 100 - 68.1) <= 0.2
        and vol["synthetic_teacher_panel"]["reviewer_count"] == 6)
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in vol["stages"])
        and all(s.get("attainment_position") for s in vol["stages"] if s["stage"] in vol["attainment_positions"]))
    chk("pathways_4", len(vol["grade_pathways"]) == 4 and {p["code"] for p in vol["grade_pathways"]} == {"six_three_first_grade", "six_three_third_grade", "five_four_first_grade", "five_four_third_grade"})
    chk("optional_branch", len(vol.get("optional_branches") or []) == 1 and vol["optional_branches"][0]["additional_words"] == 665 and vol["optional_branches"][0]["weeks"] == 27)
    chk("mastery_targets", [s["mastery_adjusted_target"]["stable_content_words_target"] for s in vol["stages"]] == [128, 332, 544, 663, 1530, 2720, 3485, 4760]
        and vol["mastery_policy"]["retention_assumption"] == 0.85)
    chk("pos_quotas", (vol["stages"][0]["pos"].get("verb"), vol["stages"][0]["pos"].get("adj"), vol["stages"][0]["pos"].get("noun")) == (28, 28, 94)
        and (vol["stages"][1]["pos"].get("verb"), vol["stages"][1]["pos"].get("adj"), vol["stages"][1]["pos"].get("noun")) == (42, 43, 155)
        and vol["stages"][2]["pos"].get("verb") == 39)
    chk("first_week_pos", all(s["first_week_pos_count"] >= 3 for s in vol["stages"]))
    chk("cet_first_week", not (set(vol["ordering_policy"]["first_week_preview"]["cet4"][:10]) & {"sheriff", "dashing", "vanity", "victor", "specimen"})
        and bool(set(vol["ordering_policy"]["first_week_preview"]["cet6"][:10]) & {"resident", "collapse", "reliable", "simultaneously"}))
    chk("readers_precheck", pack["reader_precheck_summary"]["flagged"] == 0 and pack["reader_precheck_summary"]["readers"] == 267)
    chk("alignment", vol["preset_alignment"]["cet4_vs_cet4_core"]["eligible_coverage_pct"] == 98.5
        and vol["preset_alignment"]["cet6_vs_cet6_core"]["eligible_coverage_pct"] == 99.1
        and vol["preset_alignment"]["cet6_vs_cet4_core"]["eligible_coverage_pct"] == 100.0)
    chk("pwa_cache", build["pwa_contract"]["cache_name"] == "cijie-pwa-v1.93.0" and build["pwa"]["cache_name"] == "cijie-pwa-v1.93.0")
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"].get("cet4") == 44 and pack["placement"]["scoring_thresholds"].get("cet6") == 50)
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("real_student_data") is False
        and build.get("synthetic") is True and vol.get("synthetic") is True)

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-doc-consistency-v193-1.0", "version": "1.93.0", "total": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "issues": [c["name"] for c in checks if not c["ok"]], "checks": checks}
    (R / "doc_consistency_v193.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    out = check()
    print(f"doc_consistency_v193: {out['passed']}/{out['total']} passed")
    for c in out["checks"]:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())