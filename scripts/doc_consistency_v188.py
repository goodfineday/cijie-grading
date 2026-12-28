# -*- coding: utf-8 -*-
"""v1.88 文档/元数据/报告/数据契约一致性检查。

用法：python scripts/doc_consistency_v188.py
输出：reports/v1.18/doc_consistency_v188.json
"""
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


def check() -> dict:
    checks.clear()
    chk("version_1_88_0", cijie.__version__ == "1.88.0", cijie.__version__)

    py = _read("pyproject.toml")
    chk("pyproject_version", 'version = "1.88.0"' in py)
    chk("pyproject_desc", all(t in py for t in ["学习应用 4.0", "PWA", "存储韧性 3.0", "14 天学习洞察", "6,540", "连续叙事锚定故事", "synthetic=true / human_review=false"]))
    chk("pyproject_package_data_json", '"data/*.json"' in py and '"templates/*.html"' in py)

    ci = _read("CITATION.cff")
    chk("citation_version", "version: 1.88.0" in ci and "Version 1.88 adds" in ci)
    chk("citation_meta_tokens", all(t in ci for t in ["storage resilience 3.0", "PWA", "14-day rule-based learning insights", "human_review=false", "18/18", "not", "grade"]))
    zen = json.loads(_read(".zenodo.json"))
    chk("zenodo_version", zen.get("version") == "1.88.0")
    chk("zenodo_desc_tokens", all(t in zen.get("description", "") for t in ["Version 1.88", "PWA", "14-day rule-based learning insights", "human_review=false", "18/18"]))

    nt = _read("NOTICE")
    chk("notice_current", "当前发行版：v1.88.0" in nt and "dist_data/cijie-1.88.0" in nt)
    chk("notice_v188_bullet", "学习端 v1.88 产物新增学习应用 4.0" in nt and "cijie-pwa-v1.88" in nt and "88/88" in nt)
    chk("notice_history", "学习端 v1.87 产物新增四维间隔掌握" in nt and "110/110" in nt and "学习端 v1.86 产物新增阅读对齐" in nt)
    chk("notice_src_synced", (ROOT / "src" / "cijie" / "NOTICE").read_bytes() == (ROOT / "NOTICE").read_bytes())

    rd = _read("README.md")
    chk("readme_current", "> **v1.88 当前版本" in rd and "> **v1.87 历史版本" in rd and "> **v1.86 历史版本" in rd)
    chk("readme_tokens", all(t in rd for t in ["数据防丢 3.0", "PWA", "14 天学习洞察", "33 条", "四维间隔掌握", "12 篇项目原创连续叙事锚定故事", "6,540", "IndexedDB", "不是自动评分", "synthetic=true / human_review=false", "真实学生数据 0"]))

    cl = _read("CHANGELOG.md")
    chk("changelog_1_88", cl.find("## [1.88.0]") >= 0 and cl.find("## [1.88.0]") < cl.find("## [1.87.0]"))
    chk("changelog_entry_tokens", all(t in cl.split("## [1.88.0]")[1].split("## [1.87.0]")[0] for t in ["存储韧性 3.0", "PWA", "14 天学习洞察", "likely_false_positive", "18/18", "88/88"]))

    rm = _read("docs/ROADMAP.md")
    chk("roadmap_current", "> **v1.88 更新" in rm and "> **v1.87 历史更新" in rm and "学习应用 4.0" in rm)
    mc = _read("docs/MODEL_CARD.md")
    chk("model_card_current", mc.startswith("# 词阶 CiJie Model Card（v1.88）") and "> **v1.88 当前版本" in mc and "> **v1.87 历史版本" in mc)
    dc = _read("docs/DATA_CARD.md")
    chk("data_card_current", dc.startswith("# 词阶 CiJie Data Card（v1.88）") and "> **v1.88 当前版本" in dc and "> **v1.87 历史版本" in dc)

    sdk = _read("docs/SDK_AND_API.md")
    chk("sdk_v188", all(t in sdk for t in ["v1.88 更新", "1.88.0", "build_learning_insights_v188", "STORAGE_POLICY_V188", "cijie-learning-pack-v188-1.0", "cijie-pwa-contract-v188-1.0", "v1.87 历史更新", 'policy="v1.59"']))
    lex = _read("docs/LEXICON.md")
    chk("lexicon_v188", all(t in lex for t in ["v1.88 更新", "1.88.0", "15,753", "3,145", "4,535", "不改写任何词条"]))
    ga = _read("docs/GRADE_ALIGNMENT.md")
    chk("grade_alignment_v188", all(t in ga for t in ["v1.88 更新", "1.88.0", "存储韧性 3.0", "PWA", "14 天学习洞察", "不是官方课标"]))

    doc_tokens = {
        "docs/LEARNING_LOOP_v1.88.md": ["学习应用 4.0", "存储韧性 3.0", "可安装 PWA 离线包", "14 天学习洞察", "33 条", "cijie_learning_loop_v188_state_", "cijie_learning_loop_v185_state_", "3,200", "128", "6,540", "不是测评", "synthetic=true / human_review=false"],
        "docs/PWA_v1.88.md": ["dist/cijie-pwa-v1.88", "manifest.webmanifest", "sw.js", "cijie-pwa-v1.88.0", "5 项", "192×192", "512×512", "真实 Android/iOS 手机矩阵"],
        "docs/DATA_SAFETY_v1.88.md": ["rev", "updated_at", "5 份", "每 10 个修订号", "cijie_learning_loop_v185_state_", "cijie_quarantine_", "不是云同步"],
        "docs/INSIGHTS_v1.88.md": ["14 天", "连续打卡", "易错词", "start_today", "review_due", "fix_leech", "keep_streak", "continue", "不是标准化测评"],
        "docs/QUALITY_CALIBRATION_v1.88.md": ["33 条", "likely_false_positive", "needs_human_spotcheck 0 条", "4", "6", "3", "20", "human_review=false"],
        "docs/UPGRADE_NOTES_v1.88.md": ["学习应用 4.0", "存储韧性 3.0", "PWA", "14 天", "33 条", "真实学生数据 0", "未解决"],
        "docs/PROJECT_HEALTH_v1.88.md": ["v1.88.0", "88/88", "18/18", "真实手机浏览器矩阵", "真实学生数据 0", "不是测评", "仍未解决"],
        "dist/cijie-learning-loop-guide-v1.88.md": ["v1.88", "3,200", "128", "12 篇", "6,540", "真实学生数据 0", "不是自动评分", "不是官方课标"],
    }
    for rel, toks in doc_tokens.items():
        if not (ROOT / rel).is_file():
            chk("doc:" + rel, False, "missing")
            continue
        t = _read(rel)
        miss = [x for x in toks if x not in t]
        chk("doc:" + rel, not miss and len(t) > 150, "missing=" + ",".join(miss))

    for name in ["STORAGE_POLICY_V188", "PWA_POLICY_V188", "PACK_SCHEMA_V188", "APP_SCHEMA_V188", "STATE_SCHEMA_V188",
                 "INSIGHTS_SCHEMA_V188", "STORAGE_SCHEMA_V188", "PWA_SCHEMA_V188", "CALIBRATION_SCHEMA_V188",
                 "new_learning_state_v188", "normalize_state_v188", "record_practice_v188", "is_newer_state_v188",
                 "build_learning_insights_v188", "classify_review_hint_v188", "build_learning_pack_v188", "learning_pack_v188_public"]:
        chk("export:" + name, callable(getattr(cijie, name, None)) or getattr(cijie, name, None) is not None)
    for name in ["load_anchor_stories_v187", "record_practice_v187", "evaluate_writing_v187", "build_learning_pack_v187", "build_daily_plan_v187"]:
        chk("export_legacy:" + name, callable(getattr(cijie, name, None)))

    try:
        pack = _j("learning_pack_v188.json")
        chk("pack_schema", pack.get("schema") == "cijie-learning-pack-v188-1.0" and pack.get("app_schema") == "cijie-learning-app-v188-1.0" and pack.get("version") == "1.88.0" and pack.get("kind") == "learning_engine_v188")
        chk("pack_flags", pack.get("synthetic") is True and pack.get("human_review") is False and pack.get("calibrated") is False and pack.get("real_student_data") is False and pack.get("not_official_curriculum") is True)
        cs = pack.get("course_summary", {})
        chk("pack_course_summary", cs.get("stage_count") == 6 and cs.get("core_words_total") == 1800 and cs.get("advanced_words_total") == 1400 and cs.get("total_course_words") == 3200 and cs.get("total_weeks") == 128 and cs.get("anchor_stories_unique") == 12 and cs.get("anchor_story_assignments") == 22, cs)
        ams = pack.get("audio_manifest_summary", {})
        chk("pack_audio_summary", ams.get("rows") == 6540 and ams.get("word_rows") == 3200 and ams.get("sentence_rows") == 3200 and ams.get("passage_rows") == 128 and ams.get("anchor_story_rows") == 12 and ams.get("bundled_audio_files") == 0, ams)
        chk("pack_storage", pack.get("storage_contract") == cijie.STORAGE_POLICY_V188 and pack.get("storage_contract", {}).get("snapshots_keep") == 5)
        chk("pack_pwa", pack.get("pwa_contract") == cijie.PWA_POLICY_V188 and pack.get("pwa_contract", {}).get("cache_name") == "cijie-pwa-v1.88.0")
        chk("pack_insights", pack.get("insights_model", {}).get("window_days") == 14 and pack.get("insights_model", {}).get("rule_based") is True and pack.get("insights_model", {}).get("not_assessment") is True)
        chk("pack_boundary_tokens", all(t in pack.get("boundary", "") for t in ["synthetic=true / human_review=false", "6,540", "随包音频 0 个", "真实学生数据 0", "不是官方课标", "不是测评", "IPA 按项目决策暂不作为完全自有版权阻塞项"]))
    except Exception as exc:  # noqa: BLE001
        chk("pack_parse", False, str(exc))

    try:
        b = _j("learning_app_build_v188.json")
        html = (ROOT / "dist" / "cijie-learning-loop-v1.88.html").read_bytes()
        chk("build_file_bytes_sha", len(html) == b.get("html_bytes") and hashlib.sha256(html).hexdigest() == b.get("html_sha256"), b.get("html_sha256"))
        chk("build_fields", b.get("version") == "1.88.0" and b.get("schema") == "cijie-learning-pack-v188-1.0" and b.get("app_schema") == "cijie-learning-app-v188-1.0")
        chk("build_course", b.get("stage_count") == 6 and b.get("total_course_words") == 3200 and b.get("total_weeks") == 128 and b.get("audio_manifest_rows") == 6540 and b.get("bundled_audio_files") == 0)
        chk("build_flags", b.get("synthetic") is True and b.get("human_review") is False and b.get("real_student_data") is False and b.get("calibrated") is False)
        txt = html.decode("utf-8")
        for tok in ["cijie_learning_loop_v188_state_", "cijie_learning_state_v188", "cijie_learning_loop_v185_state_", "cijie_learning_loop_v187_state_", "cijie_learning_v188", "__snapshots__", "cijie_quarantine_", "manifest.webmanifest", "serviceWorker", "beforeinstallprompt", "cijie-pwa-v1.88.0", "14 天学习洞察", "bars = ins.days.map", "synthetic=true / human_review=false", "真实学生数据 0", "本地语音", "不是自动评分"]:
            chk("app_token:" + tok, tok in txt)
        pwa = b.get("pwa", {})
        pd = ROOT / pwa.get("dir", "")
        chk("pwa_index_sha", hashlib.sha256((pd / "index.html").read_bytes()).hexdigest() == pwa.get("index_sha256") and (pd / "index.html").stat().st_size == pwa.get("index_bytes"))
        chk("pwa_manifest_sha", all(hashlib.sha256((pd / f).read_bytes()).hexdigest() == pwa.get(k) for f, k in [("manifest.webmanifest", "manifest_sha256"), ("sw.js", "sw_sha256")]))
        man = json.loads((pd / "manifest.webmanifest").read_text(encoding="utf-8"))
        chk("pwa_manifest_fields", man.get("display") == "standalone" and man.get("start_url") == "./index.html" and man.get("scope") == "./" and man.get("theme_color") == "#0f5c5c" and len(man.get("icons", [])) == 2)
    except Exception as exc:  # noqa: BLE001
        chk("build_parse", False, str(exc))

    try:
        au = _j("learning_app_audit_v188.json")
        chk("audit_v188", au.get("all_passed") is True and au.get("failed") == 0 and au.get("passed") == au.get("total") and au.get("total", 0) >= 80, f"{au.get('passed')}/{au.get('total')}")
        cal = _j("review_calibration_v188.json")
        chk("calibration_v188", cal.get("reviewed_hint_rows") == 33 and cal.get("classification_counts") == {"likely_false_positive": 33} and cal.get("reason_code_counts") == {"quoted_or_bracketed_sentence_end_is_valid": 4, "substring_or_hyphen_false_positive": 6, "natural_repetition_in_fixed_phrase_or_compound": 3, "short_gloss_or_translation_ratio_threshold": 20} and cal.get("human_review") is False and cal.get("synthetic") is True)
        e2e = _j("pwa_e2e_v188.json")
        chk("e2e_v188", e2e.get("all_passed") is True and e2e.get("passed") == 18 and e2e.get("total") == 18 and e2e.get("failed") == 0 and e2e.get("human_review") is False)
        hs = _j("project_health_v188.json")
        chk("health_v188", hs.get("ok") is True and hs.get("passed") == hs.get("total") and hs.get("failed") == 0, f"{hs.get('passed')}/{hs.get('total')}")
        hg = _j("history_guard_v188.json")
        chk("history_guard_v188", hg.get("ok") is True and hg.get("passed") == hg.get("total") and hg.get("total", 0) >= 55, f"{hg.get('passed')}/{hg.get('total')}")
        chk("frozen_v187_intact", _j("learning_app_audit_v187.json").get("passed") == 110 and _j("project_health_v187.json").get("passed") == 39 and _j("doc_consistency_v187.json").get("passed") == 123)
    except Exception as exc:  # noqa: BLE001
        chk("reports_parse", False, str(exc))

    try:
        dd = ROOT / "dist_data" / "cijie-1.88.0"
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        chk("dist_data_1_88_manifest", dd.is_dir() and m.get("lexicon_version") == "1.88.0" and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535 and m.get("evidence_profile", {}).get("human_reviewed") is False, m.get("counts"))
        chk("dist_data_stage_packs_v188", sp.get("version") == "1.88.0" and sp.get("totals", {}).get("rows") == 31100 and sp.get("totals", {}).get("presets") == 11 and len(sp.get("files", {})) == 22, (sp.get("version"), len(sp.get("files", {}))))
        nd = (dd / "NOTICE").read_bytes() if (dd / "NOTICE").is_file() else b""
        chk("dist_data_notice_synced_v188", nd == (ROOT / "NOTICE").read_bytes() and len(nd) > 3000, len(nd))
    except Exception as exc:  # noqa: BLE001
        chk("dist_data_v188", False, str(exc))

    try:
        y = _read(".github/workflows/ci.yml")
        chk("ci_v188_job", "v188_learning_app_pwa" in y and "scripts/rebuild_v188.py" in y and "tests.test_v88" in y and "doc_consistency_v188.py" in y)
        chk("ci_v188_restores_v187", "cijie-1.87.0-evidence-pack.zip" in y and "v186_frozen_artifacts" in y)
    except Exception as exc:  # noqa: BLE001
        chk("ci_parse", False, str(exc))

    failed = [c for c in checks if not c["ok"]]
    return {"version": cijie.__version__, "ok": not failed, "issues": [c["name"] + ": " + c["detail"] for c in failed],
            "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": list(checks)}


def main() -> int:
    out = check()
    (R / "doc_consistency_v188.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"doc_consistency_v188: {out['passed']}/{out['total']} passed")
    for issue in out["issues"]:
        print("FAIL", issue[:240])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())