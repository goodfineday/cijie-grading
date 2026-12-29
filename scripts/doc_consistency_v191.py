# -*- coding: utf-8 -*-
"""v1.91 文档/元数据/报告/数据契约一致性检查（八学段，含 CET-4/CET-6）。"""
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


def vol_stage(vol: dict, stage: str) -> dict:
    return next(x for x in vol["stages"] if x["stage"] == stage)


def main() -> int:
    checks.clear()
    chk("version_1_91_0", cijie.__version__ == "1.91.0", cijie.__version__)
    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.91.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习应用 6.1", "150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500", "267 个加速自学周", "11,483", "synthetic=true / human_review=false", "CET-4", "CET-6", "基础段 / 提升段", "5,418"]))
    chk("pyproject_package_data", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.91.0" in ci and "Version 1.91 keeps" in ci)
    chk("citation_tokens", all(t in ci for t in ["5,600 words", "267 accelerated", "Foundation", "5,418", "CET-4", "CET-6", "human_review=false", "not an official curriculum"]))

    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo", zen.get("version") == "1.91.0" and "1.91" in zen.get("description", "") and "267 weeks" in zen.get("description", ""))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.91.0" in nt and "dist_data/cijie-1.91.0" in nt and "学习端 v1.91 产物新增" in nt)
    chk("notice_copy_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("notice_tokens", all(t in nt for t in ["小学低 150", "初中 1,020", "高中 1,400", "大学英语四级 CET-4", "大学英语六级 CET-6", "267 个加速自学周", "86/86", "18/18", "synthetic=true / human_review=false", "真实学生数据 0", "基础段", "提升段", "665 词", "100.0%"]))

    rd = _read("README.md")
    chk("readme_current", "> **v1.91 当前版本" in rd and "> **v1.89 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["八学段", "5,600 个可入课内容词", "267 个加速自学周", "4,100", "5,600", "11,483", "学习应用 6.1", "PWA", "synthetic=true / human_review=false", "CET-4", "CET-6", "基础段", "5,418"]))
    cl = _read("CHANGELOG.md")
    chk("changelog", "## [1.91.0]" in cl and "267 个加速自学周" in cl and "86/86" in cl and "## [1.89.0]" in cl and "CET-4" in cl and "CET-6" in cl)
    rm = _read("docs/ROADMAP.md")
    chk("roadmap", "v1.91 更新" in rm and "v1.89 历史更新" in rm)
    mc = _read("docs/MODEL_CARD.md")
    dc = _read("docs/DATA_CARD.md")
    chk("model_data_card", "（v1.91）" in mc and "v1.91 当前版本" in mc and "（v1.91）" in dc and "v1.91 当前版本" in dc)
    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk", "v1.91 更新" in sdk and "build_learning_pack_v191" in sdk and "STAGE_SPECS_V191" in sdk and "1.91.0" in sdk and "learning_loop_v191" in sdk)
    lex = _read("docs/LEXICON.md")
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("lexicon_grade", "v1.91 更新" in lex and "v1.91 更新" in ga and "LEARNING_LOOP_v1.91.md" in ga and "CET-4" in ga and "CET-6" in ga)

    doc = _read("docs/LEARNING_LOOP_v1.91.md")
    chk("learning_doc_tokens", all(t in doc for t in ["150", "240", "250", "140", "1,020", "1,400", "900", "1,500", "267 周", "640", "1,800", "3,200", "4,100", "5,600", "95.0%", "99.1%", "98.5%", "100.0%", "5,418", "665 词", "synthetic=true / human_review=false"]))
    chk("learning_doc_no_stale", "共 175 周" not in doc and "181 周" not in doc and "3200" not in doc.replace("3,200", ""))

    pack = _j("learning_pack_v191.json")
    build = _j("learning_app_build_v191.json")
    audit = _j("learning_app_audit_v191.json")
    vol = _j("curriculum_volume_v191.json")
    chk("pack_schema", pack["schema"] == "cijie-learning-pack-v191-1.0" and pack["app_schema"] == "cijie-learning-app-v191-1.0" and pack["version"] == "1.91.0")
    chk("volume_schema", vol["schema"] == "cijie-curriculum-volume-v191-1.0" and vol["total_words"] == 5600 and vol["total_weeks"] == 267)
    chk("build_hash_present", build["html_sha256"] in nt and build["html_sha256"] in rd and build["html_sha256"] in cl and build["html_sha256"] in doc)
    chk("html_file_hash", hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.91.html").read_bytes()).hexdigest() == build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 86 and audit["failed"] == 0)
    e2e = _j("pwa_e2e_v191.json")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0)
    dd = ROOT / "dist_data" / "cijie-1.91.0"
    chk("dist_data_present", (dd / "manifest.json").is_file() and (dd / "stage_packs" / "manifest.json").is_file())
    if (dd / "manifest.json").is_file():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_version", m.get("lexicon_version") == "1.91.0" and sp.get("version") == "1.91.0", [m.get("lexicon_version"), sp.get("version")])
        chk("dist_data_notice_sync", (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    tpl = _read("src/cijie/templates/learning_loop_v191.html")
    eng = _read("src/cijie/learning_loop_v191.py")
    chk("no_stale_template", "共 175 周" not in tpl and "共 175 周" not in eng and "181 周" not in tpl and "学习应用 5.0" not in tpl)

    pa = vol["preset_alignment"]
    for s in vol["stages"]:
        chk("stage_" + s["stage"], s["total_words"] in (150, 240, 250, 140, 1020, 1400, 900, 1500)
            and s["total_words"] == s["core_words"] + s["advanced_words"] and s["weeks"] == int(s["weeks"]), s["total_words"])
    for s in pack["stage_course_packs"]:
        chk("core_pack_" + s, pack["stage_course_packs"][s]["word_count"] == vol_stage(vol, s)["core_words"]
            and pack["stage_advanced_packs"][s]["word_count"] == vol_stage(vol, s)["advanced_words"], s)
    chk("align_primary_overlap", pa["primary_high_vs_primary_core"]["overlap_all"] == 608)
    chk("align_primary_cover", pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_junior_overlap", pa["junior_vs_junior_core"]["overlap_all"] == 1534)
    chk("align_junior_cover", pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_senior_overlap", pa["senior_vs_senior_core"]["overlap_all"] == 3172)
    chk("align_senior_cover", pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_elective_inside", pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0)
    chk("align_selective", pa["senior_vs_senior_selective"]["overlap_all_pct"] == 86.7)
    chk("align_senior_cet4", pa["senior_vs_cet4_core"]["overlap_all_pct"] == 100.0 and pa["senior_vs_cet4_core"]["eligible_coverage_pct"] == 76.9)
    chk("align_cet4_overlap", pa["cet4_vs_cet4_core"]["overlap_all"] == 4100 and pa["cet4_vs_cet4_core"]["overlap_all_pct"] == 100.0)
    chk("align_cet4_cover", pa["cet4_vs_cet4_core"]["eligible_coverage_pct"] == 98.5)
    chk("align_cet6_cet4", pa["cet6_vs_cet4_core"]["overlap_all"] == 4163 and pa["cet6_vs_cet4_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_cet6_overlap", pa["cet6_vs_cet6_core"]["overlap_all"] == 5600 and pa["cet6_vs_cet6_core"]["overlap_all_pct"] == 100.0)
    chk("align_cet6_cover", pa["cet6_vs_cet6_core"]["eligible_coverage_pct"] == 99.1)
    chk("filters_clean", vol["excluded_word_checks"] == {})
    chk("pos_low", vol_stage(vol, "primary_low")["pos"].get("verb", 0) == 15 and vol_stage(vol, "primary_low")["pos"].get("adj", 0) == 30)
    chk("pos_high", vol_stage(vol, "primary_high")["pos"].get("verb", 0) >= 20)
    chk("pos_cet", vol_stage(vol, "cet4")["pos"].get("noun", 0) >= 500 and vol_stage(vol, "cet6")["pos"].get("noun", 0) >= 800)
    chk("bands_low", vol_stage(vol, "primary_low")["bands"] == {"G1": 150})
    chk("bands_mid", vol_stage(vol, "primary_mid")["bands"] == {"G2": 240})
    chk("bands_senior_g3", vol_stage(vol, "senior")["bands"].get("G3", 0) >= 400)
    chk("bands_cet", sum(vol_stage(vol, "cet4")["bands"].values()) == 900 and sum(vol_stage(vol, "cet6")["bands"].values()) == 1500)
    chk("readers_schema", pack["reader_precheck_summary"]["schema"] == "cijie-reader-audit-v191-1.0" and pack["reader_precheck_summary"]["flagged"] == 0)
    chk("readability_schema", pack["readability_summary"]["schema"] == "cijie-readability-v191-1.0")
    chk("course_map_schema", pack["course_map"]["schema"] == "cijie-course-map-v191-1.0")
    chk("audio_counts", pack["audio_manifest_summary"]["word_rows"] == 5600 and pack["audio_manifest_summary"]["sentence_rows"] == 5600
        and pack["audio_manifest_summary"]["passage_rows"] == 267 and pack["audio_manifest_summary"]["anchor_story_rows"] == 16)
    chk("no_bundled_audio", build["bundled_audio_files"] == 0 and len(list((ROOT / "dist").glob("*.mp3"))) == 0)
    chk("notice_src_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("pwa_cache", build["pwa_contract"]["cache_name"] == "cijie-pwa-v1.91.0" and build["pwa"]["cache_name"] == "cijie-pwa-v1.91.0")
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"].get("cet4") == 44 and pack["placement"]["scoring_thresholds"].get("cet6") == 50)

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-doc-consistency-v191-1.0", "version": "1.91.0", "total": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "issues": [c["name"] for c in checks if not c["ok"]], "checks": checks}
    (R / "doc_consistency_v191.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v191: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if out["ok"] else 1


def check() -> dict:
    """兼容旧版委派入口：运行当前版本一致性检查并返回含 ok 的字典。"""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main()
    out = json.loads((R / "doc_consistency_v191.json").read_text(encoding="utf-8"))
    out["ok"] = code == 0 and bool(out.get("ok"))
    out["output"] = buf.getvalue()
    return out


if __name__ == "__main__":
    raise SystemExit(main())