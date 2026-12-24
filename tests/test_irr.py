import os
import tempfile
import unittest

import context  # noqa: F401

from cijie.cli import main
from cijie.irr import cohen_kappa, icc_2_1, krippendorff_alpha
from cijie.lexicon import load_anchor_lexicon, validate_lexicon_file


class TestIRR(unittest.TestCase):
    def test_cohen_kappa(self):
        perfect = cohen_kappa([1, 2, 3, 4], [1, 2, 3, 4], weights="quadratic")
        self.assertEqual(perfect["kappa"], 1.0)
        self.assertEqual(perfect["observed_agreement"], 1.0)
        a = [1, 1, 2, 2, 3, 3, 4, 4]
        b = [1, 2, 2, 2, 3, 3, 4, 3]
        kq = cohen_kappa(a, b, weights="quadratic")
        kl = cohen_kappa(a, b, weights="linear")
        kn = cohen_kappa(a, b, weights="nominal")
        self.assertGreater(kq["kappa"], 0.5)
        self.assertGreaterEqual(kn["kappa"], 0.0)
        self.assertLessEqual(kq["kappa"], 1.0)
        self.assertGreaterEqual(kq["kappa"], kl["kappa"] - 1e-9)
        # 缺失配对会被剔除
        res = cohen_kappa([1, None, 2, ""], [1, 2, 2, 3])
        self.assertEqual(res["n"], 2)
        with self.assertRaises(ValueError):
            cohen_kappa([1, 2], [1])
        with self.assertRaises(ValueError):
            cohen_kappa(["a", "b"], ["a", "b"], weights="quadratic")

    def test_krippendorff_alpha(self):
        complete = [[1, 1, 1], [2, 2, 2], [3, 3, 3], [4, 4, 4]]
        a = krippendorff_alpha(complete, level="ordinal")
        self.assertAlmostEqual(a["alpha"], 1.0, places=3)
        modest = [[1, 2, 1], [2, 2, 2], [3, 4, 3], [4, 4, 3], [1, 1, 1]]
        ao = krippendorff_alpha(modest, level="ordinal")
        ai = krippendorff_alpha(modest, level="interval")
        an = krippendorff_alpha(modest, level="nominal")
        for item in (ao, ai, an):
            self.assertLessEqual(item["alpha"], 1.0)
        self.assertGreater(ao["alpha"], 0.3)
        with_none = [[1, None, 1], [2, 2, None], [3, 3, 3], [4, 4, 4], [2, 2, 2]]
        self.assertLessEqual(krippendorff_alpha(with_none)["alpha"], 1.0)
        with self.assertRaises(ValueError):
            krippendorff_alpha([])
        with self.assertRaises(ValueError):
            krippendorff_alpha([[1]], level="ordinal")
        with self.assertRaises(ValueError):
            krippendorff_alpha([[1, 2]], level="bad")

    def test_icc_2_1(self):
        same = [[1, 1], [2, 2], [3, 3], [4, 4], [5, 5]]
        res = icc_2_1(same)
        self.assertAlmostEqual(res["icc_2_1"], 1.0, places=3)
        noisy = [[1, 2], [2, 2], [3, 4], [4, 3], [5, 5]]
        res2 = icc_2_1(noisy)
        self.assertLess(res2["icc_2_1"], 1.0)
        self.assertEqual(res2["n_raters"], 2)
        with_missing = [[1, None], [2, 2], [3, 3]]
        res3 = icc_2_1(with_missing)
        self.assertEqual(res3["n_subjects"], 2)
        self.assertEqual(res3["dropped_incomplete_rows"], 1)
        with self.assertRaises(ValueError):
            icc_2_1([[1, 2]])
        with self.assertRaises(ValueError):
            icc_2_1([[1, "x"], [2, 3]])


class TestLexiconValidation(unittest.TestCase):
    def test_repo_lexicons_pass(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for name in ("anchor_lexicon.tsv", "holdout_lexicon.tsv"):
            res = validate_lexicon_file(os.path.join(root, "data", name))
            self.assertTrue(res["ok"], res["errors"])
            self.assertEqual(res["n_rows"], 150 if "anchor" in name else 60)
            self.assertEqual(len(res["stage_counts"]), 6)

    def test_bad_lexicon_reports_errors(self):
        bad = (
            "word\tipa\tpos\tregister\tconcreteness\topacity\texpect_stage\texample\n"
            "cat\tkæt\tnoun\teveryday\t5\t0\tS1\tA cat.\n"
            "cat\tkæt\tnoun\teveryday\t5\t0\tS1\tAgain.\n"
            "ok\tɑːk\tnoun\tweird\t9\t2\tS9\tBad row.\n"
        )
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "bad.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(bad)
            res = validate_lexicon_file(p)
            self.assertFalse(res["ok"])
            joined = " ".join(res["errors"])
            self.assertIn("重复词条", joined)
            self.assertIn("expect_stage", joined)
            self.assertIn("concreteness", joined)
            self.assertIn("opacity", joined)
            self.assertIn("register", joined)
        self.assertFalse(validate_lexicon_file("/no/such/file.tsv")["ok"])

    def test_load_anchor_rejects_duplicates(self):
        rows = (
            "word\tipa\tpos\tregister\tconcreteness\topacity\texpect_stage\texample\n"
            "cat\tkæt\tnoun\teveryday\t5\t0\tS1\tA cat.\n"
            "cat\tkæt\tnoun\teveryday\t5\t0\tS1\tAgain.\n"
        )
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "dup.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(rows)
            with self.assertRaises(ValueError):
                load_anchor_lexicon(p)

    def test_check_lexicon_cli(self):
        import contextlib
        import io
        import json

        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["check-lexicon", os.path.join(root, "data", "holdout_lexicon.tsv"), "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertTrue(data["ok"])
        self.assertEqual(data["n_rows"], 60)


if __name__ == "__main__":
    unittest.main()

