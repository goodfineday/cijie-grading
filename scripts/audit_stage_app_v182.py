# -*- coding: utf-8 -*-
"""v1.82 学段与听说训练离线应用审计：数据契约、离线干净、禁用宣称、HTML 哈希与 JavaScript 语法。"""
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
REPORTS = ROOT / "reports" / "v1.18"
DIST = ROOT / "dist"


def main() -> int:
    pack = json.loads((REPORTS / "stage_pack_v182.json").read_text(encoding="utf-8"))
    build = json.loads((REPORTS / "stage_app_build_v182.json").read_text(encoding="utf-8"))
    html_path = DIST / "cijie-stage-paths-v1.82.html"
    html = html_path.read_text(encoding="utf-8")
    issues = []
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    add("pack_version", pack.get("version") == "1.82.0" and pack.get("schema") == "cijie-stage-pack-1.0",
        f"version={pack.get('version')} schema={pack.get('schema')}")
    paths = pack.get("stage_paths", [])
    add("stage_count_6", len(paths) == 6 and [p.get("code") for p in paths] ==
        ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"], f"n={len(paths)}")
    add("stage_lexicon_sum_15753", sum(int(p.get("lexicon_words") or 0) for p in paths) == 15753,
        str(sum(int(p.get("lexicon_words") or 0) for p in paths)))
    add("stage_bands_non_overlapping", sorted(b for p in paths for b in p.get("grade_bands", [])) ==
        ["G1", "G2", "G3", "G4", "G5", "G6", "G7"], "bands cover G1-G7 once")
    add("stage_plans_12_weeks", all(len(pl.get("weeks_detail", [])) == 12 and pl.get("weeks") == 12
                                     for pl in pack.get("stage_plans", {}).values()) and len(pack.get("stage_plans", {})) == 6,
        "6 plans x 12 weeks")
    lab = pack.get("listening_lab", {})
    items = lab.get("items", [])
    add("listening_items_300", lab.get("item_count") == 300 and len(items) == 300,
        f"items={len(items)}")
    ok_items = 0
    for it in items:
        lw, ls, d = it.get("listen_word", {}), it.get("listen_sentence", {}), it.get("dictation", {})
        if (len(lw.get("options", [])) == 4 and lw.get("options", [None] * 4)[lw.get("answer", -1)] == it.get("word")
                and len(set(lw.get("options", []))) == 4
                and len(ls.get("options", [])) == 4 and ls.get("options", [None] * 4)[ls.get("answer", -1)] == it.get("sentence_zh")
                and len(set(ls.get("options", []))) == 4
                and d.get("answer") == it.get("word") and d.get("letter_count") == len(it.get("word", ""))):
            ok_items += 1
    add("listening_items_self_consistent", ok_items == 300, f"ok={ok_items}/300")
    add("listening_policy", lab.get("audio_policy", {}).get("bundled_audio_files") == 0
        and lab.get("audio_policy", {}).get("engine") == "device_speechSynthesis_only"
        and lab.get("audio_policy", {}).get("not_pronunciation_assessment") is True, "device TTS only")
    add("phonics_and_writing", len(pack.get("phonics_support", [])) == 7 and len(pack.get("writing_progression", [])) == 4,
        f"phonics={len(pack.get('phonics_support', []))} writing={len(pack.get('writing_progression', []))}")
    add("boundary_flags", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and pack.get("calibrated") is False
        and pack.get("not_official_curriculum") is True, "synthetic / not official")

    app_bytes = html_path.read_bytes()
    add("html_hash_matches_build", len(app_bytes) == build.get("html_bytes")
        and hashlib.sha256(app_bytes).hexdigest() == build.get("html_sha256"),
        f"bytes={len(app_bytes)}")
    bad_res = [x for x in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http') if x in html]
    add("offline_clean", not bad_res, ", ".join(bad_res) or "no external script/style/resource URLs")
    forbidden = ["经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"]
    found = [x for x in forbidden if x in html]
    add("no_forbidden_claims", not found, ", ".join(found) or "ok")
    markers = ["speechSynthesis", "listen_word", "listen_sentence", "dictation", "localStorage",
               "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "0 个随包音频"]
    miss = [x for x in markers if x not in html]
    add("app_feature_markers", not miss, ", ".join(miss) or "ok")

    scripts = re.findall(r"<script(?![^>]*type=\"application/json\")[^>]*>(.*?)</script>", html, flags=re.S)
    js = scripts[-1] if scripts else ""
    add("inline_script_found", len(js) > 3000, f"chars={len(js)}")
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
    rep = {
        "version": "1.82.0",
        "kind": "stage_app_audit_v182",
        "synthetic": True,
        "human_review": False,
        "passed": passed,
        "issues": issues,
        "checks": checks,
        "html_bytes": len(app_bytes),
        "html_sha256": hashlib.sha256(app_bytes).hexdigest(),
    }
    (REPORTS / "stage_app_audit_v182.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"passed": passed, "checks": len(checks), "issues": issues,
                      "html_bytes": len(app_bytes), "sha": rep["html_sha256"][:16]}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())