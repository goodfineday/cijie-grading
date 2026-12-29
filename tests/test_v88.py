# -*- coding: utf-8 -*-
"""v1.88.0 回归测试：学习应用 4.0（存储韧性、可安装 PWA、14 天学习洞察、33 条提示校准、真实浏览器 E2E 与守卫）。"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

import cijie
from cijie import learning_loop_v188 as v188

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


class V188Tests(unittest.TestCase):
    def test_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.93.0")
        for rel, needle in (("pyproject.toml", 'version = "1.93.0"'), ("CITATION.cff", "version: 1.93.0"), (".zenodo.json", '"version": "1.93.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        for tok in ("学习应用 6.3", "四层口径", "11,483", "synthetic=true / human_review=false"):
            self.assertIn(tok, py)
        for name in ("STORAGE_POLICY_V188", "PWA_POLICY_V188", "PACK_SCHEMA_V188", "APP_SCHEMA_V188", "STATE_SCHEMA_V188",
                     "INSIGHTS_SCHEMA_V188", "STORAGE_SCHEMA_V188", "PWA_SCHEMA_V188", "CALIBRATION_SCHEMA_V188",
                     "new_learning_state_v188", "normalize_state_v188", "record_practice_v188", "is_newer_state_v188",
                     "build_learning_insights_v188", "classify_review_hint_v188", "build_learning_pack_v188", "learning_pack_v188_public"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertTrue(callable(cijie.build_daily_plan_v187))
        self.assertTrue(callable(cijie.load_anchor_stories_v187))

    def test_notice_and_readme_current_history(self):
        nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
        for tok in ("当前发行版：v1.93.0", "dist_data/cijie-1.93.0", "学习端 v1.90 产物", "学习端 v1.89 产物", "学习端 v1.88 产物", "学习端 v1.87 产物", "110/110", "88/88", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)
        self.assertEqual((ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        rd = (ROOT / "README.md").read_text(encoding="utf-8")
        for tok in ("> **v1.93 当前版本", "> **v1.89 历史版本", "> **v1.88 历史版本", "> **v1.87 历史版本", "数据防丢 3.0", "PWA", "14 天学习洞察", "四维间隔掌握", "12 篇项目原创连续叙事锚定故事", "6,540", "IndexedDB", "不是自动评分"):
            self.assertIn(tok, rd)

    def test_state_contract_and_migration(self):
        st = v188.new_learning_state_v188("primary_mid", 3, "core", "standard")
        self.assertEqual((st["schema"], st["version"], st["rev"], st["updated_at"]), (v188.STATE_SCHEMA_V188, "1.93.0", 0, ""))
        a = v188.record_practice_v188(st, "apple", True, mode="dictation", date="2026-12-01")
        b = v188.record_practice_v188(a, "apple", False, mode="dictation", date="2026-12-02")
        self.assertEqual((a["rev"], b["rev"]), (1, 2))
        self.assertTrue(a["updated_at"].endswith("Z"))
        old = {"schema": "cijie-learning-state-v185-1.0", "version": "1.85.0", "stage": "primary_low", "week": 1, "track": "core", "updated": "2026-12-01"}
        n = v188.normalize_state_v188(old)
        self.assertEqual((n["schema"], n["rev"], n["updated_at"]), (v188.STATE_SCHEMA_V188, 0, "2026-12-01T00:00:00"))
        self.assertEqual(n["history"], [])
        self.assertTrue(v188.is_newer_state_v188({"rev": 3, "updated_at": "2026-12-02T00:00:00Z"}, {"rev": 3, "updated_at": "2026-12-01T00:00:00Z"}))
        self.assertFalse(v188.is_newer_state_v188(None, a))
        self.assertTrue(v188.is_newer_state_v188(a, None))

    def test_storage_policy(self):
        sp = v188.STORAGE_POLICY_V188
        self.assertEqual(sp["local_storage_prefix"], "cijie_learning_loop_v188_state_")
        self.assertEqual(sp["legacy_prefixes"], ["cijie_learning_loop_v187_state_", "cijie_learning_loop_v186_state_", "cijie_learning_loop_v185_state_"])
        self.assertEqual(sp["legacy_exact_fallbacks"], ["cijie_learning_loop_v185_state", "cijie_learning_loop_v184_state"])
        self.assertEqual((sp["snapshots_keep"], sp["snapshot_every_revisions"], sp["no_cloud"]), (5, 10, True))
        self.assertEqual(sp["conflict_resolution"], "higher_rev_then_updated_at")

    def test_insights(self):
        s = v188.new_learning_state_v188("primary_high", 1, "core", "standard")
        for w, c, d in (("apple", True, "2026-12-26"), ("apple", True, "2026-12-27"), ("berry", False, "2026-12-28"), ("berry", False, "2026-12-28"), ("berry", False, "2026-12-28")):
            s = v188.record_practice_v188(s, w, c, mode="dictation", date=d)
        ins = v188.build_learning_insights_v188(s, "2026-12-28")
        self.assertEqual((ins["schema"], ins["rule_based"], ins["not_assessment"]), (v188.INSIGHTS_SCHEMA_V188, True, True))
        self.assertEqual((len(ins["days"]), ins["days"][0]["date"], ins["days"][-1]["date"]), (14, "2026-12-15", "2026-12-28"))
        self.assertEqual((ins["active_days_14"], ins["current_streak"], ins["longest_streak"], ins["total_attempts"]), (3, 3,3, 5))
        self.assertEqual(ins["overall_accuracy"], 0.4)
        self.assertEqual(ins["days"][-1]["attempts"], 3)
        self.assertEqual([x["word"] for x in ins["leech_words"]], ["berry"])
        self.assertEqual(ins["recommendation"]["code"], "fix_leech")
        self.assertTrue(ins["next_actions"])
        self.assertEqual(v188.build_learning_insights_v188(v188.new_learning_state_v188(), "2026-12-28")["recommendation"]["code"], "start_today")
        ins2 = v188.build_learning_insights_v188(s, "2026-12-30")
        self.assertEqual(ins2["current_streak"], 0)

    def test_review_calibration(self):
        cal = _j("review_calibration_v188.json")
        self.assertEqual(cal["schema"], v188.CALIBRATION_SCHEMA_V188)
        self.assertEqual(cal["reviewed_hint_rows"], 33)
        self.assertEqual(cal["classification_counts"], {"likely_false_positive": 33})
        self.assertEqual(cal["reason_code_counts"], {"quoted_or_bracketed_sentence_end_is_valid": 4, "substring_or_hyphen_false_positive": 6, "natural_repetition_in_fixed_phrase_or_compound": 3, "short_gloss_or_translation_ratio_threshold": 20})
        self.assertTrue(cal["synthetic"])
        self.assertFalse(cal["human_review"])
        self.assertTrue(all(r["human_review"] is False for r in cal["rows"]))
        self.assertTrue(all(r["classification"] == "likely_false_positive" for r in cal["rows"]))

    def test_pack_and_boundary(self):
        p = cijie.learning_pack_v188_public()
        self.assertEqual((p["schema"], p["app_schema"], p["version"], p["kind"]), ("cijie-learning-pack-v188-1.0", "cijie-learning-app-v188-1.0", "1.93.0", "learning_engine_v188"))
        self.assertEqual((p["synthetic"], p["human_review"], p["real_student_data"], p["calibrated"], p["not_official_curriculum"]), (True, False, False, False, True))
        self.assertEqual((p["course_summary"]["total_course_words"], p["course_summary"]["total_weeks"], p["course_summary"]["anchor_stories_unique"]), (3200, 128, 12))
        self.assertEqual(p["storage_contract"], v188.STORAGE_POLICY_V188)
        self.assertEqual(p["pwa_contract"], v188.PWA_POLICY_V188)
        self.assertEqual(p["insights_model"]["window_days"], 14)
        for tok in ("synthetic=true / human_review=false", "6,540", "随包音频 0 个", "真实学生数据 0", "不是官方课标", "不是测评", "IPA 按项目决策暂不作为完全自有版权阻塞项"):
            self.assertIn(tok, p["boundary"])

    def test_single_file_app(self):
        html = (ROOT / "dist" / "cijie-learning-loop-v1.88.html").read_bytes()
        b = _j("learning_app_build_v188.json")
        self.assertEqual((b["version"], b["html_bytes"], b["html_sha256"], b["html_path"]), ("1.88.0", len(html), hashlib.sha256(html).hexdigest(), "dist/cijie-learning-loop-v1.88.html"))
        txt = html.decode("utf-8")
        for tok in ("cijie_learning_loop_v188_state_", "cijie_learning_state_v188", "cijie_learning_loop_v185_state_", "cijie_learning_loop_v187_state_",
                    "cijie_learning_v188", "__snapshots__", "__profiles__", "cijie_quarantine_", "manifest.webmanifest", "serviceWorker.register",
                    "beforeinstallprompt", "cijie-pwa-v1.88.0", "14 天学习洞察", "bars = ins.days.map", "synthetic=true / human_review=false", "真实学生数据 0", "不是自动评分"):
            self.assertIn(tok, txt)
        for bad in ("__CIJIE_DATA__", "__VERSION__", "<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, txt)

    def test_pwa_package(self):
        b = _j("learning_app_build_v188.json")
        pwa = b["pwa"]
        pd = ROOT / pwa["dir"]
        for rel in ("index.html", "manifest.webmanifest", "sw.js", "icons/icon-192.png", "icons/icon-512.png", "安装说明.txt"):
            self.assertTrue((pd / rel).is_file(), rel)
        self.assertEqual(hashlib.sha256((pd / "index.html").read_bytes()).hexdigest(), pwa["index_sha256"])
        self.assertEqual(hashlib.sha256((pd / "manifest.webmanifest").read_bytes()).hexdigest(), pwa["manifest_sha256"])
        self.assertEqual(hashlib.sha256((pd / "sw.js").read_bytes()).hexdigest(), pwa["sw_sha256"])
        man = json.loads((pd / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual((man["name"], man["short_name"], man["display"], man["start_url"], man["scope"], man["theme_color"]), ("词阶 CiJie 学习闭环 4.0（离线 PWA）", "词阶 CiJie", "standalone", "./index.html", "./", "#0f5c5c"))
        self.assertEqual(len(man["icons"]), 2)
        self.assertEqual(((pd / "icons/icon-192.png").read_bytes()[:8], (pd / "icons/icon-512.png").read_bytes()[:8]), (b"\x89PNG\r\n\x1a\n", b"\x89PNG\r\n\x1a\n"))
        sw = (pd / "sw.js").read_text(encoding="utf-8")
        for tok in ("cijie-pwa-v1.88.0", "manifest.webmanifest", "icons/icon-512.png", "caches.match", "skipWaiting", "clients.claim"):
            self.assertIn(tok, sw)
        self.assertEqual(len(list((ROOT / "dist").glob("*.mp3"))) + len(list((ROOT / "dist").glob("*.wav"))) + len(list((ROOT / "dist").glob("*.m4a"))), 0)

    def test_e2e_and_audit_reports(self):
        e = _j("pwa_e2e_v188.json")
        self.assertTrue(e["all_passed"])
        self.assertEqual((e["passed"], e["total"], e["failed"]), (18, 18, 0))
        self.assertTrue(e["synthetic"])
        self.assertFalse(e["human_review"])
        self.assertIn("Chromium", e["browser"]["engine"])
        au = _j("learning_app_audit_v188.json")
        self.assertTrue(au["all_passed"])
        self.assertEqual(au["failed"], 0)
        self.assertEqual((au["passed"], au["total"]), (88, 88))
        self.assertEqual(au["summary"]["e2e"], "18/18")

    def test_guards_and_frozen(self):
        hs = _j("project_health_v188.json")
        self.assertTrue(hs["ok"])
        self.assertEqual(hs["failed"], 0)
        hg = _j("history_guard_v188.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(hg["passed"], hg["total"])
        dc = _j("doc_consistency_v188.json")
        self.assertTrue(dc["ok"])
        self.assertEqual(dc["failed"], 0)
        v187 = ROOT / "dist" / "cijie-learning-loop-v1.87.html"
        self.assertEqual((hashlib.sha256(v187.read_bytes()).hexdigest(), v187.stat().st_size), ("fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94", 3591254))
        self.assertEqual(_j("learning_app_audit_v187.json")["passed"], 110)

    def test_dist_data_v188_manifest_and_notice(self):
        dd = ROOT / "dist_data" / "cijie-1.93.0"
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((m["lexicon_version"], m["algorithm_version"]), ("1.93.0", "CGF-1.4"))
        self.assertEqual(m["counts"]["lexicon"], 15753)
        self.assertFalse(m["evidence_profile"]["human_reviewed"])
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((sp["version"], sp["totals"]["rows"], sp["totals"]["presets"], len(sp["files"])), ("1.93.0", 31100, 11, 22))
        self.assertEqual((ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))

    def test_ci_workflow(self):
        y = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("v189_learning_app_rebalance", y)
        self.assertIn("cijie-1.88.0-evidence-pack.zip", y)
        self.assertIn("scripts/rebuild_v189.py", y)
        self.assertIn("doc_consistency_v190.py", y)
        self.assertIn("tests.test_v89", y)
        self.assertIn("v186_frozen_artifacts", y)


if __name__ == "__main__":
    unittest.main()