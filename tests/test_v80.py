"""v1.80.0 回归测试：输出反馈诊断、中译英预检、错词本、状态 1.2 迁移、内容 lint 2.0、试点伦理/教师工具包与发布契约。"""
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


class TestV180FeedbackEngine(unittest.TestCase):
    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.86.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.86.0"'), ("CITATION.cff", "version: 1.86.0"),
                            (".zenodo.json", '"version": "1.86.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertTrue((ROOT / "src" / "cijie" / "templates" / "learning_loop_v180.html").exists())
        for name in ("APP_STATE_SCHEMA_V180", "FEEDBACK_SCHEMA", "SPELLING_DIAGNOSIS_SCHEMA", "MISTAKE_BOOK_SCHEMA",
                     "USABILITY_SURVEY_SCHEMA", "ERROR_TYPE_LABELS", "ERROR_ADVICE", "USABILITY_ITEMS", "USABILITY_SCALE",
                     "target_word_forms", "normalize_answer", "check_translation_answer", "diagnose_spelling",
                     "spelling_error_stats", "build_launch_pack_v180", "pack_stats_v180", "build_mistake_book",
                     "render_mistake_book_markdown", "summarize_usability"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertEqual(cijie.APP_STATE_SCHEMA_V180, "cijie-learning-app-state-1.2")
        self.assertEqual(cijie.FEEDBACK_SCHEMA, "cijie-output-feedback-1.0")
        self.assertEqual(cijie.SPELLING_DIAGNOSIS_SCHEMA, "cijie-spelling-diagnosis-1.0")
        self.assertEqual(cijie.MISTAKE_BOOK_SCHEMA, "cijie-mistake-book-1.0")
        self.assertEqual(cijie.USABILITY_SURVEY_SCHEMA, "cijie-usability-survey-1.0")
        # v1.79 顶层语义保留
        self.assertEqual(cijie.APP_STATE_SCHEMA, "cijie-learning-app-state-1.1")
        self.assertEqual(len(cijie.ERROR_TYPE_LABELS), 8)
        self.assertEqual(len(cijie.USABILITY_ITEMS), 6)

    def test_pack_180_contract_preserves_300_and_58(self):
        p = cijie.build_launch_pack_v180()
        self.assertEqual(p["version"], "1.86.0")
        self.assertEqual(p["schema"], "cijie-launch-pack-1.0")
        self.assertEqual(p["app_schema"], "cijie-learning-app-state-1.2")
        self.assertEqual(p["legacy_app_schemas"], ["cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"])
        self.assertEqual(p["feedback_policy"]["schema"], "cijie-output-feedback-1.0")
        self.assertEqual(len(p["cards"]), 300)
        self.assertEqual(len({c["w"] for c in p["cards"]}), 300)
        st = cijie.pack_stats_v180(p)
        self.assertEqual(st["version"], "1.86.0")
        self.assertEqual(st["by_pos"], {"noun": 140, "verb": 90, "adj": 70})
        self.assertEqual(st["by_band"], {"G1": 115, "G2": 80, "G3": 101, "G4": 4})
        self.assertEqual((st["depth_both_complete"], st["with_production_spell"], st["with_production_zh"]), (300, 300, 300))
        self.assertEqual((st["supplemented_cards"], st["supplement"]["total"], st["supplement"]["sense_entries"], st["supplement"]["phrase_entries"]),
                         (58, 58, 28, 30))
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["calibrated"] and not p["real_student_data"])
        self.assertEqual(len(cijie.build_launch_pack_v180(limit=1)["cards"]), 1)
        self.assertEqual(len(cijie.build_launch_pack_v180(limit=3)["cards"]), 3)

    def test_target_word_forms_and_normalize(self):
        forms = cijie.target_word_forms("go")
        for f in ("go", "goes", "went", "gone", "going"):
            self.assertIn(f, forms)
        self.assertIn("children", cijie.target_word_forms("child"))
        self.assertIn("cities", cijie.target_word_forms("city"))
        self.assertIn("bigger", cijie.target_word_forms("big"))
        self.assertIn("making", cijie.target_word_forms("make"))
        self.assertEqual(cijie.normalize_answer(" It’s  OK! "), "it is ok")

    def test_translation_precheck_six_verdicts(self):
        man = next(c for c in cijie.build_launch_pack_v180()["cards"] if c["w"] == "man")
        qz = man["quiz_zh"]
        cases = {
            "exact": man["ex"],
            "likely_ok": "an old man fed pigeons in the square",
            "too_short": "A man.",
            "missing_target": "The old teacher fed the birds in the square.",
            "empty": "   ",
        }
        for expected, ans in cases.items():
            r = cijie.check_translation_answer(ans, qz)
            self.assertEqual(r["verdict"], expected, (expected, r))
            self.assertEqual(r["kind"], "translation_precheck")
        self.assertTrue(cijie.check_translation_answer(man["ex"], qz)["accepted"])
        self.assertTrue(cijie.check_translation_answer("an old man fed pigeons in the square", qz)["accepted"])
        self.assertFalse(cijie.check_translation_answer("A man.", qz)["accepted"])
        self.assertEqual(cijie.check_translation_answer("An old man fed the pigeons in the square.", qz)["verdict"], "exact")
        partial = cijie.check_translation_answer("A man.", {"answer": "An old man fed the pigeons in the square today.", "target": "teacher"})
        self.assertEqual(partial["verdict"], "partial")
        # 目标词变形命中
        liked = cijie.check_translation_answer("She likes reading books every day after school.", {"answer": "She likes reading books every day.", "target": "like"})
        self.assertTrue(liked["target_used"])
        self.assertTrue(liked["accepted"])
        # 同义表达但无目标词：只提示，不阻断
        para = cijie.check_translation_answer("The old man gave food to birds in the square.", qz)
        self.assertEqual(para["verdict"], "likely_ok")

    def test_spelling_diagnosis_eight_types(self):
        cases = [
            ("man", "correct", True), ("", "empty", False), ("mn", "missing_letter", False),
            ("mann", "extra_letter", False), ("mna", "transposition", False),
            ("men", "vowel_confusion", False), ("mam", "letter_substitution", False), ("mxxx", "multiple_errors", False),
        ]
        for ans, et, ok in cases:
            d = cijie.diagnose_spelling(ans, "man")
            self.assertEqual(d["error_type"], et, (ans, d))
            self.assertEqual(d["correct"], ok, (ans, d))
            self.assertEqual(d["kind"], "spelling_diagnosis")
            self.assertTrue(d["message_zh"])
        d = cijie.diagnose_spelling("mn", "man")
        self.assertEqual(d["missing_letters"], ["a"])
        self.assertIn("a", d["message_zh"])
        d = cijie.diagnose_spelling("mna", "man")
        self.assertEqual(d["swapped_pair"], "an")
        self.assertIn("an", d["message_zh"])
        d = cijie.diagnose_spelling("mam", "man")
        self.assertEqual(d["substitutions"], ["m→n"])
        d = cijie.diagnose_spelling("men", "man")
        self.assertEqual(d["substitutions"], ["e→a"])
        # 大小写与空格不扣分
        self.assertTrue(cijie.diagnose_spelling(" MAN ", "man")["correct"])
        self.assertEqual(cijie.diagnose_spelling("apple", "apple")["distance"], 0)

    def test_spelling_error_stats_and_mistake_book(self):
        cards = cijie.build_launch_pack_v180()["cards"]
        records = {
            "man": {"stage": 2, "attempts": 3, "correct": 1, "lapses": 2, "prod_attempts": 3, "prod_correct": 1},
            "book": {"stage": 1, "attempts": 2, "correct": 1, "lapses": 1, "prod_attempts": 2, "prod_correct": 1},
            "cat": {"stage": 4, "attempts": 5, "correct": 5, "lapses": 0, "prod_attempts": 5, "prod_correct": 5},
        }
        history = [
            {"word": "man", "correct": 0, "type": "production", "kind": "spell", "error_type": "missing_letter"},
            {"word": "man", "correct": 0, "type": "production", "kind": "spell", "error_type": "missing_letter"},
            {"word": "book", "correct": 0, "type": "production", "kind": "spell", "error_type": "transposition"},
            {"word": "cat", "correct": 1, "type": "production", "kind": "spell"},
            {"word": "cat", "correct": 1, "type": "recognition", "kind": "recognition"},
        ]
        es = cijie.spelling_error_stats(history)
        self.assertEqual((es["total_spelling"], es["wrong_spelling"]), (4, 3))
        self.assertEqual(es["distribution"]["missing_letter"]["count"], 2)
        self.assertEqual(es["distribution"]["missing_letter"]["label"], "少写字母")
        self.assertEqual(es["distribution"]["transposition"]["count"], 1)
        book = cijie.build_mistake_book(cards, records, history, limit=1)
        self.assertEqual(book["schema"], "cijie-mistake-book-1.0")
        self.assertEqual(book["version"], "1.86.0")
        self.assertEqual(book["total_words_with_mistakes"], 2)
        self.assertEqual(book["truncated_count"], 1)
        self.assertEqual(len(book["items"]), 1)
        self.assertEqual(book["items"][0]["word"], "man")
        self.assertEqual(book["items"][0]["top_error_type"], "missing_letter")
        self.assertEqual(book["by_error_type"]["missing_letter"], {"count": 2, "label": "少写字母"})
        full = cijie.build_mistake_book(cards, records, history)
        self.assertEqual([x["word"] for x in full["items"]], ["man", "book"])
        self.assertFalse(any(x["word"] == "cat" for x in full["items"]))
        md = cijie.render_mistake_book_markdown(full)
        for tok in ("我的错词本", "man", "少写字母 2 次", "book", "相邻字母写反", "记住易错字母对", "重写", "不是成绩单"):
            self.assertIn(tok, md)
        self.assertNotIn("{'count'", md)
        blank = cijie.build_mistake_book(cards, {}, [])
        self.assertEqual(blank["kind"], "mistake_book_blank")
        self.assertIn("暂无错词记录", cijie.render_mistake_book_markdown(blank))

    def test_usability_survey(self):
        empty = cijie.summarize_usability([])
        self.assertEqual(empty["status"], "awaiting_human_data")
        self.assertIsNone(empty["overall_mean"])
        self.assertEqual(empty["total_valid_item_responses"], 0)
        self.assertEqual(set(empty["items"]), {f"u{i}" for i in range(1, 7)})
        resp = [
            {"u1": 5, "u2": 4, "u3": 5, "u4": 4, "u5": 5, "u6": 4},
            {"u1": 4, "u2": 4, "u3": 5, "u4": 5, "u5": 4, "u6": 5},
        ]
        r = cijie.summarize_usability(resp)
        self.assertEqual(r["status"], "computed_from_supplied_responses")
        self.assertEqual(r["overall_mean"], 4.5)
        self.assertEqual(r["items"]["u1"]["mean"], 4.5)
        self.assertEqual(r["items"]["u1"]["n"], 2)
        self.assertEqual(r["total_valid_item_responses"], 12)
        self.assertIn("不是学习效果", r["evidence_note"])


class TestV180Artifacts(unittest.TestCase):
    def test_offline_app_matches_build_and_audit(self):
        app = ROOT / "dist" / "cijie-learning-loop-v1.80.html"
        self.assertTrue(app.exists())
        data = app.read_bytes()
        build = _json("reports/v1.18/learning_loop_build_v180.json")
        audit = _json("reports/v1.18/learning_loop_audit_v180.json")
        self.assertEqual(build["version"], "1.80.0")
        self.assertEqual(build["html_bytes"], 702902)
        self.assertEqual(len(data), build["html_bytes"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), build["html_sha256"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), audit["html_sha256"])
        txt = data.decode("utf-8")
        self.assertNotIn("http://", txt)
        self.assertNotIn("https://", txt)
        self.assertNotIn("<script src", txt.lower())
        self.assertIn("localStorage", txt)
        self.assertIn("cijie_learning_loop_v180_state", txt)
        self.assertIn("cijie_learning_loop_v179_state", txt)
        self.assertNotIn("/*__CIJIE_DATA__*/null", txt)
        self.assertNotIn("__VERSION__", txt)
        self.assertTrue(audit["passed"])
        self.assertEqual(audit["issues"], [])
        self.assertEqual(len(audit["checks"]), 30)
        self.assertTrue(all(c["ok"] for c in audit["checks"]))
        self.assertTrue(any(c["name"] == "javascript_syntax_node_check" and c["ok"] for c in audit["checks"]))
        self.assertEqual(audit["same_word_cross_layer_example_reuse_groups"], 0)
        for marker in ("diagnoseSpelling", "错因诊断", "checkTranslation", "自动预检", "错词本（可打印）", "拼写错因分布",
                       "导出错词本 Markdown", "cijie-learning-app-state-1.2", "cijie-learning-app-state-1.1",
                       "cijie-learning-app-state-1.0", "不是自动评分或教师评分", "print-report", "speechSynthesis"):
            self.assertIn(marker, txt)

    def test_smoke_report(self):
        smoke = _json("reports/v1.18/smoke_app_logic_v180.json")
        self.assertTrue(smoke["ok"])
        self.assertEqual(smoke["version"], "1.80.0")
        d = smoke["detail"]
        self.assertTrue(d["ok"])
        self.assertEqual(d["plan"], {"days": 42, "weeks": 6})
        self.assertEqual(d["wrongWord"], "man")
        self.assertIn("man", d["extras"])
        self.assertIn("man", d["mistakeWords"])
        self.assertTrue(d.get("transWord"))

    def test_content_lint_v180_report(self):
        q = _json("reports/v1.18/content_lint_v180.json")
        self.assertEqual(q["version"], "1.80.0")
        self.assertTrue(q["passed"])
        self.assertEqual(q["blockers_count"], 0)
        self.assertEqual(q["blockers"], [])
        self.assertEqual(q["examples_checked"], 1670)
        self.assertEqual(q["same_word_cross_layer_reuse_groups"], 0)
        self.assertEqual(q["v179_legacy_same_word_reuse_after_fix"], 0)
        self.assertEqual(q["cross_word_unexpected_duplicates"], 0)
        self.assertEqual(q["cross_word_shared_phrase_groups"], 23)
        self.assertEqual(q["cross_word_same_chinese_translation"], 24)
        self.assertEqual(q["sensitive_scan"]["hits"], [])
        self.assertEqual(q["warnings_count"], 1)
        self.assertEqual(q["english_word_count"]["avg"], 8.09)
        self.assertEqual(q["english_word_count"]["max"], 13)
        self.assertEqual(q["layer_stats"]["core"]["n"], 300)
        self.assertEqual(q["layer_stats"]["sense"]["n"], 481)
        self.assertEqual(q["layer_stats"]["phrase"]["n"], 507)
        self.assertEqual(q["layer_stats"]["usage"]["n"], 382)
        for k in ("no_cjk", "placeholder", "repeated_chars", "cjk_spaces", "double_punct", "missing_terminal_punct", "latin_letters", "length_outlier"):
            self.assertEqual(q["chinese_naturalness"][k], 0, k)
        self.assertEqual(q["english_style"], {"cjk": 0, "overlong": 0, "style_issues": 0, "style_samples": []})
        self.assertTrue((ROOT / "docs" / "CONTENT_QA_v1.80.md").exists())

    def test_usage_notes_tsv_sync_and_eight_rewrites(self):
        a = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
        b = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(a, b)
        t = a.decode("utf-8")
        for ex in ("I am looking for my blue pencil case.", "I often hear from my cousin in Beijing.",
                   "Please pay for your books at the desk.", "Please turn on the light before you go in.",
                   "There is a small shop in front of our school.", "We saw a beautiful rainbow after the rain.",
                   "My family watches the news in the evening.", "She drew a bright yellow sun on the card."):
            self.assertIn(ex, t)

    def test_mistake_book_kit_artifacts(self):
        kit = _json("reports/v1.18/mistake_book_kit_v180.json")
        self.assertEqual(kit["version"], "1.80.0")
        self.assertTrue(kit["synthetic"])
        self.assertFalse(kit["real_human_data"])
        self.assertEqual(kit["items"], 4)
        self.assertEqual(kit["words"], ["man", "evening", "look", "beautiful"])
        md = (ROOT / "docs" / "MISTAKE_BOOK_v1.80.md").read_text(encoding="utf-8")
        self.assertIn("AI 构造示例", md)
        self.assertIn("synthetic=true", md)
        for w in kit["words"]:
            self.assertIn(w, md)
        html = (ROOT / "dist" / "cijie-v1.80-mistake-book.html").read_bytes()
        self.assertEqual(len(html), kit["html_bytes"])
        self.assertNotIn(b"http://", html)
        self.assertNotIn(b"https://", html)
        self.assertIn("不是真实学生数据".encode("utf-8"), html)
        self.assertIn(b"@media print", html)

    def test_evidence_kits_and_blank_templates(self):
        kit = _json("reports/v1.18/evidence_kits_v180.json")
        self.assertEqual(kit["version"], "1.80.0")
        self.assertTrue(kit["synthetic"] and not kit["human_review"])
        self.assertEqual((kit["real_student_data"], kit["real_teacher_reviews"], kit["usability_status"]), (0, 0, "awaiting_human_data"))
        for rel in ("docs/PILOT_PROTOCOL_v1.80.md", "docs/TEACHER_REVIEW_KIT_v1.80.md", "docs/ETHICS_CONSENT_v1.80.md",
                    "docs/USABILITY_SURVEY_v1.80.md", "docs/AI_SIMULATED_REVIEW_v1.80.md", "docs/MISTAKE_BOOK_v1.80.md",
                    "docs/UPGRADE_NOTES_v1.80.md", "docs/LEARNING_LOOP_v1.80.md", "docs/EVIDENCE_STATUS_v1.80.md",
                    "docs/PROJECT_HEALTH_v1.80.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        tr = list(csv.DictReader((ROOT / "reports/v1.18/teacher_review_sheet_v180.csv").open(encoding="utf-8-sig")))
        self.assertEqual(len(tr), 60)
        self.assertEqual(len({r["word"] for r in tr}), 60)
        self.assertTrue(all(r["reviewer_type"] == "human_required" and r["human_review"] == "false" for r in tr))
        self.assertTrue(all(not r[k] for r in tr for k in ("meaning_accuracy", "example_naturalness", "translation_naturalness", "age_appropriateness", "level_fit")))
        pilot = list(csv.DictReader((ROOT / "reports/v1.18/pilot_data_template_v180.csv").open(encoding="utf-8-sig")))
        self.assertEqual(pilot, [])
        survey = _json("reports/v1.18/usability_survey_v180.json")
        self.assertEqual((survey["status"], survey["overall_mean"], survey["total_valid_item_responses"]), ("awaiting_human_data", None, 0))
        self.assertEqual(len(survey["items"]), 6)
        ai = _json("reports/v1.18/ai_simulated_teacher_review_v180.json")
        self.assertTrue(ai["synthetic"] and not ai["human_review"] and not ai["real_teacher_data"])
        self.assertEqual((ai["sample_size"], ai["flagged_count"]), (60, 11))
        self.assertEqual(ai["dimension_means"], {"meaning_accuracy": 5.0, "example_naturalness": 4.82,
                                                 "translation_naturalness": 4.82, "age_appropriateness": 5.0, "level_fit": 5.0})
        self.assertTrue(all(r["ai_simulated"] is True and r["human_review"] is False for r in ai["rows"]))
        md = (ROOT / "docs" / "AI_SIMULATED_REVIEW_v1.80.md").read_text(encoding="utf-8")
        self.assertIn("不是真人教师评分", md)
        self.assertIn("替代真人评分", md)

    def test_health_docs_and_guards(self):
        h = _json("reports/v1.18/project_health_v180.json")
        self.assertEqual((h["version"], h["package_version"]), ("1.80.0", "1.80.0"))
        self.assertEqual((h["frozen_counts"]["lexicon"], h["frozen_counts"]["usage"]), (15753, 3145))
        ll = h["learning_loop"]
        self.assertEqual(ll["stats"]["depth_both_complete"], 300)
        self.assertEqual(ll["app_bytes"], 702902)
        self.assertEqual(ll["schemas"]["app_state"], "cijie-learning-app-state-1.2")
        self.assertEqual(ll["schemas"]["feedback"], "cijie-output-feedback-1.0")
        self.assertEqual((ll["depth_rows"], ll["depth_a_rows_true"], ll["depth_a_rows_with_production"]), (300, 300, 300))
        self.assertTrue(ll["app_smoke"]["ok"])
        self.assertTrue(ll["app_audit"]["passed"])
        self.assertEqual(ll["app_audit"]["same_word_cross_layer_example_reuse_groups"], 0)
        self.assertEqual(h["content_lint"]["blockers"], 0)
        self.assertEqual(h["content_lint"]["same_word_cross_layer_reuse_groups"], 0)
        self.assertEqual(h["content_lint"]["warnings"], 1)
        self.assertEqual(h["known_gaps"]["same_word_cross_layer_example_reuse_groups"], 0)
        self.assertEqual(h["known_gaps"]["teacher_review_items_pending"], 60)
        self.assertEqual((h["known_gaps"]["real_student_data"], h["known_gaps"]["real_teacher_ratings"], h["known_gaps"]["real_usability_responses"]), (0, 0, 0))
        self.assertEqual(h["known_gaps"]["original_audio_files"], 0)
        self.assertFalse(h["known_gaps"]["legal_registration_done"])
        self.assertFalse(h["evidence_profile"]["human_reviewed"])
        self.assertFalse(h["evidence_profile"]["calibrated"])
        self.assertFalse(h["evidence_profile"]["calibration_gate_eligible"])
        from scripts.doc_consistency_v181 import check
        out = check()
        self.assertTrue(out["ok"], out["issues"])
        self.assertGreaterEqual(len(out["checks"]), 45)
        from scripts.doc_consistency_v180 import check as check180
        self.assertEqual(check180(), out)
        from scripts.doc_consistency_v179 import check as check179
        self.assertTrue(check179()["ok"])
        hg = _json("reports/v1.18/history_guard_v181.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(len(hg["checks"]), 20)
        self.assertTrue((ROOT / "scripts" / "rebuild_v180.py").exists())
        self.assertTrue((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8").find("v180_offline_learning_loop") >= 0)

    def test_dist_data_and_notice_sync(self):
        dist = ROOT / "dist_data" / "cijie-1.86.0"
        m = _json("dist_data/cijie-1.86.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.86.0")
        self.assertEqual(m["algorithm_version"], "CGF-1.4")
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]),
                         (15753, 15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(m["evidence_profile"]["calibrated"])
        st = _json("dist_data/cijie-1.86.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.86.0")
        self.assertEqual((st["totals"]["presets"], st["totals"]["rows"]), (11, 31100))
        self.assertEqual((st["totals"]["with_sense"], st["totals"]["with_phrase"], st["totals"]["with_usage"]), (11082, 12794, 23128))
        self.assertFalse(st["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.86.0", "dist_data/cijie-1.86.0", "学习端 v1.83 产物", "0 个随包音频",
                    "synthetic=true / human_review=false", "学习端 v1.82 产物新增全学段"):
            self.assertIn(tok, nt)
        self.assertTrue((dist / "manifest.json").exists())
        self.assertTrue((dist / "stage_packs" / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()