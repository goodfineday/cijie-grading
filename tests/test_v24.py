"""v1.21 回归测试：词性修正、核心内容扩容、义项/短语与屈折词族。"""

from __future__ import annotations

import unittest

from cijie.autolabel import guess_pos
from cijie.core_content import CORE_ENTRIES
from cijie.grade_alignment import secondary_pos_for
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.word_family import inflect_forms, plural_forms


class V121Test(unittest.TestCase):
    def test_core_content_total(self):
        self.assertEqual(len(CORE_ENTRIES), 11387)
        self.assertEqual(len({e["word"] for e in CORE_ENTRIES}), 11387)

    def test_pos_review_v121(self):
        for w in ("assembly", "butterfly", "jelly", "sergeant", "eggplant", "accent", "clay", "setting", "funding", "healing", "rally", "offspring", "reasoning"):
            self.assertEqual(guess_pos(w), "noun", w)
        for w in ("comply", "multiply", "prevent", "represent"):
            self.assertEqual(guess_pos(w), "verb", w)

    def test_senses_and_phrases_extended(self):
        self.assertEqual(len(SENSE_ENTRIES), 446)
        self.assertEqual(len(PHRASE_ENTRIES), 1154)
        self.assertEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), len(SENSE_ENTRIES))
        self.assertEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), len(PHRASE_ENTRIES))

    def test_secondary_pos_from_senses(self):
        self.assertEqual(secondary_pos_for("hand", "noun"), "verb")
        self.assertEqual(secondary_pos_for("mind", "noun"), "verb")
        self.assertEqual(secondary_pos_for("present", "verb"), "noun")

    def test_inflection_forms(self):
        self.assertEqual(plural_forms("child"), ["children"])
        self.assertEqual(plural_forms("box"), ["boxes"])
        self.assertEqual(plural_forms("city"), ["cities"])
        forms = inflect_forms("write", "verb")
        self.assertEqual(forms["past"], ["wrote"])
        self.assertEqual(forms["present_participle"], ["writing"])
        self.assertEqual(inflect_forms("stop", "verb")["present_participle"], ["stopping"])
        self.assertEqual(inflect_forms("good", "adj")["comparative"], ["better"])


if __name__ == "__main__":
    unittest.main()





