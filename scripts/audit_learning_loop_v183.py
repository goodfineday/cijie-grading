# -*- coding: utf-8 -*-
"""v1.83 学习闭环离线应用审计：数据契约、离线干净、禁用宣称、HTML 哈希与 JavaScript 语法。"""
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


def main() -> int:
    pack = json.loads((REPORTS / "learning_pack_v183.json").read_text(encoding="utf-8"))
    build = json.loads((REPORTS / "learning_app_build_v183.json").read_text(encoding="utf-8"))
    html_path = DIST / "cijie-learning-loop-v1.83.html"
    html = html_path.read_text(encoding="utf-8")
    issues, checks = [], []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    add("pack_version", pack.get("version") == "1.83.0" and pack.get("schema") == "cijie-learning-pack-1.0",
        f"version={pack.get('version')} schema={pack.get('schema')}")
    add("app_schema", pack.get("app_schema") == "cijie-learning-app-v183-1.0", str(pack.get("app_schema")))
    paths = pack.get("stage_paths", [])
    add("stage_count_6", len(paths) == 6 and [p.get("code") for p in paths] ==
        ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"], f"n={len(paths)}")
    add("stage_lexicon_sum_15753", sum(int(p.get("lexicon_words") or 0) for p in paths) == 15753,
        str(sum(int(p.get("lexicon_words") or 0) for p in paths)))
    caps = pack.get("capability_map", [])
    add("capability_map_6x7", len(caps) == 6 and all(len(c.get("dimensions", {})) == 7 for c in caps),
        f"stages={len(caps)} dims={[len(c.get('dimensions', {})) for c in caps]}")
    routes = pack.get("entry_routes", [])
    add("entry_routes_4", len(routes) == 4 and {r.get("code") for r in routes} ==
        {"zero_start", "primary_grade3", "junior_grade7", "senior_start"}, f"n={len(routes)}")
    pl = pack.get("placement", {})
    items = pl.get("items", [])
    add("placement_28", pl.get("item_count") == 28 and len(items) == 28, f"items={len(items)}")
    ok_items = 0
    for it in items:
        opts = it.get("options", [])
        if (len(opts) == 4 and len(set(opts)) == 4 and 0 <= int(it.get("answer", -1)) < 4
                and opts[int(it.get("answer", -1))] == it.get("answer_text") and it.get("prompt")):
            ok_items += 1
    add("placement_items_self_consistent", ok_items == 28, f"ok={ok_items}/28")
    bands = sorted(it.get("band") for it in items)
    add("placement_bands_4_each", all(bands.count(f"G{i}") == 4 for i in range(1, 8)), "G1-G7 x4")
    add("review_policy", pack.get("review_policy", {}).get("intervals_days") == [1, 3, 7, 14]
        and pack.get("review_policy", {}).get("mastery_levels") == ["未接触", "见过", "能辨认", "能拼写", "已掌握"],
        "1/3/7/14 and 5 mastery levels")
    am = pack.get("audio_manifest_summary", {})
    add("audio_manifest_600", am.get("rows") == 600 and am.get("word_rows") == 300
        and am.get("sentence_rows") == 300 and am.get("bundled_audio_files") == 0, str(am))
    add("semantic_rubric_5", len(pack.get("semantic_rubric", [])) == 5, str(len(pack.get("semantic_rubric", []))))
    add("boundary_flags", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and pack.get("calibrated") is False
        and pack.get("not_official_curriculum") is True, "synthetic / not official")

    app_bytes = html_path.read_bytes()
    add("html_hash_matches_build", len(app_bytes) == build.get("html_bytes")
        and hashlib.sha256(app_bytes).hexdigest() == build.get("html_sha256"), f"bytes={len(app_bytes)}")
    bad_res = [x for x in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http') if x in html]
    add("offline_clean", not bad_res, ", ".join(bad_res) or "no external script/style/resource URLs")
    forbidden = ["经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"]
    found = [x for x in forbidden if x in html]
    add("no_forbidden_claims", not found, ", ".join(found) or "ok")
    markers = ["speechSynthesis", "listen_word", "listen_sentence", "dictation", "localStorage",
               "cijie_learning_loop_v183_state", "28 题诊断定级", "今日学习计划", "家长摘要", "教师离线班级报告",
               "synthetic=true / human_review=false", "不是官方课标", "不是标准化测评", "0 个随包音频"]
    miss = [x for x in markers if x not in html]
    add("app_feature_markers", not miss, ", ".join(miss) or "ok")
    add("no_unreplaced_placeholders", "__CIJIE_DATA__" not in html and "__VERSION__" not in html, "placeholders replaced")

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
    rep = {"version": "1.83.0", "kind": "learning_app_audit_v183", "synthetic": True, "human_review": False,
           "passed": passed, "issues": issues, "checks": checks,
           "html_bytes": len(app_bytes), "html_sha256": hashlib.sha256(app_bytes).hexdigest()}
    (REPORTS / "learning_app_audit_v183.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": passed, "checks": len(checks), "issues": issues,
                      "html_bytes": len(app_bytes), "sha": rep["html_sha256"][:16]}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())