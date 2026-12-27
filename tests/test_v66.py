"""v1.66.0 回归测试：中高频用法、义项短语、短文、AI 模拟双评、审校留痕与工具包。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.passages import EXTRA_TEXTS_V166, TEXTS
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_phrases_v166 import PHRASE_V166_ENTRIES, SENSE_V166_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]


def _json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(p: Path):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestV166Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.77.0")
        self.assertIn('version = "1.77.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.77.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertIn('"version": "1.77.0"', (ROOT / ".zenodo.json").read_text(encoding="utf-8"))

    def test_usage_expansion(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len(USAGE_NOTES), 3145)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertEqual(len(USAGE_BY_WORD), 2852)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3145)
        self.assertEqual(len({r["example_original"] for r in usage}), 3145)
        c = Counter(r["grade_band"] for r in usage)
        self.assertEqual(c, {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})
        for i in range(1, 5):
            src = ROOT / "sources" / "v1.66" / f"usage_new_0{i}.txt"
            self.assertTrue(src.exists())
            lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
            self.assertEqual(len(lines), 50)
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        sharp = [n for n in USAGE_BY_WORD["sharp"] if "enough" in (n.get("collocation", "") or "")]
        self.assertTrue(sharp)

    def test_senses_phrases_expansion(self):
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})
        self.assertEqual(len(SENSE_ENTRIES), 1921)
        self.assertEqual(len(PHRASE_ENTRIES), 2614)
        self.assertEqual(len(SENSE_V166_ENTRIES), 41)
        self.assertEqual(len(PHRASE_V166_ENTRIES), 40)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        self.assertEqual(len({r["example_original"] for r in sp}), 4535)

    def test_core_overrides_and_translations(self):
        core = _rows(ROOT / "data" / "cijie_core_content.tsv")
        self.assertEqual(len(core), 15753)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in core))
        self.assertEqual(len({r["example_zh"] for r in core}), 15753)
        self.assertEqual(len({r["example_original"] for r in core}), 15753)
        by = {r["word"].lower(): r for r in core}
        self.assertIn("旧时用语", by["ostler"]["meaning_zh"])
        self.assertIn("stone cistern", by["cistern"]["example_original"])
        self.assertIn("school play", by["excellently"]["example_original"])
        self.assertNotIn("handled the soup", by["excellently"]["example_original"])

    def test_passages(self):
        self.assertEqual(len(TEXTS), 91)
        self.assertEqual(len(EXTRA_TEXTS_V166), 14)
        self.assertEqual(Counter(t["grade_band"] for t in TEXTS), {f"G{i}": 13 for i in range(1, 8)})
        self.assertTrue(all(t.get("zh") for t in TEXTS))
        self.assertTrue(all(t.get("questions") for t in TEXTS))
        self.assertTrue(all(t.get("zh") and t.get("questions") and t.get("grade_band") for t in EXTRA_TEXTS_V166))
        ids = [t["id"] for t in TEXTS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_sources(self):
        sample = _json("sources/v1.66/semantic_sample.json")
        self.assertEqual(len(sample), 120)
        self.assertEqual(Counter(r["item_type"] for r in sample), {"core": 38, "usage": 38, "sense": 16, "phrase": 16, "passage": 12})
        for name in ("rater_a.json", "rater_b.json"):
            data = _json(f"sources/v1.66/{name}")
            self.assertEqual(len(data), 120)


class TestV166Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = _json("reports/v1.18/quality_audit_v166.json")
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.66.0")
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 2335)
        self.assertEqual(q["usage_layer"]["words_covered"], 2103)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2335)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3216)
        self.assertEqual(q["senses_phrases_layer"]["with_example_zh"], 3216)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 3216)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertIs(q["provenance"]["synthetic"], True)
        self.assertIs(q["provenance"]["human_review"], False)

    def test_semantic_double_review(self):
        rv = _json("reports/v1.18/ai_simulated_review_v166.json")
        self.assertIs(rv["synthetic"], True)
        self.assertIs(rv["human_review"], False)
        self.assertEqual(rv["sample_size"], 21304)
        self.assertEqual(rv["core"]["sample_size"], 15753)
        self.assertEqual(rv["usage"]["sample_size"], 2335)
        self.assertEqual(rv["senses_phrases"]["sample_size"], 3216)
        self.assertEqual(rv["core"]["failed"], 0)
        self.assertEqual(rv["usage"]["failed"], 0)
        self.assertEqual(rv["senses_phrases"]["failed"], 0)
        self.assertIn("not a human", rv.get("reviewer", ""))
        self.assertIn("不替代真人教师", rv.get("note", ""))

    def test_semantic_audit_and_gold(self):
        sa = _json("reports/v1.18/semantic_audit_v166.json")
        self.assertEqual(sa["version"], "1.66.0")
        self.assertIs(sa["synthetic"], True)
        self.assertIs(sa["human_review"], False)
        self.assertEqual(sa["reviewer_type"], "ai_simulated_teacher_dual")
        self.assertEqual(sa["rows"], 120)
        self.assertEqual(sa["below_5_count"], 4)
        self.assertAlmostEqual(sa["mean_overall"], 4.992, places=3)
        dual = sa["dual_rater"]
        self.assertEqual(dual["cells"], 480)
        self.assertAlmostEqual(dual["exact_agreement"], 0.9917, places=3)
        self.assertAlmostEqual(dual["pabak_all_cells"], 0.9833, places=3)
        self.assertTrue(all(sa["by_type"][k]["n"] == v for k, v in {"core": 38, "usage": 38, "sense": 16, "phrase": 16, "passage": 12}.items()))
        gold = _rows(ROOT / "data" / "cijie_semantic_gold_v166.tsv")
        self.assertEqual(len(gold), 120)
        self.assertTrue(all(r["human_review"] == "false" for r in gold))

    def test_content_quality(self):
        cq = _json("reports/v1.18/content_quality_v166.json")
        self.assertEqual(cq["version"], "1.66.0")
        self.assertEqual(cq["core_duplicate_examples"], 0)
        self.assertEqual(cq["usage_notes_entries"], 2335)
        self.assertEqual(cq["usage_notes_words"], 2103)
        cov = cq["usage_topn_coverage"]
        self.assertAlmostEqual(cov["2000"]["coverage"], 0.82, places=4)
        self.assertAlmostEqual(cov["3000"]["coverage"], 0.661, places=4)
        self.assertAlmostEqual(cov["5000"]["coverage"], 0.4162, places=4)
        self.assertEqual(cq["topic_rows"], 8830)
        self.assertEqual(cq["topic_words_tagged"], 8413)
        self.assertEqual(cq["passages_n"], 63)
        self.assertEqual(cq["passages_with_zh"], 63)
        self.assertEqual(cq["exact_duplicate_examples_all"], 0)
        self.assertEqual(cq["ngram8_repeated_instance_ratio"], 0.0015)
        self.assertEqual(cq["passages_by_band"], {f"G{i}": 9 for i in range(1, 8)})

    def test_passage_quality(self):
        pq = _json("reports/v1.18/passage_quality_v166.json")
        self.assertEqual(pq["version"], "1.66.0")
        self.assertTrue(pq["passed"])
        self.assertEqual(pq["passages"], 63)
        self.assertEqual(pq["by_band"]["G7"]["n"], 9)
        self.assertGreaterEqual(pq["lemma_known_ratio"], 0.99)
        self.assertIs(pq["synthetic"], True)
        self.assertIs(pq["human_review"], False)
        self.assertEqual(pq["problems"], [])
        self.assertEqual(pq["warnings"], [])

    def test_content_review_trail(self):
        summary = _json("reports/v1.18/content_review_summary_v166.json")
        self.assertIs(summary["synthetic"], True)
        self.assertIs(summary["human_review"], False)
        self.assertEqual(summary["reviewer_type"], "ai_simulated_teacher")
        self.assertEqual(summary["total_items"], 21367)
        self.assertEqual(summary["verdicts"], {"pass_rubric": 21367})
        self.assertEqual(summary["by_layer"], {"core": 15753, "usage": 2335, "senses_phrases": 3216, "passage": 63})
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v166.tsv")
        self.assertEqual(len(ledger), 21367)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        self.assertTrue(all(r["verdict"] == "pass_rubric" for r in ledger))

    def test_project_health_and_holdout(self):
        h = _json("reports/v1.18/project_health_v166.json")
        self.assertEqual(h["version"], "1.66.0")
        self.assertEqual(h["example_translations"]["core_with_example_zh"], 15753)
        self.assertEqual(h["example_translations"]["usage_with_example_zh"], 2335)
        self.assertIs(h["example_translations"]["audit_passed"], True)
        self.assertEqual(h["topics"]["n_rows"], 8830)
        self.assertEqual(h["topics"]["n_words"], 8413)
        self.assertEqual(h["version"], "1.66.0")
        self.assertTrue((ROOT / "docs" / "PROJECT_HEALTH_v1.66.md").exists())
        ho = _json("reports/v1.18/holdout_eval_v166.json")
        self.assertIs(ho["used_for_selection"], False)
        jc = ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]
        self.assertEqual(jc["covered"], 52)
        self.assertAlmostEqual(jc["coverage"], 0.65, places=4)

    def test_human_review_kit(self):
        kit = _json("reports/v1.18/human_review_kit_v166.json")
        self.assertEqual(kit["rows"], 120)
        self.assertEqual(kit["by_type"], {"core": 38, "usage": 38, "sense": 16, "phrase": 16, "passage": 12})
        self.assertIs(kit["note"].__class__, str)
        self.assertIn("空白", kit["note"])
        ws = _rows(ROOT / "reports" / "v1.18" / "human_review_worksheet_v166.tsv")
        self.assertEqual(len(ws), 120)
        # 尚未采集真人数据：任何评分、备注与评审人列必须为空
        cols = list(ws[0].keys())
        self.assertEqual(len(cols), 15)
        for col in cols[7:]:
            self.assertTrue(all((r.get(col) or "").strip() == "" for r in ws), col)

    def test_legal_and_docs(self):
        for rel in (
            "docs/UPGRADE_NOTES_v1.66.md",
            "docs/COMPLIANCE_AND_CONTENT_v1.66.md",
            "docs/CONTENT_REVIEW_TRAIL_v1.66.md",
            "docs/HUMAN_REVIEW_KIT_v1.66.md",
            "docs/PROVENANCE_v1.66.md",
            "docs/CONTENT_QUALITY_v1.66.md",
            "docs/legal/IP_COMPLIANCE_PACK_v1.66.md",
            "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.66.md",
            "docs/legal/LAWYER_REVIEW_BRIEF_v1.66.md",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)
        for rel, tokens in {
            "README.md": ["v1.77 当前版本", "3,145", "4,535", "91 篇", "4.9916", "23,524", "没有真实学生数据"],
            "docs/UPGRADE_NOTES_v1.66.md": ["1.66.0", "2,335", "3,216", "63", "AI 模拟", "不是真人"],
            "CHANGELOG.md": ["## [1.67.0]", "## [1.66.0]", "2,535", "3,295", "4.994"],
            "dist_data/cijie-1.66.0/NOTICE": ["1.66.0", "8,830"],
        }.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, text, (rel, tok))
        # 历史版本块不得被当前数字污染
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("8,829 行 / 8,412 词（53.40%）", readme)
        # 侵权红线词不得作为“同步/配套教材”宣传
        for rel in ("README.md", "docs/UPGRADE_NOTES_v1.66.md", "NOTICE"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("同步教材", text)
            self.assertNotIn("配套教材", text)
        self.assertNotIn("human_review\": true", (ROOT / "reports" / "v1.18" / "content_review_summary_v166.json").read_text(encoding="utf-8"))

    def test_doc_consistency(self):
        script = ROOT / "scripts" / "doc_consistency_v176.py"
        self.assertTrue(script.exists())
        # 直接运行检查（快）
        import subprocess, sys
        r = subprocess.run([sys.executable, str(script)], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])

    def test_dist_contract(self):
        dist = ROOT / "dist_data" / "cijie-1.66.0"
        manifest = _json("dist_data/cijie-1.66.0/manifest.json")
        self.assertEqual(manifest["lexicon_version"], "1.66.0")
        counts = manifest["counts"]
        self.assertEqual(counts["lexicon"], 15753)
        self.assertEqual(counts["core_content"], 15753)
        self.assertEqual(counts["senses_phrases"], 3216)
        self.assertEqual(counts["word_topics"], 8830)
        self.assertEqual(counts["usage_notes"], 2335)
        self.assertEqual(counts["content_provenance"], 15753)
        self.assertTrue((dist / "NOTICE").exists())
        st = _json("dist_data/cijie-1.66.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.66.0")
        self.assertEqual(st["totals"]["presets"], 11)
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual(st["totals"]["with_core"], 31100)
        self.assertEqual(st["totals"]["with_sense"], 7881)
        self.assertEqual(st["totals"]["with_phrase"], 5726)
        self.assertEqual(st["totals"]["with_usage"], 17585)


if __name__ == "__main__":
    unittest.main()
