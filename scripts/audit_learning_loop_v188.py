# -*- coding: utf-8 -*-
"""v1.88 学习应用 4.0 审计：存储韧性、PWA 离线包、14 天学习洞察、提示校准与真实浏览器 E2E。

用法：python scripts/audit_learning_loop_v188.py
输出：reports/v1.18/learning_app_audit_v188.json
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie import learning_loop_v188 as v188  # noqa: E402

R = ROOT / "reports" / "v1.18"
checks: list[dict] = []


def chk(name: str, ok: bool, detail: object = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:240]})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _j(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def _png_size(p: Path) -> tuple[int, int]:
    b = p.read_bytes()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    return struct.unpack(">II", b[16:24])


def main() -> int:
    checks.clear()
    g = globals()
    chk("version", cijie.__version__ == "1.88.0", cijie.__version__)
    for name in ["PACK_SCHEMA_V188", "APP_SCHEMA_V188", "STATE_SCHEMA_V188", "INSIGHTS_SCHEMA_V188",
                 "STORAGE_SCHEMA_V188", "PWA_SCHEMA_V188", "CALIBRATION_SCHEMA_V188",
                 "STORAGE_POLICY_V188", "PWA_POLICY_V188", "new_learning_state_v188", "normalize_state_v188",
                 "record_practice_v188", "is_newer_state_v188", "build_learning_insights_v188",
                 "classify_review_hint_v188", "build_learning_pack_v188", "learning_pack_v188_public"]:
        chk("api:" + name, getattr(cijie, name, None) is not None)
    chk("api_v187_preserved", callable(getattr(cijie, "build_daily_plan_v187", None)) and callable(cijie.build_daily_plan))

    # 1. 状态与存储契约
    st = v188.new_learning_state_v188("primary_mid", 3, "core", "standard")
    chk("state_schema_fields", st["schema"] == v188.STATE_SCHEMA_V188 and st["version"] == "1.88.0" and st["rev"] == 0 and st["updated_at"] == "")
    st1 = v188.record_practice_v188(st, "apple", True, mode="dictation", date="2026-12-01")
    st2 = v188.record_practice_v188(st1, "apple", False, mode="dictation", date="2026-12-01")
    chk("record_increments_rev", st1["rev"] == 1 and st2["rev"] == 2 and st1["updated_at"].endswith("Z") and st1["history"][0]["date"] == "2026-12-01")
    old = {"schema": "cijie-learning-state-v185-1.0", "version": "1.85.0", "stage": "primary_low", "week": 1, "track": "core", "updated": "2026-12-01"}
    nst = v188.normalize_state_v188(old)
    chk("legacy_state_normalized", nst["schema"] == v188.STATE_SCHEMA_V188 and nst["rev"] == 0 and nst["updated_at"] == "2026-12-01T00:00:00" and nst["history"] == [])
    chk("newer_by_rev", v188.is_newer_state_v188(st2, st1) and not v188.is_newer_state_v188(st1, st2))
    chk("newer_by_timestamp_tie", v188.is_newer_state_v188({"rev": 3, "updated_at": "2026-12-02T00:00:00Z"}, {"rev": 3, "updated_at": "2026-12-01T00:00:00Z"}))
    chk("newer_rejects_garbage", v188.is_newer_state_v188(None, st1) is False and v188.is_newer_state_v188(st1, None) is True)
    sp = v188.STORAGE_POLICY_V188
    chk("storage_policy", sp["local_storage_prefix"] == "cijie_learning_loop_v188_state_" and sp["snapshots_keep"] == 5 and sp["snapshot_every_revisions"] == 10 and sp["no_cloud"] is True)
    chk("storage_legacy_v185_fix", "cijie_learning_loop_v185_state_" in sp["legacy_prefixes"] and sp["legacy_prefixes"] == ["cijie_learning_loop_v187_state_", "cijie_learning_loop_v186_state_", "cijie_learning_loop_v185_state_"])
    chk("storage_legacy_exact_fallback", sp["legacy_exact_fallbacks"] == ["cijie_learning_loop_v185_state", "cijie_learning_loop_v184_state"])

    # 2. 14 天学习洞察
    s = v188.new_learning_state_v188("primary_high", 1, "core", "standard")
    s = v188.record_practice_v188(s, "apple", True, mode="dictation", date="2026-12-26")
    s = v188.record_practice_v188(s, "apple", True, mode="dictation", date="2026-12-27")
    s = v188.record_practice_v188(s, "berry", False, mode="dictation", date="2026-12-28")
    s = v188.record_practice_v188(s, "berry", False, mode="dictation", date="2026-12-28")
    s = v188.record_practice_v188(s, "berry", False, mode="dictation", date="2026-12-28")
    ins = v188.build_learning_insights_v188(s, "2026-12-28")
    chk("insights_schema", ins["schema"] == v188.INSIGHTS_SCHEMA_V188 and ins["rule_based"] is True and ins["not_assessment"] is True)
    chk("insights_window_14", len(ins["days"]) == 14 and ins["days"][-1]["date"] == "2026-12-28" and ins["days"][0]["date"] == "2026-12-15")
    chk("insights_counts", ins["active_days_14"] == 3 and ins["current_streak"] == 3 and ins["longest_streak"] == 3 and ins["total_attempts"] == 5, (ins["active_days_14"], ins["current_streak"], ins["total_attempts"]))
    chk("insights_accuracy", ins["overall_accuracy"] == 0.4 and ins["days"][-1]["attempts"] == 3 and ins["days"][-1]["correct"] == 0)
    chk("insights_leech", len(ins["leech_words"]) == 1 and ins["leech_words"][0]["word"] == "berry")
    chk("insights_suggestion", ins["recommendation"]["code"] in {"start_today", "review_due", "fix_leech", "keep_streak", "continue"} and len(ins["next_actions"]) >= 1, ins["recommendation"])
    chk("insights_start_today", v188.build_learning_insights_v188(v188.new_learning_state_v188(), "2026-12-28")["recommendation"]["code"] == "start_today")

    # 3. 提示校准
    cal = _j("review_calibration_v188.json")
    chk("calibration_counts", cal["reviewed_hint_rows"] == 33 and cal["classification_counts"] == {"likely_false_positive": 33}, cal["classification_counts"])
    chk("calibration_reasons", cal["reason_code_counts"] == {"quoted_or_bracketed_sentence_end_is_valid": 4, "substring_or_hyphen_false_positive": 6, "natural_repetition_in_fixed_phrase_or_compound": 3, "short_gloss_or_translation_ratio_threshold": 20}, cal["reason_code_counts"])
    chk("calibration_flags", cal["synthetic"] is True and cal["human_review"] is False and cal["real_student_data"] is False and all(r.get("human_review") is False for r in cal["rows"]))

    # 4. 打包与单文件/PWA
    pack = _j("learning_pack_v188.json")
    b = _j("learning_app_build_v188.json")
    chk("pack_meta", pack["schema"] == "cijie-learning-pack-v188-1.0" and pack["app_schema"] == "cijie-learning-app-v188-1.0" and pack["version"] == "1.88.0" and pack["kind"] == "learning_engine_v188")
    chk("pack_flags", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and pack["calibrated"] is False and pack["not_official_curriculum"] is True)
    chk("pack_course_unchanged", pack["course_summary"]["stage_count"] == 6 and pack["course_summary"]["total_course_words"] == 3200 and pack["course_summary"]["total_weeks"] == 128 and pack["course_summary"]["anchor_stories_unique"] == 12)
    chk("pack_boundary", all(t in pack["boundary"] for t in ["synthetic=true / human_review=false", "6,540", "随包音频 0 个", "真实学生数据 0", "不是官方课标", "不是测评", "IPA 按项目决策暂不作为完全自有版权阻塞项"]))
    chk("pack_storage_contract", pack["storage_contract"] == sp and pack["pwa_contract"] == v188.PWA_POLICY_V188)
    chk("pack_insights_model", pack["insights_model"]["window_days"] == 14 and pack["insights_model"]["rule_based"] is True and pack["insights_model"]["not_assessment"] is True)
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.88.html"
    html = html_path.read_bytes()
    txt = html.decode("utf-8")
    chk("build_meta", b["version"] == "1.88.0" and b["html_path"] == "dist/cijie-learning-loop-v1.88.html" and b["html_bytes"] == len(html) and b["html_sha256"] == sha(html_path), (b["html_bytes"], len(html)))
    chk("build_flags", b["synthetic"] is True and b["human_review"] is False and b["real_student_data"] is False and b["calibrated"] is False)
    chk("build_course", b["stage_count"] == 6 and b["core_words_total"] == 1800 and b["advanced_words_total"] == 1400 and b["total_weeks"] == 128 and b["audio_manifest_rows"] == 6540 and b["bundled_audio_files"] == 0)
    for tok in ["cijie_learning_loop_v188_state_", "cijie_learning_state_v188", "cijie_learning_loop_v185_state_", "cijie_learning_loop_v185_state\"",
                "cijie_learning_v188", "__snapshots__", "__profiles__", "lastSnapshotRev >= 0", "cijie_quarantine_",
                "manifest.webmanifest", "serviceWorker.register", "beforeinstallprompt", "appinstalled",
                "cijie-pwa-v1.88.0", "14 天学习洞察", "近 14 天活跃", "bars = ins.days.map", "nextQuestion", "synthetic=true / human_review=false", "真实学生数据 0"]:
        chk("app_token:" + tok, tok in txt)
    for bad in ["__CIJIE_DATA__", "__VERSION__", "<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http', "cdn.", "googleapis"]:
        chk("app_no_external:" + bad, bad not in txt)
    chk("app_no_bundled_audio", len(list((ROOT / "dist").glob("*.mp3"))) + len(list((ROOT / "dist").glob("*.wav"))) + len(list((ROOT / "dist").glob("*.m4a"))) == 0)

    pwa = b["pwa"]
    pd = ROOT / pwa["dir"]
    chk("pwa_files", all((pd / x).is_file() for x in ["index.html", "manifest.webmanifest", "sw.js", "icons/icon-192.png", "icons/icon-512.png", "安装说明.txt"]))
    chk("pwa_hashes", sha(pd / "index.html") == pwa["index_sha256"] and (pd / "index.html").stat().st_size == pwa["index_bytes"]
        and sha(pd / "manifest.webmanifest") == pwa["manifest_sha256"] and sha(pd / "sw.js") == pwa["sw_sha256"])
    man = json.loads((pd / "manifest.webmanifest").read_text(encoding="utf-8"))
    chk("pwa_manifest", man["name"] == "词阶 CiJie 学习闭环 4.0（离线 PWA）" and man["short_name"] == "词阶 CiJie" and man["display"] == "standalone" and man["start_url"] == "./index.html" and man["scope"] == "./" and man["theme_color"] == "#0f5c5c" and len(man["icons"]) == 2, man.get("name"))
    chk("pwa_icons_png", _png_size(pd / "icons/icon-192.png") == (192, 192) and _png_size(pd / "icons/icon-512.png") == (512, 512))
    chk("pwa_icon_hashes", sha(pd / "icons/icon-192.png") == pwa["icons"]["192"]["sha256"] and sha(pd / "icons/icon-512.png") == pwa["icons"]["512"]["sha256"])
    sw = (pd / "sw.js").read_text(encoding="utf-8")
    chk("pwa_sw_contract", "cijie-pwa-v1.88.0" in sw and "manifest.webmanifest" in sw and "icons/icon-512.png" in sw and "caches.match" in sw and "skipWaiting" in sw and "clients.claim" in sw)
    chk("pwa_index_synced", (pd / "index.html").read_text(encoding="utf-8").startswith(txt[:200]) and "cijie_learning_loop_v188_state_" in (pd / "index.html").read_text(encoding="utf-8"))

    # 5. 真实浏览器 E2E 与 v1.87 冻结
    e2e = _j("pwa_e2e_v188.json")
    chk("e2e_all_passed", e2e["all_passed"] is True and e2e["passed"] == e2e["total"] and e2e["failed"] == 0 and e2e["total"] >= 18, f"{e2e['passed']}/{e2e['total']}")
    chk("e2e_flags", e2e["synthetic"] is True and e2e["human_review"] is False and e2e["real_student_data"] is False and "Chromium" in e2e["browser"]["engine"])
    chk("e2e_covers_keys", all(any(k in c["name"] for c in e2e["checks"]) for k in ["migration", "snapshot restore", "corrupt", "insights", "service worker", "offline fallback"]))
    v187 = ROOT / "dist" / "cijie-learning-loop-v1.87.html"
    chk("v187_frozen_intact", sha(v187) == "fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94" and v187.stat().st_size == 3591254)

    failed = [c for c in checks if not c["ok"]]
    out = {"kind": "learning_app_audit_v188", "version": cijie.__version__, "ok": not failed, "all_passed": not failed,
           "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": checks,
           "synthetic": True, "human_review": False, "real_student_data": False,
           "summary": {"html_bytes": len(html), "html_sha256": b["html_sha256"], "pwa_index_bytes": pwa["index_bytes"],
                       "e2e": f"{e2e['passed']}/{e2e['total']}", "calibration": cal["classification_counts"],
                       "snapshots_keep": 5, "insights_days": 14, "storage_rev_fields": True}}
    (R / "learning_app_audit_v188.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"audit_learning_loop_v188: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())