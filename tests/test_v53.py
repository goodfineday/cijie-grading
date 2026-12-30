"""v1.52 回归测试：原创义项/短语扩充、用法易错层、逐条来源台账、效度边界与数据契约。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

import cijie
from cijie import (
    USAGE_NOTES,
    __version__,
    usage_note_summary,
    usage_notes_for_word,
    validate_usage_notes,
)
from cijie.core_content import CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.usage_notes import USAGE_BY_WORD, USAGE_PROVENANCE


class TestV53(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        self.assertIn("usage_notes_for_word", cijie.__all__)
        self.assertIn("validate_usage_notes", cijie.__all__)

    def test_senses_v154(self):
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        new = [e for e in SENSE_ENTRIES if ".v152." in e["sense_id"]]
        self.assertEqual(len(new), 100)
        self.assertGreaterEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1331)
        ids = {e["sense_id"] for e in SENSE_ENTRIES}
        self.assertIn("see.v152.1", ids)
        self.assertIn("take.v152.1", ids)
        for word in ("see", "come", "go", "put", "give", "need", "fish", "day", "night", "quiet"):
            self.assertGreaterEqual(
                sum(1 for e in new if e.get("word") == word), 1, word
            )

    def test_phrases_v154(self):
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 4535)
        self.assertGreaterEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 1715)
        phrases = {e["phrase"] for e in PHRASE_ENTRIES}
        for p in ("go shopping", "have breakfast", "take a photo", "make the bed", "be afraid of", "take part", "take measures", "be capable of"):
            self.assertIn(p, phrases)
        # 新增内容不得与既有短语重复，也不得照抄旧例句
        examples = [e["example_original"] for e in PHRASE_ENTRIES]
        self.assertEqual(len(examples), len(set(examples)))

    def test_usage_notes(self):
        self.assertGreaterEqual(len(USAGE_NOTES), 1311)
        self.assertGreaterEqual(len(USAGE_BY_WORD), 1079)
        self.assertEqual(validate_usage_notes(), [])
        rows = usage_notes_for_word("make")
        self.assertGreaterEqual(len(rows), 2)
        self.assertTrue(all(r["word"] == "make" for r in rows))
        summary = usage_note_summary()
        self.assertEqual(summary["usage_notes"], len(USAGE_NOTES))
        self.assertEqual(summary["words_covered"], len(USAGE_BY_WORD))
        self.assertEqual(sum(summary["by_register"].values()), len(USAGE_NOTES))
        self.assertEqual(sum(summary["by_grade_band"].values()), len(USAGE_NOTES))
        self.assertTrue(USAGE_PROVENANCE["synthetic"])
        self.assertFalse(USAGE_PROVENANCE["human_review"])
        self.assertEqual(USAGE_PROVENANCE["license"], "CiJie-Original-Content-1.0")
        for r in USAGE_NOTES:
            self.assertTrue(r["collocation"].strip())
            self.assertTrue(r["collocation_zh"].strip())
            self.assertTrue(r["l1_pitfall_zh"].strip())
            self.assertTrue(r["example_original"].strip())
            self.assertIn(r["register"], {"neutral", "formal", "informal", "academic"})

    def test_usage_tsv_matches_module(self):
        for path in (
            ROOT / "data" / "cijie_usage_notes.tsv",
            ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv",
        ):
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(rows), len(USAGE_NOTES))
            self.assertEqual(sorted(rows[0].keys()), sorted(USAGE_NOTES[0].keys()))

    def test_provenance_ledger(self):
        path = ROOT / "data" / "cijie_core_provenance.tsv"
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 15753)
        self.assertEqual(len({r["word"] for r in rows}), len(CORE_ENTRIES))
        self.assertEqual({r["word"] for r in rows}, {e["word"] for e in CORE_ENTRIES})
        self.assertTrue(all(r["ai_assisted"] == "true" for r in rows))
        self.assertTrue(all(r["human_review"] == "false" for r in rows))
        self.assertTrue(all(r["license"] == "CiJie-Original-Content-1.0" for r in rows))
        self.assertGreater(len({r["source_module"] for r in rows}), 50)

    def test_data_contract_v154(self):
        out = ROOT / "dist_data" / f"cijie-{cijie.__version__}"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], cijie.__version__)
        self.assertEqual(manifest["counts"]["usage_notes"], len(USAGE_NOTES))
        self.assertEqual(manifest["counts"]["content_provenance"], 15753)
        self.assertEqual(manifest["counts"]["senses_phrases"], 4535)
        self.assertIn("usage_notes.jsonl", manifest["files"])
        self.assertIn("content_provenance.jsonl", manifest["files"])
        with (out / "usage_notes.jsonl").open("r", encoding="utf-8") as fh:
            usage = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(usage), len(USAGE_NOTES))
        with (out / "content_provenance.jsonl").open("r", encoding="utf-8") as fh:
            prov = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(prov), 15753)
        self.assertTrue(all(r["license"] == "CiJie-Original-Content-1.0" for r in prov))

    def test_validity_evidence_boundaries(self):
        v = json.loads((ROOT / "reports" / "v1.18" / "validity_evidence_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(v["version"], "1.54.0")
        self.assertFalse(v["human_review"])
        self.assertTrue(v["synthetic_teacher_panel"])
        self.assertEqual(v["content_summary"]["senses_phrases_total"], 3046)
        self.assertEqual(v["content_summary"]["usage_notes"], 1311)
        ci = v["g2_g3_mean_inversion"]["bootstrap_ci95"]
        self.assertEqual(len(ci), 2)
        self.assertLess(ci[0], ci[1])
        self.assertFalse(v["real_incremental_validity"]["available"])
        self.assertTrue(v["synthetic_incremental_validity"]["synthetic"])
        self.assertFalse(v["synthetic_incremental_validity"]["human_review"])
        self.assertGreater(v["synthetic_incremental_validity"]["n"], 15000)
        self.assertEqual(v["coverage"]["core_entries"], 15753)
        self.assertEqual(v["coverage"]["lexicon_words"], 15753)

    def test_quality_and_health_v154(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.54.0")
        self.assertEqual(q["duplicate_sense_ids"], [])
        self.assertEqual(q["duplicate_phrase_texts"], [])
        self.assertEqual(q["core_grade_mismatch_n"], 0)
        h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(h["version"], "1.54.0")
        self.assertEqual(h["core_content"]["n_entries"], 15753)
        self.assertEqual(h["senses_phrases"]["n_entries"], 3046)

    def test_licenses_split(self):
        content = (ROOT / "LICENSE-CONTENT.md").read_text(encoding="utf-8")
        self.assertIn("CiJie Original Content License", content)
        self.assertIn("CMU Pronouncing Dictionary", content)
        self.assertIn("不构成法律意见", content)


if __name__ == "__main__":
    unittest.main()
