# -*- coding: utf-8 -*-
"""v1.83 历史文档守卫：v1.75 冻结数字与 v1.78–v1.82 历史块不得被当前版本覆盖；README 只能有一个 v1.83 当前版本块。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "history_guard_v183.json"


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

        b178 = text.split("> **v1.78 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.78 历史版本" in text else ""
        anchors178 = ("242/300", "28 天透明间隔计划", "学习闭环") if name == "MODEL_CARD.md" else ("242/300", "28 天计划", "离线单文件 HTML")
        add(f"{name}_v178_history_preserved", all(t in b178 for t in anchors178),
            "v1.78 history block missing anchors" if not all(t in b178 for t in anchors178) else "ok")

        b179 = text.split("> **v1.79 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.79 历史版本" in text else ""
        add(f"{name}_v179_history_preserved", all(t in b179 for t in ("300/300", "6 周 42 天", "58 条")),
            "v1.79 history block missing anchors" if not all(t in b179 for t in ("300/300", "6 周 42 天", "58 条")) else "ok")

        b180 = text.split("> **v1.80 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.80 历史版本" in text else ""
        anc180 = ("1.2", "错词本", "拼写错因诊断", "真实学生数据 0") if name == "MODEL_CARD.md" else ("1.2", "教师抽检表", "真实学生数据 0")
        add(f"{name}_v180_history_preserved", all(t in b180 for t in anc180),
            "v1.80 history block missing anchors" if not all(t in b180 for t in anc180) else "ok")

        b181 = text.split("> **v1.81 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.81 历史版本" in text else ""
        anc181 = ("733,506", "多学生独立档案", "1.3", "12 名模拟学生", "synthetic=true / human_review=false") if name == "MODEL_CARD.md" else ("launch_pack_v181.json", "300 词", "58 条", "app_schema", "真实教师与真实学生数据仍为 0")
        add(f"{name}_v181_history_preserved", all(t in b181 for t in anc181),
            "v1.81 history block missing anchors" if not all(t in b181 for t in anc181) else "ok")

        b182 = text.split("> **v1.82 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.82 历史版本" in text else ""
        anc182 = ("314,321", "300 组", "375 行", "99.3%", "100%") if name == "MODEL_CARD.md" else ("stage_pack_v182.json", "300 组", "375 行", "awaiting_human_data")
        add(f"{name}_v182_history_preserved", all(t in b182 for t in anc182),
            "v1.82 history block missing anchors" if not all(t in b182 for t in anc182) else "ok")

        add(f"{name}_v183_current", "> **v1.83 当前版本" in text, "v1.83 block present")
        add(f"{name}_single_current_marker",
            text.count("> **v1.83 当前版本") == 1 and all(text.count(f"> **v{k} 当前版本") == 0 for k in ("1.75", "1.76", "1.77", "1.78", "1.79", "1.80", "1.81", "1.82")),
            "single v1.83 current marker and no older current marker")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur = [ln for ln in readme.splitlines() if ln.startswith("> **v1.") and "当前版本" in ln]
    add("readme_single_current", len(cur) == 1 and cur[0].startswith("> **v1.83 当前版本"), f"current_blocks={len(cur)}")
    for k in ("1.78", "1.79", "1.80", "1.81", "1.82"):
        add(f"readme_v{k.replace('.', '')}_marked_history", f"> **v{k} 历史版本" in readme, f"v{k} block marked as history")

    ch = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    add("changelog_keeps_old_entries",
        all(f"## [{v}]" in ch for v in ("1.78.0", "1.79.0", "1.80.0", "1.81.0", "1.82.0", "1.83.0")),
        "1.78-1.83 entries present")
    add("changelog_v183_first", ch.index("## [1.83.0]") < ch.index("## [1.82.0]"), "1.83 entry is newest")
    add("changelog_v182_entry_kept", all(t in ch for t in ("33 组", "375 行", "99.3%")) or all(t in ch for t in ("375 行", "99.3%", "learning_loop_v182.py")), "v1.82 changes still recorded")

    # 历史报告不得被 v1.83 版本改写
    b181 = json.loads((ROOT / "reports" / "v1.18" / "learning_loop_build_v181.json").read_text(encoding="utf-8"))
    l181 = json.loads((ROOT / "reports" / "v1.18" / "content_lint_v181.json").read_text(encoding="utf-8"))
    add("v181_reports_frozen", b181.get("version") == "1.81.0" and l181.get("version") == "1.81.0"
        and l181.get("full_library", {}).get("phrases_inflection_unverified") == 522, "v1.81 build/lint reports unchanged")
    b182 = json.loads((ROOT / "reports" / "v1.18" / "stage_app_build_v182.json").read_text(encoding="utf-8"))
    a182 = json.loads((ROOT / "reports" / "v1.18" / "stage_app_audit_v182.json").read_text(encoding="utf-8"))
    add("v182_reports_frozen", b182.get("version") == "1.82.0" and b182.get("html_bytes") == 314321
        and a182.get("version") == "1.82.0" and a182.get("passed") is True, "v1.82 app build/audit reports unchanged")

    out = {"version": "1.83.0", "ok": all(c["ok"] for c in checks), "checks": checks}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": out["ok"], "checks": len(checks), "failed": [c for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())