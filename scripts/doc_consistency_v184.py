# -*- coding: utf-8 -*-
"""v1.84 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OVERCLAIMS = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险",
              "已完全确权", "完全自有全部音标", "真实学生数据已验证", "真人双语审校已完成", "保证提分",
              "真实学生已验证", "真人教师审校通过", "官方课标同步"]


def _version() -> str:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def check() -> dict:
    issues, checks = [], []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_84_0", ver == "1.84.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.84.0"'), ("CITATION.cff", "version: 1.84.0"),
                        (".zenodo.json", '"version": "1.84.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v184", all(t in pyproj for t in ("v1.84", "1,800", "42 题", "12 周", "3,600", "synthetic=true / human_review=false")),
        "description has v1.84 feature tokens")
    add("pyproject_package_data_templates", "templates/*.html" in pyproj and "data/*.tsv" in pyproj, "templates + data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.84 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "9,314", "23,524", "1,800", "300 词", "12 周", "42 题", "1/3/7/14",
              "3,600 行", "375 行", "0 个随包音频", "dist/cijie-learning-loop-v1.84.html", "synthetic=true / human_review=false",
              "真实学生数据 0", "真人教师评分 0", "awaiting_human_data", "不是官方课标", "不是教材", "绝对零法律风险",
              "docs/LEARNING_LOOP_v1.84.md", "docs/PROJECT_HEALTH_v1.84.md", "docs/UPGRADE_NOTES_v1.84.md", "tests/test_v84.py"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v184_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")
    add("readme_v183_marked_history", "> **v1.83 历史版本" in readme, "v1.83 block marked as history")

    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in OVERCLAIMS:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.84.md": ["1.84.0", "1,800", "42 题", "12 周", "3,600", "0 个随包音频", "94/300",
                                         "synthetic=true / human_review=false", "不是官方课标", "绝对零法律风险"],
        "docs/LEARNING_LOOP_v1.84.md": ["15,753", "六学段课程包", "42 题", "1/3/7/14", "家长摘要", "教师离线班级报告", "不是官方课标", "94/300"],
        "docs/SEMANTIC_QA_v1.84.md": ["5 个维度", "1,800", "420 探针", "100.0%", "0.0%", "盲区", "不是真人教师评分"],
        "docs/REVIEW_WORKBENCH_v1.84.md": ["375 行", "pending_human_review", "suggested_only_not_human_review", "0 行"],
        "docs/AUDIO_MANIFEST_v1.84.md": ["3,600 行", "1,800", "pending_own_recording_or_buyout_license", "0 个随包音频"],
        "docs/TEACHER_CLASS_REPORT_v1.84.md": ["SYN-V184-01", "synthetic=true / human_review=false / real_student_data=false", "不排名", "真实班级数据仍为 0"],
        "docs/PROJECT_HEALTH_v1.84.md": ["v1.84", "15,753", "1,800", "42", "3,600", "375", "awaiting_human_data", "synthetic=true / human_review=false", "0 个随包音频", "94/300"],
        "docs/MODEL_CARD.md": ["> **v1.84 当前版本", "> **v1.83 历史版本", "> **v1.82 历史版本", "> **v1.81 历史版本", "> **v1.75 历史版本", "4,419", "23,378"],
        "docs/DATA_CARD.md": ["> **v1.84 当前版本", "> **v1.83 历史版本", "> **v1.82 历史版本", "> **v1.81 历史版本", "> **v1.75 历史版本", "4,419", "23,378"],
        "docs/ROADMAP.md": ["v1.84 更新", "1,800", "42 题", "206 词", "awaiting_human_data", "100.0%"],
        "docs/LEXICON.md": ["v1.84 更新", "1.84.0", "15,753", "1,800"],
        "docs/GRADE_ALIGNMENT.md": ["v1.84 更新", "1.84.0", "LEARNING_LOOP_v1.84.md", "不是官方课标"],
        "docs/SDK_AND_API.md": ["v1.84 更新", "1.84.0", "build_learning_pack_v184", "build_daily_plan_v184", "cijie-learning-app-v184-1.0"],
        "CHANGELOG.md": ["## [1.84.0] — 2026-12-28", "learning_loop_v184.py", "1,800", "42 题", "3,600", "synthetic=true / human_review=false"],
        "NOTICE": ["当前发行版：v1.84.0", "dist_data/cijie-1.84.0", "学习端 v1.84 产物", "1,800", "3,600 行", "42 题",
                   "synthetic=true / human_review=false", "0 个随包音频", "真实学生数据 0", "学习端 v1.83 产物"],
        "CITATION.cff": ["version: 1.84.0", "Version 1.84 delivers", "synthetic=true / human_review=false"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else "ok")

    from cijie.evidence import evidence_profile
    ev = evidence_profile()
    add("evidence_profile_guardrails", ev.get("evidence_level") == "synthetic_ai_assisted"
        and ev.get("human_reviewed") is False and ev.get("real_student_data") is False
        and ev.get("calibrated") is False and ev.get("calibration_gate_eligible") is False,
        f"level={ev.get('evidence_level')} gate={ev.get('calibration_gate_eligible')}")

    import cijie
    add("top_level_exports_v184", all(hasattr(cijie, n) for n in (
        "COURSE_SCHEMA_V184", "COURSE_PACK_SCHEMA_V184", "APP_SCHEMA_V184", "PACK_SCHEMA_V184", "PLACEMENT_SCHEMA_V184",
        "LEARNER_SCHEMA_V184", "DAILY_PLAN_SCHEMA_V184", "PARENT_SUMMARY_SCHEMA_V184", "TEACHER_CLASS_SCHEMA_V184",
        "build_course_packs_v184", "build_stage_course_pack_v184", "build_learning_pack_v184",
        "build_placement_test_v184", "score_placement_v184", "new_learning_state_v184", "record_practice_v184",
        "due_cards_v184", "summarize_learning_state_v184", "build_daily_plan_v184", "build_parent_summary_v184",
        "build_teacher_class_report_v184", "precheck_course_semantics_v184", "build_audio_manifest_v184")),
        "v1.84 exports present")
    add("legacy_build_daily_plan_preserved", callable(cijie.build_daily_plan) and cijie.build_daily_plan is not cijie.build_daily_plan_v184
        and cijie.build_daily_plan is not cijie.build_daily_plan_v183, "review.build_daily_plan preserved")

    pack = _json("reports/v1.18/learning_pack_v184.json")
    packs = pack.get("stage_course_packs", {})
    add("learning_pack_v184", pack.get("version") == "1.84.0" and pack.get("schema") == "cijie-learning-pack-v184-1.0"
        and pack.get("app_schema") == "cijie-learning-app-v184-1.0" and pack.get("synthetic") is True
        and pack.get("human_review") is False and pack.get("real_student_data") is False
        and pack.get("not_official_curriculum") is True and len(pack.get("stage_paths", [])) == 6
        and sum(p.get("lexicon_words", 0) for p in pack.get("stage_paths", [])) == 15753
        and list(packs.keys()) == list(cijie.STAGE_ORDER_V184)
        and all(packs[k].get("word_count") == 300 and len(packs[k].get("weeks", [])) == 12 for k in packs)
        and pack.get("placement", {}).get("item_count") == 42
        and len(pack.get("entry_routes", [])) == 4 and len(pack.get("capability_map", [])) == 6
        and len(pack.get("semantic_rubric", [])) == 5,
        f"stages={len(packs)} items={pack.get('placement', {}).get('item_count')}")

    build = _json("reports/v1.18/learning_app_build_v184.json")
    app = ROOT / build.get("html_path", "")
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("learning_app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes")
        and app_sha == build.get("html_sha256"), f"bytes={len(app_bytes)} sha={app_sha[:12]}")
    add("learning_app_build_v184", build.get("version") == "1.84.0" and build.get("synthetic") is True
        and build.get("human_review") is False and build.get("stage_count") == 6
        and build.get("course_words_total") == 1800 and build.get("words_per_stage") == 300
        and build.get("total_reading_weeks") == 72 and build.get("placement_items") == 42
        and build.get("entry_routes") == 4 and build.get("audio_manifest_rows") == 3600
        and build.get("bundled_audio_files") == 0 and build.get("html_path") == "dist/cijie-learning-loop-v1.84.html",
        f"app_bytes={build.get('html_bytes')}")

    audit = _json("reports/v1.18/learning_app_audit_v184.json")
    add("learning_app_audit_v184", audit.get("version") == "1.84.0" and audit.get("passed") is True
        and audit.get("issues") == [] and len(audit.get("checks", [])) == 31
        and audit.get("html_sha256") == app_sha
        and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])),
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))}")

    sem = _json("reports/v1.18/semantic_precheck_v184.json")
    add("semantic_precheck_v184", sem.get("cards") == 1800 and sem.get("flagged_cards") == 0
        and sem.get("synthetic") is True and sem.get("human_review") is False,
        f"cards={sem.get('cards')} flagged={sem.get('flagged_cards')}")

    cal = _json("reports/v1.18/semantic_calibration_v184.json")
    add("semantic_calibration_v184", cal.get("version") == "1.84.0" and cal.get("synthetic") is True
        and cal.get("human_review") is False and cal.get("real_student_data") is False
        and cal.get("sample_size") == 60 and cal.get("total_probes") == 420
        and cal.get("rule_detectable_recall") == 1.0 and cal.get("clean_false_positive_rate") == 0.0
        and cal.get("semantic_swap_copy_detection_rate") == 1.0
        and cal.get("novel_semantic_mismatch_rule_detection") == 0.0,
        f"probes={cal.get('total_probes')} recall={cal.get('rule_detectable_recall')}")

    wb = _json("reports/v1.18/review_workbench_v184.json")
    add("review_workbench_v184", wb.get("version") == "1.84.0" and wb.get("rows") == 375
        and wb.get("reviewed") == 0 and wb.get("status") == "pending_human_review"
        and wb.get("ai_precheck_status") == "suggested_only_not_human_review"
        and wb.get("course_cards_prechecked") == 1800 and wb.get("course_cards_flagged") == 0
        and (ROOT / wb.get("csv_path", "")).exists(), f"rows={wb.get('rows')}")
    with (ROOT / "reports" / "v1.18" / "review_workbench_v184.csv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    add("review_workbench_csv_v184", len(rows) == 375 and all(r["status"] == "pending_human_review" for r in rows)
        and all(r["review_decision"] == "" and r["reviewed_at"] == "" for r in rows)
        and all(r["ai_precheck_status"] == "suggested_only_not_human_review" for r in rows),
        f"rows={len(rows)}")

    am = _json("reports/v1.18/audio_manifest_v184.json")
    add("audio_manifest_v184", am.get("version") == "1.84.0" and am.get("rows") == 3600
        and am.get("word_rows") == 1800 and am.get("sentence_rows") == 1800
        and am.get("bundled_audio_files") == 0 and len(am.get("items", [])) == 3600
        and am.get("stages") == list(cijie.STAGE_ORDER_V184)
        and all(x.get("bundled") is False and x.get("status") == "pending_own_recording_or_buyout_license" for x in am.get("items", [])),
        f"rows={am.get('rows')}")
    audio = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    add("no_bundled_audio_files", audio == [], str(audio))

    tea = _json("reports/v1.18/teacher_class_report_sample_v184.json")
    add("teacher_class_report_sample_v184", tea.get("version") == "1.84.0" and tea.get("synthetic") is True
        and tea.get("human_review") is False and tea.get("real_student_data") is False
        and tea.get("student_count") == 2 and tea.get("not_standardized_assessment") is True,
        f"students={tea.get('student_count')}")

    health = _json("reports/v1.18/project_health_v184.json")
    hl = health.get("learning_loop_v184", {})
    add("project_health_v184", health.get("version") == "1.84.0" and health.get("package_version") == "1.84.0"
        and hl.get("placement_items") == 42 and hl.get("entry_routes") == 4
        and hl.get("course_words_total") == 1800 and hl.get("weeks_per_stage") == 12
        and hl.get("total_reading_weeks") == 72
        and hl.get("app_bytes") == len(app_bytes) and hl.get("app_audit", {}).get("passed") is True
        and health.get("review_workbench", {}).get("rows") == 375
        and health.get("audio_manifest", {}).get("rows") == 3600
        and health.get("known_gaps", {}).get("real_student_data") == 0
        and health.get("known_gaps", {}).get("real_teacher_ratings") == 0
        and health.get("known_gaps", {}).get("senior_with_depth") == 94,
        f"version={health.get('version')}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    add("notice_src_copy_synced", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    for nm in ("MODEL_CARD.md", "DATA_CARD.md"):
        text = (ROOT / "docs" / nm).read_text(encoding="utf-8")
        block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.75 历史版本" in text else ""
        add(f"{nm}_v175_frozen", all(t in block for t in ("4,419", "1,873", "2,546", "3,115", "23,378"))
            and not any(t in block for t in ("4,535", "3,145", "23,524")), "v1.75 frozen block")

    dd = ROOT / "dist_data" / "cijie-1.84.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_84_manifest", m.get("lexicon_version") == "1.84.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs_v184", sp.get("version") == "1.84.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_84_exists", False, "dist_data/cijie-1.84.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.84.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v184.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)