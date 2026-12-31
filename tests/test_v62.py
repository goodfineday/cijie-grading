"""v1.62 回归测试：锚点优先学段预设、用法层规范化、审计报告与数据契约。"""

from __future__ import annotations

import csv
import json
import statistics
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie import __version__, usage_note_summary, validate_usage_notes
from cijie.grade_alignment import (
    SCHOOL_PRESETS,
    curriculum_priority_v162,
    select_school_preset,
    stage_anchor_cji_cap_v162,
    stage_anchor_words_v162,
)
from cijie.usage_notes import (
    USAGE_BY_WORD,
    USAGE_NOTES,
    USAGE_PROVENANCE,
    canonical_usage_pos,
    contains_head_word,
)

ROOT = Path(__file__).resolve().parents[1]
MODERN = {
    "technology", "data", "software", "climate", "pollution", "volunteer",
    "stress", "sustainable", "innovation", "globalization", "assessment",
    "algorithm", "digital",
}


class TestV162Presets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "data" / "cijie_lexicon.tsv").open(encoding="utf-8-sig", newline="") as fh:
            cls.rows = list(csv.DictReader(fh, delimiter="\t"))
        cls.sets = {k: select_school_preset(cls.rows, k) for k in SCHOOL_PRESETS}

    def test_anchor_first_contract(self):
        medians = []
        for key, cfg in SCHOOL_PRESETS.items():
            sel = self.sets[key]
            self.assertEqual(len(sel), cfg["target"], key)
            self.assertEqual(len({r["word"] for r in sel}), cfg["target"], key)
            self.assertEqual(sel[:400 if key != "primary_basic" else 400][0]["grade_band"], "G1", key)
            cjis = [float(r["cji"]) for r in sel]
            medians.append(statistics.median(cjis))
            priority = [curriculum_priority_v162(r, key) for r in sel if r["grade_band"] not in ("G1", "G2")]
            self.assertTrue(all(a >= b - 1e-9 for a, b in zip(priority, priority[1:])), key)
        self.assertTrue(all(b > a for a, b in zip(medians, medians[1:])), medians)

    def test_probe_and_modern_coverage(self):
        junior = {r["word"] for r in self.sets["junior_core"]}
        for word in ("ability", "prepare", "decide", "useful", "popular", "argue", "borrow"):
            self.assertIn(word, junior)
        self.assertNotIn("niece", junior)
        senior = {r["word"] for r in self.sets["senior_core"]}
        for word in ("affect", "argue", "borrow", "communicate", "contribute", "focus"):
            self.assertIn(word, senior)
        for key in ("senior_elective", "cet4_core", "cet6_core"):
            self.assertEqual(MODERN - {r["word"] for r in self.sets[key]}, set(), key)
            self.assertEqual(stage_anchor_cji_cap_v162(key), 90.0)
        self.assertEqual(MODERN - {r["word"] for r in self.sets["junior_core"]}, {"globalization", "sustainable"})

    def test_policy_compatibility(self):
        old = select_school_preset(self.rows, "senior_core", policy="v1.59")
        self.assertEqual(
            Counter(r["grade_band"] for r in old),
            {"G1": 400, "G2": 400, "G3": 1430, "G4": 461, "G5": 440, "G6": 320, "G7": 49},
        )
        with self.assertRaises(ValueError):
            select_school_preset(self.rows, "senior_core", policy="unknown")
        self.assertIn("fear", stage_anchor_words_v162("junior_core"))


class TestV162Usage(unittest.TestCase):
    def test_source_fixes(self):
        by_key = {(r["word"].lower(), r["collocation"].lower()): r for r in USAGE_NOTES}
        hard = by_key[("hard", "hard to do")]
        self.assertEqual(hard["pos"], "adj")
        self.assertIn("hard to answer", hard["example_original"])
        self.assertNotIn(("hard", "hardly ever"), by_key)
        self.assertIn("spends her time reading", by_key[("time", "spend time doing")]["example_original"])
        self.assertEqual(by_key[("mother", "mother's day")]["collocation"], "Mother's Day")
        self.assertIn("serious problem", by_key[("serious", "serious + noun")]["example_original"])

    def test_head_word_guard(self):
        self.assertTrue(contains_head_word("take care of", "care"))
        self.assertTrue(contains_head_word("look after", "look"))
        self.assertTrue(contains_head_word("study hard", "study"))
        self.assertTrue(contains_head_word("go to bed", "go"))
        self.assertTrue(contains_head_word("make a decision", "make"))
        self.assertFalse(contains_head_word("hardly ever", "hard"))
        self.assertFalse(contains_head_word("beautiful flower", "beauty"))
        self.assertFalse(contains_head_word("a cat", "at"))
        self.assertEqual(canonical_usage_pos("adjective"), "adj")
        self.assertEqual(canonical_usage_pos("auxiliary"), "aux")

    def test_usage_layer_summary_and_audit(self):
        # v1.64 起用法层继续扩容，回归测试改为与当前数据动态一致，不再硬编码 1,311/1,079。
        self.assertGreaterEqual(len(USAGE_NOTES), 1311)
        self.assertEqual(len(USAGE_BY_WORD), len({r["word"].lower() for r in USAGE_NOTES}))
        self.assertEqual(validate_usage_notes(), [])
        summary = usage_note_summary()
        self.assertEqual(sum(summary["by_grade_band"].values()), len(USAGE_NOTES))
        self.assertEqual(sum(summary["by_pos_canonical"].values()), len(USAGE_NOTES))
        self.assertTrue(USAGE_PROVENANCE["origin"].startswith("cijie_original_synthetic_v1.52-"))
        self.assertTrue(USAGE_PROVENANCE["synthetic"])
        self.assertFalse(USAGE_PROVENANCE["human_review"])
        q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v162.json").read_text(encoding="utf-8"))
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.62.0")
        ul = q["usage_layer"]
        self.assertEqual((ul["notes"], ul["words_covered"]), (1311, 1079))
        self.assertEqual((ul["grade_below_head_n"], ul["noncanonical_pos_n"], ul["boundary_bad_n"]), (0, 0, 0))
        rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v162.json").read_text(encoding="utf-8"))
        self.assertTrue(rv["synthetic"])
        self.assertFalse(rv["human_review"])
        self.assertEqual((rv["sample_size"], rv["passed"], rv["failed"]), (1311, 1311, 0))


class TestV162Artifacts(unittest.TestCase):
    def test_reports_and_contract(self):
        c = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v162.json").read_text(encoding="utf-8"))
        self.assertTrue(c["ok"])
        self.assertEqual(c["probes"]["sets"]["primary"]["relevant_preset_coverage"], 1.0)
        self.assertEqual(c["probes"]["sets"]["junior"]["relevant_preset_coverage"], 0.9935)
        self.assertEqual(c["probes"]["sets"]["senior"]["relevant_preset_coverage"], 1.0)
        self.assertEqual(c["probes"]["sets"]["senior_advanced"]["relevant_preset_coverage"], 1.0)
        h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v162.json").read_text(encoding="utf-8"))
        self.assertEqual(h["version"], "1.62.0")
        for rel in ("content_quality_v162.json", "validity_evidence_v162.json", "external_validation_v162.json", "curriculum_matrix_v162.json"):
            payload = json.loads((ROOT / "reports" / "v1.18" / rel).read_text(encoding="utf-8"))
            self.assertEqual(payload["version"], "1.62.0", rel)
        dist = ROOT / "dist_data" / f"cijie-{__version__}"
        manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], __version__)
        self.assertEqual(manifest["counts"]["usage_notes"], len(USAGE_NOTES))
        self.assertEqual((dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        st = json.loads((dist / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(st["version"], __version__)
        totals = st["totals"]
        self.assertEqual((totals["presets"], totals["rows"], totals["with_core"]), (11, 31100, 31100))
        self.assertGreaterEqual(totals["with_sense"] + totals["with_phrase"] + totals["with_usage"], 25352)

    def test_version_and_docs(self):
        # 当前版本断言动态化；历史 v1.63 升级说明与报告仍由专门测试保留。
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.3")
        cur = __version__
        short = "v" + ".".join(cur.split(".")[:2])
        checks = {
            "README.md": [f"{short} 当前版本", "15,753", f"{len(USAGE_NOTES):,}", "99.35%", "没有真实学生数据", "example_zh"],
            "docs/DATA_CARD.md": [short, cur, "15,753", f"{len(USAGE_NOTES):,}", "human_review=false", "example_zh"],
            "docs/MODEL_CARD.md": [short, cur, "99.35%", "human_review=false", "example_zh"],
            "docs/SDK_AND_API.md": [short, cur, f"{len(USAGE_NOTES):,}", "example_zh", "policy=\"v1.59\""],
            "docs/LEXICON.md": [short, f"{len(USAGE_NOTES):,}", "15,753", "example_zh"],
            "docs/GRADE_ALIGNMENT.md": [short, "99.35%", "37.90"],
            "docs/UPGRADE_NOTES_v1.63.md": ["1.63.0", "15,753", "1,311", "example_zh", "不是真人"],
            "CHANGELOG.md": [f"## [{cur}]", f"## [1.63.0] — 2026-12-26", f"{len(USAGE_NOTES):,}", "15,753", "example_zh"],
            "CITATION.cff": [f"version: {cur}", cur, "other-open"],
            ".zenodo.json": [f"\"version\": \"{cur}\"", "other-open"],
        }
        for rel, tokens in checks.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, (rel, token))
        for rel in ("docs/DATA_CARD.md", "docs/MODEL_CARD.md", "docs/SDK_AND_API.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for stale in ("人工核定混合层", "人工抽检式修订", "204 词人工校订", "62.09%", "83.96%", "67.97%"):
                self.assertNotIn(stale, text, (rel, stale))


if __name__ == "__main__":
    unittest.main()
