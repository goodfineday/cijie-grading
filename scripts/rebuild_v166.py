"""v1.66 一键重建：从版本化源批次重建核心内容、用法、义项短语、审计、数据契约与学习包。

用法：
    python scripts/rebuild_v166.py            # 重建全部
    python scripts/rebuild_v166.py --skip-dist # 不重建 dist_data（CI 快速检查）

要求：在仓库根目录运行；仅依赖标准库与仓库内模块。脚本不访问外网。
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

STEPS_CORE = [
    ("export_core_content.py", []),
    ("export_usage_v166.py", []),
    ("export_senses_phrases_v166.py", []),
    ("build_topic_index_v140.py", []),
    ("quality_audit_v166.py", []),
    ("content_quality_audit_v166.py", []),
    ("review_trail_v166.py", []),
    ("passages_audit_v166.py", []),
    ("topic_precision_audit_v166.py", []),
    ("holdout_eval_v166.py", []),
    ("semantic_audit_v166.py", []),
    ("make_human_review_kit_v166.py", []),
]
STEPS_DIST = [
    ("export_data_contract_v140.py", []),
    ("export_stage_packs_v154.py", []),
]
STEPS_REPORT = [
    ("project_health_v166.py", []),
    ("build_ip_manifest_v166.py", []),
    ("doc_consistency_v166.py", []),
]


def run(script: str, args: list[str], env: dict[str, str]) -> None:
    cmd = [PYTHON, str(ROOT / "scripts" / script), *args]
    print(f"\n>>> {' '.join(cmd)}", flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env)
    if proc.returncode != 0:
        raise SystemExit(f"FAILED ({proc.returncode}): {script}")
    print(f"<<< {script} ok ({time.time() - t0:.1f}s)", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-dist", action="store_true", help="skip data contract and stage packs (for quick CI)")
    args = ap.parse_args()
    env = os.environ.copy()
    src = str(ROOT / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["PYTHONUTF8"] = "1"
    steps = list(STEPS_CORE)
    if not args.skip_dist:
        steps += STEPS_DIST
        steps += STEPS_REPORT
    else:
        steps += [s for s in STEPS_REPORT if s[0] != "doc_consistency_v166.py"]
    for script, sargs in steps:
        run(script, sargs, env)
    print("\nrebuild_v166: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())