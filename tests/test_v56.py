"""v1.55 回归测试：可信度文档一致性、真实效度工具、诚实边界与发布元数据。"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import random
import tempfile
import unittest
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parent.parent


def _load_script(name: str):
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class TestV56(unittest.TestCase):
    def test_doc_consistency_v155(self):
        mod = _load_script("doc_consistency_v155")
        result = mod.check()
        self.assertEqual(result["issues"], [])
        self.assertTrue(result["ok"])
        mod156 = _load_script("doc_consistency_v156")
        result156 = mod156.check()
        self.assertEqual(result156["issues"], [])
        self.assertTrue(result156["ok"])

    def test_model_and_data_cards(self):
        model = (ROOT / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8")
        data = (ROOT / "docs" / "DATA_CARD.md").read_text(encoding="utf-8")
        playbook = (ROOT / "docs" / "REAL_VALIDATION_PLAYBOOK.md").read_text(encoding="utf-8")
        roadmap = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")
        for token in ("不是官方课标", "高利害", "35.76%", "synthetic=true", "human_review=false"):
            self.assertIn(token, model)
        for token in ("15,753", "15,753", "3,046", "31,100", "100%"):
            self.assertIn(token, data)
        for token in ("`participant_id`", "`item_id`", "`correct`", "0 / 1"):
            self.assertIn(token, playbook)
        self.assertIn("--attest-real", playbook)
        self.assertIn("v2.0", roadmap)
        self.assertIn("当前未完成", roadmap)

    def test_zenodo_and_citation_versions(self):
        z = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
        self.assertEqual(z["version"], cijie.__version__)
        self.assertEqual(z["license"], "other-open")
        self.assertIn("DOI has not yet been minted", z["notes"])
        cit = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn(f"version: {cijie.__version__}", cit)
        for stale in ("8,193", "G5 60.04%", "41 themes"):
            self.assertNotIn(stale, cit)
        self.assertIn("15,753-word", cit)
        self.assertIn("real student", cit)

    def test_sample_adequacy_thresholds(self):
        mod = _load_script("real_efficacy_v155")
        self.assertEqual(mod.sample_adequacy(49, 100, 1000), "insufficient")
        self.assertEqual(mod.sample_adequacy(50, 100, 1000), "pilot")
        self.assertEqual(mod.sample_adequacy(99, 300, 10000), "pilot")
        self.assertEqual(mod.sample_adequacy(100, 300, 10000), "formal")

    def test_real_cohort_requires_attestation(self):
        mod = _load_script("real_efficacy_v155")
        rows = [{"participant_id": "p1", "item_id": "apple", "correct": "1"}]
        rep = mod.analyze_responses(rows, {"apple": {"cji": 1.0}}, cohort="real", attested=False)
        self.assertFalse(rep["ok"])
        self.assertIn("--attest-real", rep["error"])
        self.assertFalse(rep["real_evidence"])

    def test_synthetic_demo_end_to_end(self):
        mod = _load_script("real_efficacy_v155")
        rng = random.Random(155)
        words = [
            "cat", "dog", "apple", "water", "book", "run", "jump", "happy", "family", "school",
            "morning", "friend", "teacher", "garden", "window", "market", "bridge", "travel", "weather", "holiday",
            "ancient", "strategy", "evidence", "tradition", "environment", "technology", "efficient", "perspective", "necessary", "significant",
        ]
        lexicon = {}
        rows = []
        for idx, w in enumerate(words):
            cji = round(1.5 + idx * 0.16, 3)
            lexicon[w] = {"cji": cji, "gai": round(max(0.0, cji - 0.2), 3), "zipf": round(6.0 - idx * 0.12, 3)}
            b = (cji - 3.5) * 1.2
            for p in range(60):
                theta = rng.gauss(0.0, 1.3)
                prob = 1.0 / (1.0 + math.exp(-(theta - b)))
                rows.append({"participant_id": f"s{p:03d}", "item_id": w, "correct": "1" if rng.random() < prob else "0"})

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            csv_path = td / "responses.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["participant_id", "item_id", "correct"])
                w.writeheader()
                w.writerows(rows)
            out = td / "out"
            code = mod.main(["--input", str(csv_path), "--out", str(out), "--cohort", "synthetic_demo", "--min-matched", "10"])
            self.assertEqual(code, 0)
            rep = json.loads((out / "real_efficacy_report.json").read_text(encoding="utf-8"))
            self.assertTrue(rep["ok"])
            self.assertTrue(rep["synthetic"])
            self.assertEqual(rep["data_origin"], "synthetic_demo")
            self.assertFalse(rep["real_evidence"])
            self.assertEqual(rep["sample"]["sample_adequacy"], "insufficient")
            rho = rep["validity"]["spearman_rasch_vs_cji"]
            self.assertIsNotNone(rho)
            self.assertGreater(rho, 0.3)
            self.assertIsNotNone(rep["validity"]["spearman_rasch_vs_cji_ci95"])
            self.assertTrue((out / "item_calibration.tsv").exists())
            md = (out / "real_efficacy_report.md").read_text(encoding="utf-8")
            self.assertIn("synthetic=true", md)
            self.assertIn("不得用于对外宣称真实验证", md)

            # 真实队列未确认时必须拒绝且退出码非 0
            bad = td / "bad"
            code_bad = mod.main(["--input", str(csv_path), "--out", str(bad), "--cohort", "real"])
            self.assertEqual(code_bad, 2)
            rep_bad = json.loads((bad / "real_efficacy_report.json").read_text(encoding="utf-8"))
            self.assertFalse(rep_bad["ok"])
            self.assertFalse(rep_bad["real_evidence"])

            # 即使声明真实，样本不足也不能标记 real_evidence=True
            honest = td / "honest"
            code_h = mod.main(["--input", str(csv_path), "--out", str(honest), "--cohort", "real", "--attest-real", "--min-matched", "10"])
            self.assertEqual(code_h, 0)
            rep_h = json.loads((honest / "real_efficacy_report.json").read_text(encoding="utf-8"))
            self.assertFalse(rep_h["synthetic"])
            self.assertFalse(rep_h["real_evidence"])
            self.assertEqual(rep_h["sample"]["sample_adequacy"], "insufficient")


if __name__ == "__main__":
    unittest.main()
