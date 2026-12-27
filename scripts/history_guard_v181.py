"""v1.81 历史文档守卫：v1.75 冻结数字与 v1.78–v1.80 历史块不得被当前版本覆盖；README 只能有一个 v1.81 当前版本块。"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "history_guard_v181.json"


def main() -> int:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8"))
    if (m.group(1) if m else "unknown") != "1.81.0":
        import importlib
        import sys
        sp = str(Path(__file__).resolve().parent)
        if sp not in sys.path:
            sys.path.insert(0, sp)
        return importlib.import_module("history_guard_v182").main()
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

        add(f"{name}_v181_current", "> **v1.81 当前版本" in text,
            "v1.81 block present" if "> **v1.81 当前版本" in text else "missing")
        add(f"{name}_single_current_marker",
            text.count("> **v1.81 当前版本") == 1 and all(text.count(f"> **v{k} 当前版本") == 0 for k in ("1.75", "1.76", "1.77", "1.78", "1.79", "1.80")),
            "single v1.81 current marker and no older current marker")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur = [ln for ln in readme.splitlines() if ln.startswith("> **v1.") and "当前版本" in ln]
    add("readme_single_current", len(cur) == 1 and cur[0].startswith("> **v1.81 当前版本"),
        f"current_blocks={len(cur)}")
    for k in ("1.78", "1.79", "1.80"):
        add(f"readme_v{k.replace('.', '')}_marked_history", f"> **v{k} 历史版本" in readme, f"v{k} block marked as history")

    ch = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    add("changelog_keeps_old_entries", all(f"## [{v}]" in ch for v in ("1.78.0", "1.79.0", "1.80.0", "1.81.0")),
        "1.78 + 1.79 + 1.80 + 1.81 entries present")
    add("changelog_v181_first", ch.index("## [1.81.0]") < ch.index("## [1.80.0]"), "1.81 entry is newest")

    out = {"version": "1.81.0", "ok": all(c["ok"] for c in checks), "checks": checks}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": out["ok"], "checks": len(checks), "failed": [c for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
