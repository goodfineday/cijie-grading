"""v1.75 CAT 自适应测评模拟评价：CAT vs 20 题固定卷。

全部题项参数与作答均为确定性模拟，不代表真实校准或真实学生证据。
输出 reports/v1.18/cat_eval_v175.json 与同主题 Markdown 摘要。
"""
from __future__ import annotations

import json
from pathlib import Path

from cijie.cat_v169 import evaluate_cat_vs_fixed, make_bank
from cijie.psychometrics_v168 import calibration_gate

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "v1.18" / "cat_eval_v175.json"
OUT_MD = ROOT / "reports" / "v1.18" / "cat_eval_v175.md"


def main() -> int:
    bank = make_bank(120, seed=20261269)
    res = evaluate_cat_vs_fixed(
        bank["a_values"], bank["b_values"],
        n_persons=600, max_items=20, min_items=6, se_target=0.32,
        fixed_items=20, exposure_cap=0.25, seed=20261269,
    )
    gate = calibration_gate(
        data_origin="synthetic_demo", n_participants=600, n_items=bank["n_items"],
        ethics_approved=False, guardian_consent=False, human_review=False, pre_registered=False,
    )
    report = {
        "version": "1.75.0",
        "kind": "synthetic_cat_simulation",
        "synthetic": True,
        "human_data": False,
        "real_evidence": False,
        "bank": {
            "n_items": bank["n_items"],
            "seed": bank["seed"],
            "synthetic_parameters": True,
            "note": bank["note"],
        },
        "design": {
            "n_simulees": 600,
            "theta_distribution": "N(0,1) truncated to [-3,3]",
            "max_items": 20,
            "min_items": 6,
            "se_target": 0.32,
            "fixed_test_items": 20,
            "exposure_cap": 0.25,
            "seed": 20261269,
        },
        "results": res,
        "calibration_gate_demo": gate,
        "notes": [
            "题项参数为模拟值，非真实词项校准；结果仅用于验证 CAT 原型与评价管线。",
            "CAT 可在相同题量上下限内按标准误提前停止；固定卷用于同长度基线比较。",
            "若用于真实学生，必须使用真实校准参数、伦理审批、监护人同意与人工审校，并通过校准准入护栏。",
        ],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    cat, fix = res["cat"], res["fixed"]
    lines = [
        "# v1.75 CAT 自适应测评模拟评价（synthetic）",
        "",
        "- 性质：**模拟验证**，`synthetic=true`、`human_data=false`、`real_evidence=false`。",
        "- 题库：120 个模拟 2PL 题项（a 0.8–1.8，b -2.2–2.2）；受测者 600 名，θ ~ N(0,1)。",
        "- 设计：CAT 最多 20 题、最少 6 题、SE 目标 0.32、曝光上限 0.25；固定卷 20 题。",
        "",
        "| 指标 | CAT | 固定 20 题 |",
        "|---|---:|---:|",
        f"| RMSE | {cat['rmse']} | {fix['rmse']} |",
        f"| MAE | {cat['mae']} | {fix['mae']} |",
        f"| 偏差 | {cat['bias']} | {fix['bias']} |",
        f"| 平均后验 SE | {cat['mean_se']} | {fix['mean_se']} |",
        f"| 经验信度 | {cat['empirical_reliability']} | {fix['empirical_reliability']} |",
        f"| 95% CI 覆盖率 | {cat['ci95_coverage']} | {fix['ci95_coverage']} |",
        f"| 平均题数 | {cat['mean_items']} | 20 |",
        "",
        f"- CAT 停时分布：`{json.dumps(cat['stop_reason_counts'], ensure_ascii=False)}`。",
        f"- CAT 最大单题曝光占比：{res['exposure']['max_item_share']}；使用题项数：{res['exposure']['items_used']}/120。",
        f"- 校准护栏：`eligible={gate['eligible']}`，原因 `{gate['reasons']}`。",
        "",
        "> 结论：该模拟表明 CAT 原型可运行且能在部分受测者上提前达到 SE 目标；但模拟参数不代表真实词项，不能据此宣称真实测评效度。",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"cat": cat, "fixed": fix}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
