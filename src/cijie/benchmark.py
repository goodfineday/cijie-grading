"""基准测试：衡量算法与人工六阶标注的一致性，以及自动标注器的准确率。"""

from __future__ import annotations

from collections import Counter, OrderedDict
from typing import Any, Dict, List, Optional

from .autolabel import auto_annotate
from .calibration import classify_with_boundaries, spearman
from .frequency import OWN_FREQUENCY_PROFILE, own_zipf_provider
from .lexicon import load_anchor_lexicon
from .profiles import get_profile
from .scoring import ALGORITHM_VERSION, analyze

STAGE_CODES = ("S1", "S2", "S3", "S4", "S5", "S6")


def wordfreq_available() -> bool:
    try:
        import wordfreq  # noqa: F401

        return True
    except Exception:
        return False


def wordfreq_version() -> Optional[str]:
    try:
        from importlib import metadata

        return metadata.version("wordfreq")
    except Exception:
        return None


def _zipf_provider():
    try:
        from wordfreq import zipf_frequency
    except Exception as exc:  # pragma: no cover - 环境相关
        raise RuntimeError(
            "未安装 wordfreq。可运行 `pip install wordfreq`，或不加 --use-wordfreq 使用降级模式。"
        ) from exc
    return lambda word: zipf_frequency(word, "en")


def _resolve_zipf_provider(use_wordfreq: Optional[bool]):
    """解析词频来源。

    None  → 默认使用随包词库的自有词频画像（CiJie-Original-Frequency-1.0）
    True  → 显式启用可选 wordfreq 兼容路径（未安装则报错）
    False → 不使用词频（无 F 维度）
    """
    if use_wordfreq is None:
        return own_zipf_provider(), OWN_FREQUENCY_PROFILE.lower()
    if use_wordfreq:
        return _zipf_provider(), "wordfreq"
    return None, "none"


def evaluate_anchor(
    lexicon_path: Optional[str] = None,
    use_wordfreq: Optional[bool] = None,
    auto_annotate: bool = False,
    profile: str = "balanced",
) -> Dict[str, Any]:
    """在原创锚点词表上评估算法。

    use_wordfreq:
        None  → 默认使用随包词库的自有词频画像（不调用 wordfreq）
        True  → 强制启用 wordfreq 兼容路径（未安装则报错）
        False → 不启用（无 F 维度）
    auto_annotate:
        False → 手动模式：使用词表中的人工 IPA 与人工标注（六维完整）
        True  → 自动模式：不读 IPA/人工标注，只用单词 + 可选词频 + 自动标注器
    """
    zipf_fn, frequency_source = _resolve_zipf_provider(use_wordfreq)

    entries = load_anchor_lexicon(lexicon_path)
    records: List[Dict[str, Any]] = []
    for e in entries:
        if auto_annotate:
            kwargs: Dict[str, Any] = {"auto_annotate": True, "profile": profile}
            if zipf_fn is not None:
                kwargs["zipf"] = zipf_fn(e.word)
        else:
            kwargs = e.to_kwargs()
            if profile != "balanced":
                kwargs["profile"] = profile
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
                "confidence": res["confidence"],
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

    prof = get_profile(profile)
    boundaries = list(prof["boundaries"])  # type: ignore[arg-type]
    # 用画像冻结边界重新分类，检验与 STAGES 边界一致
    boundary_predictions = [
        f"S{classify_with_boundaries(r['cji'], boundaries)}" for r in records
    ]
    boundary_consistent = all(
        boundary_predictions[i] == records[i]["pred_stage"] for i in range(n)
    )

    rho = spearman(
        [r["expect_level"] for r in records], [r["cji"] for r in records]
    )
    conf_counts = Counter(r["confidence"] for r in records)

    return {
        "algorithm_version": ALGORITHM_VERSION,
        "n": n,
        "mode": "auto" if auto_annotate else "manual",
        "profile": profile,
        "frequency_source": frequency_source,
        "wordfreq_used": frequency_source == "wordfreq",
        "wordfreq_version": wordfreq_version() if frequency_source == "wordfreq" else None,
        "boundaries": boundaries,
        "mean_evidence_ratio": round(sum(r["evidence_ratio"] for r in records) / n, 4),
        "confidence_distribution": {
            k: conf_counts.get(k, 0) for k in ("高", "中", "低")
        },
        "stage_stats": stage_stats,
        "stage_means_strictly_increasing": strictly_increasing,
        "spearman_rho": round(rho, 4),
        "exact_accuracy": round(exact / n, 4),
        "adjacent_accuracy": round(adjacent / n, 4),
        "boundary_consistent": boundary_consistent,
        "confusion_matrix": confusion,
        "items": [
            {
                "word": r["word"],
                "expect_stage": r["expect_stage"],
                "expect_level": r["expect_level"],
                "cji": r["cji"],
                "pred_stage": r["pred_stage"],
                "pred_level": r["pred_level"],
                "evidence_ratio": r["evidence_ratio"],
                "confidence": r["confidence"],
            }
            for r in records
        ],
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


def evaluate_autolabel(
    lexicon_path: Optional[str] = None,
    use_wordfreq: Optional[bool] = None,
) -> Dict[str, Any]:
    """在原创锚点上评估自动标注器三路的覆盖率与准确率。

    ``use_wordfreq=None`` 默认使用随包词库的自有词频画像，不调用 wordfreq。
    """
    zipf_fn, frequency_source = _resolve_zipf_provider(use_wordfreq)
    entries = load_anchor_lexicon(lexicon_path)
    n = len(entries)

    pos_correct = pos_covered = 0
    reg_correct = reg_covered = 0
    conc_errors: List[float] = []
    gold_conc: List[float] = []
    pred_conc: List[float] = []
    pos_confusion: Dict[str, Dict[str, int]] = {}
    reg_confusion: Dict[str, Dict[str, int]] = {}

    for e in entries:
        auto = auto_annotate(e.word, zipf_fn(e.word) if zipf_fn else None)
        gold_pos = e.pos.strip().lower()
        if auto.pos is not None:
            pos_covered += 1
            if auto.pos == gold_pos:
                pos_correct += 1
            pos_confusion.setdefault(gold_pos, {})
            pos_confusion[gold_pos][auto.pos] = pos_confusion[gold_pos].get(auto.pos, 0) + 1
        gold_reg = e.register.strip().lower()
        if auto.register is not None:
            reg_covered += 1
            if auto.register == gold_reg:
                reg_correct += 1
            reg_confusion.setdefault(gold_reg, {})
            reg_confusion[gold_reg][auto.register] = (
                reg_confusion[gold_reg].get(auto.register, 0) + 1
            )
        if auto.concreteness is not None:
            err = abs(float(auto.concreteness) - float(e.concreteness))
            conc_errors.append(err)
            gold_conc.append(float(e.concreteness))
            pred_conc.append(float(auto.concreteness))

    result: Dict[str, Any] = {
        "n": n,
        "frequency_source": frequency_source,
        "wordfreq_used": frequency_source == "wordfreq",
        "pos": {
            "coverage": round(pos_covered / n, 4),
            "accuracy": round(pos_correct / max(1, pos_covered), 4),
            "correct": pos_correct,
            "covered": pos_covered,
        },
        "register": {
            "coverage": round(reg_covered / n, 4),
            "accuracy": round(reg_correct / max(1, reg_covered), 4),
            "correct": reg_correct,
            "covered": reg_covered,
        },
        "concreteness": {
            "coverage": round(len(conc_errors) / n, 4),
            "mae": round(sum(conc_errors) / len(conc_errors), 4) if conc_errors else None,
            "spearman_rho": round(spearman(pred_conc, gold_conc), 4) if conc_errors else None,
        },
        "note": "自动标注为启发式低可靠性预标注；v1.3 起语域采用保守弃权规则，聚合时 C 可靠性约 0.46、X 按子字段合成可靠性。",
    }
    return result


def format_report(result: Dict[str, Any]) -> str:
    lines = []
    lines.append("词阶 CiJie · 锚点基准报告")
    mode_label = "自动标注模式（无 IPA/无人工标注）" if result.get("mode") == "auto" else "手动标注模式（六维完整）"
    lines.append(f"样本量：{result['n']} 词（原创人工锚点，每阶等量）　评估方式：{mode_label}")
    lines.append(f"画像：{result.get('profile', 'balanced')}")
    freq_src = result.get("frequency_source", "wordfreq" if result.get("wordfreq_used") else "none")
    if freq_src == "wordfreq":
        freq_label = f"wordfreq {result.get('wordfreq_version') or ''}（启用 F 维度）"
    elif freq_src == "none":
        freq_label = "未启用（无 F 维度）"
    else:
        freq_label = f"CiJie 自有词频画像（{freq_src}；启用 F 维度）"
    lines.append("词频来源：" + freq_label)
    lines.append(
        f"冻结边界：{result['boundaries']}　平均证据充分度：{result['mean_evidence_ratio']:.2f}"
        f"　置信度分布：{result['confidence_distribution']}"
    )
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


def format_autolabel_report(result: Dict[str, Any]) -> str:
    pos = result["pos"]
    reg = result["register"]
    conc = result["concreteness"]
    freq_src = result.get("frequency_source", "wordfreq" if result.get("wordfreq_used") else "none")
    freq_label = (
        "wordfreq" if freq_src == "wordfreq" else ("未启用" if freq_src == "none" else "CiJie 自有词频画像")
    )
    lines = [
        "词阶 CiJie · 自动标注器评估（原创锚点 150 词）",
        f"词频辅助：{freq_label}",
        f"词性：覆盖 {pos['coverage'] * 100:.1f}%，覆盖内准确率 {pos['accuracy'] * 100:.1f}%（{pos['correct']}/{pos['covered']}）",
        f"语域：覆盖 {reg['coverage'] * 100:.1f}%，覆盖内准确率 {reg['accuracy'] * 100:.1f}%（{reg['correct']}/{reg['covered']}）",
        f"具象度：覆盖 {conc['coverage'] * 100:.1f}%，MAE={conc['mae']}，ρ={conc['spearman_rho']}",
        "",
        "说明：" + result["note"],
    ]
    return "\n".join(lines)