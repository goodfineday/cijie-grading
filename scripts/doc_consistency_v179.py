"""v1.79 文档、数据、报告与产物一致性检查。"""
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
    # v1.80 起当前版本一致性由 doc_consistency_v180 负责；旧版本快照仍运行本文件检查。
    if _version() != "1.79.0":
        import sys as _sys
        _sys.path.insert(0, str(ROOT / "scripts"))
        from doc_consistency_v180 import check as _check180
        return _check180()
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_79_0", ver == "1.79.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.79.0"'), ("CITATION.cff", "version: 1.79.0"),
                        (".zenodo.json", '"version": "1.79.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v179", "v1.79" in pyproj and "6 周" in pyproj and "300/300" in pyproj, "description has v1.79/6 周/300/300")
    add("pyproject_package_data_templates", 'templates/*.html' in pyproj and 'data/*.tsv' in pyproj, "templates + data package data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.79 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "23,524", "300/300", "242/300", "58 条", "28 条义项", "30 条短语",
              "1,670", "25 项", "42 天", "6 周", "36 个学习日", "6 个周复盘日", "12 题", "1/3/7/14", "6 篇", "≥95%",
              "awaiting_human_data", "13,328", "63.1%", "48.3%", "2,810", "0 个随包音频",
              "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据", "不是学习效果证据",
              "docs/UPGRADE_NOTES_v1.79.md", "tests/test_v79.py", "synthetic_ai_assisted", "绝对零法律风险",
              "dist/cijie-learning-loop-v1.79.html", "cijie-v1.79-real-pilot-kit.html", "cijie-v1.79-six-week-camp.html",
              "cijie_original_ai_assisted_v1.79"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v179_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")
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
        "docs/UPGRADE_NOTES_v1.79.md": ["1.79.0", "15,753", "3,145", "4,535", "91", "300/300", "242/300", "58", "28", "30",
                                         "6 周", "42 天", "36 个学习日", "6 复盘日", "1,670", "13,328", "63.1%", "48.3%",
                                         "2,810", "awaiting_human_data", "synthetic=true / human_review=false",
                                         "不是官方课标", "绝对零法律风险", "0 个音频"],
        "docs/LEARNING_LOOP_v1.79.md": ["cijie-learning-loop-v1.79.html", "681,825", "无网络", "localStorage", "speechSynthesis",
                                        "1/3/7/14", "G3/G4", "≥95%", "25 项", "6 周", "42 天", "拼写输出", "中译英", "错词加练", "不用于考试"],
        "docs/DEPTH_A_300_v1.79.md": ["300", "140", "90", "70", "300/300", "58", "28", "30", "a_depth_complete",
                                      "depth_both_complete", "has_production", "supplement_layers"],
        "docs/EVIDENCE_STATUS_v1.79.md": ["awaiting_human_data", "real_student_data", "0", "13,328", "63.1%", "48.3%", "2,810",
                                           "不是学习效果证据", "synthetic_ai_assisted", "calibrated=false"],
        "docs/REAL_PILOT_KIT_v1.79.md": ["awaiting_human_data", "前测", "后测", "知情同意", "20", "6 周"],
        "docs/AI_SIMULATED_WALKTHROUGH_v1.79.md": ["13328" if False else "13,328", "63.1%", "48.3%", "2810" if False else "2,810", "软件流程压力测试", "不能"],
        "docs/PROJECT_HEALTH_v1.79.md": ["1.79", "15,753", "3,145", "4,535", "300/300", "awaiting_human_data", "13,328", "不是官方课标"],
        "docs/CONTENT_QA_v1.79.md": ["1,670", "0 blockers", "8 组", "58", "synthetic=true / human_review=false"],
        "docs/SIX_WEEK_CAMP_v1.79.md": ["6 周", "42 天", "36 个学习日", "第 1 周", "第 6 周", "家长一页纸", "周复盘", "300 词"],
        "docs/MODEL_CARD.md": ["> **v1.79 当前版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/DATA_CARD.md": ["> **v1.79 当前版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/ROADMAP.md": ["v1.79 更新", "REAL_PILOT_KIT_v1.79.md", "awaiting_human_data", "300/300", "58 条"],
        "CHANGELOG.md": ["## [1.79.0] — 2026-12-27", "learning_loop_v179.py", "300 词", "awaiting_human_data"],
        "NOTICE": ["当前发行版：v1.79.0", "dist_data/cijie-1.79.0", "学习端 v1.79 产物", "0 个随包音频", "synthetic=true / human_review=false"],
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

    build = _json("reports/v1.18/learning_loop_build_v179.json")
    st = build.get("pack_stats", {})
    camp = build.get("camp", {})
    add("build_v179_stats", build.get("version") == "1.79.0" and build.get("synthetic") is True and build.get("human_review") is False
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
        json.dumps({k: st.get(k) for k in ("card_count", "with_sense", "with_phrase", "depth_both_complete", "supplemented_cards", "with_production_spell")}, ensure_ascii=False))

    depth_rows = _tsv("reports/v1.18/depth_a_300_v179.tsv")
    add("depth_tsv_300", len(depth_rows) == 300 and len({r["word"] for r in depth_rows}) == 300
        and sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if str(r.get("has_production", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if r.get("supplement_layers")) == 58
        and sum(1 for r in depth_rows if int(r.get("sense_n", "0")) > 0) == 300
        and sum(1 for r in depth_rows if int(r.get("phrase_n", "0")) > 0) == 300,
        f"rows={len(depth_rows)} supplemented={sum(1 for r in depth_rows if r.get('supplement_layers'))}")

    lp = _json("reports/v1.18/launch_pack_v179.json")
    cards = lp.get("cards", lp.get("words", []))
    add("launch_pack_300", lp.get("version") == "1.79.0" and len(cards) == 300
        and all(c.get("w") and c.get("ex") and c.get("ex_zh") and c.get("quiz_m") and c.get("quiz_c")
                and c.get("quiz_spell", {}).get("answer") == c.get("w") and c.get("quiz_zh", {}).get("answer") == c.get("ex")
                and c.get("senses") and c.get("phrases") for c in cards)
        and sum(1 for c in cards if c.get("supplement_layers")) == 58,
        f"cards={len(cards)}")

    app = ROOT / "dist" / "cijie-learning-loop-v1.79.html"
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes") and app_sha == build.get("html_sha256"),
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")

    audit = _json("reports/v1.18/learning_loop_audit_v179.json")
    add("learning_loop_audit_v179", audit.get("version") == "1.79.0" and audit.get("passed") is True and audit.get("issues") == []
        and len(audit.get("checks", [])) == 25 and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])) and audit.get("html_sha256") == app_sha,
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))} issues={audit.get('issues')}")

    smoke = _json("reports/v1.18/smoke_app_logic_v179.json")
    add("smoke_app_logic_v179", smoke.get("version") == "1.79.0" and smoke.get("ok") is True
        and smoke.get("detail", {}).get("ok") is True and smoke.get("detail", {}).get("plan") == {"days": 42, "weeks": 6}
        and smoke.get("detail", {}).get("wrongWord") in smoke.get("detail", {}).get("extras", []),
        f"ok={smoke.get('ok')} detail={smoke.get('detail')}")

    quality = _json("reports/v1.18/content_quality_v179.json")
    add("content_quality_v179", quality.get("version") == "1.79.0" and quality.get("passed") is True
        and quality.get("blockers_count") == 0 and quality.get("warnings_count") == 1
        and len(quality.get("reuse_same_word_groups", [])) == 8 and quality.get("examples_checked") == 1670
        and quality.get("synthetic") is True and quality.get("human_review") is False,
        f"passed={quality.get('passed')} blockers={quality.get('blockers_count')} warnings={quality.get('warnings_count')}")

    camp_kit = _json("reports/v1.18/camp_kit_v179.json")
    add("camp_kit_v179", camp_kit.get("version") == "1.79.0" and camp_kit.get("weeks") == 6 and camp_kit.get("days") == 42
        and camp_kit.get("study_days") == 36 and camp_kit.get("checkpoint_days") == [7, 14, 21, 28, 35, 42]
        and camp_kit.get("weekly_new_words") == [54, 54, 48, 48, 48, 48]
        and (ROOT / camp_kit.get("markdown", "")).exists() and (ROOT / camp_kit.get("html", "")).exists()
        and camp_kit.get("real_student_data") is False,
        f"weeks={camp_kit.get('weeks')} days={camp_kit.get('days')}")

    pilot = _json("reports/v1.18/real_pilot_kit_v179.json")
    add("pilot_kit_blank", pilot.get("version") == "1.79.0" and pilot.get("status") == "awaiting_human_data"
        and pilot.get("real_human_data") is False and pilot.get("form_a_items") == 20 and pilot.get("form_b_items") == 20
        and pilot.get("form_word_overlap") == [] and (ROOT / pilot.get("kit_markdown", "")).exists()
        and (ROOT / pilot.get("kit_html", "")).exists(),
        f"status={pilot.get('status')} A={pilot.get('form_a_items')} B={pilot.get('form_b_items')}")

    walk = _json("reports/v1.18/ai_simulated_walkthrough_v179.json")
    add("walkthrough_synthetic_only", walk.get("version") == "1.79.0" and walk.get("synthetic") is True
        and walk.get("human_review") is False and walk.get("real_student_data") is False and walk.get("calibrated") is False
        and walk.get("profiles") == 12 and walk.get("total_simulated_interactions") == 13328
        and walk.get("total_recognition_interactions") == 12041 and walk.get("total_production_interactions") == 1287
        and walk.get("total_extra_review_items") == 2810
        and walk.get("empty_plan_days_total") == 0 and walk.get("start_band_distribution") == {"G1": 1, "G2": 6, "G3": 5}
        and "NOT_LEARNING_EFFICACY" in str(walk.get("kind", "")) and "不是学习效果证据" in str(walk.get("disclaimer", "")),
        f"profiles={walk.get('profiles')} interactions={walk.get('total_simulated_interactions')}")

    audio_rows = _tsv("reports/v1.18/audio_recording_script_v179.tsv")
    audio_files = [p for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    add("audio_script_only_zero_audio", len(audio_rows) == 300 and len(audio_files) == 0
        and all(r.get("rights_status") == "pending_original_recording_or_buyout_tts_license" for r in audio_rows)
        and build.get("audio_bundled_files") == 0,
        f"rows={len(audio_rows)} audio_files={len(audio_files)}")

    health = _json("reports/v1.18/project_health_v179.json")
    add("project_health_v179", health.get("version") == "1.79.0" and health.get("package_version") == "1.79.0"
        and health.get("frozen_counts", {}).get("lexicon") == 15753 and health.get("frozen_counts", {}).get("usage") == 3145
        and health.get("learning_loop", {}).get("stats", {}).get("depth_both_complete") == 300
        and health.get("learning_loop", {}).get("camp", {}).get("days") == 42
        and health.get("content_quality", {}).get("passed") is True
        and health.get("learning_loop", {}).get("app_smoke", {}).get("ok") is True
        and health.get("real_pilot", {}).get("status") == "awaiting_human_data"
        and health.get("audio", {}).get("bundled_audio_files") == 0,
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

    dd = ROOT / "dist_data" / "cijie-1.79.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_79_manifest", m.get("lexicon_version") == "1.79.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs", sp.get("version") == "1.79.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_79_exists", False, "dist_data/cijie-1.79.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.79.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v179.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)