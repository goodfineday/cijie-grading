# -*- coding: utf-8 -*-
"""v1.87 历史守卫：v1.86 / v1.85 / v1.84 / v1.83 冻结 HTML 与报告哈希固定，历史报告不改版本。"""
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
        "dist/cijie-learning-loop-v1.86.html": ("56cef176d265ccfa770f2f63d0801d22b3ad48f90da9649e29a14d574e58f0d6", 3416368),
        "dist/cijie-learning-loop-v1.85.html": ("00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f", 2726763),
        "dist/cijie-learning-loop-v1.84.html": ("145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97", 1475768),
        "dist/cijie-learning-loop-v1.83.html": ("ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7", 343858),
    }
    for rel, (want, size) in frozen.items():
        p = ROOT / rel
        chk("frozen_exists:" + rel, p.is_file(), p.stat().st_size if p.is_file() else 0)
        if p.is_file():
            chk("frozen_sha:" + rel, sha(p) == want, sha(p))
            chk("frozen_size:" + rel, p.stat().st_size == size, p.stat().st_size)

    for ver in ("184", "185", "186"):
        reports = [f"reports/v1.18/learning_pack_v{ver}.json", f"reports/v1.18/learning_app_build_v{ver}.json",
                   f"reports/v1.18/learning_app_audit_v{ver}.json", f"reports/v1.18/audio_manifest_v{ver}.json",
                   f"reports/v1.18/project_health_v{ver}.json", f"reports/v1.18/doc_consistency_v{ver}.json",
                   f"reports/v1.18/history_guard_v{ver}.json"]
        if ver in ("185", "186"):
            reports.append(f"reports/v1.18/readability_v{ver}.json")
        if ver == "186":
            reports.append(f"reports/v1.18/reader_audit_v{ver}.json")
        for rel in reports:
            p = ROOT / rel
            chk(f"v{ver}_report_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
        for rel in [f"docs/LEARNING_LOOP_v1.{ver[1:]}.md", f"docs/PROJECT_HEALTH_v1.{ver[1:]}.md", f"docs/UPGRADE_NOTES_v1.{ver[1:]}.md",
                    f"reports/v1.18/RELEASE_REPORT_v1.{ver[1:]}.0.md", f"tests/test_v{ver[1:]}.py"]:
            p = ROOT / rel
            chk(f"v{ver}_doc_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)

    try:
        b186 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v186.json").read_text(encoding="utf-8"))
        chk("v186_build_version_intact", b186.get("version") == "1.86.0"
            and b186.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.86.html"][0]
            and b186.get("html_path") == "dist/cijie-learning-loop-v1.86.html"
            and b186.get("audio_manifest_rows") == 6528, b186.get("version"))
        r186 = json.loads((ROOT / "reports" / "v1.18" / "readability_v186.json").read_text(encoding="utf-8"))
        chk("v186_readability_intact", r186.get("avg_target_word_coverage") == 1.0 and r186.get("low_target_coverage_rows") == 0, r186.get("avg_target_word_coverage"))
    except Exception as exc:  # noqa: BLE001
        chk("v186_reports_parse", False, str(exc))
    try:
        b185 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v185.json").read_text(encoding="utf-8"))
        chk("v185_build_version_intact", b185.get("version") == "1.85.0"
            and b185.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.85.html"][0], b185.get("version"))
        r185 = json.loads((ROOT / "reports" / "v1.18" / "readability_v185.json").read_text(encoding="utf-8"))
        chk("v185_readability_intact", r185.get("avg_target_word_coverage") == 0.016 and r185.get("low_target_coverage_rows") == 126, r185.get("avg_target_word_coverage"))
    except Exception as exc:  # noqa: BLE001
        chk("v185_reports_parse", False, str(exc))
    try:
        b184 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v184.json").read_text(encoding="utf-8"))
        chk("v184_build_version_intact", b184.get("version") == "1.84.0"
            and b184.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.84.html"][0], b184.get("version"))
    except Exception as exc:  # noqa: BLE001
        chk("v184_build_version_intact", False, str(exc))

    for rel in ["dist/cijie-learning-loop-v1.87.html", "dist/cijie-anchor-stories-v1.87.md", "reports/v1.18/learning_pack_v187.json",
                "reports/v1.18/learning_app_build_v187.json", "reports/v1.18/learning_app_audit_v187.json",
                "reports/v1.18/anchor_story_audit_v187.json", "reports/v1.18/audio_production_plan_v187.json",
                "docs/PROJECT_HEALTH_v1.87.md", "docs/UPGRADE_NOTES_v1.87.md", "tests/test_v87.py"]:
        p = ROOT / rel
        chk("v187_new_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("version_is_1_87_0", cijie.__version__ == "1.87.0", cijie.__version__)

    failed = [c for c in checks if not c["ok"]]
    out = {"version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "checks": checks}
    (ROOT / "reports" / "v1.18" / "history_guard_v187.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"history_guard_v187: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())