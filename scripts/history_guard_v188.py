# -*- coding: utf-8 -*-
"""v1.88 历史守卫：v1.87 / v1.86 / v1.85 / v1.84 / v1.83 冻结 HTML 与报告哈希固定，历史报告不改版本。"""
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
        "dist/cijie-learning-loop-v1.87.html": ("fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94", 3591254),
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

    for ver in ("183", "184", "185", "186", "187"):
        reports = [f"reports/v1.18/learning_pack_v{ver}.json", f"reports/v1.18/learning_app_build_v{ver}.json",
                   f"reports/v1.18/learning_app_audit_v{ver}.json", f"reports/v1.18/audio_manifest_v{ver}.json",
                   f"reports/v1.18/project_health_v{ver}.json", f"reports/v1.18/doc_consistency_v{ver}.json",
                   f"reports/v1.18/history_guard_v{ver}.json"]
        if ver in ("185", "186", "187"):
            reports.append(f"reports/v1.18/readability_v{ver}.json")
        if ver in ("186", "187"):
            reports.append(f"reports/v1.18/reader_audit_v{ver}.json")
        if ver == "187":
            reports += ["reports/v1.18/anchor_story_audit_v187.json", "reports/v1.18/audio_production_plan_v187.json"]
        for rel in reports:
            p = ROOT / rel
            chk(f"v{ver}_report_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
        short = ver[1:]
        for rel in [f"docs/LEARNING_LOOP_v1.{short}.md", f"docs/PROJECT_HEALTH_v1.{short}.md", f"docs/UPGRADE_NOTES_v1.{short}.md",
                    f"reports/v1.18/RELEASE_REPORT_v1.{short}.0.md", f"tests/test_v{short}.py"]:
            p = ROOT / rel
            chk(f"v{ver}_doc_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)

    try:
        b187 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v187.json").read_text(encoding="utf-8"))
        chk("v187_build_version_intact", b187.get("version") == "1.87.0"
            and b187.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.87.html"][0]
            and b187.get("html_bytes") == 3591254 and b187.get("audio_manifest_rows") == 6540, b187.get("version"))
        a187 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_audit_v187.json").read_text(encoding="utf-8"))
        chk("v187_audit_intact", a187.get("passed") == 110 and a187.get("total") == 110 and a187.get("all_passed") is True)
    except Exception as exc:  # noqa: BLE001
        chk("v187_reports_parse", False, str(exc))
    for ver, want_hash, size, key in (
        ("186", frozen["dist/cijie-learning-loop-v1.86.html"][0], 3416368, "audio_manifest_rows"),
        ("185", frozen["dist/cijie-learning-loop-v1.85.html"][0], 2726763, "total_weeks"),
        ("184", frozen["dist/cijie-learning-loop-v1.84.html"][0], 1475768, None),
        ("183", frozen["dist/cijie-learning-loop-v1.83.html"][0], 343858, None),
    ):
        try:
            b = json.loads((ROOT / "reports" / "v1.18" / f"learning_app_build_v{ver}.json").read_text(encoding="utf-8"))
            chk(f"v{ver}_build_version_intact", b.get("version") == f"1.{ver[1:]}.0" and b.get("html_sha256") == want_hash and b.get("html_bytes") == size and (key is None or key in b), b.get("version"))
        except Exception as exc:  # noqa: BLE001
            chk(f"v{ver}_build_version_intact", False, str(exc))

    for rel in ["dist/cijie-learning-loop-v1.88.html", "dist/cijie-pwa-v1.88/index.html", "dist/cijie-pwa-v1.88/manifest.webmanifest",
                "dist/cijie-pwa-v1.88/sw.js", "dist/cijie-pwa-v1.88/icons/icon-192.png", "dist/cijie-pwa-v1.88/icons/icon-512.png",
                "dist/cijie-learning-loop-guide-v1.88.md", "reports/v1.18/learning_pack_v188.json",
                "reports/v1.18/learning_app_build_v188.json", "reports/v1.18/learning_app_audit_v188.json",
                "reports/v1.18/review_calibration_v188.json", "reports/v1.18/pwa_e2e_v188.json",
                "docs/PROJECT_HEALTH_v1.88.md", "docs/UPGRADE_NOTES_v1.88.md", "tests/test_v88.py"]:
        p = ROOT / rel
        chk("v188_new_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("version_is_1_88_0", cijie.__version__ == "1.88.0", cijie.__version__)

    failed = [c for c in checks if not c["ok"]]
    out = {"version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "checks": checks}
    (ROOT / "reports" / "v1.18" / "history_guard_v188.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"history_guard_v188: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())