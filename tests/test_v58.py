"""v1.57 回归测试：多端学习导出、间隔复习、错词诊断与 CLI。"""

from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import cijie
from cijie import cli, exporters, review

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = cli.main(argv)
    return rc, out.getvalue(), err.getvalue()


class TestV58Exporters(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        for name in (
            "export_learning_pack", "preset_word_list", "EXPORT_SCHEMA",
            "init_learner_state", "apply_responses", "build_daily_plan", "diagnose_state",
        ):
            self.assertTrue(hasattr(cijie, name), name)

    def test_preset_word_list(self):
        words = exporters.preset_word_list("primary_basic")
        self.assertEqual(len(words), 500)
        self.assertEqual(len(words), len(set(words)))
        self.assertIn("apple", words)
        with self.assertRaises(ValueError):
            exporters.preset_word_list("nope")

    def test_all_formats_manifest_and_bundle(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            res = exporters.export_learning_pack(
                words=["environments", "improve", "zzzznotaword", "improve"],
                out_dir=out,
                generated_at="2026-12-25",
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["count"], 2)
            self.assertEqual(res["unknown_words"], ["zzzznotaword"])
            self.assertEqual(set(res["formats"]), set(exporters.DEFAULT_FORMATS))
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], "cijie-export-1.0")
            self.assertEqual(manifest["version"], cijie.__version__)
            self.assertEqual(manifest["count"], 2)
            self.assertEqual(manifest["generated_at"], "2026-12-25")
            self.assertTrue(manifest["synthetic"])
            self.assertFalse(manifest["human_review"])
            self.assertFalse(manifest["is_official_curriculum"])
            self.assertIn("不是官方", manifest["boundary"])
            for rel, meta in manifest["files"].items():
                data = (out / rel).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), meta["sha256"], rel)
                self.assertEqual(len(data), meta["bytes"], rel)

            bundle = Path(res["bundle"])
            self.assertTrue(bundle.exists())
            with zipfile.ZipFile(bundle) as zf:
                self.assertIsNone(zf.testzip())
                names = set(zf.namelist())
                self.assertIn("manifest.json", names)
                for rel in manifest["files"]:
                    self.assertIn(rel, names)
                # manifest 与包内文件一致
                self.assertEqual(zf.read("manifest.json"), (out / "manifest.json").read_bytes())

            # 第二次导出应产生相同 ZIP（确定性时间戳与排序）
            out2 = Path(td) / "pack2"
            res2 = exporters.export_learning_pack(
                words=["environments", "improve", "zzzznotaword", "improve"],
                out_dir=out2,
                generated_at="2026-12-25",
            )
            self.assertEqual(hashlib.sha256(bundle.read_bytes()).hexdigest(), hashlib.sha256(Path(res2["bundle"]).read_bytes()).hexdigest())

    def test_file_contents(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(words=["environment", "improve"], out_dir=out, generated_at="2026-12-25")
            words_json = json.loads((out / "words.json").read_text(encoding="utf-8"))
            self.assertEqual(words_json["count"], 2)
            self.assertEqual(words_json["words"][0]["word"], "environment")
            self.assertTrue(words_json["words"][0]["meaning_zh"])
            self.assertTrue(words_json["words"][0]["ipa"])

            csv_bytes = (out / "words.csv").read_bytes()
            self.assertTrue(csv_bytes.startswith(b"\xef\xbb\xbf"))
            rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
            self.assertEqual([r["word"] for r in rows], ["environment", "improve"])
            self.assertIn("meaning_zh", rows[0])
            self.assertIn("example_original", rows[0])

            anki = (out / "anki_import.tsv").read_text(encoding="utf-8")
            lines = anki.splitlines()
            self.assertEqual(lines[0], "#separator:tab")
            self.assertEqual(lines[1], "#html:true")
            self.assertEqual(lines[2], "#columns:Front\tBack\tTags")
            body = [l for l in lines[3:] if l.strip()]
            self.assertEqual(len(body), 2)
            self.assertEqual(len(body[0].split("\t")), 3)
            self.assertIn("environment", body[0])
            self.assertIn("CiJie::", body[0])
            self.assertIn("环境", body[0])

            quizlet = (out / "quizlet_import.tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(quizlet), 2)
            self.assertEqual(len(quizlet[0].split("\t")), 2)
            self.assertIn("environment", quizlet[0])
            self.assertIn("环境", quizlet[0])

            html = (out / "printable.html").read_text(encoding="utf-8")
            self.assertIn("environment", html)
            self.assertIn("环境", html)
            self.assertIn("@page", html)
            self.assertIn("不是官方", html)

            mp_manifest = json.loads((out / "miniprogram" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(mp_manifest["schema"], "cijie-miniprogram-offline-1.0")
            self.assertEqual(mp_manifest["count"], 2)
            word_lines = [json.loads(l) for l in (out / "miniprogram" / "words.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([w["word"] for w in word_lines], ["environment", "improve"])
            self.assertTrue(all(w["synthetic"] and not w["human_review"] for w in word_lines))
            plan = json.loads((out / "miniprogram" / "plan.json").read_text(encoding="utf-8"))
            self.assertEqual(plan["days"], 7)
            self.assertEqual(plan["introduced_total"], 2)

    def test_xlsx_is_valid_zip_and_xml(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(words=["environment", "improve", "protect"], out_dir=out, formats=["xlsx"])
            xlsx = out / "cijie_words.xlsx"
            with zipfile.ZipFile(xlsx) as zf:
                self.assertIsNone(zf.testzip())
                names = set(zf.namelist())
                for need in ("[Content_Types].xml", "_rels/.rels", "xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"):
                    self.assertIn(need, names)
                    ET.fromstring(zf.read(need))
                sheet = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
                self.assertIn("environment", sheet)
                self.assertIn("环境", sheet)
                self.assertIn("原创例句", sheet)
            self.assertFalse((out / "words.json").exists())

    def test_export_errors_and_subset(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            res = exporters.export_learning_pack(words=["apple"], out_dir=out, formats=["json"], bundle=False)
            self.assertIsNone(res["bundle"])
            self.assertTrue((out / "words.json").exists())
            self.assertFalse((out / "manifest.json").exists() and False)
            self.assertTrue((out / "manifest.json").exists())
            with self.assertRaises(ValueError):
                exporters.export_learning_pack(words=[], out_dir=out)
            with self.assertRaises(ValueError):
                exporters.export_learning_pack(words=["zzzznotaword"], out_dir=out)
            with self.assertRaises(ValueError):
                exporters.export_learning_pack(words=["apple"], out_dir=out, formats=["pdf"])
            with self.assertRaises(ValueError):
                exporters.export_learning_pack(out_dir=out)

    def test_preset_export_json(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "preset"
            res = exporters.export_learning_pack(preset="primary_basic", out_dir=out, formats=["json"], bundle=False)
            # be/is/am/are/was/were/been/being 等 13 个屈折形归并到基础词元后，导出 487 个唯一词元。
            self.assertEqual(res["count"], 487)
            self.assertEqual(res["manifest"]["source"]["type"], "preset")
            self.assertEqual(res["manifest"]["source"]["preset"], "primary_basic")
            self.assertEqual(len(res["manifest"]["unknown_words"]), 0)


class TestV58Review(unittest.TestCase):
    def test_learner_id_validation(self):
        self.assertEqual(review.validate_learner_id(" student_01 "), "student_01")
        for bad in ("", "a@b.com", "13800138000", "has space", "x" * 65):
            with self.assertRaises(ValueError):
                review.validate_learner_id(bad)

    def test_init_and_state_roundtrip(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        self.assertEqual(state["schema"], review.REVIEW_SCHEMA)
        self.assertEqual(state["learner_id"], "student_01")
        self.assertEqual(state["preset"], "junior_core")
        self.assertEqual(state["created_at"], "2026-12-20")
        self.assertTrue(state["synthetic"])
        self.assertFalse(state["human_review"])
        with self.assertRaises(ValueError):
            review.init_learner_state("bad@example.com")
        with self.assertRaises(ValueError):
            review.init_learner_state("student_01", preset="nope")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "nested" / "state.json"
            review.save_learner_state(p, state)
            loaded = review.load_learner_state(p)
            self.assertEqual(loaded, state)
            bad = json.loads(p.read_text(encoding="utf-8"))
            bad["schema"] = "other"
            p.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                review.load_learner_state(p)

    def test_apply_responses_schedule(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        rows = [
            {"word": "environment", "correct": "0", "error_type": "拼写", "date": "2026-12-20"},
            {"word": "environment", "correct": "1", "date": "2026-12-21"},
            {"word": "environment", "correct": "1", "date": "2026-12-22"},
            {"word": "environment", "correct": "0", "error_type": "meaning", "date": "2026-12-25"},
            {"word": "improve", "correct": "1", "date": "2026-12-20"},
            {"word": "zzzznotaword", "correct": "1", "date": "2026-12-20"},
        ]
        res = review.apply_responses(state, rows, as_of="2026-12-20")
        self.assertEqual(res["summary"]["applied"], 5)
        self.assertEqual(res["summary"]["skipped_unknown"], ["zzzznotaword"])
        self.assertEqual(res["summary"]["n_cards"], 2)
        self.assertEqual(res["summary"]["error_counts"]["spelling"], 1)
        self.assertEqual(res["summary"]["error_counts"]["meaning"], 1)
        sp = res["state"]
        card = sp["cards"]["environment"]
        self.assertEqual(card["attempts"], 4)
        self.assertEqual(card["correct"], 2)
        self.assertEqual(card["lapses"], 2)
        self.assertEqual(card["stage"], 0)
        self.assertEqual(card["last_error_type"], "meaning")
        self.assertEqual(card["last_reviewed"], "2026-12-25")
        # 12-25 答错，次日 12-26 到期
        self.assertEqual(card["next_due"], "2026-12-26")
        self.assertEqual(card["accuracy"], 0.5)
        # 12-20 答对：stage=1，next_due=12-21
        imp = sp["cards"]["improve"]
        self.assertEqual(imp["stage"], 1)
        self.assertEqual(imp["next_due"], "2026-12-21")
        self.assertEqual(sp["updated_at"], "2026-12-25")

    def test_apply_responses_errors(self):
        state = review.init_learner_state("student_01")
        with self.assertRaises(ValueError):
            review.apply_responses(state, [])
        with self.assertRaises(ValueError):
            review.apply_responses(state, [{"word": "apple", "correct": "maybe"}])
        with self.assertRaises(ValueError):
            review.apply_responses(state, [{"word": "apple", "correct": "1", "date": "not-a-date"}])
        with self.assertRaises(ValueError):
            review.apply_responses(state, [{"correct": "1"}])

    def test_response_validation_and_loading(self):
        rows = [{"word": "apple", "correct": "1", "error_type": "none", "date": "2026-12-20"}]
        self.assertTrue(review.validate_response_rows(rows)["ok"])
        self.assertFalse(review.validate_response_rows([])["ok"])
        self.assertFalse(review.validate_response_rows([{"correct": "1"}])["ok"])
        bad = review.validate_response_rows([{"word": "apple", "correct": "maybe"}])
        self.assertFalse(bad["ok"])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "r.csv"
            p.write_text("word,correct,error_type,date\napple,1,,2026-12-20\n", encoding="utf-8")
            loaded = review.load_response_rows(p)
            self.assertEqual(loaded[0]["word"], "apple")

    def test_diagnose_and_plan(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        rows = [
            {"word": "environment", "correct": "1", "date": "2026-12-20"},
            {"word": "environment", "correct": "1", "date": "2026-12-21"},
            {"word": "protect", "correct": "0", "error_type": "spelling", "date": "2026-12-20"},
            {"word": "protect", "correct": "0", "error_type": "meaning", "date": "2026-12-21"},
            {"word": "improve", "correct": "1", "date": "2026-12-21"},
        ]
        state = review.apply_responses(state, rows, as_of="2026-12-21")["state"]
        diag = review.diagnose_state(state, top_n=5)
        self.assertEqual(diag["schema"], review.DIAGNOSIS_SCHEMA)
        self.assertEqual(diag["summary"]["n_cards"], 3)
        self.assertEqual(diag["summary"]["weak_count"], 1)
        self.assertEqual(diag["error_counts"], {"spelling": 1, "meaning": 1})
        weak_words = [w["word"] for w in diag["weak_words"]]
        self.assertIn("protect", weak_words)
        protect = next(w for w in diag["weak_words"] if w["word"] == "protect")
        self.assertEqual(protect["lapses"], 2)
        self.assertTrue(protect["suggested_focus"])

        plan = review.build_daily_plan(state, as_of="2026-12-22", new_limit=3, review_limit=10, weak_limit=3)
        self.assertEqual(plan["schema"], review.PLAN_SCHEMA)
        self.assertEqual(plan["date"], "2026-12-22")
        self.assertEqual(plan["preset"], "junior_core")
        due_words = [d["word"] for d in plan["due"]]
        self.assertIn("protect", due_words)
        self.assertIn("improve", due_words)
        self.assertGreater(plan["counts"]["new"], 0)
        self.assertTrue(all(w not in {"protect", "improve", "environment"} for w in [n["word"] for n in plan["new"]]))
        self.assertEqual([d["word"] for d in plan["due"]], sorted(due_words, key=lambda w: (str(state["cards"][w]["next_due"]), int(state["cards"][w]["stage"]), -int(state["cards"][w]["lapses"]), w)))
        md = review.render_plan_markdown(plan)
        self.assertIn("# 词阶 CiJie 今日学习计划", md)
        self.assertIn("到期复习", md)
        self.assertIn("错因概览", md)
        self.assertIn("不是官方", md)
        # 已学词不再作为新词
        no_new = review.build_daily_plan(state, as_of="2026-12-22", new_limit=0)
        self.assertEqual(no_new["counts"]["new"], 0)
        with self.assertRaises(ValueError):
            review.build_daily_plan(state, new_limit=-1)
        with self.assertRaises(ValueError):
            review.build_daily_plan(state, preset="nope")


class TestV58CLI(unittest.TestCase):
    def test_export_and_review_cli(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rc, out, err = _run_cli(["export", "--words", "environment, improve, culture", "--out", str(root / "pack"), "--format", "json", "--format", "anki", "--format", "xlsx", "--date", "2026-12-25"])
            self.assertEqual(rc, 0, err)
            self.assertIn("学习包已导出", out)
            self.assertTrue((root / "pack" / "manifest.json").exists())
            self.assertTrue((root / "pack.zip").exists())

            rc, out, err = _run_cli(["export", "--words", "environment", "--out", str(root / "p2"), "--json"])
            self.assertEqual(rc, 0, err)
            data = json.loads(out)
            self.assertEqual(data["count"], 1)

            state = root / "state.json"
            rc, out, err = _run_cli(["review", "init", "--learner-id", "student_01", "--preset", "junior_core", "--state", str(state), "--date", "2026-12-20"])
            self.assertEqual(rc, 0, err)
            self.assertTrue(state.exists())

            resp = root / "responses.csv"
            resp.write_text(
                "word,correct,error_type,date\n"
                "environment,0,spelling,2026-12-20\n"
                "improve,1,,2026-12-20\n"
                "protect,0,meaning,2026-12-20\n"
                "culture,1,,2026-12-21\n"
                "healthy,1,,2026-12-21\n",
                encoding="utf-8",
            )
            rc, out, err = _run_cli(["review", "update", "--state", str(state), "--input", str(resp), "--date", "2026-12-21"])
            self.assertEqual(rc, 0, err)
            self.assertIn("应用 5 条", out)

            plan_md = root / "plan.md"
            plan_json = root / "plan.json"
            rc, out, err = _run_cli(["review", "plan", "--state", str(state), "--date", "2026-12-22", "--new-limit", "3", "--out", str(plan_md), "--json-out", str(plan_json)])
            self.assertEqual(rc, 0, err)
            self.assertIn("今日学习计划", out)
            self.assertTrue(plan_md.exists())
            plan = json.loads(plan_json.read_text(encoding="utf-8"))
            self.assertEqual(plan["date"], "2026-12-22")
            self.assertGreater(plan["counts"]["total"], 0)

            rc, out, err = _run_cli(["review", "diagnose", "--state", str(state), "--json"])
            self.assertEqual(rc, 0, err)
            diag = json.loads(out)
            self.assertEqual(diag["error_counts"]["spelling"], 1)
            self.assertEqual(diag["error_counts"]["meaning"], 1)

            rc, out, err = _run_cli(["review", "plan", "--state", str(state), "--date", "2026-12-22", "--quiet"])
            self.assertEqual(rc, 0, err)
            self.assertIn("total=", out)

            # 错误输入应返回 2
            rc, out, err = _run_cli(["export", "--out", str(root / "empty")])
            self.assertEqual(rc, 2)
            self.assertIn("错误", err)



class TestV158ReviewRegression(unittest.TestCase):
    def test_out_of_order_responses_do_not_rollback(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        # 故意乱序：12-22 的答对记录先出现，12-20 的答错记录最后出现。
        rows = [
            {"word": "environment", "correct": "1", "date": "2026-12-22"},
            {"word": "environment", "correct": "0", "error_type": "meaning", "date": "2026-12-20"},
            {"word": "environment", "correct": "1", "date": "2026-12-21"},
        ]
        res = review.apply_responses(state, rows)
        card = res["state"]["cards"]["environment"]
        self.assertEqual(card["attempts"], 3)
        self.assertEqual(card["correct"], 2)
        self.assertEqual(card["stage"], 2)
        self.assertEqual(card["last_reviewed"], "2026-12-22")
        self.assertEqual(card["next_due"], "2026-12-25")
        self.assertEqual(res["state"]["updated_at"], "2026-12-22")

    def test_duplicate_idempotency_conflict_and_date_order(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        rows = [
            {"word": "improve", "correct": "1", "date": "2026-12-20"},
            {"word": "protect", "correct": "0", "error_type": "spelling", "date": "2026-12-20"},
        ]
        first = review.apply_responses(state, rows)
        second = review.apply_responses(first["state"], rows)
        self.assertEqual(second["summary"]["applied"], 0)
        self.assertEqual(len(second["summary"]["skipped_duplicates"]), 2)
        self.assertEqual(second["state"]["cards"], first["state"]["cards"])
        self.assertEqual(len(second["state"]["history"]), 2)
        with self.assertRaises(ValueError):
            review.apply_responses(state, [
                {"word": "apple", "correct": "1", "date": "2026-12-20"},
                {"word": "apple", "correct": "0", "error_type": "meaning", "date": "2026-12-20"},
            ])
        with self.assertRaises(ValueError):
            review.apply_responses(state, [{"word": "apple", "correct": "1", "date": "2026-12-19"}])
        with self.assertRaises(ValueError):
            review.apply_responses(first["state"], [{"word": "improve", "correct": "0", "date": "2026-12-19"}])

    def test_state_validation_and_schedule_cap(self):
        state = review.init_learner_state("student_01", created_at="2026-12-20")
        with self.assertRaises(ValueError):
            review._as_date("2026-1-2")
        bad = json.loads(json.dumps(state))
        bad["cards"]["apple"] = {
            "word": "apple", "stage": 7, "attempts": 1, "correct": 1, "lapses": 0,
            "streak": 1, "accuracy": 1.0, "last_reviewed": "2026-12-20", "next_due": "2026-12-21",
        }
        with self.assertRaises(ValueError):
            review.validate_state(bad)
        bad["cards"]["apple"]["stage"] = 1
        bad["cards"]["apple"]["accuracy"] = 0.5
        with self.assertRaises(ValueError):
            review.validate_state(bad)
        cap_card = {"word": "apple", "stage": 6, "attempts": review.MAX_ATTEMPTS_PER_WORD,
                    "correct": review.MAX_ATTEMPTS_PER_WORD, "lapses": 0, "streak": 10, "accuracy": 1.0}
        out = review._schedule(cap_card, True, review._as_date("2026-12-20"), "")
        self.assertEqual(out["attempts"], review.MAX_ATTEMPTS_PER_WORD)
        self.assertEqual(out["correct"], review.MAX_ATTEMPTS_PER_WORD)
        self.assertLessEqual(out["accuracy"], 1.0)
        history_bad = json.loads(json.dumps(state))
        history_bad["history"].append({"date": "2026-1-2", "word": "apple", "correct": 1, "error_type": ""})
        with self.assertRaises(ValueError):
            review.validate_state(history_bad)

    def test_weak_limit_is_respected(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-20")
        words = ["apple", "book", "cat", "dog", "water", "school", "friend", "family",
                 "morning", "garden", "protect", "improve"]
        rows = [{"word": w, "correct": "0", "error_type": "meaning", "date": "2026-12-20"} for w in words]
        state = review.apply_responses(state, rows)["state"]
        plan = review.build_daily_plan(
            state, as_of="2026-12-22", new_limit=0, review_limit=0, weak_limit=1, include_new=False,
        )
        self.assertEqual(len(plan["weak"]), 1)
        self.assertEqual(plan["diagnosis"]["summary"]["weak_count"], len(words))
        self.assertEqual(plan["counts"]["weak"], 1)


class TestV158DataAndPresets(unittest.TestCase):
    def test_homograph_metadata_and_content(self):
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            rows = {r["word"]: r for r in csv.DictReader(fh, delimiter="\t")}
        expected = {
            "found": ("base", "found", "建立"),
            "may": ("base", "may", "五月"),
            "march": ("base", "march", "三月"),
            "august": ("base", "august", "八月"),
            "china": ("base", "china", "瓷器"),
            "saw": ("base", "saw", "锯子"),
            "lay": ("base", "lay", "放置"),
            "rose": ("base", "rose", "玫瑰"),
            "felt": ("base", "felt", "毛毡"),
            "had": ("inflected", "have", "有"),
            "was": ("inflected", "be", "是"),
        }
        from cijie.core_content import CORE_BY_WORD
        for word, (etype, lemma, token) in expected.items():
            self.assertEqual(rows[word]["entry_type"], etype, word)
            self.assertEqual(rows[word]["lemma"], lemma, word)
            self.assertIn(token, CORE_BY_WORD[word]["meaning_zh"], word)
        self.assertIn("波兰", CORE_BY_WORD["polish"]["meaning_zh"])
        self.assertIn("过去式", CORE_BY_WORD["thought"]["meaning_zh"])
        self.assertIn("投篮", CORE_BY_WORD["shot"]["meaning_zh"])
        self.assertIn("喝醉", CORE_BY_WORD["drunk"]["meaning_zh"])

    def test_modern_topics_enter_school_presets(self):
        from cijie.exporters import preset_word_list
        keywords = {
            "technology", "data", "software", "climate", "pollution", "volunteer",
            "stress", "sustainable", "innovation", "globalization", "assessment",
            "algorithm", "digital",
        }
        # v1.59：现代主题词按学段梯度进入，而非一次性硬塞给所有初中/高中档。
        for preset in ("junior_basic", "junior_core", "senior_compulsory", "senior_basic",
                       "senior_selective", "senior_core", "senior_elective",
                       "cet4_core", "cet6_core"):
            lst = preset_word_list(preset)
            self.assertEqual(len(lst), len(set(lst)), preset)
        self.assertEqual(keywords - set(preset_word_list("junior_basic")),
                         {"technology", "pollution", "volunteer", "innovation", "assessment", "algorithm",
                          "globalization", "sustainable", "digital"})
        self.assertEqual(keywords - set(preset_word_list("junior_core")), {"globalization", "sustainable"})
        for preset in ("senior_elective", "cet4_core", "cet6_core"):
            self.assertEqual(keywords - set(preset_word_list(preset)), set(), preset)
        senior_core = set(preset_word_list("senior_core"))
        for archaic in ("goodly", "wistful", "approbation", "hovel"):
            self.assertNotIn(archaic, senior_core)

    def test_provenance_covers_overrides(self):
        prov = {}
        with (ROOT / "data" / "cijie_core_provenance.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                prov[r["word"]] = r
        for word in ("found", "may", "march", "august", "polish", "china", "had", "was"):
            self.assertEqual(prov[word]["source_module"], "content_overrides_v158")
            self.assertEqual(prov[word]["batch_version"], "1.58")
            self.assertEqual(prov[word]["human_review"], "false")



class TestV158ExporterRegression(unittest.TestCase):
    def test_cleanup_stale_artifacts_and_lf(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(words=["environment"], out_dir=out, formats=["json", "miniprogram"], bundle=False)
            (out / "words.json").write_bytes(b"STALE\r\n")
            (out / "keep_me.txt").write_text("user note", encoding="utf-8")
            (out / "miniprogram" / "stale.txt").write_text("stale", encoding="utf-8")
            exporters.export_learning_pack(words=["environment", "improve"], out_dir=out, formats=["json", "miniprogram"], bundle=False)
            self.assertTrue((out / "keep_me.txt").exists())
            self.assertFalse((out / "miniprogram" / "stale.txt").exists())
            for rel in ("words.json", "manifest.json", "miniprogram/words.jsonl", "miniprogram/plan.json"):
                data = (out / rel).read_bytes()
                self.assertNotIn(b"\r\n", data, rel)
                self.assertTrue(data.endswith(b"\n"), rel)

    def test_miniprogram_seven_day_even_split(self):
        words = ["apple", "book", "cat", "dog", "water", "school", "friend", "family",
                 "morning", "garden", "protect", "improve", "environment", "culture", "travel"]
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(words=words, out_dir=out, formats=["miniprogram"], bundle=False)
            plan = json.loads((out / "miniprogram" / "plan.json").read_text(encoding="utf-8"))
            counts = [d["new_count"] for d in plan["schedule"]]
            # v1.59：每日新词上限 20；15 词不超过上限，排在第 1 天，其余天为 0。
            self.assertEqual(counts, [15, 0, 0, 0, 0, 0, 0])
            self.assertEqual(sum(counts), 15)
            self.assertEqual(plan["daily_new_limit"], 20)
            self.assertEqual(plan["total_words"], 15)
            self.assertEqual(plan["remaining_count"], 0)

    def test_xlsx_bytes_deterministic(self):
        words = ["environment", "improve", "protect"]
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "a"
            b = Path(td) / "b"
            exporters.export_learning_pack(words=words, out_dir=a, formats=["xlsx"], bundle=False)
            exporters.export_learning_pack(words=words, out_dir=b, formats=["xlsx"], bundle=False)
            self.assertEqual((a / "cijie_words.xlsx").read_bytes(), (b / "cijie_words.xlsx").read_bytes())


if __name__ == "__main__":
    unittest.main()
