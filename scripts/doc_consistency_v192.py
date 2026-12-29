# -*- coding: utf-8 -*-
"""v1.92 文档/元数据/报告/数据契约一致性检查（八学段三层口径、三线定位、学制路径与词性/词序治理）。"""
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
    chk("version_1_92_0", cijie.__version__ == "1.92.0", cijie.__version__)
    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.92.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习应用 6.2", "150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500", "267 个加速自学周", "11,483", "synthetic=true / human_review=false", "CET-4", "CET-6", "5,418", "5,858", "258"]))
    chk("pyproject_package_data", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.92.0" in ci and "Version 1.92 keeps" in ci)
    chk("citation_tokens", all(t in ci for t in ["5,600 content words", "267 accelerated", "5,418", "CET-4", "CET-6", "human_review=false", "not an official curriculum", "5858"]))

    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo", zen.get("version") == "1.92.0" and "Version 1.92 keeps" in zen.get("description", "") and "5858" in zen.get("description", "").replace(",", ""))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.92.0" in nt and "dist_data/cijie-1.92.0" in nt and "学习端 v1.92 产物新增" in nt)
    chk("notice_copy_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("notice_tokens", all(t in nt for t in ["小学低 150", "初中 1,020", "高中 1,400", "大学英语四级 CET-4", "大学英语六级 CET-6", "267 个加速自学周", "95/95", "18/18", "synthetic=true / human_review=false", "真实学生数据 0", "5,858", "258", "1,031"]))

    rd = _read("README.md")
    chk("readme_current", "> **v1.92 当前版本" in rd and "> **v1.91 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["八学段", "5,600 个内容词", "267 个加速自学周", "5,858", "258", "1,031", "学习应用 6.2", "三线定位", "六三制", "五四制", "synthetic=true / human_review=false", "CET-4", "CET-6", "5,418", "95/95"]))
    cl = _read("CHANGELOG.md")
    chk("changelog", "## [1.92.0]" in cl and "等效总词目" in cl and "5,858" in cl and "95/95" in cl and "## [1.91.0]" in cl)
    rm = _read("docs/ROADMAP.md")
    chk("roadmap", "v1.92 更新" in rm and "v1.91 历史更新" in rm and "等效总词目" in rm)
    mc = _read("docs/MODEL_CARD.md")
    dc = _read("docs/DATA_CARD.md")
    chk("model_data_card", "（v1.92）" in mc and "v1.92 当前版本" in mc and "（v1.92）" in dc and "v1.92 当前版本" in dc)
    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk", "v1.92 更新" in sdk and "build_learning_pack_v192" in sdk and "STAGE_SPECS_V192" in sdk and "1.92.0" in sdk and "learning_loop_v192" in sdk and "mastery_adjusted" in sdk)
    lex = _read("docs/LEXICON.md")
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("lexicon_grade", "v1.92 更新" in lex and "v1.92 更新" in ga and "LEARNING_LOOP_v1.92.md" in ga and "5,858" in ga and "cet4_core" in ga)

    doc = _read("docs/LEARNING_LOOP_v1.92.md")
    chk("learning_doc_tokens", all(t in doc for t in ["150", "240", "250", "140", "1,020", "1,400", "900", "1,500", "267 周", "640", "1,800", "3,200", "4,100", "5,600", "320", "560", "810", "1,019", "2,054", "3,455", "4,355", "5,858", "258", "1,031", "5,418", "665 词", "1,360", "1,540", "2,750", "2,950", "六三制", "五四制", "synthetic=true / human_review=false"]))
    chk("learning_doc_no_stale", "共 175 周" not in doc and "181 周" not in doc)
    un = _read("docs/UPGRADE_NOTES_v1.92.md")
    chk("upgrade_notes_tokens", all(t in un for t in ["v1.92", "三层口径", "等效总词目", "三线定位", "六三制", "五四制", "28 动词", "1,031", "95/95"]))
    hp = _read("docs/PROJECT_HEALTH_v1.92.md")
    chk("health_doc_tokens", all(t in hp for t in ["v1.92.0", "5,858", "258", "1,031", "320", "5,600", "267", "95/95", "18/18", "synthetic=true / human_review=false"]))

    pack = _j("learning_pack_v192.json")
    build = _j("learning_app_build_v192.json")
    audit = _j("learning_app_audit_v192.json")
    vol = _j("curriculum_volume_v192.json")
    health = _j("project_health_v192.json")
    chk("pack_schema", pack["schema"] == "cijie-learning-pack-v192-1.0" and pack["app_schema"] == "cijie-learning-app-v192-1.0" and pack["version"] == "1.92.0")
    chk("volume_schema", vol["schema"] == "cijie-curriculum-volume-v192-1.0" and vol["total_words"] == 5600 and vol["total_weeks"] == 267)
    chk("build_hash_present", build["html_sha256"] in nt and build["html_sha256"] in rd and build["html_sha256"] in cl and build["html_sha256"] in doc and build["html_sha256"] in un)
    chk("html_file_hash", hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.92.html").read_bytes()).hexdigest() == build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 95 and audit["failed"] == 0)
    e2e = _j("pwa_e2e_v192.json")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0)
    chk("health_all", health["ok"] and health["passed"] == health["total"] and health["audit"] == "95/95")
    dd = ROOT / "dist_data" / "cijie-1.92.0"
    chk("dist_data_present", (dd / "manifest.json").is_file() and (dd / "stage_packs" / "manifest.json").is_file())
    if (dd / "manifest.json").is_file():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_version", m.get("lexicon_version") == "1.92.0" and sp.get("version") == "1.92.0", [m.get("lexicon_version"), sp.get("version")])
        chk("dist_data_notice_sync", (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        chk("dist_data_notice_current", "当前发行版：v1.92.0" in (dd / "NOTICE").read_text(encoding="utf-8"))
    tpl = _read("src/cijie/templates/learning_loop_v192.html")
    eng = _read("src/cijie/learning_loop_v192.py")
    chk("no_stale_template", "共 175 周" not in tpl and "181 周" not in tpl and "学习应用 5.0" not in tpl and "学习应用 6.1" not in tpl)
    chk("engine_boundary", "synthetic" in eng and "human_review" in eng and "5,858" in eng and "SCHOOL_SYSTEM_POLICIES_V192" in eng)

    chk("equivalent_targets", vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in vol["stages"]] == [320, 560, 810, 1019, 2054, 3455, 4355, 5858]
        and [s["cumulative_total_equivalent_words"] for s in vol["cumulative"]] == [320, 560, 810, 1019, 2054, 3455, 4355, 5858])
    chk("function_words_258", vol["function_word_inventory"]["total_unique_words"] == 258 and len(vol["function_word_inventory"]["words"]) == 258)
    chk("phrases_1031", vol["phrase_inventory"]["total_phrase_entries"] == 1031 and vol["phrase_inventory"]["unique_phrases"] == 1031)
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in vol["stages"])
        and all(s.get("attainment_position") for s in vol["stages"] if s["stage"] in vol["attainment_positions"]))
    chk("pathways_4", len(vol["grade_pathways"]) == 4 and {p["code"] for p in vol["grade_pathways"]} == {"six_three_first_grade", "six_three_third_grade", "five_four_first_grade", "five_four_third_grade"})
    chk("milestones_junior", any(m["cumulative_words"] == 1360 and m["cumulative_total_equivalent_words"] == 1614 for m in vol["stages"][4]["milestones"])
        and any(m["cumulative_words"] == 1540 and m["cumulative_total_equivalent_words"] == 1794 for m in vol["stages"][4]["milestones"]))
    chk("milestones_senior", any(m["cumulative_words"] == 2750 and m["cumulative_total_equivalent_words"] == 3005 for m in vol["stages"][5]["milestones"])
        and any(m["cumulative_words"] == 2950 and m["cumulative_total_equivalent_words"] == 3205 for m in vol["stages"][5]["milestones"])
        and not any(m["cumulative_words"] == 2100 for m in vol["stages"][5]["milestones"]))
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
    chk("pwa_cache", build["pwa_contract"]["cache_name"] == "cijie-pwa-v1.92.0" and build["pwa"]["cache_name"] == "cijie-pwa-v1.92.0")
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"].get("cet4") == 44 and pack["placement"]["scoring_thresholds"].get("cet6") == 50)
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("real_student_data") is False
        and build.get("synthetic") is True and vol.get("synthetic") is True)

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-doc-consistency-v192-1.0", "version": "1.92.0", "total": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "issues": [c["name"] for c in checks if not c["ok"]], "checks": checks}
    (R / "doc_consistency_v192.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    out = check()
    print(f"doc_consistency_v192: {out['passed']}/{out['total']} passed")
    for c in out["checks"]:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())