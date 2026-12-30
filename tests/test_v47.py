"""v1.46 回归测试：G6/G7 词频前 1,750 核心补齐、义项/短语 1,600 条与健康看板。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


class TestV47(unittest.TestCase):
    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_core_content_15753(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len({e["word"] for e in CORE_ENTRIES}), 15753)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("prevalent", "monastery", "coronation", "rhinoceros"):
            self.assertIn(w, words)

    def test_senses_phrases_1600(self):
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertGreaterEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 1715)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        phrases = {e["phrase"] for e in PHRASE_ENTRIES}
        for p in ("take shape", "zero in on", "run up"):
            self.assertIn(p, phrases)

    def test_health_v146(self):
        health = json.loads(
            (ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8")
        )
        self.assertEqual(health["version"], "1.54.0")
        self.assertEqual(health["core_content"]["n_entries"], 15753)
        self.assertEqual(health["core_content"]["probe_core_missing_n"], 0)
        for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
            self.assertEqual(health["core_content"]["high_frequency_core_coverage"][g], 1.0)
            self.assertEqual(health["core_content"]["high_frequency_core_coverage_top1250"][g], 1.0)
            self.assertEqual(health["core_content"]["high_frequency_core_coverage_top1500"][g], 1.0)
            self.assertEqual(health["core_content"]["high_frequency_core_coverage_top1750"][g], 1.0)
        self.assertEqual(health["senses_phrases"]["n_entries"], 3046)

    def test_data_contract_v146(self):
        out = ROOT / "dist_data" / f"cijie-{__version__}"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], __version__)
        counts = manifest["counts"]
        self.assertEqual((counts["lexicon"], counts["lexicon_clean"], counts["core_content"], counts["senses_phrases"], counts["content_provenance"]), (15753, 15753, 15753, 4535, 15753))
        self.assertGreaterEqual(counts["word_topics"], 6595)
        self.assertGreaterEqual(counts["words_tagged"], 6333)
        self.assertGreaterEqual(counts["usage_notes"], 1311)


if __name__ == "__main__":
    unittest.main()
