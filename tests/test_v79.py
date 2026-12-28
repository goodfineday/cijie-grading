"""v1.79.0 回归测试：300 词双层补齐、拼写/中译英输出、5 级掌握度、错词加练、6 周 42 天衔接营与发布契约。"""
from __future__ import annotations
import csv, hashlib, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV179PackAndDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = cijie.build_launch_pack_v179()
        cls.cards = cls.pack["cards"]

    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.88.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.88.0"'), ("CITATION.cff", "version: 1.88.0"),
                            (".zenodo.json", '"version": "1.88.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertTrue((ROOT / "src" / "cijie" / "templates" / "learning_loop_v179.html").exists())
        for name in ("APP_STATE_SCHEMA", "CAMP_WEEKS", "CAMP_DAYS", "CAMP_DAILY_NEW", "CAMP_PLAN_SCHEMA",
                     "CAMP_SUMMARY_SCHEMA", "MASTERY_SCHEMA", "MASTERY_LABELS", "PRODUCTION_SCHEMA", "DEPTH_A_SCHEMA",
                     "build_launch_pack_v179", "build_launch_cards_v179", "pack_stats_v179", "build_depth_a_rows_v179",
                     "new_mastery_record", "mastery_level", "update_mastery", "select_extra_review",
                     "build_camp_plan", "build_camp_summary", "load_launch_supplement", "supplement_stats"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertEqual(cijie.CAMP_WEEKS, 6)
        self.assertEqual(cijie.CAMP_DAYS, 42)
        self.assertEqual(cijie.CAMP_DAILY_NEW, 8)
        self.assertEqual(cijie.MASTERY_LABELS, {0: "未接触", 1: "见过", 2: "能辨认", 3: "能拼写", 4: "已掌握"})

    def test_pack_300_depth_complete(self):
        p = self.pack
        self.assertEqual(p["version"], "1.88.0")
        self.assertEqual(p["schema"], "cijie-launch-pack-1.0")
        self.assertEqual(p["app_schema"], "cijie-learning-app-state-1.1")
        self.assertTrue(p["synthetic"])
        self.assertFalse(p["human_review"])
        self.assertFalse(p["calibrated"])
        self.assertFalse(p["real_student_data"])
        self.assertEqual(len(self.cards), 300)
        self.assertEqual(len({c["w"] for c in self.cards}), 300)
        st = cijie.pack_stats_v179(p)
        self.assertEqual(st["schema"], "cijie-depth-a-v179")
        self.assertEqual(st["card_count"], 300)
        self.assertEqual((st["diagnostic_count"], st["passage_count"]), (12, 6))
        self.assertEqual(st["by_pos"], {"noun": 140, "verb": 90, "adj": 70})
        self.assertEqual(st["by_band"], {"G1": 115, "G2": 80, "G3": 101, "G4": 4})
        self.assertEqual((st["with_sense"], st["with_phrase"], st["with_usage"]), (300, 300, 300))
        self.assertEqual((st["with_cloze_quiz"], st["depth_basic_complete"]), (300, 300))
        self.assertEqual((st["depth_both_complete"], st["depth_both_complete_pct"]), (300, 100.0))
        self.assertEqual((st["with_production_spell"], st["with_production_zh"]), (300, 300))
        self.assertEqual(st["with_both_depths_complete"], 300)
        sup = st["supplement"]
        self.assertEqual((sup["total"], sup["sense_entries"], sup["phrase_entries"]), (58, 28, 30))
        self.assertEqual(sup["origin"], "cijie_original_ai_assisted_v1.79")
        self.assertEqual(st["supplemented_cards"], 58)
        self.assertEqual(cijie.supplement_stats()["total"], 58)
        self.assertEqual(len(cijie.load_launch_supplement()), 58)

    def test_cards_have_output_items_and_original_boundary(self):
        for c in self.cards:
            for k in ("w", "ipa", "pos", "band", "zh", "ex", "ex_zh"):
                self.assertTrue(c.get(k), (c.get("w"), k))
            self.assertTrue(c.get("senses") and c.get("phrases"), c["w"])
            self.assertTrue(c["depth_complete"], c["w"])
            qs = c["quiz_spell"]
            self.assertEqual(qs["type"], "spell", c["w"])
            self.assertEqual(qs["answer"].lower(), c["w"].lower(), c["w"])
            self.assertEqual(qs["letter_count"], len(c["w"]), c["w"])
            self.assertTrue(qs["prompt"] and qs["hint"], c["w"])
            qz = c["quiz_zh"]
            self.assertEqual(qz["type"], "translate", c["w"])
            self.assertTrue(qz["self_check"], c["w"])
            for k in ("prompt", "zh", "answer", "target", "meaning_zh"):
                self.assertTrue(qz.get(k), (c["w"], k))
            self.assertEqual(qz["target"], c["w"], c["w"])
            self.assertIn(c["w"].lower(), qz["answer"].lower(), c["w"])
            self.assertTrue(c.get("supplement_layers") is not None, c["w"])
            self.assertTrue(c["content_review_status"] == "ai_simulated_pass_pending_human")
            self.assertFalse(c["content_human_reviewed"])

    def test_depth_rows(self):
        rows = cijie.build_depth_a_rows_v179(self.pack)
        self.assertEqual(len(rows), 300)
        self.assertEqual(sum(1 for r in rows if r["a_depth_complete"] is True), 300)
        disk = _tsv("reports/v1.18/depth_a_300_v179.tsv")
        self.assertEqual(len(disk), 300)
        self.assertEqual(sum(1 for r in disk if r["a_depth_complete"].lower() == "true"), 300)

    def test_mastery_five_levels(self):
        rec = cijie.new_mastery_record()
        self.assertEqual(cijie.mastery_level(rec), 0)
        self.assertEqual(rec["stage"], 0)
        for _ in range(5):
            rec = cijie.update_mastery(rec, correct=True, item_type="recognition")
        self.assertEqual((rec["attempts"], rec["correct"], rec["streak"], rec["stage"]), (5, 5, 5, 2))
        self.assertEqual(rec["next_due_days"], 3)
        self.assertEqual(cijie.mastery_level(rec), 2)
        prod = cijie.update_mastery(rec, correct=True, item_type="production", day=4)
        self.assertEqual((prod["stage"], prod["prod_attempts"], prod["prod_correct"]), (4, 1, 1))
        self.assertEqual(cijie.mastery_level(prod), 4)
        self.assertEqual(prod["next_due_days"], 14)
        self.assertEqual(prod["lastDay"], 4)
        wrong = cijie.update_mastery(rec, correct=False, item_type="recognition")
        self.assertEqual((wrong["stage"], wrong["lapses"], wrong["streak"]), (1, 1, 0))
        self.assertEqual(cijie.mastery_level(wrong), 1)
        self.assertEqual(wrong["next_due_days"], 1)

    def test_extra_review_selection(self):
        records = {
            "book": {"stage": 1, "lapses": 3},
            "man": {"stage": 1, "lapses": 3},
            "cat": {"stage": 1, "lapses": 1},
            "dog": {"stage": 4, "lapses": 4},
            "sun": {"stage": 2, "lapses": 0},
        }
        picked = cijie.select_extra_review(records, ["book", "sun"], limit=6)
        self.assertNotIn("book", picked)
        self.assertNotIn("sun", picked)
        self.assertNotIn("dog", picked)
        self.assertEqual(picked, ["man", "cat"])
        self.assertEqual(cijie.select_extra_review(records, [], limit=2), ["book", "man"])
        self.assertEqual(cijie.select_extra_review(records, [], limit=0), [])

    def test_camp_plan_42_days(self):
        plan = cijie.build_camp_plan(self.cards, weeks=6, daily_new=8, start_band="G1")
        self.assertEqual(plan["schema"], "cijie-camp-plan-1.0")
        self.assertEqual(plan["version"], "1.88.0")
        self.assertEqual((plan["days"], plan["weeks"], plan["daily_new"]), (42, 6, 8))
        self.assertEqual(plan["pool_total"], 300)
        self.assertEqual(plan["introduced_total"], 300)
        self.assertEqual(plan["review_events_total"], 1088)
        self.assertEqual(plan["checkpoint_days"], [7, 14, 21, 28, 35, 42])
        self.assertEqual([w["new_words"] for w in plan["weeks_info"]], [54, 54, 48, 48, 48, 48])
        self.assertEqual(len(plan["weeks_info"]), 6)
        self.assertEqual(len({w["theme"] for w in plan["weeks_info"]}), 6)
        self.assertTrue(all(w["can_do"] for w in plan["weeks_info"]))
        self.assertEqual(len(plan["schedule"]), 42)
        seen = []
        for row in plan["schedule"]:
            self.assertFalse(set(row["new"]) & set(row["review"]), row["day"])
            self.assertEqual(len(row["new"]), len(set(row["new"])))
            self.assertEqual(len(row["review"]), len(set(row["review"])))
            if row["day"] % 7 == 0:
                self.assertTrue(row["is_checkpoint"])
                self.assertEqual(row["new"], [])
                self.assertEqual(row["new_count"], 0)
                self.assertGreater(row["review_count"], 0)
            else:
                self.assertFalse(row["is_checkpoint"])
                self.assertGreaterEqual(row["new_count"], 8)
            seen.extend(row["new"])
        self.assertEqual(len(seen), 300)
        self.assertEqual(len(set(seen)), 300)
        with self.assertRaises(ValueError):
            cijie.build_camp_plan(self.cards, weeks=0)
        with self.assertRaises(ValueError):
            cijie.build_camp_plan(self.cards, daily_new=0)
        with self.assertRaises(ValueError):
            cijie.build_camp_plan(self.cards, start_band="G9")

    def test_camp_summary(self):
        hist = [
            {"day": 1, "word": "book", "correct": 1, "item_type": "recognition"},
            {"day": 1, "word": "book", "correct": 0, "item_type": "production"},
            {"day": 8, "word": "cat", "correct": 1, "item_type": "recognition"},
            {"day": 42, "word": "dog", "correct": 0, "item_type": "recognition"},
            {"word": "no_day", "correct": 1},
        ]
        s = cijie.build_camp_summary(hist, weeks=6)
        self.assertEqual(s["schema"], "cijie-camp-summary-1.0")
        self.assertEqual(len(s["weeks"]), 6)
        w1 = s["weeks"][0]
        self.assertEqual((w1["week"], w1["attempts"], w1["correct"], w1["accuracy_pct"], w1["active_days"]), (1, 2, 1, 50.0, 1))
        w2 = s["weeks"][1]
        self.assertEqual((w2["attempts"], w2["correct"], w2["accuracy_pct"]), (1, 1, 100.0))
        w6 = s["weeks"][5]
        self.assertEqual((w6["attempts"], w6["correct"], w6["accuracy_pct"]), (1, 0, 0.0))
        self.assertEqual((s["total_attempts"], s["total_correct"], s["accuracy_pct"]), (4, 2, 50.0))
        self.assertFalse(s["synthetic"])
        self.assertIn("不是标准化测评", s["note"])
        empty = cijie.build_camp_summary([], weeks=6)
        self.assertEqual((empty["total_attempts"], empty["accuracy_pct"]), (0, 0.0))

    def test_small_limit_supported(self):
        self.assertEqual(cijie.build_launch_cards_v179(limit=0), [])
        one = cijie.build_launch_cards_v179(limit=1)
        self.assertEqual(len(one), 1)
        self.assertIn("quiz_spell", one[0])
        self.assertIn("quiz_zh", one[0])


class TestV179Artifacts(unittest.TestCase):
    def test_offline_app_matches_build_and_audit(self):
        app = ROOT / "dist" / "cijie-learning-loop-v1.79.html"
        self.assertTrue(app.exists())
        data = app.read_bytes()
        build = _json("reports/v1.18/learning_loop_build_v179.json")
        audit = _json("reports/v1.18/learning_loop_audit_v179.json")
        self.assertEqual(build["version"], "1.79.0")
        self.assertEqual(build["html_bytes"], 681825)
        self.assertEqual(len(data), build["html_bytes"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), build["html_sha256"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), audit["html_sha256"])
        txt = data.decode("utf-8")
        self.assertNotIn("http://", txt)
        self.assertNotIn("https://", txt)
        self.assertNotIn("<script src", txt.lower())
        self.assertIn("localStorage", txt)
        self.assertIn("cijie_learning_loop_v179_state", txt)
        self.assertNotIn("__VERSION__", txt)
        self.assertNotIn("cijie_learning_loop_v178_state", txt)
        self.assertTrue(audit["passed"])
        self.assertEqual(audit["issues"], [])
        self.assertEqual(len(audit["checks"]), 25)
        self.assertTrue(all(c["ok"] for c in audit["checks"]))
        self.assertTrue(any(c["name"] == "javascript_syntax_node_check" and c["ok"] for c in audit["checks"]))
        for marker in ("启发式", "不是标准化", "不用于考试", "speechSynthesis", "synthetic", "spellInput", "zhInput"):
            self.assertIn(marker, txt)

    def test_smoke_report(self):
        smoke = _json("reports/v1.18/smoke_app_logic_v179.json")
        self.assertTrue(smoke["ok"])
        d = smoke["detail"]
        self.assertEqual(d["wrongWord"], "man")
        self.assertEqual(d["extras"], ["man"])
        self.assertEqual(d["day1History"], 37)
        self.assertEqual(d["plan"], {"days": 42, "weeks": 6})

    def test_content_quality_report(self):
        q = _json("reports/v1.18/content_quality_v179.json")
        self.assertEqual(q["version"], "1.79.0")
        self.assertTrue(q["passed"])
        self.assertEqual(q["blockers_count"], 0)
        self.assertEqual(q["blockers"], [])
        self.assertEqual(q["examples_checked"], 1670)
        self.assertEqual(q["translations_checked"], 1670)
        self.assertEqual(q["layer_counts"], {"core": 300, "senses": 481, "phrases": 507, "usage": 382,
                                             "quiz_m": 300, "quiz_c": 300, "quiz_spell": 300, "quiz_zh": 300})
        self.assertEqual(len(q["reuse_same_word_groups"]), 8)
        self.assertTrue((ROOT / "docs" / "CONTENT_QA_v1.79.md").exists())

    def test_real_pilot_kit_is_blank(self):
        pilot = _json("reports/v1.18/real_pilot_kit_v179.json")
        self.assertEqual(pilot["version"], "1.79.0")
        self.assertEqual(pilot["kind"], "real_pilot_kit_blank")
        self.assertEqual(pilot["status"], "awaiting_human_data")
        self.assertIs(pilot["real_human_data"], False)
        self.assertTrue(pilot["synthetic"])
        self.assertFalse(pilot["human_review"])
        self.assertEqual((pilot["form_a_items"], pilot["form_b_items"]), (20, 20))
        self.assertEqual(pilot["form_word_overlap"], [])
        self.assertTrue((ROOT / "docs" / "REAL_PILOT_KIT_v1.79.md").exists())
        self.assertTrue((ROOT / "dist" / "cijie-v1.79-real-pilot-kit.html").exists())

    def test_synthetic_walkthrough_is_not_learning_evidence(self):
        walk = _json("reports/v1.18/ai_simulated_walkthrough_v179.json")
        self.assertEqual(walk["version"], "1.79.0")
        self.assertTrue(walk["synthetic"])
        self.assertFalse(walk["human_review"])
        self.assertFalse(walk["real_student_data"])
        self.assertFalse(walk["calibrated"])
        self.assertEqual(walk["profiles"], 12)
        self.assertEqual(walk["start_band_distribution"], {"G1": 1, "G2": 6, "G3": 5})
        self.assertEqual(walk["total_simulated_interactions"], 13328)
        self.assertEqual(walk["total_recognition_interactions"], 12041)
        self.assertEqual(walk["total_production_interactions"], 1287)
        self.assertEqual(walk["total_extra_review_items"], 2810)
        self.assertEqual(walk["aggregate_simulated_recognition_accuracy_pct"], 63.1)
        self.assertEqual(walk["aggregate_simulated_production_accuracy_pct"], 48.3)
        self.assertEqual(walk["empty_plan_days_total"], 0)
        self.assertEqual(walk["kind"], "ai_simulated_software_walkthrough_NOT_LEARNING_EFFICACY")
        self.assertEqual(walk["mastery_schema"], "cijie-mastery-2.0")
        self.assertEqual(walk["camp_summary_schema"], "cijie-camp-summary-1.0")
        self.assertEqual(len(walk["profiles_detail"]), 12)
        md = (ROOT / "docs" / "AI_SIMULATED_WALKTHROUGH_v1.79.md").read_text(encoding="utf-8")
        self.assertIn("软件流程压力测试", md)
        self.assertIn("13,328", md)

    def test_six_week_camp_kit(self):
        ck = _json("reports/v1.18/camp_kit_v179.json")
        self.assertEqual(ck["version"], "1.79.0")
        self.assertEqual((ck["weeks"], ck["days"], ck["study_days"]), (6, 42, 36))
        self.assertEqual(ck["kind"], "six_week_camp_printable_kit")
        self.assertFalse(ck["real_student_data"])
        md = (ROOT / "docs" / "SIX_WEEK_CAMP_v1.79.md").read_text(encoding="utf-8")
        self.assertEqual(len(md.encode("utf-8")), ck["markdown_bytes"])
        for tok in ("第 1 周", "第 6 周", "复盘", "家长", "教师", "300"):
            self.assertIn(tok, md)
        html = (ROOT / "dist" / "cijie-v1.79-six-week-camp.html").read_bytes()
        self.assertEqual(len(html), ck["html_bytes"])
        self.assertEqual(hashlib.sha256(html).hexdigest(), ck["html_sha256"])
        self.assertNotIn(b"http://", html)
        self.assertNotIn(b"https://", html)

    def test_audio_script_only_no_bundled_audio(self):
        rows = _tsv("reports/v1.18/audio_recording_script_v179.tsv")
        self.assertEqual(len(rows), 300)
        self.assertTrue(all(r["rights_status"] == "pending_original_recording_or_buyout_tts_license" for r in rows))
        audio = [p for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
        self.assertEqual(audio, [])

    def test_health_docs_and_guards(self):
        h = _json("reports/v1.18/project_health_v179.json")
        self.assertEqual(h["version"], "1.79.0")
        self.assertEqual(h["package_version"], "1.79.0")
        self.assertEqual(h["frozen_counts"]["lexicon"], 15753)
        self.assertEqual(h["frozen_counts"]["usage"], 3145)
        ll = h["learning_loop"]
        self.assertEqual(ll["stats"]["depth_both_complete"], 300)
        self.assertEqual(ll["app_bytes"], 681825)
        self.assertEqual((ll["depth_rows"], ll["depth_a_rows_true"], ll["depth_a_rows_with_production"]), (300, 300, 300))
        self.assertTrue(ll["app_smoke"]["ok"])
        self.assertTrue(ll["app_audit"]["passed"])
        self.assertEqual(h["known_gaps"]["same_word_cross_layer_example_reuse_groups"], 8)
        self.assertEqual(h["known_gaps"]["original_audio_files"], 0)
        self.assertEqual(h["known_gaps"]["real_student_data"], 0)
        self.assertFalse(h["evidence_profile"]["human_reviewed"])
        self.assertFalse(h["evidence_profile"]["calibrated"])
        self.assertFalse(h["evidence_profile"]["calibration_gate_eligible"])
        from scripts.doc_consistency_v179 import check
        out = check()
        self.assertTrue(out["ok"], out["issues"])
        self.assertGreaterEqual(len(out["checks"]), 30)
        hg = _json("reports/v1.18/history_guard_v179.json")
        self.assertTrue(hg["ok"])
        self.assertTrue((ROOT / "docs" / "PROJECT_HEALTH_v1.79.md").exists())
        self.assertTrue((ROOT / "scripts" / "rebuild_v179.py").exists())

    def test_dist_data_and_notice_sync(self):
        dist = ROOT / "dist_data" / "cijie-1.88.0"
        m = _json("dist_data/cijie-1.88.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.88.0")
        self.assertEqual(m["algorithm_version"], "CGF-1.4")
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]),
                         (15753, 15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(m["evidence_profile"]["calibrated"])
        st = _json("dist_data/cijie-1.88.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.88.0")
        self.assertEqual((st["totals"]["presets"], st["totals"]["rows"]), (11, 31100))
        self.assertEqual((st["totals"]["with_sense"], st["totals"]["with_phrase"], st["totals"]["with_usage"]), (11082, 12794, 23128))
        self.assertFalse(st["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("v1.88.0", "dist_data/cijie-1.88.0", "学习端 v1.83 产物", "0 个随包音频", "synthetic=true / human_review=false"):
            self.assertIn(tok, nt)
        self.assertTrue((ROOT / "dist_data" / "cijie-1.88.0" / "manifest.json").exists())

    def test_docs_exist_and_state_limits(self):
        for rel in ("docs/UPGRADE_NOTES_v1.79.md", "docs/LEARNING_LOOP_v1.79.md", "docs/DEPTH_A_300_v1.79.md",
                    "docs/EVIDENCE_STATUS_v1.79.md", "docs/REAL_PILOT_KIT_v1.79.md", "docs/AI_SIMULATED_WALKTHROUGH_v1.79.md",
                    "docs/PROJECT_HEALTH_v1.79.md", "docs/CONTENT_QA_v1.79.md", "docs/SIX_WEEK_CAMP_v1.79.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        up = (ROOT / "docs" / "UPGRADE_NOTES_v1.79.md").read_text(encoding="utf-8")
        for tok in ("v1.79.0", "真实学生数据", "不是官方课标", "绝对零法律风险", "synthetic=true"):
            self.assertIn(tok, up)


if __name__ == "__main__":
    unittest.main()