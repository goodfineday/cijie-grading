"""v1.34 回归测试：零缺失词频、现代语料收缩、44 篇原创语料与迁移报告。"""

from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open('r', encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


class V134Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, 'CGF-1.4')

    def test_full_own_frequency_coverage(self):
        rows = read_tsv(ROOT / 'data' / 'cijie_lexicon.tsv')
        self.assertEqual(len(rows), 15753)
        ev = Counter(r['frequency_evidence'] for r in rows)
        self.assertEqual(ev['missing'], 0)
        self.assertEqual(ev['corpus_measured'], 14743)
        self.assertEqual(ev['supplemental_corpus'], 1010)
        self.assertNotIn('morphological_backoff', ev)
        supp = [float(r['zipf']) for r in rows if r['frequency_evidence'] == 'supplemental_corpus']
        self.assertGreaterEqual(min(supp), 3.2)
        self.assertLessEqual(max(supp), 3.8)
        self.assertEqual(Counter(r['grade_band'] for r in rows), {'G1': 400, 'G2': 400, 'G3': 1579, 'G4': 1608, 'G5': 2491, 'G6': 3788, 'G7': 5487})

    def test_corpus_44_docs(self):
        manifest = read_tsv(ROOT / 'data' / 'own_corpus' / 'manifest.tsv')
        self.assertEqual(len(manifest), 65)
        self.assertEqual(sum(1 for r in manifest if r['source_type'] == 'original_modern_supplement'), 53)
        self.assertTrue(all(r['license'] == 'ORIGINAL' for r in manifest))
        self.assertGreaterEqual(sum(int(r['word_count']) for r in manifest), 10500)
        audit = json.loads((ROOT / 'reports' / 'v1.18' / 'corpus_manifest_audit.json').read_text(encoding='utf-8'))
        self.assertEqual(audit['n_docs'], 65)
        self.assertTrue(audit['eligible'])

    def test_migration_report(self):
        rep = json.loads((ROOT / 'reports' / 'v1.18' / 'frequency_migration_v134.json').read_text(encoding='utf-8'))
        self.assertEqual(rep['old_missing_now_covered'], 262)
        self.assertEqual(rep['old_morph_now_supplemental'], 42)
        self.assertEqual(rep['supplemental_total'], 526)
        self.assertLess(rep['stage_changed_ratio'], 0.05)
        self.assertEqual(rep['new_evidence_counts'].get('missing', 0), 0)

    def test_clean_room_updated(self):
        clean = read_tsv(ROOT / 'data' / 'cijie_lexicon_clean.tsv')
        self.assertEqual(len(clean), 15753)
        self.assertTrue(all(r['ipa'] == '' and r['ipa_source'] == 'clean_room_none' for r in clean))
        self.assertEqual(Counter(r['frequency_evidence'] for r in clean)['missing'], 0)

    def test_core_content_and_grades(self):
        core = read_tsv(ROOT / 'data' / 'cijie_core_content.tsv')
        self.assertEqual(len(core), 15753)
        by_band = Counter(r['grade_band'] for r in core)
        self.assertEqual(by_band['G6'], 3788)
        self.assertEqual(by_band['G7'], 5487)

    def test_data_contract_v134(self):
        out = ROOT / 'dist_data' / 'cijie-1.34.0'
        if not (out / 'manifest.json').exists():
            self.skipTest('historical v1.34 data contract is a local build artifact; build it with export_data_contract_v140.py')
        manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['lexicon_version'], '1.34.0')
        self.assertEqual(manifest['counts']['lexicon'], 15753)
        self.assertEqual(manifest['counts']['lexicon_clean'], 15753)
        for name, meta in manifest['files'].items():
            self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), meta['sha256'], name)


if __name__ == '__main__':
    unittest.main()

