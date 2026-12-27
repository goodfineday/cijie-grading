"""v1.68.0 回归测试：用法/短文扩容、扩展模拟审校、效度压力测试、校准护栏与法律/试点治理材料。"""
from __future__ import annotations

import csv
import importlib.util
import json
import random
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES
from cijie.passages import TEXTS
from cijie.passages_v168 import EXTRA_TEXTS_V168
from cijie.psychometrics_v168 import (
    calibration_gate,
    fit_2pl_with_diagnostics,
    item_information,
    marginal_reliability,
    test_information,
)

ROOT = Path(__file__).resolve().parents[1]


def _json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV168Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.74.0")
        self.assertIn('version = "1.74.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        cit = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("version: 1.74.0", cit)
        zen = _json(".zenodo.json")
        self.assertEqual(zen["version"], "1.74.0")
        self.assertEqual(zen["publication_date"], "2026-12-27")

    def test_usage_expansion(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3085)
        self.assertEqual(len(USAGE_NOTES), 3085)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2822)
        self.assertEqual(len(USAGE_BY_WORD), 2822)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3085)
        self.assertEqual(len({r["example_original"] for r in usage}), 3085)
        self.assertEqual(Counter(r["grade_band"] for r in usage),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 402, "G5": 465, "G6": 362, "G7": 134})
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        src = ROOT / "sources" / "v1.69" / "usage_new_01.txt"
        lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(lines), 64)
        self.assertTrue(all(len(ln.split("|")) == 8 for ln in lines))

    def test_passages(self):
        self.assertEqual(len(TEXTS), 91)
        self.assertEqual(len(EXTRA_TEXTS_V168), 14)
        self.assertEqual(Counter(t["grade_band"] for t in TEXTS), {f"G{i}": 13 for i in range(1, 8)})
        self.assertTrue(all(t.get("zh") for t in TEXTS))
        self.assertTrue(all(t.get("questions") for t in TEXTS))
        self.assertTrue(all(t.get("zh") and t.get("questions") and t.get("grade_band") for t in EXTRA_TEXTS_V168))
        ids = [t["id"] for t in TEXTS]
        self.assertEqual(len(ids), len(set(ids)))
        for pid in ("g1_red_kite", "g2_weather_chart", "g3_shelf_map", "g4_battery_box",
                    "g5_bread_not_wasted", "g6_chatbot_wrong", "g7_cool_roof"):
            self.assertIn(pid, ids)


class TestV168Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = _json("reports/v1.18/quality_audit_v168.json")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["version"], "1.68.0")
        self.assertEqual(q["core_layer"]["entries"], 15753)
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["core_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["core_layer"]["duplicate_zh_n"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 2581)
        self.assertEqual(q["usage_layer"]["words_covered"], 2337)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2581)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["usage_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["usage_layer"]["duplicate_zh_n"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3295)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 3295)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertEqual(q["provenance"]["origin"], "cijie_original_synthetic_v1.68")
        self.assertIs(q["provenance"]["synthetic"], True)
        self.assertIs(q["provenance"]["human_review"], False)

    def test_passage_quality(self):
        pq = _json("reports/v1.18/passage_quality_v168.json")
        self.assertEqual(pq["version"], "1.68.0")
        self.assertTrue(pq["passed"])
        self.assertEqual(pq["passages"], 91)
        self.assertEqual(pq["by_band"]["G7"]["n"], 13)
        self.assertGreaterEqual(pq["lemma_known_ratio"], 0.99)
        self.assertIs(pq["synthetic"], True)
        self.assertIs(pq["human_review"], False)
        self.assertEqual(pq["problems"], [])
        self.assertEqual(pq["warnings"], [])

    def test_content_quality(self):
        cq = _json("reports/v1.18/content_quality_v168.json")
        self.assertEqual(cq["version"], "1.68.0")
        self.assertEqual(cq["counts"]["usage"], 2581)
        self.assertEqual(cq["counts"]["usage_words"], 2337)
        self.assertEqual(cq["counts"]["passages"], 91)
        self.assertEqual(cq["counts"]["senses"], 1452)
        self.assertEqual(cq["counts"]["phrases"], 1843)
        self.assertEqual(cq["counts"]["lexicon"], 15753)
        self.assertEqual(cq["layers"]["core"]["rows"], 15753)
        self.assertEqual(cq["layers"]["usage"]["rows"], 2581)
        self.assertEqual(cq["layers"]["senses_phrases"]["rows"], 3295)
        self.assertEqual(cq["layers"]["passages"]["n_texts"], 91)

    def test_ai_human_sim_review(self):
        r = _json("reports/v1.18/ai_human_sim_review_v168.json")
        self.assertEqual(r["version"], "1.68.0")
        self.assertEqual(r["sample_size"], 500)
        self.assertEqual(r["reviewer_type"], "rule_based_ai_simulated_proxy_dual")
        self.assertIs(r["synthetic"], True)
        self.assertIs(r["human_review"], False)
        self.assertGreaterEqual(r["overall_mean"], 4.9)
        self.assertEqual(r["pass_rate_ge4"], 1.0)
        self.assertEqual(r["below_4_count"], 0)
        self.assertEqual(r["by_type"]["passage"]["n"], 91)
        self.assertEqual(r["by_type"]["core"]["n"], 147)
        self.assertEqual(r["by_type"]["usage"]["n"], 140)
        self.assertEqual(r["by_type"]["sense"]["n"], 61)
        self.assertEqual(r["by_type"]["phrase"]["n"], 61)
        self.assertGreaterEqual(r["all_5_rate"], 0.9)
        self.assertAlmostEqual(r["exact_cell_agreement"], 0.988, places=3)
        self.assertIn("consensus_lt5_by_dimension", r)
        self.assertEqual(r["consensus_lt5_by_dimension"]["accuracy_1_5"], 0)
        self.assertEqual(r["consensus_lt5_by_dimension"]["naturalness_1_5"], 0)
        self.assertEqual(r["consensus_lt5_by_dimension"]["age_fit_1_5"], 24)
        self.assertEqual(r["consensus_lt5_by_dimension"]["translation_1_5"], 6)

    def test_review_ledger_and_worksheet(self):
        with (ROOT / "reports" / "v1.18" / "content_review_ledger_v168.tsv").open(
                "r", encoding="utf-8-sig", newline="") as fh:
            ledger = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(ledger), 21720)
        self.assertTrue(all(r["verdict"] == "pass_rubric" for r in ledger))
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        ws = _rows(ROOT / "reports" / "v1.18" / "human_review_worksheet_v168.tsv")
        self.assertEqual(len(ws), 500)
        for col in ("human_rater_id", "human_accuracy_1_5", "human_naturalness_1_5",
                    "human_age_fit_1_5", "human_translation_1_5"):
            self.assertTrue(all((r.get(col) or "").strip() == "" for r in ws), col)
        kit = _json("reports/v1.18/human_review_kit_v168.json")
        self.assertIs(kit["human_review"], False)
        self.assertEqual(kit["rows"], 500)
        summary = _json("reports/v1.18/content_review_summary_v168.json")
        self.assertEqual(summary["total_items"], 21720)
        self.assertEqual(summary["by_layer"]["passage"], 91)
        self.assertEqual(summary["verdicts"], {"pass_rubric": 21720})

    def test_validity_stress(self):
        vs = _json("reports/v1.18/validity_stress_v168.json")
        self.assertEqual(vs["version"], "1.68.0")
        self.assertIs(vs["synthetic"], True)
        self.assertIs(vs["human_data"], False)
        self.assertIs(vs["real_evidence"], False)
        self.assertEqual(vs["design"]["n_persons"], 1000)
        self.assertEqual(vs["design"]["n_items"], 120)
        self.assertEqual(vs["design"]["n_responses_planned"], 120000)
        irt = vs["irt_2pl"]
        self.assertIs(irt["converged"], True)
        self.assertEqual(irt["misfit_items_count"], 0)
        rec = vs["irt_2pl"]["recovery"]
        self.assertGreaterEqual(rec["difficulty_pearson"], 0.99)
        self.assertGreaterEqual(rec["discrimination_pearson"], 0.9)
        self.assertGreaterEqual(vs["reliability"]["cronbach_alpha_complete_cases"], 0.9)
        self.assertGreater(vs["irt_2pl"]["marginal_reliability"]["marginal_reliability"], 0.9)
        self.assertGreater(vs["irt_2pl"]["person_outfit"]["careless_mean"], 2.0)
        self.assertEqual(vs["dif"]["true_positive_count"], 4)
        self.assertEqual(vs["dif"]["false_positive_count"], 0)
        gate = vs["calibration_gate_demo"]
        self.assertIs(gate["eligible"], False)
        self.assertIn("data_origin_not_real", gate["reasons"])
        self.assertIn("ethics_not_approved", gate["reasons"])

    def test_calibration_gate(self):
        rejected = calibration_gate(data_origin="synthetic_demo", n_participants=100, n_items=20,
                                    ethics_approved=False, guardian_consent=False,
                                    human_review=False, pre_registered=False)
        self.assertIs(rejected["eligible"], False)
        self.assertEqual(len(rejected["reasons"]), 7)
        ok = calibration_gate(data_origin="real", n_participants=300, n_items=40,
                              ethics_approved=True, guardian_consent=True,
                              human_review=True, pre_registered=True)
        self.assertIs(ok["eligible"], True)
        self.assertEqual(ok["reasons"], [])

    def test_psychometrics_helpers(self):
        self.assertAlmostEqual(item_information(0.0, 1.0, 0.0), 0.25, places=6)
        ti = test_information([1.0, 1.0], [0.0, 0.0], [0.0, 1.0])
        self.assertEqual(len(ti), 2)
        self.assertGreater(ti[0]["information"], 0)
        mr = marginal_reliability([1.0, 1.2], [0.0, 0.5], n_quad=21)
        self.assertGreater(mr["marginal_reliability"], 0.0)
        self.assertLessEqual(mr["marginal_reliability"], 1.0)
        rng = random.Random(7)
        rows = [[int(rng.gauss(0, 1) + rng.gauss(0, 0.4) > 0) for _ in range(4)] for _ in range(120)]
        fit = fit_2pl_with_diagnostics(rows, n_quad=7, max_iter=20)
        self.assertIn("person_abilities", fit)
        self.assertEqual(len(fit["person_abilities"]), 120)
        self.assertIn("theta_eap", fit["person_abilities"][0])
        self.assertIn("posterior_sd", fit["person_abilities"][0])

    def test_holdout_eval(self):
        h = _json("reports/v1.18/holdout_eval_v168.json")
        self.assertEqual(h["version"], "1.68.0")
        self.assertIs(h["used_for_selection"], False)
        self.assertEqual(h["sets"]["primary_holdout"]["by_preset"]["primary_core"], 1.0)
        self.assertEqual(h["sets"]["primary_holdout"]["by_preset"]["cet4_core"], 1.0)
        self.assertEqual(h["sets"]["academic_holdout"]["by_preset"]["cet6_core"], 1.0)
        self.assertEqual(h["sets"]["junior_holdout"]["by_preset"]["junior_core"], 0.65)
        self.assertTrue(h["note"])

    def test_registration_stats(self):
        rs = _json("reports/v1.18/registration_stats_v168.json")
        self.assertEqual(rs["version"], "1.68.0")
        self.assertIs(rs["submitted"], False)
        self.assertEqual(rs["data_assets"]["usage_rows"], 2581)
        self.assertEqual(rs["data_assets"]["passages"], 91)
        self.assertEqual(rs["data_assets"]["senses_phrases_rows"], 3295)
        self.assertEqual(rs["data_assets"]["lexicon_rows"], 15753)
        self.assertEqual(rs["data_assets"]["core_content_rows"], 15753)


class TestV168Contracts(unittest.TestCase):
    def test_dist_contract(self):
        dist = ROOT / "dist_data" / "cijie-1.74.0"
        manifest = _json("dist_data/cijie-1.74.0/manifest.json")
        self.assertEqual(manifest["lexicon_version"], "1.74.0")
        counts = manifest["counts"]
        self.assertEqual(counts["lexicon"], 15753)
        self.assertEqual(counts["core_content"], 15753)
        self.assertEqual(counts["senses_phrases"], 4284)
        self.assertEqual(counts["word_topics"], 9314)
        self.assertEqual(counts["usage_notes"], 3085)
        self.assertEqual(counts["content_provenance"], 15753)
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        nd = (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, nd)
        self.assertEqual(nr, np_)
        st = _json("dist_data/cijie-1.74.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.74.0")
        self.assertEqual(st["totals"]["presets"], 11)
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual(st["totals"]["with_core"], 31100)
        self.assertEqual(st["totals"]["with_sense"], 10599)
        self.assertEqual(st["totals"]["with_phrase"], 12128)
        self.assertEqual(st["totals"]["with_usage"], 22973)

    def test_doc_consistency(self):
        script = ROOT / "scripts" / "doc_consistency_v174.py"
        self.assertTrue(script.exists())
        spec = importlib.util.spec_from_file_location("doc_consistency_v174_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])

    def test_docs_and_legal(self):
        for rel in (
            "docs/UPGRADE_NOTES_v1.68.md",
            "docs/CONTENT_REVIEW_TRAIL_v1.68.md",
            "docs/CONTENT_QUALITY_v1.68.md",
            "docs/PROVENANCE_v1.68.md",
            "docs/COMPLIANCE_AND_CONTENT_v1.68.md",
            "docs/HUMAN_REVIEW_KIT_v1.68.md",
            "docs/PILOT_PROTOCOL_v1.68.md",
            "docs/CALIBRATION_POLICY_v1.68.md",
            "docs/PROJECT_HEALTH_v1.68.md",
            "docs/legal/REGISTRATION_MATERIALS_v1.68.md",
            "docs/legal/IP_COMPLIANCE_PACK_v1.68.md",
            "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.68.md",
            "docs/legal/LAWYER_REVIEW_BRIEF_v1.68.md",
            "docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for tok in ("v1.74 当前版本", "3,085", "2,822", "91 篇", "4.9835", "18.185", "23,213", "没有真实学生数据"):
            self.assertIn(tok, readme)
        notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
        for tok in ("1.74.0", "3,085", "2,822", "4,284", "9,314", "91 篇"):
            self.assertIn(tok, notice)
        for rel in ("README.md", "NOTICE", "docs/UPGRADE_NOTES_v1.68.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("同步教材", text)
            self.assertNotIn("配套教材", text)
        self.assertIn("2026-12-26", (ROOT / "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.68.md").read_text(encoding="utf-8"))
        self.assertIn("不构成“零风险”保证", (ROOT / "docs/legal/IP_COMPLIANCE_PACK_v1.68.md").read_text(encoding="utf-8"))
        # 真实证据未发生，必须保留明确声明
        self.assertIs(_json("reports/v1.18/ai_human_sim_review_v168.json")["human_review"], False)


if __name__ == "__main__":
    unittest.main()

