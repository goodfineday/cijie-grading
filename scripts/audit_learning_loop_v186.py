# -*- coding: utf-8 -*-
"""审计 v1.86 离线学习应用：词境读本、四维掌握、学段限时计划、规则反馈、离线与边界。"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v186 import (  # noqa: E402
    audit_readability_v186,
    build_audio_manifest_v186,
    build_course_map_v186,
    build_course_packs_v186,
    build_advanced_packs_v186,
    build_daily_plan_v186,
    build_grammar_scope_v186,
    build_learning_pack_v186,
    build_mastery_profile_v186,
    build_parent_summary_v186,
    build_speaking_rubric_v186,
    build_stage_course_pack_v186,
    build_weekly_check_v186,
    build_writing_rubric_v186,
    evaluate_writing_v186,
    new_learning_state_v186,
    precheck_weekly_readers_v186,
    record_practice_v186,
    summarize_learning_state_v186,
)

checks: list[dict] = []


def chk(name: str, ok: bool, detail: object = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


html_path = ROOT / "dist" / "cijie-learning-loop-v1.86.html"
html = html_path.read_text(encoding="utf-8")
build = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v186.json").read_text(encoding="utf-8"))
pack = build_learning_pack_v186()

chk("01 version", cijie.__version__ == "1.86.0" and build["version"] == "1.86.0", cijie.__version__)
chk("02 html exists", html_path.is_file() and html_path.stat().st_size > 1_000_000, html_path.stat().st_size if html_path.is_file() else 0)
chk("03 html sha matches", hashlib.sha256(html_path.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
chk("04 placeholder replaced", "/*__CIJIE_DATA__*/null" not in html and 'id="cijie-data"' in html)
chk("05 schema", pack["schema"] == "cijie-learning-pack-v186-1.0" and pack["app_schema"] == "cijie-learning-app-v186-1.0", (pack["schema"], pack["app_schema"]))
chk("06 six stages", len(pack["stage_course_packs"]) == 6 and len(pack["stage_advanced_packs"]) == 6)
chk("07 core 1800", build["core_words_total"] == 1800, build["core_words_total"])
chk("08 advanced 1400", build["advanced_words_total"] == 1400, build["advanced_words_total"])
chk("09 total 3200", build["total_course_words"] == 3200, build["total_course_words"])
chk("10 weeks 72+56", build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56 and build["total_weeks"] == 128)
core = build_course_packs_v186()
adv = build_advanced_packs_v186()
core_weeks = [w for c in core.values() for w in c["weeks"]]
adv_weeks = [w for c in adv.values() for w in c["weeks"]]
all_weeks = core_weeks + adv_weeks
chk("11 core week shape", len(core_weeks) == 72 and all(len(w["target_words"]) == 25 and len(w["daily_words"]) == 5 and len(w["sentence_practice"]) == 5 for w in core_weeks))
chk("12 adv week shape", len(adv_weeks) == 56 and all(len(w["target_words"]) == 25 and len(w["sentence_practice"]) == 5 for w in adv_weeks))
chk("13 weekly readers 128 unique", len({w["passage"]["id"] for w in all_weeks}) == 128 and all(len(w["passage"]["text"]) > 100 for w in all_weeks), len({w["passage"]["id"] for w in all_weeks}))
chk("14 reader target hits 25", all(w["readability"]["target_word_hits"] == 25 and w["readability"]["target_word_coverage"] == 1.0 for w in all_weeks))
chk("15 reader known coverage >=0.95", all(w["readability"]["known_word_coverage"] >= 0.95 for w in all_weeks), min(w["readability"]["known_word_coverage"] for w in all_weeks))
chk("16 reader 5 questions", all(len(w["passage"]["questions"]) == 5 for w in all_weeks))
chk("17 extension reading kept", all(w.get("extension_passage", {}).get("id") and w["extension_passage"]["id"] != w["passage"]["id"] for w in all_weeks))
chk("18 reader mode", all(w.get("reading_mode") == "word_scenes_reader" for w in all_weeks))
chk("19 reader not story claim", all("不是连续叙事故事" in w["passage"].get("cohesion_note", "") for w in all_weeks))
chk("20 tier split", all(len(w["word_tiers"]["productive"]) + len(w["word_tiers"]["receptive"]) == 25 for w in all_weeks)
    and all(len(w["word_tiers"]["productive"]) == 12 for w in core["primary_low"]["weeks"] + core["primary_mid"]["weeks"] + adv["primary_low"]["weeks"] + adv["primary_mid"]["weeks"]))
chk("21 grammar scope 24", build_grammar_scope_v186()["total_blocks"] == 24 and all(w.get("grammar_scope", {}).get("pattern_task") for w in all_weeks))
pres = precheck_weekly_readers_v186(core, adv)
chk("22 reader precheck", pres["passed"] and pres["flagged"] == 0 and pres["readers"] == 128 and pres["unique_ids"] == 128, pres["flagged"])
rd = audit_readability_v186(core, adv)
chk("23 readability summary", rd["passages"] == 128 and rd["avg_target_word_coverage"] == 1.0 and rd["avg_known_word_coverage"] >= 0.99 and rd["low_target_coverage_rows"] == 0 and rd["low_known_coverage_rows"] == 0, rd["avg_known_word_coverage"])
am = build_audio_manifest_v186(core, adv)
chk("24 audio rows 6528", am["rows"] == 6528 and am["word_rows"] == 3200 and am["sentence_rows"] == 3200 and am["passage_rows"] == 128, am["rows"])
chk("25 audio zero bundled", am["bundled_audio_files"] == 0 and all(x["status"] == "pending_own_recording_or_buyout_license" and x["bundled"] is False for x in am["items"]))

st = new_learning_state_v186("primary_high", 1, "core")
chk("26 state schema", st["schema"] == "cijie-learning-state-v186-1.0" and st["skill_mastery"] == {})
for i in range(4):
    st = record_practice_v186(st, "course", True, "dictation", "2026-12-28")
chk("27 spell level 4", st["skill_mastery"]["course"]["spell"]["level"] == 4, st["skill_mastery"]["course"]["spell"])
st = record_practice_v186(st, "course", True, "word_to_meaning", "2026-12-28")
st = record_practice_v186(st, "course", True, "translation", "2026-12-28")
mp = build_mastery_profile_v186(st)
prof = {r["word"]: r for r in mp["words"]}["course"]
chk("28 four dimensions", set(prof["levels"]) == {"recognize", "listen", "spell", "use"} and prof["levels"]["recognize"] == 1 and prof["levels"]["spell"] == 4 and prof["levels"]["use"] == 1, prof)
ss = summarize_learning_state_v186(st, "2026-12-28")
chk("29 summary four dimensional", ss["four_dimensional"]["words_profiled"] == 1 and "weakest_counts" in ss["four_dimensional"])
chk("30 stage plans", set(pack["stage_task_plan"]) == set(core) and [pack["stage_task_plan"][k]["minutes"] for k in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")] == [10, 12, 15, 18, 20, 25])
plans = {code: build_daily_plan_v186(new_learning_state_v186(code, "core"), "2026-12-28") for code in core}
chk("31 plan stage core counts", all(len(plans[c]["tasks"]) == len(pack["stage_task_plan"][c]["core"]) for c in core), {c: len(plans[c]["tasks"]) for c in core})
chk("32 plan minutes under budget", all(plans[c]["estimated_core_minutes"] <= plans[c]["time_budget_minutes"] for c in core), {c: (plans[c]["estimated_core_minutes"], plans[c]["time_budget_minutes"]) for c in core})
chk("33 plan optional kept", all(len(plans[c]["optional_tasks"]) >= 1 and all(t["slot"] == "optional" for t in plans[c]["optional_tasks"]) for c in core))
chk("34 plan reader passage", all(plans[c]["passage"]["genre"] == "word_scenes_reader" for c in core))
wr = build_writing_rubric_v186("primary_low")
chk("35 writing rubric", len(wr["dimensions"]) == 4 and wr["rule_feedback_only"] is True and wr["synthetic"] is True and wr["human_review"] is False)
fb = evaluate_writing_v186("My mother grows herbs. I like her herbs because they smell good.", ["mother", "grow", "herb", "like", "smell"], "primary_low")
chk("36 writing feedback", fb["word_count"] == 12 and fb["target_words_used"] == 5 and fb["target_words_used_list"] == ["mother", "grow", "herb", "like", "smell"] and fb["rule_feedback_only"] and fb["not_a_grade"], fb["target_words_used_list"])
chk("37 writing suggestion", any("词数" in s for s in fb["suggestions"]))
sr = build_speaking_rubric_v186("senior")
chk("38 speaking rubric", len(sr["dimensions"]) == 4 and sr["not_pronunciation_assessment"] is True)
wc = build_weekly_check_v186("junior", "advanced", 2)
chk("39 weekly check", wc["stage"] == "junior" and wc["track"] == "advanced" and wc["week"] == 2 and len(wc["spelling"]) == 5 and len(wc["sentence_cloze"]) == 5)
ps = build_parent_summary_v186(st, "2026-12-28")
chk("40 parent summary", "four_dimensional" in ps and ps["stage_plan"]["time_budget_minutes"] == 15)
cm = build_course_map_v186(core, adv)
chk("41 course map", cm["totals"]["total_weeks"] == 128 and cm["totals"]["weekly_reader_rows"] == 128 and cm["totals"]["unique_weekly_readers"] == 128)
chk("42 reader boundary", "不是连续叙事故事" in pack["boundary"] and "真实学生数据 0" in pack["boundary"] and "随包音频 0 个" in pack["boundary"])
chk("43 mastery boundary", pack["mastery_model"]["rule_based"] is True and pack["mastery_model"]["not_assessment"] is True)
chk("44 no official claim", "不是官方课标" in pack["boundary"] and "不宣称提分" in pack["boundary"])
for marker in ["词境读本", "四维掌握度", "认读", "听辨", "拼写", "运用", "规则检查", "不是自动评分", "10 分钟", "25 分钟", "延伸", "不是连续叙事故事", "cijie_learning_loop_v186_state_", "cijie_learning_loop_v185_state", "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "speechSynthesis", "window.print"]:
    chk(f"marker:{marker}", marker in html)
for forbidden in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分", "零风险", "自动评分系统"]:
    chk(f"no-claim:{forbidden}", forbidden not in html)

chk("45 no external script", not re.search(r"<script[^>]+src=", html) and not re.search(r"<link[^>]+href=\"http", html))
chk("46 no external http", "http://" not in html and "https://" not in html)
chk("47 html size sane", 1_000_000 < html_path.stat().st_size < 12_000_000, html_path.stat().st_size)
m = list(re.finditer(r"<script>(.*?)</script>", html, re.S))
js = m[-1].group(1) if m else ""
chk("48 js extracted", len(js) > 20_000, len(js))
if js:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(js)
        tmp = f.name
    r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
    chk("49 js syntax", r.returncode == 0, (r.stderr or "")[:300])
chk("50 js 4d keys", all(k in js for k in ("SKILL_DIMS", "touchSkill", "skill_mastery", "writingRuleCheck", "STAGE_POLICY")))
chk("51 js v186 state key", "cijie_learning_loop_v186_state_" in js and "cijie_learning_loop_v185_state" in js)

failed = [c for c in checks if not c["ok"]]
out = {
    "kind": "learning_app_audit_v186", "version": cijie.__version__,
    "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed),
    "all_passed": not failed, "issues": [c["name"] for c in failed], "checks": checks,
    "html_sha256": build["html_sha256"], "html_bytes": build["html_bytes"],
    "synthetic": True, "human_review": False,
}
(ROOT / "reports" / "v1.18" / "learning_app_audit_v186.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"total={out['total']} passed={out['passed']} failed={out['failed']}")
for c in failed:
    print("FAIL", c["name"], c["detail"][:200])
raise SystemExit(1 if failed else 0)