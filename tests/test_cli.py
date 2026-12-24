import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import context  # noqa: F401

from cijie.benchmark import wordfreq_available
from cijie.cli import main


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_score_json(self):
        code, out, _ = run_cli("score", "ambiguous", "--ipa", "æmˈbɪɡjuəs", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["word"], "ambiguous")
        self.assertIn("cji", data)

    def test_score_bad_input(self):
        code, _, err = run_cli("score", "cat", "--concreteness", "99")
        self.assertEqual(code, 2)
        self.assertIn("错误", err)

    def test_batch_txt_and_csv(self):
        with tempfile.TemporaryDirectory() as td:
            txt = Path(td) / "words.txt"
            txt.write_text("cat\nlibrary\n\n", encoding="utf-8")
            out_csv = Path(td) / "out.csv"
            code, out, _ = run_cli("batch", str(txt), "--out", str(out_csv))
            self.assertEqual(code, 0)
            self.assertIn("成功 2 行", out)
            with out_csv.open(encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual([r["word"] for r in rows], ["cat", "library"])
            self.assertEqual(rows[0]["stage_code"], "S1")
            self.assertTrue(float(rows[1]["cji"]) > float(rows[0]["cji"]))

            # 带标注列的 CSV
            csv_in = Path(td) / "words.csv"
            csv_in.write_text(
                "word,ipa,pos,register,concreteness,opacity\n"
                "ambiguous,æmˈbɪɡjuəs,adj,formal,1,0.3\n",
                encoding="utf-8",
            )
            out2 = Path(td) / "out2.csv"
            code, _, _ = run_cli("batch", str(csv_in), "--out", str(out2))
            self.assertEqual(code, 0)
            with out2.open(encoding="utf-8-sig") as fh:
                row = list(csv.DictReader(fh))[0]
            self.assertNotEqual(row["score_C"], "")
            self.assertNotEqual(row["score_X"], "")

    def test_corpus_command(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "text.txt"
            src.write_text("A cat saw a cat. The dog ran.", encoding="utf-8")
            freq = Path(td) / "freq.tsv"
            code, out, _ = run_cli("corpus", str(src), "--out", str(freq))
            self.assertEqual(code, 0)
            self.assertTrue(freq.exists())
            lines = freq.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], "word\tcount\tshare\tzipf")
            self.assertTrue(any(line.startswith("cat\t2\t") for line in lines))

    def test_benchmark_json(self):
        code, out, _ = run_cli("benchmark", "--no-wordfreq", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["n"], 150)

    def test_demo(self):
        code, out, _ = run_cli("demo")
        self.assertEqual(code, 0)
        self.assertIn("萌发阶", out)
        self.assertIn("balanced", out)

    def test_score_auto_and_profile(self):
        code, out, _ = run_cli("score", "cat", "--auto-annotate", "--profile", "receptive", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["profile"], "receptive")
        self.assertTrue(data["auto_annotated"]["pos"])
        # 无语频证据时语域保守弃权，不再伪造标注
        self.assertFalse(data["auto_annotated"]["register"])
        self.assertEqual(data["dimensions"]["C"]["reliability"], 0.46)

    def test_benchmark_auto_json(self):
        code, out, _ = run_cli("benchmark", "--auto", "--no-wordfreq", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["mode"], "auto")
        self.assertEqual(data["n"], 150)
        self.assertIn("mean_evidence_ratio", data)

    def test_autolabel_eval_json(self):
        code, out, _ = run_cli("autolabel-eval", "--no-wordfreq", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["n"], 150)
        self.assertGreater(data["pos"]["coverage"], 0.5)

    def test_validate_json(self):
        code, out, _ = run_cli(
            "validate", "--no-wordfreq", "--folds", "3", "--bootstrap", "30", "--json"
        )
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["n"], 150)
        self.assertEqual(data["cross_validation"]["k"], 3)
        self.assertEqual(data["bootstrap"]["n_boot"], 30)
        self.assertLessEqual(data["bootstrap"]["spearman"]["low"], data["bootstrap"]["spearman"]["high"])

    def test_fit_weights_command(self):
        root = Path(__file__).resolve().parents[1]
        with (root / "data" / "anchor_lexicon.tsv").open(encoding="utf-8") as fh:
            anchor = list(csv.DictReader(fh, delimiter="\t"))
        picked = []
        for stage in ("S1", "S2", "S3", "S4", "S5", "S6"):
            picked.extend([r for r in anchor if r["expect_stage"] == stage][:2])
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "labeled.csv"
            fields = ["word", "ipa", "zipf", "pos", "register", "concreteness", "opacity", "expect_stage"]
            with inp.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                for i, r in enumerate(picked):
                    row = {k: r.get(k, "") for k in fields}
                    row["zipf"] = round(2.5 + 0.4 * i, 2)
                    row["expect_stage"] = r["expect_stage"]
                    w.writerow(row)
            code, out, err = run_cli("fit-weights", str(inp), "--ridge", "0.5")
            self.assertEqual(code, 0, err)
            data = json.loads(out)
            self.assertEqual(data["n_samples"], 12)
            self.assertAlmostEqual(sum(data["normalized_weights"].values()), 1.0, places=4)

    def test_rasch_command(self):
        rows = ["itemA,itemB,itemC,itemD"]
        for i in range(30):
            a = 1 if (i % 3) else 0
            b = 1 if (i % 4) else 0
            c = 1 if (i % 2) else 0
            d = 1 if (i % 5 == 0) else 0
            rows.append(f"{a},{b},{c},{d}")
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "resp.csv"
            inp.write_text("\n".join(rows), encoding="utf-8")
            code, out, err = run_cli("rasch", str(inp), "--json")
            self.assertEqual(code, 0, err)
            data = json.loads(out)
            self.assertEqual(len(data["item_names"]), 4)
            self.assertEqual(len(data["item_difficulties"]), 4)
            self.assertIn("converged", data)
            self.assertIn("item_standard_errors", data)

    def test_score_interval_and_metadata(self):
        code, out, _ = run_cli(
            "score", "cat", "--interval", "--samples", "150",
            "--lemma", "cat", "--sense", "animal", "--json"
        )
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["lemma"], "cat")
        self.assertEqual(data["sense"], "animal")
        u = data["uncertainty"]
        self.assertLessEqual(u["low"], u["high"])
        self.assertEqual(u["n_samples"], 150)

    def test_batch_interval_columns(self):
        with tempfile.TemporaryDirectory() as td:
            txt = Path(td) / "words.txt"
            txt.write_text("cat\nlibrary\n", encoding="utf-8")
            out_csv = Path(td) / "out.csv"
            code, out, _ = run_cli(
                "batch", str(txt), "--out", str(out_csv), "--interval", "--samples", "120"
            )
            self.assertEqual(code, 0)
            with out_csv.open(encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            self.assertNotEqual(rows[0]["cji_low"], "")
            self.assertNotEqual(rows[0]["cji_high"], "")
            self.assertIn("S1", rows[0]["stage_probability"])

    @unittest.skipUnless(wordfreq_available(), "未安装 wordfreq")
    def test_validate_nested_json(self):
        code, out, err = run_cli(
            "validate", "--nested", "--folds", "3", "--bootstrap", "20", "--json"
        )
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertIn("nested_cv", data)
        nc = data["nested_cv"]
        self.assertEqual(nc["k"], 3)
        self.assertIn("nested", nc)
        self.assertIn("fixed_prior", nc)
        self.assertEqual(len(nc["folds"]), 3)

    def test_irr_and_dif_commands(self):
        with tempfile.TemporaryDirectory() as td:
            ratings = Path(td) / "ratings.csv"
            ratings.write_text(
                "unit,r1,r2,r3\n"
                "a,1,1,1\nb,2,2,3\nc,3,3,3\nd,4,4,4\ne,5,5,4\nf,2,2,2\n",
                encoding="utf-8",
            )
            code, out, err = run_cli("irr", str(ratings))
            self.assertEqual(code, 0, err)
            data = json.loads(out)
            self.assertEqual(data["n_units"], 6)
            self.assertEqual(len(data["raters"]), 3)
            self.assertIn("alpha", data["krippendorff"])
            self.assertIn("icc_2_1", data)
            self.assertIsNotNone(data["icc_2_1"])

            resp = Path(td) / "resp.csv"
            rows = ["group,i1,i2,i3"]
            for i in range(20):
                rows.append(f"{i % 2},{1 if i % 3 else 0},{1 if i % 2 else 0},{0 if i % 4 else 1}")
            resp.write_text("\n".join(rows), encoding="utf-8")
            code, out, err = run_cli("dif", str(resp))
            self.assertEqual(code, 0, err)
            dif = json.loads(out)
            self.assertEqual(len(dif["items"]), 3)
            self.assertEqual(dif["items"][0]["item"], "i1")


if __name__ == "__main__":
    unittest.main()

