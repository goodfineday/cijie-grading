"""v1.77.0 回归测试：三层教学目标、词性覆盖层、缺口队列、lint、可解码性、教师工具包、逐条状态与文档一致性。"""
from __future__ import annotations
import csv, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV177(unittest.TestCase):
    def test_version_metadata(self):
        self.assertEqual(cijie.__version__, "1.94.0")
        self.assertIn('version = "1.94.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.94.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(_json(".zenodo.json")["version"], "1.94.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.2")

    def test_lexical_overrides_audit(self):
        from cijie.lexical_overrides import LEXICAL_OVERRIDES, SUSPICIOUS_HEADWORDS, effective_row, override_profile
        self.assertEqual(len(LEXICAL_OVERRIDES), 6)
        self.assertEqual(len(SUSPICIOUS_HEADWORDS), 16)
        self.assertEqual(LEXICAL_OVERRIDES["beside"]["pos"], "prep")
        self.assertEqual(LEXICAL_OVERRIDES["spoke"]["entry_type"], "inflected")
        prof = override_profile()
        self.assertTrue(prof["synthetic"])
        self.assertFalse(prof["human_review"])
        self.assertFalse(prof["applied_to_core_lexicon"])
        a = _json("reports/v1.18/lexical_metadata_audit_v177.json")
        self.assertEqual((a["audited_headwords"], a["changed_by_override"], a["tier_moved_out_of_depth"]), (16, 5, 3))
        # 浅拷贝不写回调用方 dict
        row = {"word": "beside", "pos": "adv", "entry_type": "base"}
        eff = effective_row(row)
        self.assertEqual(row["pos"], "adv")
        self.assertEqual(eff["pos"], "prep")
        self.assertTrue(eff.get("lexical_override"))

    def test_teaching_tiers(self):
        from cijie.teaching_tiers_v177 import classify_teaching_tier, depth_adequacy, depth_demand
        self.assertEqual(classify_teaching_tier({"word": "book", "pos": "noun", "entry_type": "base"})["tier"], "depth")
        self.assertEqual(classify_teaching_tier({"word": "very", "pos": "adv", "entry_type": "base"})["tier"], "usage")
        self.assertEqual(classify_teaching_tier({"word": "spoke", "pos": "verb", "entry_type": "inflected"})["tier"], "recognition")
        self.assertEqual(classify_teaching_tier({"word": "beside", "pos": "adv", "entry_type": "base"})["tier"], "usage")
        d = depth_demand({"word": "book", "pos": "noun", "entry_type": "base", "zipf": 5.0, "grade_band": "G3"})
        self.assertGreaterEqual(d.get("expected_senses"), 1)
        self.assertGreaterEqual(d.get("expected_phrases"), 1)
        ad = depth_adequacy({"word": "book", "pos": "noun", "entry_type": "base"}, 0, 0)
        self.assertEqual(ad.get("sense_adequacy"), 0.0)
        self.assertEqual(ad.get("depth_gap_points"), ad.get("expected_senses", 1) + ad.get("expected_phrases", 1))

    def test_depth_profile(self):
        dp = _json("reports/v1.18/grade_depth_profile_v177.json")
        self.assertEqual(dp["version"], "1.77.0")
        self.assertTrue(dp["synthetic"])
        self.assertFalse(dp["human_review"])
        self.assertEqual((len(dp["presets"]), len(dp["grade_bands"])), (11, 7))
        jc = next(x for x in dp["presets"] if x["preset"] == "junior_core")
        self.assertEqual((jc["n_words"], jc["depth_targets"], jc["usage_targets"], jc["recognition_targets"]), (1800, 1454, 314, 32))
        self.assertEqual((jc["depth_sense_coverage_pct"], jc["depth_phrase_coverage_pct"], jc["depth_both_coverage_pct"]), (62.86, 64.86, 49.66))
        self.assertEqual((jc["depth_fully_adequate_pct"], jc["avg_depth_adequacy"], jc["usage_target_coverage_pct"]), (40.37, 0.6087, 100.0))
        g = {x["grade_band"]: x for x in dp["grade_bands"]}
        self.assertEqual(g["G1"]["depth_targets"], 256)
        self.assertEqual(g["G4"]["depth_sense_coverage_pct"], 7.93)
        self.assertEqual(g["G7"]["depth_sense_coverage_pct"], 0.45)
        self.assertEqual(g["G7"]["usage_targets"], 519)

    def test_priority_queues(self):
        pq = _json("reports/v1.18/priority_gap_queues_v177.json")
        self.assertEqual((pq["depth_queue_rows"], pq["usage_queue_rows"]), (33938, 1180))
        self.assertEqual(len(_tsv("reports/v1.18/priority_depth_gap_queue_v177.tsv")), 33938)
        self.assertEqual(len(_tsv("reports/v1.18/priority_usage_gap_queue_v177.tsv")), 1180)
        self.assertEqual(len(pq["presets"]), 11)
        self.assertEqual(pq["presets"]["junior_core"]["depth_gap_words"], 867)
        self.assertEqual(pq["presets"]["cet6_core"]["depth_gap_words"], 4647)
        self.assertEqual(pq["grade_bands"]["G4"]["depth_gap_words"], 1429)

    def test_content_lint(self):
        cl = _json("reports/v1.18/content_lint_v177.json")
        self.assertTrue(cl["passed"])
        self.assertEqual(len(cl["blockers"]), 0)
        self.assertEqual(len(cl["advisories"]), 3)
        self.assertEqual({k: v["rows"] for k, v in cl["layers"].items()}, {"core": 15753, "usage": 3145, "sense": 1921, "phrase": 2614})
        for layer in ("core", "usage", "sense", "phrase"):
            for k in ("empty_zh", "duplicate_example", "duplicate_zh_strict", "zh_no_cjk", "zh_length_suspect"):
                self.assertEqual(cl["layers"][layer][k], 0, f"{layer}.{k}")
        self.assertEqual(cl["phrase_verbatim_missing"], 522)

    def test_decodability(self):
        dec = _json("reports/v1.18/passage_decodability_v177.json")
        self.assertEqual(dec["total_passages"], 91)
        self.assertEqual(len(dec["by_grade"]), 7)
        self.assertTrue(all(v["passages"] == 13 for v in dec["by_grade"].values()))
        self.assertEqual(dec["by_grade"]["G1"]["mean_own_coverage_pct"], 81.81)
        self.assertEqual(dec["by_grade"]["G1"]["decodable_95_pct"], 7.69)
        self.assertEqual(dec["by_grade"]["G7"]["mean_own_coverage_pct"], 100.0)
        self.assertEqual(dec["by_grade"]["G7"]["decodable_95_pct"], 100.0)
        rem = _tsv("reports/v1.18/decodability_remediation_v177.tsv")
        self.assertEqual(len(rem), 31)
        self.assertEqual(dec["remediation_rows"], 31)
        self.assertTrue(all(float(r["own_band_coverage_pct"]) < 95.0 for r in rem))

    def test_teacher_evidence_kit_and_analysis(self):
        kit = _json("reports/v1.18/teacher_evidence_kit_v177.json")
        an = _json("reports/v1.18/teacher_review_analysis_v177.json")
        self.assertEqual(kit["status"], "awaiting_human_data")
        self.assertFalse(kit["real_human_data"])
        self.assertFalse(kit["human_review"])
        self.assertEqual((kit["teacher_review_assignments"], kit["primary_items"], kit["overlap_anchors"], kit["pairwise_judgments"]), (264, 240, 24, 40))
        self.assertEqual(len(kit["teacher_slots"]), 3)
        self.assertEqual(sum(kit["type_distribution"].values()), 264)
        tw = _tsv("reports/v1.18/teacher_review_worksheet_v177.tsv")
        pw = _tsv("reports/v1.18/teacher_pairwise_difficulty_v177.tsv")
        self.assertEqual((len(tw), len(pw)), (264, 40))
        cols = ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5", "teacher_id", "comment")
        self.assertTrue(all(not (r.get(c) or "").strip() for r in tw for c in cols))
        self.assertEqual((an["status"], an["teacher_review_completed"], an["pairwise_completed"]), ("awaiting_human_data", 0, 0))
        self.assertFalse(an["human_review"])

    def test_review_status_and_sdk(self):
        rs = _json("reports/v1.18/review_status_index_v177.json")
        rows = _tsv("data/cijie_review_status_v177.tsv")
        self.assertEqual((rs["rows"], rs["human_reviewed_rows"]), (23524, 0))
        self.assertEqual(rs["layers"], {"core": 15753, "usage": 3145, "senses_phrases": 4535, "passage": 91})
        self.assertEqual(len(rows), 23524)
        self.assertTrue(all(r["human_reviewed"] == "false" and r["review_status"] == "ai_simulated_pass_pending_human" for r in rows))
        self.assertEqual((ROOT / "data/cijie_review_status_v177.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src/cijie/data/cijie_review_status_v177.tsv").read_bytes().replace(b"\r\n", b"\n"))
        lk = cijie.lookup_word("apple")
        self.assertEqual(lk["content_review_status"], "ai_simulated_pass_pending_human")
        self.assertFalse(lk["content_human_reviewed"])
        self.assertEqual(lk["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(lk["human_reviewed"])
        self.assertFalse(lk["calibrated"])
        s = cijie.review_status_summary()
        self.assertEqual((s["rows"], s["human_reviewed_rows"], s["all_pending_human"]), (23524, 0, True))
        self.assertEqual(cijie.item_review_status("core", "apple")["review_status"], "ai_simulated_pass_pending_human")
        self.assertEqual(cijie.item_review_status("core", "not-a-word-xyz")["review_status"], "unknown")

    def test_data_contract_and_notice(self):
        m = _json("dist_data/cijie-1.94.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.94.0")
        self.assertEqual((m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]), (15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        st = _json("dist_data/cijie-1.94.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.94.0")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100, "with_sense": 11082, "with_phrase": 12794, "with_usage": 23128})
        self.assertFalse(st["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data/cijie-1.94.0/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
        for tok in ("v1.94.0", "dist_data/cijie-1.94.0", "23,524", "91 篇", "synthetic=true / human_review=false"):
            self.assertIn(tok, nt)

    def test_docs_history_guard_and_consistency(self):
        from scripts.doc_consistency_v177 import check
        out = check()
        self.assertTrue(out["ok"], out["issues"])
        hg = _json("reports/v1.18/history_guard_v177.json")
        self.assertTrue(hg["ok"])
        for name in ("MODEL_CARD.md", "DATA_CARD.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0]
            for tok in ("4,419", "1,873", "2,546", "3,115", "23,378"):
                self.assertIn(tok, block)
            for tok in ("4,535", "3,145", "23,524"):
                self.assertNotIn(tok, block)

    def test_health_and_evidence_guardrails(self):
        h = _json("reports/v1.18/project_health_v177.json")
        self.assertEqual(h["version"], "1.77.0")
        self.assertEqual(h["counts"]["lexicon"], 15753)
        self.assertEqual(h["counts"]["usage"], 3145)
        self.assertEqual(h["content_lint"]["passed"], True)
        self.assertEqual(h["decodability"]["remediation_rows"], 31)
        self.assertEqual(h["teacher_evidence"]["status"], "awaiting_human_data")
        ev = cijie.evidence_profile()
        self.assertEqual(ev["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(ev["human_reviewed"])
        self.assertFalse(ev["real_student_data"])
        self.assertFalse(ev["calibrated"])
        self.assertFalse(ev["calibration_gate_eligible"])
        # 旧质量审计基线未被 v1.77 破坏
        q = _json("reports/v1.18/quality_audit_v176.json")
        self.assertTrue(q["passed"])
        self.assertEqual((q["usage_layer"]["notes"], q["senses_phrases_layer"]["entries"]), (3145, 4535))


if __name__ == "__main__":
    unittest.main()
