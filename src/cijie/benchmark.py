"""锚点基准测试：衡量算法与人工六阶标注的一致性。"""

from __future__ import annotations

from collections import OrderedDict
from typing import Any, Dict, List, Optional

from .calibration import classify_with_boundaries, spearman
from .lexicon import load_anchor_lexicon
from .scoring import analyze
from .stages import BOUNDARIES

STAGE_CODES = ("S1", "S2", "S3", "S4", "S5", "S6")


def wordfreq_available() -> bool:
    try:
        import wordfreq  # noqa: F401

        return True
    except Exception:
        return False


def _zipf_provider():
    try:
        from wordfreq import zipf_frequency
    except Exception as exc:  # pragma: no cover - 环境相关
        raise RuntimeError(
            "未安装 wordfreq。可运行 `pip install wordfreq`，或不加 --use-wordfreq 使用降级模式。"
        ) from exc
    return lambda word: zipf_frequency(word, "en")


def evaluate_anchor(
    lexicon_path: Optional[str] = None,
    use_wordfreq: Optional[bool] = None,
) -> Dict[str, Any]:
    """在原创锚点词表上评估算法。

    use_wordfreq:
        None  → 若环境已安装 wordfreq 则自动启用（补充 F 维度）
        True  → 强制启用（未安装则报错）
        False → 不启用，仅用 IPA + 标注维度
    """
    if use_wordfreq is None:
        use_wordfreq = wordfreq_available()
    zipf_fn = _zipf_provider() if use_wordfreq else None

    entries = load_anchor_lexicon(lexicon_path)
    records: List[Dict[str, Any]] = []
    for e in entries:
        kwargs = e.to_kwargs()
        if zipf_fn is not None:
            kwargs["zipf"] = zipf_fn(e.word)
        res = analyze(e.word, **kwargs)
        records.append(
            {
                "word": e.word,
                "expect_stage": e.expect_stage,
                "expect_level": int(e.expect_stage[1:]),
                "cji": res["cji"],
                "pred_stage": res["stage"]["code"],
                "pred_level": res["stage"]["level"],
                "evidence_ratio": res["evidence_ratio"],
            }
        )

    stages: "OrderedDict[str, List[float]]" = OrderedDict((c, []) for c in STAGE_CODES)
    for r in records:
        stages[r["expect_stage"]].append(r["cji"])

    stage_stats: Dict[str, Dict[str, float]] = {}
    for code, vals in stages.items():
        xs = sorted(vals)
        n = len(xs)
        mid = n // 2
        med = xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2.0
        stage_stats[code] = {
            "n": n,
            "mean": round(sum(xs) / n, 2),
            "median": round(med, 2),
            "min": round(xs[0], 2),
            "max": round(xs[-1], 2),
        }

    means = [stage_stats[c]["mean"] for c in STAGE_CODES]
    strictly_increasing = all(means[i] < means[i + 1] for i in range(5))

    exact = sum(1 for r in records if r["expect_level"] == r["pred_level"])
    adjacent = sum(1 for r in records if abs(r["expect_level"] - r["pred_level"]) <= 1)
    n = len(records)

    confusion: Dict[str, Dict[str, int]] = {
        c: {p: 0 for p in STAGE_CODES} for c in STAGE_CODES
    }
    for r in records:
        confusion[r["expect_stage"]][r["pred_stage"]] += 1

    # 用冻结边界重新分类，检验与 STAGES 边界一致
    boundary_predictions = [
        f"S{classify_with_boundaries(r['cji'], BOUNDARIES)}" for r in records
    ]
    boundary_consistent = all(
        boundary_predictions[i] == records[i]["pred_stage"] for i in range(n)
    )

    rho = spearman(
        [r["expect_level"] for r in records], [r["cji"] for r in records]
    )

    return {
        "n": n,
        "wordfreq_used": bool(use_wordfreq),
        "boundaries": list(BOUNDARIES),
        "stage_stats": stage_stats,
        "stage_means_strictly_increasing": strictly_increasing,
        "spearman_rho": round(rho, 4),
        "exact_accuracy": round(exact / n, 4),
        "adjacent_accuracy": round(adjacent / n, 4),
        "boundary_consistent": boundary_consistent,
        "confusion_matrix": confusion,
        "errors": [
            {
                "word": r["word"],
                "expect": r["expect_stage"],
                "pred": r["pred_stage"],
                "cji": r["cji"],
            }
            for r in records
            if r["expect_level"] != r["pred_level"]
        ],
    }


def format_report(result: Dict[str, Any]) -> str:
    lines = []
    lines.append("词阶 CiJie · 锚点基准报告")
    lines.append(f"样本量：{result['n']} 词（每阶 25 词，原创人工标注）")
    lines.append(
        "词频来源：" + ("wordfreq（启用 F 维度）" if result["wordfreq_used"] else "未启用（无 F 维度）")
    )
    lines.append(f"冻结边界：{result['boundaries']}")
    lines.append("")
    lines.append("各阶 CJI 分布：")
    lines.append("  阶段     n    均值    中位数    最小    最大")
    for code, st in result["stage_stats"].items():
        lines.append(
            f"  {code:4s} {st['n']:4d}  {st['mean']:6.2f}  {st['median']:6.2f}  "
            f"{st['min']:6.2f}  {st['max']:6.2f}"
        )
    lines.append("")
    lines.append(f"Spearman ρ：{result['spearman_rho']:.4f}")
    lines.append(
        f"精确命中：{result['exact_accuracy'] * 100:.1f}%　"
        f"相邻阶以内：{result['adjacent_accuracy'] * 100:.1f}%"
    )
    lines.append(
        f"各阶均值严格递增：{'是' if result['stage_means_strictly_increasing'] else '否'}　"
        f"边界一致性：{'是' if result['boundary_consistent'] else '否'}"
    )
    lines.append("")
    lines.append("混淆矩阵（行=人工锚点，列=算法预测）：")
    header = "        " + "".join(f"{c:>5s}" for c in STAGE_CODES)
    lines.append(header)
    for code in STAGE_CODES:
        row = result["confusion_matrix"][code]
        lines.append(f"  {code:4s}  " + "".join(f"{row[c]:5d}" for c in STAGE_CODES))
    if result["errors"]:
        lines.append("")
        lines.append(f"非精确命中的词（{len(result['errors'])} 个）：")
        for e in result["errors"]:
            lines.append(
                f"  {e['word']:<15s} 人工 {e['expect']} → 预测 {e['pred']}（CJI={e['cji']:.1f}）"
            )
    return "\n".join(lines)