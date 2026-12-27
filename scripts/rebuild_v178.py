"""v1.78 唯一重建入口：学习闭环产物 + 数据契约/学习包 + 健康总览 + 文档一致性与历史守卫。

用法：
    python scripts/rebuild_v178.py            # 全量重建
    python scripts/rebuild_v178.py --skip-dist # 不重建 dist_data 与最终一致性（快速检查）

要求：仓库根目录运行；只依赖标准库与仓库内模块；不访问外网；冒烟步骤需要本机 Node。
"""
from __future__ import annotations
import argparse, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable

STEPS_LOCAL = [
    "build_learning_app_v178.py",
    "audit_learning_loop_v178.py",
    "smoke_app_logic_v178.py",
    "build_real_pilot_kit_v178.py",
    "ai_sim_walkthrough_v178.py",
]
STEPS_DIST = ["export_data_contract_v140.py", "export_stage_packs_v154.py"]
STEPS_REPORT = ["project_health_v178.py", "doc_consistency_v178.py", "history_guard_v178.py"]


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
        steps += ["project_health_v178.py", "history_guard_v178.py"]
        quiet = {"project_health_v178.py", "history_guard_v178.py", "build_learning_app_v178.py", "build_real_pilot_kit_v178.py", "ai_sim_walkthrough_v178.py"}
    else:
        steps += STEPS_DIST + list(STEPS_REPORT)
        quiet = {"export_data_contract_v140.py", "export_stage_packs_v154.py", "project_health_v178.py"}
    for script in steps:
        run(script, env, quiet=script in quiet)
    print("\nrebuild_v178: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())