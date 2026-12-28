# -*- coding: utf-8 -*-
"""v1.84 历史文档守卫：v1.75 冻结数字、v1.78–v1.83 历史块、历史报告与 v1.83 离线应用不得被当前版本覆盖；README 只能有一个 v1.84 当前版本块。"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "history_guard_v184.json"


def main() -> int:
    checks = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    for name in ("MODEL_CARD.md", "DATA_CARD.md"):
        text = (ROOT / "docs" / name).read_text(encoding="utf-8")
        block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.75 历史版本" in text else ""
        anchors = ("4,419", "1,873", "2,546", "3,115", "23,378")
        add(f"{name}_v175_block_restored", all(t in block for t in anchors),
            "missing v1.75 anchors" if not all(t in block for t in anchors) else "ok")
        bad = [t for t in ("4,535", "3,145", "23,524") if t in block]
        add(f"{name}_v175_block_not_overwritten", not bad, ", ".join(bad) if bad else "ok")

        for v, needle in (("v1.78", "> **v1.78 历史版本"), ("v1.79", "> **v1.79 历史版本"),
                          ("v1.80", "> **v1.80 历史版本"), ("v1.81", "> **v1.81 历史版本"),
                          ("v1.82", "> **v1.82 历史版本"), ("v1.83", "> **v1.83 历史版本")):
            add(f"{name}_{v}_marked_history", needle in text, f"{v} history marker")
        add(f"{name}_v183_history_preserved",
            all(t in text.split("> **v1.83 历史版本", 1)[1].split("\n", 1)[0] for t in ("28 题", "420", "375", "600")),
            "v1.83 history block missing anchors")
        add(f"{name}_v184_current", "> **v1.84 当前版本" in text, "v1.84 block present")
        add(f"{name}_single_current_marker",
            text.count("> **v1.84 当前版本") == 1
            and all(text.count(f"> **v{k} 当前版本") == 0 for k in ("1.75", "1.76", "1.77", "1.78", "1.79", "1.80", "1.81", "1.82", "1.83")),
            "single v1.84 current marker and no older current marker")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur = [ln for ln in readme.splitlines() if ln.startswith("> **v1.") and "当前版本" in ln]
    add("readme_single_current", len(cur) == 1 and cur[0].startswith("> **v1.84 当前版本"), f"current_blocks={len(cur)}")
    add("readme_v183_marked_history", "> **v1.83 历史版本" in readme, "v1.83 block marked as history")
    for k in ("1.78", "1.79", "1.80", "1.81", "1.82"):
        add(f"readme_v{k.replace('.', '')}_marked_history", f"> **v{k} 历史版本" in readme, f"v{k} block marked as history")

    ch = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    add("changelog_keeps_old_entries",
        all(f"## [{v}]" in ch for v in ("1.78.0", "1.79.0", "1.80.0", "1.81.0", "1.82.0", "1.83.0", "1.84.0")),
        "1.78-1.84 entries present")
    add("changelog_v184_first", ch.index("## [1.84.0]") < ch.index("## [1.83.0]"), "1.84 entry is newest")
    add("changelog_v183_entry_kept", all(t in ch for t in ("420", "375", "600", "learning_loop_v183.py")), "v1.83 changes still recorded")

    b183 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v183.json").read_text(encoding="utf-8"))
    a183 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_audit_v183.json").read_text(encoding="utf-8"))
    p183 = (ROOT / "dist" / "cijie-learning-loop-v1.83.html").read_bytes()
    add("v183_app_and_reports_frozen",
        b183.get("version") == "1.83.0" and b183.get("html_bytes") == 343858
        and hashlib.sha256(p183).hexdigest() == b183.get("html_sha256")
        and a183.get("version") == "1.83.0" and a183.get("passed") is True and len(a183.get("checks", [])) == 20,
        "v1.83 app build/audit unchanged")
    b181 = json.loads((ROOT / "reports" / "v1.18" / "learning_loop_build_v181.json").read_text(encoding="utf-8"))
    l181 = json.loads((ROOT / "reports" / "v1.18" / "content_lint_v181.json").read_text(encoding="utf-8"))
    add("v181_reports_frozen", b181.get("version") == "1.81.0" and l181.get("version") == "1.81.0"
        and l181.get("full_library", {}).get("phrases_inflection_unverified") == 522, "v1.81 build/lint reports unchanged")
    b182 = json.loads((ROOT / "reports" / "v1.18" / "stage_app_build_v182.json").read_text(encoding="utf-8"))
    a182 = json.loads((ROOT / "reports" / "v1.18" / "stage_app_audit_v182.json").read_text(encoding="utf-8"))
    add("v182_reports_frozen", b182.get("version") == "1.82.0" and b182.get("html_bytes") == 314321
        and a182.get("version") == "1.82.0" and a182.get("passed") is True, "v1.82 app build/audit reports unchanged")
    q182 = json.loads((ROOT / "reports" / "v1.18" / "content_review_queue_v182.json").read_text(encoding="utf-8"))
    add("v182_review_queue_frozen", q182.get("queue_rows") == 375 and q182.get("reviewed") == 0, "375 pending rows unchanged")

    out = {"version": "1.84.0", "ok": all(c["ok"] for c in checks), "checks": checks}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": out["ok"], "checks": len(checks), "failed": [c for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())