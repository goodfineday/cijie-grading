"""CI 输出断言：跨平台校验嵌套 CV、诊断与模拟报告的基本性质。"""

from __future__ import annotations

import json
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: python scripts/ci_assert.py <nested|diagnostics|simulation> <json>")
        return 2
    kind, path = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    if kind == "nested":
        nc = d["nested_cv"]
        assert nc["k"] == 5 and len(nc["folds"]) == 5
        assert nc["nested"]["pooled_exact_accuracy"] >= 0.65, nc["nested"]
        assert nc["nested"]["pooled_adjacent_accuracy"] >= 0.95, nc["nested"]
        assert "paired_bootstrap" in nc
        assert "repeated_nested_cv" in d
        print("nested OK:", nc["nested"])
    elif kind == "diagnostics":
        ds = d["dimension_structure"]
        assert len(ds["vif"]) >= 5, ds["vif"]
        assert all(v >= 1.0 for v in ds["vif"].values()), ds["vif"]
        assert d["ablation"]["full"]["exact_accuracy"] >= 0.70, d["ablation"]["full"]
        assert "core_5d_no_M" in d["model_variants"]["variants"]
        assert "subgroup_fairness" in d
        assert d["model_variants"]["variants"]["full_6d"]["metrics"]["exact_accuracy"] >= 0.70
        pc = d["stage_probability_calibration"]
        assert "calibrated_oof" in pc
        assert pc["calibrated_oof"]["top_label_ece"] <= 0.15, pc["calibrated_oof"]
        print("diagnostics OK:", d["ablation"]["full"])
    elif kind == "simulation":
        assert d["algorithm_version"] == "CGF-1.4"
        assert d["rasch"]["converged_reps"] == d["rasch"]["n_reps"]
        assert d["rasch"]["mean_difficulty_rho"] >= 0.85, d["rasch"]
        assert d["dif_null"]["target_item_C_rate"] <= 0.10, d["dif_null"]
        assert d["dif_signal"]["target_item_C_rate"] >= 0.80, d["dif_signal"]
        assert d["bt"]["ci95_coverage"] >= 0.70, d["bt"]
        assert d["irr"]["mean_icc_2_1"] >= 0.60, d["irr"]
        print("simulation OK:", d["rasch"])
    else:
        print("unknown kind:", kind)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())