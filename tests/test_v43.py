"""v1.40 回归测试：基础语义集、课程优先选词、53 个词性修正、17 话题索引与 K12 原创探针。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.child_language import FOUNDATIONAL_SETS
from cijie.curriculum_probes import PROBES
from cijie.curriculum_topics import TOPIC_DEFS, topics_for_word
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V140Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.2")

    def test_foundational_sets_in_g2(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        self.assertEqual(
            FOUNDATIONAL_SETS,
            {
                "zero", "first", "second", "third", "fourth", "fifth", "sixth",
                "seventh", "eighth", "ninth", "tenth", "eleven", "twelve",
                "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
                "eighteen", "nineteen", "twentieth", "thirtieth", "colour",
                "color", "number",
            },
        )
        for w in sorted(FOUNDATIONAL_SETS):
            self.assertEqual(rows[w]["grade_band"], "G2", w)
            self.assertIn("foundational_set", rows[w]["child_reasons"], w)
            self.assertIn(rows[w]["child_tier"], {"1", "2"}, w)

    def test_presets_curriculum_first(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        primary = select_school_preset(rows, "primary_core", policy="v1.59")
        self.assertEqual(Counter(r["grade_band"] for r in primary), {"G1": 400, "G2": 400})
        junior = select_school_preset(rows, "junior_core", policy="v1.59")
        jc = Counter(r["grade_band"] for r in junior)
        self.assertEqual(jc["G1"], 400)
        self.assertEqual(jc["G2"], 400)
        self.assertGreater(jc["G5"], 0)
        senior = select_school_preset(rows, "senior_core", policy="v1.59")
        sc = Counter(r["grade_band"] for r in senior)
        self.assertEqual(sc["G5"], 440)
        self.assertGreater(sc["G6"], 0)
        for key, cfg in SCHOOL_PRESETS.items():
            sel = select_school_preset(rows, key, policy="v1.59")
            self.assertEqual(len(sel), cfg["target"], key)
            if key in ("primary_basic", "primary_core", "junior_basic", "junior_core"):
                self.assertTrue(all(r["content_flag"] == "none" for r in sel), key)
            else:
                # v1.59：高中/CET 不再整类排除 medium/high 内容标记词（如 death/fight/fear/crime）。
                self.assertTrue(all(r["content_flag"] in {"none", "medium", "high"} for r in sel), key)
        means = [float(sum(float(r["cji"]) for r in select_school_preset(rows, k, policy="v1.59")) / SCHOOL_PRESETS[k]["target"]) for k in (
            "primary_basic", "primary_core", "junior_basic", "junior_core", "senior_compulsory",
            "senior_basic", "senior_selective", "senior_core", "senior_elective", "cet4_core", "cet6_core",
        )]
        self.assertTrue(all(b > a for a, b in zip(means, means[1:])), means)

    def test_pos_corrections_v140(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        verbs = (
            "admit advise afford assure attend beg behold belong bless bury chase depend donate earn elect "
            "excite greet inform injure insist invite invent manage mention reduce refuse relax remind remove "
            "repair repeat reveal revise select solve steal suffer warn wrap"
        ).split()
        adjs = "calm dead exact honest loose mad narrow rapid rude shy solid stupid tight wise".split()
        self.assertEqual(len(verbs) + len(adjs), 53)
        for w in verbs:
            self.assertEqual(rows[w]["pos"], "verb", w)
        for w in adjs:
            self.assertEqual(rows[w]["pos"], "adj", w)
            self.assertIn(w, rows, w)

    def test_topic_index(self):
        trows = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
        self.assertGreaterEqual(len(trows), 6595)
        self.assertEqual(len(TOPIC_DEFS), 18)
        self.assertGreaterEqual(len({r["word"] for r in trows}), 6333)
        self.assertEqual(topics_for_word("water"), ["food_health", "nature_weather"])
        self.assertIn("school_learning", topics_for_word("teacher"))
        self.assertEqual(topics_for_word("the"), [])

    def test_curriculum_alignment_v140(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v140.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertTrue(rep["checks"]["all_selected_equal_target"])
        self.assertTrue(rep["checks"]["difficulty_strictly_increasing_mean"])
        self.assertTrue(rep["checks"]["difficulty_strictly_increasing_median"])
        self.assertTrue(rep["checks"]["core_full_g1_to_g5"])
        self.assertTrue(rep["checks"]["all_presets_core_100"])
        self.assertEqual(rep["checks"]["foundational_sets_missing_from_g1_g2"], [])
        self.assertGreaterEqual(rep["checks"]["primary_probe_in_primary_core_coverage"], 0.90)
        self.assertGreaterEqual(rep["checks"]["junior_probe_in_junior_core_coverage"], 0.50)
        self.assertGreaterEqual(rep["checks"]["senior_probe_in_senior_core_coverage"], 0.70)
        self.assertEqual(set(rep["probes"]["sets"]), {"primary", "junior", "senior", "senior_advanced"})
        self.assertEqual(rep["presets"]["junior_core"]["grade_counts"]["G5"], 112)

    def test_data_contract_topics_v140(self):
        out = ROOT / "dist_data" / f"cijie-{cijie.__version__}"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], cijie.__version__)
        self.assertGreaterEqual(manifest["counts"]["word_topics"], 6595)
        self.assertGreaterEqual(manifest["counts"]["words_tagged"], 6333)
        self.assertIn("word_topics.jsonl", manifest["files"])
        water = None
        with (out / "lexicon.jsonl").open("r", encoding="utf-8") as fh:
            for line in fh:
                obj = json.loads(line)
                if obj["word"] == "water":
                    water = obj
                    break
        self.assertIsNotNone(water)
        self.assertEqual(water["topics"], ["food_health", "nature_weather"])


if __name__ == "__main__":
    unittest.main()

