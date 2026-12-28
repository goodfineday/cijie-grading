# -*- coding: utf-8 -*-
"""v1.84 学段课程学习应用审计：课程包契约、42 题定级、学段绑定、离线干净、禁用宣称、哈希与 JS 语法。"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "v1.18"
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "src"))


def main() -> int:
    import cijie
    from cijie.learning_loop_v184 import STAGE_BANDS_V184, STAGE_ORDER_V184, score_placement_v184

    pack = json.loads((REPORTS / "learning_pack_v184.json").read_text(encoding="utf-8"))
    build = json.loads((REPORTS / "learning_app_build_v184.json").read_text(encoding="utf-8"))
    html_path = DIST / "cijie-learning-loop-v1.84.html"
    html = html_path.read_text(encoding="utf-8")
    issues, checks = [], []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    add("pack_version", pack.get("version") == "1.84.0" and pack.get("schema") == "cijie-learning-pack-v184-1.0",
        f"version={pack.get('version')} schema={pack.get('schema')}")
    add("app_schema", pack.get("app_schema") == "cijie-learning-app-v184-1.0", str(pack.get("app_schema")))
    paths = pack.get("stage_paths", [])
    add("stage_count_6", len(paths) == 6 and [p.get("code") for p in paths] == list(STAGE_ORDER_V184), f"n={len(paths)}")
    add("stage_lexicon_sum_15753", sum(int(p.get("lexicon_words") or 0) for p in paths) == 15753,
        str(sum(int(p.get("lexicon_words") or 0) for p in paths)))
    caps = pack.get("capability_map", [])
    add("capability_map_6x7", len(caps) == 6 and all(len(c.get("dimensions", {})) == 7 for c in caps),
        f"stages={len(caps)} dims={[len(c.get('dimensions', {})) for c in caps]}")

    packs = pack.get("stage_course_packs", {})
    add("stage_packs_6", list(packs.keys()) == list(STAGE_ORDER_V184), str(list(packs.keys())))
    total_words, total_cards, total_weeks = 0, 0, 0
    bad_cards, bad_weeks, bad_bind, bad_days = [], [], [], []
    passage_ids, per_stage = [], {}
    for code in STAGE_ORDER_V184:
        sp = packs.get(code) or {}
        cards = sp.get("cards") or []
        weeks = sp.get("weeks") or []
        words = [c.get("w") for c in cards]
        total_words += len(words)
        total_cards += len(cards)
        total_weeks += len(weeks)
        per_stage[code] = len(cards)
        if len(cards) != 300 or len(set(words)) != 300:
            bad_cards.append(f"{code}:cards={len(cards)}/unique={len(set(words))}")
        if sorted(sp.get("grade_bands") or []) != sorted(STAGE_BANDS_V184[code]):
            bad_bind.append(f"{code}:bands={sp.get('grade_bands')}")
        for c in cards:
            if not (c.get("w") and c.get("zh") and c.get("ex") and c.get("ex_zh") and c.get("ipa") and c.get("band")):
                bad_cards.append(f"{code}:{c.get('w')}")
            if c.get("band") not in STAGE_BANDS_V184[code]:
                bad_cards.append(f"{code}:{c.get('w')}:band={c.get('band')}")
        if len(weeks) != 12:
            bad_weeks.append(f"{code}:weeks={len(weeks)}")
        seen_week_words = []
        for w in weeks:
            target = w.get("target_words") or []
            seen_week_words.extend(target)
            if len(target) != 25 or len(set(target)) != 25 or any(t not in set(words) for t in target):
                bad_weeks.append(f"{code}:w{w.get('week')}:target")
            for key in ("passage", "phonics_focus", "language_focus", "output_task"):
                if not isinstance(w.get(key), dict) or not w.get(key):
                    bad_bind.append(f"{code}:w{w.get('week')}:{key}")
            ps = w.get("passage") or {}
            if ps.get("grade_band") not in STAGE_BANDS_V184[code] or not ps.get("title") or not ps.get("text") or not ps.get("zh"):
                bad_bind.append(f"{code}:w{w.get('week')}:passage")
            passage_ids.append(ps.get("id"))
            lf = w.get("language_focus") or {}
            ot = w.get("output_task") or {}
            if not (lf.get("function_zh") and lf.get("patterns") and lf.get("prompt") and lf.get("stage_expectation")):
                bad_bind.append(f"{code}:w{w.get('week')}:language_focus")
            if not (ot.get("type") and ot.get("title") and ot.get("prompt")):
                bad_bind.append(f"{code}:w{w.get('week')}:output_task")
            days = w.get("daily_words") or []
            flat = [x for d in days for x in d]
            if len(days) != 5 or any(len(d) != 5 for d in days) or sorted(flat) != sorted(target):
                bad_days.append(f"{code}:w{w.get('week')}")
        if sorted(seen_week_words) != sorted(words):
            bad_weeks.append(f"{code}:coverage={len(set(seen_week_words))}")
    add("course_words_1800", total_words == 1800 and total_cards == 1800, f"words={total_words} cards={total_cards} per_stage={per_stage}")
    add("stage_cards_valid_300_each", not bad_cards, ", ".join(bad_cards[:5]) or "300 unique words each; mandatory fields ok")
    add("weeks_12_each_25_words_cover_300", total_weeks == 72 and not bad_weeks, ", ".join(bad_weeks[:5]) or f"weeks={total_weeks}")
    add("weeks_bind_passage_phonics_language_output", not bad_bind, ", ".join(bad_bind[:6]) or "72 weeks x 4 bindings ok")
    add("daily_words_5x5_cover_week", not bad_days, ", ".join(bad_days[:5]) or "72 weeks x 5 days x 5 words ok")
    add("passages_72_unique", len(passage_ids) == 72 and len(set(passage_ids)) == 72, f"unique={len(set(passage_ids))}")
    stats = {code: packs[code].get("stats", {}) for code in STAGE_ORDER_V184}
    add("course_stats_consistent", all(s.get("words") == 300 and s.get("weeks") == 12 and s.get("weeks_with_passage") == 12
        and s.get("weeks_with_phonics") == 12 and s.get("weeks_with_language_focus") == 12
        and s.get("weeks_with_output_task") == 12 and s.get("target_words_total") == 300 for s in stats.values()),
        json.dumps({k: v.get("with_depth") for k, v in stats.items()}, ensure_ascii=False))

    pl = pack.get("placement", {})
    items = pl.get("items", [])
    add("placement_42", pl.get("item_count") == 42 and len(items) == 42, f"items={len(items)}")
    ok_items = 0
    for it in items:
        opts = it.get("options", [])
        if (len(opts) == 4 and len(set(opts)) == 4 and 0 <= int(it.get("answer", -1)) < 4
                and opts[int(it.get("answer", -1))] == it.get("answer_text") and it.get("prompt")):
            ok_items += 1
    add("placement_items_self_consistent", ok_items == 42, f"ok={ok_items}/42")
    bands = [it.get("band") for it in items]
    add("placement_bands_6_each", all(bands.count(f"G{i}") == 6 for i in range(1, 8)), "G1-G7 x6")
    add("placement_types_3_each_band", all(sum(1 for it in items if it.get("band") == f"G{i}" and it.get("type") == t) == 2
        for i in range(1, 8) for t in ("meaning_to_word", "word_to_meaning", "sentence_gap")), "2 types x 3 per band")
    full = score_placement_v184([{"id": it["id"], "chosen": it["answer"]} for it in items])
    zero = score_placement_v184({})
    boundary_ok = True
    for stage, th in (("primary_low", 0), ("primary_mid", 12), ("primary_high", 18), ("bridge", 24), ("junior", 30), ("senior", 36)):
        # 构造恰好达到阈值的最小正确集合
        answers = [{"id": it["id"], "chosen": it["answer"] if i < th else (it["answer"] + 1) % 4} for i, it in enumerate(items)]
        if score_placement_v184(answers)["recommended_stage"] != stage:
            boundary_ok = False
    add("placement_thresholds_6", full.get("recommended_stage") == "senior" and zero.get("recommended_stage") == "primary_low" and boundary_ok,
        f"full={full.get('recommended_stage')} zero={zero.get('recommended_stage')} boundary_ok={boundary_ok}")

    add("review_policy", pack.get("review_policy", {}).get("intervals_days") == [1, 3, 7, 14]
        and pack.get("review_policy", {}).get("mastery_levels") == ["未接触", "见过", "能辨认", "能拼写", "已掌握"],
        "1/3/7/14 and 5 mastery levels")
    am = pack.get("audio_manifest_summary", {})
    add("audio_manifest_3600", am.get("rows") == 3600 and am.get("word_rows") == 1800
        and am.get("sentence_rows") == 1800 and am.get("bundled_audio_files") == 0, str(am))
    add("semantic_rubric_5", len(pack.get("semantic_rubric", [])) == 5, str(len(pack.get("semantic_rubric", []))))
    add("boundary_flags", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and pack.get("calibrated") is False
        and pack.get("not_official_curriculum") is True, "synthetic / not official")
    add("entry_routes_4", len(pack.get("entry_routes", [])) == 4 and {r.get("code") for r in pack.get("entry_routes", [])} ==
        {"zero_start", "primary_grade3", "junior_grade7", "senior_start"}, f"n={len(pack.get('entry_routes', []))}")

    app_bytes = html_path.read_bytes()
    add("html_hash_matches_build", len(app_bytes) == build.get("html_bytes")
        and hashlib.sha256(app_bytes).hexdigest() == build.get("html_sha256"), f"bytes={len(app_bytes)}")
    add("build_stage_counts", build.get("course_words_total") == 1800 and build.get("stage_count") == 6
        and build.get("placement_items") == 42 and build.get("total_reading_weeks") == 72,
        str({k: build.get(k) for k in ("course_words_total", "stage_count", "placement_items", "total_reading_weeks")}))
    bad_res = [x for x in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http') if x in html]
    add("offline_clean", not bad_res, ", ".join(bad_res) or "no external script/style/resource URLs")
    forbidden = ["经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"]
    found = [x for x in forbidden if x in html]
    add("no_forbidden_claims", not found, ", ".join(found) or "ok")
    markers = ["speechSynthesis", "listen_word", "word_to_meaning", "dictation", "localStorage",
               "cijie_learning_loop_v184_state", "42 题诊断定级", "六学段课程包", "选择学习周", "今日学习计划",
               "家长摘要", "教师离线班级报告", "本周输出任务", "分级阅读", "拼读专项", "语言功能",
               "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "0 个随包音频"]
    miss = [x for x in markers if x not in html]
    add("app_feature_markers", not miss, ", ".join(miss) or "ok")
    add("no_unreplaced_placeholders", "__CIJIE_DATA__" not in html and "__VERSION__" not in html, "placeholders replaced")

    scripts = re.findall(r"<script(?![^>]*type=\"application/json\")[^>]*>(.*?)</script>", html, flags=re.S)
    js = scripts[-1] if scripts else ""
    add("inline_script_found", len(js) > 4000, f"chars={len(js)}")
    node_ok, node_detail = False, "node not found"
    try:
        with tempfile.TemporaryDirectory() as td:
            jsp = Path(td) / "app.js"
            jsp.write_text(js, encoding="utf-8")
            proc = subprocess.run(["node", "--check", str(jsp)], capture_output=True, text=True)
            node_ok = proc.returncode == 0
            node_detail = (proc.stderr or proc.stdout or "ok").strip()[:300]
    except Exception as e:
        node_detail = str(e)
    add("javascript_syntax_node_check", node_ok, node_detail)

    passed = not issues
    rep = {"version": "1.84.0", "kind": "learning_app_audit_v184", "synthetic": True, "human_review": False,
           "passed": passed, "issues": issues, "checks": checks,
           "html_bytes": len(app_bytes), "html_sha256": hashlib.sha256(app_bytes).hexdigest(),
           "package_version": cijie.__version__}
    (REPORTS / "learning_app_audit_v184.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": passed, "checks": len(checks), "issues": issues,
                      "html_bytes": len(app_bytes), "sha": rep["html_sha256"][:16]}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())