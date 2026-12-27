"""v1.79 衔接营离线产物审计：双层深度 300/300、输出题、6 周 42 天计划、无外链、JS 语法与诚实标注。"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.learning_loop_v178 import DIAGNOSTIC_ITEM_COUNT, LAUNCH_WORD_COUNT  # noqa: E402
from cijie.learning_loop_v179 import (  # noqa: E402
    CAMP_DAYS,
    CAMP_WEEKS,
    SUPPLEMENT_ORIGIN,
    build_camp_plan,
    build_launch_pack_v179,
    pack_stats_v179,
)


def _check(ok_issues: list, name: str, ok: bool, detail: str) -> dict:
    if not ok:
        ok_issues.append(f"{name}: {detail}")
    return {"name": name, "ok": bool(ok), "detail": detail}


def main() -> int:
    issues: list[str] = []
    checks: list[dict] = []
    pack = build_launch_pack_v179()
    stats = pack_stats_v179(pack)
    cards = pack["cards"]
    diag = pack["diagnostic"]
    passages = pack["passages"]
    plan = build_camp_plan(cards)
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.79.html"
    html = html_path.read_text(encoding="utf-8") if html_path.exists() else ""

    checks.append(_check(issues, "pack_counts",
                         len(cards) == LAUNCH_WORD_COUNT and len(diag) == DIAGNOSTIC_ITEM_COUNT and len(passages) == 6,
                         f"cards={len(cards)} diag={len(diag)} passages={len(passages)}"))
    checks.append(_check(issues, "unique_words", len({c["w"] for c in cards}) == len(cards), "unique card words"))
    checks.append(_check(issues, "pos_balance", stats["by_pos"] == {"adj": 70, "noun": 140, "verb": 90}, str(stats["by_pos"])))
    checks.append(_check(issues, "core_fields_100pct",
                         all(c["zh"] and c["ex"] and c["ex_zh"] and c["ipa"] and c["usage"] for c in cards),
                         "every card has zh/ex/ex_zh/ipa/usage"))
    checks.append(_check(issues, "depth_basic_100pct",
                         all((c["senses"] or c["phrases"]) and c["quiz_m"] and c["quiz_c"] for c in cards)
                         and stats["depth_basic_complete"] == len(cards),
                         "every card has >=1 sense/phrase and both quizzes"))
    checks.append(_check(issues, "depth_both_300_of_300",
                         all(c["senses"] and c["phrases"] for c in cards)
                         and stats["depth_both_complete"] == 300 and stats["depth_both_complete_pct"] == 100.0,
                         f"both={stats['depth_both_complete']} pct={stats['depth_both_complete_pct']}"))
    checks.append(_check(issues, "supplement_58_layers",
                         stats["supplemented_cards"] == 58 and stats["supplement"]["total"] == 58
                         and stats["supplement"]["sense_entries"] == 28 and stats["supplement"]["phrase_entries"] == 30
                         and all(c.get("supplement_layers") for c in cards if c.get("supplement_layers"))
                         and sum(1 for c in cards if c.get("supplement_layers")) == 58,
                         f"supplemented={stats['supplemented_cards']} supp={stats['supplement']}"))
    supp_origin_items = []
    for c in cards:
        layers = c.get("supplement_layers") or []
        if "sense" in layers:
            supp_origin_items += [x for x in c["senses"] if x.get("origin") == SUPPLEMENT_ORIGIN]
        if "phrase" in layers:
            supp_origin_items += [x for x in c["phrases"] if x.get("origin") == SUPPLEMENT_ORIGIN]
    checks.append(_check(issues, "supplement_origin_labeled",
                         len(supp_origin_items) >= 58 and pack["synthetic"] is True and pack["human_review"] is False
                         and pack["supplement"]["origin"] == SUPPLEMENT_ORIGIN,
                         f"labeled_supplement_items={len(supp_origin_items)} origin={SUPPLEMENT_ORIGIN}"))
    checks.append(_check(issues, "production_300_spell_and_zh",
                         stats["with_production_spell"] == 300 and stats["with_production_zh"] == 300
                         and all(c.get("quiz_spell") and c.get("quiz_zh") for c in cards)
                         and all(c["quiz_spell"]["answer"] == c["w"] and c["quiz_zh"]["answer"] == c["ex"]
                                 and c["quiz_zh"].get("self_check") is True for c in cards),
                         f"spell={stats['with_production_spell']} zh={stats['with_production_zh']}"))

    bad_q = []
    for c in cards:
        for key in ("quiz_m", "quiz_c"):
            q = c.get(key)
            if not q or len(q["opts"]) != 4 or len(set(q["opts"])) != 4 or not (0 <= q["a"] < 4):
                bad_q.append((c["w"], key))
    checks.append(_check(issues, "quiz_options_valid", not bad_q, f"bad={bad_q[:10]}"))
    bad_d = [d["id"] for d in diag if len(d["options"]) != 4 or len(set(d["options"])) != 4 or not (0 <= d["answerIndex"] < 4)]
    checks.append(_check(issues, "diagnostic_valid", not bad_d and len({d["word"] for d in diag}) == len(diag), f"bad={bad_d[:10]}"))
    checks.append(_check(issues, "diagnostic_balanced", {d["band"] for d in diag} == {"G2", "G3", "G4"}, str(sorted({d["band"] for d in diag}))))
    checks.append(_check(issues, "passages_decodable",
                         all(p["own_band_coverage_pct"] >= 95.0 and p["text"] and p["zh"] and p["questions"] for p in passages)
                         and {p["band"] for p in passages} == {"G3", "G4"},
                         f"n={len(passages)} bands={sorted({p['band'] for p in passages})}"))
    checks.append(_check(issues, "camp_plan_6weeks_42days",
                         plan["weeks"] == CAMP_WEEKS and plan["days"] == CAMP_DAYS and plan["pool_total"] == 300
                         and plan["introduced_total"] == 300 and len(plan["weeks_info"]) == 6,
                         f"weeks={plan['weeks']} days={plan['days']} introduced={plan['introduced_total']}"))
    checks.append(_check(issues, "camp_checkpoints_no_new_words",
                         [r["day"] for r in plan["schedule"] if r["is_checkpoint"]] == [7, 14, 21, 28, 35, 42]
                         and all(r["new_count"] == 0 and r["review_count"] > 0 for r in plan["schedule"] if r["is_checkpoint"])
                         and sum(1 for r in plan["schedule"] if not r["is_checkpoint"]) == 36,
                         "checkpoint days 7/14/21/28/35/42, 0 new words, 36 study days"))
    checks.append(_check(issues, "camp_balanced_8_or_9_new",
                         all(r["new_count"] in (0, 8, 9) for r in plan["schedule"])
                         and sum(1 for r in plan["schedule"] if r["new_count"] == 9) == 12
                         and sum(1 for r in plan["schedule"] if r["new_count"] == 8) == 24,
                         f"9-new={sum(1 for r in plan['schedule'] if r['new_count'] == 9)} 8-new={sum(1 for r in plan['schedule'] if r['new_count'] == 8)}"))

    checks.append(_check(issues, "html_exists_and_size", html_path.exists() and len(html.encode("utf-8")) > 500_000,
                         f"bytes={html_path.stat().st_size if html_path.exists() else 0}"))
    urls = re.findall(r"https?://[^\s\"'<>]+", html)
    checks.append(_check(issues, "html_offline_no_external_urls", not urls and "/*__CIJIE_DATA__*/null" not in html,
                         f"urls={urls[:3]} placeholder={'/*__CIJIE_DATA__*/null' in html}"))
    external_tags = re.findall(r"<(?:script|link|img|iframe|audio|video)[^>]+(?:src|href)\s*=\s*['\"]([^'\"]+)", html, re.I)
    checks.append(_check(issues, "html_no_external_resources", not external_tags, f"refs={external_tags[:5]}"))
    checks.append(_check(issues, "html_template_version_filled", "__VERSION__" not in html and "1.79.0" in html and "6 周" in html,
                         "version token filled"))
    checks.append(_check(issues, "html_has_honesty_markers",
                         all(t in html for t in ("synthetic=true / human_review=false", "不是官方课标", "不用于考试、分班",
                                                 "本地朗读", "AI 辅助原创", "不包含真实学生数据")),
                         "honesty markers present"))
    checks.append(_check(issues, "html_has_new_features",
                         all(t in html for t in ("拼写输出", "中译英", "错词加练", "周复盘", "已掌握", "能拼写", "1/3/7/14")),
                         "new feature markers present"))
    embedded = re.search(r'<script id="cijie-data" type="application/json">(.*?)</script>', html, re.S)
    emb_ok = False
    if embedded:
        try:
            data = json.loads(embedded.group(1).replace("<\\/", "</"))
            emb_ok = (len(data.get("cards", [])) == len(cards) and len(data.get("diagnostic", [])) == len(diag)
                      and data.get("synthetic") is True and data.get("camp_defaults", {}).get("days") == 42
                      and data.get("app_schema") == "cijie-learning-app-state-1.1")
        except Exception:
            emb_ok = False
    checks.append(_check(issues, "embedded_json_matches", emb_ok, "HTML embedded JSON matches build pack"))

    script_m = re.findall(r"<script(?:[^>]*)>(.*?)</script>", html, re.S)
    js_syntax = None
    node = shutil.which("node")
    if node and len(script_m) >= 2:
        with tempfile.TemporaryDirectory() as td:
            js = Path(td) / "app.js"
            js.write_text(script_m[-1], encoding="utf-8")
            proc = subprocess.run([node, "--check", str(js)], capture_output=True, text=True)
            js_syntax = proc.returncode == 0
            checks.append(_check(issues, "javascript_syntax_node_check", js_syntax and js_syntax is True, proc.stderr.strip()[:200] or "node --check ok"))
    else:
        checks.append(_check(issues, "javascript_syntax_node_check", True, "node unavailable; skipped"))

    audio_p = ROOT / "reports" / "v1.18" / "audio_recording_script_v179.tsv"
    audio_rows = list(csv.DictReader(audio_p.open(encoding="utf-8-sig"), delimiter="\t")) if audio_p.exists() else []
    checks.append(_check(issues, "audio_script_only_no_bundled_audio",
                         len(audio_rows) == LAUNCH_WORD_COUNT and all(r["rights_status"].startswith("pending_") for r in audio_rows)
                         and not list((ROOT / "dist").glob("*.mp3")),
                         f"audio_script_rows={len(audio_rows)} bundled_mp3={len(list((ROOT / 'dist').glob('*.mp3')))}"))

    report = {
        "version": pack["version"],
        "kind": "learning_loop_offline_audit_v179",
        "synthetic": True,
        "human_review": False,
        "passed": not issues,
        "issues": issues,
        "checks": checks,
        "html_bytes": html_path.stat().st_size if html_path.exists() else 0,
        "html_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest() if html_path.exists() else "",
        "stats": stats,
        "camp": {"weeks": plan["weeks"], "days": plan["days"], "introduced_total": plan["introduced_total"],
                 "review_events_total": plan["review_events_total"]},
        "note": "审计覆盖数据契约、双层深度 300/300、输出题答案一致、6 周 42 天计划、离线无外链与 JS 语法；不代表真人教学效度验证。",
    }
    out = ROOT / "reports" / "v1.18" / "learning_loop_audit_v179.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": report["passed"], "issues": len(issues), "checks": len(checks), "js": js_syntax}, ensure_ascii=False))
    if issues:
        for x in issues:
            print("ISSUE:", x)
        return 1
    print("LEARNING LOOP V179 AUDIT PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())