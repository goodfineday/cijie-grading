"""v1.71.0 回归测试：用法缺口清零、义项短语扩容、A4 打印教师讲义、学段包对齐与全层台账。"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
import sys
import tempfile
import unittest
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import cijie
from cijie import TEACHER_PACK_SCHEMA, export_teacher_pack
from cijie.senses_phrases import PHRASE_BY_TEXT, phrase_for_text
from cijie.teacher_pack import PACK_FILES


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV171Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.86.0")
        self.assertIn('version = "1.86.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.86.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        zen = _json(".zenodo.json")
        self.assertEqual(zen["version"], "1.86.0")
        self.assertEqual(zen["publication_date"], "2026-12-28")
        self.assertTrue(hasattr(cijie, "TEACHER_PACK_SCHEMA"))
        self.assertTrue(callable(cijie.export_teacher_pack))

    def test_usage_v171(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3145)
        self.assertEqual(len({r["example_original"] for r in usage}), 3145)
        self.assertEqual(dict(Counter(r["grade_band"] for r in usage)),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        for fn, want in (("usage_new_01.txt", 56), ("usage_new_02.txt", 56), ("usage_new_03.txt", 56),
                         ("usage_new_04.txt", 53), ("usage_new_05.txt", 63)):
            src = ROOT / "sources" / "v1.71" / fn
            lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), want, fn)
            self.assertTrue(all(len(ln.split("|")) == 8 for ln in lines), fn)

    def test_senses_phrases_v171_and_lookup(self):
        sp = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
        self.assertEqual(len(sp), 4535)
        self.assertEqual(Counter(r["type"] for r in sp), {"sense": 1921, "phrase": 2614})
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in sp))
        self.assertEqual(len({r["example_zh"] for r in sp}), 4535)
        # 大写短语查找修复：字典键统一小写，phrase_for_text 可命中
        self.assertTrue(all(k == k.lower() for k in PHRASE_BY_TEXT))
        hit = phrase_for_text("on Saturday morning")
        self.assertIsNotNone(hit)
        self.assertEqual(hit["phrase"], "on Saturday morning")

    def test_teacher_pack_print_pack(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            r1 = export_teacher_pack(preset="junior_core", out_dir=base / "pack_a", limit=12, generated_at="2026-12-27")
            r2 = export_teacher_pack(preset="junior_core", out_dir=base / "pack_b", limit=12, generated_at="2026-12-27")
            self.assertTrue(r1["ok"])
            self.assertEqual(r1["schema"], TEACHER_PACK_SCHEMA)
            self.assertEqual(set(PACK_FILES), {"teacher_guide.md", "preteach_list.tsv", "usage_focus.md",
                                               "review_checklist.md", "passage_lesson.md", "print_pack.html",
                                               "parent_report_template.md"})
            for name in PACK_FILES + ("manifest.json",):
                self.assertTrue((base / "pack_a" / name).is_file(), name)
            html = (base / "pack_a" / "print_pack.html").read_text(encoding="utf-8")
            self.assertNotRegex(html, r"https?://|<script\b|\bsrc\s*=")
            self.assertIn("@media print", html)
            self.assertIn("@page", html)
            self.assertIn("A4", html)
            for token in ("预教词表", "用法聚焦", "原创短文", "参考答案", "课堂输出任务",
                          "synthetic=true / human_review=false"):
                self.assertIn(token, html)
            self.assertEqual((base / "pack_a.zip").read_bytes(), (base / "pack_b.zip").read_bytes())
            with zipfile.ZipFile(base / "pack_a.zip") as zf:
                self.assertEqual(set(zf.namelist()), set(PACK_FILES) | {"manifest.json"})

    def test_teacher_pack_print_pack_escapes_html(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            export_teacher_pack(words=["book", "happy", "computer"], out_dir=base / "wc", limit=12, bundle=False)
            html = (base / "wc" / "print_pack.html").read_text(encoding="utf-8")
            self.assertIn("<!doctype html>", html.lower())
            self.assertIn("book", html)
            self.assertNotIn("<script", html.lower())


class TestV171Reports(unittest.TestCase):
    def test_quality_and_review(self):
        q = _json("reports/v1.18/quality_audit_v171.json")
        self.assertEqual(q["version"], "1.71.0")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["usage_layer"]["notes"], 3085)
        self.assertEqual(q["usage_layer"]["words_covered"], 2822)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 3085)
        self.assertEqual(q["usage_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["senses_phrases_layer"]["entries"], 3498)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        sim = _json("reports/v1.18/ai_human_sim_review_v171.json")
        self.assertEqual(sim["sample_size"], 500)
        self.assertIs(sim["synthetic"], True)
        self.assertIs(sim["human_review"], False)
        self.assertAlmostEqual(sim["overall_mean"], 4.9855, places=6)
        self.assertEqual(sim["below_4_count"], 0)
        self.assertEqual(sim["by_type"]["passage"]["n"], 91)
        tr = _json("reports/v1.18/content_review_summary_v171.json")
        self.assertEqual(tr["total_items"], 22427)
        self.assertEqual(tr["verdicts"], {"pass_rubric": 22427})
        self.assertIs(tr["synthetic"], True)
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v171.tsv")
        self.assertEqual(len(ledger), 22427)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))

    def test_depth_gap_and_provenance(self):
        dp = _json("reports/v1.18/grade_depth_profile_v171.json")
        self.assertEqual(len(dp["presets"]), 11)
        jc = next(x for x in dp["presets"] if x["preset"] == "junior_core")
        self.assertEqual((jc["usage_coverage_pct"], jc["sense_coverage_pct"], jc["phrase_coverage_pct"], jc["topic_coverage_pct"]),
                         (100.0, 39.78, 42.61, 54.56))
        gap = _json("reports/v1.18/junior_gap_queue_v171.json")
        self.assertEqual(gap["preset_words"], 1800)
        self.assertEqual(gap["gap_words"], 1354)
        self.assertEqual(gap["complete_words"], 446)
        self.assertEqual(gap["missing_usage_words"], 0)
        self.assertEqual(gap["missing_sense_words"], 1084)
        self.assertEqual(gap["missing_phrase_words"], 1033)
        self.assertIn("not used", gap["selection_basis"])
        self.assertEqual(len(_rows(ROOT / "reports" / "v1.18" / "junior_gap_queue_v171.tsv")), 1354)
        prov = _json("reports/v1.18/full_content_provenance_v171.json")
        self.assertEqual(prov["total_rows"], 22427)
        self.assertEqual(prov["unattributed_core"], 0)
        self.assertEqual(prov["unattributed_usage"], 0)
        self.assertEqual({k: v["n"] for k, v in prov["by_layer"].items()},
                         {"core": 15753, "usage": 3085, "senses_phrases": 3498, "passages": 91})
        p_rows = _rows(ROOT / "reports" / "v1.18" / "full_content_provenance_v171.tsv")
        self.assertEqual(len(p_rows), 22427)
        self.assertTrue(all(r["origin"] == "cijie_original_authorship" for r in p_rows))
        self.assertTrue(all(r["license"] == "CiJie-Original-Content-1.0" for r in p_rows))
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in p_rows))

    def test_remediation_and_content_quality(self):
        rem = _json("reports/v1.18/content_remediation_queue_v171.json")
        self.assertEqual(rem["flagged_rows"], 1136)
        self.assertEqual(rem["exported_rows"], 300)
        self.assertEqual(rem["priority_counts"], {"medium": 403, "low": 733})
        cq = _json("reports/v1.18/content_quality_v171.json")
        self.assertEqual(cq["counts"]["usage"], 3085)
        self.assertEqual(cq["counts"]["usage_words"], 2822)
        self.assertEqual((cq["counts"]["senses"], cq["counts"]["phrases"]), (1518, 1980))
        self.assertAlmostEqual(cq["usage_coverage"]["top2000"]["coverage_pct"], 95.90, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top3000"]["coverage_pct"], 82.90, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top5000"]["coverage_pct"], 54.56, places=2)
        ho = _json("reports/v1.18/holdout_eval_v171.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]["covered"], 52)
        self.assertEqual(ho["sets"]["academic_holdout"]["relevant_coverage"]["senior_core"]["covered"], 101)

    def test_teacher_pack_review(self):
        tp = _json("reports/v1.18/teacher_pack_review_v171.json")
        self.assertIs(tp["synthetic"], True)
        self.assertIs(tp["human_review"], False)
        self.assertIs(tp["real_classroom_trial"], False)
        self.assertIs(tp["checks_ok"], True)
        self.assertEqual(len(tp["demo"]["files"]), 7)
        self.assertGreaterEqual(tp["overall_1_to_5"], 4.0)

    def test_health_registration_and_dist(self):
        h = _json("reports/v1.18/project_health_v171.json")
        self.assertEqual(h["version"], "1.71.0")
        self.assertEqual(h["usage"]["n_notes"], 3085)
        self.assertEqual(h["usage"]["words_covered"], 2822)
        self.assertEqual(h["stage_packs"]["with_usage"], 22973)
        self.assertEqual(h["stage_packs"]["with_phrase"], 8901)
        self.assertEqual(h["full_content_provenance_v171"]["total_rows"], 22427)
        self.assertEqual(h["teacher_pack_review"]["overall_1_to_5"], 4.5)
        rs = _json("reports/v1.18/registration_stats_v171.json")
        self.assertIs(rs["submitted"], False)
        self.assertEqual(rs["data_assets"]["usage_rows"], 3085)
        self.assertEqual(rs["data_assets"]["senses_phrases_rows"], 3498)
        m = _json("dist_data/cijie-1.71.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.71.0")
        self.assertEqual(m["counts"]["usage_notes"], 3085)
        self.assertEqual(m["counts"]["senses_phrases"], 3498)
        st = _json("dist_data/cijie-1.71.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.71.0")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 8308, "with_phrase": 8901, "with_usage": 22973})
        # 学段包与 SDK 的短语挂载一致
        jc = _rows(ROOT / "dist_data" / "cijie-1.71.0" / "stage_packs" / "junior_core.tsv")
        self.assertEqual(len(jc), 1800)
        self.assertTrue(all(int(r["usage_notes_n"]) >= 1 for r in jc))
        self.assertEqual(sum(1 for r in jc if int(r["senses_n"]) > 0), 716)
        self.assertEqual(sum(1 for r in jc if int(r["phrases_n"]) > 0), 767)

    def test_simulations_remain_honest(self):
        cat = _json("reports/v1.18/cat_eval_v171.json")
        self.assertIs(cat["synthetic"], True)
        self.assertIs(cat["human_data"], False)
        self.assertIs(cat["calibration_gate_demo"]["eligible"], False)
        self.assertAlmostEqual(cat["results"]["cat"]["rmse"], 0.3457, places=4)
        eff = _json("reports/v1.18/efficacy_trial_sim_v171.json")
        self.assertIs(eff["synthetic"], True)
        self.assertIs(eff["real_evidence"], False)
        self.assertIs(eff["calibration_gate_demo"]["eligible"], False)
        self.assertAlmostEqual(eff["primary"]["gain_diff_treatment_minus_control"], 4.2978, places=4)
        panel = _json("reports/v1.18/ai_expert_panel_v171.json")
        self.assertIs(panel["synthetic"], True)
        self.assertIs(panel["human_review"], False)
        self.assertEqual(panel["overall"]["overall_score_1_to_5"], 4.0)

    def test_docs_and_ip_manifest(self):
        for name in ("UPGRADE_NOTES_v1.71.md", "CONTENT_QUALITY_v1.71.md", "PROVENANCE_v1.71.md",
                     "COMPLIANCE_AND_CONTENT_v1.71.md", "HUMAN_REVIEW_KIT_v1.71.md",
                     "PILOT_PROTOCOL_v1.71.md", "CALIBRATION_POLICY_v1.71.md",
                     "CONTENT_REVIEW_TRAIL_v1.71.md", "PROJECT_HEALTH_v1.71.md",
                     "AI_EXPERT_PANEL_REVIEW_v1.71.md", "GRADE_DEPTH_PROFILE_v1.71.md",
                     "TEACHER_PACK_REVIEW_v1.71.md"):
            self.assertTrue((ROOT / "docs" / name).exists(), name)
        for name in ("PILOT_CONSENT_TEMPLATES_v1.71.md", "REGISTRATION_MATERIALS_v1.71.md",
                     "IP_COMPLIANCE_PACK_v1.71.md", "LAWYER_REVIEW_BRIEF_v1.71.md",
                     "AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.71.md"):
            self.assertTrue((ROOT / "docs" / "legal" / name).exists(), name)
        ip = _json("reports/v1.18/ip_asset_manifest_v171.json")
        rows = _rows(ROOT / "reports" / "v1.18" / "ip_asset_manifest_v171.tsv")
        self.assertEqual(ip["version"], "1.71.0")
        self.assertEqual(ip["files"], len(rows))
        self.assertEqual(len(ip["combined_sha256"]), 64)

    def test_doc_consistency(self):
        script = ROOT / "scripts" / "doc_consistency_v176.py"
        self.assertTrue(script.exists())
        spec = importlib.util.spec_from_file_location("doc_consistency_v176_t", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)
        out = mod.check()
        self.assertTrue(out["ok"], out["issues"])

    def test_rebuild_helper_exists(self):
        self.assertTrue((ROOT / "scripts" / "rebuild_v171.py").exists())


if __name__ == "__main__":
    unittest.main()
