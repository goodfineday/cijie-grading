"""v1.67.0 回归测试：高频用法、义项短语、短文 77 篇、话题补标、语义双评、效度管线与登记材料。"""

from __future__ import annotations

import csv
import importlib.util
import json
import random
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.passages import EXTRA_TEXTS_V167, TEXTS, build_passages
from cijie.psychometrics_v167 import cronbach_alpha, fit_2pl_mml, mantel_haenszel_dif
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.senses_phrases_v167 import PHRASE_V167_ENTRIES, SENSE_V167_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestV167Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.83.0")
        self.assertIn('version = "1.83.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        cit = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("version: 1.83.0", cit)
        self.assertIn("cff-version: 1.2.0", cit)
        zen = _json(".zenodo.json")
        self.assertEqual(zen["version"], "1.83.0")
        self.assertEqual(zen["publication_date"], "2026-12-28")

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
        for i in range(1, 5):
            src = ROOT / "sources" / "v1.67" / f"usage_new_0{i}.txt"
            self.assertTrue(src.exists())
            lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
            self.assertEqual(len(lines), 50)
        v168_src = ROOT / "sources" / "v1.68" / "usage_new_01.txt"
        self.assertTrue(v168_src.exists())
        v168_lines = [ln for ln in v168_src.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(v168_lines), 54)
        v169_src = ROOT / "sources" / "v1.69" / "usage_new_01.txt"
        self.assertTrue(v169_src.exists())
        v169_lines = [ln for ln in v169_src.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(v169_lines), 64)
        self.assertTrue(all(len(ln.split("|")) == 8 for ln in v169_lines))
        self.assertTrue(all(len(ln.split("|")) == 8 for ln in v168_lines))
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        pen = [n for n in USAGE_BY_WORD["pen"]]
        self.assertTrue(pen)
        self.assertFalse(any("She wrote the note with a pen." == n.get("example_original") for n in pen))
        self.assertTrue(any("blue pen" in (n.get("example_original") or "") for n in pen))

    def test_senses_phrases_expansion(self):
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})
        self.assertEqual(len(SENSE_ENTRIES), 1921)
        self.assertEqual(len(PHRASE_ENTRIES), 2614)
        self.assertEqual(len(SENSE_V167_ENTRIES), 40)
        self.assertEqual(len(PHRASE_V167_ENTRIES), 40)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        self.assertEqual(len({r["example_original"] for r in sp}), 4535)
        self.assertEqual(Counter(r["grade_band"] for r in sp),
                         {"G1": 386, "G2": 623, "G3": 790, "G4": 879, "G5": 799, "G6": 861, "G7": 197})
        self.assertTrue(all(e.get("example_zh") and e.get("synthetic") is True and e.get("human_review") is False
                            for e in SENSE_V167_ENTRIES + PHRASE_V167_ENTRIES))

    def test_passages(self):
        self.assertEqual(len(TEXTS), 91)
        self.assertEqual(len(EXTRA_TEXTS_V167), 14)
        self.assertEqual(Counter(t["grade_band"] for t in TEXTS), {f"G{i}": 13 for i in range(1, 8)})
        self.assertTrue(all(t.get("zh") for t in TEXTS))
        self.assertTrue(all(t.get("questions") for t in TEXTS))
        self.assertTrue(all(t.get("zh") and t.get("questions") and t.get("grade_band") for t in EXTRA_TEXTS_V167))
        ids = [t["id"] for t in TEXTS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("g7_ai_tutor_debate", ids)
        self.assertIn("g1_puddle_frog", ids)
        for pid in ("g1_red_kite", "g2_weather_chart", "g3_shelf_map", "g4_battery_box", "g5_bread_not_wasted", "g6_chatbot_wrong", "g7_cool_roof"):
            self.assertIn(pid, ids)

    def test_topic_index(self):
        topics = _rows(ROOT / "data" / "cijie_word_topics.tsv")
        words = {r["word"].lower() for r in topics if r.get("word")}
        self.assertEqual(len(topics), 9314)
        self.assertEqual(len(words), 8848)
        self.assertAlmostEqual(len(words) / 15753, 0.5617, places=4)
        self.assertIn("curriculum_topics_v169", (ROOT / "scripts" / "build_topic_index_v140.py").read_text(encoding="utf-8"))

    def test_sources(self):
        sample = _json("sources/v1.67/semantic_sample.json")
        self.assertEqual(len(sample), 80)
        self.assertEqual(Counter(r["item_type"] for r in sample),
                         {"usage": 30, "sense": 15, "phrase": 15, "passage": 14, "core": 6})
        for name in ("rater_a.json", "rater_b.json"):
            data = _json(f"sources/v1.67/{name}")
            self.assertEqual(len(data), 80)

    def test_psychometrics_helpers(self):
        self.assertIsNone(cronbach_alpha([]))
        self.assertIsNone(cronbach_alpha([[1, 1], [1, 1], [1, 1]]))
        rng = random.Random(7)
        rows = []
        for _ in range(200):
            base = rng.gauss(0, 1)
            rows.append([int(base + rng.gauss(0, 0.3) > 0) for _ in range(4)])
        self.assertGreater(cronbach_alpha(rows), 0.0)
        # 2PL 小规模冒烟：应返回收敛标志与题项参数
        data = [[rng.randint(0, 1) for _ in range(12)] for _ in range(150)]
        fit = fit_2pl_mml(data, max_iter=40)
        self.assertIn("converged", fit)
        self.assertEqual(len(fit["item_parameters"]), 12)
        # MH-DIF 冒烟
        a = [(1, 1 if i % 2 else 0) for i in range(40)]
        b = [(1, 1 if i % 3 else 0) for i in range(40)]
        dif = mantel_haenszel_dif(a, b)
        self.assertEqual(dif["n_items"], 2)
        self.assertEqual(len(dif["items"]), 2)
        self.assertIn("ets_class", dif["items"][0])


class TestV167Reports(unittest.TestCase):
    def test_quality_audit(self):
        q = _json("reports/v1.18/quality_audit_v167.json")
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.67.0")
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["core_layer"]["checks_failed"], 0)
        self.assertEqual(q["core_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["core_layer"]["duplicate_zh_n"], 0)
        self.assertEqual(q["usage_layer"]["notes"], 2535)
        self.assertEqual(q["usage_layer"]["words_covered"], 2303)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2535)
        self.assertEqual(q["usage_layer"]["checks_failed"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3295)
        self.assertEqual(q["senses_phrases_layer"]["unique_zh"], 3295)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        self.assertIs(q["provenance"]["synthetic"], True)
        self.assertIs(q["provenance"]["human_review"], False)

    def test_semantic_audit(self):
        sa = _json("reports/v1.18/semantic_audit_v167.json")
        self.assertEqual(sa["version"], "1.67.0")
        self.assertIs(sa["synthetic"], True)
        self.assertIs(sa["human_review"], False)
        self.assertEqual(sa["reviewer_type"], "ai_simulated_teacher_dual")
        self.assertEqual(sa["rows"], 80)
        self.assertEqual(sa["below_5_count"], 2)
        self.assertAlmostEqual(sa["mean_overall"], 4.994, places=3)
        self.assertEqual(sa["dual_rater"]["cells"], 320)
        self.assertAlmostEqual(sa["dual_rater"]["exact_agreement"], 0.9938, places=4)
        self.assertAlmostEqual(sa["dual_rater"]["pabak_all_cells"], 0.9875, places=4)
        self.assertEqual(sa["by_type"]["usage"]["n"], 30)
        self.assertEqual(sa["by_type"]["sense"]["n"], 15)
        self.assertEqual(sa["by_type"]["phrase"]["n"], 15)
        self.assertEqual(sa["by_type"]["passage"]["n"], 14)
        self.assertEqual(sa["by_type"]["core"]["n"], 6)
        gold = _rows(ROOT / "data" / "cijie_semantic_gold_v167.tsv")
        self.assertEqual(len(gold), 80)
        self.assertTrue(all(r["human_review"] == "false" and r["synthetic"] == "true" for r in gold))
        below = [g for g in gold if min(int(g[k]) for k in ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5")) == 4]
        self.assertEqual({g["source_id"] for g in below}, {"g7_ai_tutor_debate", "g7_weekly_gazette"})

    def test_content_quality(self):
        cq = _json("reports/v1.18/content_quality_v167.json")
        self.assertEqual(cq["version"], "1.67.0")
        self.assertEqual(cq["core_duplicate_examples"], 0)
        self.assertEqual(cq["usage_notes_entries"], 2535)
        self.assertEqual(cq["usage_notes_words"], 2303)
        cov = cq["usage_topn_coverage"]
        self.assertAlmostEqual(cov["2000"]["coverage"], 0.92, places=4)
        self.assertAlmostEqual(cov["3000"]["coverage"], 0.7277, places=4)
        self.assertAlmostEqual(cov["5000"]["coverage"], 0.4562, places=4)
        self.assertEqual(cq["topic_rows"], 9166)
        self.assertEqual(cq["topic_words_tagged"], 8744)
        self.assertEqual(cq["passages_n"], 77)
        self.assertEqual(cq["passages_with_zh"], 77)
        self.assertEqual(cq["passages_by_band"], {f"G{i}": 11 for i in range(1, 8)})
        self.assertEqual(cq["senses_phrases_entries"], 3295)
        self.assertEqual(cq["exact_duplicate_examples_all"], 0)

    def test_passage_quality(self):
        pq = _json("reports/v1.18/passage_quality_v167.json")
        self.assertEqual(pq["version"], "1.67.0")
        self.assertTrue(pq["passed"])
        self.assertEqual(pq["passages"], 77)
        self.assertEqual(pq["by_band"]["G7"]["n"], 11)
        self.assertGreaterEqual(pq["lemma_known_ratio"], 0.99)
        self.assertIs(pq["synthetic"], True)
        self.assertIs(pq["human_review"], False)
        self.assertEqual(pq["problems"], [])
        self.assertEqual(pq["warnings"], [])

    def test_topic_precision(self):
        tp = _json("reports/v1.18/topic_precision_v167.json")
        self.assertEqual(tp["version"], "1.67.0")
        self.assertEqual(tp["tagged_words"], 8744)
        self.assertEqual(tp["word_topic_rows"], 9166)
        self.assertEqual(tp["content_words_tagged"], 8720)
        gs = tp["gold_sample"]
        self.assertEqual(gs["rows"], 119)
        self.assertEqual(gs["primary_present_accuracy"], 1.0)
        self.assertEqual(gs["negative_specificity"], 1.0)
        self.assertEqual(gs["override_exact_accuracy"], 1.0)
        self.assertIs(gs["synthetic"], True)
        self.assertIs(gs["human_review"], False)
        self.assertEqual(gs["label_origin"], "ai_simulated_teacher")

    def test_review_trail(self):
        summary = _json("reports/v1.18/content_review_summary_v167.json")
        self.assertIs(summary["synthetic"], True)
        self.assertIs(summary["human_review"], False)
        self.assertEqual(summary["reviewer_type"], "ai_simulated_teacher")
        self.assertEqual(summary["total_items"], 21660)
        self.assertEqual(summary["verdicts"], {"pass_rubric": 21660})
        self.assertEqual(summary["by_layer"], {"core": 15753, "usage": 2535, "senses_phrases": 3295, "passage": 77})
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v167.tsv")
        self.assertEqual(len(ledger), 21660)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))
        self.assertTrue(all(r["verdict"] == "pass_rubric" for r in ledger))

    def test_holdout_eval(self):
        ho = _json("reports/v1.18/holdout_eval_v167.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["original_probe_overlap"], {"primary_holdout": 0, "junior_holdout": 0, "academic_holdout": 0})
        jc = ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]
        self.assertEqual(jc["covered"], 52)
        self.assertAlmostEqual(jc["coverage"], 0.65, places=4)

    def test_project_health_and_human_kit(self):
        h = _json("reports/v1.18/project_health_v167.json")
        self.assertEqual(h["version"], "1.67.0")
        self.assertEqual(h["example_translations"]["core_with_example_zh"], 15753)
        self.assertEqual(h["example_translations"]["usage_with_example_zh"], 2535)
        self.assertIs(h["example_translations"]["audit_passed"], True)
        self.assertEqual(h["topics"]["n_rows"], 9166)
        self.assertEqual(h["topics"]["n_words"], 8744)
        self.assertEqual(h["senses_phrases"]["n_entries"], 3295)
        self.assertEqual((h["stage_packs"]["with_sense"], h["stage_packs"]["with_phrase"], h["stage_packs"]["with_usage"]),
                         (7993, 5828, 19071))
        self.assertTrue((ROOT / "docs" / "PROJECT_HEALTH_v1.67.md").exists())
        kit = _json("reports/v1.18/human_review_kit_v167.json")
        self.assertEqual(kit["rows"], 80)
        self.assertEqual(kit["by_type"], {"usage": 30, "sense": 15, "phrase": 15, "passage": 14, "core": 6})
        self.assertIn("空白真人采集工具", kit["note"])
        self.assertIn("不代表已经获得真人数据", kit["note"])
        ws = _rows(ROOT / "reports" / "v1.18" / "human_review_worksheet_v167.tsv")
        self.assertEqual(len(ws), 80)
        cols = list(ws[0].keys())
        self.assertEqual(len(cols), 15)
        for col in cols[7:]:
            self.assertTrue(all((r.get(col) or "").strip() == "" for r in ws), col)

    def test_validity_study(self):
        vs = _json("reports/v1.18/validity_study_v167.json")
        self.assertEqual(vs["version"], "1.67.0")
        self.assertEqual(vs["data_origin"], "synthetic_demo")
        self.assertIs(vs["synthetic"], True)
        self.assertIs(vs["human_data"], False)
        self.assertIs(vs["real_evidence"], False)
        self.assertEqual(vs["sample"]["n_participants"], 300)
        self.assertEqual(vs["sample"]["n_items"], 100)
        self.assertEqual(vs["sample"]["n_responses"], 30000)
        self.assertIs(vs["rasch"]["converged"], True)
        self.assertAlmostEqual(vs["rasch"]["spearman_rasch_vs_cji"], 0.9752, places=4)
        self.assertAlmostEqual(vs["reliability"]["cronbach_alpha"], 0.9384, places=4)
        self.assertAlmostEqual(vs["reliability"]["split_half"]["spearman_brown"], 0.9412, places=4)
        irt = vs["irt_2pl"]
        self.assertIs(irt["converged"], True)
        self.assertEqual(irt["iterations"], 23)
        self.assertAlmostEqual(irt["recovery_vs_simulation_truth"]["difficulty_spearman"], 0.9771, places=4)
        self.assertAlmostEqual(irt["recovery_vs_simulation_truth"]["discrimination_spearman"], 0.7828, places=4)
        dif = vs["dif"]
        self.assertEqual(dif["flagged_count"], 4)
        sens = dif["sensitivity_check"]
        self.assertEqual(sens["true_positive_count"], 3)
        self.assertEqual(sens["false_positive_count"], 1)
        self.assertEqual(sens["true_positive_injected_detected"], ["frost", "hope", "labor"])
        self.assertEqual(sens["injected_shift_logit_group_B"], 1.0)
        for name in ("validity_study_v167.md", "validity_study_v167_2pl.tsv", "validity_study_v167_dif.tsv"):
            self.assertTrue((ROOT / "reports" / "v1.18" / name).exists(), name)

    def test_registration_and_ip_manifest(self):
        rs = _json("reports/v1.18/registration_stats_v167.json")
        self.assertEqual(rs["version"], "1.67.0")
        self.assertIs(rs["submitted"], False)
        da = rs["data_assets"]
        self.assertEqual(da["lexicon_rows"], 15753)
        self.assertEqual(da["core_content_rows"], 15753)
        self.assertEqual(da["usage_rows"], 2535)
        self.assertEqual(da["senses_phrases_rows"], 3295)
        self.assertEqual(da["word_topics_rows"], 9166)
        self.assertEqual(da["passages"], 77)
        self.assertEqual(da["semantic_gold_rows"], 80)
        ip = _json("reports/v1.18/ip_asset_manifest_v167.json")
        rows = _rows(ROOT / "reports" / "v1.18" / "ip_asset_manifest_v167.tsv")
        self.assertEqual(ip["files"], len(rows))
        self.assertGreater(len(rows), 800)
        self.assertEqual(len(ip["combined_sha256"]), 64)
        self.assertEqual(ip["version"], "1.67.0")

    def test_legal_and_docs(self):
        for rel in (
            "docs/UPGRADE_NOTES_v1.67.md",
            "docs/COMPLIANCE_AND_CONTENT_v1.67.md",
            "docs/CONTENT_REVIEW_TRAIL_v1.67.md",
            "docs/HUMAN_REVIEW_KIT_v1.67.md",
            "docs/PROVENANCE_v1.67.md",
            "docs/CONTENT_QUALITY_v1.67.md",
            "docs/PROJECT_HEALTH_v1.67.md",
            "docs/legal/REGISTRATION_MATERIALS_v1.67.md",
            "docs/legal/IP_COMPLIANCE_PACK_v1.67.md",
            "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md",
            "docs/legal/LAWYER_REVIEW_BRIEF_v1.67.md",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)
        for rel, tokens in {
            "README.md": ["v1.83 当前版本", "3,145", "4,535", "91 篇", "4.9916", "18.185", "23,524", "没有真实学生数据", "不是官方课标"],
            "docs/UPGRADE_NOTES_v1.67.md": ["1.67.0", "2,535", "3,295", "77 篇", "80 条", "2PL", "不是真人"],
            "CHANGELOG.md": ["## [1.67.0]", "2,535", "3,295", "4.994", "21,660", "synthetic_demo"],
            "NOTICE": ["1.83.0", "3,145", "2,852", "4,535", "9,314", "91 篇"],
        }.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, text, (rel, tok))
        for rel in ("README.md", "docs/UPGRADE_NOTES_v1.67.md", "NOTICE"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("同步教材", text)
            self.assertNotIn("配套教材", text)

    def test_doc_consistency(self):
        script = ROOT / "scripts" / "doc_consistency_v176.py"
        self.assertTrue(script.exists())
        spec = importlib.util.spec_from_file_location("doc_consistency_v176_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])

    def test_dist_contract(self):
        dist = ROOT / "dist_data" / "cijie-1.83.0"
        manifest = _json("dist_data/cijie-1.83.0/manifest.json")
        self.assertEqual(manifest["lexicon_version"], "1.83.0")
        counts = manifest["counts"]
        self.assertEqual(counts["lexicon"], 15753)
        self.assertEqual(counts["core_content"], 15753)
        self.assertEqual(counts["senses_phrases"], 4535)
        self.assertEqual(counts["word_topics"], 9314)
        self.assertEqual(counts["words_tagged"], 8848)
        self.assertEqual(counts["usage_notes"], 3145)
        self.assertEqual(counts["content_provenance"], 15753)
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        nd = (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, nd)
        self.assertEqual(nr, np_)
        st = _json("dist_data/cijie-1.83.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.83.0")
        self.assertEqual(st["totals"]["presets"], 11)
        self.assertEqual(st["totals"]["rows"], 31100)
        self.assertEqual(st["totals"]["with_core"], 31100)
        self.assertEqual(st["totals"]["with_sense"], 11082)
        self.assertEqual(st["totals"]["with_phrase"], 12794)
        self.assertEqual(st["totals"]["with_usage"], 23128)


if __name__ == "__main__":
    unittest.main()
