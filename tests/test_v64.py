"""v1.64 回归测试：用法/义项译文扩容、话题索引、分级短文、审校留痕与工程一致性。"""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD
from cijie.passages import PASSAGE_ZH, TEXTS, build_passages
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]


def _rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV164Data(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.78.0")
        self.assertIn('version = "1.78.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def test_core_translations(self):
        core = _rows(ROOT / "data" / "cijie_core_content.tsv")
        self.assertEqual(len(core), 15753)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in core))
        self.assertEqual(len({r["example_zh"] for r in core}), 15753)
        self.assertEqual(len({r["example_original"] for r in core}), 15753)
        self.assertEqual(CORE_BY_WORD["center"]["example_original"], "The clock in the center of the hall keeps good time.")
        self.assertEqual(CORE_BY_WORD["center"]["example_zh"], "大厅正中的那座钟走得很准。")

    def test_senses_phrases_translations(self):
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})

    def test_usage_expansion(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len(usage), len(USAGE_NOTES))
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertEqual(len(USAGE_BY_WORD), 2852)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3145)
        self.assertEqual(len({r["example_original"] for r in usage}), 3145)
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        cq = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v164.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(cq["usage_top2000_coverage"], 0.80)

    def test_topic_index(self):
        topics = _rows(ROOT / "data" / "cijie_word_topics.tsv")
        words = {r["word"].lower() for r in topics if r.get("word")}
        self.assertEqual(len(topics), 9314)
        self.assertEqual(len(words), 8848)
        self.assertGreaterEqual(len(words) / 15753, 0.52)
        self.assertIn("supplemental_topics", (ROOT / "src" / "cijie" / "curriculum_topics_v164.py").read_text(encoding="utf-8"))
        self.assertIn("curriculum_topics_v164", (ROOT / "scripts" / "build_topic_index_v140.py").read_text(encoding="utf-8"))
        from cijie.curriculum_topics import topics_for_word
        self.assertIsInstance(topics_for_word("apple"), list)

    def test_passages(self):
        self.assertEqual(len(TEXTS), 91)
        self.assertEqual(Counter(t["grade_band"] for t in TEXTS), {f"G{i}": 13 for i in range(1, 8)})
        self.assertEqual(len(PASSAGE_ZH), 18)
        self.assertEqual(sum(1 for t in TEXTS if t.get("grade_band") == "G1" and t.get("zh")), 13)
        self.assertTrue(all(t.get("zh") for t in TEXTS))
        self.assertTrue(all(t.get("questions") for t in TEXTS))
        with tempfile.TemporaryDirectory() as td:
            res = build_passages(td, ROOT / "data" / "cijie_lexicon.tsv", grade_band="G1")
            self.assertEqual(res["n_texts"], 13)
            manifest = json.loads((Path(td) / "manifest.json").read_text(encoding="utf-8")) if (Path(td) / "manifest.json").exists() else res
            self.assertIn("items", manifest if "items" in manifest else res)


class TestV164Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v164.json").read_text(encoding="utf-8"))
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.64.0")
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["core_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["core_layer"]["duplicate_zh_n"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 1875)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 1875)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3046)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 3046)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)

    def test_review_trail(self):
        summary = json.loads((ROOT / "reports" / "v1.18" / "content_review_summary_v164.json").read_text(encoding="utf-8"))
        self.assertTrue(summary["synthetic"])
        self.assertFalse(summary["human_review"])
        self.assertEqual(summary["reviewer_type"], "ai_simulated_teacher")
        self.assertEqual(summary["total_items"], 20709)
        self.assertEqual(summary["verdicts"], {"pass_rubric": 20709})
        self.assertEqual(summary["by_layer"], {"core": 15753, "usage": 1875, "senses_phrases": 3046, "passage": 35})
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v164.tsv")
        self.assertEqual(len(ledger), 20709)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        self.assertTrue(all(r["verdict"] == "pass_rubric" for r in ledger))

    def test_content_quality_and_health(self):
        cq = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v164.json").read_text(encoding="utf-8"))
        self.assertEqual(cq["version"], "1.64.0")
        self.assertEqual(cq["core_duplicate_examples"], 0)
        self.assertEqual(cq["usage_notes_entries"], 1875)
        self.assertEqual(cq["topic_rows"], 8767)
        self.assertEqual(cq["passages_n"], 35)
        h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v164.json").read_text(encoding="utf-8"))
        self.assertEqual(h["version"], "1.64.0")
        self.assertEqual(h["example_translations"]["core_with_example_zh"], 15753)
        self.assertEqual(h["example_translations"]["usage_with_example_zh"], 1875)
        self.assertTrue(h["example_translations"]["audit_passed"])
        self.assertEqual(h["topics"]["n_rows"], 8767)
        self.assertTrue(Path(ROOT / h.get("out", "docs/PROJECT_HEALTH_v1.64.md")).exists() or (ROOT / "docs" / "PROJECT_HEALTH_v1.64.md").exists())

    def test_data_contract_and_stage_packs(self):
        dist = ROOT / "dist_data" / "cijie-1.64.0"
        if not (dist / "manifest.json").exists():
            self.skipTest("历史 v1.64 数据契约是本地构建产物；当前契约由 dist_data/cijie-1.65.0 验证")
        manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], "1.64.0")
        counts = manifest["counts"]
        self.assertEqual((counts["usage_notes"], counts["word_topics"], counts["senses_phrases"]), (1875, 8767, 3046))
        self.assertEqual(manifest["counts"]["core_content"], 15753)
        st = json.loads((dist / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(st["version"], "1.64.0")
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual(st["totals"]["with_usage"], 15002)

    def test_docs(self):
        checks = {
            "docs/UPGRADE_NOTES_v1.64.md": ["1.64.0", "15,753", "1,875", "3,046", "52.99%", "35 篇", "不是真人"],
            "docs/CONTENT_REVIEW_TRAIL_v1.64.md": ["20,709", "synthetic=true", "human_review=false", "不是真人审校"],
            "docs/HUMAN_PILOT_PROTOCOL_v1.64.md": ["尚未执行", "知情同意", "ICC"],
            "docs/COMPLIANCE_AND_CONTENT_v1.64.md": ["不是律师意见", "不宣称绝对零法律风险", "IPA"],
            "docs/PROJECT_HEALTH_v1.64.md": ["v1.64", "15,753", "8,767"],
            "reports/v1.18/RELEASE_REPORT_v1.64.0.md": ["1.64.0", "20,709"],
        }
        for rel, tokens in checks.items():
            p = ROOT / rel
            self.assertTrue(p.exists(), rel)
            text = p.read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, text, (rel, tok))


if __name__ == "__main__":
    unittest.main()
