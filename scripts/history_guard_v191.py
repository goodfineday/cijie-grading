# -*- coding: utf-8 -*-
"""v1.91 历史守卫：v1.90–v1.83 冻结 HTML 与报告哈希固定，v1.90 及更早报告不改版本。"""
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
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    frozen = {
        "dist/cijie-learning-loop-v1.90.html": ("b954c9c785ee58c90399048addd527efeee26c27f8cc0f664bcf8f79db468cd4", 5643558),
        "dist/cijie-learning-loop-v1.89.html": ("bb54686c91fa3f9c83309e7540fbd35317a75a131e4efccda4206e9a5bf4b40d", 3879625),
        "dist/cijie-learning-loop-v1.88.html": ("df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb", 3613357),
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

    for ver in ("183", "184", "185", "186", "187", "188", "189", "190"):
        reports = [f"reports/v1.18/learning_pack_v{ver}.json", f"reports/v1.18/learning_app_build_v{ver}.json",
                   f"reports/v1.18/learning_app_audit_v{ver}.json",
                   f"reports/v1.18/project_health_v{ver}.json", f"reports/v1.18/doc_consistency_v{ver}.json",
                   f"reports/v1.18/history_guard_v{ver}.json"]
        if ver in ("188", "189", "190"):
            reports += [f"reports/v1.18/pwa_e2e_v{ver}.json"]
        for rel in reports:
            p = ROOT / rel
            chk(f"v{ver}_report_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
        short = ver[1:]
        for rel in [f"docs/LEARNING_LOOP_v1.{short}.md", f"docs/PROJECT_HEALTH_v1.{short}.md", f"docs/UPGRADE_NOTES_v1.{short}.md",
                    f"reports/v1.18/RELEASE_REPORT_v1.{short}.0.md", f"tests/test_v{short}.py"]:
            p = ROOT / rel
            chk(f"v{ver}_doc_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)

    try:
        b188 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v188.json").read_text(encoding="utf-8"))
        chk("v188_build_version_intact", b188.get("version") == "1.88.0"
            and b188.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.88.html"][0]
            and b188.get("html_bytes") == 3613357 and b188.get("audio_manifest_rows") == 6540, b188.get("version"))
        a188 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_audit_v188.json").read_text(encoding="utf-8"))
        chk("v188_audit_intact", a188.get("passed") == 88 and a188.get("total") == 88 and a188.get("all_passed") is True)
        p188 = json.loads((ROOT / "reports" / "v1.18" / "learning_pack_v188.json").read_text(encoding="utf-8"))
        chk("v188_pack_intact", p188.get("version") == "1.88.0" and p188.get("course_summary", {}).get("total_weeks") == 128)
    except Exception as exc:  # noqa: BLE001
        chk("v188_reports_parse", False, str(exc))

    try:
        b189 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v189.json").read_text(encoding="utf-8"))
        chk("v189_build_version_intact", b189.get("version") == "1.89.0"
            and b189.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.89.html"][0]
            and b189.get("html_bytes") == 3879625 and b189.get("audio_manifest_rows") == 6593, b189.get("version"))
        a189 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_audit_v189.json").read_text(encoding="utf-8"))
        chk("v189_audit_intact", a189.get("passed") == 57 and a189.get("total") == 57 and a189.get("all_passed") is True)
        p189 = json.loads((ROOT / "reports" / "v1.18" / "learning_pack_v189.json").read_text(encoding="utf-8"))
        chk("v189_pack_intact", p189.get("version") == "1.89.0" and p189.get("course_summary", {}).get("total_weeks") == 181)
    except Exception as exc:  # noqa: BLE001
        chk("v189_reports_parse", False, str(exc))

    try:
        b190 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_build_v190.json").read_text(encoding="utf-8"))
        chk("v190_build_version_intact", b190.get("version") == "1.90.0"
            and b190.get("html_sha256") == frozen["dist/cijie-learning-loop-v1.90.html"][0]
            and b190.get("html_bytes") == 5643558 and b190.get("audio_manifest_rows") == 11483, b190.get("version"))
        a190 = json.loads((ROOT / "reports" / "v1.18" / "learning_app_audit_v190.json").read_text(encoding="utf-8"))
        chk("v190_audit_intact", a190.get("passed") == 81 and a190.get("total") == 81 and a190.get("all_passed") is True)
        p190 = json.loads((ROOT / "reports" / "v1.18" / "learning_pack_v190.json").read_text(encoding="utf-8"))
        chk("v190_pack_intact", p190.get("version") == "1.90.0" and p190.get("course_summary", {}).get("total_weeks") == 267
            and len(p190.get("stage_paths", [])) == 8)
    except Exception as exc:  # noqa: BLE001
        chk("v190_reports_parse", False, str(exc))

    for rel in ["dist/cijie-learning-loop-v1.91.html", "dist/cijie-pwa-v1.91/index.html", "dist/cijie-pwa-v1.91/manifest.webmanifest",
                "dist/cijie-pwa-v1.91/sw.js", "dist/cijie-pwa-v1.91/icons/icon-192.png", "dist/cijie-pwa-v1.91/icons/icon-512.png",
                "dist/cijie-learning-loop-guide-v1.91.md", "reports/v1.18/learning_pack_v191.json",
                "reports/v1.18/curriculum_volume_v191.json", "reports/v1.18/learning_app_build_v191.json",
                "reports/v1.18/learning_app_audit_v191.json", "reports/v1.18/pwa_e2e_v191.json",
                "reports/v1.18/project_health_v191.json", "reports/v1.18/doc_consistency_v191.json",
                "docs/LEARNING_LOOP_v1.91.md", "docs/PROJECT_HEALTH_v1.91.md", "docs/UPGRADE_NOTES_v1.91.md", "tests/test_v91.py"]:
        p = ROOT / rel
        chk("v191_new_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("version_is_1_91_0", cijie.__version__ == "1.91.0", cijie.__version__)

    failed = [c for c in checks if not c["ok"]]
    out = {"version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "checks": checks}
    (ROOT / "reports" / "v1.18" / "history_guard_v191.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"history_guard_v191: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())