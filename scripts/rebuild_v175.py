"""v1.75 一键重建：导出核心/义项/用法/话题、深度画像、缺口队列、全层来源、预教清单、复核队列、CAT 与增益模拟、全套审计与数据契约。

用法：
    python scripts/rebuild_v175.py            # 重建全部
    python scripts/rebuild_v175.py --skip-dist # 不重建 dist_data 与文档一致性（快速检查）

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
    ("export_senses_phrases_v167.py", []),
    ("export_usage_v171.py", []),
    ("build_topic_index_v140.py", []),
    ("grade_depth_profile_v175.py", []),
    ("junior_gap_queue_v175.py", []),
    ("preset_gap_queue_v175.py", []),
    ("build_full_provenance_v175.py", []),
    ("export_passage_preteach_v175.py", []),
    ("quality_audit_v175.py", []),
    ("content_quality_audit_v175.py", []),
    ("remediation_queue_v175.py", []),
    ("review_trail_v175.py", []),
    ("passages_audit_v175.py", []),
    ("holdout_eval_v175.py", []),
    ("cat_eval_v175.py", []),
    ("efficacy_sim_v175.py", []),
    ("ai_human_sim_review_v175.py", []),
    ("registration_stats_v175.py", []),
    ("make_human_review_kit_v175.py", []),
    ("teacher_pack_review_v175.py", []),
    ("teacher_workflow_walkthrough_v175.py", []),
    ("ai_expert_panel_v175.py", []),
]
STEPS_DIST = [
    ("export_data_contract_v140.py", []),
    ("export_stage_packs_v154.py", []),
]
STEPS_REPORT = [
    ("build_ip_manifest_v175.py", []),
    ("project_health_v175.py", []),
    ("doc_consistency_v175.py", []),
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
        steps += [s for s in STEPS_REPORT if s[0] != "doc_consistency_v175.py"]
    for script, sargs in steps:
        run(script, sargs, env)
    print("\nrebuild_v175: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

