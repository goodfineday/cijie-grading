# -*- coding: utf-8 -*-
"""v1.82 唯一重建入口：学段应用/审计/全库 lint/复核队列/对抗校准/试点台账 + 数据契约与学习包 + 健康总览 + 文档一致性与历史守卫。

用法：
    python scripts/rebuild_v182.py              # 全量重建
    python scripts/rebuild_v182.py --skip-dist  # 不重建 dist_data（快速检查）

要求：仓库根目录运行；只依赖标准库与仓库内模块；不访问外网；审计需要本机 Node。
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
    "build_stage_app_v182.py",
    "audit_stage_app_v182.py",
    "content_lint_v182.py",
    "build_review_queue_v182.py",
    "review_calibration_v182.py",
    "pilot_status_v182.py",
]
STEPS_DIST = ["export_data_contract_v140.py", "export_stage_packs_v154.py"]
STEPS_REPORT = ["project_health_v182.py", "doc_consistency_v182.py", "history_guard_v182.py"]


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
    steps = list(STEPS_LOCAL)
    if args.skip_dist:
        steps += ["project_health_v182.py", "history_guard_v182.py"]
        quiet = {"project_health_v182.py", "history_guard_v182.py", "build_stage_app_v182.py"}
    else:
        steps += STEPS_DIST + list(STEPS_REPORT)
        quiet = {"export_data_contract_v140.py", "export_stage_packs_v154.py", "project_health_v182.py"}
    for script in steps:
        run(script, env, quiet=script in quiet)
    print("\nrebuild_v182: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())