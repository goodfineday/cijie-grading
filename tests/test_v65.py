"""v1.65 回归测试：可复现性、高学段深度、独立验证与法律权属材料包。"""

from __future__ import annotations

import csv
import importlib.util
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.curriculum_topics import topics_for_word
from cijie.holdout_probes_v165 import HOLDOUT_NOTE, HOLDOUT_PROBES_V165
from cijie.passages import PASSAGE_ZH, TEXTS, build_passages
from cijie.passages_v165 import EXTRA_TEXTS_V165
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_phrases_v165 import PHRASE_V165_ENTRIES, SENSE_V165_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]


def _rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class TestV165Data(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.92.0")
        self.assertIn('version = "1.92.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("1.92.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertIn("1.92.0", (ROOT / ".zenodo.json").read_text(encoding="utf-8"))

    def test_core_and_translations(self):
        core = _rows(ROOT / "data" / "cijie_core_content.tsv")
        self.assertEqual(len(core), 15753)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in core))
        self.assertEqual(len({r["example_zh"] for r in core}), 15753)
        self.assertEqual(len({r["example_original"] for r in core}), 15753)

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
        self.assertEqual(Counter(r["grade_band"] for r in usage),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})

    def test_senses_phrases_expansion(self):
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        self.assertEqual(len(SENSE_ENTRIES), 1921)
        self.assertEqual(len(PHRASE_ENTRIES), 2614)
        self.assertEqual(len(SENSE_V165_ENTRIES), 41)
        self.assertEqual(len(PHRASE_V165_ENTRIES), 60)
        self.assertTrue(all(e.get("example_zh") and e.get("synthetic") is True and e.get("human_review") is False
                            for e in SENSE_V165_ENTRIES + PHRASE_V165_ENTRIES))
        self.assertEqual(Counter(r["grade_band"] for r in sp),
                         {"G1": 386, "G2": 623, "G3": 790, "G4": 879, "G5": 799, "G6": 861, "G7": 197})
        by_id = {r["id"]: r for r in sp}
        self.assertIn("自行车", by_id["phrase.0203"]["example_zh"])
        self.assertNotIn("新车", by_id["phrase.0203"]["example_zh"])

    def test_topic_index_and_runtime(self):
        topics = _rows(ROOT / "data" / "cijie_word_topics.tsv")
        words = {r["word"].lower() for r in topics if r.get("word")}
        self.assertEqual(len(topics), 9314)
        self.assertEqual(len(words), 8848)
        as_map: dict[str, list[str]] = {}
        for r in topics:
            as_map.setdefault(r["word"].lower(), []).append(r["topic"])
        self.assertEqual(topics_for_word("badminton"), ["body_sports"])
        self.assertEqual(topics_for_word("usually"), [])
        self.assertEqual(topics_for_word("cellist"), ["art_music"])
        self.assertEqual(topics_for_word("costal"), ["body_sports"])
        self.assertIn("animals_plants", topics_for_word("forest"))
        self.assertIn("academic_inquiry", topics_for_word("research"))
        self.assertEqual(sorted(topics_for_word("research")), sorted(as_map["research"]))

    def test_passages(self):
        self.assertEqual(len(TEXTS), 91)
        self.assertEqual(len(EXTRA_TEXTS_V165), 14)
        self.assertEqual(Counter(t["grade_band"] for t in TEXTS), {f"G{i}": 13 for i in range(1, 8)})
        self.assertTrue(all(t.get("zh") for t in TEXTS))
        self.assertTrue(all(t.get("questions") for t in TEXTS))
        self.assertTrue(all(t.get("zh") for t in EXTRA_TEXTS_V165))
        self.assertTrue(all(t.get("questions") for t in EXTRA_TEXTS_V165))
        self.assertTrue(all(t.get("grade_band") for t in EXTRA_TEXTS_V165))
        with tempfile.TemporaryDirectory() as td:
            res = build_passages(td, ROOT / "data" / "cijie_lexicon.tsv", grade_band="G1")
            self.assertEqual(res["n_texts"], 13)

    def test_holdout_probes(self):
        self.assertEqual(set(HOLDOUT_PROBES_V165), {"primary_holdout", "junior_holdout", "academic_holdout"})
        self.assertEqual({k: len(v) for k, v in HOLDOUT_PROBES_V165.items()},
                         {"primary_holdout": 60, "junior_holdout": 80, "academic_holdout": 103})
        self.assertIn("AI 辅助", HOLDOUT_NOTE)
        self.assertIn("不是官方课标", HOLDOUT_NOTE)

    def test_sources(self):
        s164 = ROOT / "sources" / "v1.64"
        self.assertGreaterEqual(sum(1 for p in s164.rglob("*") if p.is_file()), 41)
        self.assertEqual(len(_rows(s164 / "usage_base_1311.tsv")), 1311)
        for i in range(1, 5):
            self.assertTrue((ROOT / "sources" / "v1.65" / f"usage_new_0{i}.txt").exists())
        sample = _json("sources/v1.65/semantic_sample.json")
        self.assertEqual(len(sample), 42)


class TestV165Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = _json("reports/v1.18/quality_audit_v165.json")
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.65.0")
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 2135)
        self.assertEqual(q["usage_layer"]["words_covered"], 1903)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2135)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3146)
        self.assertEqual(q["senses_phrases_layer"]["with_example_zh"], 3146)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 3146)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertIs(q["provenance"]["synthetic"], True)
        self.assertIs(q["provenance"]["human_review"], False)

    def test_ai_simulated_review(self):
        rv = _json("reports/v1.18/ai_simulated_review_v165.json")
        self.assertIs(rv["synthetic"], True)
        self.assertIs(rv["human_review"], False)
        self.assertEqual(rv["sample_size"], 21034)
        self.assertEqual(rv["core"]["failed"], 0)
        self.assertEqual(rv["usage"]["failed"], 0)
        self.assertEqual(rv["senses_phrases"]["failed"], 0)
        self.assertIn("not a human", rv.get("reviewer", ""))
        self.assertIn("不替代真人教师", rv.get("note", ""))

    def test_review_trail(self):
        summary = _json("reports/v1.18/content_review_summary_v165.json")
        self.assertIs(summary["synthetic"], True)
        self.assertIs(summary["human_review"], False)
        self.assertEqual(summary["reviewer_type"], "ai_simulated_teacher")
        self.assertEqual(summary["total_items"], 21083)
        self.assertEqual(summary["verdicts"], {"pass_rubric": 21083})
        self.assertEqual(summary["by_layer"], {"core": 15753, "usage": 2135, "senses_phrases": 3146, "passage": 49})
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v165.tsv")
        self.assertEqual(len(ledger), 21083)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        self.assertTrue(all(r["verdict"] == "pass_rubric" for r in ledger))

    def test_content_quality_and_health(self):
        cq = _json("reports/v1.18/content_quality_v165.json")
        self.assertEqual(cq["version"], "1.65.0")
        self.assertEqual(cq["core_duplicate_examples"], 0)
        self.assertEqual(cq["usage_notes_entries"], 2135)
        self.assertEqual(cq["usage_notes_words"], 1903)
        self.assertGreaterEqual(cq["usage_top2000_coverage"], 0.82)
        self.assertEqual(cq["topic_rows"], 8829)
        self.assertEqual(cq["topic_words_tagged"], 8412)
        self.assertEqual(cq["passages_n"], 49)
        self.assertEqual(cq["passages_with_zh"], 49)
        self.assertEqual(cq["exact_duplicate_examples_all"], 0)
        self.assertEqual(cq["passages_by_band"], {f"G{i}": 7 for i in range(1, 8)})
        h = _json("reports/v1.18/project_health_v165.json")
        self.assertEqual(h["version"], "1.65.0")
        self.assertEqual(h["example_translations"]["core_with_example_zh"], 15753)
        self.assertEqual(h["example_translations"]["usage_with_example_zh"], 2135)
        self.assertIs(h["example_translations"]["audit_passed"], True)
        self.assertEqual(h["topics"]["n_rows"], 8829)
        self.assertEqual(h["topics"]["n_words"], 8412)
        self.assertTrue((ROOT / "docs" / "PROJECT_HEALTH_v1.65.md").exists())

    def test_holdout_eval(self):
        ho = _json("reports/v1.18/holdout_eval_v165.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["original_probe_overlap"], {"primary_holdout": 0, "junior_holdout": 0, "academic_holdout": 0})
        sets = ho["sets"]
        self.assertEqual(sets["primary_holdout"]["relevant_coverage"]["primary_core"]["covered"], 60)
        jc = sets["junior_holdout"]["relevant_coverage"]["junior_core"]
        self.assertEqual(jc["covered"], 52)
        self.assertAlmostEqual(jc["coverage"], 0.65, places=4)
        sc = sets["academic_holdout"]["relevant_coverage"]["senior_core"]
        self.assertEqual(sc["covered"], 101)
        self.assertAlmostEqual(sc["coverage"], 0.9806, places=4)
        self.assertEqual(sets["academic_holdout"]["relevant_coverage"]["cet4_core"]["coverage"], 1.0)
        self.assertEqual(sets["academic_holdout"]["relevant_coverage"]["cet6_core"]["coverage"], 1.0)

    def test_topic_precision(self):
        tp = _json("reports/v1.18/topic_precision_v165.json")
        gs = tp["gold_sample"]
        self.assertEqual(gs["rows"], 98)
        self.assertEqual(gs["primary_present_accuracy"], 1.0)
        self.assertEqual(gs["negative_specificity"], 1.0)
        self.assertEqual(gs["override_exact_accuracy"], 1.0)
        self.assertIs(gs["synthetic"], True)
        self.assertIs(gs["human_review"], False)
        self.assertEqual(len(_rows(ROOT / "data" / "cijie_topic_gold_v165.tsv")), 98)

    def test_semantic_audit(self):
        sa = _json("reports/v1.18/semantic_audit_v165.json")
        self.assertEqual(sa["rows"], 42)
        self.assertAlmostEqual(sa["mean_overall"], 4.982, places=3)
        self.assertEqual(sa["below_5_count"], 3)
        self.assertIs(sa["synthetic"], True)
        self.assertIs(sa["human_review"], False)
        self.assertEqual(sa["reviewer_type"], "ai_simulated_teacher")
        for k in ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5"):
            self.assertGreaterEqual(sa["mean_scores"][k], 4.9)
        self.assertEqual(len(_rows(ROOT / "data" / "cijie_semantic_gold_v165.tsv")), 42)

    def test_passage_quality(self):
        pq = _json("reports/v1.18/passage_quality_v165.json")
        self.assertIs(pq["passed"], True)
        self.assertEqual(pq["passages"], 49)
        self.assertIs(pq["synthetic"], True)
        self.assertEqual(pq["repeated_5_or_8_grams"], 3)
        self.assertEqual(pq["problems"], [])
        self.assertGreaterEqual(pq["lemma_known_ratio"], 0.97)

    def test_docs_and_doc_consistency(self):
        checks = {
            "docs/UPGRADE_NOTES_v1.65.md": ["1.65.0", "2,135", "3,146", "49 篇", "65.0%", "4.982", "不是真人", "不宣称绝对零法律风险"],
            "docs/CONTENT_REVIEW_TRAIL_v1.65.md": ["21,083", "synthetic=true", "human_review=false", "不是真人审校"],
            "docs/COMPLIANCE_AND_CONTENT_v1.65.md": ["不是律师意见", "不宣称绝对零法律风险", "IPA", "软件著作权", "商标", "未提交"],
            "reports/v1.18/RELEASE_REPORT_v1.65.0.md": ["1.65.0", "21,083", "65.0%", "没有真实学生数据"],
            "docs/legal/IP_COMPLIANCE_PACK_v1.65.md": ["待提交", "律师", "软件著作权", "商标"],
            "docs/legal/LAWYER_REVIEW_BRIEF_v1.65.md": ["可版权性", "商标", "未成年人数据"],
            "docs/legal/SOFTWARE_COPYRIGHT_DRAFT_v1.65.md": ["V1.65.0", "未提交", "权利人"],
            "docs/legal/TRADEMARK_AND_BRAND_NOTES_v1.65.md": ["未申请", "第 9 类", "第 41 类", "第 42 类"],
            "docs/legal/PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md": ["不满 14 周岁", "监护人", "最小必要"],
            "docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md": ["监护人", "自愿", "撤回"],
            "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.65.md": ["synthetic=true", "human_review=false", "AI 辅助"],
        }
        for rel, tokens in checks.items():
            p = ROOT / rel
            self.assertTrue(p.exists(), rel)
            text = p.read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, text, (rel, tok))
        spec = importlib.util.spec_from_file_location("doc_consistency_v176", ROOT / "scripts" / "doc_consistency_v176.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])

    def test_data_contract_and_stage_packs(self):
        dist = ROOT / "dist_data" / "cijie-1.67.0"
        if not (dist / "manifest.json").exists():
            self.skipTest("dist_data/cijie-1.67.0 未构建（CI 可先运行 scripts/rebuild_v166.py）")
        manifest = _json("dist_data/cijie-1.67.0/manifest.json")
        self.assertEqual(manifest["lexicon_version"], "1.67.0")
        counts = manifest["counts"]
        self.assertEqual((counts["usage_notes"], counts["word_topics"], counts["senses_phrases"]),
                         (2535, 9166, 3295))
        self.assertEqual(counts["core_content"], 15753)
        self.assertEqual(counts["words_tagged"], 8744)
        st = _json("dist_data/cijie-1.67.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.67.0")
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual(st["totals"]["with_sense"], 7993)
        self.assertEqual(st["totals"]["with_phrase"], 5828)
        self.assertEqual(st["totals"]["with_usage"], 19071)

    def test_overclaim_guard(self):
        banned = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险", "已完全确权", "初中覆盖 100%"]
        for rel in ("README.md", "docs/COMPLIANCE_AND_CONTENT_v1.65.md", "reports/v1.18/RELEASE_REPORT_v1.65.0.md"):
            for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
                if line.startswith("> **v1.") and "历史" in line:
                    continue
                if "不宣称" in line or "不得" in line or "不能宣称" in line:
                    continue
                for b in banned:
                    self.assertNotIn(b, line, (rel, i, b))


if __name__ == "__main__":
    unittest.main()
