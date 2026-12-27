"""v1.71 学习增益实验模拟（synthetic）：处理组/对照组 pre-post-delayed 分析演示。

输出：
- reports/v1.18/efficacy_trial_sim_v171.json
- reports/v1.18/efficacy_trial_sim_v171.md
- reports/v1.18/efficacy_trial_sim_v171.tsv（合成演示数据，明确标注 synthetic=true）
"""
from __future__ import annotations

import json
from pathlib import Path

from cijie.efficacy_v169 import (
    analyze_learning_trial,
    simulate_and_analyze,
    simulate_learning_trial,
    write_trial_tsv,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "v1.18" / "efficacy_trial_sim_v171.json"
OUT_MD = ROOT / "reports" / "v1.18" / "efficacy_trial_sim_v171.md"
OUT_TSV = ROOT / "reports" / "v1.18" / "efficacy_trial_sim_v171.tsv"


def main() -> int:
    rows = simulate_learning_trial(n_per_group=120, treatment_gain=7.0, control_gain=2.0,
                                   retention_bonus=3.0, attrition=0.06, seed=20261269)
    write_trial_tsv(rows, OUT_TSV)
    report = simulate_and_analyze(n_per_group=120, treatment_gain=7.0, control_gain=2.0,
                                  retention_bonus=3.0, attrition=0.06, seed=20261269)
    # 保护性自检：真实队列未确认时不得输出真实证据
    guard = analyze_learning_trial(rows, data_origin="real", attested=False)
    report["real_data_guard_check"] = {
        "ok": guard.get("ok"),
        "error": guard.get("error"),
        "real_evidence": guard.get("real_evidence"),
        "note": "验证未确认的真实队列请求会被拒绝；合成数据标注为 synthetic_demo。",
    }
    report["files"] = {
        "synthetic_trial_tsv": "reports/v1.18/efficacy_trial_sim_v171.tsv",
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    p = report["primary"]
    s = report["sample"]
    g = report["groups"]
    lines = [
        "# v1.71 学习增益实验模拟报告（synthetic）",
        "",
        "- 性质：**合成演示**，`synthetic=true`、`human_data=false`、`real_evidence=false`。",
        f"- 样本：处理组 {s['n_treatment']}，对照组 {s['n_control']}；延时后测可用 {s['n_delayed_available']} 人（缺失率 {s['delayed_missing_rate']}）。",
        f"- 处理组前测/后测均值：{g['treatment']['pre_mean']} → {g['treatment']['post_mean']}；对照组：{g['control']['pre_mean']} → {g['control']['post_mean']}。",
        "",
        "| 指标 | 结果 |",
        "|---|---:|",
        f"| 组间增益差（处理−对照） | {p['gain_diff_treatment_minus_control']} 分 |",
        f"| 增益差 bootstrap 95% CI | {p['gain_diff_bootstrap_ci95']} |",
        f"| 增益 Cohen's d | {p['cohen_d_gain']} |",
        f"| 调整后组间后测差（以 pre 为协变量近似） | {p['adjusted_post_diff']} 分 |",
        f"| 延时保持增益差（delayed−post） | {report['retention']['retention_gain_diff']} 分 |",
        "",
        f"- 校准护栏：`eligible={report['calibration_gate_demo']['eligible']}`，原因 `{report['calibration_gate_demo']['reasons']}`。",
        f"- 真实数据护栏自检：`ok={report['real_data_guard_check']['ok']}`，`{report['real_data_guard_check']['error']}`。",
        "",
        "> 结论：数值只能说明分析管线可运行、合成设计下处理组相对对照组提升更多；**不能**当作真实教学效果、产品宣传或论文证据。真实试点必须使用已获伦理审批、监护人同意与预注册的真实匿名数据。",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "sample": report["sample"],
        "primary": report["primary"],
        "retention": report["retention"],
        "gate_eligible": report["calibration_gate_demo"]["eligible"],
        "guard_ok": report["real_data_guard_check"]["ok"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
