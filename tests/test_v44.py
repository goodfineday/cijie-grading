"""v1.43 回归测试：G6/G7 高频核心补齐、义项/短语 1,000 条、学术探究话题与健康看板。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_ENTRIES
from cijie.curriculum_topics import TOPIC_DEFS, academic_suffix_topic, topics_for_word
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


class TestV44(unittest.TestCase):
    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_core_content_v143(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len({e["word"] for e in CORE_ENTRIES}), 15753)

    def test_senses_phrases_v143(self):
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertGreaterEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1331)
        self.assertGreaterEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 1715)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)

    def test_academic_topic(self):
        self.assertEqual(len(TOPIC_DEFS), 18)
        self.assertTrue(academic_suffix_topic("methodology"))
        self.assertFalse(academic_suffix_topic("cat"))
        self.assertEqual(topics_for_word("the"), [])

    def test_high_frequency_core_and_topics(self):
        health = json.loads(
            (ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8")
        )
        self.assertEqual(health["version"], "1.54.0")
        self.assertEqual(health["core_content"]["high_frequency_core_coverage"]["G6"], 1.0)
        self.assertEqual(health["core_content"]["high_frequency_core_coverage"]["G7"], 1.0)
        self.assertEqual(health["senses_phrases"]["n_entries"], 3046)
        self.assertEqual(health["topics"]["n_rows"], 6595)
        self.assertEqual(health["topics"]["n_words"], 6333)

    def test_data_contract_v143(self):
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
