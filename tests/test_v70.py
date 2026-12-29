"""v1.70.0 回归测试：G4/G5 用法扩容、教师产品包、学段深度画像、缺口队列、全层来源台账与治理材料。"""
from __future__ import annotations

import csv
import importlib.util
import json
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
from cijie.teacher_pack import PACK_FILES


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV170Data(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.93.0")
        self.assertIn('version = "1.93.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.93.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        zen = _json(".zenodo.json")
        self.assertEqual(zen["version"], "1.93.0")
        self.assertEqual(zen["publication_date"], "2026-12-29")
        self.assertTrue(hasattr(cijie, "TEACHER_PACK_SCHEMA"))
        self.assertTrue(callable(cijie.export_teacher_pack))

    def test_usage_expansion(self):
        usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
        self.assertEqual(len(usage), 3145)
        self.assertEqual(len({r["word"].lower() for r in usage}), 2852)
        self.assertTrue(all((r.get("example_zh") or "").strip() for r in usage))
        self.assertEqual(len({r["example_zh"] for r in usage}), 3145)
        self.assertEqual(len({r["example_original"] for r in usage}), 3145)
        self.assertEqual(Counter(r["grade_band"] for r in usage),
                         {"G1": 251, "G2": 414, "G3": 1057, "G4": 415, "G5": 481, "G6": 390, "G7": 137})
        self.assertEqual((ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n"))
        for fn in ("usage_new_01.txt", "usage_new_02.txt"):
            src = ROOT / "sources" / "v1.70" / fn
            lines = [ln for ln in src.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), 80, fn)
            self.assertTrue(all(len(ln.split("|")) == 8 for ln in lines), fn)

    def test_teacher_pack_preset_and_determinism(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            r1 = export_teacher_pack(preset="junior_core", out_dir=base / "pack_a", limit=12, generated_at="2026-12-27")
            r2 = export_teacher_pack(preset="junior_core", out_dir=base / "pack_b", limit=12, generated_at="2026-12-27")
            self.assertTrue(r1["ok"])
            self.assertEqual(r1["schema"], TEACHER_PACK_SCHEMA)
            self.assertEqual(r1["count"], 12)
            self.assertEqual(r1["manifest"]["source"]["type"], "preset")
            self.assertEqual(r1["manifest"]["source"]["preset"], "junior_core")
            self.assertIs(r1["manifest"]["synthetic"], True)
            self.assertIs(r1["manifest"]["human_review"], False)
            for name in PACK_FILES + ("manifest.json",):
                self.assertTrue((base / "pack_a" / name).is_file(), name)
            for name in PACK_FILES:
                self.assertGreater((base / "pack_a" / name).stat().st_size, 20)
            self.assertEqual((base / "pack_a.zip").read_bytes(), (base / "pack_b.zip").read_bytes())
            with zipfile.ZipFile(base / "pack_a.zip") as zf:
                names = set(zf.namelist())
                self.assertEqual(names, set(PACK_FILES) | {"manifest.json"})
            guide = (base / "pack_a" / "teacher_guide.md").read_text(encoding="utf-8")
            self.assertIn("synthetic=true / human_review=false", guide)
            pre = _rows(base / "pack_a" / "preteach_list.tsv")
            self.assertEqual(len(pre), 12)
            self.assertTrue(all((r.get("example_zh") or "").strip() for r in pre))
            self.assertIn("短文", (base / "pack_a" / "passage_lesson.md").read_text(encoding="utf-8"))

    def test_teacher_pack_words_and_limits(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            r = export_teacher_pack(words=["book", "happy", "computer"], out_dir=base / "wc", limit=12, bundle=False)
            self.assertEqual(r["count"], 3)
            self.assertIsNone(r["bundle"])
            self.assertEqual(r["manifest"]["source"]["type"], "wordlist")
            with self.assertRaises(ValueError):
                export_teacher_pack(words=["book"], out_dir=base / "bad1", limit=0)
            with self.assertRaises(ValueError):
                export_teacher_pack(preset="junior_core", out_dir=base / "bad2", limit=201)
            with self.assertRaises(ValueError):
                export_teacher_pack(out_dir=base / "bad3")
            with self.assertRaises(ValueError):
                export_teacher_pack(words=["book"], preset="junior_core", out_dir=base / "bad4")


class TestV170Reports(unittest.TestCase):
    def test_quality_and_review(self):
        q = _json("reports/v1.18/quality_audit_v170.json")
        self.assertEqual(q["version"], "1.70.0")
        self.assertIs(q["passed"], True)
        self.assertEqual(q["usage_layer"]["notes"], 2805)
        self.assertEqual(q["usage_layer"]["words_covered"], 2561)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 2805)
        self.assertEqual(q["usage_layer"]["duplicate_examples_n"], 0)
        self.assertEqual(q["senses_phrases_layer"]["checks_failed"], 0)
        sim = _json("reports/v1.18/ai_human_sim_review_v170.json")
        self.assertEqual(sim["sample_size"], 500)
        self.assertIs(sim["synthetic"], True)
        self.assertIs(sim["human_review"], False)
        self.assertAlmostEqual(sim["overall_mean"], 4.9865, places=6)
        self.assertEqual(sim["below_4_count"], 0)
        self.assertEqual(sim["by_type"]["passage"]["n"], 91)
        tr = _json("reports/v1.18/content_review_summary_v170.json")
        self.assertEqual(tr["total_items"], 21944)
        self.assertEqual(tr["verdicts"], {"pass_rubric": 21944})
        self.assertIs(tr["synthetic"], True)
        ledger = _rows(ROOT / "reports" / "v1.18" / "content_review_ledger_v170.tsv")
        self.assertEqual(len(ledger), 21944)
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in ledger))

    def test_depth_gap_and_provenance(self):
        dp = _json("reports/v1.18/grade_depth_profile_v170.json")
        self.assertEqual(len(dp["presets"]), 11)
        jc = next(x for x in dp["presets"] if x["preset"] == "junior_core")
        self.assertEqual((jc["usage_coverage_pct"], jc["sense_coverage_pct"], jc["phrase_coverage_pct"], jc["topic_coverage_pct"]),
                         (87.56, 38.11, 34.94, 54.56))
        gap = _json("reports/v1.18/junior_gap_queue_v170.json")
        self.assertEqual(gap["preset_words"], 1800)
        self.assertEqual(gap["gap_words"], 1411)
        self.assertEqual(gap["complete_words"], 389)
        self.assertEqual(gap["missing_usage_words"], 224)
        self.assertEqual(gap["missing_sense_words"], 1114)
        self.assertEqual(gap["missing_phrase_words"], 1171)
        self.assertIn("not used", gap["selection_basis"])
        gap_rows = _rows(ROOT / "reports" / "v1.18" / "junior_gap_queue_v170.tsv")
        self.assertEqual(len(gap_rows), 1411)
        prov = _json("reports/v1.18/full_content_provenance_v170.json")
        self.assertEqual(prov["total_rows"], 21944)
        self.assertEqual(prov["unattributed_core"], 0)
        self.assertEqual(prov["unattributed_usage"], 0)
        self.assertEqual({k: v["n"] for k, v in prov["by_layer"].items()},
                         {"core": 15753, "usage": 2805, "senses_phrases": 3295, "passages": 91})
        p_rows = _rows(ROOT / "reports" / "v1.18" / "full_content_provenance_v170.tsv")
        self.assertEqual(len(p_rows), 21944)
        self.assertTrue(all(r["origin"] == "cijie_original_authorship" for r in p_rows))
        self.assertTrue(all(r["license"] == "CiJie-Original-Content-1.0" for r in p_rows))
        self.assertTrue(all(r["synthetic"] == "true" and r["human_review"] == "false" for r in p_rows))

    def test_remediation_and_content_quality(self):
        rem = _json("reports/v1.18/content_remediation_queue_v170.json")
        self.assertEqual(rem["flagged_rows"], 1136)
        self.assertEqual(rem["exported_rows"], 300)
        self.assertEqual(rem["priority_counts"], {"medium": 403, "low": 733})
        cq = _json("reports/v1.18/content_quality_v170.json")
        self.assertEqual(cq["counts"]["usage"], 2805)
        self.assertEqual(cq["counts"]["usage_words"], 2561)
        self.assertAlmostEqual(cq["usage_coverage"]["top2000"]["coverage_pct"], 95.00, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top3000"]["coverage_pct"], 80.50, places=2)
        self.assertAlmostEqual(cq["usage_coverage"]["top5000"]["coverage_pct"], 50.76, places=2)
        ho = _json("reports/v1.18/holdout_eval_v170.json")
        self.assertIs(ho["used_for_selection"], False)
        self.assertEqual(ho["sets"]["junior_holdout"]["relevant_coverage"]["junior_core"]["covered"], 52)
        self.assertEqual(ho["sets"]["academic_holdout"]["relevant_coverage"]["senior_core"]["covered"], 101)

    def test_health_registration_and_dist(self):
        h = _json("reports/v1.18/project_health_v176.json")
        self.assertEqual(h["version"], "1.76.0")
        self.assertEqual(h["usage"]["n_notes"], 3145)
        self.assertEqual(h["usage"]["words_covered"], 2852)
        self.assertEqual(h["stage_packs"]["with_usage"], 23128)
        self.assertEqual(h["full_content_provenance_v176"]["total_rows"], 23524)
        rs = _json("reports/v1.18/registration_stats_v176.json")
        self.assertIs(rs["submitted"], False)
        self.assertEqual(rs["data_assets"]["usage_rows"], 3145)
        m = _json("dist_data/cijie-1.93.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.93.0")
        self.assertEqual(m["counts"]["usage_notes"], 3145)
        st = _json("dist_data/cijie-1.93.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.93.0")
        self.assertEqual(st["totals"], {"presets": 11, "rows": 31100, "with_core": 31100,
                                        "with_sense": 11082, "with_phrase": 12794, "with_usage": 23128})
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data" / "cijie-1.93.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("v1.93.0", "3,145", "2,852", "23,524", "23,128"):
            self.assertIn(tok, nt)

    def test_simulations_remain_honest(self):
        cat = _json("reports/v1.18/cat_eval_v170.json")
        self.assertIs(cat["synthetic"], True)
        self.assertIs(cat["human_data"], False)
        self.assertIs(cat["calibration_gate_demo"]["eligible"], False)
        self.assertAlmostEqual(cat["results"]["cat"]["rmse"], 0.3457, places=4)
        eff = _json("reports/v1.18/efficacy_trial_sim_v170.json")
        self.assertIs(eff["synthetic"], True)
        self.assertIs(eff["real_evidence"], False)
        self.assertIs(eff["calibration_gate_demo"]["eligible"], False)
        self.assertAlmostEqual(eff["primary"]["gain_diff_treatment_minus_control"], 4.2978, places=4)
        panel = _json("reports/v1.18/ai_expert_panel_v170.json")
        self.assertIs(panel["synthetic"], True)
        self.assertIs(panel["human_review"], False)
        self.assertEqual(panel["overall"]["overall_score_1_to_5"], 4.0)

    def test_docs_and_ip_manifest(self):
        for name in ("UPGRADE_NOTES_v1.70.md", "CONTENT_QUALITY_v1.70.md", "PROVENANCE_v1.70.md",
                     "COMPLIANCE_AND_CONTENT_v1.70.md", "HUMAN_REVIEW_KIT_v1.70.md",
                     "PILOT_PROTOCOL_v1.70.md", "CALIBRATION_POLICY_v1.70.md",
                     "CONTENT_REVIEW_TRAIL_v1.70.md", "PROJECT_HEALTH_v1.70.md",
                     "AI_EXPERT_PANEL_REVIEW_v1.70.md", "GRADE_DEPTH_PROFILE_v1.70.md"):
            self.assertTrue((ROOT / "docs" / name).exists(), name)
        for name in ("PILOT_CONSENT_TEMPLATES_v1.70.md", "REGISTRATION_MATERIALS_v1.70.md",
                     "IP_COMPLIANCE_PACK_v1.70.md", "LAWYER_REVIEW_BRIEF_v1.70.md",
                     "AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.70.md"):
            self.assertTrue((ROOT / "docs" / "legal" / name).exists(), name)
        ip = _json("reports/v1.18/ip_asset_manifest_v170.json")
        rows = _rows(ROOT / "reports" / "v1.18" / "ip_asset_manifest_v170.tsv")
        self.assertEqual(ip["version"], "1.70.0")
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
        self.assertTrue((ROOT / "scripts" / "rebuild_v170.py").exists())


if __name__ == "__main__":
    unittest.main()
