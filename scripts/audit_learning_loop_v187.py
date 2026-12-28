# -*- coding: utf-8 -*-
"""审计 v1.87 学习闭环 3.1：四维间隔掌握、学习强度、锚定故事、写作反馈 2.0、音频生产计划与离线应用。"""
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
from cijie.learning_loop_v187 import (  # noqa: E402
    audit_anchor_stories_v187,
    build_advanced_packs_v187,
    build_audio_manifest_v187,
    build_audio_production_plan_v187,
    build_course_map_v187,
    build_course_packs_v187,
    build_daily_plan_v187,
    build_learning_pack_v187,
    build_mastery_profile_v187,
    build_next_steps_v187,
    build_parent_summary_v187,
    build_skill_review_queue_v187,
    build_stage_course_pack_v187,
    build_weekly_check_v187,
    evaluate_writing_v187,
    load_anchor_stories_v187,
    new_learning_state_v187,
    record_practice_v187,
    set_load_level_v187,
    summarize_learning_state_v187,
)

checks: list[dict] = []


def chk(name: str, ok: bool, detail: object = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


html_path = ROOT / "dist" / "cijie-learning-loop-v1.87.html"
html = html_path.read_text(encoding="utf-8")
build = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v187.json").read_text(encoding="utf-8"))
pack = build_learning_pack_v187()

chk("01 version", cijie.__version__ == "1.87.0" and build["version"] == "1.87.0", cijie.__version__)
chk("02 html exists", html_path.is_file() and html_path.stat().st_size > 1_000_000, html_path.stat().st_size if html_path.is_file() else 0)
chk("03 html sha matches", hashlib.sha256(html_path.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
chk("04 placeholder replaced", "/*__CIJIE_DATA__*/null" not in html and "__VERSION__" not in html and 'id="cijie-data"' in html)
chk("05 schema", pack["schema"] == "cijie-learning-pack-v187-1.0" and pack["app_schema"] == "cijie-learning-app-v187-1.0", (pack["schema"], pack["app_schema"]))
chk("06 six stages", len(pack["stage_course_packs"]) == 6 and len(pack["stage_advanced_packs"]) == 6)
chk("07 core 1800", build["core_words_total"] == 1800, build["core_words_total"])
chk("08 advanced 1400", build["advanced_words_total"] == 1400, build["advanced_words_total"])
chk("09 total 3200", build["total_course_words"] == 3200, build["total_course_words"])
chk("10 weeks 72+56", build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56 and build["total_weeks"] == 128)

core = build_course_packs_v187()
adv = build_advanced_packs_v187()
core_weeks = [w for c in core.values() for w in c["weeks"]]
adv_weeks = [w for c in adv.values() for w in c["weeks"]]
all_weeks = core_weeks + adv_weeks
chk("11 core week shape kept", len(core_weeks) == 72 and all(len(w["target_words"]) == 25 and len(w["daily_words"]) == 5 and len(w["sentence_practice"]) == 5 for w in core_weeks))
chk("12 adv week shape kept", len(adv_weeks) == 56 and all(len(w["target_words"]) == 25 and len(w["sentence_practice"]) == 5 for w in adv_weeks))
chk("13 weekly readers kept", len({w["passage"]["id"] for w in all_weeks}) == 128 and all(len(w["passage"]["text"]) > 100 for w in all_weeks))
chk("14 reader target hits kept", all(w["readability"]["target_word_hits"] == 25 and w["readability"]["target_word_coverage"] == 1.0 for w in all_weeks))
chk("15 reader known coverage kept", all(w["readability"]["known_word_coverage"] >= 0.95 for w in all_weeks), min(w["readability"]["known_word_coverage"] for w in all_weeks))
chk("16 extension story kept", all(w.get("extension_passage", {}).get("id") and w["extension_passage"]["id"] != w["passage"]["id"] for w in all_weeks))

stories = load_anchor_stories_v187()
aa = audit_anchor_stories_v187(stories)
chk("17 anchor stories 12", len(stories) == 12 and len({s["id"] for s in stories}) == 12, len(stories))
chk("18 anchor two per stage", aa["by_stage"] == {k: 2 for k in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")}, aa["by_stage"])
chk("19 anchor audit passed", aa["passed"] and aa["flagged"] == 0, aa["flagged"])
chk("20 anchor coverage", aa["avg_known_word_coverage"] >= 0.95 and aa["min_known_word_coverage"] >= 0.95 and aa["min_focus_words"] >= 3, (aa["avg_known_word_coverage"], aa["min_known_word_coverage"]))
chk("21 anchor wordcount sane", 60 <= aa["min_word_count"] and aa["max_word_count"] <= 350 and 100 <= aa["avg_word_count"] <= 180, (aa["min_word_count"], aa["max_word_count"], aa["avg_word_count"]))
chk("22 anchor synthetic flags", all(s.get("synthetic") is True and s.get("human_review") is False and s.get("original") is True for s in stories) and aa["synthetic"] is True and aa["human_review"] is False)
chk("23 anchor questions >=3", all(len(s["questions"]) >= 3 and all(q.get("q") and q.get("answer") for q in s["questions"]) for s in stories))
chk("24 anchor mounted stage level", all(len(core[c]["anchor_stories"]) == 2 and len(adv[c]["anchor_stories"]) == 2 for c in core))
anchor_core_weeks = [w for w in core_weeks if w.get("anchor_story")]
anchor_adv_weeks = [w for w in adv_weeks if w.get("anchor_story")]
chk("25 anchor core week1+9", len(anchor_core_weeks) == 12 and all(w["week"] in (1, 9) for w in anchor_core_weeks))
chk("26 anchor adv week1/9", len(anchor_adv_weeks) == 10 and all(w["week"] in (1, 9) for w in anchor_adv_weeks), len(anchor_adv_weeks))
chk("27 anchor assignment total 22", build["anchor_story_assignments"] == 22 and sum(p["anchor_story_assignments"] for p in list(core.values()) + list(adv.values())) == 22, build["anchor_story_assignments"])
chk("28 anchor reading tracks", all(w.get("reading_tracks") == ["word_scenes_reader", "extension_passage", "anchor_story"] for w in anchor_core_weeks + anchor_adv_weeks))
chk("29 anchor distinct from reader", all(w["anchor_story"]["id"] != w["passage"]["id"] for w in anchor_core_weeks + anchor_adv_weeks))

rd = build["readability_summary"]
chk("30 readability kept", build["avg_target_word_coverage"] == 1.0 and build["avg_known_word_coverage"] >= 0.99 and build["reader_precheck_flagged"] == 0, build["avg_known_word_coverage"])
am = build_audio_manifest_v187(core, adv)
chk("31 audio rows 6540", am["rows"] == 6540 and am["word_rows"] == 3200 and am["sentence_rows"] == 3200 and am["passage_rows"] == 128 and am["anchor_story_rows"] == 12, am["rows"])
chk("32 audio zero bundled", am["bundled_audio_files"] == 0 and all(x["status"] == "pending_own_recording_or_buyout_license" and x["bundled"] is False for x in am["items"]))
chk("33 audio anchor filenames", all(x["planned_filename"].startswith("audio/anchor_story/") and x["text"] and x["meaning_zh"] for x in am["items"] if x["kind"] == "anchor_story"))
ap = build_audio_production_plan_v187(am)
chk("34 audio production rows", ap["rows"] == 6540 and sum(v["items"] for v in ap["tiers"].values()) == 6540, ap["rows"])
chk("35 audio tiers", ap["tiers"]["tier1_reader_and_primary_words"]["items"] == 940 and ap["tiers"]["tier2_words_and_primary_sentences"]["items"] == 3200 and ap["tiers"]["tier3_other_sentences"]["items"] == 2400, {k: v["items"] for k, v in ap["tiers"].items()})
chk("36 audio production qc", len(ap["qc_checklist"]) >= 6 and len(ap["rights_record_template"]) >= 6 and ap["bundled_audio_files"] == 0 and len(ap["batches"]) >= 6)

st = new_learning_state_v187("primary_high", 1, "core")
chk("37 state schema", st["schema"] == "cijie-learning-state-v187-1.0" and st["skill_mastery"] == {} and st["load_level"] == "standard")
# 同日 4 次答对：旧规则会判 4 级；v187 需要跨日期成功证据，同日最高 2 级
for _ in range(4):
    st = record_practice_v187(st, "course", True, "dictation", "2026-12-28")
rec = st["skill_mastery"]["course"]["spell"]
chk("38 same-day not level4", rec["level"] == 2 and rec["spaced_success"] == 1 and rec["success_dates"] == ["2026-12-28"], (rec["level"], rec["spaced_success"]))
st = record_practice_v187(st, "course", True, "dictation", "2026-12-29")
rec = st["skill_mastery"]["course"]["spell"]
chk("39 two-day max level3", rec["level"] == 3 and rec["spaced_success"] == 2 and len(rec["success_dates"]) == 2, rec["level"])
st = record_practice_v187(st, "course", True, "dictation", "2026-12-30")
rec = st["skill_mastery"]["course"]["spell"]
chk("39b three-day reaches level4", rec["level"] == 4 and rec["spaced_success"] == 3 and len(rec["success_dates"]) == 3, rec["level"])
# 跨 3 个不同日期才满足 4 级间隔要求
st2 = new_learning_state_v187("primary_high", 1, "core")
for d in ("2026-12-20", "2026-12-22", "2026-12-25", "2026-12-28"):
    st2 = record_practice_v187(st2, "time", True, "word_to_meaning", d)
rec2 = st2["skill_mastery"]["time"]["recognize"]
chk("40 three dates level4", rec2["level"] == 4 and rec2["spaced_success"] == 4 and rec2["distinct_days"] == 4 and rec2["best_streak"] == 4, (rec2["level"], rec2["spaced_success"]))
chk("41 next_due level4 = 14d", rec2["next_due"] == "2027-01-11", rec2["next_due"])
st3 = record_practice_v187(st2, "time", False, "word_to_meaning", "2026-12-28")
rec3 = st3["skill_mastery"]["time"]["recognize"]
chk("42 wrong answer due next day", rec3["next_due"] == "2026-12-29" and rec3["streak"] == 0 and rec3["success_dates"] == rec2["success_dates"], rec3["next_due"])
chk("43 due queue", len(build_skill_review_queue_v187(st3, "2026-12-29", limit=10)) == 1 and build_skill_review_queue_v187(st3, "2026-12-29")[0]["dim"] == "recognize", build_skill_review_queue_v187(st3, "2026-12-29"))
mp = build_mastery_profile_v187(st2, "2026-12-28")
prof = [r for r in mp["words"] if r["word"] == "time"][0]
chk("44 stable/mastered requires all four dims", mp["stable_words"] == 0 and mp["mastered_words"] == 0 and prof["levels"]["recognize"] == 4 and prof["weakest"] in ("listen", "spell", "use"), (mp["stable_words"], prof["weakest"]))
chk("45 mastery rule strings", "不同日期" in mp["rules"]["level_4_requirement"] and "四个维度" in mp["rules"]["word_mastered_requirement"])
ss = summarize_learning_state_v187(st2, "2026-12-28")
chk("46 summary v187", ss["schema"] == "cijie-learner-summary-v187-1.0" and ss["four_dimensional"]["stable_words"] == 0 and ss["load_level"] == "standard")
chk("47 parent summary next steps", len(build_parent_summary_v187(st2, "2026-12-28")["next_steps"]) == 3 and len(build_next_steps_v187(st2, "2026-12-28")) == 3)
chk("48 lead review works", len(build_skill_review_queue_v187(st3, "2027-01-11", limit=20)) == 1)

# load levels
for lv, opt_limit, budget in (("support", 2, 15), ("standard", 3, 15), ("challenge", 5, 20)):
    sl = set_load_level_v187(new_learning_state_v187("primary_high", 1, "core"), lv)
    pl = build_daily_plan_v187(sl, "2026-12-28")
    chk(f"49 load {lv} limits", pl["load_level"] == lv and pl["optional_limit"] == opt_limit and pl["time_budget_minutes"] == budget and len(pl["optional_tasks"]) <= opt_limit and pl["estimated_core_minutes"] <= pl["time_budget_minutes"], (pl["load_level"], pl["time_budget_minutes"], len(pl["optional_tasks"])))
    if lv == "challenge":
        chk("50 challenge extension story", any(t.get("type") == "extension_reading" for t in pl["optional_tasks"]) and pl["optional_tasks"][0]["type"] == "extension_reading" and "连续叙事锚定故事" in pl["optional_tasks"][0]["label"], pl["optional_tasks"][0].get("label"))
    else:
        chk(f"50 {lv} no extension", not any(t.get("type") == "extension_reading" for t in pl["optional_tasks"]))
pl = build_daily_plan_v187(st3, "2026-12-29")
rv = [t for t in pl["tasks"] if t["type"] == "review_due"][0]
chk("51 daily plan due dims attached", pl["skill_review_count"] == 1 and rv["skill_review"][0]["word"] == "time" and "四维到期" in rv["body"])
chk("52 plan v187 schema", pl["schema"] == "cijie-daily-plan-v187-1.0" and pl["plan_mode"] == "stage_time_budgeted_v187")
plans = {code: build_daily_plan_v187(new_learning_state_v187(code, 1, "core"), "2026-12-28") for code in core}
chk("53 all stages budget", all(plans[c]["estimated_core_minutes"] <= plans[c]["time_budget_minutes"] for c in core))
chk("54 all stage plans v187", all(plans[c]["schema"] == "cijie-daily-plan-v187-1.0" for c in core))

# writing 2.0
fb = evaluate_writing_v187("i like time. we go to school. she is happy.", ["time", "school", "happy"], "primary_high")
chk("55 writing schema", fb["schema"] == "cijie-writing-feedback-v187-1.0" and fb["rule_feedback_only"] is True and fb["not_a_grade"] is True)
chk("56 writing detectors", fb["lowercase_i_count"] == 1 and fb["missing_end_punctuation"] is False, (fb["lowercase_i_count"], fb["missing_end_punctuation"]))
chk("57 writing next steps/checklist", len(fb["next_steps"]) >= 1 and len(fb["revision_checklist"]) == 4 and len(fb["sentence_starters"]) == 3)
fb2 = evaluate_writing_v187("The dog ran and the dog jumped and the dog barked and the dog slept", ["dog"], "primary_high")
chk("58 writing repeated/missing end", fb2["repeated_words"] and fb2["repeated_words"][0]["word"] == "dog" and fb2["missing_end_punctuation"] is True, (fb2["repeated_words"], fb2["missing_end_punctuation"]))
chk("59 writing no score", not any(k in fb for k in ("score", "grade", "total_score")))

wc = build_weekly_check_v187("junior", "advanced", 1)
chk("60 weekly check anchor", wc["schema"] == "cijie-weekly-check-v187-1.0" and wc.get("anchor_story", {}).get("id") == "as187_junior_01" and len(wc["spelling"]) == 5, wc.get("anchor_story", {}).get("id"))
cm = build_course_map_v187(core, adv)
chk("61 course map", cm["schema"] == "cijie-course-map-v187-1.0" and cm["anchor_stories_unique"] == 12 and cm["anchor_story_assignments"] == 22 and cm["totals"]["total_weeks"] == 128)
chk("62 boundary v187", "12 篇" in pack["boundary"] and "6,540" in pack["boundary"] and "随包音频 0 个" in pack["boundary"] and "真实学生数据 0" in pack["boundary"])
chk("63 mastery model v187", pack["mastery_model"]["rule_based"] is True and pack["mastery_model"]["not_assessment"] is True and pack["mastery_model"]["rules"]["not_assessment"] is True)
chk("64 load policy in pack", set(pack["load_level_policy"]) == {"support", "standard", "challenge"})
chk("65 audio production in pack", pack["audio_production_plan"]["rows"] == 6540 and pack["audio_production_plan"]["bundled_audio_files"] == 0)

for marker in ["四维间隔掌握", "学习强度", "连续叙事锚定故事", "词境读本", "写作反馈 2.0", "不是自动评分", "10 分钟", "25 分钟", "cijie_learning_loop_v187_state_", "cijie_learning_loop_v186_state_", "cijie_learning_loop_v185_state", "IndexedDB", "loadLevelBox", "normalizeSkillRec", "dueSkillQueue", "spaced_success", "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "speechSynthesis", "window.print"]:
    chk(f"marker:{marker}", marker in html)
for forbidden in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分", "零风险", "自动评分系统"]:
    chk(f"no-claim:{forbidden}", forbidden not in html)
chk("66 no external script", not re.search(r"<script[^>]+src=", html) and not re.search(r"<link[^>]+href=\"http", html))
chk("67 no external http", "http://" not in html and "https://" not in html)
chk("68 html size sane", 1_000_000 < html_path.stat().st_size < 12_000_000, html_path.stat().st_size)
m = list(re.finditer(r"<script>(.*?)</script>", html, re.S))
js = m[-1].group(1) if m else ""
chk("69 js extracted", len(js) > 20_000, len(js))
if js:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(js)
        tmp = f.name
    r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
    chk("70 js syntax", r.returncode == 0, (r.stderr or "")[:300])
chk("71 js v187 mastery", all(k in js for k in ("normalizeSkillRec", "skillLevelOf", "nextDueDays", "success_dates", "spaced_success", "dueSkillQueue", "masteryProfile")))
chk("72 js load levels", all(k in js for k in ("LOAD_LEVELS", "renderLoadLevel", "load_level", "extension_reading")))
chk("73 js anchor story", "anchor_story" in js and "连续叙事锚定故事" in js and "故事问题" in js)
chk("74 js writing 2.0", all(k in js for k in ("missingEnd", "lowerI", "repeated", "修订清单", "nextDueDays")))
chk("75 js storage hardening", all(k in js for k in ("indexedDB", "idbPut", "idbGet", "hydrateStateFromIdb", "beforeunload", "visibilitychange")))
chk("76 js v187 state key", "cijie_learning_loop_v187_state_" in js and "cijie_learning_loop_v186_state_" in js and "cijie_learning_loop_v185_state" in js)
chk("77 js no auto score claim", "自动评分系统" not in js and "规则反馈（不是评分）" in js)

failed = [c for c in checks if not c["ok"]]
out = {
    "kind": "learning_app_audit_v187", "version": cijie.__version__,
    "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed),
    "all_passed": not failed, "issues": [c["name"] for c in failed], "checks": checks,
    "html_sha256": build["html_sha256"], "html_bytes": build["html_bytes"],
    "synthetic": True, "human_review": False,
}
(ROOT / "reports" / "v1.18" / "learning_app_audit_v187.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"total={out['total']} passed={out['passed']} failed={out['failed']}")
for c in failed:
    print("FAIL", c["name"], c["detail"][:200])
raise SystemExit(1 if failed else 0)