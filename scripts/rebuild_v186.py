# -*- coding: utf-8 -*-
"""v1.86 唯一重建入口：学习闭环 3.0 应用/审计/语义质检/画像 + 数据契约与阶段包 + 健康总览 + 文档一致性与历史守卫。

用法：
    python scripts/rebuild_v186.py              # 全量重建
    python scripts/rebuild_v186.py --skip-dist  # 不重建 dist_data（快速检查）

v1.82 / v1.83 / v1.84 / v1.85 的报告与离线应用是冻结历史基线，本脚本不重跑、不覆盖。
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
    "build_learning_loop_v186.py",
    "audit_learning_loop_v186.py",
    "semantic_qa_v186.py",
]
STEPS_DIST = ["export_data_contract_v140.py", "export_stage_packs_v154.py"]
STEPS_REPORT = ["project_health_v186.py", "history_guard_v186.py", "doc_consistency_v186.py"]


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
    steps += ["project_health_v186.py", "history_guard_v186.py"] if args.skip_dist else STEPS_DIST + STEPS_REPORT
    quiet = {"export_data_contract_v140.py", "export_stage_packs_v154.py", "project_health_v186.py"}
    for script in steps[:len(STEPS_LOCAL)]:
        run(script, env, quiet=script in quiet)
    if not args.skip_dist:
        for script in STEPS_DIST:
            run(script, env, quiet=script in quiet)
    notice = (ROOT / "NOTICE").read_bytes()
    (ROOT / "src" / "cijie" / "NOTICE").write_bytes(notice)
    dd = ROOT / "dist_data" / "cijie-1.86.0"
    if dd.exists():
        (dd / "NOTICE").write_bytes(notice)
    for script in (["project_health_v186.py", "history_guard_v186.py"] if args.skip_dist else STEPS_REPORT):
        run(script, env, quiet=script in quiet)
    print("\nrebuild_v186: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())