# -*- coding: utf-8 -*-
"""v1.89 文档/元数据/报告/数据契约一致性检查。"""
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
    chk("version_1_89_0", cijie.__version__ == "1.89.0", cijie.__version__)
    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.89.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习应用 5.0", "150 / 240 / 250 / 140 / 1,020 / 1,400", "181 周", "6,593", "synthetic=true / human_review=false"]))
    chk("pyproject_package_data", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.89.0" in ci and "Version 1.89 adds" in ci)
    chk("citation_tokens", all(t in ci for t in ["150/240/250/140/1,020/1,400", "181 weeks", "storage resilience 3.0", "human_review=false", "Not an official curriculum"]))
    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo", zen.get("version") == "1.89.0" and "1.89" in zen.get("description", "") and "181 weeks" in zen.get("description", ""))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.89.0" in nt and "dist_data/cijie-1.89.0" in nt and "学习端 v1.89 产物新增" in nt)
    chk("notice_copy_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("notice_tokens", all(t in nt for t in ["小学低 150", "初中 1,020", "高中 1,400", "181 周", "57/57", "18/18", "synthetic=true / human_review=false", "真实学生数据 0"]))

    rd = _read("README.md")
    chk("readme_current", "> **v1.89 当前版本" in rd and "> **v1.88 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["六学段词量重排", "150/240/250/140/1,020/1,400", "181 周", "640/1,800/3,200", "6,593", "学习应用 5.0", "PWA", "synthetic=true / human_review=false"]))
    cl = _read("CHANGELOG.md")
    chk("changelog", "## [1.89.0]" in cl and "181 周" in cl and "57/57" in cl and "## [1.88.0]" in cl)
    rm = _read("docs/ROADMAP.md")
    chk("roadmap", "v1.89 更新" in rm and "v1.88 历史更新" in rm)
    mc = _read("docs/MODEL_CARD.md")
    dc = _read("docs/DATA_CARD.md")
    chk("model_data_card", "（v1.89）" in mc and "v1.89 当前版本" in mc and "（v1.89）" in dc and "v1.89 当前版本" in dc)
    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk", "v1.89 更新" in sdk and "build_learning_pack_v189" in sdk and "STAGE_SPECS_V189" in sdk and "1.89.0" in sdk)
    lex = _read("docs/LEXICON.md")
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("lexicon_grade", "v1.89 更新" in lex and "v1.89 更新" in ga and "LEARNING_LOOP_v1.89.md" in ga)

    doc = _read("docs/LEARNING_LOOP_v1.89.md")
    chk("learning_doc_tokens", all(t in doc for t in ["150", "240", "250", "140", "1,020", "1,400", "181 周", "640", "1,800", "3,200", "95.0%", "99.1%", "synthetic=true / human_review=false"]))
    chk("learning_doc_no_stale", "共 175 周" not in doc and "共 175" not in doc)

    pack = _j("learning_pack_v189.json")
    build = _j("learning_app_build_v189.json")
    audit = _j("learning_app_audit_v189.json")
    vol = _j("curriculum_volume_v189.json")
    chk("pack_schema", pack["schema"] == "cijie-learning-pack-v189-1.0" and pack["app_schema"] == "cijie-learning-app-v189-1.0" and pack["version"] == "1.89.0")
    chk("volume_schema", vol["schema"] == "cijie-curriculum-volume-v189-1.0" and vol["total_words"] == 3200 and vol["total_weeks"] == 181)
    chk("build_hash_present", build["html_sha256"] in nt and build["html_sha256"] in rd and build["html_sha256"] in cl and build["html_sha256"] in doc)
    chk("html_file_hash", hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.89.html").read_bytes()).hexdigest() == build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 57 and audit["failed"] == 0)
    e2e = _j("pwa_e2e_v189.json")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0)
    dd = ROOT / "dist_data" / "cijie-1.89.0"
    chk("dist_data_present", (dd / "manifest.json").is_file() and (dd / "stage_packs" / "manifest.json").is_file())
    if (dd / "manifest.json").is_file():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_version", m.get("lexicon_version") == "1.89.0" and sp.get("version") == "1.89.0", [m.get("lexicon_version"), sp.get("version")])
        chk("dist_data_notice_sync", (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("no_stale_template", "共 175 周" not in _read("src/cijie/templates/learning_loop_v189.html") and "共 150" not in _read("src/cijie/learning_loop_v189.py"))

    # 细粒度词量与对齐断言（便于逐项定位）
    pa = vol["preset_alignment"]
    for s in vol["stages"]:
        chk("stage_" + s["stage"], s["total_words"] in (150, 240, 250, 140, 1020, 1400)
            and s["total_words"] == s["core_words"] + s["advanced_words"] and s["weeks"] == int(s["weeks"]), s["total_words"])
    for s in pack["stage_course_packs"]:
        chk("core_pack_" + s, pack["stage_course_packs"][s]["word_count"] == vol_stage(vol, s)["core_words"]
            and pack["stage_course_packs"][s]["weeks_count"] == pack["stage_course_packs"][s]["weeks_count"], s)
    chk("align_primary_overlap", pa["primary_high_vs_primary_core"]["overlap_all"] == 608)
    chk("align_primary_cover", pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_junior_overlap", pa["junior_vs_junior_core"]["overlap_all"] == 1534)
    chk("align_junior_cover", pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_senior_overlap", pa["senior_vs_senior_core"]["overlap_all"] == 3172)
    chk("align_senior_cover", pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0)
    chk("align_elective_inside", pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0)
    chk("align_selective", pa["senior_vs_senior_selective"]["overlap_all_pct"] == 86.7)
    chk("filters_clean", vol["excluded_word_checks"] == {})
    chk("pos_low", vol_stage(vol, "primary_low")["pos"].get("verb", 0) == 15 and vol_stage(vol, "primary_low")["pos"].get("adj", 0) == 30)
    chk("pos_high", vol_stage(vol, "primary_high")["pos"].get("verb", 0) >= 20)
    chk("bands_low", vol_stage(vol, "primary_low")["bands"] == {"G1": 150})
    chk("bands_mid", vol_stage(vol, "primary_mid")["bands"] == {"G2": 240})
    chk("bands_senior_g3", vol_stage(vol, "senior")["bands"].get("G3", 0) >= 400)
    chk("readers_schema", pack["reader_precheck_summary"]["schema"] == "cijie-reader-audit-v189-1.0")
    chk("readability_schema", pack["readability_summary"]["schema"] == "cijie-readability-v189-1.0")
    chk("course_map_schema", pack["course_map"]["schema"] == "cijie-course-map-v189-1.0")
    chk("audio_counts", pack["audio_manifest_summary"]["word_rows"] == 3200 and pack["audio_manifest_summary"]["sentence_rows"] == 3200
        and pack["audio_manifest_summary"]["passage_rows"] == 181 and pack["audio_manifest_summary"]["anchor_story_rows"] == 12)
    chk("no_bundled_audio", build["bundled_audio_files"] == 0 and len(list((ROOT / "dist").glob("*.mp3"))) == 0)
    chk("notice_src_sync", (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n") == (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
    chk("pwa_cache", build["pwa_contract"]["cache_name"] == "cijie-pwa-v1.89.0" and build["pwa"]["cache_name"] == "cijie-pwa-v1.89.0")

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-doc-consistency-v189-1.0", "version": "1.89.0", "total": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "issues": [c["name"] for c in checks if not c["ok"]], "checks": checks}
    (R / "doc_consistency_v189.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v189: {passed}/{len(checks)} passed")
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
    out = json.loads((R / "doc_consistency_v189.json").read_text(encoding="utf-8"))
    out["ok"] = code == 0 and bool(out.get("ok"))
    out["output"] = buf.getvalue()
    return out


if __name__ == "__main__":
    raise SystemExit(main())