# -*- coding: utf-8 -*-
"""v1.85 历史守卫：已发布基线不被覆盖；v1.84 / v1.83 冻结资产哈希固定。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402

checks: list[dict] = []


def chk(name: str, ok: bool, detail: object = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    frozen = {
        "dist/cijie-learning-loop-v1.84.html": ("145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97", 1475768),
        "dist/cijie-learning-loop-v1.83.html": ("ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7", 343858),
    }
    for rel, (want, size) in frozen.items():
        p = ROOT / rel
        chk("frozen_exists:" + rel, p.is_file(), p.stat().st_size if p.is_file() else 0)
        if p.is_file():
            chk("frozen_sha:" + rel, sha(p) == want, sha(p))
            chk("frozen_size:" + rel, p.stat().st_size == size, p.stat().st_size)

    v184_reports = ["reports/v1.18/learning_pack_v184.json", "reports/v1.18/learning_app_build_v184.json", "reports/v1.18/learning_app_audit_v184.json",
                    "reports/v1.18/semantic_precheck_v184.json", "reports/v1.18/audio_manifest_v184.json", "reports/v1.18/project_health_v184.json",
                    "reports/v1.18/doc_consistency_v184.json", "reports/v1.18/history_guard_v184.json"]
    for rel in v184_reports:
        p = ROOT / rel
        chk("v184_report_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    for rel in ["docs/LEARNING_LOOP_v1.84.md", "docs/PROJECT_HEALTH_v1.84.md", "docs/UPGRADE_NOTES_v1.84.md", "reports/v1.18/RELEASE_REPORT_v1.84.0.md", "tests/test_v84.py"]:
        p = ROOT / rel
        chk("v184_doc_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    # v1.84 build report remains version 1.84.0 and v1.84 html path not rewritten to 1.85
    try:
        b = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v184.json").read_text(encoding="utf-8"))
        chk("v184_build_version_intact", b.get("version") == "1.84.0" and b.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.84.html"][0], b.get("version"))
    except Exception as exc:  # noqa: BLE001
        chk("v184_build_version_intact", False, str(exc))
    for rel in ["dist/cijie-learning-loop-v1.85.html", "reports/v1.18/learning_pack_v185.json", "docs/PROJECT_HEALTH_v1.85.md"]:
        p = ROOT / rel
        chk("v185_new_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("version_is_1_85_0", cijie.__version__ == "1.85.0", cijie.__version__)

    failed = [c for c in checks if not c["ok"]]
    out = {"version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "checks": checks}
    (ROOT / "reports" / "v1.18" / "history_guard_v185.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"history_guard_v185: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())