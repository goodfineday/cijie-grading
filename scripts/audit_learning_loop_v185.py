# -*- coding: utf-8 -*-
"""审计 v1.85 离线学习应用：数据、离线干净、语法、功能标记与边界。"""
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
from cijie.learning_loop_v185 import (  # noqa: E402
    build_course_map_v185, build_daily_plan_v185, build_learning_pack_v185,
    build_stage_course_pack_v185, new_learning_state_v185, precheck_course_semantics_v185,
    record_practice_v185, record_self_assessment_v185, score_placement_v185,
)

checks: list[dict] = []


def chk(name: str, ok: bool, detail: object = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


html_path = ROOT / "dist" / "cijie-learning-loop-v1.85.html"
html = html_path.read_text(encoding="utf-8")
build = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v185.json").read_text(encoding="utf-8"))
pack = build_learning_pack_v185()

chk("01 version", cijie.__version__ == "1.85.0" and build["version"] == "1.85.0", cijie.__version__)
chk("02 html exists", html_path.is_file() and html_path.stat().st_size > 1_000_000, html_path.stat().st_size if html_path.is_file() else 0)
chk("03 html sha matches", hashlib.sha256(html_path.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
chk("04 placeholder replaced", "/*__CIJIE_DATA__*/null" not in html and 'id="cijie-data"' in html)
chk("05 schema", pack["schema"] == "cijie-learning-pack-v185-1.0" and pack["app_schema"] == "cijie-learning-app-v185-1.0", (pack["schema"], pack["app_schema"]))
chk("06 six stages", len(pack["stage_course_packs"]) == 6 and len(pack["stage_advanced_packs"]) == 6)
chk("07 core 1800", build["core_words_total"] == 1800, build["core_words_total"])
chk("08 advanced 1400", build["advanced_words_total"] == 1400, build["advanced_words_total"])
chk("09 total 3200", build["total_course_words"] == 3200, build["total_course_words"])
chk("10 weeks 72+56", build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56 and build["total_weeks"] == 128)
chk("11 advanced word counts", build["stage_advanced_word_counts"] == {"primary_low": 100, "primary_mid": 100, "primary_high": 300, "bridge": 300, "junior": 300, "senior": 300}, build["stage_advanced_word_counts"])
core_weeks = [w for c in pack["stage_course_packs"].values() for w in c["weeks"]]
adv_weeks = [w for c in pack["stage_advanced_packs"].values() for w in c["weeks"]]
chk("12 core week shape", len(core_weeks) == 72 and all(len(w["target_words"]) == 25 and len(w["daily_words"]) == 5 and len(w["sentence_practice"]) == 5 for w in core_weeks))
chk("13 adv week shape", len(adv_weeks) == 56 and all(len(w["target_words"]) == 25 for w in adv_weeks) and sum(len(w["sentence_practice"]) for w in adv_weeks) > 0)
chk("14 adv revisit mode", all(w.get("reading_mode") == "revisit_core_passage" for w in adv_weeks), sum(1 for w in adv_weeks if w.get("reading_mode") == "revisit_core_passage"))
chk("15 reading questions", all(len(w["passage"].get("questions") or []) >= 2 for w in core_weeks + adv_weeks), sum(1 for w in core_weeks + adv_weeks if len(w["passage"].get("questions") or []) >= 2))
chk("16 placement 42", pack["placement"]["item_count"] == 42 and len(pack["placement"]["items"]) == 42)
pres = score_placement_v185({})
chk("17 placement confidence", pres.get("confidence_level") in ("borderline", "low", "medium", "high") and pres.get("teacher_override_allowed") is True, pres.get("confidence_level"))
chk("18 g7 depth", build["senior_core_stats"] == {"words": 300, "bands": ["G7"], "with_senses": 15, "with_phrases": 225, "with_usage": 300, "with_depth": 300, "weeks": 12, "weeks_with_passage": 12, "weeks_with_phonics": 12, "weeks_with_language_focus": 12, "weeks_with_output_task": 12, "target_words_total": 300}, build["senior_core_stats"])
chk("19 supplement 210", build["depth_supplement_rows"] == 210, build["depth_supplement_rows"])

st = new_learning_state_v185("senior", "core")
plan = build_daily_plan_v185(st, "2026-12-28")
kinds = [t.get("type") for t in plan.get("tasks", [])]
chk("20 daily plan 11", len(kinds) == 11 and kinds == ["review_due", "weak_words", "warmup", "new_words", "dictation", "reading", "language_focus", "output", "reading_questions", "sentence_cloze", "speaking_shadow"], kinds)
st = record_practice_v185(st, "consequently", True, "dictation", "2026-12-28", "easy")
chk("21 easy rating", st["cards"]["consequently"]["due"] == "2027-01-04", st["cards"]["consequently"]["due"])
st2 = record_practice_v185(new_learning_state_v185("senior"), "consequently", True, "translation", "2026-12-28", "hard")
chk("22 hard rating", st2["cards"]["consequently"]["due"] == "2026-12-31", st2["cards"]["consequently"]["due"])
chk("23 state fields", all(k in st for k in ("track", "writing", "reading_answers", "speaking", "mistake_stats", "ratings")))
st3 = record_self_assessment_v185(new_learning_state_v185("senior"), "speaking", 3)
st3 = record_self_assessment_v185(st3, "writing", 2)
st3 = record_self_assessment_v185(st3, "reading", 2)
chk("24 self assessment", st3["speaking"]["sessions"] == 1 and st3["writing"]["checks_done"] == 1 and st3["reading_answers"].get("last_score") == 2)

cm = build_course_map_v185()
chk("25 course map", cm["totals"] == {"stage_count": 6, "core_words": 1800, "advanced_words": 1400, "course_covered_words": 3200, "stage_lexicon_words": 15753, "core_weeks": 72, "advanced_weeks": 56, "total_weeks": 128}, cm["totals"])
chk("26 maps match totals", all(s["course_covered_words"] == s["core_words"] + s["advanced_words"] for s in cm["stages"]))
chk("27 readability summary", build["readability_summary"]["passages"] == 128 and build["readability_summary"]["low_target_coverage_rows"] == 126, build["readability_summary"])
chk("28 readability disclosed", "目标词覆盖" in html and "低" in html)
chk("29 audio 6400 zero files", build["audio_manifest_rows"] == 6400 and build["bundled_audio_files"] == 0)
pc = precheck_course_semantics_v185()
chk("30 semantic precheck", pc["cards"] == 3200 and pc["flagged_cards"] == 0, {"cards": pc["cards"], "flagged": pc["flagged_cards"]})
chk("31 ai panel", build["ai_panel_summary"]["cards"] == 3200 and build["ai_panel_summary"]["action_counts"] == {"accept_ai_simulated": 3167, "revise_hint": 33} and build["ai_panel_summary"]["workbench_rows"] == 375, build["ai_panel_summary"])
chk("32 ai panel boundary", build["ai_panel_summary"]["human_review"] is False and build["ai_panel_summary"]["synthetic"] is True)

for marker in ["核心课程包", "进阶课程包", "阅读问答", "句内填空", "写作工作台", "跟读自评", "错因诊断", "导入学习记录", "新建档案", "打印学习单", "学习档案", "看中文写英文", "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "回看核心阅读", "cijie_learning_loop_v185_state_", "cijie_learning_loop_v184_state", "MediaRecorder", "speechSynthesis", "window.print"]:
    chk(f"marker:{marker}", marker in html)
for forbidden in ["配套教材", "同步教材", "官方课标认证", "确保提分", "保证提分", "零风险"]:
    chk(f"no-claim:{forbidden}", forbidden not in html)

chk("33 no external script", not re.search(r"<script[^>]+src=", html) and not re.search(r"<link[^>]+href=\"http", html))
chk("34 no external http in template", "http://" not in html and "https://" not in html)
chk("35 feature list", set(build["product_features"]) >= {"core_plus_advanced_tracks", "course_map", "reading_questions", "sentence_cloze", "translation_mode", "writing_workspace", "speaking_shadow_self_assessment", "mistake_diagnosis", "review_ratings", "backup_import_restore", "multi_profile", "print_sheet", "teacher_class_report"}, build["product_features"])
chk("36 boundary in html", "真实学生数据 0" in html and "真人教师评分 0" in html and "随包音频 0" in html)
chk("37 html size sane", 1_000_000 < html_path.stat().st_size < 12_000_000, html_path.stat().st_size)
# JS syntax check: extract last <script> block
m = list(re.finditer(r"<script>(.*?)</script>", html, re.S))
js = m[-1].group(1) if m else ""
chk("38 js extracted", len(js) > 20_000, len(js))
if js:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(js)
        tmp = f.name
    r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
    chk("39 js syntax", r.returncode == 0, (r.stderr or "")[:300])

failed = [c for c in checks if not c["ok"]]
out = {
    "kind": "learning_app_audit_v185", "version": cijie.__version__,
    "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed),
    "all_passed": not failed, "issues": [c["name"] for c in failed], "checks": checks,
    "html_sha256": build["html_sha256"], "html_bytes": build["html_bytes"],
    "synthetic": True, "human_review": False,
}
(ROOT / "reports" / "v1.18" / "learning_app_audit_v185.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"total={out['total']} passed={out['passed']} failed={out['failed']}")
for c in failed:
    print("FAIL", c["name"], c["detail"][:200])
raise SystemExit(1 if failed else 0)