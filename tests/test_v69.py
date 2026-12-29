"""v1.69.0 回归测试：用法/话题扩容、核心定点修复、CAT 原型、学习增益、审校与治理材料。"""
from __future__ import annotations

import csv
import json
import random
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.cat_v169 import administer_cat, evaluate_cat_vs_fixed, select_next_item
from cijie.content_overrides_v169 import CORE_CONTENT_OVERRIDES_V169 as OVERRIDES_V169
from cijie.curriculum_topics_v169 import _CURATED_V169
from cijie.efficacy_v169 import analyze_learning_trial, simulate_and_analyze
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]


def _json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV169Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.93.0")
        self.assertIn('version = "1.93.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.93.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.93.0")
        self.assertEqual(cijie.CGF_VERSION if hasattr(cijie, "CGF_VERSION") else "CGF-1.4", "CGF-1.4")

    def test_usage_expansion(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len(USAGE_NOTES), 3145)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertEqual(len(USAGE_BY_WORD), 2852)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3145)
        self.assertEqual(len({r["example_original"] for r in usage}), 3145)
        self.assertEqual(Counter(r["grade_band"] for r in usage),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        src = ROOT / "sources" / "v1.69" / "usage_new_01.txt"
        lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(lines), 64)
        self.assertTrue(all(len(ln.split("|")) == 8 for ln in lines))

    def test_core_overrides(self):
        self.assertEqual(len(OVERRIDES_V169), 11)
        core = {r["word"]: r for r in _rows(ROOT / "data" / "cijie_core_content.tsv")}
        self.assertEqual(len(core), 15753)
        self.assertIn("She wore a bright batik shirt", core["batik"]["example_original"])
        self.assertIn("她", core["batik"]["example_zh"])
        self.assertNotIn("他", core["batik"]["example_zh"])
        self.assertTrue(all("The museum displays" not in r["example_original"] for r in OVERRIDES_V169))

    def test_topics_v169(self):
        topics = _rows(ROOT / "data" / "cijie_word_topics.tsv")
        self.assertEqual(len(topics), 9314)
        self.assertEqual(len({r["word"] for r in topics}), 8848)
        self.assertGreaterEqual(len(_CURATED_V169), 104)
        wt = _json("reports/v1.18/word_topics_v140.json")
        self.assertEqual(wt["word_topic_rows"], 9314)
        self.assertEqual(wt["words_tagged"], 8848)
        self.assertAlmostEqual(wt["words_coverage"], 0.5617, places=4)
        self.assertEqual(wt["tag_method_counts"].get("v1.69_curated_high_precision"), 104)


class TestV169Analytics(unittest.TestCase):
    def test_cat_exposure_limit(self):
        chosen = select_next_item(0.0, [], [1.0, 1.0], [0.0, 0.0],
                                  exposure_counts=[10, 0], exposure_limit=10)
        self.assertEqual(chosen, 1)
        res = administer_cat(0.0, [1.0, 1.0, 1.0], [0.0, 0.0, 0.0], max_items=3, min_items=1,
                             exposure_counts=[3, 0, 0], n_persons=10, exposure_cap=0.25, rng=random.Random(1))
        self.assertNotEqual(res["items"][0], 0)
        self.assertEqual(res["n_items"], 3)
        ev = _json("reports/v1.18/cat_eval_v169.json")
        self.assertTrue(ev["synthetic"])
        self.assertFalse(ev["real_evidence"])
        self.assertFalse(ev["calibration_gate_demo"]["eligible"])
        self.assertEqual(ev["design"]["n_simulees"], 600)
        self.assertEqual(ev["bank"]["n_items"], 120)
        cat = ev["results"]["cat"]
        self.assertEqual(cat["n"], 600)
        self.assertAlmostEqual(cat["rmse"], 0.3457, places=4)
        self.assertLessEqual(ev["results"]["exposure"]["max_item_share"], 0.25 + 1e-9)

    def test_efficacy_simulation_and_gate(self):
        rep = simulate_and_analyze()
        self.assertTrue(rep["ok"])
        self.assertTrue(rep["synthetic"])
        self.assertFalse(rep["human_data"])
        self.assertFalse(rep["real_evidence"])
        self.assertFalse(rep["calibration_gate_demo"]["eligible"])
        self.assertEqual(rep["sample"]["n_treatment"], 120)
        self.assertEqual(rep["sample"]["n_control"], 120)
        self.assertAlmostEqual(rep["primary"]["gain_diff_treatment_minus_control"], 4.2978, places=4)
        self.assertAlmostEqual(rep["primary"]["cohen_d_gain"], 0.8104, places=4)
        self.assertAlmostEqual(rep["retention"]["retention_gain_diff"], 2.7716, places=4)
        refused = analyze_learning_trial([], data_origin="real", attested=False)
        self.assertFalse(refused["ok"])
        self.assertIn("attest", refused["error"].lower())

    def test_efficacy_report(self):
        eff = _json("reports/v1.18/efficacy_trial_sim_v169.json")
        self.assertTrue(eff["synthetic"])
        self.assertFalse(eff["human_data"])
        self.assertFalse(eff["real_evidence"])
        self.assertFalse(eff["calibration_gate_demo"]["eligible"])
        self.assertEqual(eff["sample"]["n_treatment"], 120)
        self.assertEqual(eff["sample"]["n_control"], 120)
        self.assertGreater(eff["primary"]["gain_diff_bootstrap_ci95"][0], 2.0)
        self.assertAlmostEqual(eff["retention"]["cohen_d_retention"], 0.5219, places=4)


class TestV169Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = _json("reports/v1.18/quality_audit_v169.json")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["version"], "1.69.0")
        self.assertEqual(q["core_layer"]["entries"], 15753)
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 2645)
        self.assertEqual(q["usage_layer"]["words_covered"], 2401)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2645)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["duplicate_zh_n"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3295)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertIs(q["provenance"]["synthetic"], True)
        self.assertIs(q["provenance"]["human_review"], False)

    def test_content_quality_and_holdout(self):
        cq = _json("reports/v1.18/content_quality_v169.json")
        self.assertEqual(cq["version"], "1.69.0")
        self.assertEqual(cq["counts"]["usage"], 2645)
        self.assertEqual(cq["counts"]["usage_words"], 2401)
        self.assertEqual(cq["counts"]["passages"], 91)
        self.assertAlmostEqual(cq["usage_coverage"]["top2000"]["coverage_pct"], 94.20, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top3000"]["coverage_pct"], 75.43, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top5000"]["coverage_pct"], 47.56, places=2)
        ho = _json("reports/v1.18/holdout_eval_v169.json")
        self.assertEqual(ho["version"], "1.69.0")
        self.assertIs(ho["used_for_selection"], False)
        jc = ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]
        sc = ho["sets"]["academic_holdout"]["relevant_coverage"]["senior_core"]
        self.assertEqual(jc["covered"], 52)
        self.assertAlmostEqual(jc["coverage"], 0.65, places=4)
        self.assertEqual(sc["covered"], 101)
        self.assertAlmostEqual(sc["coverage"], 0.9806, places=4)

    def test_passage_and_preteach(self):
        pq = _json("reports/v1.18/passage_quality_v169.json")
        self.assertTrue(pq["passed"])
        self.assertEqual(pq["passages"], 91)
        self.assertGreaterEqual(pq["lemma_known_ratio"], 0.99)
        self.assertEqual(pq["problems"], [])
        pre = _json("reports/v1.18/passage_preteach_v169.json")
        self.assertEqual(pre["tsv_rows"], 263)
        self.assertEqual(pre["by_band"]["G1"]["mean_preteach_types"], 7.23)
        self.assertEqual(pre["by_band"]["G2"]["mean_preteach_types"], 5.92)
        self.assertEqual(pre["by_band"]["G7"]["mean_preteach_types"], 0.0)
        tsv = _rows(ROOT / "reports" / "v1.18" / "passage_preteach_v169.tsv")
        self.assertEqual(len(tsv), 263)

    def test_review_trail_and_sim_review(self):
        tr = _json("reports/v1.18/content_review_summary_v169.json")
        self.assertEqual(tr["total_items"], 21784)
        self.assertEqual(tr["verdicts"], {"pass_rubric": 21784})
        self.assertIs(tr["synthetic"], True)
        self.assertIs(tr["human_review"], False)
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v169.tsv")
        self.assertEqual(len(ledger), 21784)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        rev = _json("reports/v1.18/ai_human_sim_review_v169.json")
        self.assertEqual(rev["sample_size"], 500)
        self.assertIs(rev["synthetic"], True)
        self.assertIs(rev["human_review"], False)
        self.assertEqual(rev["below_4_count"], 0)
        self.assertEqual(rev["pass_rate_ge4"], 1.0)
        self.assertAlmostEqual(rev["overall_mean"], 4.983, places=6)
        self.assertEqual(rev["by_type"]["passage"]["n"], 91)
        ws = _rows(ROOT / "reports" / "v1.18" / "human_review_worksheet_v169.tsv")
        self.assertEqual(len(ws), 500)
        self.assertTrue(all(not (r.get("human_rater_id") or "").strip() for r in ws))

    def test_remediation_and_expert_panel(self):
        rem = _json("reports/v1.18/content_remediation_queue_v169.json")
        self.assertEqual(rem["flagged_rows"], 1181)
        self.assertEqual(rem["exported_rows"], 300)
        self.assertEqual(rem["priority_counts"], {"high": 5, "medium": 447, "low": 729})
        panel = _json("reports/v1.18/ai_expert_panel_v169.json")
        self.assertIs(panel["synthetic"], True)
        self.assertIs(panel["human_review"], False)
        self.assertEqual(len(panel["experts"]), 5)
        self.assertEqual(panel["overall"]["readiness_stage"], "research_prototype_pre_pilot")

    def test_health_and_registration(self):
        h = _json("reports/v1.18/project_health_v169.json")
        self.assertEqual(h["version"], "1.69.0")
        self.assertEqual(h["usage"]["n_notes"], 2645)
        self.assertEqual(h["usage"]["words_covered"], 2401)
        self.assertEqual(h["topics"]["rows"], 9314)
        self.assertEqual(h["topics"]["words"], 8848)
        self.assertEqual(h["stage_packs"]["with_usage"], 19656)
        self.assertEqual(h["expanded_ai_sim_review_500"]["synthetic"], True)
        rs = _json("reports/v1.18/registration_stats_v169.json")
        self.assertIs(rs["submitted"], False)
        self.assertEqual(rs["data_assets"]["word_topics_rows"], 9314)
        self.assertEqual(rs["data_assets"]["usage_rows"], 2645)

    def test_dist_contract_and_stage_packs(self):
        m = _json("dist_data/cijie-1.93.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.93.0")
        self.assertEqual(m["counts"]["usage_notes"], 3145)
        self.assertEqual(m["counts"]["word_topics"], 9314)
        self.assertEqual(m["counts"]["senses_phrases"], 4535)
        self.assertEqual(m["counts"]["core_content"], 15753)
        st = _json("dist_data/cijie-1.93.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.93.0")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 11082, "with_phrase": 12794, "with_usage": 23128})
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data" / "cijie-1.93.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        self.assertIn("v1.93.0", nt)
        self.assertIn("23,524", nt)
        self.assertIn("3,145", nt)
        self.assertIn("9,314", nt)

    def test_docs_and_ip_manifest(self):
        for name in ("UPGRADE_NOTES_v1.69.md", "CONTENT_QUALITY_v1.69.md", "PROVENANCE_v1.69.md",
                     "COMPLIANCE_AND_CONTENT_v1.69.md", "HUMAN_REVIEW_KIT_v1.69.md",
                     "PILOT_PROTOCOL_v1.69.md", "CALIBRATION_POLICY_v1.69.md",
                     "CONTENT_REVIEW_TRAIL_v1.69.md", "PROJECT_HEALTH_v1.69.md",
                     "AI_EXPERT_PANEL_REVIEW_v1.69.md"):
            self.assertTrue((ROOT / "docs" / name).exists(), name)
        for name in ("PILOT_CONSENT_TEMPLATES_v1.69.md", "REGISTRATION_MATERIALS_v1.69.md",
                     "IP_COMPLIANCE_PACK_v1.69.md", "LAWYER_REVIEW_BRIEF_v1.69.md",
                     "AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.69.md"):
            self.assertTrue((ROOT / "docs" / "legal" / name).exists(), name)
        ip = _json("reports/v1.18/ip_asset_manifest_v169.json")
        ip_rows = _rows(ROOT / "reports" / "v1.18" / "ip_asset_manifest_v169.tsv")
        self.assertEqual(ip["version"], "1.69.0")
        self.assertEqual(ip["files"], len(ip_rows))
        self.assertEqual(len(ip["combined_sha256"]), 64)

    def test_rebuild_helper_exists(self):
        self.assertTrue((ROOT / "scripts" / "rebuild_v169.py").exists())
        self.assertTrue((ROOT / "scripts" / "doc_consistency_v170.py").exists())


if __name__ == "__main__":
    unittest.main()
