# -*- coding: utf-8 -*-
"""v1.82 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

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
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_82_0", ver == "1.82.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.82.0"'), ("CITATION.cff", "version: 1.82.0"),
                        (".zenodo.json", '"version": "1.82.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v182", all(t in pyproj for t in ("v1.82", "学段", "听力", "复核队列", "synthetic=true / human_review=false")),
        "description has v1.82 feature tokens")
    add("pyproject_package_data_templates", "templates/*.html" in pyproj and "data/*.tsv" in pyproj,
        "templates + data package data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.82 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "9,314", "23,524", "6 条", "12 周", "300 组", "900",
              "7 类", "4 级", "314,321", "dist/cijie-stage-paths-v1.82.html", "dist/cijie-stage-path-guide-v1.82.md",
              "speechSynthesis", "localStorage", "1,670", "0 blockers", "23,433", "80 组", "89 组", "126",
              "59 条", "375 行", "420", "99.3%", "0.0%", "100%", "0 个随包音频", "synthetic=true / human_review=false",
              "真实学生数据 0", "真人教师评分 0", "awaiting_human_data", "不是官方课标", "不是教材",
              "绝对零法律风险", "docs/UPGRADE_NOTES_v1.82.md", "tests/test_v82.py", "docs/STAGE_PATHS_v1.82.md",
              "docs/LISTENING_LAB_v1.82.md", "docs/CONTENT_QA_v1.82.md", "docs/CONTENT_REVIEW_QUEUE_v1.82.md",
              "docs/AI_REVIEW_CALIBRATION_v1.82.md", "docs/REAL_PILOT_PROTOCOL_v1.82.md",
              "docs/AUTHORSHIP_AND_AI_PROVENANCE_v1.82.md", "docs/PROJECT_HEALTH_v1.82.md"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v182_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")

    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in OVERCLAIMS:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.82.md": ["1.82.0", "15,753", "6 条", "12 周", "300 组", "900", "7 类", "4 级",
                                         "314,321", "1,670", "0 blockers", "23,433", "91", "80 组", "89 组", "126",
                                         "59 条", "375 行", "420", "99.3%", "100%", "awaiting_human_data",
                                         "synthetic=true / human_review=false", "不是官方课标", "绝对零法律风险", "0 个随包音频"],
        "docs/STAGE_PATHS_v1.82.md": ["6 条", "15,753", "小学低年级", "初中", "高中", "12 周", "不是官方课标", "synthetic=true / human_review=false"],
        "docs/LISTENING_LAB_v1.82.md": ["300 词", "speechSynthesis", "bundled_audio_files=0", "不做语音识别", "三种模式"],
        "docs/CONTENT_QA_v1.82.md": ["1.82.0", "23,433", "1,670", "0 blockers", "80 组", "89 组", "126", "59", "375", "synthetic=true / human_review=false"],
        "docs/CONTENT_REVIEW_QUEUE_v1.82.md": ["375", "80", "89", "126", "59", "21", "pending_human_review", "0 行"],
        "docs/AI_REVIEW_CALIBRATION_v1.82.md": ["420", "60", "99.3%", "0.0%", "100.0%", "盲区", "synthetic=true / human_review=false"],
        "docs/PILOT_STATUS_v1.82.md": ["awaiting_human_data", "0 行", "synthetic=true / human_review=false"],
        "docs/REAL_PILOT_PROTOCOL_v1.82.md": ["知情同意", "匿名", "前测", "后测", "pilot_data_template_v182.csv", "不用于高利害"],
        "docs/AUTHORSHIP_AND_AI_PROVENANCE_v1.82.md": ["CiJie Original Content License 1.0", "MIT", "synthetic=true / human_review=false",
                                                        "真实教师评审数据 0", "真实学生试点数据 0", "不是律师法律意见", "0 个随包音频"],
        "docs/PROJECT_HEALTH_v1.82.md": ["v1.82", "15,753", "314,321", "300 组", "375 行", "420", "99.3%", "100.0%",
                                         "awaiting_human_data", "synthetic=true / human_review=false", "0 个随包音频"],
        "docs/MODEL_CARD.md": ["> **v1.82 当前版本", "> **v1.81 历史版本", "> **v1.80 历史版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378"],
        "docs/DATA_CARD.md": ["> **v1.82 当前版本", "> **v1.81 历史版本", "> **v1.80 历史版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378"],
        "docs/ROADMAP.md": ["v1.82 更新", "375 行", "awaiting_human_data", "99.3%", "100%"],
        "docs/LEXICON.md": ["v1.82 更新", "1.82.0", "59", "375"],
        "docs/GRADE_ALIGNMENT.md": ["v1.82 更新", "1.82.0", "STAGE_PATHS_v1.82.md", "不是官方课标"],
        "docs/SDK_AND_API.md": ["v1.82 更新", "1.82.0", "build_stage_pack_v182", "summarize_stage_progress", "cijie-stage-progress-1.0"],
        "CHANGELOG.md": ["## [1.82.0] — 2026-12-28", "learning_loop_v182.py", "420", "375", "synthetic=true / human_review=false"],
        "NOTICE": ["当前发行版：v1.82.0", "dist_data/cijie-1.82.0", "学习端 v1.82", "314,321", "522→59", "375 行",
                   "99.3%", "100%", "synthetic=true / human_review=false", "0 个随包音频", "真实学生数据 0"],
        "CITATION.cff": ["version: 1.82.0", "Version 1.82 upgrades", "synthetic=true / human_review=false"],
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

    import cijie
    add("top_level_exports_v182", all(hasattr(cijie, n) for n in (
        "STAGE_PACK_SCHEMA", "STAGE_APP_SCHEMA", "STAGE_PROGRESS_SCHEMA", "STAGE_PATHS", "PHONICS_SUPPORT",
        "WRITING_PROGRESSION", "stage_path", "stage_paths", "placement_to_stage", "build_stage_plan",
        "build_listening_lab", "summarize_stage_progress", "build_stage_pack_v182")),
        "v1.82 top-level exports present")

    pack = _json("reports/v1.18/stage_pack_v182.json")
    add("stage_pack_v182", pack.get("version") == "1.82.0" and pack.get("schema") == "cijie-stage-pack-1.0"
        and pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("calibrated") is False
        and pack.get("not_official_curriculum") is True and len(pack.get("stage_paths", [])) == 6
        and sum(p.get("lexicon_words", 0) for p in pack.get("stage_paths", [])) == 15753
        and pack.get("listening_lab", {}).get("item_count") == 300
        and len(pack.get("listening_lab", {}).get("items", [])) == 300
        and pack.get("source_cards") == 300,
        f"stages={len(pack.get('stage_paths', []))} items={pack.get('listening_lab', {}).get('item_count')}")

    build = _json("reports/v1.18/stage_app_build_v182.json")
    app = ROOT / "dist" / "cijie-stage-paths-v1.82.html"
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("stage_app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes") == 314321
        and app_sha == build.get("html_sha256"), f"bytes={len(app_bytes)} sha={app_sha[:12]}")
    add("stage_app_build_v182", build.get("version") == "1.82.0" and build.get("synthetic") is True
        and build.get("human_review") is False and build.get("real_student_data") is False
        and build.get("stage_count") == 6 and build.get("lexicon_words_total") == 15753
        and build.get("listening_item_count") == 300 and build.get("phonics_support_count") == 7
        and build.get("writing_levels") == 4 and build.get("bundled_audio_files") == 0
        and build.get("html_path") == "dist/cijie-stage-paths-v1.82.html",
        f"app_bytes={build.get('html_bytes')} stages={build.get('stage_count')}")

    audit = _json("reports/v1.18/stage_app_audit_v182.json")
    add("stage_app_audit_v182", audit.get("version") == "1.82.0" and audit.get("passed") is True
        and audit.get("issues") == [] and len(audit.get("checks", [])) == 16
        and audit.get("html_sha256") == app_sha
        and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])),
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))}")

    lint = _json("reports/v1.18/content_lint_v182.json")
    lpp, fl = lint.get("launch_pack", {}), lint.get("full_library", {})
    add("content_lint_v182", lint.get("version") == "1.82.0" and lint.get("passed") is True
        and lint.get("blockers_count") == 0 and lint.get("warnings_count") == 5
        and lint.get("synthetic") is True and lint.get("human_review") is False
        and lpp.get("cards") == 300 and lpp.get("examples_checked") == 1670
        and lpp.get("same_word_cross_layer_reuse_groups") == 0 and lpp.get("cross_word_unexpected_duplicates") == 0
        and lpp.get("cross_word_same_chinese_translation") == 0 and lpp.get("sensitive_hits") == 0
        and fl.get("example_rows") == 23433 and fl.get("passage_count") == 91
        and fl.get("duplicate_example_groups") == 80 and fl.get("duplicate_zh_groups") == 89
        and fl.get("phrases_inflection_unverified") == 59 and fl.get("phrases_inflection_unverified_v181_baseline") == 522
        and fl.get("sensitive_scan", {}).get("total") == 126 and fl.get("passages_issues") == [],
        f"passed={lint.get('passed')} blockers={lint.get('blockers_count')} unverified={fl.get('phrases_inflection_unverified')}")

    queue = _json("reports/v1.18/content_review_queue_v182.json")
    add("content_review_queue_v182", queue.get("version") == "1.82.0" and queue.get("queue_rows") == 375
        and queue.get("by_category") == {"duplicate_example": 80, "duplicate_translation": 89, "sensitive_context": 126,
                                         "phrase_inflection_unverified": 59, "zh_ascii": 21}
        and queue.get("reviewed") == 0 and queue.get("status") == "awaiting_human_review"
        and (ROOT / queue.get("csv_path", "")).exists(),
        f"rows={queue.get('queue_rows')} reviewed={queue.get('reviewed')}")
    qcsv = (ROOT / "reports" / "v1.18" / "content_review_queue_v182.csv").read_text(encoding="utf-8-sig").splitlines()
    add("content_review_queue_csv", len(qcsv) == 376 and "pending_human_review" in qcsv[1],
        f"csv_lines={len(qcsv)}")

    cal = _json("reports/v1.18/ai_review_calibration_v182.json")
    add("ai_review_calibration_v182", cal.get("version") == "1.82.0" and cal.get("synthetic") is True
        and cal.get("human_review") is False and cal.get("real_teacher_data") is False
        and cal.get("sample_size") == 60 and cal.get("total_probes") == 420
        and cal.get("rule_detectable_recall", 0) >= 0.95 and cal.get("mean_detectable_recall", 0) >= 0.95
        and cal.get("clean_false_positive_rate") == 0.0 and cal.get("semantic_swap_miss_rate") == 1.0,
        f"recall={cal.get('rule_detectable_recall')} clean_fp={cal.get('clean_false_positive_rate')} swap_miss={cal.get('semantic_swap_miss_rate')}")

    pilot = _json("reports/v1.18/pilot_status_v182.json")
    add("pilot_status_v182", pilot.get("version") == "1.82.0" and pilot.get("status") == "awaiting_human_data"
        and pilot.get("rows") == 0 and pilot.get("real_student_data") is False
        and (ROOT / pilot.get("template_path", "")).exists(),
        f"status={pilot.get('status')} rows={pilot.get('rows')}")

    health = _json("reports/v1.18/project_health_v182.json")
    add("project_health_v182", health.get("version") == "1.82.0" and health.get("package_version") == "1.82.0"
        and health.get("frozen_counts", {}).get("lexicon") == 15753
        and health.get("frozen_counts", {}).get("usage") == 3145
        and health.get("frozen_counts", {}).get("senses") == 1921
        and health.get("frozen_counts", {}).get("phrases") == 2614
        and health.get("stage_paths", {}).get("stage_count") == 6
        and health.get("stage_paths", {}).get("lexicon_words_total") == 15753
        and health.get("stage_paths", {}).get("listening_items") == 300
        and health.get("stage_paths", {}).get("app_bytes") == 314321
        and health.get("stage_paths", {}).get("bundled_audio_files") == 0
        and health.get("stage_paths", {}).get("app_audit", {}).get("passed") is True
        and health.get("content_lint", {}).get("passed") is True
        and health.get("content_lint", {}).get("blockers") == 0
        and health.get("content_review_queue", {}).get("queue_rows") == 375
        and health.get("content_review_queue", {}).get("status") == "awaiting_human_review"
        and health.get("real_pilot", {}).get("status") == "awaiting_human_data"
        and health.get("real_pilot", {}).get("rows") == 0
        and health.get("ai_review_calibration", {}).get("rule_detectable_recall", 0) >= 0.95
        and health.get("known_gaps", {}).get("real_teacher_ratings") == 0
        and health.get("known_gaps", {}).get("real_student_data") == 0,
        f"version={health.get('version')} queue={health.get('content_review_queue', {}).get('queue_rows')}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    add("notice_src_copy_synced", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    for nm in ("MODEL_CARD.md", "DATA_CARD.md"):
        text = (ROOT / "docs" / nm).read_text(encoding="utf-8")
        block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.75 历史版本" in text else ""
        add(f"{nm}_v175_frozen", all(t in block for t in ("4,419", "1,873", "2,546", "3,115", "23,378"))
            and not any(t in block for t in ("4,535", "3,145", "23,524")), "v1.75 frozen block")

    dd = ROOT / "dist_data" / "cijie-1.82.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_82_manifest", m.get("lexicon_version") == "1.82.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs_v182", sp.get("version") == "1.82.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_82_exists", False, "dist_data/cijie-1.82.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.82.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v182.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)