"""v1.73.0 回归测试：junior_core 义项/短语双扩容、译文唯一性与全层质量收口。"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import cijie
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_phrases_v172 import PHRASE_V172_ENTRIES, SENSE_V172_ENTRIES


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV172Data(unittest.TestCase):
    def test_version_metadata_and_module(self):
        self.assertEqual(cijie.__version__, "1.73.0")
        self.assertIn('version = "1.73.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.73.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.73.0")
        self.assertEqual(len(SENSE_V172_ENTRIES), 144)
        self.assertEqual(len(PHRASE_V172_ENTRIES), 242)

    def test_v173_entries_original_and_translated(self):
        entries = SENSE_V172_ENTRIES + PHRASE_V172_ENTRIES
        self.assertEqual(len(entries), 386)
        self.assertEqual(len({e["word"] for e in entries}), 121)
        self.assertTrue(all(e["origin"] == "cijie_original_ai_assisted_v1.72" for e in entries))
        self.assertTrue(all(e["synthetic"] is True and e["human_review"] is False for e in entries))
        self.assertTrue(all((e.get("meaning_zh") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_original") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_zh") or "").strip() for e in entries))
        # 每条英文例句必须命中词头；短语必须命中短语文本（大小写不敏感）
        for e in SENSE_V172_ENTRIES:
            self.assertIn(e["word"].lower(), e["example_original"].lower(), e["sense_id"])
        for e in PHRASE_V172_ENTRIES:
            # 短语例句允许时态/冠词等自然屈折（如 ride → rode），但必须命中词头词干
            self.assertIn(e["word"].lower()[:4], e["example_original"].lower(), e["phrase"])
        # 新增内部英文例句与中文译文均唯一
        self.assertEqual(len({e["example_original"] for e in entries}), 386)
        self.assertEqual(len({e["example_zh"] for e in entries}), 386)

    def test_total_senses_phrases_and_cross_layer_uniqueness(self):
        from cijie.core_content import CORE_ENTRIES
        self.assertEqual(len(SENSE_ENTRIES), 1761)
        self.assertEqual(len(PHRASE_ENTRIES), 2392)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4153)
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4153)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1761, "phrase": 2392})
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4153)
        self.assertEqual(len({r["example_original"] for r in sp}), 4153)
        # 跨层例句不重复（核心 + 义项 + 短语）
        combined = [e["example_original"] for e in CORE_ENTRIES] + [e["example_original"] for e in SENSE_ENTRIES] + [e["example_original"] for e in PHRASE_ENTRIES]
        self.assertEqual(len(set(combined)), len(combined))
        # 包内译文表与 data/ 的 TSV 对应（按 id 对齐，逐条一致）
        zh = _rows(ROOT / "src" / "cijie" / "data" / "cijie_senses_phrases_zh.tsv")
        self.assertEqual(len(zh), 4153)
        self.assertEqual({r["id"]: r["example_zh"] for r in zh}, {r["id"]: r["example_zh"] for r in sp})
        self.assertTrue(all(r["origin"].startswith("cijie_original_ai_assisted_v1.") for r in zh))
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in zh))


class TestV172Reports(unittest.TestCase):
    def test_quality_and_audit(self):
        q = _json("reports/v1.18/quality_audit_v173.json")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 4153)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        cq = _json("reports/v1.18/content_quality_v173.json")
        self.assertEqual((cq["counts"]["senses"], cq["counts"]["phrases"]), (1761, 2392))
        self.assertEqual(cq["counts"]["usage"], 3085)
        self.assertEqual(cq["counts"]["usage_words"], 2822)

    def test_depth_gap_and_provenance(self):
        dp = _json("reports/v1.18/grade_depth_profile_v173.json")
        jc = next(x for x in dp["presets"] if x["preset"] == "junior_core")
        self.assertEqual((jc["usage_coverage_pct"], jc["sense_coverage_pct"], jc["phrase_coverage_pct"], jc["topic_coverage_pct"]),
                         (100.0, 51.22, 58.28, 54.56))
        gap = _json("reports/v1.18/junior_gap_queue_v173.json")
        self.assertEqual(gap["gap_words"], 1102)
        self.assertEqual(gap["complete_words"], 698)
        self.assertEqual(gap["complete_coverage_pct"], 38.78)
        self.assertEqual(gap["missing_usage_words"], 0)
        self.assertEqual(gap["missing_sense_words"], 878)
        self.assertEqual(gap["missing_phrase_words"], 751)
        self.assertIn("not used", gap["selection_basis"])
        prov = _json("reports/v1.18/full_content_provenance_v173.json")
        self.assertEqual(prov["total_rows"], 23082)
        self.assertEqual({k: v["n"] for k, v in prov["by_layer"].items()},
                         {"core": 15753, "usage": 3085, "senses_phrases": 4153, "passages": 91})

    def test_review_and_honesty(self):
        rv = _json("reports/v1.18/ai_human_sim_review_v173.json")
        self.assertEqual(rv["sample_size"], 500)
        self.assertIs(rv["synthetic"], True)
        self.assertIs(rv["human_review"], False)
        self.assertAlmostEqual(rv["overall_mean"], 4.9835, places=6)
        tr = _json("reports/v1.18/content_review_summary_v173.json")
        self.assertEqual(tr["total_items"], 23082)
        self.assertIs(tr["human_review"], False)
        ho = _json("reports/v1.18/holdout_eval_v173.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]["covered"], 52)

    def test_dist_and_stage_packs(self):
        m = _json("dist_data/cijie-1.73.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.73.0")
        self.assertEqual(m["counts"]["senses_phrases"], 4153)
        st = _json("dist_data/cijie-1.73.0/stage_packs/manifest.json")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 10307, "with_phrase": 11716, "with_usage": 22973})

    def test_doc_consistency_and_rebuild(self):
        self.assertTrue((ROOT / "scripts" / "rebuild_v173.py").exists())
        script = ROOT / "scripts" / "doc_consistency_v173.py"
        spec = importlib.util.spec_from_file_location("doc_consistency_v173_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])


if __name__ == "__main__":
    unittest.main()

