# -*- coding: utf-8 -*-
"""v1.99 历史守卫：v1.91–v1.83 冻结 HTML 与报告哈希固定，v1.99 新产物齐全且版本一致。"""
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
        "dist/cijie-learning-loop-v1.93.html": ("c0d309545217d154efe41e95e343b6f3ef50b5560d9b39e51453a3a31988ae2c", 5885010),
        "dist/cijie-learning-loop-v1.92.html": ("9c6d1cf4b84c3d9eae26af208cff7a785fe883eda6f1952eb6253d2392906182", 5763262),
        "dist/cijie-learning-loop-v1.91.html": ("e4d17930a47199b57223e1354efe405759052db2fff3f6fdf40651a64d9825f0", 5704500),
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

    for ver in ("183", "184", "185", "186", "187", "188", "189", "190", "191", "192", "193"):
        reports = [f"reports/v1.18/learning_pack_v{ver}.json", f"reports/v1.18/learning_app_build_v{ver}.json",
                   f"reports/v1.18/learning_app_audit_v{ver}.json",
                   f"reports/v1.18/project_health_v{ver}.json", f"reports/v1.18/doc_consistency_v{ver}.json",
                   f"reports/v1.18/history_guard_v{ver}.json"]
        if ver in ("188", "189", "190", "191", "192", "193"):
            reports += [f"reports/v1.18/pwa_e2e_v{ver}.json"]
        for rel in reports:
            p = ROOT / rel
            chk(f"v{ver}_report_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
        short = ver[1:]
        for rel in [f"docs/LEARNING_LOOP_v1.{short}.md", f"docs/PROJECT_HEALTH_v1.{short}.md", f"docs/UPGRADE_NOTES_v1.{short}.md",
                    f"reports/v1.18/RELEASE_REPORT_v1.{short}.0.md", f"tests/test_v{short}.py"]:
            p = ROOT / rel
            chk(f"v{ver}_doc_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)

    for ver, build_ver, size, audio_rows, weeks in (
        ("188", "1.88.0", 3613357, 6540, 128),
        ("189", "1.89.0", 3879625, 6593, 181),
        ("190", "1.90.0", 5643558, 11483, 267),
        ("191", "1.91.0", 5704500, 11483, 267),
        ("192", "1.92.0", 5763262, 11483, 267),
        ("193", "1.93.0", 5885010, 11483, 267),
    ):
        try:
            b = json.loads((ROOT / "reports" / "v1.18" / f"learning_app_build_v{ver}.json").read_text(encoding="utf-8"))
            chk(f"v{ver}_build_version_intact", b.get("version") == build_ver
                and b.get("html_sha256") == frozen[f"dist/cijie-learning-loop-v1.{ver[1:]}.html"][0]
                and b.get("html_bytes") == size and b.get("audio_manifest_rows") == audio_rows, b.get("version"))
            p = json.loads((ROOT / "reports" / "v1.18" / f"learning_pack_v{ver}.json").read_text(encoding="utf-8"))
            chk(f"v{ver}_pack_intact", p.get("version") == build_ver
                and p.get("course_summary", {}).get("total_weeks") == weeks, p.get("version"))
        except Exception as exc:  # noqa: BLE001
            chk(f"v{ver}_reports_parse", False, str(exc))

    # 说明：project_health/doc_consistency 的产物（健康 json、健康文档、指南、文档一致性 json）由对应脚本自行校验，
    # 不在此处要求预先存在，避免 history_guard → project_health → history_guard 的循环依赖。
    for rel in ["dist/cijie-learning-loop-v1.99.html", "dist/cijie-pwa-v1.99/index.html", "dist/cijie-pwa-v1.99/manifest.webmanifest",
                "dist/cijie-pwa-v1.99/sw.js", "dist/cijie-pwa-v1.99/icons/icon-192.png", "dist/cijie-pwa-v1.99/icons/icon-512.png",
                "reports/v1.18/learning_pack_v199.json",
                "reports/v1.18/curriculum_volume_v199.json", "reports/v1.18/learning_app_build_v199.json",
                "reports/v1.18/learning_app_audit_v199.json", "reports/v1.18/pwa_e2e_v199.json",
                "docs/LEARNING_LOOP_v1.99.md", "docs/UPGRADE_NOTES_v1.99.md", "tests/test_v95.py"]:
        p = ROOT / rel
        chk("v199_new_present:" + rel, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("version_is_1_94_0", cijie.__version__ == "1.99.0", cijie.__version__)

    failed = [c for c in checks if not c["ok"]]
    out = {"version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "checks": checks}
    (ROOT / "reports" / "v1.18" / "history_guard_v199.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"history_guard_v199: {out['passed']}/{out['total']} passed")
    for c in failed:
        print("FAIL", c["name"], c["detail"][:200])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
