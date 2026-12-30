"""v1.54 回归测试：用法/义项/短语扩容、658 深度层与 11 档学段学习包。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

import cijie
from cijie import __version__, usage_note_summary, validate_usage_notes
from cijie.phrases_v154 import PHRASE_V154_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_v154 import SENSE_V154_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES, USAGE_PROVENANCE
from cijie.usage_notes_v154 import USAGE_V154_ROWS


class TestV55(unittest.TestCase):
    def test_version_and_modules(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(len(SENSE_V154_ENTRIES), 80)
        self.assertEqual(len(PHRASE_V154_ENTRIES), 100)
        self.assertEqual(len(USAGE_V154_ROWS), 240)

    def test_senses_and_phrases_totals(self):
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        self.assertGreaterEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1331)
        self.assertGreaterEqual(len({e["phrase"].strip().lower() for e in PHRASE_ENTRIES}), 1715)
        self.assertEqual(sum(1 for e in SENSE_ENTRIES if ".v154." in e["sense_id"]), 80)
        examples = [e["example_original"] for e in SENSE_ENTRIES + PHRASE_ENTRIES]
        self.assertEqual(len(examples), len(set(examples)))

    def test_usage_layer_expansion(self):
        self.assertGreaterEqual(len(USAGE_NOTES), 1311)
        self.assertGreaterEqual(len(USAGE_BY_WORD), 1079)
        self.assertEqual(validate_usage_notes(), [])
        keys_v154 = {(x["word"].lower(), x["collocation"].lower()) for x in USAGE_V154_ROWS}
        kept = sum(1 for r in USAGE_NOTES if (r["word"].lower(), r["collocation"].lower()) in keys_v154)
        self.assertEqual(kept, 240)
        self.assertTrue(USAGE_PROVENANCE["synthetic"])
        self.assertFalse(USAGE_PROVENANCE["human_review"])
        self.assertTrue(USAGE_PROVENANCE["origin"].startswith("cijie_original_synthetic_v1.52-"))
        self.assertEqual(USAGE_PROVENANCE["license"], "CiJie-Original-Content-1.0")

    def test_usage_grade_balance(self):
        summary = usage_note_summary()
        self.assertEqual(summary["usage_notes"], len(USAGE_NOTES))
        self.assertEqual(summary["words_covered"], len(USAGE_BY_WORD))
        bands = summary["by_grade_band"]
        self.assertEqual(set(bands), {"G1", "G2", "G3", "G4", "G5", "G6", "G7"})
        self.assertTrue(all(isinstance(v, int) and v >= 0 for v in bands.values()))
        self.assertGreaterEqual(sum(bands[g] for g in ("G4", "G5", "G6", "G7")), 387)
        self.assertGreaterEqual(bands["G1"], 194)
        self.assertGreaterEqual(summary["by_register"].get("academic", 0), 60)

    def test_usage_tsv_sync(self):
        for path in (
            ROOT / "data" / "cijie_usage_notes.tsv",
            ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv",
        ):
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(rows), len(USAGE_NOTES))
            self.assertEqual([r["word"] for r in rows], [r["word"] for r in USAGE_NOTES])
            self.assertEqual(path.read_bytes(), (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes())

    def test_high_frequency_usage_depth(self):
        v = json.loads((ROOT / "reports" / "v1.18" / "validity_evidence_v154.json").read_text(encoding="utf-8"))
        tiers = v["coverage"]["depth"]["top_frequency_tiers"]
        self.assertGreaterEqual(tiers["top_500"]["with_usage_note"], 0.70)
        self.assertGreaterEqual(tiers["top_1000"]["with_usage_note"], 0.42)
        self.assertGreaterEqual(tiers["top_2000"]["with_usage_note"], 0.22)
        self.assertGreaterEqual(tiers["top_500"]["multiple_senses"], 0.35)

    def test_data_contract_v154(self):
        out = ROOT / "dist_data" / f"cijie-{cijie.__version__}"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], cijie.__version__)
        self.assertEqual(manifest["counts"]["senses_phrases"], 4535)
        self.assertEqual(manifest["counts"]["usage_notes"], len(USAGE_NOTES))
        self.assertEqual(manifest["counts"]["content_provenance"], 15753)
        with (out / "senses_phrases.jsonl").open("r", encoding="utf-8") as fh:
            sp = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(sp), 4535)
        with (out / "usage_notes.jsonl").open("r", encoding="utf-8") as fh:
            usage = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(usage), len(USAGE_NOTES))

    def test_stage_packs(self):
        root = ROOT / "dist_data" / f"cijie-{cijie.__version__}" / "stage_packs"
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], cijie.__version__)
        totals = manifest["totals"]
        self.assertEqual((totals["presets"], totals["rows"], totals["with_core"], totals["with_sense"], totals["with_phrase"]), (11, 31100, 31100, 11082, 12794))
        self.assertGreaterEqual(totals["with_usage"], 10123)
        self.assertEqual(len(manifest["presets"]), 11)
        for preset, cfg in manifest["presets"].items():
            self.assertEqual(cfg["selected"], cfg["target"], preset)
            self.assertEqual(cfg["with_core"], cfg["selected"], preset)
            self.assertIn(f"{preset}.jsonl", manifest["files"])
            self.assertIn(f"{preset}.tsv", manifest["files"])
            with (root / f"{preset}.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(rows), cfg["selected"], preset)
            self.assertTrue(all(r["ipa"].strip() for r in rows), preset)
            self.assertTrue(all(r["meaning_zh"].strip() for r in rows), preset)
        with (root / "primary_core.jsonl").open("r", encoding="utf-8") as fh:
            first = json.loads(fh.readline())
        for key in ("rank", "word", "ipa", "grade_band", "topics", "meaning_zh", "example_original", "senses", "phrases", "usage_notes"):
            self.assertIn(key, first)
        with (root / "junior_core.jsonl").open("r", encoding="utf-8") as fh:
            records = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(records), 1800)
        self.assertEqual([r["rank"] for r in records], list(range(1, 1801)))
        self.assertEqual(len({r["word"] for r in records}), 1800)

    def test_quality_health_and_alignment(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.54.0")
        self.assertEqual(q["exact_duplicate_examples_all"], 0)
        self.assertEqual(q["duplicate_sense_ids"], [])
        self.assertEqual(q["duplicate_phrase_texts"], [])
        self.assertLessEqual(q["ngram8_repeated_instance_ratio"], 0.002)
        h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(h["version"], "1.54.0")
        self.assertEqual(h["senses_phrases"]["n_entries"], 3046)
        self.assertEqual(h["usage_layer"]["n_notes"], 1311)
        self.assertEqual(h["usage_layer"]["words_covered"], 1079)
        self.assertTrue(h["curriculum_matrix"]["ok"])
        self.assertTrue(h["stage_packs"]["available"])
        self.assertEqual(h["stage_packs"]["rows"], 31100)
        a = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v154.json").read_text(encoding="utf-8"))
        self.assertTrue(a["ok"])
        self.assertEqual(a["checks"]["presets_n"], 11)

    def test_exports(self):
        self.assertIn("usage_notes_for_word", cijie.__all__)
        self.assertIn("validate_usage_notes", cijie.__all__)
        self.assertEqual(cijie.usage_notes_for_word("process")[0]["word"], "process")
        self.assertEqual(cijie.usage_note_summary()["usage_notes"], len(USAGE_NOTES))


if __name__ == "__main__":
    unittest.main()
