import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import context  # noqa: F401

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


if __name__ == "__main__":
    unittest.main()