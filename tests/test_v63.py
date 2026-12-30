"""v1.63 回归测试：原创例句中文译文全覆盖、SDK/导出/数据契约同步与报告一致性。"""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import cijie
from cijie import exporters, lookup_word, usage_note_summary, validate_usage_notes
from cijie.core_content import CORE_BY_WORD
from cijie.usage_notes import USAGE_BY_WORD, USAGE_NOTES, USAGE_PROVENANCE

ROOT = Path(__file__).resolve().parents[1]


def _rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV163Translations(unittest.TestCase):
    def test_version_and_data_files(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        core = _rows(ROOT / "data" / "cijie_core_content.tsv")
        self.assertEqual(len(core), 15753)
        self.assertEqual(core[0]["example_zh"] != "", True)
        self.assertEqual(sum(1 for r in core if (r.get("example_zh") or "").strip()), 15753)
        zh = _rows(ROOT / "src" / "cijie" / "data" / "cijie_example_zh.tsv")
        self.assertEqual(len(zh), 15753)
        self.assertEqual(list(zh[0].keys()), ["word", "example_zh"])
        self.assertTrue(all(r["example_zh"].strip() for r in zh))

    def test_core_override_and_translation_merge(self):
        self.assertEqual(CORE_BY_WORD["buff"]["meaning_zh"], "擦亮；爱好者")
        self.assertIn("maroon shirts", CORE_BY_WORD["maroon"]["example_original"])
        self.assertEqual(CORE_BY_WORD["maroon"]["example_zh"], "这支球队在决赛中穿了栗色球衣。")
        self.assertIn("wooden blocks", CORE_BY_WORD["clatter"]["example_original"])
        for w in ("buff", "dislike", "maroon", "cubit", "clatter", "environment"):
            self.assertTrue(CORE_BY_WORD[w].get("example_zh"), w)

    def test_usage_translations(self):
        self.assertGreaterEqual(len(USAGE_NOTES), 1311)
        self.assertEqual(sum(1 for r in USAGE_NOTES if (r.get("example_zh") or "").strip()), len(USAGE_NOTES))
        self.assertEqual(validate_usage_notes(), [])
        self.assertTrue(USAGE_PROVENANCE["origin"].startswith("cijie_original_synthetic_v1.52-"))
        by_key = {(r["word"].lower(), r["collocation"].lower()): r for r in USAGE_NOTES}
        self.assertEqual(by_key[("hard", "hard to do")]["example_zh"], "这个问题很难回答。")
        self.assertEqual(by_key[("mother", "mother's day")]["example_zh"], "我们为母亲节做了一张卡片。")
        self.assertIn("严重的问题", by_key[("serious", "serious + noun")]["example_zh"])
        summary = usage_note_summary()
        self.assertEqual(sum(summary["by_grade_band"].values()), len(USAGE_NOTES))


class TestV163SDKAndExporters(unittest.TestCase):
    def test_lookup_returns_translations(self):
        rec = lookup_word("environment")
        self.assertTrue(rec.get("example_zh"))
        self.assertTrue(rec.get("example_original"))
        self.assertTrue(rec.get("usage_notes"))
        self.assertTrue(all("example_zh" in u for u in rec["usage_notes"]))
        self.assertTrue(rec["usage_notes"][0].get("example_zh"))
        self.assertIsNone(lookup_word("zzzznotaword"))

    def test_all_exporters_include_example_zh(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pack"
            res = exporters.export_learning_pack(words=["environment", "improve"], out_dir=out, generated_at="2026-12-26")
            self.assertTrue(res["ok"])
            with (out / "words.csv").open(encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertTrue(all(r.get("example_zh") for r in rows))
            anki = (out / "anki_import.tsv").read_text(encoding="utf-8")
            self.assertIn(rows[0]["example_zh"], anki)
            quizlet = (out / "quizlet_import.tsv").read_text(encoding="utf-8")
            self.assertIn(rows[0]["example_zh"], quizlet)
            html = (out / "printable.html").read_text(encoding="utf-8")
            self.assertIn(rows[0]["example_zh"], html)
            mp = (out / "miniprogram" / "words.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertTrue(all("example_zh" in json.loads(line) for line in mp))
            with zipfile.ZipFile(out / "cijie_words.xlsx") as zf:
                xlsx_text = "".join(zf.read(n).decode("utf-8", "ignore") for n in zf.namelist() if n.endswith(".xml"))
            self.assertIn("例句译文", xlsx_text)
            self.assertIn(rows[0]["example_zh"], xlsx_text)


class TestV163Artifacts(unittest.TestCase):
    def test_reports(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v163.json").read_text(encoding="utf-8"))
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.63.0")
        self.assertEqual(q["core_layer"]["with_example_zh"], 15753)
        self.assertEqual(q["usage_layer"]["with_example_zh"], 1311)
        self.assertEqual((q["core_layer"]["checks_failed"], q["usage_layer"]["checks_failed"]), (0, 0))
        rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v163.json").read_text(encoding="utf-8"))
        self.assertTrue(rv["synthetic"])
        self.assertFalse(rv["human_review"])
        self.assertEqual((rv["core"]["failed"], rv["usage"]["failed"]), (0, 0))
        cq = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v163.json").read_text(encoding="utf-8"))
        self.assertEqual(cq["version"], "1.63.0")
        self.assertEqual(cq["core_examples_with_zh"], 15753)
        h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v163.json").read_text(encoding="utf-8"))
        self.assertEqual(h["version"], "1.63.0")
        self.assertEqual(h["example_translations"]["core_with_example_zh"], 15753)
        self.assertEqual(h["example_translations"]["usage_with_example_zh"], 1311)
        self.assertTrue(h["example_translations"]["audit_passed"])

    def test_data_contract_and_stage_packs(self):
        dist = ROOT / "dist_data" / f"cijie-{cijie.__version__}"
        manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lexicon_version"], cijie.__version__)
        self.assertEqual(manifest["counts"]["usage_notes"], len(USAGE_NOTES))
        self.assertEqual((dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        lex = {json.loads(l)["word"]: json.loads(l) for l in (dist / "lexicon.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
        self.assertEqual(lex["buff"]["content"]["meaning_zh"], "擦亮；爱好者")
        self.assertEqual(lex["maroon"]["content"]["example_zh"], "这支球队在决赛中穿了栗色球衣。")
        self.assertTrue(all((v.get("content") or {}).get("example_zh") for v in lex.values()))
        core = [json.loads(l) for l in (dist / "core_content.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(core), 15753)
        self.assertTrue(all(r.get("example_zh") for r in core))
        usage = [json.loads(l) for l in (dist / "usage_notes.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(usage), len(USAGE_NOTES))
        self.assertTrue(all(r.get("example_zh") for r in usage))
        schema = json.loads((dist / "schema.json").read_text(encoding="utf-8"))
        self.assertIn("example_zh", schema["properties"]["content"]["properties"])
        sp = (dist / "stage_packs" / "manifest.json").read_text(encoding="utf-8")
        st = json.loads(sp)
        self.assertEqual(st["version"], cijie.__version__)
        self.assertEqual(st["totals"]["rows"], 31100)
        tsv = (dist / "stage_packs" / "primary_basic.tsv").read_text(encoding="utf-8-sig").splitlines()
        self.assertIn("\texample_zh\t", tsv[0])
        self.assertTrue(all((ln.split("\t")[10]).strip() for ln in tsv[1:]))
        jl = (dist / "stage_packs" / "primary_basic.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertTrue(all(json.loads(l).get("example_zh") for l in jl))

    def test_docs_and_metadata(self):
        cur = cijie.__version__
        short = "v" + ".".join(cur.split(".")[:2])
        checks = {
            "README.md": [f"{short} 当前版本", "15,753", f"{len(USAGE_NOTES):,}", "example_zh", "没有真实学生数据"],
            "docs/DATA_CARD.md": [short, cur, "example_zh", "human_review=false"],
            "docs/MODEL_CARD.md": [short, cur, "example_zh", "human_review=false"],
            "docs/SDK_AND_API.md": [short, cur, "example_zh"],
            "docs/UPGRADE_NOTES_v1.63.md": ["1.63.0", "15,753", "1,311", "不是真人", "不宣称绝对零法律风险"],
            "CHANGELOG.md": ["## [1.63.0] — 2026-12-26", "## [" + cur + "]", "example_zh"],
            "CITATION.cff": [f"version: {cur}", "other-open"],
            ".zenodo.json": [f"\"version\": \"{cur}\"", "other-open"],
            "NOTICE": [cur, "example_zh"],
        }
        for rel, tokens in checks.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, (rel, token))


if __name__ == "__main__":
    unittest.main()
