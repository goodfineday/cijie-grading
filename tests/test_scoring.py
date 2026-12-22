import unittest

import context  # noqa: F401

from cijie.scoring import Weights, analyze, format_explanation, score_word
from cijie.stages import BOUNDARIES, STAGES, stage_for


class TestScoring(unittest.TestCase):
    def test_baseline_structure(self):
        r = analyze("cat")
        self.assertEqual(r["algorithm_version"], "CGF-1.1")
        self.assertEqual(r["profile"], "balanced")
        self.assertTrue(0 <= r["cji"] <= 100)
        self.assertEqual(r["stage"]["code"], "S1")
        # 零标注只有 P/O/M 可用：P 0.08×0.40 + O 0.10×1.0 + M 0.06×0.40 = 0.156
        self.assertAlmostEqual(r["evidence_ratio"], 0.156, places=3)
        self.assertEqual(r["confidence"], "低")
        self.assertAlmostEqual(r["dimensions"]["P"]["effective_weight"], 0.032, places=6)
        self.assertAlmostEqual(r["dimensions"]["M"]["effective_weight"], 0.024, places=6)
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
        self.assertAlmostEqual(r["evidence_ratio"], 0.964, places=6)
        self.assertEqual(r["confidence"], "高")
        self.assertEqual(r["dimensions"]["F"]["source"], "frequency")
        self.assertEqual(r["dimensions"]["P"]["source"], "ipa")
        self.assertEqual(r["dimensions"]["M"]["reliability"], 0.4)
        self.assertEqual(r["notes"], [])
        self.assertEqual(r["stage"]["code"], "S6")

    def test_missing_dimensions_renormalize(self):
        r = analyze("cat", zipf=6.0)
        avail = [k for k, v in r["dimensions"].items() if v["available"]]
        self.assertEqual(set(avail), {"F", "P", "O", "M"})
        wsum = sum(r["dimensions"][k]["effective_weight"] for k in avail)
        mean = sum(
            r["dimensions"][k]["effective_weight"] * r["dimensions"][k]["score"]
            for k in avail
        ) / wsum
        self.assertAlmostEqual(r["aggregation"]["mean"], mean, places=5)
        best = max(r["dimensions"][k]["score"] for k in avail)
        lam = r["aggregation"]["lambda"]
        expected = round(100 * ((1 - lam) * mean + lam * best), 1)
        self.assertAlmostEqual(r["cji"], expected, places=5)
        # 0.30 + 0.08×0.40 + 0.10 + 0.06×0.40
        self.assertAlmostEqual(r["evidence_ratio"], 0.456, places=6)

    def test_auto_annotate_reduces_reliability(self):
        auto = analyze("cat", zipf=6.0, auto_annotate=True)
        self.assertEqual(auto["auto_annotated"], {"pos": True, "register": True, "concreteness": True})
        self.assertEqual(auto["dimensions"]["C"]["source"], "auto")
        self.assertEqual(auto["dimensions"]["C"]["reliability"], 0.35)
        self.assertEqual(auto["dimensions"]["X"]["source"], "auto")
        self.assertEqual(auto["dimensions"]["X"]["reliability"], 0.45)
        self.assertEqual(auto["confidence"], "中")
        self.assertTrue(any("自动标注" in n for n in auto["notes"]))
        manual = analyze(
            "cat", zipf=6.0, ipa="kæt", pos="noun", register="everyday", concreteness=5.0, opacity=0.0
        )
        self.assertFalse(any(manual["auto_annotated"].values()))
        self.assertEqual(manual["dimensions"]["X"]["source"], "annotation")
        self.assertEqual(manual["dimensions"]["C"]["source"], "annotation")

    def test_profile_changes_weights_and_boundaries(self):
        base = analyze("ambiguous", ipa="æmˈbɪɡjuəs", zipf=3.57, pos="adj", register="formal", concreteness=1)
        rec = analyze(
            "ambiguous",
            ipa="æmˈbɪɡjuəs",
            zipf=3.57,
            pos="adj",
            register="formal",
            concreteness=1,
            profile="productive",
        )
        self.assertEqual(rec["profile"], "productive")
        self.assertNotAlmostEqual(rec["cji"], base["cji"], places=3)
        self.assertAlmostEqual(
            rec["dimensions"]["O"]["weight"], 0.14, places=6
        )  # productive 画像提高正字法权重
        with self.assertRaises(ValueError):
            analyze("cat", profile="unknown")
        with self.assertRaises(ValueError):
            analyze("cat", profile="productive", weights=Weights())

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