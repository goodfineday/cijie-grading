"""v1.59 回归测试：IPA、复习调度/幂等、学段预设、SDK 词元与短语、导出原子性与计划上限。"""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from cijie import __version__, exporters, review, sdk
from cijie.core_content import CORE_BY_WORD
from cijie.grade_alignment import (
    CURRICULUM_MODERN_SEED_TERMS,
    PRESET_SEED_CJI_CEILING_V159,
    SCHOOL_PRESETS,
    select_school_preset,
)
from cijie.ipa import normalize_ipa_style

ROOT = Path(__file__).resolve().parents[1]


def _rows():
    with (ROOT / "data" / "cijie_lexicon.tsv").open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV159IPA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = _rows()
        cls.by_word = {r["word"]: r for r in cls.rows}

    def test_expected_standard_ipa(self):
        for word, want in {
            "but": "bʌt", "bus": "bʌs", "love": "lʌv", "mother": "ˈmʌðər",
            "study": "ˈstʌdi", "does": "dʌz", "just": "ʤʌst", "spring": "sprɪŋ",
            "hurry": "ˈhɜri", "worry": "ˈwɜri", "sustainable": "səˈsteɪnəbəl",
        }.items():
            self.assertEqual(self.by_word[word]["ipa"], want, word)
        self.assertNotEqual(self.by_word["does"]["ipa"], "dɪz")
        self.assertNotEqual(self.by_word["spring"]["ipa"], "spərɪŋ")

    def test_all_rows_full_coverage_and_single_primary(self):
        self.assertEqual(len(self.rows), 15753)
        self.assertTrue(all(r["ipa"].strip() for r in self.rows))
        for r in self.rows:
            ipa = r["ipa"]
            self.assertLessEqual(ipa.count("ˈ"), 1, r["word"])
            self.assertNotIn("ə", ipa.split("ˈ")[-1][:1], r["word"])
        sources = Counter(r["ipa_source"] for r in self.rows)
        self.assertEqual(sources["cmudict_ipa"], 14609)
        self.assertEqual(sources["cmudict_spelling_variant"], 37)
        self.assertEqual(sources["cijie_manual_ipa"], 52)
        self.assertEqual(sources["misaki_lexicon_ipa"], 1055)
        self.assertGreater(sum(1 for r in self.rows if "ʌ" in r["ipa"]), 1000)

    def test_normalize_demotes_extra_primary(self):
        self.assertEqual(normalize_ipa_style("ˈækʧuˈeri"), "ˈækʧuˌeri")


class TestV159Review(unittest.TestCase):
    def test_wrong_at_high_stage_due_next_day_and_dates(self):
        state = review.init_learner_state("student_01", preset="junior_core", created_at="2026-12-01")
        dates = ["2026-12-01", "2026-12-02", "2026-12-04", "2026-12-08", "2026-12-15", "2026-12-23"]
        for d in dates:
            state = review.apply_responses(state, [{"word": "environment", "correct": "1", "date": d}], as_of=d)["state"]
        self.assertEqual(state["cards"]["environment"]["stage"], 6)
        state = review.apply_responses(state, [{"word": "environment", "correct": "0", "date": "2026-12-24"}], as_of="2026-12-24")["state"]
        card = state["cards"]["environment"]
        self.assertEqual(card["stage"], 4)
        self.assertEqual(card["last_reviewed"], "2026-12-24")
        self.assertEqual(card["next_due"], "2026-12-25")
        bad = json.loads(json.dumps(state))
        bad["updated_at"] = "2026-11-30"
        with self.assertRaises(ValueError):
            review.validate_state(bad)

    def test_same_day_attempt_id_idempotency(self):
        state = review.init_learner_state("student_01", created_at="2026-12-20")
        rows = [
            {"word": "apple", "correct": "0", "error_type": "spelling", "date": "2026-12-20", "attempt_id": "a1"},
            {"word": "apple", "correct": "1", "date": "2026-12-20", "attempt_id": "a2"},
        ]
        first = review.apply_responses(state, rows, as_of="2026-12-20")
        self.assertEqual(first["summary"]["applied"], 2)
        card = first["state"]["cards"]["apple"]
        self.assertEqual(card["attempts"], 2)
        self.assertEqual(card["correct"], 1)
        again = review.apply_responses(first["state"], rows, as_of="2026-12-20")
        self.assertEqual(again["summary"]["applied"], 0)
        self.assertEqual(again["state"]["cards"]["apple"]["attempts"], 2)


class TestV159Presets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = _rows()
        cls.by_word = {r["word"]: r for r in cls.rows}
        cls.sets = {k: select_school_preset(cls.rows, k) for k in SCHOOL_PRESETS}

    def test_counts_and_seed_ceiling(self):
        seeds = set(CURRICULUM_MODERN_SEED_TERMS)
        for k, cfg in SCHOOL_PRESETS.items():
            sel = self.sets[k]
            self.assertEqual(len(sel), cfg["target"], k)
            self.assertTrue(all(r["word"] in CORE_BY_WORD for r in sel), k)
            if cfg.get("selection_mode") == "curriculum_priority":
                for r in sel:
                    if r["word"] in seeds:
                        self.assertLessEqual(float(r["cji"]), PRESET_SEED_CJI_CEILING_V159[k], (k, r["word"]))

    def test_content_flag_policy_and_modern_gradient(self):
        primary_junior = ("primary_basic", "primary_core", "junior_basic", "junior_core")
        for k in primary_junior:
            self.assertTrue(all(r["content_flag"] == "none" for r in self.sets[k]), k)
        for k in ("senior_compulsory", "cet4_core", "cet6_core"):
            words = {r["word"] for r in self.sets[k]}
            for w in ("death", "fight", "fear", "crime"):
                self.assertIn(w, words, (k, w))
        kw = {"technology", "data", "software", "climate", "pollution", "volunteer", "stress",
              "sustainable", "innovation", "globalization", "assessment", "algorithm", "digital"}
        jc = {r["word"] for r in self.sets["junior_core"]}
        self.assertTrue(kw - jc >= {"globalization", "sustainable"})
        self.assertNotIn("sustainable", jc)
        for k in ("senior_elective", "cet4_core", "cet6_core"):
            self.assertEqual(kw - {r["word"] for r in self.sets[k]}, set(), k)


class TestV159SDKAndMetadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = _rows()

    def test_metadata_invariants(self):
        self.assertEqual([r["word"] for r in self.rows if r["entry_type"] == "base" and r["lemma"] != r["word"]], [])
        self.assertEqual([r["word"] for r in self.rows if r["entry_type"] == "inflected" and r["word_family_id"] != r["lemma"]], [])
        self.assertIn("pos_secondary", self.rows[0])

    def test_lookup_canonical_and_fields(self):
        for q, base in {"was": "be", "is": "be", "has": "have", "does": "do", "went": "go",
                        "gone": "go", "seen": "see", "risen": "rise", "done": "do", "broken": "break"}.items():
            rec = sdk.lookup_word(q, include_content=True)
            self.assertIsNotNone(rec, q)
            self.assertEqual(rec["word"], base, q)
            self.assertEqual(rec["matched_form"], base, q)
            for field in ("lemma", "entry_type", "word_family_id", "pos_secondary", "content_status"):
                self.assertIn(field, rec, (q, field))
        self.assertEqual(sdk.lookup_word("care")["phrases"][0]["phrase"], "take care of")
        self.assertIn("make a decision", [p["phrase"] for p in sdk.lookup_word("decision")["phrases"]])

    def test_missing_content_is_explicit(self):
        missing = next(r["word"] for r in self.rows if r["word"] not in CORE_BY_WORD)
        rec = sdk.lookup_word(missing, include_content=True)
        self.assertEqual(rec["content_status"], "missing")
        self.assertEqual(rec["missing_content"], ["meaning_zh", "example_original"])
        self.assertIsNone(rec["meaning_zh"])
        ok = sdk.lookup_word("apple", include_content=True)
        self.assertEqual(ok["content_status"], "available")


class TestV159Exports(unittest.TestCase):
    def test_csv_lf_and_export_plan_cap(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(preset="cet6_core", out_dir=out,
                                           formats=["csv", "miniprogram", "xlsx"], bundle=True)
            raw = (out / "words.csv").read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
            self.assertNotIn(b"\r\n", raw)
            plan = json.loads((out / "miniprogram" / "plan.json").read_text(encoding="utf-8"))
            self.assertEqual(plan["daily_new_limit"], 20)
            self.assertEqual(plan["days"], 7)
            self.assertEqual(max(d["new_count"] for d in plan["schedule"]), 20)
            self.assertEqual(plan["introduced_total"], 140)
            self.assertEqual(plan["remaining_count"], plan["total_words"] - 140)
            self.assertTrue(plan["truncated"])
            self.assertTrue((out.parent / "pack.zip").exists())
            # XLSX 含内容状态列
            import zipfile
            with zipfile.ZipFile(out / "cijie_words.xlsx") as zf:
                sheet = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
            self.assertIn("内容状态", sheet)

    def test_failed_export_keeps_previous_pack(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            exporters.export_learning_pack(preset="primary_basic", out_dir=out, formats=["json", "csv"], bundle=False)
            before = (out / "manifest.json").read_bytes()
            old = exporters.write_csv_export
            def boom(records, out_dir):
                raise RuntimeError("boom")
            exporters.write_csv_export = boom
            try:
                with self.assertRaises(RuntimeError):
                    exporters.export_learning_pack(preset="primary_basic", out_dir=out, formats=["json", "csv"], bundle=False)
            finally:
                exporters.write_csv_export = old
            self.assertEqual((out / "manifest.json").read_bytes(), before)
            self.assertTrue((out / "words.csv").exists())


if __name__ == "__main__":
    unittest.main()
