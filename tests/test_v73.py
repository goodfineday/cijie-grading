"""v1.73.0 回归测试：义项/短语再扩容、可交互 CAT 原型、全层质量与文档一致性。"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import cijie
from cijie.cat_runtime_v173 import build_item_bank, session_status, start_session, submit_answer
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_phrases_v173 import PHRASE_V173_ENTRIES, SENSE_V173_ENTRIES


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV173Data(unittest.TestCase):
    def test_version_metadata_and_module(self):
        self.assertEqual(cijie.__version__, "1.73.0")
        self.assertIn('version = "1.73.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.73.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.73.0")
        self.assertEqual(len(SENSE_V173_ENTRIES), 99)
        self.assertEqual(len(PHRASE_V173_ENTRIES), 170)

    def test_v173_entries_original_and_translated(self):
        entries = SENSE_V173_ENTRIES + PHRASE_V173_ENTRIES
        self.assertEqual(len(entries), 269)
        self.assertEqual(len({e["word"] for e in entries}), 85)
        self.assertTrue(all(e["origin"] == "cijie_original_ai_assisted_v1.73" for e in entries))
        self.assertTrue(all(e["synthetic"] is True and e["human_review"] is False for e in entries))
        self.assertTrue(all((e.get("meaning_zh") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_original") or "").strip() for e in entries))
        self.assertTrue(all((e.get("example_zh") or "").strip() for e in entries))
        for e in SENSE_V173_ENTRIES:
            self.assertIn(e["word"].lower(), e["example_original"].lower(), e["sense_id"])
        # 新增内部英文例句与中文译文均唯一
        self.assertEqual(len({e["example_original"] for e in entries}), 269)
        self.assertEqual(len({e["example_zh"] for e in entries}), 269)

    def test_total_senses_phrases_and_cross_layer_uniqueness(self):
        from cijie.core_content import CORE_ENTRIES
        self.assertEqual(len(SENSE_ENTRIES), 1761)
        self.assertEqual(len(PHRASE_ENTRIES), 2392)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4153)
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4153)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1761, "phrase": 2392})
        self.assertEqual(Counter(r["grade_band"] for r in sp),
                         {"G1": 386, "G2": 623, "G3": 790, "G4": 818, "G5": 744, "G6": 638, "G7": 154})
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4153)
        self.assertEqual(len({r["example_original"] for r in sp}), 4153)
        combined = ([e["example_original"] for e in CORE_ENTRIES]
                    + [e["example_original"] for e in SENSE_ENTRIES]
                    + [e["example_original"] for e in PHRASE_ENTRIES])
        self.assertEqual(len(set(combined)), len(combined))
        zh = _rows(ROOT / "src" / "cijie" / "data" / "cijie_senses_phrases_zh.tsv")
        self.assertEqual(len(zh), 4153)
        self.assertEqual({r["id"]: r["example_zh"] for r in zh}, {r["id"]: r["example_zh"] for r in sp})


class TestV173Cat(unittest.TestCase):
    def test_item_bank_is_deterministic_and_labelled_synthetic(self):
        a = build_item_bank()
        b = build_item_bank()
        self.assertEqual(a["n_items"], 120)
        self.assertEqual(a["items"], b["items"])
        self.assertIs(a["synthetic_parameters"], True)
        self.assertIs(a["real_evidence"], False)
        grades = {it["grade_band"] for it in a["items"]}
        self.assertTrue({"G1", "G3", "G5", "G6"}.issubset(grades))
        for it in a["items"]:
            self.assertEqual(len(it["options"]), 4)
            self.assertEqual(len(set(it["options"])), 4)
            self.assertTrue(0 <= it["answer_index"] < 4)
            self.assertTrue(0.8 <= it["a"] <= 1.6)
            self.assertTrue(-2.2 <= it["b"] <= 2.2)

    def test_session_flow_and_validation(self):
        out = start_session(max_items=4, min_items=2, se_target=0.01, seed=20261273, session_id="cat-test-1")
        self.assertEqual(out["summary"]["synthetic_parameters"], True)
        self.assertEqual(out["summary"]["real_evidence"], False)
        self.assertEqual(out["question"]["item_id"], out["state"]["current_item_id"])
        state = out["state"]
        answered = 0
        while not state["completed"]:
            qid = state["current_item_id"]
            res = submit_answer(state, qid, 0)
            state = res["state"]
            answered += 1
            self.assertLessEqual(answered, 4)
        self.assertEqual(answered, 4)
        self.assertEqual(state["stop_reason"], "max_items")
        self.assertEqual(session_status(state)["summary"]["answered"], 4)
        with self.assertRaises(ValueError):
            submit_answer(state, "dummy", 0)
        with self.assertRaises(ValueError):
            submit_answer(out["state"], "wrong-item", 0)

    def test_cli_cat_roundtrip(self):
        from cijie import cli
        with tempfile.TemporaryDirectory() as td:
            st = Path(td) / "cat.json"
            buf = StringIO()
            with redirect_stdout(buf):
                rc = cli.main(["cat", "start", "--state", str(st), "--max-items", "4", "--min-items", "2", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(st.read_text(encoding="utf-8"))
            qid = data["state"]["current_item_id"]
            with redirect_stdout(StringIO()):
                rc = cli.main(["cat", "answer", "--state", str(st), "--item", qid, "--choice", "1", "--json"])
            self.assertEqual(rc, 0)
            with redirect_stdout(StringIO()):
                rc = cli.main(["cat", "status", "--state", str(st), "--json"])
            self.assertEqual(rc, 0)


class TestV173Reports(unittest.TestCase):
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
        tp = _json("reports/v1.18/teacher_pack_review_v173.json")
        self.assertIs(tp["checks_ok"], True)
        self.assertIs(tp["real_classroom_trial"], False)
        panel = _json("reports/v1.18/ai_expert_panel_v173.json")
        self.assertIs(panel["synthetic"], True)
        self.assertEqual(panel["overall"]["readiness_stage"], "research_prototype_pre_pilot")

    def test_dist_and_stage_packs(self):
        m = _json("dist_data/cijie-1.73.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.73.0")
        self.assertEqual(m["counts"]["senses_phrases"], 4153)
        st = _json("dist_data/cijie-1.73.0/stage_packs/manifest.json")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 10307, "with_phrase": 11716, "with_usage": 22973})

    def test_docs_and_doc_consistency(self):
        for rel in ("docs/UPGRADE_NOTES_v1.73.md", "docs/GRADE_DEPTH_PROFILE_v1.73.md",
                    "docs/PROJECT_HEALTH_v1.73.md", "docs/AI_EXPERT_PANEL_REVIEW_v1.73.md",
                    "tests/test_v73.py", "scripts/rebuild_v173.py"):
            self.assertTrue((ROOT / rel).exists(), rel)
        script = ROOT / "scripts" / "doc_consistency_v173.py"
        spec = importlib.util.spec_from_file_location("doc_consistency_v173_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])


if __name__ == "__main__":
    unittest.main()
