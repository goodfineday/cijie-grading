# -*- coding: utf-8 -*-
"""v1.81 旗舰课程离线产物审计：多档案、听写、周输出任务、报告、备份、内容去重、无外链与 JS 语法。"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v178 import DIAGNOSTIC_ITEM_COUNT, LAUNCH_WORD_COUNT  # noqa: E402
from cijie.learning_loop_v179 import CAMP_DAYS, CAMP_WEEKS, build_camp_plan  # noqa: E402
from cijie.learning_loop_v181 import (  # noqa: E402
    APP_STATE_SCHEMA,
    BACKUP_SCHEMA,
    REPORT_SCHEMA,
    build_backup_envelope,
    build_graduation_report,
    build_launch_pack_v181,
    build_learning_report,
    build_parent_report,
    build_teacher_report,
    pack_stats_v181,
    render_graduation_report_markdown,
    render_learning_report_markdown,
    render_parent_report_markdown,
    render_teacher_report_markdown,
    summarize_state,
    validate_backup_envelope,
    weekly_output_tasks,
)


def main() -> int:
    issues, checks = [], []

    def check(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append(f"{name}: {detail}")

    pack = build_launch_pack_v181()
    stats = pack_stats_v181(pack)
    cards = pack["cards"]
    plan = build_camp_plan(cards)
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.81.html"
    html = html_path.read_text(encoding="utf-8") if html_path.exists() else ""

    check("pack_counts", len(cards) == LAUNCH_WORD_COUNT and len(pack["diagnostic"]) == DIAGNOSTIC_ITEM_COUNT and len(pack["passages"]) == 6,
          f"cards={len(cards)} diag={len(pack['diagnostic'])} passages={len(pack['passages'])}")
    check("pack_version_schema", pack["version"] == "1.81.0" and pack["app_schema"] == APP_STATE_SCHEMA == "cijie-learning-app-state-1.3"
          and pack["backup_schema"] == BACKUP_SCHEMA and pack["report_schema"] == REPORT_SCHEMA,
          f"version={pack['version']} schema={pack['app_schema']}")
    check("depth_300", stats.get("depth_both_complete") == 300 and stats.get("with_production_spell") == 300 and stats.get("with_production_zh") == 300,
          f"depth={stats.get('depth_both_complete')} prod={stats.get('with_production_spell')}/{stats.get('with_production_zh')}")
    check("camp_plan", plan["days"] == CAMP_DAYS == 42 and plan["weeks"] == CAMP_WEEKS == 6 and plan["introduced_total"] == 300
          and plan["review_events_total"] == 1088, f"days={plan['days']} introduced={plan['introduced_total']} reviews={plan['review_events_total']}")

    # 跨词重复例句 / 重复中文译文均应为 0
    by_ex, by_zh = defaultdict(set), defaultdict(set)
    for c in cards:
        rows = [(c["ex"], c["ex_zh"])] + [(s["ex"], s["ex_zh"]) for s in c["senses"]] + [(p["ex"], p["ex_zh"]) for p in c["phrases"]] + [(u["ex"], u["ex_zh"]) for u in c["usage"]]
        for ex, zh in rows:
            by_ex[ex.strip().lower()].add(c["w"]); by_zh[zh.strip()].add(c["w"])
    dup_ex = sum(1 for v in by_ex.values() if len(v) > 1)
    dup_zh = sum(1 for v in by_zh.values() if len(v) > 1)
    check("cross_word_duplicates_zero", dup_ex == 0 and dup_zh == 0, f"dup_ex={dup_ex} dup_zh={dup_zh}")

    # 周输出任务与报告 / 备份引擎冒烟
    tasks = weekly_output_tasks()
    check("weekly_tasks_6", len(tasks) == 6 and [t["week"] for t in tasks] == [1, 2, 3, 4, 5, 6]
          and all(t.get("prompt") and t.get("title") and t.get("output_type") and t.get("checklist") and t.get("parent_prompt") and t.get("teacher_note") for t in tasks),
          f"tasks={len(tasks)}")
    empty_state = {"schema": APP_STATE_SCHEMA, "version": cijie.__version__, "cards": {}, "passedDays": {}, "history": [], "reading": {}, "dictation": {"attempts": 0, "correct": 0}}
    summ = summarize_state(empty_state)
    parent = build_parent_report(empty_state, student_name="测试同学")
    teacher = build_teacher_report(empty_state, student_name="测试同学")
    grad = build_graduation_report(empty_state, student_name="测试同学")
    full = build_learning_report(empty_state, student_name="测试同学")
    mds = [render_parent_report_markdown(parent), render_teacher_report_markdown(teacher), render_graduation_report_markdown(grad), render_learning_report_markdown(full)]
    check("reports_engine", summ["days_total"] == 42 and parent["week"] == 1 and parent["week_output_task"]["week"] == 1
          and all(x.get("synthetic") is True and x.get("human_review") is False and x.get("real_student_data") is False for x in (parent, teacher, grad))
          and all(len(m) > 200 for m in mds) and "synthetic=true / human_review=false" in mds[3],
          f"days_total={summ['days_total']} md_lens={[len(m) for m in mds]}")
    env = build_backup_envelope([{"id": "p1", "name": "测试档案", "created": "2026-01-01T00:00:00Z", "updated": "2026-01-01T00:00:00Z", "state": empty_state}], active_id="p1")
    norm_env = validate_backup_envelope(env)
    check("backup_envelope_roundtrip", bool(norm_env) and norm_env.get("schema") == BACKUP_SCHEMA and len(norm_env.get("profiles", [])) == 1,
          f"normalized={bool(norm_env)}")

    # 离线 HTML 检查
    low = html.lower()
    ext_scripts = re.findall(r'<script[^>]+src=', low)
    ext_links = re.findall(r'<link[^>]+href=["\']https?://', low)
    ext_urls = re.findall(r'https?://', low)
    forbidden = [t for t in ("同步教材", "配套教材", "保证提分", "完全零法律风险", "已完全确权") if t in html]
    needed = ["PROFILES_KEY", "cijie_learning_loop_v181_profiles", "view-dictation", "startDictation", "家长一页纸", "教师观察摘要", "导出学习报告 Markdown", "周输出任务", "cijie-learning-app-state-1.3", "cijie-learning-app-backup-1.0"]
    miss = [x for x in needed if x not in html]
    check("app_offline_clean", bool(html) and not ext_scripts and not ext_links and not ext_urls, f"scripts={len(ext_scripts)} links={len(ext_links)} urls={len(ext_urls)}")
    check("app_no_forbidden_claims", not forbidden, f"forbidden={forbidden}")
    check("app_v181_features", not miss, "missing: " + ",".join(miss) if miss else "ok")
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac", ".flac")]
    check("no_bundled_audio", not audio_files, f"audio_files={audio_files[:5]}")

    node = shutil.which("node")
    js_syntax = "node unavailable; skipped"
    if node and html:
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)
        js_code = scripts[-1] if scripts else ""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "app_check.js"
            p.write_text(js_code, encoding="utf-8")
            proc = subprocess.run([node, "--check", str(p)], capture_output=True, text=True, encoding="utf-8")
        js_syntax = "ok" if proc.returncode == 0 else (proc.stderr.strip()[:200] or "failed")
    check("javascript_syntax_node_check", "skipped" in js_syntax or js_syntax == "ok", js_syntax)

    report = {
        "version": cijie.__version__, "kind": "learning_loop_offline_audit_v181", "synthetic": True, "human_review": False,
        "passed": not issues, "issues": issues, "checks": checks,
        "html_bytes": html_path.stat().st_size if html_path.exists() else 0,
        "html_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest() if html_path.exists() else "",
        "cross_word_duplicate_examples": dup_ex, "cross_word_duplicate_zh": dup_zh,
        "stats": stats, "camp": {"weeks": plan["weeks"], "days": plan["days"], "introduced_total": plan["introduced_total"], "review_events_total": plan["review_events_total"]},
        "note": "审计覆盖数据契约、300 词内容去重、6 周计划、周输出任务、报告/备份引擎、离线无外链与 JS 语法；不代表真人教学效度验证。",
    }
    out = ROOT / "reports" / "v1.18" / "learning_loop_audit_v181.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": report["passed"], "checks": len(checks), "issues": issues, "js": js_syntax, "html_bytes": report["html_bytes"]}, ensure_ascii=False))
    print("LEARNING LOOP V181 AUDIT " + ("PASSED" if report["passed"] else "FAILED"))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
