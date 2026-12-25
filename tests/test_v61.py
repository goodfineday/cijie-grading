"""v1.61 回归测试：用法易错层扩至 1,311 条 / 1,079 词、高频 SLA、审计与数据契约。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

from cijie import __version__, usage_note_summary, validate_usage_notes
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES, USAGE_PROVENANCE
from cijie.usage_notes_v161 import USAGE_V161_ROWS
from cijie.usage_notes_v161_a import USAGE_V161_A_ROWS
from cijie.usage_notes_v161_b import USAGE_V161_B_ROWS
from cijie.usage_notes_v161_c import USAGE_V161_C_ROWS
from cijie.usage_notes_v161_d import USAGE_V161_D_ROWS
from cijie.usage_notes_v161_e import USAGE_V161_E_ROWS

ROOT = Path(__file__).resolve().parents[1]


class TestV161UsageLayer(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "1.62.0")

    def test_batch_totals(self):
        self.assertEqual((len(USAGE_V161_A_ROWS), len(USAGE_V161_B_ROWS), len(USAGE_V161_C_ROWS), len(USAGE_V161_D_ROWS), len(USAGE_V161_E_ROWS)), (112, 110, 110, 110, 111))
        self.assertEqual(len(USAGE_V161_ROWS), 553)
        self.assertEqual(len({r["word"].lower() for r in USAGE_V161_ROWS}), 553)

    def test_usage_layer_totals_and_validation(self):
        self.assertEqual(len(USAGE_NOTES), 1311)
        self.assertEqual(len(USAGE_BY_WORD), 1079)
        self.assertEqual(validate_usage_notes(), [])
        summary = usage_note_summary()
        self.assertEqual(summary["usage_notes"], 1311)
        self.assertEqual(summary["words_covered"], 1079)
        self.assertEqual(summary["by_grade_band"], {"G1": 194, "G2": 216, "G3": 514, "G4": 128, "G5": 175, "G6": 56, "G7": 28})
        self.assertEqual(summary["by_register"], {"academic": 93, "formal": 183, "informal": 17, "neutral": 1018})
        self.assertIn("v1.52-v1.62", USAGE_PROVENANCE["origin"])
        self.assertTrue(USAGE_PROVENANCE["synthetic"])
        self.assertFalse(USAGE_PROVENANCE["human_review"])

    def test_examples_unique(self):
        examples = Counter(r["example_original"].strip().lower() for r in USAGE_NOTES)
        self.assertEqual([k for k, v in examples.items() if v > 1], [])

    def test_high_frequency_sla(self):
        with (ROOT / "data" / "cijie_lexicon.tsv").open(encoding="utf-8-sig", newline="") as fh:
            lex = list(csv.DictReader(fh, delimiter="\t"))
        ranked = sorted(lex, key=lambda r: float(r.get("zipf") or 0), reverse=True)
        words = {r["word"].lower() for r in USAGE_NOTES}
        for n, floor in ((500, 0.90), (1000, 0.70), (2000, 0.50), (3000, 0.35)):
            ratio = sum(1 for r in ranked[:n] if r["word"].lower() in words) / n
            self.assertGreaterEqual(ratio, floor, f"top{n} usage coverage {ratio}")

    def test_audit_and_ai_review(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v162.json").read_text(encoding="utf-8"))
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.62.0")
        self.assertEqual(q["usage_layer"]["notes"], 1311)
        self.assertEqual(q["usage_layer"]["words_covered"], 1079)
        self.assertEqual(q["usage_layer"]["validation_issues"], [])
        self.assertEqual(q["usage_layer"]["duplicate_examples"], [])
        self.assertTrue(q["coverage_sla"]["all_met"])
        rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v162.json").read_text(encoding="utf-8"))
        self.assertTrue(rv["synthetic"])
        self.assertFalse(rv["human_review"])
        self.assertEqual(rv["sample_size"], 1311)
        self.assertEqual(rv["failed"], 0)

    def test_tsv_sync_and_data_contract(self):
        data = ROOT / "data" / "cijie_usage_notes.tsv"
        pkg = ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv"
        self.assertEqual(data.read_bytes(), pkg.read_bytes())
        with data.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 1311)
        out = ROOT / "dist_data" / "cijie-1.62.0"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], "1.62.0")
        self.assertEqual(manifest["counts"]["usage_notes"], 1311)
        with (out / "usage_notes.jsonl").open(encoding="utf-8") as fh:
            usage = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(usage), 1311)
        st = json.loads((out / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(st["version"], "1.62.0")
        self.assertEqual(st["totals"]["with_usage"], 10123)


if __name__ == "__main__":
    unittest.main()
