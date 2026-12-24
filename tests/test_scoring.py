import unittest

import context  # noqa: F401

from cijie.scoring import (
    Weights,
    analyze,
    analyze_with_uncertainty,
    estimate_uncertainty,
    format_explanation,
    score_word,
    shrunk_score,
)
from cijie.stages import BOUNDARIES, STAGES, stage_for


class TestScoring(unittest.TestCase):
    def test_baseline_structure(self):
        r = analyze("cat")
        self.assertEqual(r["algorithm_version"], "CGF-1.4")
        self.assertEqual(r["profile"], "balanced")
        self.assertTrue(0 <= r["cji"] <= 100)
        self.assertEqual(r["stage"]["code"], "S1")
        # 零标注只有 P/O/M 可用：P 0.08×0.76 + O 0.10×1.0 + M 0.06×0.40 = 0.1848
        self.assertAlmostEqual(r["evidence_ratio"], 0.1848, places=3)
        self.assertEqual(r["confidence"], "低")
        self.assertAlmostEqual(r["dimensions"]["P"]["effective_weight"], 0.0608, places=6)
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
        shrunk = {
            k: shrunk_score(r["dimensions"][k]["score"], r["dimensions"][k]["reliability"])
            for k in avail
        }
        best = max(shrunk.values())
        self.assertAlmostEqual(r["aggregation"]["bottleneck_score"], best, places=5)
        lam = r["aggregation"]["lambda"]
        expected = round(100 * ((1 - lam) * mean + lam * best), 1)
        self.assertAlmostEqual(r["cji"], expected, places=5)
        # 0.30 + 0.08×0.76 + 0.10 + 0.06×0.40
        self.assertAlmostEqual(r["evidence_ratio"], 0.4848, places=6)

    def test_auto_annotate_reduces_reliability(self):
        auto = analyze("cat", zipf=6.0, auto_annotate=True)
        self.assertEqual(auto["auto_annotated"], {"pos": True, "register": True, "concreteness": True})
        self.assertEqual(auto["dimensions"]["C"]["source"], "auto")
        self.assertEqual(auto["dimensions"]["C"]["reliability"], 0.46)
        self.assertEqual(auto["dimensions"]["X"]["source"], "auto")
        # X 自动可靠性按已提供子字段权重合成：register .69 / pos .70 / opacity .42
        self.assertAlmostEqual(auto["dimensions"]["X"]["reliability"], 0.6929, places=4)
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

    def test_shrunk_bottleneck_and_axes(self):
        self.assertAlmostEqual(shrunk_score(1.0, 0.4), 0.7, places=6)
        self.assertAlmostEqual(shrunk_score(0.0, 0.5), 0.25, places=6)
        self.assertAlmostEqual(shrunk_score(0.8, 1.0), 0.8, places=6)
        r = analyze(
            "ambiguous",
            ipa="æmˈbɪɡjuəs",
            zipf=3.57,
            pos="adj",
            register="formal",
            concreteness=1,
            opacity=0.3,
        )
        agg = r["aggregation"]
        avail = [k for k, d in r["dimensions"].items() if d["available"]]
        expected_b = max(
            shrunk_score(r["dimensions"][k]["score"], r["dimensions"][k]["reliability"])
            for k in avail
        )
        self.assertAlmostEqual(agg["bottleneck_score"], expected_b, places=5)
        self.assertLessEqual(agg["bottleneck_score"], agg["bottleneck_raw_score"] + 1e-9)
        self.assertEqual(r["axes"]["form"] is not None, True)
        self.assertEqual(r["axes"]["meaning"] is not None, True)
        self.assertAlmostEqual(
            r["axes"]["gap_meaning_minus_form"],
            r["axes"]["meaning"] - r["axes"]["form"],
            places=6,
        )
        # 零标注时意义轴没有证据，应为 None
        zero = analyze("cat")
        self.assertIsNone(zero["axes"]["meaning"])
        self.assertIsNotNone(zero["axes"]["form"])

    def test_auto_mode_bottleneck_not_dominated_by_unreliable(self):
        # 自动模式下若某低可靠性维度原始分最高，收缩后不应被原样当成瓶颈
        r = analyze("cat", zipf=6.0, auto_annotate=True)
        agg = r["aggregation"]
        bdim = agg["bottleneck_dimension"]
        # 收缩公式：0.5 + q(d-0.5)，低可靠性会向 0.5 回归
        bdim = agg["bottleneck_dimension"]
        raw_b = r["dimensions"][bdim]["score"]
        q_b = r["dimensions"][bdim]["reliability"]
        self.assertAlmostEqual(agg["bottleneck_score"], 0.5 + q_b * (raw_b - 0.5), places=5)
        self.assertAlmostEqual(agg["bottleneck_raw_score"], raw_b, places=5)
        self.assertEqual(agg["bottleneck_formula"], "0.5 + q*(score-0.5)")

    def test_lemma_sense_echo(self):
        r = analyze("record", pos="noun", lemma="record", sense="document")
        self.assertEqual(r["lemma"], "record")
        self.assertEqual(r["sense"], "document")
        plain = analyze("record")
        self.assertIsNone(plain["lemma"])
        self.assertIsNone(plain["sense"])

    def test_uncertainty_interval(self):
        full = analyze(
            "ambiguous",
            ipa="æmˈbɪɡjuəs",
            zipf=3.57,
            pos="adj",
            register="formal",
            concreteness=1,
            opacity=0.3,
        )
        u = estimate_uncertainty(full, n_samples=400, seed=42)
        self.assertEqual(u["n_samples"], 400)
        self.assertLessEqual(u["low"], u["high"])
        self.assertAlmostEqual(sum(u["stage_probability"].values()), 1.0, places=3)
        self.assertEqual(u["stage_probability"].get("S6"), 1.0)
        self.assertLessEqual(u["high"] - u["low"], 5.0)
        with_u = analyze_with_uncertainty("cat", n_samples=300, seed=42)
        self.assertIn("uncertainty", with_u)
        self.assertIn("monte_carlo", with_u["uncertainty"]["method"])
        self.assertIn("不确定性", format_explanation(with_u))
        u2 = estimate_uncertainty(full, n_samples=400, seed=42)
        self.assertEqual(u, u2)  # 固定种子可复现
        with self.assertRaises(ValueError):
            estimate_uncertainty(full, n_samples=10)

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


