"""v1.76.0 回归测试：真实 G4/G5 实词扩层、教学有效目标口径、证据分级、800 条模拟审校与报告一致性。"""
from __future__ import annotations

import csv
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie import CURRENT_EVIDENCE_LEVEL, evidence_profile, lookup_word  # noqa: E402
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES  # noqa: E402
from cijie.senses_phrases_v176 import PHRASE_V176_ENTRIES, SENSE_V176_ENTRIES  # noqa: E402
from cijie.teaching_targets import GRADE_BANDS, is_teaching_word, teaching_eligibility  # noqa: E402


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV76Data(unittest.TestCase):
    def test_version_metadata(self):
        self.assertEqual(cijie.__version__, "1.79.0")
        self.assertIn('version = "1.79.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.79.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.79.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.2")

    def test_v176_entries_counts_and_provenance(self):
        self.assertEqual(len(SENSE_V176_ENTRIES), 49)
        self.assertEqual(len(PHRASE_V176_ENTRIES), 68)
        allv = SENSE_V176_ENTRIES + PHRASE_V176_ENTRIES
        self.assertEqual(len({e["word"] for e in allv}), 40)
        self.assertTrue(all(e.get("synthetic") is True and e.get("human_review") is False for e in allv))
        self.assertTrue(all(e.get("origin") == "cijie_original_ai_assisted_v1.76" for e in allv))
        self.assertTrue(all((e.get("example_zh") or "").strip() for e in allv))
        self.assertEqual(len({e["example_zh"] for e in allv}), len(allv))
        self.assertEqual(len({e["example_original"] for e in allv}), len(allv))
        self.assertEqual(len({e["phrase"].lower() for e in PHRASE_V176_ENTRIES}), 68)
        for e in PHRASE_V176_ENTRIES:
            self.assertIn(e["phrase"].lower(), e["example_original"].lower())
        self.assertEqual(Counter(e["grade_band"] for e in SENSE_V176_ENTRIES), {"G4": 25, "G5": 24})
        self.assertEqual(Counter(e["grade_band"] for e in PHRASE_V176_ENTRIES), {"G4": 36, "G5": 32})

    def test_live_totals_and_usage(self):
        self.assertEqual(len(SENSE_ENTRIES), 1921)
        self.assertEqual(len(PHRASE_ENTRIES), 2614)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        usage = _rows("data/cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertEqual(Counter(r["grade_band"] for r in usage),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})
        blob = (ROOT / "sources/v1.76/usage_new_a.txt").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(blob), 30)
        self.assertTrue(all(len(line.split("|")) == 8 for line in blob))

    def test_cross_layer_examples_unique(self):
        core = _rows("data/cijie_core_content.tsv")
        usage = _rows("data/cijie_usage_notes.tsv")
        sp = _rows("data/cijie_senses_phrases.tsv")
        # 各层内部例句唯一由质量审计保障；跨层历史共享句不属 v1.76 新增
        for rows in (core, usage, sp):
            ex = [r["example_original"] for r in rows]
            self.assertEqual(len(set(ex)), len(ex))
        # v1.76 新增 117 条例句不得与既有非 v1.76 内容重复
        new_examples = {e["example_original"] for e in SENSE_V176_ENTRIES + PHRASE_V176_ENTRIES}
        old_examples = {e["example_original"] for e in SENSE_ENTRIES + PHRASE_ENTRIES if e.get("origin") != "cijie_original_ai_assisted_v1.76"}
        old_examples |= {r["example_original"] for r in core} | {r["example_original"] for r in usage}
        self.assertEqual(len(new_examples), 117)
        self.assertFalse(new_examples & old_examples)

    def test_audit_and_provenance_reports(self):
        q = _json("reports/v1.18/quality_audit_v176.json")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 4535)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 3145)
        prov = _json("reports/v1.18/full_content_provenance_v176.json")
        self.assertEqual(prov["total_rows"], 23524)
        self.assertEqual(prov["unattributed_core"], 0)
        self.assertEqual(prov["unattributed_usage"], 0)
        ledger = _rows("reports/v1.18/content_review_ledger_v176.tsv")
        self.assertEqual(len(ledger), 23524)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))


class TestV76TeachingTargets(unittest.TestCase):
    def test_eligibility_excludes_function_and_non_teaching(self):
        for pos in ("prep", "pron", "det", "conj", "aux", "modal", "art"):
            self.assertFalse(teaching_eligibility({"pos": pos, "entry_type": "base"})["eligible"], pos)
        for pos in ("num", "interj"):
            self.assertFalse(teaching_eligibility({"pos": pos, "entry_type": "base"})["eligible"], pos)
        for et in ("inflected", "proper_name", "abbreviation"):
            self.assertFalse(teaching_eligibility({"pos": "noun", "entry_type": et})["eligible"], et)
        self.assertTrue(teaching_eligibility({"pos": "noun", "entry_type": "base"})["eligible"])
        self.assertTrue(teaching_eligibility({"pos": "verb", "entry_type": "derived"})["eligible"])
        lex = {"together": {"pos": "adv", "entry_type": "base"}, "was": {"pos": "verb", "entry_type": "inflected"}, "the": {"pos": "det", "entry_type": "base"}}
        self.assertTrue(is_teaching_word("together", lex))
        self.assertFalse(is_teaching_word("was", lex))
        self.assertFalse(is_teaching_word("the", lex))

    def test_grade_bands(self):
        self.assertEqual(tuple(GRADE_BANDS), ("G1", "G2", "G3", "G4", "G5", "G6", "G7"))

    def test_depth_profile_and_gap_queue(self):
        dp = _json("reports/v1.18/grade_depth_profile_v176.json")
        self.assertEqual(len(dp["presets"]), 11)
        self.assertEqual(len(dp["grade_bands"]), 7)
        jc = next(x for x in dp["presets"] if x["preset"] == "junior_core")
        self.assertEqual(jc["teaching_targets"], 1568)
        self.assertEqual((jc["teaching_usage_coverage_pct"], jc["teaching_sense_coverage_pct"], jc["teaching_phrase_coverage_pct"]), (100.0, 60.52, 64.22))
        self.assertEqual((jc["usage_coverage_pct"], jc["sense_coverage_pct"], jc["phrase_coverage_pct"]), (100.0, 53.94, 62.06))
        gb = {x["grade_band"]: x for x in dp["grade_bands"]}
        self.assertEqual((gb["G4"]["teaching_sense_coverage_pct"], gb["G4"]["teaching_phrase_coverage_pct"]), (8.11, 9.0))
        self.assertEqual((gb["G5"]["teaching_sense_coverage_pct"], gb["G5"]["teaching_phrase_coverage_pct"]), (4.93, 8.19))
        gap = _json("reports/v1.18/junior_gap_queue_v176.json")
        self.assertEqual(gap["preset_words"], 1800)
        self.assertEqual(gap["teaching_targets"], 1568)
        self.assertEqual(gap["excluded_non_teaching"], 232)
        self.assertEqual((gap["gap_words"], gap["complete_words"], gap["complete_coverage_pct"]), (812, 756, 48.21))
        self.assertEqual((gap["missing_usage_words"], gap["missing_sense_words"], gap["missing_phrase_words"]), (0, 619, 561))
        self.assertIn("not used", gap["selection_basis"])
        top = [x["word"] for x in gap["top_priority"]]
        self.assertTrue(top)
        for bad in ("a", "he", "was", "his", "two", "three", "oh"):
            self.assertNotIn(bad, top)
        self.assertEqual(gap["grade_band_queues"]["G4"]["sensitive_excluded"], 26)
        self.assertEqual(gap["grade_band_queues"]["G5"]["sensitive_excluded"], 44)
        self.assertFalse(any(x.get("content_flag") in ("medium", "high") for x in gap["grade_band_queues"]["G4"]["top_priority"]))

    def test_preset_gap_queues(self):
        pg = _json("reports/v1.18/preset_gap_queues_v176.json")
        self.assertEqual(len(pg["presets"]), 11)
        row = pg["presets"]["junior_core"]
        self.assertEqual((row["preset_words"], row["teaching_targets"], row["excluded_non_teaching"]), (1800, 1568, 232))
        self.assertEqual((row["gap_words"], row["complete_words"], row["complete_coverage_pct"]), (812, 756, 48.21))
        tsv = _rows("reports/v1.18/preset_gap_queues_v176.tsv")
        self.assertEqual(len(tsv), sum(v["gap_words"] for v in pg["presets"].values()))
        self.assertEqual({r["preset"] for r in tsv}, set(pg["presets"]))


class TestV76EvidenceAndReview(unittest.TestCase):
    def test_evidence_profile_guardrails(self):
        ev = evidence_profile()
        self.assertEqual(CURRENT_EVIDENCE_LEVEL, "synthetic_ai_assisted")
        self.assertEqual(ev["evidence_level"], "synthetic_ai_assisted")
        self.assertIs(ev["human_reviewed"], False)
        self.assertIs(ev["real_student_data"], False)
        self.assertIs(ev["calibrated"], False)
        self.assertIs(ev["calibration_gate_eligible"], False)
        self.assertTrue(ev["forbidden_claims"])
        self.assertTrue(ev["next_required_evidence"])

    def test_sdk_and_manifests_carry_evidence(self):
        lk = lookup_word("together")
        self.assertIsNotNone(lk)
        self.assertEqual(lk["evidence_level"], "synthetic_ai_assisted")
        self.assertIs(lk["human_reviewed"], False)
        self.assertIs(lk["calibrated"], False)
        man = _json("dist_data/cijie-1.79.0/manifest.json")
        self.assertEqual(man["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertEqual(man["evidence_profile"]["human_reviewed"], False)
        self.assertEqual(man["counts"]["usage_notes"], 3145)
        self.assertEqual(man["counts"]["senses_phrases"], 4535)
        st = _json("dist_data/cijie-1.79.0/stage_packs/manifest.json")
        self.assertIs(st["evidence_profile"]["calibrated"], False)
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual((st["totals"]["with_sense"], st["totals"]["with_phrase"], st["totals"]["with_usage"]), (11082, 12794, 23128))

    def test_sim_review_800(self):
        rv = _json("reports/v1.18/ai_human_sim_review_v176.json")
        self.assertEqual(rv["sample_size"], 800)
        self.assertIs(rv["synthetic"], True)
        self.assertIs(rv["human_review"], False)
        self.assertEqual(rv["double_rated_n"], 159)
        self.assertAlmostEqual(rv["double_rated_pct"], 0.1988, places=4)
        self.assertAlmostEqual(rv["overall_mean"], 4.9916, places=6)
        self.assertEqual(rv["below_4_count"], 0)
        self.assertEqual(rv["pass_rate_ge4"], 1.0)
        self.assertAlmostEqual(rv["exact_cell_agreement_double_rated"], 0.9969, places=6)
        self.assertEqual(sum(v["n"] for v in rv["by_type"].values()), 800)
        self.assertEqual(rv["by_type"]["passage"]["n"], 91)

    def test_human_worksheet_blank_800(self):
        ws = _rows("reports/v1.18/human_review_worksheet_v176.tsv")
        self.assertEqual(len(ws), 800)
        for r in ws:
            for c in ("human_accuracy_1_5", "human_naturalness_1_5", "human_age_fit_1_5", "human_translation_1_5", "human_rater_id", "human_comment"):
                self.assertFalse((r.get(c) or "").strip())

    def test_simulated_validation_stays_gated(self):
        cat = _json("reports/v1.18/cat_eval_v176.json")
        eff = _json("reports/v1.18/efficacy_trial_sim_v176.json")
        panel = _json("reports/v1.18/ai_expert_panel_v176.json")
        self.assertIs(cat["calibration_gate_demo"]["eligible"], False)
        self.assertIs(eff["calibration_gate_demo"]["eligible"], False)
        self.assertIs(eff["real_data_guard_check"]["ok"], False)
        self.assertIs(panel["synthetic"], True)
        self.assertIs(panel["human_review"], False)
        self.assertEqual(panel["overall"]["readiness_stage"], "research_prototype_pre_pilot")

    def test_health_and_generation_manifest(self):
        h = _json("reports/v1.18/project_health_v176.json")
        self.assertEqual(h["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertEqual(h["expanded_ai_sim_review"]["sample_size"], 800)
        self.assertEqual(h["senses_phrases"]["n_entries"], 4535)
        self.assertEqual(h["usage"]["n_notes"], 3145)
        g = _json("reports/v1.18/generation_run_manifest_v176.json")
        self.assertEqual(g["version"], "1.76.0")
        self.assertEqual(g["counts"], {"sense_entries_added": 49, "phrase_entries_added": 68, "usage_entries_added": 30, "distinct_words": 40})
        self.assertIs(g["synthetic"], True)
        self.assertIs(g["human_review"], False)
        self.assertEqual(len(g["files"]), 9)
        for f in g["files"]:
            self.assertEqual(len(f["sha256"]), 64)
            self.assertTrue((ROOT / f["path"]).exists())

    def test_new_docs_exist(self):
        for rel in ("docs/LEARNER_PERSONAS_v1.76.md", "docs/G2_G3_ORDER_AUDIT_v1.76.md", "docs/MEASUREMENT_BLUEPRINT_v1.76.md",
                    "docs/PREREGISTRATION_PLAN_v1.76.md", "docs/HUMAN_SPOT_CHECK_PLAN_v1.76.md", "docs/GENERATION_PROVENANCE_v1.76.md"):
            p = ROOT / rel
            self.assertTrue(p.exists(), rel)
            self.assertGreater(p.stat().st_size, 1500, rel)


if __name__ == "__main__":
    unittest.main()
