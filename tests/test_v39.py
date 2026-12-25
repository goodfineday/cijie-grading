"""v1.36 回归测试：G1/G2 均衡 400/400、儿童池 800、学段校准与课标阶段适配。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.child_extension_v136 import GRADE34_EXTENSION, GRADE34_EXTENSION_CATEGORIES

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open('r', encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


class V136Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, '1.46.0')
        self.assertEqual(cijie.__algorithm_version__, 'CGF-1.4')

    def test_g1_g2_balanced_and_child_pool_800(self):
        rows = read_tsv(ROOT / 'data' / 'cijie_lexicon.tsv')
        bands = Counter(r['grade_band'] for r in rows)
        self.assertEqual(bands['G1'], 400)
        self.assertEqual(bands['G2'], 400)
        self.assertEqual(bands['G1'] + bands['G2'], 800)
        g12 = [r for r in rows if r['grade_band'] in ('G1', 'G2')]
        self.assertTrue(all(int(r['child_tier']) < 3 for r in g12))
        self.assertTrue(all(r['content_flag'] == 'none' for r in g12))
        self.assertEqual(Counter(int(r['child_tier']) for r in g12), {-1: 122, 0: 240, 1: 272, 2: 166})
        self.assertEqual(len({r['word'] for r in g12}), 800)

    def test_extension_curation_and_ai_teacher_review(self):
        self.assertEqual(len(GRADE34_EXTENSION), 107)
        self.assertEqual(len(GRADE34_EXTENSION_CATEGORIES), 107)
        rows = {r['word']: r for r in read_tsv(ROOT / 'data' / 'cijie_lexicon.tsv')}
        for w in GRADE34_EXTENSION:
            self.assertIn(w, rows)
            self.assertEqual(rows[w]['content_flag'], 'none')
        rep = json.loads((ROOT / 'reports' / 'v1.18' / 'ai_teacher_review_v136.json').read_text(encoding='utf-8'))
        self.assertEqual(rep['review_type'], 'ai_simulated_teacher_pre_review_not_human')
        self.assertEqual(rep['n_words'], 126)
        self.assertEqual(rep['accepted_g2'], 126)
        self.assertEqual(rep['rejected'], [])

    def test_core_coverage_g1_g2_full(self):
        lex = read_tsv(ROOT / 'data' / 'cijie_lexicon.tsv')
        core = read_tsv(ROOT / 'data' / 'cijie_core_content.tsv')
        self.assertEqual(len(core), 11387)
        by_band = Counter(r['grade_band'] for r in core)
        self.assertEqual(by_band['G1'], 400)
        self.assertEqual(by_band['G2'], 400)
        self.assertEqual(by_band['G3'], 1579)
        self.assertEqual(by_band['G4'], 1608)
        self.assertEqual(by_band['G5'], 2496)
        self.assertEqual(by_band['G6'], 2682)
        self.assertEqual(by_band['G7'], 2222)
        core_words = {r['word'] for r in core}
        g1 = [r['word'] for r in lex if r['grade_band'] == 'G1']
        g2 = [r['word'] for r in lex if r['grade_band'] == 'G2']
        self.assertTrue(all(w in core_words for w in g1))
        self.assertTrue(all(w in core_words for w in g2))
        for w in ('badminton', 'hamburger', 'toothbrush', 'toothpaste', 'volleyball'):
            self.assertIn(w, core_words)

    def test_curriculum_alignment_presets(self):
        rep = json.loads((ROOT / 'reports' / 'v1.18' / 'curriculum_alignment_v136.json').read_text(encoding='utf-8'))
        self.assertTrue(rep['ok'])
        self.assertEqual(rep['child_pool']['g1_plus_g2'], 800)
        p = rep['presets']
        self.assertEqual(p['primary_core']['selected'], 800)
        self.assertEqual(p['primary_core']['grade_counts'], {'G1': 400, 'G2': 400})
        self.assertEqual(p['primary_core']['core_coverage'], 1.0)
        for key, target in (('junior_core', 1800), ('senior_core', 3500), ('cet4_core', 4500), ('cet6_core', 6000)):
            self.assertEqual(p[key]['selected'], target)
            self.assertGreaterEqual(p[key]['core_coverage'], 0.94)

    def test_grade_migration_v135_to_v136(self):
        rep = json.loads((ROOT / 'reports' / 'v1.18' / 'grade_migration_v135_to_v136.json').read_text(encoding='utf-8'))
        self.assertEqual(rep['shared_n'], 15753)
        self.assertEqual(rep['changed_n'], 143)
        self.assertEqual(rep['net_change_by_grade'], {'G1': 0, 'G2': 126, 'G3': -94, 'G4': -13, 'G5': -12, 'G6': -1, 'G7': -6})


if __name__ == '__main__':
    unittest.main()

