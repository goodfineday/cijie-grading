"""v1.56 回归测试：高层 SDK、本地 API、Pilot Kit、CLI 与规则预检审校队列。"""

from __future__ import annotations

import contextlib
import csv
import importlib.util
import io
import json
import math
import random
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import cijie
from cijie import cli, efficacy, pilot, sdk
from cijie.api_server import ResponseStore, create_server

ROOT = Path(__file__).resolve().parent.parent

DEMO_WORDS = (
    "apple, library, friend, family, water, school, morning, animal, teacher, garden, "
    "weather, holiday, environment, protect, improve, decide, make, problem, future, culture, "
    "habit, explain, opinion, experience, travel, healthy, respect, courage, ancient, tradition"
)


def _load_script(name: str):
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _request(url: str, payload=None, method=None, raw_body=None):
    data = raw_body if raw_body is not None else (json.dumps(payload).encode("utf-8") if payload is not None else None)
    req = urllib.request.Request(url, data=data, method=method or ("POST" if data is not None else "GET"))
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        return exc.code, json.loads(body), dict(exc.headers)


class TestV57SDK(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertEqual(cijie.__version__, "1.56.0")
        for name in ("lookup_word", "batch_grade", "analyze_wordlist", "analyze_text", "analyze_real_efficacy"):
            self.assertTrue(hasattr(cijie, name), name)

    def test_lookup_inflected_word_and_unknown(self):
        rec = sdk.lookup_word("environments")
        self.assertIsNotNone(rec)
        self.assertEqual(rec["matched_form"], "environment")
        self.assertEqual(rec["word"], "environment")
        self.assertTrue(rec["ipa"])
        self.assertAlmostEqual(rec["cji"], 63.7, places=1)
        self.assertLessEqual(rec["cji_low"], rec["cji"])
        self.assertGreaterEqual(rec["cji_high"], rec["cji"])
        self.assertTrue(rec["meaning_zh"])
        self.assertTrue(rec["example_original"])
        self.assertEqual(rec["review_status"], "auto_assisted_unreviewed")
        self.assertIsNone(sdk.lookup_word("zzzznotaword"))
        # 不带内容层也可查询
        bare = sdk.lookup_word("environment", include_content=False)
        self.assertIsNotNone(bare)
        self.assertIsNone(bare.get("meaning_zh"))

    def test_batch_grade_reports_unknown(self):
        out = sdk.batch_grade(["apple", "zzzznotaword", "banana"], target_preset="junior_core")
        self.assertEqual(out["summary"]["n_input_unique"], 3)
        self.assertEqual(out["summary"]["n_matched"], 2)
        self.assertEqual(out["summary"]["n_unknown"], 1)
        self.assertEqual(out["unknown"], ["zzzznotaword"])
        second = out["results"][1]
        self.assertEqual(second["word"], "banana")
        self.assertTrue(second["in_target_preset"])
        self.assertIn("meaning_zh", out["results"][0])
        with self.assertRaises(ValueError):
            sdk.batch_grade(["apple"], target_preset="not_a_preset")

    def test_list_presets_contract(self):
        presets = sdk.list_presets()
        self.assertEqual(len(presets), 11)
        self.assertEqual(presets[0]["name"], "primary_basic")
        self.assertEqual(presets[0]["target"], 500)
        self.assertEqual(presets[-1]["name"], "cet6_core")
        self.assertEqual(presets[-1]["target"], 6000)
        self.assertTrue(all(p["core_coverage"] == 1.0 for p in presets))
        self.assertTrue(all(not p["is_official_curriculum"] for p in presets))

    def test_analyze_wordlist_demo(self):
        rep = sdk.analyze_wordlist(DEMO_WORDS, target_preset="junior_core", days=7, include_markdown=True)
        self.assertEqual(rep["version"], "1.56.0")
        self.assertEqual(rep["summary"]["n_matched"], 30)
        self.assertEqual(rep["summary"]["n_unknown"], 0)
        self.assertEqual(rep["recommended_preset"], "senior_basic")
        self.assertEqual(rep["target_preset"], "junior_core")
        self.assertEqual(rep["target_preset_covered"], 23)
        self.assertEqual(rep["target_preset_need_learning"], 7)
        self.assertAlmostEqual(rep["target_preset_coverage"], 23 / 30, places=4)
        self.assertEqual(len(rep["preset_coverage"]), 11)
        self.assertEqual(len(rep["records"]), 30)
        self.assertEqual(len(rep["learning_plan"]["schedule"]), 7)
        self.assertEqual(len(rep["learning_plan"]["words"]), 7)
        self.assertTrue(rep["synthetic"])
        self.assertFalse(rep["human_review"])
        self.assertTrue(any("不是官方" in b for b in rep["boundaries"]))
        self.assertNotIn("None", rep["markdown"])
        for token in ("学段词表画像", "11 档原创学段预设", "7 天学习路径", "不是官方词表或考试范围"):
            self.assertIn(token, rep["markdown"])
        missing = [r["word"] for r in rep["records"] if not r["in_target_preset"]]
        self.assertEqual(missing, ["environment", "protect", "improve", "decide", "culture", "healthy", "tradition"])

    def test_analyze_wordlist_errors_and_caps(self):
        with self.assertRaises(ValueError):
            sdk.analyze_wordlist("apple", target_preset="nope")
        with self.assertRaises(ValueError):
            sdk.analyze_wordlist("apple", days=0)
        rep = sdk.analyze_wordlist("apple, banana, zzzznotaword", target_preset="primary_basic", include_content=False)
        self.assertEqual(len(rep["records"]), 2)
        self.assertEqual(rep["summary"]["n_unknown"], 1)
        self.assertEqual(rep["unknown_words"], ["zzzznotaword"])
        self.assertEqual(rep["target_preset_need_learning"], 0)
        self.assertNotIn("markdown", rep)
        with self.assertRaises(ValueError):
            sdk.analyze_wordlist("apple, banana, apple, banana", max_records=3)

    def test_analyze_text(self):
        text = (
            "Our teacher asked us to protect the environment. We decided to explain the problem to younger children, "
            "and we made a simple plan for our school garden. The experience taught us that a small habit can improve our future."
        )
        rep = sdk.analyze_text(text, known_preset="primary_core", days=7)
        self.assertEqual(rep["known_preset"], "primary_core")
        self.assertGreater(rep["profile"]["n_tokens"], 30)
        self.assertIn("new_word_token_ratio", rep["profile"])
        self.assertEqual(len(rep["preset_coverage"]), 11)
        self.assertTrue(rep["learning_plan"]["days"])
        self.assertTrue(rep["synthetic"])
        self.assertFalse(rep["human_review"])
        self.assertTrue(rep["difficult_words"])
        with self.assertRaises(ValueError):
            sdk.analyze_text("hello", known_preset="nope")


class TestV57API(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.server = create_server(host="127.0.0.1", port=0, data_dir=self.tmp_path / "var", cors_origin="*")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.tmp.cleanup()

    def test_health_presets_and_word(self):
        code, body, headers = _request(self.base + "/health")
        self.assertEqual(code, 200)
        self.assertEqual(body["version"], "1.56.0")
        self.assertEqual(body["service"], "cijie-api")
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "*")
        code, body, _ = _request(self.base + "/v1/presets")
        self.assertEqual(len(body["presets"]), 11)
        code, body, _ = _request(self.base + "/v1/word/environment")
        self.assertEqual(code, 200)
        self.assertAlmostEqual(body["word"]["cji"], 63.7, places=1)
        code, body, _ = _request(self.base + "/v1/word/environment?content=0")
        self.assertIsNone(body["word"].get("meaning_zh"))
        code, body, _ = _request(self.base + "/v1/word/zzzznotaword")
        self.assertEqual(code, 404)
        self.assertFalse(body["ok"])
        code, body, _ = _request(self.base + "/v1/nope")
        self.assertEqual(code, 404)

    def test_grade_analyze_and_profile_text(self):
        code, body, _ = _request(self.base + "/v1/grade", {"words": ["apple", "zzzznotaword"], "target_preset": "junior_core"})
        self.assertEqual(code, 200)
        self.assertEqual(body["summary"]["n_matched"], 1)
        self.assertEqual(body["summary"]["n_unknown"], 1)
        self.assertTrue(body["results"][0]["in_target_preset"])
        code, body, _ = _request(self.base + "/v1/analyze", {"words": "apple, library, teacher", "target_preset": "primary_basic", "markdown": True})
        self.assertEqual(code, 200)
        self.assertEqual(body["report"]["summary"]["n_matched"], 3)
        self.assertIn("学段词表画像", body["report"]["markdown"])
        code, body, _ = _request(self.base + "/v1/analyze", {"words": "apple", "target_preset": "nope"})
        self.assertEqual(code, 400)
        code, body, _ = _request(self.base + "/v1/profile-text", {"text": "Our teacher asked us to protect the environment.", "known_preset": "primary_core"})
        self.assertEqual(code, 200)
        self.assertGreater(body["report"]["profile"]["n_tokens"], 5)
        code, body, _ = _request(self.base + "/v1/grade", {"words": [1, 2]})
        self.assertEqual(code, 400)
        code, body, _ = _request(self.base + "/v1/analyze", raw_body=b"{not-json")
        self.assertEqual(code, 400)

    def test_responses_privacy_dedupe_and_summary(self):
        # 合法记录
        code, body, _ = _request(self.base + "/v1/responses", {"participant_id": "p001", "item_id": "apple", "correct": 1, "group": "classA", "grade": "5"})
        self.assertEqual(code, 200)
        self.assertEqual(body["accepted"], 1)
        self.assertEqual(body["rejected_count"], 0)
        # 重复记录
        code, body, _ = _request(self.base + "/v1/responses", {"participant_id": "p001", "item_id": "apple", "correct": 0})
        self.assertEqual(body["accepted"], 0)
        self.assertEqual(body["duplicates"], 1)
        # 手机号 / 邮箱 / 额外姓名字段 / 非词库题项 / 非法正确值全部拒绝
        bad = [
            {"participant_id": "13800138000", "item_id": "apple", "correct": 1},
            {"participant_id": "a@b.com", "item_id": "apple", "correct": 1},
            {"participant_id": "p002", "item_id": "apple", "correct": 1, "name": "张三"},
            {"participant_id": "p002", "item_id": "zzzznotaword", "correct": 1},
            {"participant_id": "p002", "item_id": "apple", "correct": "maybe"},
            {"participant_id": "p002", "item_id": "apple", "correct": 1, "grade": "五年级"},
        ]
        code, body, _ = _request(self.base + "/v1/responses", {"records": bad})
        self.assertEqual(code, 200)
        self.assertEqual(body["accepted"], 0)
        self.assertEqual(body["rejected_count"], len(bad))
        self.assertEqual(body["total_stored"], 1)
        # 混合批次：1 条合法 1 条重复 1 条拒绝
        code, body, _ = _request(self.base + "/v1/responses", {"records": [
            {"participant_id": "p002", "item_id": "environment", "correct": True, "group": "classA", "grade": "8"},
            {"participant_id": "p002", "item_id": "environment", "correct": 1},
            {"participant_id": "p003", "item_id": "apple", "correct": 1, "phone": "13800138000"},
        ]})
        self.assertEqual(body["accepted"], 1)
        self.assertEqual(body["duplicates"], 1)
        self.assertEqual(body["rejected_count"], 1)
        code, body, _ = _request(self.base + "/v1/responses/summary")
        self.assertEqual(body["summary"]["total_records"], 2)
        self.assertEqual(body["summary"]["n_participants"], 2)
        self.assertEqual(body["summary"]["n_items"], 2)
        self.assertEqual(body["summary"]["correct_rate"], 1.0)
        raw = (self.tmp_path / "var" / "responses.csv").read_text(encoding="utf-8")
        self.assertNotIn("13800138000", raw)
        self.assertNotIn("a@b.com", raw)
        self.assertNotIn("张三", raw)
        self.assertNotIn("phone", raw)
        self.assertEqual(raw.splitlines()[0], "participant_id,item_id,correct,group,grade")

    def test_response_store_limits(self):
        store = ResponseStore(self.tmp_path / "limits")
        with self.assertRaises(ValueError):
            store.append([{"participant_id": f"p{i}", "item_id": "apple", "correct": 1} for i in range(2001)])


class TestV57Pilot(unittest.TestCase):
    def test_sampling_stratified_and_deterministic(self):
        a = pilot.sample_pilot_items("junior_core", 100, seed=42)
        b = pilot.sample_pilot_items("junior_core", 100, seed=42)
        self.assertEqual(a, b)
        self.assertEqual(len({r["item_id"] for r in a}), 100)
        self.assertTrue(all(r["ipa"] for r in a))
        self.assertTrue(all(r["item_id"] == r["item_id"].lower() for r in a))
        # 四分位分层都应有代表
        cjis = [r["cji"] for r in a]
        q1, q3 = sorted(cjis)[25], sorted(cjis)[75]
        self.assertTrue(any(c <= q1 for c in cjis))
        self.assertTrue(any(c >= q3 for c in cjis))
        with self.assertRaises(ValueError):
            pilot.sample_pilot_items("nope", 10)
        with self.assertRaises(ValueError):
            pilot.sample_pilot_items("primary_basic", 501)

    def test_write_kit_is_blank_and_honest(self):
        with tempfile.TemporaryDirectory() as td:
            man = pilot.write_pilot_kit(td, preset="primary_core", participants=6, items=12, seed=7)
            self.assertEqual(man["schema"], "cijie-pilot-kit-1.0")
            self.assertEqual(man["version"], "1.56.0")
            self.assertFalse(man["contains_real_data"])
            self.assertEqual(man["participants"], 6)
            self.assertEqual(man["items"], 12)
            for name in ("pilot_items.tsv", "responses_template.csv", "pilot_protocol.md", "preregistration_template.md", "manifest.json"):
                self.assertTrue((Path(td) / name).exists(), name)
            with (Path(td) / "responses_template.csv").open(encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 72)
            self.assertEqual(len({r["participant_id"] for r in rows}), 6)
            self.assertTrue(all(r["correct"] == "" and r["group"] == "" and r["grade"] == "" for r in rows))
            protocol = (Path(td) / "pilot_protocol.md").read_text(encoding="utf-8")
            self.assertIn("--attest-real", protocol)
            self.assertIn("不包含任何真实学生作答", protocol)
            self.assertIn("不得宣称效度成立", protocol)
            summary = json.loads((Path(td) / "manifest.json").read_text(encoding="utf-8"))
            self.assertFalse(summary["contains_real_data"])
            self.assertEqual(sum(summary["strata_counts"].values()), 12)

    def test_analyze_pilot_synthetic_and_real_guard(self):
        rng = random.Random(156)
        words = ["apple", "water", "school", "friend", "family", "garden", "window", "market", "travel", "holiday",
                 "weather", "teacher", "animal", "morning", "library", "environment", "protect", "improve", "decide", "culture"]
        rows = []
        for idx, w in enumerate(words):
            cji = 30 + idx * 2.0
            b = (cji - 50.0) / 10.0
            for p in range(55):
                prob = 1.0 / (1.0 + math.exp(-(rng.gauss(0.0, 1.2) - b)))
                rows.append({"participant_id": f"s{p:03d}", "item_id": w, "correct": "1" if rng.random() < prob else "0"})
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            inp = td / "resp.csv"
            with inp.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["participant_id", "item_id", "correct"])
                w.writeheader()
                w.writerows(rows)
            out = td / "syn"
            rep = pilot.analyze_pilot(inp, out, cohort="synthetic_demo", min_matched=10)
            self.assertTrue(rep["ok"])
            self.assertTrue(rep["synthetic"])
            self.assertFalse(rep["real_evidence"])
            self.assertEqual(rep["data_origin"], "synthetic_demo")
            self.assertTrue((out / "real_efficacy_report.json").exists())
            # 未签认真实队列必须拒绝
            rep_bad = pilot.analyze_pilot(inp, td / "bad", cohort="real", min_matched=10)
            self.assertFalse(rep_bad["ok"])
            self.assertFalse(rep_bad["real_evidence"])
            # 真实队列即使签认，样本不足也不能成为 real_evidence
            rep_h = pilot.analyze_pilot(inp, td / "honest", cohort="real", attested=True, min_matched=10)
            self.assertTrue(rep_h["ok"])
            self.assertFalse(rep_h["synthetic"])
            self.assertFalse(rep_h["real_evidence"])
            self.assertEqual(rep_h["sample"]["sample_adequacy"], "insufficient")

    def test_cli_pilot_and_analyze(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            code = cli.main(["pilot", "init", "--out", str(td / "kit"), "--preset", "primary_core", "--participants", "4", "--items", "8", "--json"])
            self.assertEqual(code, 0)
            self.assertTrue((td / "kit" / "responses_template.csv").exists())
            code = cli.main(["analyze", "--words", "apple, library, teacher", "--preset", "primary_basic", "--quiet"])
            self.assertEqual(code, 0)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["lookup", "environment", "--json"])
            self.assertEqual(code, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["matched_form"], "environment")


class TestV57ReviewQueue(unittest.TestCase):
    def test_queue_generated_artifacts_are_honest(self):
        summary = json.loads((ROOT / "reports" / "v1.18" / "content_review_summary_v156.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["version"], "1.56.0")
        self.assertTrue(summary["synthetic"])
        self.assertFalse(summary["human_review"])
        self.assertEqual(summary["reviewed_count"], 0)
        self.assertEqual(summary["n_queue"], 3000)
        self.assertEqual(summary["high_priority_n"] + summary["medium_priority_n"] + summary["low_priority_n"], 3000)
        qpath = ROOT / "reports" / "v1.18" / "content_review_queue_v156.tsv"
        with qpath.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 3000)
        self.assertIn("human_decision", rows[0])
        self.assertIn("reviewer_notes", rows[0])
        self.assertTrue(all(r["human_decision"] == "" and r["reviewer_notes"] == "" for r in rows[:50]))
        self.assertTrue(all(int(r["risk_score"]) >= 0 for r in rows))
        # 规则预检能定位儿童敏感/内容标记，但不把 'love' 误报为儿童敏感
        flagged = {r["word"]: r["risk_flags"] for r in rows[:100]}
        self.assertNotIn("child_sensitive", flagged.get("love", ""))
        self.assertIn("content_flag_high", flagged.get("dead", ""))

    def test_script_build_queue_small(self):
        mod = _load_script("content_review_queue_v156")
        result = mod.build_queue(top_n=60)
        self.assertEqual(result["n_queue"], 60)
        self.assertEqual(result["reviewed_count"], 0)
        self.assertFalse(result["human_review"])
        self.assertEqual(len(result["records"]), 60)
        self.assertTrue(all(r["human_decision"] == "" for r in result["records"]))


if __name__ == "__main__":
    unittest.main()