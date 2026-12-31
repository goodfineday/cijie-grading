"""v1.32 回归测试：词频证据分层、GAI 余量、现代原创语料、内容扩容、审校队列与数据契约。"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.grade_alignment import LEVEL_CUTS, grade_summary
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES, senses_for_word

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import corpus_manifest_audit  # noqa: E402


def _lex(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V132Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.3")

    def test_frequency_evidence_tiers(self):
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        pkg = _lex(ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv")
        self.assertEqual(len(rows), 15753)
        self.assertEqual(len(rows[0]), 60)
        self.assertTrue({"frequency_evidence", "zipf_confidence", "gai_margin"}.issubset(rows[0].keys()))
        self.assertEqual(
            [(r["word"], r["zipf"], r["frequency_evidence"], r["zipf_confidence"], r["gai_margin"]) for r in rows],
            [(r["word"], r["zipf"], r["frequency_evidence"], r["zipf_confidence"], r["gai_margin"]) for r in pkg],
        )
        self.assertEqual(
            Counter(r["frequency_evidence"] for r in rows),
            {"corpus_measured": 14743, "supplemental_corpus": 1010},
        )
        for r in rows:
            if r["frequency_evidence"] == "missing":
                self.assertEqual(r["zipf"], "1.00")
                self.assertEqual(r["zipf_confidence"], "none")
            if r["frequency_evidence"] == "morphological_backoff":
                self.assertEqual(r["zipf_confidence"], "low")
        self.assertFalse(any("wordfreq" in k.lower() for k in rows[0]))

    def test_gai_margin(self):
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        for r in rows[:500]:
            expected = min(abs(float(r["gai"]) - cut) for cut in LEVEL_CUTS)
            self.assertAlmostEqual(float(r["gai_margin"]), expected, places=1)
        summ = grade_summary(rows)
        self.assertGreater(summ["gai_margin_lt_2"], 5000)
        self.assertGreater(summ["gai_margin_lt_1"], 2500)

    def test_core_content_and_senses_v132(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len(CORE_BY_WORD), 15753)
        counts = Counter(e["grade_band"] for e in CORE_ENTRIES)
        self.assertEqual(counts["G1"], 400)
        self.assertEqual(counts["G2"], 400)
        self.assertEqual(counts["G5"], 2491)
        self.assertEqual(counts["G6"], 3788)
        self.assertEqual(counts["G7"], 5487)
        for w in ("vaguely", "parental", "cautious"):
            self.assertIn(w, CORE_BY_WORD)
            self.assertTrue(CORE_BY_WORD[w]["meaning_zh"])
            self.assertTrue(CORE_BY_WORD[w]["example_original"])
        self.assertGreaterEqual(len(SENSE_ENTRIES), 1331)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 1715)
        self.assertGreaterEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1331)
        self.assertGreaterEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 1715)
        # v1.59：次词性表与义项证据合并后共有 307 个多词性词；有义项种子者应至少 2 条义项。
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        multi = [r["word"] for r in rows if r.get("pos_secondary", "").strip()]
        self.assertEqual(len(multi), 307)
        with_senses = [w for w in multi if len(senses_for_word(w)) >= 2]
        self.assertGreaterEqual(len(with_senses), 200)

    def test_modern_corpus_and_manifest(self):
        manifest = ROOT / "data" / "own_corpus" / "manifest.tsv"
        audit = corpus_manifest_audit.audit_manifest(manifest, ROOT / "data" / "own_corpus" / "texts")
        self.assertTrue(audit["eligible"])
        self.assertEqual(audit["n_docs"], 65)
        self.assertEqual(audit["n_eligible"], 65)
        with manifest.open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        modern = [r for r in rows if r["source_type"] == "original_modern_supplement"]
        self.assertEqual(len(modern), 53)
        self.assertTrue(all(r["license"] == "ORIGINAL" for r in modern))
        self.assertTrue(all((ROOT / "data" / "own_corpus" / "texts" / r["file_path"]).is_file() for r in modern))

    def test_review_queue_and_ai_precheck(self):
        qpath = ROOT / "reports" / "v1.18" / "review_queue_v132.tsv"
        with qpath.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 15753)
        self.assertIn("review_tier", rows[0])
        self.assertTrue(all(r["review_status"] in ("auto_assisted_unreviewed", "curated_overrides_unreviewed") for r in rows))
        rep = json.loads((ROOT / "reports" / "v1.18" / "ai_pre_review_v132.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["precheck"]["n_checked"], 15753)
        self.assertEqual(rep["precheck"]["n_flagged"], 0)
        self.assertIn("不是真人", rep["note"])

    def test_data_contract_export(self):
        out = ROOT / "dist_data" / f"cijie-{cijie.__version__}"
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], "cijie-data-contract-1.1")
        self.assertEqual(manifest["lexicon_version"], cijie.__version__)
        counts = manifest["counts"]
        self.assertEqual((counts["lexicon"], counts["lexicon_clean"], counts["core_content"], counts["senses_phrases"], counts["content_provenance"]), (15753, 15753, 15753, 4535, 15753))
        self.assertGreaterEqual(counts["word_topics"], 6595)
        self.assertGreaterEqual(counts["words_tagged"], 6333)
        self.assertGreaterEqual(counts["usage_notes"], 1311)
        for name, meta in manifest["files"].items():
            data = (out / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), meta["sha256"], name)
        schema = json.loads((out / "schema.json").read_text(encoding="utf-8"))
        self.assertIn("frequency_evidence", schema.get("properties", {}))
        self.assertTrue((out / "NOTICE").exists())
        with (out / "lexicon.jsonl").open("r", encoding="utf-8") as fh:
            first = json.loads(fh.readline())
        self.assertIn("content", first)


if __name__ == "__main__":
    unittest.main()

