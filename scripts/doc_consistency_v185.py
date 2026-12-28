# -*- coding: utf-8 -*-
"""v1.85 文档一致性守卫：版本号、当前版本块、历史标记、关键文档口径与禁用宣称。"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402


def _read(p: str) -> str:
    return (ROOT / p).read_text(encoding="utf-8")


def check() -> dict:
    checks: list[dict] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    chk("version_is_1_85_0", cijie.__version__ == "1.85.0", cijie.__version__)
    for f in ["pyproject.toml", "CITATION.cff", ".zenodo.json"]:
        chk("version_in_" + f, "1.85.0" in _read(f), f)
    chk("pyproject_description_v185", "3,200" in _read("pyproject.toml") and "128 周" in _read("pyproject.toml"))
    chk("pyproject_package_data", "data/*.tsv" in _read("pyproject.toml") and "templates/*.html" in _read("pyproject.toml"))
    chk("notice_current", "当前发行版：v1.85.0" in _read("NOTICE") and "dist_data/cijie-1.85.0" in _read("NOTICE"))
    chk("notice_v185_section", "学习端 v1.85 产物" in _read("NOTICE"))

    rd = _read("README.md")
    chk("readme_v185_current", "**v1.85 当前版本" in rd and "v1.84 历史版本" in rd)
    chk("readme_v185_tokens", all(t in rd.split("**v1.84 历史版本")[0] for t in ["3,200", "128 周", "进阶课程包", "阅读问答", "句内填空", "写作工作台", "跟读自评", "可解码性画像"]))
    chk("readme_no_overclaims", not any(x in rd for x in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分"]))
    chk("readme_boundary", "真实学生数据 0" in rd and "synthetic=true / human_review=false" in rd)

    cl = _read("CHANGELOG.md")
    chk("changelog_v185", "## [1.85.0] — 2026-12-28" in cl and cl.index("[1.85.0]") < cl.index("[1.84.0]"))
    rm = _read("docs/ROADMAP.md")
    chk("roadmap_v185", "**v1.85 更新" in rm and "v1.84 历史更新" in rm and rm.index("v1.85 更新") < rm.index("v1.84 历史更新"))
    mc = _read("docs/MODEL_CARD.md")
    chk("model_card_v185_current", "v1.85 当前版本" in mc and "v1.84 历史版本" in mc and "**v1.84 当前版本" not in mc)
    dc = _read("docs/DATA_CARD.md")
    chk("data_card_v185_current", "v1.85 当前版本" in dc and "v1.84 历史版本" in dc and "**v1.84 当前版本" not in dc)

    doc_tokens = {
        "docs/UPGRADE_NOTES_v1.85.md": ["3,200", "128", "210", "synthetic=true / human_review=false", "0.016"],
        "docs/LEARNING_LOOP_v1.85.md": ["3,200", "128", "阅读问答", "句内填空", "写作工作台", "跟读自评", "错因诊断", "不是官方课标"],
        "docs/SEMANTIC_QA_v1.85.md": ["3,200", "0.016", "synthetic=true / human_review=false", "0 行"],
        "docs/REVIEW_WORKBENCH_v1.85.md": ["375", "pending_human_review", "hold_low_priority"],
        "docs/READABILITY_v1.85.md": ["128", "0.016", "低覆盖", "不能据此宣称"],
        "docs/AUDIO_MANIFEST_v1.85.md": ["6,400", "0 个", "pending_own_recording_or_buyout_license"],
        "docs/TEACHER_CLASS_REPORT_v1.85.md": ["SYN-V185-01", "synthetic"],
        "docs/PROJECT_HEALTH_v1.85.md": ["66/66", "0.016", "真实学生数据 0", "仍未解决"],
    }
    for p, toks in doc_tokens.items():
        t = _read(p)
        missing = [x for x in toks if x not in t]
        chk("doc_tokens_" + p, not missing, missing or "ok")
    for p in ["docs/LEARNING_LOOP_v1.85.md", "docs/SEMANTIC_QA_v1.85.md", "docs/READABILITY_v1.85.md", "docs/PROJECT_HEALTH_v1.85.md", "docs/UPGRADE_NOTES_v1.85.md"]:
        t = _read(p)
        chk("doc_no_overclaim_" + p, not any(x in t for x in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分"]))
    chk("dist_guide_matches_doc", _read("dist/cijie-learning-loop-guide-v1.85.md") == _read("docs/LEARNING_LOOP_v1.85.md"))
    chk("dist_teacher_matches_doc", _read("dist/cijie-teacher-class-sample-v1.85.md") == _read("docs/TEACHER_CLASS_REPORT_v1.85.md"))
    tpl = _read("src/cijie/templates/learning_loop_v185.html")
    chk("template_synthetic_marker", "synthetic=true / human_review=false" in tpl and "不是标准化测评" in tpl and "不是官方课标" in tpl)

    doc_tokens.update({
        "docs/SDK_AND_API.md": ["v1.85 更新", "1.85.0", "build_learning_pack_v185", "cijie-learning-app-v185-1.0", "6,400", "3,145", "example_zh", 'policy="v1.59"'],
        "docs/LEXICON.md": ["v1.85 更新", "1.85.0", "15,753", "3,200", "210", "6,400"],
        "docs/GRADE_ALIGNMENT.md": ["v1.85 更新", "1.85.0", "3,200", "128 周", "不是官方课标", "LEARNING_LOOP_v1.85.md"],
        "docs/ROADMAP.md": ["v1.85 更新", "3,200", "210", "66/66", "synthetic=true / human_review=false"],
        "CITATION.cff": ["version: 1.85.0", "Version 1.85 adds", "3,200", "synthetic=true / human_review=false"],
        "CHANGELOG.md": ["## [1.85.0] — 2026-12-28", "learning_loop_v185.py", "3,200", "210", "6,400", "synthetic=true / human_review=false"],
    })
    for p, toks in doc_tokens.items():
        if not (ROOT / p).exists():
            chk("doc_exists_" + p, False, "missing")
            continue
        txt = _read(p)
        missing = [x for x in toks if x not in txt]
        chk("doc_meta_tokens_" + p, not missing and len(txt) > 200, missing or "ok")

    chk("top_level_exports_v185", all(hasattr(cijie, n) for n in (
        "PACK_SCHEMA_V185", "APP_SCHEMA_V185", "TRACK_ORDER_V185", "REVIEW_RATINGS_V185", "AI_PANEL_SCHEMA_V185",
        "build_course_packs_v185", "build_stage_course_pack_v185", "build_advanced_packs_v185", "build_course_map_v185",
        "build_learning_pack_v185", "build_placement_test_v185", "score_placement_v185", "new_learning_state_v185",
        "record_practice_v185", "record_self_assessment_v185", "due_cards_v185", "summarize_learning_state_v185",
        "build_daily_plan_v185", "build_parent_summary_v185", "build_teacher_class_report_v185",
        "render_teacher_class_report_markdown_v185", "load_course_depth_supplement_v185", "depth_supplement_stats_v185",
        "precheck_course_semantics_v185", "build_ai_panel_review_v185", "build_audio_manifest_v185", "audit_readability_v185")),
        "v1.85 exports present")
    chk("legacy_build_daily_plan_preserved", callable(getattr(cijie, "build_daily_plan", None))
        and cijie.build_daily_plan not in (cijie.build_daily_plan_v183, cijie.build_daily_plan_v184, cijie.build_daily_plan_v185),
        "review.build_daily_plan preserved")

    pack = json.loads(_read("reports/v1.18/learning_pack_v185.json"))
    cs = pack.get("course_summary", {})
    cps = pack.get("stage_course_packs", {})
    aps = pack.get("stage_advanced_packs", {})
    dss = pack.get("depth_supplement_summary", {})
    ss = dss.get("senior_core_stats", {})
    chk("learning_pack_v185", pack.get("version") == "1.85.0" and pack.get("schema") == "cijie-learning-pack-v185-1.0"
        and pack.get("app_schema") == "cijie-learning-app-v185-1.0" and pack.get("synthetic") is True
        and pack.get("human_review") is False and pack.get("real_student_data") is False
        and pack.get("not_official_curriculum") is True
        and list(cps.keys()) == list(aps.keys()) == ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"]
        and all(cps[k].get("word_count") == 300 and len(cps[k].get("weeks", [])) == 12 for k in cps)
        and sum(aps[k].get("word_count", 0) for k in aps) == 1400
        and aps["primary_low"].get("word_count") == 100 and aps["primary_mid"].get("word_count") == 100
        and aps["primary_low"].get("track") == "advanced"
        and cs.get("core_words_total") == 1800 and cs.get("advanced_words_total") == 1400
        and cs.get("total_course_words") == 3200 and cs.get("total_weeks") == 128 and cs.get("total_reading_weeks") == 128
        and dss.get("rows") == 210 and dss.get("all_have_six_fields") is True
        and ss.get("words") == 300 and ss.get("with_depth") == 300 and ss.get("with_usage") == 300
        and ss.get("with_phrases") == 225 and ss.get("with_senses") == 15,
        f"core={cs.get('core_words_total')} adv={cs.get('advanced_words_total')} weeks={cs.get('total_weeks')}")

    build = json.loads(_read("reports/v1.18/learning_app_build_v185.json"))
    app = ROOT / build.get("html_path", "")
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    chk("learning_app_file_matches_build_v185", app.exists() and len(app_bytes) == build.get("html_bytes")
        and app_sha == build.get("html_sha256") and build.get("html_path") == "dist/cijie-learning-loop-v1.85.html",
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")
    chk("learning_app_build_v185", build.get("version") == "1.85.0" and build.get("synthetic") is True
        and build.get("human_review") is False and build.get("real_student_data") is False and build.get("calibrated") is False
        and build.get("stage_count") == 6 and build.get("core_words_total") == 1800 and build.get("advanced_words_total") == 1400
        and build.get("total_course_words") == 3200 and build.get("total_weeks") == 128 and build.get("placement_items") == 42
        and build.get("audio_manifest_rows") == 6400 and build.get("bundled_audio_files") == 0
        and build.get("depth_supplement_rows") == 210 and len(build.get("product_features", [])) >= 13,
        f"bytes={build.get('html_bytes')}")

    audit = json.loads(_read("reports/v1.18/learning_app_audit_v185.json"))
    chk("learning_app_audit_v185", audit.get("version") == "1.85.0" and audit.get("passed") == 66
        and audit.get("failed") == 0 and audit.get("all_passed") is True and audit.get("issues") == [] and len(audit.get("checks", [])) == 66
        and audit.get("html_sha256") == app_sha and audit.get("html_bytes") == len(app_bytes)
        and any(c.get("name", "").endswith("js syntax") and c.get("ok") is True for c in audit.get("checks", [])),
        f"passed={audit.get('passed')}/{audit.get('total')}")

    sem = json.loads(_read("reports/v1.18/semantic_precheck_v185.json"))
    chk("semantic_precheck_v185", sem.get("version") == "1.85.0" and sem.get("cards") == 3200 and sem.get("flagged_cards") == 0
        and sem.get("issues") == [] and sem.get("synthetic") is True and sem.get("human_review") is False
        and sem.get("real_student_data") is False, f"cards={sem.get('cards')} flagged={sem.get('flagged_cards')}")

    rdj = json.loads(_read("reports/v1.18/readability_v185.json"))
    chk("readability_v185", rdj.get("version") == "1.85.0" and rdj.get("passages") == 128 and rdj.get("core_passages") == 72
        and rdj.get("advanced_revisit_rows") == 56 and rdj.get("avg_target_word_coverage") == 0.016
        and rdj.get("avg_in_lexicon_token_ratio") == 0.834 and rdj.get("low_target_coverage_rows") == 126
        and len(rdj.get("rows", [])) == 128 and rdj.get("synthetic") is True and rdj.get("human_review") is False,
        f"passages={rdj.get('passages')} low={rdj.get('low_target_coverage_rows')}")
    with (ROOT / "reports" / "v1.18" / "readability_v185.csv").open(encoding="utf-8-sig", newline="") as fh:
        rdrows = list(csv.DictReader(fh))
    chk("readability_csv_v185", len(rdrows) == 128, f"rows={len(rdrows)}")

    ap = json.loads(_read("reports/v1.18/ai_panel_review_v185.json"))
    chk("ai_panel_review_v185", ap.get("version") == "1.85.0" and ap.get("reviewer_type") == "ai_simulated_panel_rules_v185"
        and ap.get("cards") == 3200 and ap.get("action_counts") == {"accept_ai_simulated": 3167, "revise_hint": 33}
        and ap.get("flagged_cards") == 33 and ap.get("workbench_rows") == 375
        and ap.get("workbench_action_counts") == {"hold_low_priority": 228, "recommend_rewrite_before_human_review": 126, "recommend_human_review": 21}
        and ap.get("synthetic") is True and ap.get("human_review") is False and ap.get("real_student_data") is False,
        f"actions={ap.get('action_counts')}")

    wb = json.loads(_read("reports/v1.18/review_workbench_v185.json"))
    chk("review_workbench_v185", wb.get("version") == "1.85.0" and wb.get("rows") == 375 and wb.get("reviewed") == 0
        and wb.get("status") == "pending_human_review" and wb.get("course_cards_prechecked") == 3200
        and wb.get("synthetic") is True and wb.get("human_review") is False, f"rows={wb.get('rows')}")
    with (ROOT / "reports" / "v1.18" / "review_workbench_v185.csv").open(encoding="utf-8-sig", newline="") as fh:
        wrows = list(csv.DictReader(fh))
    chk("review_workbench_csv_v185", len(wrows) == 375 and all(r["status"] == "pending_human_review" for r in wrows)
        and all(r["review_decision"] == "" and r["reviewed_at"] == "" for r in wrows)
        and all(r["ai_panel_status"] == "suggested_only_not_human_review" for r in wrows), f"rows={len(wrows)}")

    am = json.loads(_read("reports/v1.18/audio_manifest_v185.json"))
    chk("audio_manifest_v185", am.get("version") == "1.85.0" and am.get("rows") == 6400 and am.get("word_rows") == 3200
        and am.get("sentence_rows") == 3200 and am.get("bundled_audio_files") == 0 and len(am.get("items", [])) == 6400
        and all(x.get("bundled") is False and x.get("status") == "pending_own_recording_or_buyout_license" for x in am.get("items", [])),
        f"rows={am.get('rows')}")
    audio = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    chk("no_bundled_audio_files_v185", audio == [], str(audio))

    tea = json.loads(_read("reports/v1.18/teacher_class_report_sample_v185.json"))
    chk("teacher_class_report_sample_v185", tea.get("version") == "1.85.0" and tea.get("student_count") == 3
        and tea.get("synthetic") is True and tea.get("human_review") is False and tea.get("real_student_data") is False
        and tea.get("not_standardized_assessment") is True and tea.get("course_version") == "v1.85",
        f"students={tea.get('student_count')}")

    health = json.loads(_read("reports/v1.18/project_health_v185.json"))
    hs = health.get("summary", {})
    chk("project_health_v185", health.get("version") == "1.85.0" and health.get("ok") is True
        and health.get("passed") == health.get("total") == 22 and hs.get("core_words") == 1800
        and hs.get("advanced_words") == 1400 and hs.get("total_words") == 3200 and hs.get("weeks") == 128
        and hs.get("senior_depth") == "300/300" and hs.get("senior_senses") == "15/300"
        and hs.get("readability_avg_target_coverage") == 0.016 and hs.get("audio_manifest_rows") == 6400
        and hs.get("bundled_audio") == 0, f"version={health.get('version')} passed={health.get('passed')}/{health.get('total')}")
    hg = json.loads(_read("reports/v1.18/history_guard_v185.json"))
    chk("history_guard_v185", hg.get("version") == "1.85.0" and hg.get("ok") is True
        and hg.get("passed") == hg.get("total") == 24, f"passed={hg.get('passed')}/{hg.get('total')}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    chk("notice_src_copy_synced_v185", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    dd = ROOT / "dist_data" / "cijie-1.85.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        chk("dist_data_1_85_manifest", m.get("lexicon_version") == "1.85.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        chk("dist_data_stage_packs_v185", sp.get("version") == "1.85.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        chk("dist_data_notice_synced_v185", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        chk("dist_data_1_85_exists", False, "dist_data/cijie-1.85.0 missing")

    failed = [c for c in checks if not c["ok"]]
    return {"version": cijie.__version__, "ok": not failed, "issues": [c["name"] + ": " + c["detail"] for c in failed], "checks": checks, "total": len(checks), "passed": len(checks) - len(failed)}


def main() -> int:
    out = check()
    (ROOT / "reports" / "v1.18" / "doc_consistency_v185.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v185: {out['passed']}/{out['total']} passed")
    for issue in out["issues"]:
        print("FAIL", issue[:220])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())