# -*- coding: utf-8 -*-
"""v1.83 唯一重建入口：学习闭环应用/审计/语义质检/工作台/音频清单/教师样例 + 数据契约与学习包 + 健康总览 + 文档一致性与历史守卫。

用法：
    python scripts/rebuild_v183.py              # 全量重建
    python scripts/rebuild_v183.py --skip-dist  # 不重建 dist_data（快速检查）

v1.82 的 content_lint_v182.json / content_review_queue_v182.json 是冻结历史基线，本脚本不重跑覆盖。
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
    "build_learning_loop_v183.py",
    "audit_learning_loop_v183.py",
    "semantic_qa_v183.py",
]
STEPS_DIST = ["export_data_contract_v140.py", "export_stage_packs_v154.py"]
STEPS_REPORT = ["project_health_v183.py", "doc_consistency_v183.py", "history_guard_v183.py"]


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
    steps += ["project_health_v183.py", "history_guard_v183.py"] if args.skip_dist else STEPS_DIST + STEPS_REPORT
    quiet = {"export_data_contract_v140.py", "export_stage_packs_v154.py", "project_health_v183.py"}
    for script in steps:
        # 重建后若 NOTICE 在 dist_data 导出中变化，保持三份同步
        run(script, env, quiet=script in quiet)
    notice = (ROOT / "NOTICE").read_bytes()
    (ROOT / "src" / "cijie" / "NOTICE").write_bytes(notice)
    dd = ROOT / "dist_data" / "cijie-1.83.0"
    if dd.exists():
        (dd / "NOTICE").write_bytes(notice)
    print("\nrebuild_v183: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())