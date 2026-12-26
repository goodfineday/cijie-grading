"""v1.67 效度管线自检：AI 模拟学生作答 → Rasch / 2PL / 信度 / DIF。

严格声明：
- 本脚本生成的是 **AI 模拟学生作答**（synthetic_demo），不是真人数据，不构成真实效度证据；
- 仅用于在没有真人样本时跑通并验证工具链（Rasch、2PL MML-EM、Cronbach α、分半信度、MH-DIF）；
- 输出报告强制 synthetic=true / human_data=false / real_evidence=false。

真实试点仍请使用 `cijie pilot init` 生成空白采集包，收集真人匿名作答后运行
`cijie pilot analyze --cohort real --attest-real`。
"""
from __future__ import annotations

import csv
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.calibration import spearman  # noqa: E402
from cijie.efficacy import analyze_responses  # noqa: E402
from cijie.feedback import build_response_matrices  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset  # noqa: E402
from cijie.psychometrics_v167 import (  # noqa: E402
    cronbach_alpha,
    fit_2pl_mml,
    mantel_haenszel_dif,
    split_half_reliability,
)
from cijie.sdk import _rows  # noqa: E402

SEED = 20261227
N_PERSONS = 300
N_ITEMS = 100
N_DIF_ITEMS = 3
DIF_SHIFT = 1.0
OUT_DIR = ROOT / "out" / "v167_validation"
REPORT_DIR = ROOT / "reports" / "v1.18"
RAW_CSV = OUT_DIR / "simulated_responses.csv"
REPORT_JSON = REPORT_DIR / "validity_study_v167.json"
REPORT_MD = REPORT_DIR / "validity_study_v167.md"
IRT_TSV = REPORT_DIR / "validity_study_v167_2pl.tsv"
DIF_TSV = REPORT_DIR / "validity_study_v167_dif.tsv"


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _pearson(x: Sequence[float], y: Sequence[float]) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def select_items(seed: int) -> List[Dict[str, Any]]:
    preset = "junior_core"
    rows = select_school_preset(list(_rows()), preset)
    rng = random.Random(seed)
    ordered = sorted(rows, key=lambda r: (float(r.get("cji", 0)), str(r.get("word", ""))))
    n = len(ordered)
    strata = [ordered[i * n // 4:(i + 1) * n // 4] for i in range(4)]
    per = N_ITEMS // 4
    picked: List[Mapping[str, str]] = []
    for s in strata:
        picked.extend(rng.sample(list(s), per))
    assert len(picked) == N_ITEMS
    all_cji = [float(r.get("cji", 0)) for r in rows]
    mu = sum(all_cji) / len(all_cji)
    sd = math.sqrt(sum((x - mu) ** 2 for x in all_cji) / (len(all_cji) - 1)) or 1.0
    out: List[Dict[str, Any]] = []
    for idx, r in enumerate(sorted(picked, key=lambda x: (float(x.get("cji", 0)), str(x.get("word", ""))))):
        cji = float(r.get("cji", 0))
        z = (cji - mu) / sd
        b_true = max(-2.2, min(2.2, 1.8 * z))
        a_true = max(0.6, min(2.0, math.exp(rng.gauss(0.0, 0.25))))
        out.append({
            "item_id": str(r.get("word", "")).strip().lower(),
            "word": str(r.get("word", "")).strip().lower(),
            "cji": round(cji, 4),
            "gai": r.get("gai"),
            "zipf": r.get("zipf"),
            "grade_band": r.get("grade_band", ""),
            "true_discrimination": round(a_true, 4),
            "true_difficulty": round(b_true, 4),
        })
    return out


def simulate(items: List[Dict[str, Any]], rng: random.Random) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    # 选取中等难度、区分度较好的 3 个题项注入 DIF，使管线灵敏度检查不受极端题项干扰
    candidates = [i for i, it in enumerate(items) if -0.9 <= it["true_difficulty"] <= 0.9 and it["true_discrimination"] >= 1.0]
    if len(candidates) < N_DIF_ITEMS:
        candidates = list(range(len(items)))
    step = max(1, len(candidates) // N_DIF_ITEMS)
    injected_idx = {candidates[min(len(candidates) - 1, step * k + step // 2)] for k in range(N_DIF_ITEMS)}
    persons: Dict[str, Dict[str, Any]] = {}
    for j in range(N_PERSONS):
        pid = f"s{j+1:03d}"
        group = "A" if j % 2 == 0 else "B"
        persons[pid] = {
            "participant_id": pid,
            "group": group,
            "grade": "junior2",
            "true_theta": round(rng.gauss(0.0, 1.0), 4),
        }
    rows: List[Dict[str, Any]] = []
    for j in range(N_PERSONS):
        pid = f"s{j+1:03d}"
        p = persons[pid]
        for i, it in enumerate(items):
            logit = it["true_discrimination"] * (p["true_theta"] - it["true_difficulty"])
            if p["group"] == "B" and i in injected_idx:
                logit += DIF_SHIFT
            y = 1 if rng.random() < _sigmoid(logit) else 0
            rows.append({"participant_id": pid, "item_id": it["item_id"], "correct": y, "group": p["group"], "grade": p["grade"]})
    persons["_injected_dif_indices"] = {"indices": sorted(injected_idx), "shift_logit_group_B": DIF_SHIFT,
                                       "item_ids": [items[i]["item_id"] for i in sorted(injected_idx)]}
    return rows, persons


def main() -> int:
    rng = random.Random(SEED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    items = select_items(SEED)
    rows, persons_meta = simulate(items, rng)
    injected = persons_meta.pop("_injected_dif_indices")

    with RAW_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["participant_id", "item_id", "correct", "group", "grade"])
        w.writeheader()
        w.writerows(rows)

    # 1) 既有 Rasch / 效标相关管线（synthetic_demo）
    lex_path = SRC / "cijie" / "data" / "cijie_lexicon.tsv"
    lex: Dict[str, Dict[str, float]] = {}
    with lex_path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            word = str(r.get("word", "")).strip().lower()
            rec = {}
            for k in ("cji", "gai", "zipf"):
                try:
                    rec[k] = float(r.get(k, ""))
                except (TypeError, ValueError):
                    pass
            lex[word] = rec
    rasch_report = analyze_responses(rows, lex, cohort="synthetic_demo", attested=False, min_matched=20)
    assert rasch_report.get("data_origin") == "synthetic_demo" and rasch_report.get("synthetic") is True
    assert rasch_report.get("real_evidence") is False and rasch_report.get("human_data") is False

    # 2) 矩阵与信度
    participants, item_names, matrix = build_response_matrices(rows)
    groups = [persons_meta[pid]["group"] for pid in participants]
    alpha = cronbach_alpha(matrix)
    split_half = split_half_reliability(matrix)
    complete = sum(1 for r in matrix if all(x is not None for x in r))

    # 3) 2PL MML-EM
    irt = fit_2pl_mml(matrix, item_names=item_names, person_names=participants, n_quad=9, max_iter=30, tol=2e-4)
    true_by_id = {it["item_id"]: it for it in items}
    est_by_id = {x["item_id"]: x for x in irt["item_parameters"]}
    b_true = [true_by_id[w]["true_difficulty"] for w in item_names]
    b_est = [est_by_id[w]["difficulty"] for w in item_names]
    a_true = [true_by_id[w]["true_discrimination"] for w in item_names]
    a_est = [est_by_id[w]["discrimination"] for w in item_names]
    recovery = {
        "difficulty_pearson": round(_pearson(b_true, b_est), 4),
        "difficulty_spearman": round(spearman(b_true, b_est) or 0.0, 4),
        "difficulty_rmse": round(math.sqrt(sum((x - y) ** 2 for x, y in zip(b_true, b_est)) / len(b_true)), 4),
        "discrimination_pearson": round(_pearson(a_true, a_est), 4),
        "discrimination_spearman": round(spearman(a_true, a_est) or 0.0, 4),
        "discrimination_rmse": round(math.sqrt(sum((x - y) ** 2 for x, y in zip(a_true, a_est)) / len(a_true)), 4),
        "note": "恢复度仅针对模拟真值，用于验证估计器实现；不代表真实学生数据上的参数精度。",
    }

    # 4) DIF：MH
    dif = mantel_haenszel_dif(matrix, groups, item_names=item_names, n_strata=10)
    injected_ids = set(injected["item_ids"])
    detected_ids = {x["item_id"] for x in dif["flagged_items"]}
    dif_sensitivity = {
        "injected_items": sorted(injected_ids),
        "injected_shift_logit_group_B": DIF_SHIFT,
        "detected_items_B_or_C": sorted(detected_ids),
        "true_positive_injected_detected": sorted(injected_ids & detected_ids),
        "true_positive_count": len(injected_ids & detected_ids),
        "false_positive_count": len(detected_ids - injected_ids),
        "note": f"注入 3 个题项的组 B 优势（+{DIF_SHIFT} logit），用于检验 MH-DIF 管线灵敏度；不是真人 DIF 证据。",
    }

    # 5) 写 TSV（逐题聚合，全为模拟数据）
    with IRT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["item_id", "true_discrimination", "true_difficulty", "discrimination", "difficulty",
                  "alpha_se", "difficulty_se", "n_obs", "p_correct", "rasch_difficulty"]
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        rasch_by_id = {x["item_id"]: x for x in rasch_report.get("item_table", [])}
        for x in irt["item_parameters"]:
            t = true_by_id.get(x["item_id"], {})
            r = rasch_by_id.get(x["item_id"], {})
            w.writerow({
                "item_id": x["item_id"],
                "true_discrimination": t.get("true_discrimination"),
                "true_difficulty": t.get("true_difficulty"),
                "discrimination": x["discrimination"],
                "difficulty": x["difficulty"],
                "alpha_se": x["alpha_se"],
                "difficulty_se": x["difficulty_se"],
                "n_obs": x["n_obs"],
                "p_correct": x["p_correct"],
                "rasch_difficulty": r.get("rasch_difficulty"),
            })
    with DIF_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["item_id", "injected_dif", "mh_odds_ratio", "delta_mh", "cmh_chi2", "p_value", "ets_class"]
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for x in dif["items"]:
            w.writerow({
                "item_id": x["item_id"],
                "injected_dif": x["item_id"] in injected_ids,
                "mh_odds_ratio": x["mh_odds_ratio"],
                "delta_mh": x["delta_mh"],
                "cmh_chi2": x["cmh_chi2"],
                "p_value": x["p_value"],
                "ets_class": x["ets_class"],
            })

    # 6) 总体报告
    n_resp = len(rows)
    n_correct = sum(r["correct"] for r in rows)
    summary = {
        "version": "1.67.0",
        "framework": "CiJie-Validity-Simulation-v1.67",
        "data_origin": "synthetic_demo",
        "synthetic": True,
        "human_data": False,
        "real_evidence": False,
        "disclaimer": "本报告全部基于 AI 模拟学生作答（synthetic_demo），仅用于验证 Rasch/2PL/信度/DIF 工具管线可运行；不得作为真实效度、教学增益或公平性证据，也不得冒充真人数据。",
        "simulation": {
            "seed": SEED,
            "preset": "junior_core",
            "preset_label": SCHOOL_PRESETS["junior_core"].get("label"),
            "n_persons": N_PERSONS,
            "n_items": N_ITEMS,
            "n_responses": n_resp,
            "mean_p_correct": round(n_correct / n_resp, 4),
            "groups": {"A": N_PERSONS // 2, "B": N_PERSONS // 2},
            "generative_model": "theta~N(0,1); b=clip(1.8*z(CJI),±2.2); a=exp(N(0,0.25^2)) clipped [0.6,2.0]; 2PL + injected DIF on 3 items for group B",
            "injected_dif": injected,
            "raw_log_policy": "原始模拟日志写入 out/v167_validation/simulated_responses.csv（未入 Git，可由本脚本确定性复现）",
            "raw_log_sha256_note": "未纳入版本库；仅聚合报告入库",
        },
        "sample": {
            "n_participants": len(participants),
            "n_items": len(item_names),
            "n_responses": n_resp,
            "n_complete_participants": complete,
            "sample_adequacy": (rasch_report.get("sample") or {}).get("sample_adequacy"),
        },
        "rasch": {
            "converged": (rasch_report.get("rasch") or {}).get("converged"),
            "active_items": (rasch_report.get("sample") or {}).get("n_active_items"),
            "active_participants": (rasch_report.get("sample") or {}).get("n_active_participants"),
            "item_separation_reliability": (rasch_report.get("rasch") or {}).get("item_separation_reliability"),
            "person_separation_reliability": (rasch_report.get("rasch") or {}).get("person_separation_reliability"),
            "spearman_rasch_vs_cji": (rasch_report.get("validity") or {}).get("spearman_rasch_vs_cji"),
            "spearman_rasch_vs_cji_ci95": (rasch_report.get("validity") or {}).get("spearman_rasch_vs_cji_ci95"),
            "spearman_rasch_vs_gai": (rasch_report.get("validity") or {}).get("spearman_rasch_vs_gai"),
            "spearman_rasch_vs_zipf": (rasch_report.get("validity") or {}).get("spearman_rasch_vs_zipf"),
            "n_matched": (rasch_report.get("validity") or {}).get("n_matched"),
            "note": "Rasch 结果同样来自 simulated_demo，仅验证管线；ρ 仅表示模拟生成机制下的排序一致性。",
        },
        "reliability": {
            "cronbach_alpha": alpha,
            "split_half": split_half,
            "n_complete_participants": complete,
        },
        "irt_2pl": {
            "model": irt["model"],
            "converged": irt["converged"],
            "iterations": irt["iterations"],
            "n_quad": irt["n_quad"],
            "discrimination_summary": irt["discrimination_summary"],
            "recovery_vs_simulation_truth": recovery,
            "note": irt["note"],
        },
        "dif": {
            "method": dif["method"],
            "n_strata": dif["n_strata"],
            "flagged_count": dif["flagged_count"],
            "flagged_items": dif["flagged_items"],
            "sensitivity_check": dif_sensitivity,
            "caveat": dif["caveat"],
        },
    }
    REPORT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# 词阶 CiJie v1.67 效度管线自检报告（AI 模拟学生作答）",
        "",
        "> **重要声明**：本报告使用 `synthetic_demo`（AI 模拟学生作答），`synthetic=true / human_data=false / real_evidence=false`。仅用于验证 Rasch、2PL、信度与 DIF 工具链可运行，**不是**真人试点或真实效度证据，不得用于对外宣称真人验证。",
        "",
        f"- 模拟设计：`junior_core` 预设抽 {N_ITEMS} 词 × {N_PERSONS} 名模拟学生 = {n_resp} 条作答；随机种子 {SEED}；两组各 {N_PERSONS//2} 人。",
        f"- 生成机制：θ~N(0,1)，b=clip(1.8·z(CJI), ±2.2)，a=exp(N(0,0.25²)) 截断 [0.6, 2.0]；题项 {', '.join(injected['item_ids'])} 对 B 组注入 +{DIF_SHIFT} logit 的 DIF 用于检验管线灵敏度。",
        "",
        "## 1. Rasch 1PL 与效标相关（已有管线）",
        f"- 样本充分性：`{summary['sample']['sample_adequacy']}`（模拟数据为 pilot 级工具自检）。",
        f"- Rasch 收敛：{summary['rasch']['converged']}；有效题项 {summary['rasch']['active_items']}；有效被试 {summary['rasch']['active_participants']}。",
        f"- 题项分离信度：{summary['rasch']['item_separation_reliability']}；被试分离信度：{summary['rasch']['person_separation_reliability']}。",
        f"- Spearman ρ(Rasch, CJI) = {summary['rasch']['spearman_rasch_vs_cji']}，95% CI {summary['rasch']['spearman_rasch_vs_cji_ci95']}（仅模拟机制下）。",
        f"- Spearman ρ(Rasch, GAI) = {summary['rasch']['spearman_rasch_vs_gai']}；ρ(Rasch, Zipf) = {summary['rasch']['spearman_rasch_vs_zipf']}。",
        "",
        "## 2. 信度（完整作答矩阵）",
        f"- Cronbach α = {alpha}；分半信度：{split_half}；完整作答人数 {complete}。",
        "",
        "## 3. 2PL MML-EM（v1.67 新增）",
        f"- 收敛：{irt['converged']}（迭代 {irt['iterations']} 次，求积节点 {irt['n_quad']}）。",
        f"- 区分度 a：均值 {irt['discrimination_summary']['mean']}，范围 [{irt['discrimination_summary']['min']}, {irt['discrimination_summary']['max']}]。",
        f"- 恢复模拟真值：难度 ρ={recovery['difficulty_spearman']}, r={recovery['difficulty_pearson']}, RMSE={recovery['difficulty_rmse']}；区分度 ρ={recovery['discrimination_spearman']}, r={recovery['discrimination_pearson']}, RMSE={recovery['discrimination_rmse']}。",
        "- 说明：恢复度仅针对模拟真值，检验估计器实现正确；不代表真人在家标定的参数精度。逐题结果见 `validity_study_v167_2pl.tsv`。",
        "",
        "## 4. Mantel-Haenszel DIF 筛查（v1.67 新增）",
        f"- 注入 DIF 题项：{', '.join(sorted(injected_ids))}；检出 B/C 级题项 {dif['flagged_count']} 个：{', '.join(sorted(detected_ids)) or '无'}。",
        f"- 注入题项命中 {dif_sensitivity['true_positive_count']}/{len(injected_ids)}；非注入误报 {dif_sensitivity['false_positive_count']} 个。",
        "- 说明：此处的“命中”仅是已知注入效应的管线灵敏度测试，不是真人群体公平性证据；逐题结果见 `validity_study_v167_dif.tsv`。",
        "",
        "## 5. 真实效度下一步",
        "- 使用 `cijie pilot init --preset junior_core --participants 50 --items 100` 生成空白采集包；",
        "- 取得监护人/学校知情同意后收集匿名真人作答；",
        "- 运行 `cijie pilot analyze --input responses.csv --out reports/pilot --cohort real --attest-real`，届时才会生成 `data_origin=real`、`real_evidence=true` 的报告。",
        "",
    ]
    REPORT_MD.write_text("\n".join(md), encoding="utf-8")

    # 7) 既有 CLI 冒烟（synthetic_demo 必须标明）
    pilot_out = OUT_DIR / "pilot_run"
    cmd = [sys.executable, "-m", "cijie", "pilot", "analyze", "--input", str(RAW_CSV), "--out", str(pilot_out), "--cohort", "synthetic_demo"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    cli_ok = proc.returncode == 0 and (pilot_out / "real_efficacy_report.json").exists()
    print(json.dumps({
        "cli_ok": cli_ok, "cli_returncode": proc.returncode,
        "rasch_rho": summary["rasch"]["spearman_rasch_vs_cji"],
        "alpha": alpha, "irt_converged": irt["converged"], "irt_iterations": irt["iterations"],
        "a_summary": irt["discrimination_summary"], "recovery": recovery,
        "dif_flagged": dif["flagged_count"], "dif_detected": sorted(detected_ids),
        "dif_injected": sorted(injected_ids), "dif_tp": dif_sensitivity["true_positive_count"],
        "dif_fp": dif_sensitivity["false_positive_count"],
    }, ensure_ascii=False))
    if not cli_ok:
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())