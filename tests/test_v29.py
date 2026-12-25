"""v1.26 回归测试：原创语料包、真人研究工具箱演练、G6/G7 主题迷你包与版本。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_own_corpus_zipf  # noqa: E402
import corpus_manifest_audit  # noqa: E402


class V126Test(unittest.TestCase):
    def test_version_and_core(self) -> None:
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(len(CORE_ENTRIES), 11387)
        for w in ("aggregate", "optimization", "validation"):
            self.assertIn(w, CORE_BY_WORD)

    def test_original_corpus_pack(self) -> None:
        manifest = ROOT / "data/own_corpus/manifest.tsv"
        texts = ROOT / "data/own_corpus/texts"
        audit = corpus_manifest_audit.audit_manifest(manifest, texts)
        self.assertTrue(audit["eligible"])
        self.assertEqual(audit["n_docs"], 65)
        self.assertGreaterEqual(audit["total_words"], 4200)
        got, docs = build_own_corpus_zipf.collect_texts(True, manifest, texts)
        self.assertEqual(docs, 65)
        self.assertGreaterEqual(len(got), 65)

    def test_pilot_is_synthetic(self) -> None:
        p = ROOT / "reports/v1.18/human_study_pilot_v126.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        self.assertFalse(data["is_real_data"])
        self.assertTrue(data["synthetic_pilot"])
        self.assertFalse(data["teacher"]["is_real_data"])
        self.assertFalse(data["student"]["is_real_data"])
        self.assertGreater(data["teacher"]["overall"]["icc_2_1"], 0.8)
        self.assertGreater(data["student"]["total_score_icc_2_1"], 0.8)
        self.assertEqual(data["student"]["n_students"], 45)

    def test_corpus_report(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/own_corpus_zipf_report.json").read_text(encoding="utf-8"))
        self.assertEqual(r["manifest_docs_included"], 35)  # 基础词频池 v1.29 快照（35 篇），现代 32 篇另走补充通道
        self.assertGreaterEqual(r["total_tokens"], 80000)
        gate = json.loads((ROOT / "reports/v1.18/own_corpus_gate.json").read_text(encoding="utf-8"))
        self.assertFalse(gate["passed"])


if __name__ == "__main__":
    unittest.main()

