# -*- coding: utf-8 -*-
"""v1.99 唯一重建入口：学习应用 6.9 单文件/PWA、浏览器 E2E、审计 + 数据契约与阶段包 + 健康总览 + 历史守卫 + 文档一致性。

用法：
    python scripts/rebuild_v199.py              # 全量重建
    python scripts/rebuild_v199.py --skip-dist  # 不重建 dist_data（快速检查）

v1.89 及更早的报告与离线应用是冻结历史基线，本脚本不重跑、不覆盖。
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable

STEPS_LOCAL = [
    "build_learning_loop_v199.py",
    "e2e_pwa_v199.py",
    "audit_learning_loop_v199.py",
]
STEPS_DIST = ["export_stage_packs_v154.py", "export_data_contract_v140.py"]
STEPS_REPORT = ["history_guard_v199.py", "project_health_v199.py", "doc_consistency_v199.py"]


def run(script: str, env: dict[str, str], quiet: bool = False) -> None:
    cmd = [PYTHON, str(ROOT / "scripts" / script)]
    print(f"\n>>> {script}", flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL if quiet else None)
    if proc.returncode != 0:
        raise SystemExit(f"FAILED ({proc.returncode}): {script}")
    print(f"<<< {script} ok ({time.time() - t0:.1f}s)", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-dist", action="store_true")
    args = ap.parse_args()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["PYTHONUTF8"] = "1"
    quiet = {"export_data_contract_v140.py", "export_stage_packs_v154.py", "project_health_v199.py"}
    for script in STEPS_LOCAL:
        run(script, env, quiet=script in quiet)
    if not args.skip_dist:
        for script in STEPS_DIST:
            run(script, env, quiet=script in quiet)
    notice = (ROOT / "NOTICE").read_bytes()
    (ROOT / "src" / "cijie" / "NOTICE").write_bytes(notice)
    dd = ROOT / "dist_data" / "cijie-1.99.0"
    if dd.exists():
        (dd / "NOTICE").write_bytes(notice)
    report_steps = ["history_guard_v199.py", "project_health_v199.py"] if args.skip_dist else STEPS_REPORT
    for script in report_steps:
        run(script, env, quiet=script in quiet)
    print("\nrebuild_v199: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())