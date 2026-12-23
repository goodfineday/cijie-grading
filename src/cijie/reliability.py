"""经验可靠性校准（CGF-1.3）。

在原创开发锚点上，用可获得的参照测量估计代理测量的可靠性：

- P 拼写估计 vs IPA：平方 Pearson 相关 r²；
- C 自动具象度 vs 人工具象度：平方 Pearson 相关 r²（仅覆盖有自动值的词）；
- X 自动标注 vs 人工标注：平方 Pearson 相关 r²；
- pos/register 自动标注覆盖率与覆盖内准确率；
- M 形态启发式没有独立参照，保留保守先验 0.40，不伪造估计。

重要限制：参照标签由同一作者编写，因此这些数值是「作者体系内的经验代理」，
不是独立评分者信度；收集独立评分者数据后应按 `VALIDATION_PROTOCOL.md` 复核。
"""

from __future__ import annotations

import math
import statistics
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .autolabel import auto_annotate
from .phonology import score_phonology
from .scoring import RELIABILITY, compute_C, compute_X


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return None
    return cov / math.sqrt(vx * vy)


def _zipf_provider(use_wordfreq: Optional[bool] = None) -> Callable[[str], Optional[float]]:
    """None→随包词库自有词频画像；True→显式 wordfreq；False→无词频。"""
    if use_wordfreq is False:
        return lambda _w: None
    if use_wordfreq is True:
        try:
            from wordfreq import zipf_frequency  # type: ignore

            return lambda w: float(zipf_frequency(w, "en"))
        except Exception:
            return lambda _w: None
    from .frequency import own_zipf_provider

    return own_zipf_provider()


def calibrate_reliability(
    lexicon_path: Optional[str] = None,
    *,
    use_wordfreq: Optional[bool] = None,
) -> Dict[str, Any]:
    """在给定带人工标注的词表上重新估计可靠性系数（不修改代码常量）。"""
    from .lexicon import load_anchor_lexicon

    rows = load_anchor_lexicon(lexicon_path)
    zipf_fn = _zipf_provider(use_wordfreq)

    p_pairs: List[Tuple[float, float]] = []
    c_pairs: List[Tuple[float, float]] = []
    x_pairs: List[Tuple[float, float]] = []
    pos_n = pos_ok = 0
    reg_n = reg_ok = 0
    con_n = 0
    con_abs = 0.0

    for row in rows:
        # P: 拼写估计 vs IPA 参照
        p_est = score_phonology(row.word)
        p_ipa = score_phonology(row.word, row.ipa)
        p_pairs.append((p_est.score, p_ipa.score))

        zipf = zipf_fn(row.word)
        auto = auto_annotate(row.word, zipf)

        # 词性 / 语域覆盖与准确率
        if auto.pos is not None:
            pos_n += 1
            pos_ok += int(auto.pos == row.pos)
        if auto.register is not None:
            reg_n += 1
            reg_ok += int(auto.register == row.register)

        # C: 自动具象度分 vs 人工具象度分
        manual_c = compute_C(row.concreteness)
        auto_c = compute_C(auto.concreteness) if auto.concreteness is not None else None
        if manual_c is not None and auto_c is not None:
            c_pairs.append((auto_c["score"], manual_c["score"]))
            con_n += 1
            con_abs += abs(float(auto.concreteness) - float(row.concreteness))

        # X: 自动标签 vs 人工标签（不透明性均取 0；两套均无人工 opacity）
        manual_x = compute_X(row.pos, row.register, 0.0)
        auto_x = (
            compute_X(auto.pos, auto.register, None)
            if (auto.pos is not None or auto.register is not None)
            else None
        )
        if manual_x is not None and auto_x is not None:
            x_pairs.append((auto_x["score"], manual_x["score"]))

    def summarize(pairs: Sequence[Tuple[float, float]]) -> Dict[str, Any]:
        if not pairs:
            return {"estimate": None, "n": 0}
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        r = _pearson(xs, ys)
        mae = statistics.mean(abs(x - y) for x, y in pairs)
        return {
            "estimate": None if r is None else round(max(0.0, min(1.0, r * r)), 4),
            "pearson_r": None if r is None else round(r, 4),
            "mae": round(mae, 4),
            "n": len(pairs),
        }

    p_sum = summarize(p_pairs)
    c_sum = summarize(c_pairs)
    x_sum = summarize(x_pairs)
    result: Dict[str, Any] = {
        "algorithm_version": "CGF-1.4",
        "lexicon": lexicon_path,
        "n_rows": len(rows),
        "frequency_source": "wordfreq" if use_wordfreq is True else ("none" if use_wordfreq is False else "own_lexicon"),
        "wordfreq_used": use_wordfreq is True,
        "method": "squared_pearson_correlation_against_author_manual_reference",
        "estimates": {
            "P_spelling": p_sum,
            "C_auto": c_sum,
            "X_auto": x_sum,
            "M_heuristic": {
                "estimate": RELIABILITY["M_heuristic"],
                "method": "prior_no_independent_criterion",
                "n": 0,
            },
            "pos_auto": {
                "estimate": round(pos_ok / pos_n, 4) if pos_n else None,
                "coverage": round(pos_n / len(rows), 4) if rows else None,
                "accuracy": round(pos_ok / pos_n, 4) if pos_n else None,
                "correct": pos_ok,
                "covered": pos_n,
            },
            "register_auto": {
                "estimate": round(reg_ok / reg_n, 4) if reg_n else None,
                "coverage": round(reg_n / len(rows), 4) if rows else None,
                "accuracy": round(reg_ok / reg_n, 4) if reg_n else None,
                "correct": reg_ok,
                "covered": reg_n,
            },
            "concreteness_auto": {
                "mae": round(con_abs / con_n, 4) if con_n else None,
                "n": con_n,
            },
        },
        "current_constants": {
            k: RELIABILITY[k]
            for k in (
                "P_spelling",
                "C_auto",
                "X_auto",
                "M_heuristic",
                "pos_auto",
                "register_auto",
            )
        },
        "notes": [
            "参照标签由同一作者编写，r² 属于作者体系内的经验代理，不是独立评分者信度。",
            "M 形态启发式缺少独立参照，保留先验 0.40；不得把未估计的数值伪造成估计值。",
            "自动语域采用保守弃权规则，覆盖率下降换取覆盖内准确率提升。",
        ],
    }
    return result