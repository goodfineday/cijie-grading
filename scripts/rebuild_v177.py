"""v1.77 唯一重建入口：核心导出 + v1.77 专项 + 数据契约/学习包 + 健康总览 + 文档一致性与历史守卫。

用法：
    python scripts/rebuild_v177.py            # 全量重建
    python scripts/rebuild_v177.py --skip-dist # 不重建 dist_data 与最终一致性（快速检查）

要求：仓库根目录运行；只依赖标准库与仓库内模块；不访问外网。
"""
from __future__ import annotations
import argparse, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable

STEPS_CORE = [
    ("export_core_content.py", []), ("export_senses_phrases_v167.py", []), ("export_usage_v171.py", []),
    ("build_topic_index_v140.py", []), ("grade_depth_profile_v176.py", []), ("junior_gap_queue_v176.py", []),
    ("preset_gap_queue_v176.py", []), ("build_full_provenance_v176.py", []), ("export_passage_preteach_v176.py", []),
    ("quality_audit_v176.py", []), ("content_quality_audit_v176.py", []), ("remediation_queue_v176.py", []),
    ("review_trail_v176.py", []), ("passages_audit_v176.py", []), ("holdout_eval_v176.py", []),
    ("cat_eval_v176.py", []), ("efficacy_sim_v176.py", []), ("ai_human_sim_review_v176.py", []),
    ("registration_stats_v176.py", []), ("make_human_review_kit_v176.py", []), ("teacher_pack_review_v176.py", []),
    ("teacher_workflow_walkthrough_v176.py", []), ("ai_expert_panel_v176.py", []),
]
STEPS_V177 = [
    ("lexical_metadata_audit_v177.py", []), ("grade_depth_profile_v177.py", []), ("priority_gap_queue_v177.py", []),
    ("content_lint_v177.py", []), ("decodability_audit_v177.py", []), ("human_evidence_kit_v177.py", []),
    ("analyze_teacher_review_v177.py", []), ("build_review_status_v177.py", []),
]
STEPS_DIST = [("export_data_contract_v140.py", []), ("export_stage_packs_v154.py", [])]
STEPS_REPORT = [("project_health_v177.py", []), ("doc_consistency_v177.py", []), ("history_guard_v177.py", [])]


def run(script: str, env: dict[str, str]) -> None:
    cmd = [PYTHON, str(ROOT / "scripts" / script)]
    print(f"\n>>> {script}", flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL)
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
    steps = list(STEPS_CORE) + list(STEPS_V177)
    if args.skip_dist:
        steps += [s for s in STEPS_REPORT if s[0] != "doc_consistency_v177.py"]
    else:
        steps += STEPS_DIST + STEPS_REPORT
    for script, _ in steps:
        run(script, env)
    print("\nrebuild_v177: ALL STEPS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())