"""v1.78.0 回归测试：学习闭环、300 词样板、离线应用、空白真人试点、合成走查与发布契约。"""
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


class TestV178Loop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = cijie.build_launch_pack()
        cls.cards = cls.pack["cards"]

    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.80.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.80.0"'), ("CITATION.cff", "version: 1.80.0"),
                            (".zenodo.json", '"version": "1.80.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertIn('templates/*.html', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "src" / "cijie" / "templates" / "learning_loop_v178.html").exists())
        for name in ("LEARNING_LOOP_SCHEMA", "LAUNCH_PACK_SCHEMA", "LAUNCH_PLAN_SCHEMA", "DIAGNOSTIC_SCHEMA",
                     "PLAN_REVIEW_OFFSETS", "select_launch_words", "build_launch_cards", "build_diagnostic_items",
                     "score_diagnostic", "build_launch_plan", "build_launch_pack", "pack_stats", "build_depth_a_rows",
                     "select_reading_passages", "render_pilot_form_items", "markdown_pilot_form", "build_learner_summary"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertEqual(cijie.PLAN_REVIEW_OFFSETS, (1, 3, 7, 14))

    def test_launch_pack_300_depth_sample(self):
        self.assertEqual(self.pack["schema"], "cijie-launch-pack-1.0")
        self.assertEqual(self.pack["version"], "1.80.0")
        self.assertEqual(self.pack["app_schema"], "cijie-learning-app-state-1.0")
        self.assertTrue(self.pack["synthetic"])
        self.assertFalse(self.pack["human_review"])
        self.assertFalse(self.pack["calibrated"])
        self.assertFalse(self.pack["real_student_data"])
        self.assertEqual(len(self.cards), 300)
        self.assertEqual(len({c["w"] for c in self.cards}), 300)
        st = cijie.pack_stats(self.pack)
        self.assertEqual(st["card_count"], 300)
        self.assertEqual(st["diagnostic_count"], 12)
        self.assertEqual(st["passage_count"], 6)
        self.assertEqual(st["by_pos"], {"noun": 140, "verb": 90, "adj": 70})
        self.assertEqual(st["by_band"], {"G1": 115, "G2": 80, "G3": 101, "G4": 4})
        self.assertEqual((st["with_sense"], st["with_phrase"], st["with_usage"]), (272, 270, 300))
        self.assertEqual((st["with_cloze_quiz"], st["depth_basic_complete"], st["depth_both_complete"]), (300, 300, 242))
        self.assertEqual(st["depth_basic_complete_pct"], 100.0)
        self.assertEqual(st["depth_both_complete_pct"], 80.67)

    def test_cards_content_and_quizzes(self):
        banned = {"thought", "found", "lay", "felt", "used", "left", "means", "learned", "sir", "lord", "king", "wife", "queen"}
        self.assertFalse(banned & {c["w"] for c in self.cards})
        for c in self.cards:
            for k in ("w", "ipa", "pos", "band", "zh", "ex", "ex_zh"):
                self.assertTrue(c.get(k), (c.get("w"), k))
            self.assertIn(c["w"].lower(), c["ex"].lower(), c["w"])
            self.assertTrue(c.get("usage") and c.get("senses") or c.get("phrases"), c["w"])
            self.assertEqual(bool(c.get("senses") or c.get("phrases")), c["depth_complete"], c["w"])
            self.assertTrue(c["content_review_status"] == "ai_simulated_pass_pending_human")
            self.assertFalse(c["content_human_reviewed"])
            for qkey in ("quiz_m", "quiz_c"):
                q = c[qkey]
                self.assertEqual(len(q["opts"]), 4, c["w"])
                self.assertEqual(len(set(q["opts"])), 4, c["w"])
                self.assertIn(q["a"], (0, 1, 2, 3))
                self.assertTrue(q.get("q") or q.get("prompt"), c["w"])
                if qkey == "quiz_c":
                    self.assertIn("______", q["prompt"], c["w"])
                    self.assertEqual(q["sentence"], c["ex"], c["w"])
        self.assertEqual(sum(1 for c in self.cards if c["depth_complete"]), 300)
        self.assertEqual(sum(1 for c in self.cards if c["senses"] and c["phrases"]), 242)
        self.assertEqual(sum(1 for c in self.cards if not c["senses"] and not c["phrases"]), 0)

    def test_depth_rows(self):
        rows = cijie.build_depth_a_rows(self.pack)
        self.assertEqual(len(rows), 300)
        self.assertEqual(sum(1 for r in rows if r["a_depth_complete"] is True), 242)
        self.assertEqual(sum(1 for r in rows if int(r["sense_n"]) > 0), 272)
        self.assertEqual(sum(1 for r in rows if int(r["phrase_n"]) > 0), 270)
        disk = _tsv("reports/v1.18/depth_a_300_v178.tsv")
        self.assertEqual(len(disk), 300)
        self.assertEqual(sum(1 for r in disk if r["a_depth_complete"].lower() == "true"), 242)
        with_sense = {r["word"] for r in disk if int(r["sense_n"]) > 0}
        with_phrase = {r["word"] for r in disk if int(r["phrase_n"]) > 0}
        self.assertEqual(len(with_sense & with_phrase), 242)
        self.assertEqual(len(with_sense | with_phrase), 300)

    def test_diagnostic_items_and_scoring(self):
        items = cijie.build_diagnostic_items(self.cards)
        self.assertEqual(len(items), 12)
        bands = {}
        types = {"meaning": 0, "cloze": 0}
        for it in items:
            bands[it["band"]] = bands.get(it["band"], 0) + 1
            types[it["type"]] += 1
            self.assertEqual(len(it["options"]), 4)
            self.assertEqual(len(set(it["options"])), 4)
            self.assertIn(it["answerIndex"], (0, 1, 2, 3))
            self.assertEqual(it["answerText"], it["options"][it["answerIndex"]])
            self.assertFalse(it["prompt"].startswith("（"))
        self.assertEqual(bands, {"G2": 4, "G3": 4, "G4": 4})
        self.assertEqual(types, {"meaning": 6, "cloze": 6})
        right = [it["answerIndex"] for it in items]
        wrong = [(it["answerIndex"] + 1) % 4 for it in items]
        r0 = cijie.score_diagnostic([None] * 12, items)
        self.assertEqual((r0["score"], r0["level_key"], r0["start_band"]), (0, "foundation", "G1"))
        r5 = cijie.score_diagnostic(right[:5], items)
        self.assertEqual(round(r5["percent"], 1), 41.7)
        self.assertEqual((r5["level_key"], r5["start_band"]), ("bridge", "G2"))
        r8 = cijie.score_diagnostic(right[:8], items)
        self.assertEqual((r8["level_key"], r8["start_band"]), ("bridge", "G2"))
        r9 = cijie.score_diagnostic(right[:9], items)
        self.assertEqual((r9["level_key"], r9["start_band"]), ("accelerate", "G3"))
        rmax = cijie.score_diagnostic(right, items)
        self.assertEqual((rmax["score"], rmax["percent"], rmax["level_key"], rmax["start_band"]), (12, 100.0, "accelerate", "G3"))
        rw = cijie.score_diagnostic(wrong, items)
        self.assertEqual(rw["score"], 0)
        self.assertTrue(rw["synthetic"])
        self.assertFalse(rw["human_review"])
        self.assertIn("不是标准化", rw["disclaimer"])
        self.assertEqual(sum(v["total"] for v in rw["by_band"].values()), 12)

    def test_plan_is_transparent_and_bounded(self):
        plan = cijie.build_launch_plan(self.cards, start_band="G1")
        self.assertEqual(plan["schema"], "cijie-launch-plan-1.0")
        self.assertEqual(plan["version"], "1.80.0")
        self.assertEqual((plan["days"], plan["daily_new"], plan["review_offsets"]), (28, 8, [1, 3, 7, 14]))
        self.assertEqual(len(plan["schedule"]), 28)
        self.assertEqual(plan["pool_total"], 224)
        self.assertEqual(plan["introduced_total"], 224)
        self.assertEqual(sum(x["new_count"] for x in plan["schedule"]), 224)
        self.assertTrue(all(x["new_count"] <= 8 for x in plan["schedule"]))
        day1_new = plan["schedule"][0]["new"]
        self.assertEqual(len(day1_new), 8)
        for due_day, offset in ((2, 1), (4, 3), (8, 7), (15, 14)):
            self.assertTrue(set(day1_new).issubset(set(plan["schedule"][due_day - 1]["review"])), offset)
        # 新词与同日复习不重叠；同一天不重复
        for row in plan["schedule"]:
            self.assertFalse(set(row["new"]) & set(row["review"]), row["day"])
            self.assertEqual(len(row["new"]), len(set(row["new"])))
            self.assertEqual(len(row["review"]), len(set(row["review"])))
        g2 = cijie.build_launch_plan(self.cards, start_band="G2")
        self.assertLess(g2["pool_total"], 224)
        self.assertTrue(all(c for c in g2["schedule"][0]["new"]))
        with self.assertRaises(ValueError):
            cijie.build_launch_plan(self.cards, start_band="G9")
        with self.assertRaises(ValueError):
            cijie.build_launch_plan(self.cards, days=0)
        with self.assertRaises(ValueError):
            cijie.build_launch_plan(self.cards, daily_new=0)
        # 小计划：间隔落在窗口外时不产生复习
        tiny = cijie.build_launch_plan(self.cards, days=2, daily_new=2)
        self.assertEqual(len(tiny["schedule"]), 2)
        self.assertEqual(tiny["schedule"][1]["review"], [tiny["schedule"][0]["new"][0], tiny["schedule"][0]["new"][1]])

    def test_reading_passages_are_decodable(self):
        passages = self.pack["passages"]
        self.assertEqual(len(passages), 6)
        self.assertEqual({p["band"] for p in passages}, {"G3", "G4"})
        self.assertEqual(len({p["id"] for p in passages}), 6)
        for p in passages:
            self.assertGreaterEqual(p["own_band_coverage_pct"], 95.0, p["id"])
            self.assertTrue(p["decodable_95"], p["id"])
            self.assertTrue(p["text"] and p["zh"] and p["questions"], p["id"])
        expected = {"g3_kite_afternoon", "g3_bean_tent", "g3_balcony_bird", "g4_corner_mirror", "g4_quiet_hour", "g4_weather_warning"}
        self.assertEqual({p["id"] for p in passages}, expected)

    def test_weekly_summary(self):
        hist = [
            {"date": "2026-12-01", "word": "book", "correct": 1},
            {"date": "2026-12-01", "word": "water", "correct": 0},
            {"date": "2026-12-02", "word": "water", "correct": 0},
            {"date": "2026-12-02", "word": "apple", "correct": 1},
            {"date": "2026-12-03", "word": "book", "correct": 1},
        ]
        s = cijie.build_learner_summary(hist)
        self.assertEqual(s["schema"], "cijie-weekly-report-1.0")
        self.assertEqual((s["attempts"], s["correct"], s["accuracy_pct"], s["active_days"]), (5, 3, 60.0, 3))
        self.assertEqual(s["weak_words"][0]["word"], "water")
        self.assertEqual((s["weak_words"][0]["wrong"], s["weak_words"][0]["accuracy"]), (2, 0.0))
        self.assertEqual(s["by_day"]["2026-12-01"], {"attempts": 2, "correct": 1})
        empty = cijie.build_learner_summary([])
        self.assertEqual((empty["attempts"], empty["accuracy_pct"], empty["weak_words"]), (0, 0.0, []))

    def test_pilot_forms(self):
        a = cijie.render_pilot_form_items(self.cards, count=20, seed=7801)
        b = cijie.render_pilot_form_items(self.cards, count=20, seed=7802, exclude_words=[x["word"] for x in a])
        self.assertEqual((len(a), len(b)), (20, 20))
        self.assertFalse({x["word"] for x in a} & {x["word"] for x in b})
        md = cijie.markdown_pilot_form(a, "表 A", answer_key=True)
        self.assertIn("参考答案", md)
        self.assertIn("匿名编号", md)

    def test_small_limit_build_is_supported(self):
        self.assertEqual(cijie.select_launch_words(limit=0), [])
        one = cijie.build_launch_cards(limit=1)
        self.assertEqual(len(one), 1)
        self.assertEqual(len(set(one[0]["quiz_m"]["opts"])), 4)
        self.assertEqual(len(set(one[0]["quiz_c"]["opts"])), 4)


class TestV178Artifacts(unittest.TestCase):
    def test_offline_app_matches_build_and_audit(self):
        app = ROOT / "dist" / "cijie-learning-loop-v1.78.html"
        self.assertTrue(app.exists())
        data = app.read_bytes()
        build = _json("reports/v1.18/learning_loop_build_v178.json")
        audit = _json("reports/v1.18/learning_loop_audit_v178.json")
        self.assertEqual(len(data), build["html_bytes"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), build["html_sha256"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), audit["html_sha256"])
        txt = data.decode("utf-8")
        self.assertNotIn("http://", txt)
        self.assertNotIn("https://", txt)
        self.assertNotIn("<script src", txt.lower())
        self.assertNotIn("localStorage", "")  # guard line to keep assertion below explicit
        self.assertIn("localStorage", txt)
        self.assertTrue(audit["passed"])
        self.assertEqual(audit["issues"], [])
        self.assertEqual(len(audit["checks"]), 17)
        self.assertTrue(all(c["ok"] for c in audit["checks"]))
        self.assertTrue(any(c["name"] == "javascript_syntax_node_check" and c["ok"] for c in audit["checks"]))
        for marker in ("启发式", "不是标准化", "不用于考试", "speechSynthesis", "synthetic"):
            self.assertIn(marker, txt)

    def test_real_pilot_kit_is_blank(self):
        pilot = _json("reports/v1.18/real_pilot_kit_v178.json")
        self.assertEqual(pilot["kind"], "real_pilot_kit_blank")
        self.assertEqual(pilot["status"], "awaiting_human_data")
        self.assertIs(pilot["real_human_data"], False)
        self.assertTrue(pilot["synthetic"])
        self.assertFalse(pilot["human_review"])
        self.assertEqual((pilot["form_a_items"], pilot["form_b_items"]), (20, 20))
        self.assertEqual(pilot["form_word_overlap"], [])
        md = (ROOT / "docs" / "REAL_PILOT_KIT_v1.78.md").read_text(encoding="utf-8")
        for tok in ("awaiting_human_data", "前测", "后测", "知情同意", "观察记录", "参考答案"):
            self.assertIn(tok, md)
        self.assertTrue((ROOT / "dist" / "cijie-v1.78-real-pilot-kit.html").exists())

    def test_synthetic_walkthrough_is_not_learning_evidence(self):
        walk = _json("reports/v1.18/ai_simulated_walkthrough_v178.json")
        self.assertEqual(walk["version"], "1.78.0")
        self.assertTrue(walk["synthetic"])
        self.assertFalse(walk["human_review"])
        self.assertFalse(walk["real_student_data"])
        self.assertFalse(walk["calibrated"])
        self.assertEqual(walk["profiles"], 12)
        self.assertEqual(walk["start_band_distribution"], {"G1": 1, "G2": 7, "G3": 4})
        self.assertEqual(walk["total_simulated_interactions"], 8865)
        self.assertEqual(walk["empty_plan_days_total"], 0)
        self.assertEqual(walk["aggregate_simulated_accuracy_pct"], 63.0)
        self.assertEqual(walk["kind"], "ai_simulated_software_walkthrough_NOT_LEARNING_EFFICACY")
        self.assertEqual(len(walk["profiles_detail"]), 12)
        self.assertIn("不是学习效果证据", walk["disclaimer"])
        md = (ROOT / "docs" / "AI_SIMULATED_WALKTHROUGH_v1.78.md").read_text(encoding="utf-8")
        self.assertIn("软件流程压力测试", md)
        self.assertIn("不能", md)

    def test_audio_script_only_no_bundled_audio(self):
        rows = _tsv("reports/v1.18/audio_recording_script_v178.tsv")
        self.assertEqual(len(rows), 300)
        self.assertTrue(all(r["rights_status"] == "pending_original_recording_or_buyout_tts_license" for r in rows))
        audio = [p for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
        self.assertEqual(audio, [])
        self.assertEqual(cijie.pack_stats(cijie.build_launch_pack())["with_usage"], 300)

    def test_health_docs_and_history_guard(self):
        h = _json("reports/v1.18/project_health_v178.json")
        self.assertEqual(h["version"], "1.78.0")
        self.assertEqual(h["package_version"], "1.78.0")
        self.assertEqual(h["frozen_counts"]["lexicon"], 15753)
        self.assertEqual(h["frozen_counts"]["usage"], 3145)
        self.assertEqual(h["learning_loop"]["stats"]["depth_both_complete"], 242)
        self.assertEqual(h["learning_loop"]["app_bytes"], 496809)
        self.assertFalse(h["evidence_profile"]["human_reviewed"])
        self.assertFalse(h["evidence_profile"]["calibrated"])
        self.assertFalse(h["evidence_profile"]["calibration_gate_eligible"])
        from scripts.doc_consistency_v178 import check
        out = check()
        self.assertTrue(out["ok"], out["issues"])
        self.assertGreaterEqual(len(out["checks"]), 30)
        hg = _json("reports/v1.18/history_guard_v178.json")
        self.assertTrue(hg["ok"])
        for name in ("MODEL_CARD.md", "DATA_CARD.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0]
            for tok in ("4,419", "1,873", "2,546", "3,115", "23,378"):
                self.assertIn(tok, block, (name, tok))
            for tok in ("4,535", "3,145", "23,524"):
                self.assertNotIn(tok, block, (name, tok))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(sum(1 for ln in readme.splitlines() if ln.startswith("> **v1.") and "当前版本" in ln), 1)
        self.assertIn("> **v1.80 当前版本", readme)

    def test_dist_data_and_notice_sync(self):
        dist = ROOT / "dist_data" / "cijie-1.80.0"
        m = _json("dist_data/cijie-1.80.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.80.0")
        self.assertEqual(m["algorithm_version"], "CGF-1.4")
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]),
                         (15753, 15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(m["evidence_profile"]["calibrated"])
        st = _json("dist_data/cijie-1.80.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.80.0")
        self.assertEqual((st["totals"]["presets"], st["totals"]["rows"]), (11, 31100))
        self.assertEqual((st["totals"]["with_sense"], st["totals"]["with_phrase"], st["totals"]["with_usage"]), (11082, 12794, 23128))
        self.assertFalse(st["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("v1.80.0", "dist_data/cijie-1.80.0", "学习端 v1.80 产物", "0 个随包音频", "synthetic=true / human_review=false"):
            self.assertIn(tok, nt)
        self.assertTrue((ROOT / "dist_data" / "cijie-1.80.0" / "manifest.json").exists())

    def test_docs_exist_and_state_limits(self):
        for rel in ("docs/UPGRADE_NOTES_v1.78.md", "docs/LEARNING_LOOP_v1.78.md", "docs/DEPTH_A_300_v1.78.md",
                    "docs/EVIDENCE_STATUS_v1.78.md", "docs/REAL_PILOT_KIT_v1.78.md", "docs/AI_SIMULATED_WALKTHROUGH_v1.78.md",
                    "docs/PROJECT_HEALTH_v1.78.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        up = (ROOT / "docs" / "UPGRADE_NOTES_v1.78.md").read_text(encoding="utf-8")
        for tok in ("真实学生数据 0 条", "真人教师评分 0 条", "31 篇", "58 条单层缺口", "0 个音频", "不是官方课标", "绝对零法律风险"):
            self.assertIn(tok, up)


if __name__ == "__main__":
    unittest.main()