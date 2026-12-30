"""v1.35 回归测试：形态回退归零、65 篇原创语料、核心内容与义项短语扩容。"""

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


class V135Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, 'CGF-1.4')

    def test_zero_low_confidence_and_full_coverage(self):
        rows = read_tsv(ROOT / 'data' / 'cijie_lexicon.tsv')
        self.assertEqual(len(rows), 15753)
        ev = Counter(r['frequency_evidence'] for r in rows)
        self.assertEqual(ev['missing'], 0)
        self.assertNotIn('morphological_backoff', ev)
        self.assertEqual(ev['corpus_measured'], 14743)
        self.assertEqual(ev['supplemental_corpus'], 1010)
        self.assertTrue(all(r['zipf_confidence'] in ('high', 'medium') for r in rows))
        self.assertEqual(Counter(r['grade_band'] for r in rows), {'G1': 400, 'G2': 400, 'G3': 1579, 'G4': 1608, 'G5': 2491, 'G6': 3788, 'G7': 5487})

    def test_corpus_65_docs(self):
        manifest = read_tsv(ROOT / 'data' / 'own_corpus' / 'manifest.tsv')
        self.assertEqual(len(manifest), 65)
        modern = [r for r in manifest if r['source_type'] == 'original_modern_supplement']
        self.assertEqual(len(modern), 53)
        self.assertEqual(sum(int(r['word_count']) for r in manifest), 10700)
        self.assertTrue(all(r['license'] == 'ORIGINAL' for r in manifest))
        audit = json.loads((ROOT / 'reports' / 'v1.18' / 'corpus_manifest_audit.json').read_text(encoding='utf-8'))
        self.assertEqual(audit['n_docs'], 65)
        self.assertTrue(audit['eligible'])

    def test_frequency_v14_report_and_migration(self):
        rep = json.loads((ROOT / 'reports' / 'v1.18' / 'own_frequency_v135.json').read_text(encoding='utf-8'))
        self.assertEqual(rep['framework'], 'CiJie-Original-Frequency-1.4')
        self.assertEqual(rep['lexicon']['coverage_ratio'], 1.0)
        self.assertEqual(rep['lexicon']['unresolved'], 0)
        self.assertEqual(rep['lexicon']['source_counts'], {'own_profile': 14743, 'own_modern_supplement': 1010})
        mig = json.loads((ROOT / 'reports' / 'v1.18' / 'frequency_migration_v135.json').read_text(encoding='utf-8'))
        self.assertEqual(mig['old_morph_still_low'], 0)
        self.assertEqual(mig['old_morph_now_supplemental'], 484)
        self.assertEqual(mig['supplemental_total'], 1010)
        self.assertLess(mig['stage_changed_ratio'], 0.03)

    def test_core_and_senses_expansion(self):
        core = read_tsv(ROOT / 'data' / 'cijie_core_content.tsv')
        self.assertEqual(len(core), 15753)
        by_band = Counter(r['grade_band'] for r in core)
        self.assertEqual(by_band['G1'], 400)
        self.assertEqual(by_band['G2'], 400)
        self.assertEqual(by_band['G6'], 3788)
        self.assertEqual(by_band['G7'], 5487)
        self.assertEqual(len({r['word'] for r in core}), 15753)
        sp = read_tsv(ROOT / 'data' / 'cijie_senses_phrases.tsv')
        self.assertEqual(sum(1 for r in sp if r['type'] == 'sense'), 1921)
        self.assertEqual(sum(1 for r in sp if r['type'] == 'phrase'), 2614)
        self.assertEqual(len(sp), 4535)
        audit = json.loads((ROOT / 'reports' / 'v1.18' / 'core_content_audit.json').read_text(encoding='utf-8'))
        self.assertTrue(audit['ok'])

    def test_data_contract_v135(self):
        out = ROOT / 'dist_data' / f'cijie-{cijie.__version__}'
        manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['lexicon_version'], cijie.__version__)
        counts = manifest['counts']
        self.assertEqual((counts['lexicon'], counts['lexicon_clean'], counts['core_content'], counts['senses_phrases'], counts['content_provenance']), (15753, 15753, 15753, 4535, 15753))
        self.assertGreaterEqual(counts['word_topics'], 6595)
        self.assertGreaterEqual(counts['words_tagged'], 6333)
        self.assertGreaterEqual(counts['usage_notes'], 1311)
        for name, meta in manifest['files'].items():
            self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), meta['sha256'], name)


if __name__ == '__main__':
    unittest.main()

