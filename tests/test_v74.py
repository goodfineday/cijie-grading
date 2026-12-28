"""v1.76.0 回归测试：高中学段义项/短语扩容、跨预设缺口队列、全层台账与文档一致性。"""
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
from cijie.senses_phrases_v174 import PHRASE_V174_ENTRIES, SENSE_V174_ENTRIES


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV174Data(unittest.TestCase):
    def test_version_metadata_and_module(self):
        self.assertEqual(cijie.__version__, "1.90.0")
        self.assertIn('version = "1.90.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.90.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.90.0")
        self.assertEqual(len(SENSE_V174_ENTRIES), 51)
        self.assertEqual(len(PHRASE_V174_ENTRIES), 80)

    def test_v174_entries_original_and_translated(self):
        entries = SENSE_V174_ENTRIES + PHRASE_V174_ENTRIES
        self.assertEqual(len(entries), 131)
        self.assertEqual(len({e["word"] for e in entries}), 40)
        self.assertTrue(all(e["origin"] == "cijie_original_ai_assisted_v1.74" for e in entries))
        self.assertTrue(all(e["synthetic"] is True and e["human_review"] is False for e in entries))
        self.assertTrue(all((e.get("meaning_zh") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_original") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_zh") or "").strip() for e in entries))
        for e in SENSE_V174_ENTRIES:
            self.assertIn(e["word"].lower(), e["example_original"].lower(), e["sense_id"])
        for e in PHRASE_V174_ENTRIES:
            self.assertIn(e["phrase"].lower(), e["example_original"].lower(), e["phrase"])
        self.assertEqual(len({e["example_original"] for e in entries}), 131)
        self.assertEqual(len({e["example_zh"] for e in entries}), 131)
        self.assertTrue(all(e["grade_band"] == "G6" for e in entries))

    def test_total_senses_phrases_and_cross_layer_uniqueness(self):
        from cijie.core_content import CORE_ENTRIES
        self.assertEqual(len(SENSE_ENTRIES), 1921)
        self.assertEqual(len(PHRASE_ENTRIES), 2614)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})
        self.assertEqual(Counter(r["grade_band"] for r in sp),
                         {"G1": 386, "G2": 623, "G3": 790, "G4": 879, "G5": 799, "G6": 861, "G7": 197})
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        self.assertEqual(len({r["example_original"] for r in sp}), 4535)
        existing = ({e["example_original"] for e in CORE_ENTRIES}
                    | {r["example_original"] for r in _rows(ROOT / "data" / "cijie_usage_notes.tsv")}
                    )
        new_examples = {e["example_original"] for e in SENSE_V174_ENTRIES + PHRASE_V174_ENTRIES}
        self.assertEqual(len(new_examples & existing), 0)
        combined = ([e["example_original"] for e in CORE_ENTRIES]
                    + [r["example_original"] for r in _rows(ROOT / "data" / "cijie_usage_notes.tsv")]
                    + [r["example_original"] for r in sp])
        self.assertGreaterEqual(len(set(combined)), 23034)

    def test_v174_words_actually_enter_senior_core_gap(self):
        gap = _json("reports/v1.18/preset_gap_queues_v176.json")["presets"]["senior_core"]
        # 新增词在 v1.74 之后应已不含于“全缺”优先队列；senior_core 总体缺口下降
        self.assertEqual(gap["gap_words"], 2385)
        self.assertGreater(len(gap["top_priority"]), 0)
        words_in_prio = {x["word"] for x in gap["top_priority"]}
        for w in ("especially", "development", "examination", "protection", "assessment"):
            if w in {e["word"] for e in SENSE_V174_ENTRIES}:
                self.assertNotIn(w, words_in_prio)


class TestV174Reports(unittest.TestCase):
    def test_depth_gap_and_cross_preset_queue(self):
        dp = _json("reports/v1.18/grade_depth_profile_v176.json")
        self.assertEqual(dp["version"], "1.76.0")
        by = {x["preset"]: x for x in dp["presets"]}
        self.assertEqual(len(by), 11)
        self.assertEqual((by["junior_core"]["usage_coverage_pct"], by["junior_core"]["sense_coverage_pct"],
                          by["junior_core"]["phrase_coverage_pct"], by["junior_core"]["topic_coverage_pct"]),
                         (100.0, 53.94, 62.06, 54.56))
        self.assertEqual((by["senior_basic"]["sense_coverage_pct"], by["senior_basic"]["phrase_coverage_pct"]), (39.8, 44.73))
        self.assertEqual((by["senior_core"]["usage_coverage_pct"], by["senior_core"]["sense_coverage_pct"],
                          by["senior_core"]["phrase_coverage_pct"]), (78.23, 35.17, 39.63))
        gap = _json("reports/v1.18/junior_gap_queue_v176.json")
        self.assertEqual((gap["gap_words"], gap["complete_words"], gap["complete_coverage_pct"]), (812, 756, 48.21))
        self.assertEqual((gap["missing_usage_words"], gap["missing_sense_words"], gap["missing_phrase_words"]), (0, 619, 561))
        self.assertIn("not used", gap["selection_basis"])
        pg = _json("reports/v1.18/preset_gap_queues_v176.json")
        self.assertEqual(pg["version"], "1.76.0")
        self.assertEqual(len(pg["presets"]), 11)
        self.assertEqual(pg["presets"]["senior_core"]["gap_words"], 2385)
        self.assertEqual(pg["presets"]["senior_basic"]["gap_words"], 1897)
        self.assertEqual(pg["presets"]["cet6_core"]["gap_words"], 4872)
        tsv = _rows(ROOT / "reports" / "v1.18" / "preset_gap_queues_v176.tsv")
        self.assertEqual(len(tsv), sum(v["gap_words"] for v in pg["presets"].values()))
        self.assertEqual(len({r["preset"] for r in tsv}), 11)

    def test_quality_audit_and_provenance(self):
        q = _json("reports/v1.18/quality_audit_v176.json")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 4535)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 4535)
        prov = _json("reports/v1.18/full_content_provenance_v176.json")
        self.assertEqual(prov["total_rows"], 23524)
        self.assertEqual({k: v["n"] for k, v in prov["by_layer"].items()},
                         {"core": 15753, "usage": 3145, "senses_phrases": 4535, "passages": 91})
        self.assertEqual(prov["unattributed_core"], 0)
        self.assertEqual(prov["unattributed_usage"], 0)
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v176.tsv")
        self.assertEqual(len(ledger), 23524)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))

    def test_review_and_honesty(self):
        rv = _json("reports/v1.18/ai_human_sim_review_v176.json")
        self.assertEqual(rv["sample_size"], 800)
        self.assertIs(rv["synthetic"], True)
        self.assertIs(rv["human_review"], False)
        self.assertAlmostEqual(rv["overall_mean"], 4.9916, places=6)
        self.assertAlmostEqual(rv["exact_cell_agreement_double_rated"], 0.9969, places=6)
        tr = _json("reports/v1.18/content_review_summary_v176.json")
        self.assertEqual(tr["total_items"], 23524)
        self.assertIs(tr["human_review"], False)
        ho = _json("reports/v1.18/holdout_eval_v176.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]["covered"], 52)
        self.assertEqual(ho["sets"]["academic_holdout"]["relevant_coverage"]["senior_core"]["covered"], 101)
        cat = _json("reports/v1.18/cat_eval_v176.json")
        self.assertIs(cat["synthetic"], True)
        self.assertIs(cat["real_evidence"], False)
        self.assertIs(cat["calibration_gate_demo"]["eligible"], False)

    def test_teacher_pack_and_dist(self):
        tp = _json("reports/v1.18/teacher_pack_review_v176.json")
        self.assertIs(tp["checks_ok"], True)
        self.assertIs(tp["synthetic"], True)
        self.assertIs(tp["human_review"], False)
        self.assertIs(tp["real_classroom_trial"], False)
        self.assertEqual(len(tp["packs"]), 2)
        for pack in tp["packs"]:
            self.assertEqual(len(pack["files"]), 7)
        m = _json("dist_data/cijie-1.90.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.90.0")
        self.assertEqual(m["counts"]["senses_phrases"], 4535)
        self.assertEqual(m["counts"]["usage_notes"], 3145)
        st = _json("dist_data/cijie-1.90.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.90.0")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 11082, "with_phrase": 12794, "with_usage": 23128})

    def test_docs_and_doc_consistency(self):
        for rel in ("docs/UPGRADE_NOTES_v1.75.md", "docs/GRADE_DEPTH_PROFILE_v1.75.md",
                    "docs/GRADE_GAP_QUEUES_v1.75.md", "docs/PROJECT_HEALTH_v1.75.md",
                    "docs/AI_EXPERT_PANEL_REVIEW_v1.75.md", "tests/test_v75.py", "scripts/rebuild_v176.py",
                    "scripts/preset_gap_queue_v176.py"):
            self.assertTrue((ROOT / rel).exists(), rel)
        script = ROOT / "scripts" / "doc_consistency_v176.py"
        spec = importlib.util.spec_from_file_location("doc_consistency_v176_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])


if __name__ == "__main__":
    unittest.main()
