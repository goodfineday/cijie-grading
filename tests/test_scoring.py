import unittest

import context  # noqa: F401

from cijie.scoring import Weights, analyze, format_explanation, score_word
from cijie.stages import BOUNDARIES, STAGES, stage_for


class TestScoring(unittest.TestCase):
    def test_baseline_structure(self):
        r = analyze("cat")
        self.assertEqual(r["algorithm_version"], "CGF-1.0")
        self.assertTrue(0 <= r["cji"] <= 100)
        self.assertEqual(r["stage"]["code"], "S1")
        # 零标注只有 P/O/M 可用：0.12 + 0.15 + 0.13
        self.assertAlmostEqual(r["evidence_ratio"], 0.4, places=3)
        self.assertEqual(r["confidence"], "低")
        self.assertTrue(r["dimensions"]["P"]["detail"]["estimated"])
        self.assertFalse(r["dimensions"]["F"]["available"])
        self.assertEqual(len(r["dimensions"]), 6)

    def test_full_evidence(self):
        r = analyze(
            "ambiguous",
            ipa="æmˈbɪɡjuəs",
            zipf=3.57,
            pos="adj",
            register="formal",
            concreteness=1,
            opacity=0.3,
        )
        self.assertAlmostEqual(r["evidence_ratio"], 1.0, places=6)
        self.assertEqual(r["confidence"], "高")
        self.assertEqual(r["dimensions"]["F"]["source"], "frequency")
        self.assertEqual(r["dimensions"]["P"]["source"], "ipa")
        self.assertEqual(r["notes"], [])
        self.assertEqual(r["stage"]["code"], "S6")

    def test_missing_dimensions_renormalize(self):
        r = analyze("cat", zipf=6.0)
        avail = [k for k, v in r["dimensions"].items() if v["available"]]
        self.assertEqual(set(avail), {"F", "P", "O", "M"})
        wsum = sum(r["dimensions"][k]["weight"] for k in avail)
        mean = sum(r["dimensions"][k]["weight"] * r["dimensions"][k]["score"] for k in avail) / wsum
        self.assertAlmostEqual(r["aggregation"]["mean"], mean, places=5)
        best = max(r["dimensions"][k]["score"] for k in avail)
        lam = r["aggregation"]["lambda"]
        expected = round(100 * ((1 - lam) * mean + lam * best), 1)
        self.assertAlmostEqual(r["cji"], expected, places=5)
        self.assertAlmostEqual(r["evidence_ratio"], 0.6, places=6)

    def test_contributions_sum_to_mean(self):
        r = analyze("library", ipa="ˈlaɪbrɛri", concreteness=4, pos="noun", register="school")
        s = sum(r["aggregation"]["contributions"].values())
        self.assertAlmostEqual(s, r["aggregation"]["mean"], places=5)

    def test_deterministic(self):
        a = analyze("environment", ipa="ɪnˈvaɪrənmənt", concreteness=1.5)
        b = analyze("environment", ipa="ɪnˈvaɪrənmənt", concreteness=1.5)
        self.assertEqual(a, b)
        self.assertEqual(score_word("environment", ipa="ɪnˈvaɪrənmənt", concreteness=1.5), a["cji"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            analyze("")
        with self.assertRaises(ValueError):
            analyze("cat", concreteness=9)
        with self.assertRaises(ValueError):
            analyze("cat", pos="emotion")
        with self.assertRaises(ValueError):
            analyze("cat", register="street")
        with self.assertRaises(ValueError):
            analyze("cat", lam=1.5)
        with self.assertRaises(ValueError):
            Weights(F=-0.1, P=0.3, O=0.2, M=0.2, C=0.2, X=0.2).validate()

    def test_zero_available_weight_raises(self):
        w = Weights(F=1.0, P=0.0, O=0.0, M=0.0, C=0.0, X=0.0)
        with self.assertRaises(ValueError):
            analyze("cat", weights=w)

    def test_format_explanation(self):
        text = format_explanation(analyze("cat"))
        self.assertIn("CJI", text)
        self.assertIn("萌发阶", text)


class TestStages(unittest.TestCase):
    def test_boundaries_and_length(self):
        self.assertEqual(len(BOUNDARIES), 5)
        self.assertEqual(list(BOUNDARIES), sorted(BOUNDARIES))
        self.assertEqual(len(STAGES), 6)
        self.assertEqual([s.level for s in STAGES], [1, 2, 3, 4, 5, 6])
        self.assertEqual(STAGES[0].low, 0.0)
        self.assertEqual(STAGES[-1].high, float("inf"))

    def test_stage_lookup_left_closed(self):
        self.assertEqual(stage_for(0).level, 1)
        self.assertEqual(stage_for(BOUNDARIES[0] - 0.01).level, 1)
        self.assertEqual(stage_for(BOUNDARIES[0]).level, 2)
        self.assertEqual(stage_for(100).level, 6)
        with self.assertRaises(ValueError):
            stage_for(100.1)
        with self.assertRaises(ValueError):
            stage_for(-0.1)


if __name__ == "__main__":
    unittest.main()