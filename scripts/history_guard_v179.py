"""v1.79 历史文档守卫：v1.75 冻结数字与 v1.78 历史块不得被当前版本覆盖，README 只能有一个当前版本块。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "history_guard_v179.json"


def main() -> int:
    # v1.80 起历史守卫由 history_guard_v180 负责；旧版本快照仍运行本文件检查。
    if '"1.79.0"' not in (ROOT / "pyproject.toml").read_text(encoding="utf-8"):
        import subprocess, sys as _sys
        return subprocess.call([_sys.executable, str(ROOT / "scripts" / "history_guard_v180.py")])
    checks = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    for name in ("MODEL_CARD.md", "DATA_CARD.md"):
        text = (ROOT / "docs" / name).read_text(encoding="utf-8")
        block = ""
        if "> **v1.75 历史版本" in text:
            block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0]
        anchors = ("4,419", "1,873", "2,546", "3,115", "23,378")
        add(f"{name}_v175_block_restored", all(t in block for t in anchors),
            "missing v1.75 anchors" if not all(t in block for t in anchors) else "ok")
        bad = [t for t in ("4,535", "3,145", "23,524") if t in block]
        add(f"{name}_v175_block_not_overwritten", not bad, ", ".join(bad) if bad else "ok")
        b178 = ""
        if "> **v1.78 历史版本" in text:
            b178 = text.split("> **v1.78 历史版本", 1)[1].split("\n", 1)[0]
        anchors178 = ("242/300", "28 天透明间隔计划", "学习闭环") if name == "MODEL_CARD.md" else ("242/300", "28 天计划", "离线单文件 HTML")
        add(f"{name}_v178_history_preserved", all(t in b178 for t in anchors178),
            "v1.78 history block missing anchors" if not all(t in b178 for t in anchors178) else "ok")
        add(f"{name}_v179_current", "> **v1.79 当前版本" in text,
            "v1.79 block present" if "> **v1.79 当前版本" in text else "missing")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur = [ln for ln in readme.splitlines() if ln.startswith("> **v1.") and "当前版本" in ln]
    add("readme_single_current", len(cur) == 1 and cur[0].startswith("> **v1.79 当前版本"),
        f"current_blocks={len(cur)}")
    add("readme_v178_marked_history", "> **v1.78 历史版本" in readme, "v1.78 block marked as history")

    ch = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    add("changelog_keeps_old_entries", "## [1.78.0]" in ch and "## [1.79.0]" in ch, "1.78 + 1.79 entries present")
    out = {"version": "1.79.0", "ok": all(c["ok"] for c in checks), "checks": checks}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": out["ok"], "failed": [c for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())