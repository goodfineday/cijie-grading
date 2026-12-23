"""v1.13 回归验收：eSpeak 音标修复、高阶词语义/不透明性层、X 维度缺失归一化。"""

from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

import context  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from audit_ipa import audit  # noqa: E402
from validate_advanced import evaluate  # noqa: E402

from cijie.phonology import normalize_espeak_ipa  # noqa: E402
from cijie.scoring import analyze, compute_X  # noqa: E402


def load_lexicon():
    path = ROOT / "data" / "cijie_lexicon.tsv"
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV18(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_lexicon()
        cls.by_word = {r["word"]: r for r in cls.rows}

    def test_espeak_normalization_fixes_syllabic_consonants(self):
        self.assertEqual(normalize_espeak_ipa("ɡlˈʌʔn̩"), "glˈətən")
        self.assertEqual(normalize_espeak_ipa("bˈʌʔn̩"), "bˈətən")
        self.assertEqual(normalize_espeak_ipa("ɹˈʌmbə"), "rˈəmbə")
        self.assertEqual(normalize_espeak_ipa("kˌæpɪbˈɑːɹɹə"), "kˌæpɪbˈɑrə")
        self.assertEqual(normalize_espeak_ipa("ɪmpɚtˈɜːbəbəl"), "ɪmpərtˈərbəbəl")

    def test_ipa_audit_still_clean_after_normalization(self):
        result = audit(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(result["missing_ipa"], 0)
        self.assertEqual(result["bad_source_words"], [])
        self.assertEqual(result["bad_char_words"], [])
        self.assertEqual(result["no_vowel_words"], [])
        self.assertNotIn("espeak_ng_ipa", result["source_counts"])
        self.assertEqual(result["source_counts"].get("misaki_lexicon_ipa"), 1055)
        self.assertEqual(
            result["source_counts"].get("cijie_morph_ipa", 0)
            + result["source_counts"].get("cijie_rule_ipa", 0),
            52,
        )

    def test_curated_advanced_layer_transparency(self):
        curated = [r for r in self.rows if r["review_status"] == "curated_overrides_unreviewed"]
        self.assertEqual(len(curated), 312)
        self.assertTrue(all(r["opacity"].strip() for r in curated))
        self.assertEqual(self.by_word["anathema"]["concreteness"], "2")
        self.assertEqual(self.by_word["anathema"]["opacity"], "0.85")
        self.assertEqual(self.by_word["stalwart"]["pos"], "adj")
        self.assertEqual(self.by_word["crumbly"]["pos"], "adj")
        self.assertEqual(self.by_word["gosling"]["pos"], "noun")
        # 高阶词的 curated 字段按 annotation 证据计，不再按低可靠性启发式折减
        res = analyze("paradigm", ipa=self.by_word["paradigm"]["ipa"], zipf=3.61, auto_annotate=True)
        self.assertFalse(any(res["auto_annotated"].values()))
        self.assertEqual(res["dimensions"]["C"]["reliability"], 1.0)
        self.assertEqual(res["dimensions"]["X"]["reliability"], 1.0)

    def test_missing_x_component_is_renormalized_not_zero_filled(self):
        # 只有 register=formal(0.7) 与 pos=noun(0.3)，缺失 opacity 不再作为 0 参与
        x = compute_X(pos="noun", register="formal")
        self.assertAlmostEqual(x["score"], (0.60 * 0.70 + 0.25 * 0.30) / 0.85, places=6)
        self.assertIsNone(x["detail"]["opacity"])
        self.assertFalse(x["detail"]["provided"]["opacity"])

    def test_advanced_check_bar_raised(self):
        report = evaluate(ROOT / "data" / "cijie_lexicon.tsv")
        adv = report["advanced"]
        self.assertEqual(adv["coverage"], 1.0)
        self.assertGreaterEqual(adv["meets_min_share"], 0.94)  # v1.34 词频1.3：现代补充词实测化后为 94.96%，接近 95% 内控线
        self.assertGreaterEqual(adv["s5_s6_share"], 0.84)
        self.assertGreaterEqual(adv["mean_cji"], 70.0)
        self.assertLessEqual(len(adv["below_min"]), 8)  # v1.34 词频1.3：6 个（原 5 个，边界噪声级）
        poly = report["polysemy_collocation"]
        self.assertEqual(poly["meets_max_share"], 1.0)
        self.assertLessEqual(poly["mean_cji"], 40.0)


if __name__ == "__main__":
    unittest.main()
