"""CI 基线回归检查（v1.32 起完全使用自有词频画像，不依赖 wordfreq）。

用法（仓库根目录）：
    PYTHONPATH=src python scripts/check_baseline.py

阈值基于 v1.31 自有词频实测值留出安全边际，拦截：
  - 权重/规则/聚合被误改导致排序或精确率大幅下降
  - 自动标注器（保守弃权规则）或留出集表现异常退化
  - 锚点/留出词表被破坏（重复、越界、阶段缺失）
  - 默认路径意外回退到第三方词频（wordfreq）

本脚本刻意不导入 wordfreq；若环境中未安装 wordfreq，仍应全部通过。
"""

from __future__ import annotations

import os
import sys

from cijie.benchmark import evaluate_anchor, evaluate_autolabel
from cijie.lexicon import validate_lexicon_file


def _find_lexicon(name: str) -> str:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "data", name)


class Checker:
    def __init__(self) -> None:
        self.failures = []

    def check(self, name: str, ok: bool, detail: str) -> None:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
        if not ok:
            self.failures.append(name)

    def at_least(self, name: str, value: float, threshold: float) -> None:
        self.check(name, value >= threshold, f"{value:.4f} >= {threshold:.4f}")

    def at_most(self, name: str, value: float, threshold: float) -> None:
        self.check(name, value <= threshold, f"{value:.4f} <= {threshold:.4f}")


def main() -> int:
    c = Checker()

    # 默认路径必须使用项目自有词频，而不是第三方词频库。
    probe = evaluate_anchor(_find_lexicon("anchor_lexicon.tsv"), use_wordfreq=None, auto_annotate=False)
    c.check(
        "frequency/default_is_own_profile",
        probe["frequency_source"] == "cijie-original-frequency-1.2",
        str(probe["frequency_source"]),
    )
    c.check("frequency/wordfreq_not_used", probe["wordfreq_used"] is False, str(probe["wordfreq_used"]))

    for name, expected in (("anchor_lexicon.tsv", 150), ("holdout_lexicon.tsv", 60)):
        path = _find_lexicon(name)
        res = validate_lexicon_file(path)
        c.check(
            f"lexicon/{name}",
            res["ok"] and res["n_rows"] == expected and len(res["stage_counts"]) == 6,
            f"ok={res['ok']} rows={res['n_rows']} errors={len(res['errors'])}",
        )

    manual = evaluate_anchor(
        _find_lexicon("anchor_lexicon.tsv"), use_wordfreq=None, auto_annotate=False
    )
    c.at_least("anchor/manual/rho", manual["spearman_rho"], 0.95)
    c.at_least("anchor/manual/exact", manual["exact_accuracy"], 0.70)
    c.at_least("anchor/manual/adjacent", manual["adjacent_accuracy"], 0.98)
    c.check(
        "anchor/manual/stage_means_strictly_increasing",
        manual["stage_means_strictly_increasing"],
        str(manual["stage_means_strictly_increasing"]),
    )

    auto = evaluate_anchor(
        _find_lexicon("anchor_lexicon.tsv"), use_wordfreq=None, auto_annotate=True
    )
    c.at_least("anchor/auto/rho", auto["spearman_rho"], 0.82)
    c.at_least("anchor/auto/exact", auto["exact_accuracy"], 0.45)
    c.at_least("anchor/auto/adjacent", auto["adjacent_accuracy"], 0.80)

    hold = evaluate_anchor(
        _find_lexicon("holdout_lexicon.tsv"), use_wordfreq=None, auto_annotate=False
    )
    c.at_least("holdout/manual/rho", hold["spearman_rho"], 0.94)
    c.at_least("holdout/manual/exact", hold["exact_accuracy"], 0.58)
    c.at_least("holdout/manual/adjacent", hold["adjacent_accuracy"], 0.97)
    c.check(
        "holdout/manual/stage_means_strictly_increasing",
        hold["stage_means_strictly_increasing"],
        str(hold["stage_means_strictly_increasing"]),
    )

    hold_auto = evaluate_anchor(
        _find_lexicon("holdout_lexicon.tsv"), use_wordfreq=None, auto_annotate=True
    )
    c.at_least("holdout/auto/rho", hold_auto["spearman_rho"], 0.82)
    c.at_least("holdout/auto/exact", hold_auto["exact_accuracy"], 0.45)
    c.at_least("holdout/auto/adjacent", hold_auto["adjacent_accuracy"], 0.85)

    lbl = evaluate_autolabel(_find_lexicon("anchor_lexicon.tsv"), use_wordfreq=None)
    c.at_least("autolabel/pos_coverage", lbl["pos"]["coverage"], 0.90)
    c.at_least("autolabel/pos_accuracy", lbl["pos"]["accuracy"], 0.85)
    c.at_least("autolabel/register_coverage", lbl["register"]["coverage"], 0.55)
    c.at_least("autolabel/register_accuracy", lbl["register"]["accuracy"], 0.65)
    c.at_most("autolabel/concreteness_mae", lbl["concreteness"]["mae"], 1.15)

    if c.failures:
        print(f"\n基线检查失败：{len(c.failures)} 项 → {', '.join(c.failures)}")
        return 1
    print("\n全部基线检查通过（自有词频路径，无 wordfreq）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())