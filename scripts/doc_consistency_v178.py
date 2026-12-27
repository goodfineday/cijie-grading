"""v1.78 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations
import csv, hashlib, json, re, sys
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
    # v1.79 起当前版本一致性由 doc_consistency_v179 负责；旧版本快照仍运行本文件检查。
    if _version() != "1.78.0":
        import sys as _sys
        _sys.path.insert(0, str(ROOT / "scripts"))
        from doc_consistency_v179 import check as _check179
        return _check179()
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_78_0", ver == "1.78.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.78.0"'), ("CITATION.cff", "version: 1.78.0"),
                        (".zenodo.json", '"version": "1.78.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v178", "v1.78" in pyproj and "学习闭环" in pyproj, "description has v1.78")
    add("pyproject_package_data_templates", 'templates/*.html' in pyproj, "templates package data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.78 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "23,524", "300", "140", "90", "70", "242/300", "80.67%",
              "12 题", "28 天", "1/3/7/14", "6 篇", "≥95%", "awaiting_human_data", "8,865", "63.0%",
              "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据", "不是学习效果证据",
              "docs/UPGRADE_NOTES_v1.78.md", "tests/test_v78.py", "synthetic_ai_assisted", "绝对零法律风险",
              "dist/cijie-learning-loop-v1.78.html", "cijie-v1.78-real-pilot-kit.html"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v178_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")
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
        "docs/UPGRADE_NOTES_v1.78.md": ["1.78.0", "15,753", "3,145", "4,535", "91", "300", "140", "90", "70", "242",
                                         "80.67%", "12 题", "28 天", "1 / 3 / 7 / 14", "6 篇", "18 项" if False else "17 项",
                                         "awaiting_human_data", "8,865", "63.0%", "synthetic=true / human_review=false",
                                         "不是官方课标", "绝对零法律风险", "0 个音频"],
        "docs/LEARNING_LOOP_v1.78.md": ["cijie-learning-loop-v1.78.html", "486 KB", "无网络", "localStorage", "speechSynthesis",
                                        "1 / 3 / 7 / 14", "G3/G4", "≥95%", "17 项", "没有真实教师评分", "不是官方课标" if False else "不用于考试"],
        "docs/DEPTH_A_300_v1.78.md": ["300", "140", "90", "70", "272", "270", "242", "80.67%", "103", "a_depth_complete",
                                      "depth_basic_complete", "depth_both_complete"],
        "docs/EVIDENCE_STATUS_v1.78.md": ["awaiting_human_data", "real_student_data=false", "0", "8,865", "63.0%", "不是学习效果证据",
                                           "synthetic_ai_assisted", "calibrated=false"],
        "docs/REAL_PILOT_KIT_v1.78.md": ["awaiting_human_data", "前测", "后测", "知情同意", "20"],
        "docs/AI_SIMULATED_WALKTHROUGH_v1.78.md": ["8865", "63.0%", "0", "软件流程压力测试", "不能"],
        "docs/PROJECT_HEALTH_v1.78.md": ["1.78", "15,753", "3,145", "4,535", "300", "242", "awaiting_human_data", "8,865", "不是官方课标"],
        "docs/MODEL_CARD.md": ["> **v1.78 当前版本", "v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/DATA_CARD.md": ["> **v1.78 当前版本", "v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/ROADMAP.md": ["v1.78 更新", "REAL_PILOT_KIT_v1.78.md", "awaiting_human_data", "31 篇", "58 条单层缺口"],
        "CHANGELOG.md": ["## [1.78.0] — 2026-12-27", "learning_loop_v178.py", "300 词", "awaiting_human_data"],
        "NOTICE": ["当前发行版：v1.78.0", "dist_data/cijie-1.78.0", "学习端 v1.78 产物", "0 个随包音频", "synthetic=true / human_review=false"],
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

    build = _json("reports/v1.18/learning_loop_build_v178.json")
    st = build.get("pack_stats", {})
    add("build_v178_stats", build.get("version") == "1.78.0" and build.get("synthetic") is True and build.get("human_review") is False
        and st.get("card_count") == 300 and st.get("diagnostic_count") == 12 and st.get("passage_count") == 6
        and st.get("by_pos") == {"adj": 70, "noun": 140, "verb": 90}
        and st.get("by_band") == {"G1": 115, "G2": 80, "G3": 101, "G4": 4}
        and st.get("with_sense") == 272 and st.get("with_phrase") == 270 and st.get("with_usage") == 300
        and st.get("with_cloze_quiz") == 300 and st.get("depth_basic_complete") == 300
        and st.get("depth_both_complete") == 242 and st.get("depth_both_complete_pct") == 80.67
        and build.get("excluded_words_count") == 103,
        json.dumps({k: st.get(k) for k in ("card_count", "with_sense", "with_phrase", "depth_basic_complete", "depth_both_complete")}, ensure_ascii=False))

    depth_rows = _tsv("reports/v1.18/depth_a_300_v178.tsv")
    add("depth_tsv_300", len(depth_rows) == 300 and {r["word"] for r in depth_rows} and len({r["word"] for r in depth_rows}) == 300
        and sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true") == 242
        and sum(1 for r in depth_rows if int(r.get("sense_n", "0")) > 0) == 272
        and sum(1 for r in depth_rows if int(r.get("phrase_n", "0")) > 0) == 270,
        f"rows={len(depth_rows)}")

    lp = _json("reports/v1.18/launch_pack_v178.json")
    cards = lp.get("cards", lp.get("words", []))
    add("launch_pack_300", lp.get("version") == "1.78.0" and len(cards) == 300
        and all(c.get("w") and c.get("ex") and c.get("ex_zh") and c.get("quiz_m") and c.get("quiz_c") for c in cards),
        f"cards={len(cards)}")

    app = ROOT / "dist" / "cijie-learning-loop-v1.78.html"
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes") and app_sha == build.get("html_sha256"),
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")

    audit = _json("reports/v1.18/learning_loop_audit_v178.json")
    add("learning_loop_audit_v178", audit.get("version") == "1.78.0" and audit.get("passed") is True and audit.get("issues") == []
        and len(audit.get("checks", [])) == 17 and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])) and audit.get("html_sha256") == app_sha,
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))} issues={audit.get('issues')}")

    pilot = _json("reports/v1.18/real_pilot_kit_v178.json")
    add("pilot_kit_blank", pilot.get("version") == "1.78.0" and pilot.get("status") == "awaiting_human_data"
        and pilot.get("real_human_data") is False and pilot.get("form_a_items") == 20 and pilot.get("form_b_items") == 20
        and pilot.get("form_word_overlap") == [] and (ROOT / pilot.get("kit_markdown", "")).exists()
        and (ROOT / pilot.get("kit_html", "")).exists(),
        f"status={pilot.get('status')} A={pilot.get('form_a_items')} B={pilot.get('form_b_items')}")

    walk = _json("reports/v1.18/ai_simulated_walkthrough_v178.json")
    add("walkthrough_synthetic_only", walk.get("version") == "1.78.0" and walk.get("synthetic") is True
        and walk.get("human_review") is False and walk.get("real_student_data") is False and walk.get("calibrated") is False
        and walk.get("profiles") == 12 and walk.get("total_simulated_interactions") == 8865
        and walk.get("empty_plan_days_total") == 0 and walk.get("start_band_distribution") == {"G1": 1, "G2": 7, "G3": 4}
        and "NOT_LEARNING_EFFICACY" in str(walk.get("kind", "")) and "不是学习效果证据" in str(walk.get("disclaimer", "")),
        f"profiles={walk.get('profiles')} interactions={walk.get('total_simulated_interactions')}")

    audio_rows = _tsv("reports/v1.18/audio_recording_script_v178.tsv")
    audio_files = [p for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    add("audio_script_only_zero_audio", len(audio_rows) == 300 and len(audio_files) == 0
        and all(r.get("rights_status") == "pending_original_recording_or_buyout_tts_license" for r in audio_rows)
        and build.get("audio_bundled_files") == 0,
        f"rows={len(audio_rows)} audio_files={len(audio_files)}")

    health = _json("reports/v1.18/project_health_v178.json")
    add("project_health_v178", health.get("version") == "1.78.0" and health.get("package_version") == "1.78.0"
        and health.get("frozen_counts", {}).get("lexicon") == 15753 and health.get("frozen_counts", {}).get("usage") == 3145
        and health.get("learning_loop", {}).get("stats", {}).get("depth_both_complete") == 242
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

    dd = ROOT / "dist_data" / "cijie-1.78.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_78_manifest", m.get("lexicon_version") == "1.78.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs", sp.get("version") == "1.78.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_78_exists", False, "dist_data/cijie-1.78.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.78.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v178.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)