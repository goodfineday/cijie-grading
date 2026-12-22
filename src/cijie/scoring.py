"""维度权重、六维聚合与解释输出。"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Iterable, Mapping, Optional

from .morphology import score_morphology
from .orthography import score_orthography
from .phonology import score_phonology
from .stages import stage_for

DIMENSION_ORDER = ("F", "P", "O", "M", "C", "X")

DIMENSION_META: Dict[str, Dict[str, str]] = {
    "F": {"name_zh": "频率与接触度", "name_en": "Frequency & Exposure"},
    "P": {"name_zh": "语音负荷", "name_en": "Phonological Load"},
    "O": {"name_zh": "正字法负荷", "name_en": "Orthographic Load"},
    "M": {"name_zh": "形态负荷", "name_en": "Morphological Load"},
    "C": {"name_zh": "语义抽象度", "name_en": "Semantic Abstractness"},
    "X": {"name_zh": "句法-语用负荷", "name_en": "Syntactic-Pragmatic Load"},
}

REGISTER_SCORES: Dict[str, float] = {
    "everyday": 0.0,
    "daily": 0.0,
    "core": 0.0,
    "school": 0.35,
    "formal": 0.70,
    "academic": 1.0,
}

POS_SCORES: Dict[str, float] = {
    "prep": 0.20, "conj": 0.20, "pron": 0.20, "det": 0.20, "aux": 0.20,
    "modal": 0.20, "art": 0.20, "num": 0.25,
    "noun": 0.30, "n": 0.30,
    "adj": 0.45, "adjective": 0.45,
    "verb": 0.50, "v": 0.50,
    "adv": 0.55, "adverb": 0.55,
    "phrase": 0.75,
    "idiom": 0.85,
}

DEFAULT_LAMBDA = 0.25


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


@dataclass(frozen=True)
class Weights:
    """六维默认权重（总和为 1）。缺失维度时在可用维度上重新归一化。"""

    F: float = 0.20
    P: float = 0.12
    O: float = 0.15
    M: float = 0.13
    C: float = 0.15
    X: float = 0.25

    def as_dict(self) -> Dict[str, float]:
        return asdict(self)

    def validate(self) -> None:
        values = self.as_dict()
        for k, v in values.items():
            if v < 0:
                raise ValueError(f"权重 {k} 不能为负：{v}")
        if sum(values.values()) <= 0:
            raise ValueError("权重之和必须大于 0")


def _canonical(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    v = str(value).strip().lower()
    return v or None


def _register_score(register: Optional[str]) -> Optional[float]:
    v = _canonical(register)
    if v is None:
        return None
    if v not in REGISTER_SCORES:
        raise ValueError(
            f"未知语域 {register!r}，可选：{', '.join(sorted(REGISTER_SCORES))}"
        )
    return REGISTER_SCORES[v]


def _pos_score(pos: Optional[str]) -> Optional[float]:
    v = _canonical(pos)
    if v is None:
        return None
    if v not in POS_SCORES:
        raise ValueError(f"未知词性 {pos!r}，可选：{', '.join(sorted(POS_SCORES))}")
    return POS_SCORES[v]


def compute_F(zipf: Optional[float]) -> Optional[Dict[str, Any]]:
    """F = clip((8 - zipf) / 7, 0, 1)，zipf 为每十亿词频次的对数。"""
    if zipf is None:
        return None
    z = float(zipf)
    if z < 0 or z > 12:
        raise ValueError(f"zipf 取值异常：{zipf}")
    score = clip01((8.0 - z) / 7.0)
    return {
        "score": round(score, 6),
        "source": "frequency",
        "detail": {"zipf": round(z, 3)},
    }


def compute_C(concreteness: Optional[float]) -> Optional[Dict[str, Any]]:
    """C = (5 - 具象度) / 4，具象度取值 1（最抽象）~ 5（最具体）。"""
    if concreteness is None:
        return None
    c = float(concreteness)
    if not (1.0 <= c <= 5.0):
        raise ValueError(f"具象度必须在 1~5 之间：{concreteness}")
    score = clip01((5.0 - c) / 4.0)
    return {
        "score": round(score, 6),
        "source": "annotation",
        "detail": {"concreteness": c},
    }


def compute_X(
    pos: Optional[str] = None,
    register: Optional[str] = None,
    opacity: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    """X = clip(0.60*register + 0.25*pos + 0.15*opacity, 0, 1)。

    三个标注至少提供一个才启用；缺失的分量使用中性默认值。
    """
    r = _register_score(register)
    p = _pos_score(pos)
    o = None if opacity is None else float(opacity)
    if r is None and p is None and o is None:
        return None
    if o is not None and not (0.0 <= o <= 1.0):
        raise ValueError(f"语义不透明性 opacity 必须在 0~1 之间：{opacity}")
    r_use = 0.5 if r is None else r
    p_use = 0.4 if p is None else p
    o_use = 0.0 if o is None else o
    score = clip01(0.60 * r_use + 0.25 * p_use + 0.15 * o_use)
    return {
        "score": round(score, 6),
        "source": "annotation",
        "detail": {"register": r_use, "pos": p_use, "opacity": o_use},
    }


def _confidence(evidence: float) -> str:
    if evidence >= 0.85:
        return "高"
    if evidence >= 0.55:
        return "中"
    return "低"


def analyze(
    word: str,
    *,
    ipa: Optional[str] = None,
    zipf: Optional[float] = None,
    pos: Optional[str] = None,
    register: Optional[str] = None,
    concreteness: Optional[float] = None,
    opacity: Optional[float] = None,
    weights: Optional[Weights] = None,
    lam: float = DEFAULT_LAMBDA,
) -> Dict[str, Any]:
    """对单个词做六维解析，返回完整可解释结果。"""
    if not isinstance(word, str) or not word.strip():
        raise ValueError("word 不能为空")
    if not (0.0 <= lam <= 1.0):
        raise ValueError(f"lam 必须在 0~1 之间：{lam}")

    weights = weights or Weights()
    weights.validate()
    wmap = weights.as_dict()

    o_res = score_orthography(word)
    p_res = score_phonology(word, ipa)
    m_res = score_morphology(word)

    dim_values: Dict[str, Optional[Dict[str, Any]]] = {
        "F": compute_F(zipf),
        "P": {
            "score": p_res.score,
            "source": "ipa" if not p_res.estimated else "spelling-estimate",
            "detail": {
                "estimated": p_res.estimated,
                "syllables": p_res.syllables,
                "phoneme_count": p_res.phoneme_count,
                "max_cluster": p_res.max_cluster,
                "marked_phones": p_res.marked_phones,
                "stress_shift": p_res.stress_shift,
                "components": p_res.components,
            },
        },
        "O": {
            "score": o_res.score,
            "source": "spelling",
            "detail": {
                "letters": o_res.length,
                "rare_letters": o_res.rare_letters,
                "double_letters": o_res.double_letters,
                "silent_patterns": o_res.silent_patterns,
                "has_punctuation": o_res.has_punctuation,
                "components": o_res.components,
            },
        },
        "M": {
            "score": m_res.score,
            "source": "affix-heuristic",
            "detail": {
                "estimated": m_res.estimated,
                "morphemes": m_res.morphemes,
                "deriv_depth": m_res.deriv_depth,
                "affixes": m_res.affixes,
                "stem": m_res.stem,
                "components": m_res.components,
            },
        },
        "C": compute_C(concreteness),
        "X": compute_X(pos=pos, register=register, opacity=opacity),
    }

    dimensions: Dict[str, Dict[str, Any]] = {}
    available_weight = 0.0
    total_weight = sum(wmap.values())
    weighted_sum = 0.0
    available_scores: Dict[str, float] = {}

    for key in DIMENSION_ORDER:
        item = dim_values[key]
        w = wmap[key]
        meta = DIMENSION_META[key]
        available = item is not None
        entry: Dict[str, Any] = {
            "dimension": key,
            "name_zh": meta["name_zh"],
            "name_en": meta["name_en"],
            "weight": w,
            "available": available,
            "score": None if item is None else round(float(item["score"]), 6),
            "source": None if item is None else item["source"],
            "detail": {} if item is None else item["detail"],
        }
        if available:
            s = float(item["score"])
            available_scores[key] = s
            available_weight += w
            weighted_sum += w * s
        dimensions[key] = entry

    if len(available_scores) < 2:
        raise ValueError("可用维度不足 2 个，无法计算综合难度；请补充 IPA 或标注信息")
    if available_weight <= 0:
        raise ValueError("可用维度的权重之和为 0，请检查权重配置")

    mean_score = weighted_sum / available_weight
    bottleneck_dim = max(
        (k for k in DIMENSION_ORDER if k in available_scores),
        key=lambda k: available_scores[k],
    )
    bottleneck_score = available_scores[bottleneck_dim]
    composite = (1.0 - lam) * mean_score + lam * bottleneck_score
    cji = round(100.0 * composite, 1)
    evidence = available_weight / total_weight

    # 各维度对加权均值 A 的贡献（贡献之和等于 A）
    contributions = {
        k: round(wmap[k] * available_scores[k] / available_weight, 6)
        for k in DIMENSION_ORDER
        if k in available_scores
    }

    notes = []
    if p_res.estimated:
        notes.append("未提供 IPA：语音负荷由拼写规则估计，证据强度较低")
    if "F" not in available_scores:
        notes.append("未提供词频（zipf）：频率与接触度维度未参与计算")
    if "C" not in available_scores:
        notes.append("未提供具象度：语义抽象度维度未参与计算")
    if "X" not in available_scores:
        notes.append("未提供词性/语域标注：句法-语用维度未参与计算")

    stage = stage_for(cji)

    return {
        "word": word.strip(),
        "algorithm_version": "CGF-1.0",
        "cji": cji,
        "stage": {
            "level": stage.level,
            "code": stage.code,
            "name_zh": stage.name_zh,
            "name_en": stage.name_en,
            "tagline": stage.tagline,
            "range": [stage.low, None if stage.high == float("inf") else stage.high],
        },
        "dimensions": dimensions,
        "aggregation": {
            "method": "weighted_mean_with_bottleneck",
            "lambda": lam,
            "mean": round(mean_score, 6),
            "bottleneck_dimension": bottleneck_dim,
            "bottleneck_score": round(bottleneck_score, 6),
            "composite": round(composite, 6),
            "contributions": contributions,
        },
        "evidence_ratio": round(evidence, 4),
        "confidence": _confidence(evidence),
        "notes": notes,
    }


def score_word(word: str, **kwargs: Any) -> float:
    """只返回 CJI 综合难度分（0~100）。"""
    return analyze(word, **kwargs)["cji"]


def iter_scores(words: Iterable[str], **kwargs: Any) -> Iterable[Dict[str, Any]]:
    for w in words:
        w = w.strip()
        if not w:
            continue
        yield analyze(w, **kwargs)


def format_explanation(result: Mapping[str, Any]) -> str:
    """把 analyze() 的结果渲染成人类可读的中文说明。"""
    lines = []
    stage = result["stage"]
    lines.append(f"单词：{result['word']}")
    lines.append(
        f"词阶指数 CJI：{result['cji']:.1f} / 100　→　第 {stage['level']} 阶"
        f"【{stage['name_zh']} · {stage['name_en']}】"
    )
    lines.append(
        f"证据充分度：{result['evidence_ratio'] * 100:.0f}%（置信度：{result['confidence']}）"
    )
    lines.append("")
    lines.append("六维分解：")
    for key in DIMENSION_ORDER:
        d = result["dimensions"][key]
        if d["available"]:
            flag = "" if d["source"] == "ipa" else f"（来源：{d['source']}）"
            lines.append(
                f"  {key} {d['name_zh']}：{d['score'] * 100:5.1f}  "
                f"权重 {d['weight']:.2f}{flag}"
            )
        else:
            lines.append(f"  {key} {d['name_zh']}：未参与（缺少证据）")
    agg = result["aggregation"]
    lines.append("")
    lines.append(
        f"加权均值 A = {agg['mean'] * 100:.1f}；瓶颈项 = {agg['bottleneck_dimension']}"
        f"（{agg['bottleneck_score'] * 100:.1f}）；"
        f"CJI = (1-λ)·A + λ·B = {result['cji']:.1f}（λ={agg['lambda']}）"
    )
    if result.get("notes"):
        lines.append("")
        lines.append("提示：")
        for n in result["notes"]:
            lines.append(f"  - {n}")
    return "\n".join(lines)