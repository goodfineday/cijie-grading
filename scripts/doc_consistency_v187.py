# -*- coding: utf-8 -*-
"""v1.87 文档/元数据/报告/数据契约一致性检查。

用法：python scripts/doc_consistency_v187.py
输出：reports/v1.18/doc_consistency_v187.json
"""
from __future__ import annotations

import hashlib
import json
import re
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
    chk("version_1_87_0", cijie.__version__ == "1.87.0", cijie.__version__)

    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.87.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习闭环 3.1", "12 篇", "四维分维度间隔", "6,540", "IndexedDB", "synthetic=true / human_review=false"]))
    chk("pyproject_package_data_json", '"data/*.json"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.87.0" in ci and "Version 1.87 adds" in ci)
    chk("citation_meta_tokens", all(t in ci for t in ["four-dimensional spaced mastery", "12 original continuous-narrative anchor stories", "6,540-row audio manifest", "IndexedDB", "not a grade"]))
    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo_version", zen.get("version") == "1.87.0")
    chk("zenodo_desc_tokens", all(t in zen.get("description", "") for t in ["Version 1.87", "12 original continuous-narrative anchor stories", "6,540-row audio manifest", "IndexedDB", "synthetic=true / human_review=false"]))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.87.0" in nt and "dist_data/cijie-1.87.0" in nt)
    chk("notice_v187_bullet", "学习端 v1.87 产物新增四维间隔掌握" in nt and "6,540 行" in nt and "110/110" in nt)
    chk("notice_history", "学习端 v1.86 产物新增阅读对齐" in nt and "3,200 张课程卡" in nt)
    chk("notice_src_synced", (ROOT / "src" / "cijie" / "NOTICE").read_bytes() == (ROOT / "NOTICE").read_bytes())

    rd = _read("README.md")
    chk("readme_current", "> **v1.87 当前版本" in rd and "> **v1.86 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["四维间隔掌握", "12 篇项目原创连续叙事锚定故事", "6,540", "IndexedDB", "不是自动评分", "synthetic=true / human_review=false"]))

    cl = _read("CHANGELOG.md")
    chk("changelog_1_87", cl.find("## [1.87.0]") >= 0 and cl.find("## [1.87.0]") < cl.find("## [1.86.0]"))
    chk("changelog_entry_tokens", all(t in cl.split("## [1.87.0]")[1].split("## [1.86.0]")[0] for t in ["四维间隔掌握度 2.0", "12 篇项目原创连续叙事锚定故事", "6,540 行", "110/110", "IndexedDB"]))

    rm = _read("docs/ROADMAP.md")
    chk("roadmap_current", "> **v1.87 更新" in rm and "> **v1.86 历史更新" in rm and "学习闭环 3.1" in rm)
    mc = _read("docs/MODEL_CARD.md")
    chk("model_card_current", mc.startswith("# 词阶 CiJie Model Card（v1.87）") and "> **v1.87 当前版本" in mc and "> **v1.86 历史版本" in mc)
    dc = _read("docs/DATA_CARD.md")
    chk("data_card_current", dc.startswith("# 词阶 CiJie Data Card（v1.87）") and "> **v1.87 当前版本" in dc and "> **v1.86 历史版本" in dc)

    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk_v187", all(t in sdk for t in ["v1.87 更新", "1.87.0", "build_learning_pack_v187", "cijie-learning-app-v187-1.0", "6,540", "3,145", "example_zh", 'policy="v1.59"']))
    lex = _read("docs/LEXICON.md")
    chk("lexicon_v187", all(t in lex for t in ["v1.87 更新", "1.87.0", "15,753", "3,145", "4,535", "6,540"]))
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("grade_alignment_v187", all(t in ga for t in ["v1.87 更新", "1.87.0", "12 篇原创连续叙事锚定故事", "支持/标准/挑战", "不是官方课标"]))

    doc_tokens = {
        "docs/UPGRADE_NOTES_v1.87.md": ["v1.87.0", "不同日期", "12 篇", "6,540", "0.995", "不是自动评分", "阻断项 0", "26", "7", "仍未解决"],
        "docs/LEARNING_LOOP_v1.87.md": ["学习闭环 3.1", "3,200", "128", "12 篇", "连续叙事锚定故事", "不同日期", "支持", "标准", "挑战", "6,540", "不是官方课标", "不是自动评分", "真实学生数据 0", "synthetic=true / human_review=false"],
        "docs/SEMANTIC_QA_v1.87.md": ["3,200", "12 篇", "6,540", "0.995", "123.8", "真实学生数据 0", "synthetic=true / human_review=false", "pending_own_recording_or_buyout_license"],
        "docs/READABILITY_v1.87.md": ["128 周词境读本", "1.000", "0.996", "12 篇", "123.8", "0.995", "0.971", "不是真实学生可解码性测量"],
        "docs/AUDIO_MANIFEST_v1.87.md": ["6,540", "3,200", "128", "12", "0 个", "pending_own_recording_or_buyout_license", "不是已交付音频"],
        "docs/AUDIO_PRODUCTION_v1.87.md": ["6,540", "Tier1 940", "Tier2 3200", "Tier3 2400", "553.7", "QC", "0 个", "不得标记 bundled=true"],
        "docs/ANCHOR_STORIES_v1.87.md": ["12 篇", "六学段各 2 篇", "123.8", "0.995", "0.971", "22 个周次", "synthetic=true / human_review=false", "不等同 128 周连续故事全覆盖"],
        "docs/GRAMMAR_SCOPE_v1.87.md": ["24 个", "不是官方课标"],
        "docs/MASTERY_v1.87.md": ["四维", "不同日期", "14 天", "7 天", "3 天", "稳定词", "掌握词", "不是测评"],
        "docs/LOAD_LEVEL_v1.87.md": ["支持", "标准", "挑战", "+5 分钟", "2 项", "3 项", "5 项", "不是测评"],
        "docs/WRITING_FEEDBACK_v1.87.md": ["句末标点", "小写 i", "句首变化", "重复实词", "修订清单", "rule_feedback_only=true", "not_a_grade=true", "不是自动评分"],
        "docs/CONTENT_QUALITY_v1.87.md": ["3200 张", "阻断项 0", "33", "26", "7", "human_review=false", "真实人工复核与真实学生证据仍为 0"],
        "docs/TEACHER_CLASS_REPORT_v1.87.md": ["v1.87", "SYN-V187-01", "synthetic=true / human_review=false", "不是标准化测评", "不排名"],
        "docs/PROJECT_HEALTH_v1.87.md": ["v1.87.0", "110/110", "39/39", "6,540", "12 篇", "真实学生数据 0", "不是自动评分", "阻断项 0", "仍未解决"],
        "dist/cijie-learning-loop-guide-v1.87.md": ["学习闭环 3.1", "3,200", "128", "12 篇", "6,540", "真实学生数据 0", "不是自动评分", "不是官方课标"],
        "dist/cijie-anchor-stories-v1.87.md": ["12 篇", "小学低年级（primary_low）", "高中（senior）", "synthetic=true / human_review=false", "参考译文"],
        "dist/cijie-teacher-class-sample-v1.87.md": ["v1.87", "SYN-V187-01", "synthetic=true / human_review=false"],
    }
    for rel, toks in doc_tokens.items():
        if not (ROOT / rel).is_file():
            chk("doc:" + rel, False, "missing")
            continue
        t = _read(rel)
        miss = [x for x in toks if x not in t]
        chk("doc:" + rel, not miss and len(t) > 150, "missing=" + ",".join(miss))

    for name in ["load_anchor_stories_v187", "audit_anchor_stories_v187", "build_course_packs_v187", "build_advanced_packs_v187",
                 "build_stage_course_pack_v187", "build_course_map_v187", "new_learning_state_v187", "set_load_level_v187",
                 "record_practice_v187", "build_skill_review_queue_v187", "build_mastery_profile_v187", "summarize_learning_state_v187",
                 "build_daily_plan_v187", "build_next_steps_v187", "build_parent_summary_v187", "build_teacher_class_report_v187",
                 "render_teacher_class_report_markdown_v187", "evaluate_writing_v187", "build_weekly_check_v187",
                 "build_audio_manifest_v187", "build_audio_production_plan_v187", "build_learning_pack_v187", "learning_pack_v187_public"]:
        chk("export:" + name, callable(getattr(cijie, name, None)))
    chk("legacy_daily_plan_untouched", getattr(cijie, "build_daily_plan", None) is not None and getattr(cijie, "build_daily_plan") is not getattr(cijie, "build_daily_plan_v187"))

    try:
        pack = _j("learning_pack_v187.json")
        chk("pack_schema", pack.get("schema") == "cijie-learning-pack-v187-1.0" and pack.get("app_schema") == "cijie-learning-app-v187-1.0" and pack.get("version") == "1.87.0")
        chk("pack_flags", pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("calibrated") is False and pack.get("real_student_data") is False)
        cs = pack.get("course_summary", {})
        chk("pack_course_summary", cs.get("stage_count") == 6 and cs.get("core_words_total") == 1800 and cs.get("advanced_words_total") == 1400
            and cs.get("total_course_words") == 3200 and cs.get("total_weeks") == 128 and cs.get("unique_weekly_readers") == 128
            and cs.get("anchor_stories_unique") == 12 and cs.get("anchor_story_assignments") == 22, cs)
        aa = pack.get("anchor_story_audit_summary", {})
        chk("pack_anchor_audit_summary", aa.get("stories") == 12 and aa.get("unique_ids") == 12 and aa.get("flagged") == 0 and aa.get("passed") is True
            and aa.get("avg_word_count") == 123.8 and aa.get("avg_known_word_coverage") == 0.995, aa)
        ams = pack.get("audio_manifest_summary", {})
        chk("pack_audio_summary", ams.get("schema") == "cijie-audio-manifest-v187-1.0" and ams.get("rows") == 6540 and ams.get("word_rows") == 3200
            and ams.get("sentence_rows") == 3200 and ams.get("passage_rows") == 128 and ams.get("anchor_story_rows") == 12
            and ams.get("bundled_audio_files") == 0, ams)
        app = pack.get("audio_production_plan", {})
        chk("pack_audio_plan", app.get("schema") == "cijie-audio-production-plan-v187-1.0" and app.get("rows") == 6540
            and app.get("bundled_audio_files") == 0 and app.get("total_estimated_minutes") == 553.7
            and sum(v.get("items", 0) for v in app.get("tiers", {}).values()) == 6540
            and len(app.get("tiers", {})) == 3, app.get("tiers"))
        lp = pack.get("load_level_policy", {})
        chk("pack_load_level_policy", set(lp.keys()) == {"support", "standard", "challenge"}
            and lp.get("support", {}).get("optional_limit") == 2 and lp.get("standard", {}).get("optional_limit") == 3
            and lp.get("challenge", {}).get("optional_limit") == 5 and lp.get("challenge", {}).get("minutes_delta") == 5
            and lp.get("challenge", {}).get("challenge_extension") is True, lp)
        chk("pack_boundary_tokens", all(t in pack.get("boundary", "") for t in ["synthetic=true / human_review=false", "6,540", "0 个", "真实学生数据 0", "不是官方课标", "不是测评", "不宣称提分", "IPA 按项目决策暂不作为完全自有版权阻塞项"]))
        chk("pack_not_official", pack.get("not_official_curriculum") is True)
        chk("pack_mastery_model", pack.get("mastery_model", {}).get("rule_based") is True and pack.get("mastery_model", {}).get("not_assessment") is True
            and pack.get("mastery_model", {}).get("schema") == "cijie-mastery-profile-v187-1.0")
    except Exception as exc:  # noqa: BLE001
        chk("pack_parse", False, str(exc))

    try:
        b = _j("learning_app_build_v187.json")
        html = (ROOT / "dist" / "cijie-learning-loop-v1.87.html").read_bytes()
        chk("build_file_exists", len(html) > 3_000_000, len(html))
        chk("build_bytes_sha_match", b.get("html_bytes") == len(html) and b.get("html_sha256") == hashlib.sha256(html).hexdigest(), b.get("html_sha256"))
        chk("build_fields", b.get("version") == "1.87.0" and b.get("schema") == "cijie-learning-pack-v187-1.0" and b.get("app_schema") == "cijie-learning-app-v187-1.0")
        chk("build_course", b.get("stage_count") == 6 and b.get("core_words_total") == 1800 and b.get("advanced_words_total") == 1400
            and b.get("total_course_words") == 3200 and b.get("total_weeks") == 128 and b.get("unique_weekly_readers") == 128, b.get("total_weeks"))
        chk("build_anchor", b.get("anchor_stories_unique") == 12 and b.get("anchor_story_assignments") == 22 and b.get("anchor_story_audit_passed") is True
            and b.get("anchor_story_flagged") == 0 and b.get("anchor_story_avg_word_count") == 123.8 and b.get("anchor_story_avg_known_coverage") == 0.995)
        chk("build_readability", b.get("avg_target_word_coverage") == 1.0 and b.get("avg_known_word_coverage") == 0.996 and b.get("reader_precheck_passed") is True and b.get("reader_precheck_flagged") == 0)
        chk("build_audio", b.get("audio_manifest_rows") == 6540 and b.get("audio_word_rows") == 3200 and b.get("audio_sentence_rows") == 3200
            and b.get("audio_passage_rows") == 128 and b.get("audio_anchor_story_rows") == 12 and b.get("bundled_audio_files") == 0
            and b.get("audio_production_minutes") == 553.7)
        chk("build_grammar", b.get("grammar_scope_blocks") == 24)
        chk("build_boundary", all(t in b.get("boundary", "") for t in ["synthetic=true / human_review=false", "6,540", "0 个", "真实学生数据 0", "不是官方课标", "不是测评", "不宣称提分"]))
        txt = html.decode("utf-8")
        for tok in ["cijie_learning_loop_v187_state_", "cijie_learning_state_v187", "load_level", "challenge", "extension_reading",
                    "indexedDB", "idbPut", "hydrateStateFromIdb", "beforeunload", "visibilitychange", "锚定故事", "修订清单",
                    "句末标点", "小写 i", "重复较多的实词", "句首变化", "6,540", "synthetic=true / human_review=false", "真实学生数据 0"]:
            chk("app_token:" + tok, tok in txt)
        chk("app_no_bundled_audio", len(list((ROOT / "dist").glob("*.mp3"))) + len(list((ROOT / "dist").glob("*.wav"))) + len(list((ROOT / "dist").glob("*.m4a"))) == 0)
    except Exception as exc:  # noqa: BLE001
        chk("build_parse", False, str(exc))

    try:
        au = _j("learning_app_audit_v187.json")
        chk("audit_v187", au.get("passed") == 110 and au.get("total") == 110 and au.get("failed") == 0 and au.get("all_passed") is True, f"{au.get('passed')}/{au.get('total')}")
        sp = _j("semantic_precheck_v187.json")
        chk("semantic_precheck_v187", sp.get("cards") == 3200 and sp.get("flagged_cards") == 0 and not sp.get("issues"))
        rb = _j("readability_v187.json")
        chk("readability_v187", rb.get("passages") == 128 and rb.get("unique_passage_ids") == 128 and rb.get("avg_target_word_coverage") == 1.0
            and rb.get("low_target_coverage_rows") == 0 and rb.get("low_known_coverage_rows") == 0 and rb.get("avg_known_word_coverage") == 0.996)
        ra = _j("reader_audit_v187.json")
        chk("reader_audit_v187", ra.get("readers") == 128 and ra.get("unique_ids") == 128 and ra.get("flagged") == 0 and ra.get("passed") is True)
        an = _j("anchor_story_audit_v187.json")
        chk("anchor_story_audit_v187", an.get("stories") == 12 and an.get("unique_ids") == 12 and an.get("flagged") == 0 and an.get("passed") is True
            and an.get("avg_word_count") == 123.8 and an.get("avg_known_word_coverage") == 0.995 and an.get("min_known_word_coverage") == 0.971
            and an.get("avg_focus_words") == 17.4 and an.get("min_focus_words") == 3)
        chk("anchor_story_by_stage", an.get("by_stage") == {"primary_low": 2, "primary_mid": 2, "primary_high": 2, "bridge": 2, "junior": 2, "senior": 2}, an.get("by_stage"))
        am = _j("audio_manifest_v187.json")
        chk("audio_manifest_v187", am.get("rows") == 6540 and am.get("word_rows") == 3200 and am.get("sentence_rows") == 3200
            and am.get("passage_rows") == 128 and am.get("anchor_story_rows") == 12 and am.get("bundled_audio_files") == 0
            and len(am.get("items", [])) == 6540)
        chk("audio_manifest_pending", all(it.get("status") == "pending_own_recording_or_buyout_license" and it.get("bundled") is False for it in am.get("items", [])))
        ap = _j("audio_production_plan_v187.json")
        tr = ap.get("tiers", {})
        chk("audio_plan_v187", ap.get("rows") == 6540 and ap.get("bundled_audio_files") == 0 and ap.get("total_estimated_minutes") == 553.7
            and [v.get("items") for v in tr.values()] == [940, 3200, 2400], tr)
        chk("audio_plan_ops", len(ap.get("batches", [])) >= 7 and len(ap.get("qc_checklist", [])) >= 6 and len(ap.get("rights_record_template", [])) >= 8,
            (len(ap.get("batches", [])), len(ap.get("qc_checklist", [])), len(ap.get("rights_record_template", []))))
        cq = _j("content_quality_v187.json")
        chk("content_quality_v187", cq.get("cards") == 3200 and cq.get("blockers") == 0 and cq.get("issue_cards") == 0 and cq.get("passed") is True)
        rc = _j("review_calibration_v187.json")
        chk("review_calibration_v187", rc.get("reviewed_hint_rows") == 33 and rc.get("classification_counts") == {"likely_false_positive": 26, "needs_human_spotcheck": 7}
            and rc.get("human_review") is False and all(r.get("human_review") is False for r in rc.get("rows", [])), rc.get("classification_counts"))
        tc = _j("teacher_class_report_sample_v187.json")
        chk("teacher_sample_v187", tc.get("version") == "1.87.0" and tc.get("synthetic") is True and tc.get("human_review") is False
            and len(tc.get("students", [])) == 3 and any(l.get("student_id") == "SYN-V187-01" for l in tc.get("students", [])), list(tc.keys())[:8])
        hs = _j("project_health_v187.json")
        chk("health_v187", hs.get("ok") is True and hs.get("total") == 39 and hs.get("passed") == 39 and hs.get("failed") == 0, f"{hs.get('passed')}/{hs.get('total')}")
        hg = _j("history_guard_v187.json")
        chk("history_guard_v187", hg.get("ok") is True and hg.get("passed") == hg.get("total") and hg.get("total", 0) >= 65, f"{hg.get('passed')}/{hg.get('total')}")
        chk("frozen_v186_intact", _j("learning_app_audit_v186.json").get("passed") == 77 and _j("project_health_v186.json").get("passed") == 27
            and _j("doc_consistency_v186.json").get("passed") == 69)
    except Exception as exc:  # noqa: BLE001
        chk("reports_parse", False, str(exc))

    try:
        dd = ROOT / "dist_data" / "cijie-1.87.0"
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_1_87_manifest", dd.is_dir() and m.get("lexicon_version") == "1.87.0" and m.get("counts", {}).get("lexicon") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("human_reviewed") is False, m.get("counts"))
        chk("dist_data_stage_packs_v187", sp.get("version") == "1.87.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and len(sp.get("files", {})) == 22,
            (sp.get("version"), sp.get("totals", {}).get("rows"), len(sp.get("files", {}))))
        nd = (dd / "NOTICE").read_bytes() if (dd / "NOTICE").is_file() else b""
        chk("dist_data_notice_synced_v187", nd == (ROOT / "NOTICE").read_bytes() and len(nd) > 3000, len(nd))
    except Exception as exc:  # noqa: BLE001
        chk("dist_data_v187", False, str(exc))

    try:
        y = _read(".github/workflows/ci.yml")
        chk("ci_v187_job", "v187_reading_alignment_and_mastery" in y and "scripts/rebuild_v187.py" in y and "tests.test_v87" in y and "doc_consistency_v187.py" in y)
        chk("ci_v186_frozen_only", "v186_frozen_artifacts" in y and "rebuild_v186.py" not in y and "tests.test_v86" in y)
    except Exception as exc:  # noqa: BLE001
        chk("ci_parse", False, str(exc))

    failed = [c for c in checks if not c["ok"]]
    return {"version": cijie.__version__, "ok": not failed, "issues": [c["name"] + ": " + c["detail"] for c in failed],
            "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": list(checks)}


def main() -> int:
    out = check()
    (R / "doc_consistency_v187.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v187: {out['passed']}/{out['total']} passed")
    for issue in out["issues"]:
        print("FAIL", issue[:220])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())