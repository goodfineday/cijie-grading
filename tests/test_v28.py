"""v1.25 回归测试：G5 100%、G6/G7 各 500、语料清单审计、多种子模拟与真人研究工具箱。"""

from __future__ import annotations

import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent
import sys

sys.path.insert(0, str(ROOT / "scripts"))
import corpus_manifest_audit  # noqa: E402


class V125Test(unittest.TestCase):
    def test_core_content_total_and_full_g1_g5(self) -> None:
        self.assertEqual(len(CORE_ENTRIES), 11387)
        counts = {}
        for e in CORE_ENTRIES:
            counts[e["grade_band"]] = counts.get(e["grade_band"], 0) + 1
        self.assertEqual(counts["G1"], 400)
        self.assertEqual(counts["G2"], 400)
        self.assertEqual(counts["G3"], 1579)
        self.assertEqual(counts["G4"], 1608)
        self.assertEqual(counts["G5"], 2496)
        self.assertEqual(counts["G6"], 2682)
        self.assertEqual(counts["G7"], 2222)
        self.assertIn("hurl", CORE_BY_WORD)
        self.assertIn("synthetic", CORE_BY_WORD)
        self.assertIn("irrigation", CORE_BY_WORD)

    def test_multiseed_study_is_synthetic(self) -> None:
        data = json.loads((ROOT / "reports/v1.18/ai_human_study_v125.json").read_text(encoding="utf-8"))
        self.assertTrue(data["synthetic"])
        self.assertEqual(data["n_runs"], 5)
        self.assertGreater(data["summary"]["teacher_icc"]["min"], 0.8)
        self.assertGreater(data["summary"]["retest_total_icc"]["min"], 0.8)

    def test_corpus_manifest_audit_valid_and_invalid(self) -> None:
        audit = json.loads((ROOT / "reports/v1.18/corpus_manifest_audit.json").read_text(encoding="utf-8"))
        self.assertTrue(audit["eligible"])
        self.assertEqual(audit["n_docs"], 65)
        self.assertEqual(audit["n_eligible"], 65)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "a.txt").write_text("The quiet river runs past the old mill.", encoding="utf-8")
            sha = hashlib.sha256((root / "a.txt").read_bytes()).hexdigest()
            m = root / "manifest.tsv"
            with m.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, delimiter="\t")
                w.writerow(["doc_id", "title", "author", "year", "license", "source_type", "file_path", "sha256", "word_count"])
                w.writerow(["D1", "River", "Author", "2026", "CC0-1.0", "public_domain", "a.txt", sha, "8"])
            ok = corpus_manifest_audit.audit_manifest(m, root)
            self.assertTrue(ok["eligible"])
            self.assertEqual(ok["n_eligible"], 1)
            bad = root / "manifest_bad.tsv"
            with bad.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, delimiter="\t")
                w.writerow(["doc_id", "title", "author", "year", "license", "source_type", "file_path", "sha256", "word_count"])
                w.writerow(["D2", "Textbook", "Unknown", "2024", "ALL-RIGHTS-RESERVED", "textbook", "a.txt", sha, "8"])
            r = corpus_manifest_audit.audit_manifest(bad, root)
            self.assertFalse(r["eligible"])
            issues = {i["issue"] for i in r["issues"]}
            self.assertIn("license_not_allowed", issues)
            self.assertIn("source_type_not_allowed", issues)

    def test_kit_and_gate_exist(self) -> None:
        kit = ROOT / "reports/v1.18/human_study_kit"
        self.assertTrue((kit / "teacher_rating_template.csv").exists())
        self.assertTrue((kit / "student_retest_template.csv").exists())
        self.assertTrue((kit / "CONSENT_TEMPLATE.md").exists())
        gate = json.loads((ROOT / "reports/v1.18/own_corpus_gate.json").read_text(encoding="utf-8"))
        self.assertFalse(gate["passed"])
        self.assertFalse(gate["can_replace_external_frequency"])


if __name__ == "__main__":
    unittest.main()

