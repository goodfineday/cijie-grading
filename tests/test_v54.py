"""v1.53 回归测试：用法易错层扩容、高频义项/短语补强与学段均衡。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

import cijie
from cijie import __version__, usage_note_summary, validate_usage_notes
from cijie.phrases_v153 import PHRASE_V153_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_v153 import SENSE_V153_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES, USAGE_PROVENANCE
from cijie.usage_notes_v153 import USAGE_V153_ROWS


class TestV54(unittest.TestCase):
    def test_version_and_modules(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(len(SENSE_V153_ENTRIES), 80)
        self.assertEqual(len(PHRASE_V153_ENTRIES), 106)
        self.assertEqual(len(USAGE_V153_ROWS), 302)

    def test_senses_and_phrases_totals(self):
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        self.assertGreaterEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1331)
        self.assertGreaterEqual(len({e["phrase"].strip().lower() for e in PHRASE_ENTRIES}), 1715)
        self.assertEqual(sum(1 for e in SENSE_ENTRIES if ".v152." in e["sense_id"]), 100)
        self.assertEqual(sum(1 for e in SENSE_ENTRIES if ".v153." in e["sense_id"]), 80)
        self.assertEqual(sum(1 for e in SENSE_ENTRIES if ".v154." in e["sense_id"]), 80)
        self.assertEqual(len({e["example_original"] for e in SENSE_ENTRIES + PHRASE_ENTRIES}), 4535)

    def test_usage_layer_expansion(self):
        self.assertGreaterEqual(len(USAGE_NOTES), 1311)
        self.assertGreaterEqual(len(USAGE_BY_WORD), 1079)
        self.assertEqual(validate_usage_notes(), [])
        self.assertEqual(sum(1 for r in USAGE_NOTES if (r["word"].lower(), r["collocation"].lower()) in {(x["word"].lower(), x["collocation"].lower()) for x in USAGE_V153_ROWS}), 302)
        self.assertTrue(USAGE_PROVENANCE["synthetic"])
        self.assertFalse(USAGE_PROVENANCE["human_review"])
        self.assertEqual(USAGE_PROVENANCE["license"], "CiJie-Original-Content-1.0")
        self.assertTrue(USAGE_PROVENANCE["origin"].startswith("cijie_original_synthetic_v1.52-"))

    def test_usage_grade_balance(self):
        summary = usage_note_summary()
        self.assertEqual(summary["usage_notes"], len(USAGE_NOTES))
        self.assertEqual(summary["words_covered"], len(USAGE_BY_WORD))
        bands = summary["by_grade_band"]
        self.assertEqual(sum(bands.values()), len(USAGE_NOTES))
        self.assertEqual(set(bands), {"G1", "G2", "G3", "G4", "G5", "G6", "G7"})
        self.assertTrue(all(isinstance(v, int) and v >= 0 for v in bands.values()))
        self.assertGreaterEqual(sum(bands[g] for g in ("G4", "G5", "G6", "G7")), 387)
        self.assertGreaterEqual(bands["G1"], 194)
        self.assertGreaterEqual(summary["by_register"].get("academic", 0), 30)

    def test_usage_tsv_sync(self):
        for path in (
            ROOT / "data" / "cijie_usage_notes.tsv",
            ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv",
        ):
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(rows), len(USAGE_NOTES))
            self.assertEqual([r["word"] for r in rows], [r["word"] for r in USAGE_NOTES])

    def test_high_frequency_usage_depth(self):
        v = json.loads((ROOT / "reports" / "v1.18" / "validity_evidence_v154.json").read_text(encoding="utf-8"))
        tiers = v["coverage"]["depth"]["top_frequency_tiers"]
        self.assertGreaterEqual(tiers["top_500"]["with_usage_note"], 0.50)
        self.assertGreaterEqual(tiers["top_500"]["with_sense"], 0.45)
        self.assertGreaterEqual(tiers["top_1000"]["with_usage_note"], 0.27)
        self.assertGreaterEqual(tiers["top_2000"]["with_usage_note"], 0.15)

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
        a = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v154.json").read_text(encoding="utf-8"))
        self.assertTrue(a["ok"])
        self.assertEqual(a["checks"]["presets_n"], 11)

    def test_exports(self):
        self.assertIn("usage_notes_for_word", cijie.__all__)
        self.assertIn("validate_usage_notes", cijie.__all__)
        self.assertEqual(cijie.usage_notes_for_word("the")[0]["word"], "the")
        self.assertEqual(cijie.usage_note_summary()["usage_notes"], len(USAGE_NOTES))


if __name__ == "__main__":
    unittest.main()
