"""v1.82.0 回归测试：六学段成长路径、离线听说读写应用、全库内容质量与人工复核队列、AI 规则预审对抗校准、真实试点空白台账、文档/历史守卫。"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class TestV182Engine(unittest.TestCase):
    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.96.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.96.0"'), ("CITATION.cff", "version: 1.96.0"),
                            (".zenodo.json", '"version": "1.96.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertTrue((ROOT / "src" / "cijie" / "templates" / "stage_paths_v182.html").exists())
        for name in ("STAGE_PACK_SCHEMA", "STAGE_APP_SCHEMA", "STAGE_PROGRESS_SCHEMA", "STAGE_PATHS", "PHONICS_SUPPORT",
                     "WRITING_PROGRESSION", "stage_path", "stage_paths", "placement_to_stage", "build_stage_plan",
                     "build_listening_lab", "summarize_stage_progress", "build_stage_pack_v182"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertEqual(cijie.STAGE_PACK_SCHEMA, "cijie-stage-pack-1.0")
        self.assertEqual(cijie.STAGE_APP_SCHEMA, "cijie-stage-paths-1.0")
        self.assertEqual(cijie.STAGE_PROGRESS_SCHEMA, "cijie-stage-progress-1.0")

    def test_six_stage_paths_cover_lexicon_without_overlap(self):
        paths = cijie.stage_paths()
        self.assertEqual([p["code"] for p in paths], ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"])
        self.assertEqual([p["name_zh"] for p in paths], ["小学低年级", "小学中年级", "小学高年级", "小初衔接", "初中", "高中"])
        bands = [b for p in paths for b in p["grade_bands"]]
        self.assertEqual(bands, ["G1", "G2", "G3", "G4", "G5", "G6", "G7"])
        self.assertEqual(len(set(bands)), 7)
        self.assertEqual([p["lexicon_words"] for p in paths], [400, 400, 1579, 1608, 6279, 5487])
        self.assertEqual(sum(p["lexicon_words"] for p in paths), 15753)
        for p in paths:
            self.assertEqual((p["weeks"], p["weekly_days"]), (12, 5))
            self.assertGreaterEqual(len(p["modules"]), 3)
            self.assertEqual(len(p["can_do"]), 4)
            self.assertTrue(p["exit_criteria"])
            self.assertTrue(p["sample_topics"])
            self.assertTrue(p["placement_rule"])
        self.assertEqual(cijie.stage_path("senior")["grade_bands"], ["G7"])
        with self.assertRaises(KeyError):
            cijie.stage_path("university")

    def test_placement_and_stage_plan_contract(self):
        self.assertEqual([cijie.placement_to_stage(x) for x in ("G1", "G2", "G3", "G4", "G5", "G6", "G7")],
                         ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "junior", "senior"])
        plan = cijie.build_stage_plan("primary_low")
        self.assertEqual(plan["schema"], "cijie-stage-plan-1.0")
        self.assertEqual(plan["version"], "1.96.0")
        self.assertEqual((plan["weeks"], plan["weekly_days"]), (12, 5))
        self.assertEqual(len(plan["weeks_detail"]), 12)
        self.assertEqual([w["week"] for w in plan["weeks_detail"]], list(range(1, 13)))
        for w in plan["weeks_detail"]:
            self.assertTrue(w["theme"] and w["phase"] and w["phase_focus"])
            self.assertTrue(w["daily_loop"] and w["output_task"])
            self.assertIsInstance(w["checkpoint"], bool)
            self.assertEqual(w["checkpoint"], w["week"] in (4, 8, 12))
        self.assertTrue(plan["synthetic"] and not plan["human_review"] and not plan["real_student_data"])
        self.assertTrue(plan["not_official_curriculum"])

    def test_listening_lab_phonics_writing_and_progress(self):
        lab = cijie.build_listening_lab()
        self.assertEqual(lab["schema"], "cijie-listening-lab-1.0")
        self.assertEqual(lab["item_count"], 300)
        self.assertEqual(len(lab["items"]), 300)
        self.assertEqual(lab["modes"], ["listen_word", "listen_sentence", "dictation"])
        self.assertEqual(lab["audio_policy"]["engine"], "device_speechSynthesis_only")
        self.assertEqual(lab["audio_policy"]["bundled_audio_files"], 0)
        self.assertTrue(lab["audio_policy"]["not_pronunciation_assessment"])
        first = lab["items"][0]
        for k in ("id", "word", "zh", "band", "sentence"):
            self.assertTrue(first[k])
        self.assertEqual(len(cijie.PHONICS_SUPPORT), 7)
        self.assertEqual(len(cijie.WRITING_PROGRESSION), 4)
        s0 = cijie.summarize_stage_progress({})
        self.assertEqual(s0["schema"], "cijie-stage-progress-1.0")
        self.assertEqual((s0["stage"], s0["total_attempts"], s0["accuracy_pct"]), ("primary_mid", 0, None))
        self.assertIn("10 次", s0["next_step"])
        st = {"stage": "primary_low", "modes": {"listen_word": {"attempts": 8, "correct": 8},
                                                 "listen_sentence": {"attempts": 4, "correct": 4},
                                                 "dictation": {"attempts": 3, "correct": 1}},
              "writing": {"checks_done": 2}}
        s1 = cijie.summarize_stage_progress(st)
        self.assertEqual((s1["stage"], s1["stage_name"], s1["total_attempts"], s1["total_correct"]), ("primary_low", "小学低年级", 15, 13))
        self.assertEqual(s1["accuracy_pct"], 86.7)
        self.assertEqual(s1["modes"]["dictation"]["accuracy_pct"], 33.3)
        self.assertEqual(s1["writing_checks"], 2)
        self.assertIn("听写正确率偏低", s1["next_step"])
        self.assertTrue(s1["not_standardized_assessment"] and s1["synthetic"] and not s1["human_review"] and not s1["real_student_data"])
        self.assertEqual(cijie.summarize_stage_progress({"stage": "bogus"})["stage"], "primary_mid")


class TestV182Artifacts(unittest.TestCase):
    def test_stage_pack_report_and_app_build_audit(self):
        sp = _json("reports/v1.18/stage_pack_v182.json")
        self.assertEqual((sp["schema"], sp["version"], sp["app_schema"]), ("cijie-stage-pack-1.0", "1.82.0", "cijie-stage-paths-1.0"))
        self.assertEqual((len(sp["stage_paths"]), len(sp["stage_plans"]), sp["source_cards"]), (6, 6, 300))
        self.assertTrue(sp["synthetic"] and not sp["human_review"] and not sp["real_student_data"])
        self.assertTrue(sp["not_official_curriculum"])
        build = _json("reports/v1.18/stage_app_build_v182.json")
        audit = _json("reports/v1.18/stage_app_audit_v182.json")
        self.assertEqual((build["version"], build["html_bytes"], build["stage_count"]), ("1.82.0", 314321, 6))
        self.assertEqual(build["lexicon_words_total"], 15753)
        self.assertEqual((build["listening_item_count"], len(build["listening_modes"]), build["phonics_support_count"], build["writing_levels"]),
                         (300, 3, 7, 4))
        self.assertEqual(build["bundled_audio_files"], 0)
        app = ROOT / "dist" / "cijie-stage-paths-v1.82.html"
        raw = app.read_bytes()
        self.assertEqual(len(raw), build["html_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), build["html_sha256"])
        self.assertTrue(audit["passed"] and audit["issues"] == [] and len(audit["checks"]) == 16)
        self.assertEqual(audit["html_sha256"], build["html_sha256"])
        txt = raw.decode("utf-8", errors="ignore")
        for bad in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, txt)
        for good in ("cijie_stage_paths_v182_state", "speechSynthesis", "primary_low", "senior", "dictation"):
            self.assertIn(good, txt)
        audio = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
        self.assertEqual(audio, [])

    def test_full_library_lint_and_review_queue(self):
        lint = _json("reports/v1.18/content_lint_v182.json")
        self.assertEqual(lint["version"], "1.82.0")
        self.assertTrue(lint["passed"])
        self.assertEqual((lint["blockers_count"], lint["warnings_count"]), (0, 5))
        self.assertTrue(lint["synthetic"] and not lint["human_review"])
        fl = lint["full_library"]
        self.assertEqual((fl["example_rows"], fl["passage_count"]), (23433, 91))
        self.assertEqual((fl["duplicate_example_groups"], fl["duplicate_zh_groups"], fl["phrases_inflection_unverified"]), (80, 89, 59))
        self.assertEqual(fl["sensitive_scan"]["total"], 126)
        self.assertEqual(fl["passages_issues"], [])
        lp = lint["launch_pack"]
        self.assertEqual((lp["cards"], lp["examples_checked"], lp["translations_checked"]), (300, 1670, 1670))
        q = _json("reports/v1.18/content_review_queue_v182.json")
        self.assertEqual((q["version"], q["queue_rows"], q["reviewed"], q["status"]), ("1.82.0", 375, 0, "awaiting_human_review"))
        self.assertEqual(q["by_category"], {"duplicate_example": 80, "duplicate_translation": 89, "sensitive_context": 126,
                                            "phrase_inflection_unverified": 59, "zh_ascii": 21})
        raw = (ROOT / q["csv_path"]).read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        with (ROOT / q["csv_path"]).open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 375)
        self.assertTrue(all(r["status"] == "pending_human_review" for r in rows))
        self.assertEqual(sum(1 for r in rows if r["category"] == "duplicate_example"), 80)

    def test_ai_rule_precheck_calibration_is_adversarial_and_honest(self):
        cal = _json("reports/v1.18/ai_review_calibration_v182.json")
        self.assertEqual(cal["version"], "1.82.0")
        self.assertTrue(cal["synthetic"] and not cal["human_review"] and not cal["real_teacher_data"])
        self.assertEqual((cal["sample_size"], cal["total_probes"]), (60, 420))
        self.assertEqual(cal["rule_detectable_recall"], 0.9933)
        self.assertEqual(cal["clean_false_positive_rate"], 0.0)
        self.assertEqual(cal["semantic_swap_miss_rate"], 1.0)
        pc = cal["per_condition"]
        self.assertEqual((pc["clean"]["false_positive_rate"], pc["semantic_swap"]["flagged"], pc["missing_target"]["flagged"]), (0.0, 0, 58))
        for name in ("placeholder", "en_cjk", "en_overlong", "zh_missing"):
            self.assertEqual((pc[name]["n"], pc[name]["flagged"], pc[name]["detection_rate"]), (60, 60, 1.0), name)
        self.assertIn("不是真人教师评分", cal["boundary"])

    def test_real_pilot_is_empty_and_not_fabricated(self):
        p = _json("reports/v1.18/pilot_status_v182.json")
        self.assertEqual((p["version"], p["status"], p["real_student_data"], p["rows"], p["template_rows"]), ("1.82.0", "awaiting_human_data", False, 0, 0))
        with (ROOT / p["template_path"]).open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(rows, [])
        self.assertFalse((ROOT / p["data_path"]).exists())

    def test_health_docs_guards_and_dist_data(self):
        h = _json("reports/v1.18/project_health_v182.json")
        self.assertEqual((h["version"], h["package_version"]), ("1.82.0", "1.82.0"))
        self.assertEqual((h["frozen_counts"]["lexicon"], h["frozen_counts"]["usage"], h["frozen_counts"]["senses"], h["frozen_counts"]["phrases"]),
                         (15753, 3145, 1921, 2614))
        st = h["stage_paths"]
        self.assertEqual((st["stage_count"], st["lexicon_words_total"], st["listening_items"], st["bundled_audio_files"], st["app_bytes"]),
                         (6, 15753, 300, 0, 314321))
        self.assertTrue(st["app_audit"]["passed"] and st["app_exists"])
        self.assertEqual((h["content_lint"]["blockers"], h["content_lint"]["warnings"]), (0, 5))
        self.assertEqual(h["content_review_queue"]["queue_rows"], 375)
        self.assertEqual((h["real_pilot"]["status"], h["real_pilot"]["rows"]), ("awaiting_human_data", 0))
        self.assertEqual((h["known_gaps"]["real_student_data"], h["known_gaps"]["real_teacher_ratings"], h["known_gaps"]["review_queue_pending"] if "review_queue_pending" in h["known_gaps"] else h["known_gaps"]["review_queue_rows_pending"]), (0, 0, 375))
        self.assertFalse(h["evidence_profile"]["calibrated"])
        for rel in ("docs/UPGRADE_NOTES_v1.82.md", "docs/STAGE_PATHS_v1.82.md", "docs/LISTENING_LAB_v1.82.md", "docs/CONTENT_QA_v1.82.md",
                    "docs/CONTENT_REVIEW_QUEUE_v1.82.md", "docs/AI_REVIEW_CALIBRATION_v1.82.md", "docs/PILOT_STATUS_v1.82.md",
                    "docs/REAL_PILOT_PROTOCOL_v1.82.md", "docs/AUTHORSHIP_AND_AI_PROVENANCE_v1.82.md", "docs/PROJECT_HEALTH_v1.82.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        dc = _json("reports/v1.18/doc_consistency_v182.json")
        self.assertTrue(dc["ok"] and dc["issues"] == [])
        self.assertEqual(len(dc["checks"]), 45)
        from scripts.doc_consistency_v182 import check as check182
        self.assertTrue(check182()["ok"])
        from scripts.doc_consistency_v181 import check as check181
        self.assertEqual(check181(), check182())
        hg = _json("reports/v1.18/history_guard_v182.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(len(hg["checks"]), 25)
        self.assertTrue((ROOT / "scripts" / "rebuild_v182.py").exists())
        dist = ROOT / "dist_data" / "cijie-1.96.0"
        m = _json("dist_data/cijie-1.96.0/manifest.json")
        self.assertEqual((m["lexicon_version"], m["algorithm_version"]), ("1.96.0", "CGF-1.4"))
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]), (15753, 15753, 3145, 4535))
        spm = _json("dist_data/cijie-1.96.0/stage_packs/manifest.json")
        self.assertEqual((spm["version"], spm["totals"]["presets"], spm["totals"]["rows"], spm["totals"]["with_sense"], spm["totals"]["with_phrase"], spm["totals"]["with_usage"]),
                         ("1.96.0", 11, 31100, 11082, 12794, 23128))
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.96.0", "dist_data/cijie-1.96.0", "学习端 v1.83 产物", "0 个随包音频",
                    "synthetic=true / human_review=false", "420 探针", "共 375 行", "314,321", "0 个随包音频"):
            self.assertIn(tok, nt)


if __name__ == "__main__":
    unittest.main()