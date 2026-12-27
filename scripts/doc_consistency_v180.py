"""v1.80 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _version() -> str:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def check() -> dict:
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    if ver != "1.80.0":
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from doc_consistency_v181 import check as _check_v181
        return _check_v181()
    add("version_is_1_80_0", ver == "1.80.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.80.0"'), ("CITATION.cff", "version: 1.80.0"),
                        (".zenodo.json", '"version": "1.80.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v180", "v1.80" in pyproj and "300/300" in pyproj and "6 周" in pyproj,
        "description has v1.80/300/300/6 周")
    add("pyproject_package_data_templates", "templates/*.html" in pyproj and "data/*.tsv" in pyproj,
        "templates + data package data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.80 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "23,524", "300/300", "242/300", "58 条", "28 条义项", "30 条短语",
              "1,670", "0 blockers", "0 组", "42 天", "6 周", "36 个学习日", "6 个周复盘日", "12 题", "1/3/7/14",
              "6 篇", "≥95%", "awaiting_human_data", "13,328", "63.1%", "48.3%", "2,810", "0 个随包音频",
              "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据", "0 条真人教师评分",
              "不是学习效果证据", "docs/UPGRADE_NOTES_v1.80.md", "tests/test_v80.py", "synthetic_ai_assisted",
              "绝对零法律风险", "dist/cijie-learning-loop-v1.80.html", "cijie-v1.80-mistake-book.html",
              "cijie_original_ai_assisted_v1.79", "错词本", "错因诊断", "自动预检", "1.2", "8 组", "清零",
              "teacher_review_sheet_v180.csv", "PILOT_PROTOCOL_v1.80.md", "ETHICS_CONSENT_v1.80.md",
              "USABILITY_SURVEY_v1.80.md", "AI_SIMULATED_REVIEW_v1.80.md"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v180_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")
    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险",
                  "已完全确权", "完全自有全部音标", "真实学生数据已验证", "真人双语审校已完成", "保证提分"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.80.md": ["1.80.0", "15,753", "3,145", "4,535", "91", "300/300", "242/300", "58", "28", "30",
                                         "6 周", "42 天", "36 个学习日", "6 个周复盘日", "1,670", "0 blockers", "0 组",
                                         "13,328", "63.1%", "48.3%", "2,810", "awaiting_human_data", "synthetic=true / human_review=false",
                                         "不是官方课标", "绝对零法律风险", "0 个随包音频", "24 条跨词相同中文译文"],
        "docs/LEARNING_LOOP_v1.80.md": ["cijie-learning-loop-v1.80.html", "702,902", "无网络", "localStorage", "speechSynthesis",
                                       "1/3/7/14", "G3/G4", "≥95%", "拼写错因诊断", "中译英自动预检", "错词本", "1.2", "1.1", "1.0",
                                       "不用于考试" if False else "不是自动评分或教师评分"],
        "docs/EVIDENCE_STATUS_v1.80.md": ["awaiting_human_data", "real_student_data", "0 条", "13,328", "63.1%", "48.3%", "2,810",
                                           "不是学习效果证据", "synthetic_ai_assisted", "calibrated=false", "0 条真人教师评分"],
        "docs/PROJECT_HEALTH_v1.80.md": ["1.80", "15,753", "3,145", "4,535", "300/300", "awaiting_human_data", "13,328", "不是官方课标", "0 组"],
        "docs/CONTENT_QA_v1.80.md": ["1,670", "0 blockers", "0 组", "58", "synthetic=true / human_review=false", "23 组", "24"],
        "docs/PILOT_PROTOCOL_v1.80.md": ["6 周", "42 天", "伦理", "监护人", "assent", "成功标准", "停止", "DPIA", "不是", "synthetic=true"],
        "docs/TEACHER_REVIEW_KIT_v1.80.md": ["60 词", "五维", "meaning_accuracy", "severity_1_3", "human_required", "不得把 AI 预审结果改写成真人评分"],
        "docs/ETHICS_CONSENT_v1.80.md": ["监护人知情同意书", "学生本人同意", "DPIA", "匿名编号", "随时退出", "可识别"],
        "docs/USABILITY_SURVEY_v1.80.md": ["awaiting_human_data", "USABILITY_SURVEY_SCHEMA" if False else "cijie-usability-survey-1.0", "6 题", "不是学习效果或提分证据"],
        "docs/AI_SIMULATED_REVIEW_v1.80.md": ["synthetic=true", "human_review=false", "60 词", "不是真人教师评分", "teacher_review_sheet_v180.csv"],
        "docs/MISTAKE_BOOK_v1.80.md": ["我的错词本", "AI 构造示例", "synthetic=true", "不是真实学生数据", "重写"],
        "docs/MODEL_CARD.md": ["> **v1.80 当前版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/DATA_CARD.md": ["> **v1.80 当前版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/ROADMAP.md": ["v1.80 更新", "PILOT_PROTOCOL_v1.80.md", "awaiting_human_data", "错词本", "0 组"],
        "CHANGELOG.md": ["## [1.80.0] — 2026-12-27", "learning_loop_v180.py", "错词本", "0 blockers", "synthetic=true / human_review=false"],
        "NOTICE": ["当前发行版：v1.80.0", "dist_data/cijie-1.80.0", "学习端 v1.80 产物", "0 个随包音频", "synthetic=true / human_review=false", "3,145", "2,852", "4,535", "9,314", "91 篇", "23,524", "23,128"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    from cijie.evidence import evidence_profile
    ev = evidence_profile()
    add("evidence_profile_guardrails", ev.get("evidence_level") == "synthetic_ai_assisted"
        and ev.get("human_reviewed") is False and ev.get("real_student_data") is False
        and ev.get("calibrated") is False and ev.get("calibration_gate_eligible") is False
        and any("官方课标" in x for x in ev.get("forbidden_claims", [])),
        f"level={ev.get('evidence_level')} gate={ev.get('calibration_gate_eligible')}")

    build = _json("reports/v1.18/learning_loop_build_v180.json")
    st = build.get("pack_stats", {})
    camp = build.get("camp", {})
    add("build_v180_stats", build.get("version") == "1.80.0" and build.get("synthetic") is True and build.get("human_review") is False
        and build.get("app_schema") == "cijie-learning-app-state-1.2"
        and build.get("legacy_app_schemas") == ["cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"]
        and build.get("feedback_policy", {}).get("schema") == "cijie-output-feedback-1.0"
        and st.get("card_count") == 300 and st.get("diagnostic_count") == 12 and st.get("passage_count") == 6
        and st.get("by_pos") == {"adj": 70, "noun": 140, "verb": 90}
        and st.get("by_band") == {"G1": 115, "G2": 80, "G3": 101, "G4": 4}
        and st.get("with_sense") == 300 and st.get("with_phrase") == 300 and st.get("with_usage") == 300
        and st.get("with_cloze_quiz") == 300 and st.get("depth_basic_complete") == 300
        and st.get("depth_both_complete") == 300 and st.get("depth_both_complete_pct") == 100.0
        and st.get("with_both_depths_complete") == 300
        and st.get("with_production_spell") == 300 and st.get("with_production_zh") == 300
        and st.get("supplemented_cards") == 58 and st.get("supplement", {}).get("total") == 58
        and st.get("supplement", {}).get("sense_entries") == 28 and st.get("supplement", {}).get("phrase_entries") == 30
        and camp.get("weeks") == 6 and camp.get("days") == 42 and camp.get("introduced_total") == 300
        and camp.get("review_events_total") == 1088 and camp.get("weekly_new_words") == [54, 54, 48, 48, 48, 48]
        and camp.get("checkpoint_days") == [7, 14, 21, 28, 35, 42] and camp.get("checkpoint_new_counts") == [0, 0, 0, 0, 0, 0]
        and build.get("excluded_words_count") == 103,
        json.dumps({k: st.get(k) for k in ("card_count", "depth_both_complete", "with_production_spell")}, ensure_ascii=False))

    depth_rows = _tsv("reports/v1.18/depth_a_300_v180.tsv")
    add("depth_tsv_300", len(depth_rows) == 300 and len({r["word"] for r in depth_rows}) == 300
        and sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if str(r.get("has_production", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if r.get("supplement_layers")) == 58,
        f"rows={len(depth_rows)} supplemented={sum(1 for r in depth_rows if r.get('supplement_layers'))}")

    lp = _json("reports/v1.18/launch_pack_v180.json")
    cards = lp.get("cards", [])
    add("launch_pack_300_v180", lp.get("version") == "1.80.0" and lp.get("app_schema") == "cijie-learning-app-state-1.2"
        and lp.get("legacy_app_schemas") == ["cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"]
        and len(cards) == 300
        and all(c.get("w") and c.get("ex") and c.get("ex_zh") and c.get("quiz_m") and c.get("quiz_c")
                and c.get("quiz_spell", {}).get("answer") == c.get("w") and c.get("quiz_zh", {}).get("answer") == c.get("ex")
                and c.get("senses") and c.get("phrases") for c in cards)
        and sum(1 for c in cards if c.get("supplement_layers")) == 58,
        f"cards={len(cards)} schema={lp.get('app_schema')}")

    app = ROOT / "dist" / "cijie-learning-loop-v1.80.html"
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes") and app_sha == build.get("html_sha256"),
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")

    audit = _json("reports/v1.18/learning_loop_audit_v180.json")
    add("learning_loop_audit_v180", audit.get("version") == "1.80.0" and audit.get("passed") is True and audit.get("issues") == []
        and len(audit.get("checks", [])) == 30 and audit.get("same_word_cross_layer_example_reuse_groups") == 0
        and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", []))
        and audit.get("html_sha256") == app_sha,
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))} issues={audit.get('issues')}")

    smoke = _json("reports/v1.18/smoke_app_logic_v180.json")
    add("smoke_app_logic_v180", smoke.get("version") == "1.80.0" and smoke.get("ok") is True
        and smoke.get("detail", {}).get("ok") is True and smoke.get("detail", {}).get("plan") == {"days": 42, "weeks": 6}
        and smoke.get("detail", {}).get("wrongWord") in smoke.get("detail", {}).get("extras", [])
        and smoke.get("detail", {}).get("wrongWord") in smoke.get("detail", {}).get("mistakeWords", [])
        and bool(smoke.get("detail", {}).get("transWord")),
        f"ok={smoke.get('ok')} detail={smoke.get('detail')}")

    lint = _json("reports/v1.18/content_lint_v180.json")
    add("content_lint_v180", lint.get("version") == "1.80.0" and lint.get("passed") is True
        and lint.get("blockers_count") == 0 and lint.get("warnings_count") == 1 and lint.get("examples_checked") == 1670
        and lint.get("same_word_cross_layer_reuse_groups") == 0 and lint.get("v179_legacy_same_word_reuse_after_fix") == 0
        and lint.get("cross_word_unexpected_duplicates") == 0 and lint.get("cross_word_shared_phrase_groups") == 23
        and lint.get("cross_word_same_chinese_translation") == 24
        and lint.get("sensitive_scan", {}).get("hits") == []
        and lint.get("synthetic") is True and lint.get("human_review") is False,
        f"passed={lint.get('passed')} blockers={lint.get('blockers_count')} same_word={lint.get('same_word_cross_layer_reuse_groups')}")

    book = _json("reports/v1.18/mistake_book_kit_v180.json")
    bh = ROOT / "dist" / "cijie-v1.80-mistake-book.html"
    bh_bytes = bh.read_bytes() if bh.exists() else b""
    add("mistake_book_kit_v180", book.get("version") == "1.80.0" and book.get("synthetic") is True
        and book.get("real_human_data") is False and book.get("items") == 4
        and book.get("words") == ["man", "evening", "look", "beautiful"]
        and bh.exists() and len(bh_bytes) == book.get("html_bytes")
        and b"http://" not in bh_bytes and b"https://" not in bh_bytes
        and (ROOT / book.get("md_path", "")).exists() and (ROOT / "docs" / "MISTAKE_BOOK_v1.80.md").exists(),
        f"items={book.get('items')} bytes={len(bh_bytes)}")

    kit = _json("reports/v1.18/evidence_kits_v180.json")
    add("evidence_kits_v180", kit.get("version") == "1.80.0" and kit.get("synthetic") is True
        and kit.get("human_review") is False and kit.get("real_student_data") == 0 and kit.get("real_teacher_reviews") == 0
        and kit.get("usability_status") == "awaiting_human_data" and kit.get("teacher_review_sample_size") == 60
        and kit.get("ai_simulated_review", {}).get("sample_size") == 60
        and kit.get("ai_simulated_review", {}).get("flagged_count") == 11
        and kit.get("ai_simulated_review", {}).get("dimension_means") == {"meaning_accuracy": 5.0, "example_naturalness": 4.82,
                                                                           "translation_naturalness": 4.82, "age_appropriateness": 5.0, "level_fit": 5.0}
        and all((ROOT / v).exists() for v in kit.get("files", {}).values()),
        f"sample={kit.get('teacher_review_sample_size')} usability={kit.get('usability_status')}")

    tr_rows = list(csv.DictReader((ROOT / "reports/v1.18/teacher_review_sheet_v180.csv").open(encoding="utf-8-sig")))
    add("teacher_review_sheet_blank_60", len(tr_rows) == 60 and len({r["word"] for r in tr_rows}) == 60
        and all(r["reviewer_type"] == "human_required" and r["human_review"] == "false" and not r["meaning_accuracy"] for r in tr_rows),
        f"rows={len(tr_rows)}")

    pilot_rows = list(csv.DictReader((ROOT / "reports/v1.18/pilot_data_template_v180.csv").open(encoding="utf-8-sig")))
    add("pilot_template_blank", len(pilot_rows) == 0 and "anonymous_id" in (ROOT / "reports/v1.18/pilot_data_template_v180.csv").read_text(encoding="utf-8-sig"),
        f"rows={len(pilot_rows)}")

    survey = _json("reports/v1.18/usability_survey_v180.json")
    add("usability_survey_awaiting_human_data", survey.get("status") == "awaiting_human_data" and survey.get("overall_mean") is None
        and survey.get("total_valid_item_responses") == 0 and len(survey.get("items", {})) == 6,
        f"status={survey.get('status')} items={len(survey.get('items', {}))}")

    ai = _json("reports/v1.18/ai_simulated_teacher_review_v180.json")
    add("ai_simulated_review_labeled_synthetic", ai.get("synthetic") is True and ai.get("human_review") is False
        and ai.get("real_teacher_data") is False and ai.get("sample_size") == 60 and len(ai.get("rows", [])) == 60
        and all(r.get("ai_simulated") is True and r.get("human_review") is False for r in ai.get("rows", [])),
        f"sample={ai.get('sample_size')} flagged={ai.get('flagged_count')}")

    health = _json("reports/v1.18/project_health_v180.json")
    add("project_health_v180", health.get("version") == "1.80.0" and health.get("package_version") == "1.80.0"
        and health.get("frozen_counts", {}).get("lexicon") == 15753 and health.get("frozen_counts", {}).get("usage") == 3145
        and health.get("learning_loop", {}).get("stats", {}).get("depth_both_complete") == 300
        and health.get("learning_loop", {}).get("camp", {}).get("days") == 42
        and health.get("learning_loop", {}).get("app_bytes") == 702902
        and health.get("learning_loop", {}).get("schemas", {}).get("app_state") == "cijie-learning-app-state-1.2"
        and health.get("content_lint", {}).get("passed") is True and health.get("content_lint", {}).get("blockers") == 0
        and health.get("content_lint", {}).get("same_word_cross_layer_reuse_groups") == 0
        and health.get("learning_loop", {}).get("app_smoke", {}).get("ok") is True
        and health.get("pilot_evidence_kits", {}).get("usability_status") == "awaiting_human_data"
        and health.get("pilot_evidence_kits", {}).get("real_student_data") == 0
        and health.get("audio", {}).get("bundled_audio_files") == 0
        and health.get("known_gaps", {}).get("real_student_data") == 0
        and health.get("known_gaps", {}).get("real_teacher_ratings") == 0,
        f"version={health.get('version')}")

    model = (ROOT / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8")
    data = (ROOT / "docs" / "DATA_CARD.md").read_text(encoding="utf-8")
    for nm, text in (("MODEL_CARD.md", model), ("DATA_CARD.md", data)):
        block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.75 历史版本" in text else ""
        add(f"{nm}_v175_frozen", all(t in block for t in ("4,419", "1,873", "2,546", "3,115", "23,378"))
            and not any(t in block for t in ("4,535", "3,145", "23,524")), "v1.75 frozen block")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    add("notice_src_copy_synced", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    dd = ROOT / "dist_data" / "cijie-1.80.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_80_manifest", m.get("lexicon_version") == "1.80.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs", sp.get("version") == "1.80.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_80_exists", False, "dist_data/cijie-1.80.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.80.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v180.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)