import csv
import json
import tempfile
import unittest
from pathlib import Path

import context  # noqa: F401

from test_cli import run_cli
from cijie.lexicon import (
    GRADED_REQUIRED_COLUMNS,
    validate_graded_lexicon,
)

ROOT = Path(__file__).resolve().parents[1]


def _write(path: Path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(GRADED_REQUIRED_COLUMNS), delimiter="\t")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _row(word="cat", **overrides):
    base = {
        "word": word,
        "ipa": "kæt",
        "pos": "noun",
        "register": "everyday",
        "concreteness": "4.5",
        "opacity": "",
        "zipf": "5.0",
        "stage_code": "S1",
        "cji": "25.0",
        "confidence": "中",
        "evidence_ratio": "0.8",
        "source": "original_curated_v1",
        "review_status": "auto_assisted_unreviewed",
    }
    base.update(overrides)
    return base


class TestLexiconV15(unittest.TestCase):
    def test_valid_graded_lexicon_passes(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lex.tsv"
            _write(p, [_row(), _row("library", stage_code="S3", cji="55.0")])
            result = validate_graded_lexicon(str(p))
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["n_rows"], 2)
        self.assertEqual(result["stage_counts"], {"S1": 1, "S3": 1})
        self.assertEqual(result["confidence_counts"], {"中": 2})
        self.assertEqual(result["review_counts"], {"auto_assisted_unreviewed": 2})

    def test_invalid_rows_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lex.tsv"
            _write(
                p,
                [
                    _row("Cat1"),
                    _row("cat", stage_code="S9", confidence="未知", cji="120", evidence_ratio="-1"),
                    _row("cat"),
                    _row("dog", pos="weird", register="slangy", concreteness="9", zipf="x"),
                ],
            )
            result = validate_graded_lexicon(str(p))
        self.assertFalse(result["ok"])
        text = "\n".join(result["errors"])
        self.assertIn("非法字符", text)
        self.assertIn("重复词条", text)
        self.assertIn("stage_code 非法", text)
        self.assertIn("confidence 非法", text)
        self.assertIn("cji 越界", text)
        self.assertIn("pos 非法", text)
        self.assertIn("register 非法", text)
        self.assertIn("zipf 不是数字", text)

    def test_missing_file_and_columns(self):
        result = validate_graded_lexicon("does-not-exist.tsv")
        self.assertFalse(result["ok"])
        self.assertIn("文件不存在", result["errors"][0])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.tsv"
            p.write_text("word\tipa\ncat\tkæt\n", encoding="utf-8")
            result = validate_graded_lexicon(str(p))
        self.assertFalse(result["ok"])
        self.assertIn("缺少列", result["errors"][0])

    def test_bundled_lexicon_is_valid_and_synced(self):
        root_lex = ROOT / "data" / "cijie_lexicon.tsv"
        pkg_lex = ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv"
        self.assertTrue(root_lex.exists())
        self.assertEqual(root_lex.read_bytes(), pkg_lex.read_bytes())
        result = validate_graded_lexicon(str(root_lex))
        self.assertTrue(result["ok"], result["errors"][:5])
        self.assertGreaterEqual(result["n_rows"], 3000)
        self.assertTrue(result["warnings"])  # 阶段不均衡应在警告中如实提示

    def test_cli_check_graded_lexicon(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lex.tsv"
            _write(p, [_row()])
            code, out, _ = run_cli("check-graded-lexicon", str(p), "--json")
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertTrue(data["ok"])
            self.assertEqual(data["n_rows"], 1)


if __name__ == "__main__":
    unittest.main()

