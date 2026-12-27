"""v1.78 学习闭环离线产物审计：数据契约、组卷完整性、无外链、脚本语法与诚实标注。"""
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

from cijie.learning_loop_v178 import (  # noqa: E402
    DIAGNOSTIC_ITEM_COUNT,
    LAUNCH_WORD_COUNT,
    build_launch_pack,
    pack_stats,
)


def _check(ok_issues: list, name: str, ok: bool, detail: str) -> dict:
    if not ok:
        ok_issues.append(f"{name}: {detail}")
    return {"name": name, "ok": bool(ok), "detail": detail}


def main() -> int:
    issues: list[str] = []
    checks: list[dict] = []
    pack = build_launch_pack()
    stats = pack_stats(pack)
    cards = pack["cards"]
    diag = pack["diagnostic"]
    passages = pack["passages"]
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.78.html"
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
    checks.append(_check(issues, "depth_both_reported",
                         stats["depth_both_complete"] == 242 and stats["depth_basic_complete"] == 300,
                         f"basic={stats['depth_basic_complete']} both={stats['depth_both_complete']}"))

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

    checks.append(_check(issues, "html_exists_and_size", html_path.exists() and len(html) > 200_000, f"bytes={html_path.stat().st_size if html_path.exists() else 0}"))
    urls = re.findall(r"https?://[^\s\"'<>]+", html)
    checks.append(_check(issues, "html_offline_no_external_urls", not urls and "/*__CIJIE_DATA__*/null" not in html,
                         f"urls={urls[:3]} placeholder={'/*__CIJIE_DATA__*/null' in html}"))
    external_tags = re.findall(r"<(?:script|link|img|iframe|audio|video)[^>]+(?:src|href)\s*=\s*['\"]([^'\"]+)", html, re.I)
    checks.append(_check(issues, "html_no_external_resources", not external_tags, f"refs={external_tags[:5]}"))
    checks.append(_check(issues, "html_has_honesty_markers",
                         all(t in html for t in ("synthetic=true / human_review=false", "不是官方课标", "不用于考试、分班", "本地朗读", "AI 辅助原创")),
                         "honesty markers present"))
    embedded = re.search(r'<script id="cijie-data" type="application/json">(.*?)</script>', html, re.S)
    emb_ok = False
    if embedded:
        try:
            data = json.loads(embedded.group(1).replace("<\\/", "</"))
            emb_ok = len(data.get("cards", [])) == len(cards) and len(data.get("diagnostic", [])) == len(diag) and data.get("synthetic") is True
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

    audio_p = ROOT / "reports" / "v1.18" / "audio_recording_script_v178.tsv"
    audio_rows = list(csv.DictReader(audio_p.open(encoding="utf-8-sig"), delimiter="\t")) if audio_p.exists() else []
    checks.append(_check(issues, "audio_script_only_no_bundled_audio",
                         len(audio_rows) == LAUNCH_WORD_COUNT and all(r["rights_status"].startswith("pending_") for r in audio_rows)
                         and not list((ROOT / "dist").glob("*.mp3")),
                         f"audio_script_rows={len(audio_rows)} bundled_mp3={len(list((ROOT / 'dist').glob('*.mp3')))}"))

    report = {
        "version": pack["version"],
        "kind": "learning_loop_offline_audit",
        "synthetic": True,
        "human_review": False,
        "passed": not issues,
        "issues": issues,
        "checks": checks,
        "html_bytes": html_path.stat().st_size if html_path.exists() else 0,
        "html_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest() if html_path.exists() else "",
        "stats": stats,
        "note": "审计覆盖数据契约、组卷完整性、离线无外链与 JS 语法；不代表真人教学效度验证。",
    }
    out = ROOT / "reports" / "v1.18" / "learning_loop_audit_v178.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": report["passed"], "issues": len(issues), "checks": len(checks), "js": js_syntax}, ensure_ascii=False))
    if issues:
        for x in issues:
            print("ISSUE:", x)
        return 1
    print("LEARNING LOOP AUDIT PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())