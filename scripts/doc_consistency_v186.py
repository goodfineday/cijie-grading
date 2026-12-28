# -*- coding: utf-8 -*-
"""v1.86 文档一致性守卫：版本号、当前/历史口径、统计数字、报告产物与禁用宣称。"""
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

    chk("version_is_1_86_0", cijie.__version__ == "1.86.0", cijie.__version__)
    for f in ["pyproject.toml", "CITATION.cff", ".zenodo.json"]:
        chk("version_in_" + f, "1.86.0" in _read(f), f)
    chk("pyproject_description_v186", "6,528" in _read("pyproject.toml") and "词境读本" in _read("pyproject.toml"))
    chk("pyproject_package_data", "data/*.tsv" in _read("pyproject.toml") and "templates/*.html" in _read("pyproject.toml"))
    chk("notice_current", "当前发行版：v1.86.0" in _read("NOTICE") and "dist_data/cijie-1.86.0" in _read("NOTICE"))
    chk("notice_v186_section", "学习端 v1.86 产物" in _read("NOTICE") and "6,528 行" in _read("NOTICE"))

    rd = _read("README.md")
    chk("readme_v186_current", "**v1.86 当前版本" in rd and "v1.85 历史版本" in rd)
    chk("readme_v186_tokens", all(t in rd.split("**v1.85 历史版本")[0] for t in ["3,200", "128 周", "词境读本", "四维掌握度", "10 分钟", "25 分钟", "6,528", "不是连续叙事故事"]))
    chk("readme_no_overclaims", not any(x in rd for x in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分"]))
    chk("readme_boundary", "真实学生数据 0" in rd and "synthetic=true / human_review=false" in rd)

    cl = _read("CHANGELOG.md")
    chk("changelog_v186", "## [1.86.0] — 2026-12-28" in cl and cl.index("[1.86.0]") < cl.index("[1.85.0]"))
    rm = _read("docs/ROADMAP.md")
    chk("roadmap_v186", "**v1.86 更新" in rm and "v1.85 历史更新" in rm and rm.index("v1.86 更新") < rm.index("v1.85 历史更新"))
    mc = _read("docs/MODEL_CARD.md")
    chk("model_card_v186_current", "v1.86 当前版本" in mc and "v1.85 历史版本" in mc and "**v1.85 当前版本" not in mc)
    dc = _read("docs/DATA_CARD.md")
    chk("data_card_v186_current", "v1.86 当前版本" in dc and "v1.85 历史版本" in dc and "**v1.85 当前版本" not in dc)

    doc_tokens = {
        "docs/UPGRADE_NOTES_v1.86.md": ["1.000", "0.996", "6,528", "不是连续叙事故事", "24 个", "不是自动评分"],
        "docs/LEARNING_LOOP_v1.86.md": ["3,200", "128", "词境读本", "四维掌握", "10 分钟", "25 分钟", "6,528", "不是官方课标", "不是连续叙事故事"],
        "docs/SEMANTIC_QA_v1.86.md": ["3,200", "flagged=0", "0.996", "6,528", "真实学生数据 0"],
        "docs/READABILITY_v1.86.md": ["128", "1.000", "0.996", "不是连续叙事故事", "不是真实学生可解码性测量"],
        "docs/AUDIO_MANIFEST_v1.86.md": ["6,528", "128", "0 个", "pending_own_recording_or_buyout_license"],
        "docs/GRAMMAR_SCOPE_v1.86.md": ["24 个", "不是官方课标", "不自动评分"],
        "docs/MASTERY_v1.86.md": ["四维", "认读", "听辨", "拼写", "运用", "不是自动评分"],
        "docs/TEACHER_CLASS_REPORT_v1.86.md": ["SYN-V186-01", "v1.86", "synthetic"],
        "docs/PROJECT_HEALTH_v1.86.md": ["77/77", "1.000", "真实学生数据 0", "仍未解决"],
    }
    for p, toks in doc_tokens.items():
        t = _read(p)
        missing = [x for x in toks if x not in t]
        chk("doc_tokens_" + p, not missing, missing or "ok")
    for p in ["docs/LEARNING_LOOP_v1.86.md", "docs/SEMANTIC_QA_v1.86.md", "docs/READABILITY_v1.86.md", "docs/GRAMMAR_SCOPE_v1.86.md", "docs/MASTERY_v1.86.md", "docs/PROJECT_HEALTH_v1.86.md", "docs/UPGRADE_NOTES_v1.86.md"]:
        t = _read(p)
        chk("doc_no_overclaim_" + p, not any(x in t for x in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分", "绝对零风险"]))
    chk("dist_guide_matches_doc", _read("dist/cijie-learning-loop-guide-v1.86.md") == _read("docs/LEARNING_LOOP_v1.86.md"))
    chk("dist_teacher_matches_doc", _read("dist/cijie-teacher-class-sample-v1.86.md") == _read("docs/TEACHER_CLASS_REPORT_v1.86.md"))
    tpl = _read("src/cijie/templates/learning_loop_v186.html")
    chk("template_synthetic_marker", "synthetic=true / human_review=false" in tpl and "不是标准化测评" in tpl and "不是官方课标" in tpl and "不是连续叙事故事" in tpl)

    doc_tokens.update({
        "docs/SDK_AND_API.md": ["v1.86 更新", "1.86.0", "build_learning_pack_v186", "cijie-learning-app-v186-1.0", "6,528", "3,145", "example_zh", 'policy="v1.59"'],
        "docs/LEXICON.md": ["v1.86 更新", "1.86.0", "15,753", "3,200", "128", "6,528"],
        "docs/GRADE_ALIGNMENT.md": ["v1.86 更新", "1.86.0", "3,200", "128 周", "不是官方课标", "LEARNING_LOOP_v1.86.md"],
        "docs/ROADMAP.md": ["v1.86 更新", "3,200", "1.000", "77/77", "synthetic=true / human_review=false"],
        "CITATION.cff": ["version: 1.86.0", "Version 1.86 adds", "3,200", "synthetic=true / human_review=false"],
        "CHANGELOG.md": ["## [1.86.0] — 2026-12-28", "learning_loop_v186.py", "3,200", "6,528", "synthetic=true / human_review=false"],
    })
    for p, toks in doc_tokens.items():
        if not (ROOT / p).exists():
            chk("doc_exists_" + p, False, "missing")
            continue
        txt = _read(p)
        missing = [x for x in toks if x not in txt]
        chk("doc_meta_tokens_" + p, not missing and len(txt) > 200, missing or "ok")

    chk("top_level_exports_v186", all(hasattr(cijie, n) for n in (
        "PACK_SCHEMA_V186", "APP_SCHEMA_V186", "SKILL_DIMENSIONS_V186", "STAGE_TASK_PLAN_V186",
        "build_course_packs_v186", "build_stage_course_pack_v186", "build_advanced_packs_v186", "build_course_map_v186",
        "build_grammar_scope_v186", "audit_readability_v186", "precheck_weekly_readers_v186", "build_audio_manifest_v186",
        "new_learning_state_v186", "record_practice_v186", "build_mastery_profile_v186", "summarize_learning_state_v186",
        "build_daily_plan_v186", "build_parent_summary_v186", "build_teacher_class_report_v186",
        "render_teacher_class_report_markdown_v186", "build_writing_rubric_v186", "evaluate_writing_v186",
        "build_speaking_rubric_v186", "build_weekly_check_v186", "build_learning_pack_v186")), "v1.86 exports present")
    chk("legacy_build_daily_plan_preserved", callable(getattr(cijie, "build_daily_plan", None))
        and cijie.build_daily_plan not in (cijie.build_daily_plan_v183, cijie.build_daily_plan_v184, cijie.build_daily_plan_v185, cijie.build_daily_plan_v186),
        "review.build_daily_plan preserved")

    pack = json.loads(_read("reports/v1.18/learning_pack_v186.json"))
    cs = pack.get("course_summary", {})
    cps = pack.get("stage_course_packs", {})
    aps = pack.get("stage_advanced_packs", {})
    rs = pack.get("readability_summary", {})
    chk("learning_pack_v186", pack.get("version") == "1.86.0" and pack.get("schema") == "cijie-learning-pack-v186-1.0"
        and pack.get("app_schema") == "cijie-learning-app-v186-1.0" and pack.get("synthetic") is True
        and pack.get("human_review") is False and pack.get("real_student_data") is False
        and pack.get("not_official_curriculum") is True
        and list(cps.keys()) == list(aps.keys()) == ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"]
        and all(cps[k].get("word_count") == 300 and len(cps[k].get("weeks", [])) == 12 for k in cps)
        and sum(aps[k].get("word_count", 0) for k in aps) == 1400
        and cs.get("core_words_total") == 1800 and cs.get("advanced_words_total") == 1400
        and cs.get("total_course_words") == 3200 and cs.get("total_weeks") == 128
        and rs.get("unique_passage_ids") == 128 and rs.get("avg_target_word_coverage") == 1.0
        and rs.get("avg_known_word_coverage", 0) >= 0.99 and rs.get("low_target_coverage_rows") == 0
        and pack.get("audio_manifest_summary") == {"rows": 6528, "word_rows": 3200, "sentence_rows": 3200, "passage_rows": 128, "bundled_audio_files": 0},
        f"core={cs.get('core_words_total')} adv={cs.get('advanced_words_total')} weeks={cs.get('total_weeks')}")

    build = json.loads(_read("reports/v1.18/learning_app_build_v186.json"))
    app = ROOT / build.get("html_path", "")
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    chk("learning_app_file_matches_build_v186", app.exists() and len(app_bytes) == build.get("html_bytes")
        and app_sha == build.get("html_sha256") and build.get("html_path") == "dist/cijie-learning-loop-v1.86.html",
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")
    chk("learning_app_build_v186", build.get("version") == "1.86.0" and build.get("synthetic") is True
        and build.get("human_review") is False and build.get("real_student_data") is False and build.get("calibrated") is False
        and build.get("stage_count") == 6 and build.get("core_words_total") == 1800 and build.get("advanced_words_total") == 1400
        and build.get("total_course_words") == 3200 and build.get("total_weeks") == 128
        and build.get("unique_weekly_readers") == 128 and build.get("avg_target_word_coverage") == 1.0
        and build.get("reader_precheck_passed") is True and build.get("reader_precheck_flagged") == 0
        and build.get("audio_manifest_rows") == 6528 and build.get("audio_passage_rows") == 128
        and build.get("bundled_audio_files") == 0 and build.get("grammar_scope_blocks") == 24
        and len(build.get("product_features", [])) >= 20, f"bytes={build.get('html_bytes')}")

    audit = json.loads(_read("reports/v1.18/learning_app_audit_v186.json"))
    chk("learning_app_audit_v186", audit.get("version") == "1.86.0" and audit.get("passed") == 77
        and audit.get("failed") == 0 and audit.get("all_passed") is True and audit.get("issues") == []
        and len(audit.get("checks", [])) == 77
        and audit.get("html_sha256") == app_sha and audit.get("html_bytes") == len(app_bytes)
        and any(c.get("name", "").endswith("js syntax") and c.get("ok") is True for c in audit.get("checks", [])),
        f"passed={audit.get('passed')}/{audit.get('total')}")

    sem = json.loads(_read("reports/v1.18/semantic_precheck_v186.json"))
    chk("semantic_precheck_v186", sem.get("version") == "1.86.0" and sem.get("cards") == 3200 and sem.get("flagged_cards") == 0
        and sem.get("issues") == [] and sem.get("synthetic") is True and sem.get("human_review") is False
        and sem.get("real_student_data") is False, f"cards={sem.get('cards')} flagged={sem.get('flagged_cards')}")

    rdj = json.loads(_read("reports/v1.18/readability_v186.json"))
    chk("readability_v186", rdj.get("version") == "1.86.0" and rdj.get("passages") == 128 and rdj.get("core_passages") == 72
        and rdj.get("advanced_passages") == 56 and rdj.get("unique_passage_ids") == 128
        and rdj.get("avg_target_word_coverage") == 1.0 and rdj.get("min_target_word_coverage") == 1.0
        and rdj.get("low_target_coverage_rows") == 0 and rdj.get("low_known_coverage_rows") == 0
        and rdj.get("avg_known_word_coverage", 0) >= 0.99 and len(rdj.get("rows", [])) == 128
        and rdj.get("synthetic") is True and rdj.get("human_review") is False,
        f"passages={rdj.get('passages')} cov={rdj.get('avg_target_word_coverage')}")
    with (ROOT / "reports" / "v1.18" / "readability_v186.csv").open(encoding="utf-8-sig", newline="") as fh:
        rdrows = list(csv.DictReader(fh))
    chk("readability_csv_v186", len(rdrows) == 128 and all(float(r["target_word_coverage"]) == 1.0 for r in rdrows), f"rows={len(rdrows)}")
    pre = json.loads(_read("reports/v1.18/reader_audit_v186.json"))
    chk("reader_audit_v186", pre.get("version") == "1.86.0" and pre.get("readers") == 128 and pre.get("unique_ids") == 128
        and pre.get("flagged") == 0 and pre.get("passed") is True, f"flagged={pre.get('flagged')}")

    am = json.loads(_read("reports/v1.18/audio_manifest_v186.json"))
    chk("audio_manifest_v186", am.get("version") == "1.86.0" and am.get("rows") == 6528 and am.get("word_rows") == 3200
        and am.get("sentence_rows") == 3200 and am.get("passage_rows") == 128 and am.get("bundled_audio_files") == 0
        and len(am.get("items", [])) == 6528
        and all(x.get("bundled") is False and x.get("status") == "pending_own_recording_or_buyout_license" for x in am.get("items", [])),
        f"rows={am.get('rows')}")
    audio = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    chk("no_bundled_audio_files_v186", audio == [], str(audio))

    tea = json.loads(_read("reports/v1.18/teacher_class_report_sample_v186.json"))
    chk("teacher_class_report_sample_v186", tea.get("version") == "1.86.0" and tea.get("student_count") == 3
        and tea.get("synthetic") is True and tea.get("human_review") is False and tea.get("real_student_data") is False
        and tea.get("not_standardized_assessment") is True and tea.get("course_version") == "v1.86",
        f"students={tea.get('student_count')}")

    health = json.loads(_read("reports/v1.18/project_health_v186.json"))
    hs = health.get("summary", {})
    chk("project_health_v186", health.get("version") == "1.86.0" and health.get("ok") is True
        and health.get("passed") == health.get("total") == 27 and hs.get("core_words") == 1800
        and hs.get("advanced_words") == 1400 and hs.get("total_words") == 3200 and hs.get("weeks") == 128
        and hs.get("weekly_readers") == 128 and hs.get("avg_target_word_coverage") == 1.0
        and hs.get("audio_manifest_rows") == 6528 and hs.get("bundled_audio") == 0
        and hs.get("grammar_blocks") == 24 and hs.get("stage_minutes") == [10, 12, 15, 18, 20, 25],
        f"version={health.get('version')} passed={health.get('passed')}/{health.get('total')}")
    hg = json.loads(_read("reports/v1.18/history_guard_v186.json"))
    chk("history_guard_v186", hg.get("version") == "1.86.0" and hg.get("ok") is True
        and hg.get("passed") == hg.get("total") == 43, f"passed={hg.get('passed')}/{hg.get('total')}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    chk("notice_src_copy_synced_v186", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    dd = ROOT / "dist_data" / "cijie-1.86.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        chk("dist_data_1_86_manifest", m.get("lexicon_version") == "1.86.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        chk("dist_data_stage_packs_v186", sp.get("version") == "1.86.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        chk("dist_data_notice_synced_v186", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        chk("dist_data_1_86_exists", False, "dist_data/cijie-1.86.0 missing")

    failed = [c for c in checks if not c["ok"]]
    return {"version": cijie.__version__, "ok": not failed, "issues": [c["name"] + ": " + c["detail"] for c in failed], "checks": checks, "total": len(checks), "passed": len(checks) - len(failed)}


def main() -> int:
    out = check()
    (ROOT / "reports" / "v1.18" / "doc_consistency_v186.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v186: {out['passed']}/{out['total']} passed")
    for issue in out["issues"]:
        print("FAIL", issue[:220])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())