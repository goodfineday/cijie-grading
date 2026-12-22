"""维度权重、证据可靠性折减、六维聚合与解释输出（CGF-1.4）。"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, asdict
from typing import Any, Dict, Iterable, Mapping, Optional

from .autolabel import auto_annotate as _auto_annotate
from .calibration import PROBABILITY_CALIBRATION, transform_stage_probabilities
from .morphology import score_morphology
from .orthography import score_orthography
from .phonology import score_phonology
from .profiles import DEFAULT_PROFILE, get_profile
from .stages import STAGES, stage_for

ALGORITHM_VERSION = "CGF-1.4"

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
    "modal": 0.20, "art": 0.20, "num": 0.25, "interj": 0.15,
    "noun": 0.30, "n": 0.30,
    "adj": 0.45, "adjective": 0.45,
    "verb": 0.50, "v": 0.50,
    "adv": 0.55, "adverb": 0.55,
    "phrase": 0.75,
    "idiom": 0.85,
}

DEFAULT_LAMBDA = 0.25

# 证据可靠性（0~1）：同一维度因测量方式不同而打折。
# v1.3 起，可实证估计的代理测量可靠性来自 `python -m cijie calibrate-reliability`
# 在 150 词原创锚点上与人工/音标参照的平方相关（r²）：
#   P 拼写估计 vs IPA：r² ≈ 0.76；C 自动 vs 人工：r² ≈ 0.46；
#   X 自动 vs 人工（保守弃权规则下 139 词）：r² ≈ 0.47。
# 尚未有独立参照的 M 形态启发式保留保守先验 0.40。
# X 维度在自动模式下按子字段（语域 .60 / 词性 .25 / 不透明性 .15）合成可靠性；
# 单独字段的自动可靠性：词性 .70、语域 .69（保守规则覆盖内准确率）。
RELIABILITY_CALIBRATION = {
    "P_spelling": {"value": 0.76, "method": "r2_spelling_vs_ipa", "n": 150},
    "C_auto": {"value": 0.46, "method": "r2_auto_vs_manual", "n": 120},
    "X_auto": {"value": 0.47, "method": "r2_auto_vs_manual", "n": 139},
    "M_heuristic": {"value": 0.40, "method": "prior_no_independent_criterion", "n": 0},
    "pos_auto": {"value": 0.70, "method": "accuracy_anchor", "n": 120},
    "register_auto": {"value": 0.69, "method": "accuracy_anchor_conservative", "n": 105},
}

RELIABILITY: Dict[str, float] = {
    "P_ipa": 1.0,
    "P_spelling": 0.76,
    "M_heuristic": 0.40,
    "C_manual": 1.0,
    "C_auto": 0.46,
    "X_manual": 1.0,
    "X_auto": 0.47,
    "pos_auto": 0.70,
    "register_auto": 0.69,
    "F": 1.0,
    "O": 1.0,
}


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def reliability_for(
    key: str, source: str, detail: Optional[Mapping[str, Any]] = None
) -> float:
    if key == "P":
        return RELIABILITY["P_ipa"] if source == "ipa" else RELIABILITY["P_spelling"]
    if key == "M":
        return RELIABILITY["M_heuristic"]
    if key == "C":
        return RELIABILITY["C_manual"] if source == "annotation" else RELIABILITY["C_auto"]
    if key == "X":
        if source == "annotation":
            return RELIABILITY["X_manual"]
        # 子字段级合成：语域 .60 / 词性 .25 / 不透明性 .15；人工字段 q=1，自动字段按实测，
        # 缺失字段不进入分母（其默认值只是占位，不代表测量证据）。
        if detail:
            provided = detail.get("provided") or {}
            total_w = 0.0
            weighted_q = 0.0
            if provided.get("register"):
                w = 0.60
                total_w += w
                weighted_q += w * (
                    RELIABILITY["register_auto"]
                    if detail.get("auto_register")
                    else 1.0
                )
            if provided.get("pos"):
                w = 0.25
                total_w += w
                weighted_q += w * (
                    RELIABILITY["pos_auto"] if detail.get("auto_pos") else 1.0
                )
            if provided.get("opacity"):
                w = 0.15
                total_w += w
                weighted_q += w
            if total_w > 0:
                return max(0.05, min(1.0, weighted_q / total_w))
        return RELIABILITY["X_auto"]
    return 1.0


@dataclass(frozen=True)
class Weights:
    """六维默认权重（总和为 1）。v1.1 依据锚点岭回归结果做了正则化调整。

    缺失维度时在可用维度上重新归一化；每个可用维度还会乘以证据可靠性系数。
    """

    F: float = 0.30
    P: float = 0.08
    O: float = 0.10
    M: float = 0.06
    C: float = 0.15
    X: float = 0.31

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


def compute_C(
    concreteness: Optional[float], source: str = "annotation"
) -> Optional[Dict[str, Any]]:
    """C = (5 - 具象度) / 4，具象度取值 1（最抽象）~ 5（最具体）。"""
    if concreteness is None:
        return None
    c = float(concreteness)
    if not (1.0 <= c <= 5.0):
        raise ValueError(f"具象度必须在 1~5 之间：{concreteness}")
    score = clip01((5.0 - c) / 4.0)
    return {
        "score": round(score, 6),
        "source": "annotation" if source == "annotation" else "auto",
        "detail": {"concreteness": c},
    }


def compute_X(
    pos: Optional[str] = None,
    register: Optional[str] = None,
    opacity: Optional[float] = None,
    source: str = "annotation",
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
    # 只对实际提供的分项按权重归一化；缺失分项不再用“最容易的 0”占位，
    # 避免把“未测量”误当成“低难度证据”。
    parts = []
    if r is not None:
        parts.append((0.60, r))
    if p is not None:
        parts.append((0.25, p))
    if o is not None:
        parts.append((0.15, o))
    den = sum(w for w, _ in parts)
    score = clip01(sum(w * v for w, v in parts) / den)
    return {
        "score": round(score, 6),
        "source": "annotation" if source == "annotation" else "auto",
        "detail": {
            "register": r,
            "pos": p,
            "opacity": o,
            "provided": {
                "register": r is not None,
                "pos": p is not None,
                "opacity": o is not None,
            },
            "normalized_weight": round(den, 4),
        },
    }


def _confidence(evidence: float) -> str:
    if evidence >= 0.85:
        return "高"
    if evidence >= 0.55:
        return "中"
    return "低"


def shrunk_score(score: float, reliability: float) -> float:
    """可靠性收缩：d* = 0.5 + q·(d - 0.5)，让低可靠性维度既参与又不主导瓶颈项。"""
    q = max(0.0, min(1.0, float(reliability)))
    return 0.5 + q * (float(score) - 0.5)


def _axis_mean(scores: Mapping[str, float], wmap: Mapping[str, float], qmap: Mapping[str, float], keys: Iterable[str]) -> Optional[float]:
    num = 0.0
    den = 0.0
    for k in keys:
        if k in scores:
            eff = wmap[k] * qmap[k]
            num += eff * scores[k]
            den += eff
    if den <= 0:
        return None
    return round(num / den, 6)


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
    auto_annotate: bool = False,
    profile: str = DEFAULT_PROFILE,
    lemma: Optional[str] = None,
    sense: Optional[str] = None,
) -> Dict[str, Any]:
    """对单个词做六维解析，返回完整可解释结果。

    auto_annotate=True 时，对缺失的词性/语域/具象度用 `autolabel` 启发式补齐，
    并自动按较低可靠性折减对应维度的有效权重。
    profile 可切换 balanced / receptive / productive 画像（权重与边界）。
    """
    if not isinstance(word, str) or not word.strip():
        raise ValueError("word 不能为空")
    if not (0.0 <= lam <= 1.0):
        raise ValueError(f"lam 必须在 0~1 之间：{lam}")
    if weights is not None and profile != DEFAULT_PROFILE:
        raise ValueError("自定义 weights 仅可与 balanced 画像一起使用")

    prof = get_profile(profile)
    profile_key = str(profile).strip().lower()
    weights = weights or Weights(**prof["weights"])  # type: ignore[arg-type]
    weights.validate()
    wmap = weights.as_dict()

    auto_flags = {"pos": False, "register": False, "concreteness": False}
    if auto_annotate:
        auto = _auto_annotate(word, zipf)
        curated = getattr(auto, "curated", frozenset())
        if _canonical(pos) is None and auto.pos:
            pos = auto.pos
            auto_flags["pos"] = "pos" not in curated
        if _canonical(register) is None and auto.register:
            register = auto.register
            auto_flags["register"] = "register" not in curated
        if concreteness is None and auto.concreteness is not None:
            concreteness = auto.concreteness
            auto_flags["concreteness"] = "concreteness" not in curated
        if opacity is None and getattr(auto, "opacity", None) is not None:
            opacity = auto.opacity
            if "opacity" not in curated:
                # 目前只提供 curated opacity；保留扩展位，未来若接入启发式
                # opacity 需要在此增加独立可靠性标记。
                pass

    o_res = score_orthography(word)
    p_res = score_phonology(word, ipa)
    m_res = score_morphology(word)

    c_dim = compute_C(
        concreteness,
        source="auto" if auto_flags["concreteness"] else "annotation",
    )
    x_source = "auto" if (auto_flags["pos"] or auto_flags["register"]) else "annotation"
    x_dim = compute_X(pos=pos, register=register, opacity=opacity, source=x_source)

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
                "opaque": m_res.opaque,
                "morphemes": m_res.morphemes,
                "deriv_depth": m_res.deriv_depth,
                "affixes": m_res.affixes,
                "stem": m_res.stem,
                "components": m_res.components,
            },
        },
        "C": c_dim,
        "X": x_dim,
    }
    if x_dim is not None:
        x_dim["detail"].update(
            {"auto_pos": auto_flags["pos"], "auto_register": auto_flags["register"]}
        )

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
        source = None if item is None else item["source"]
        q = (
            reliability_for(key, source, item.get("detail"))
            if available and item is not None
            else 0.0
        )
        eff_w = w * q
        entry: Dict[str, Any] = {
            "dimension": key,
            "name_zh": meta["name_zh"],
            "name_en": meta["name_en"],
            "weight": w,
            "available": available,
            "score": None if item is None else round(float(item["score"]), 6),
            "source": source,
            "reliability": round(q, 4) if available else 0.0,
            "effective_weight": round(eff_w, 6) if available else 0.0,
            "detail": {} if item is None else item["detail"],
        }
        if available:
            s = float(item["score"])
            available_scores[key] = s
            available_weight += eff_w
            weighted_sum += eff_w * s
        dimensions[key] = entry

    if len(available_scores) < 2:
        raise ValueError("可用维度不足 2 个，无法计算综合难度；请补充 IPA 或标注信息")
    if available_weight <= 0:
        raise ValueError("可用维度的有效权重之和为 0，请检查权重与可靠性配置")

    mean_score = weighted_sum / available_weight
    reliability_map = {
        k: float(dimensions[k]["reliability"]) for k in available_scores
    }
    shrunk_scores = {
        k: shrunk_score(available_scores[k], reliability_map[k])
        for k in available_scores
    }
    bottleneck_dim = max(
        (k for k in DIMENSION_ORDER if k in shrunk_scores),
        key=lambda k: shrunk_scores[k],
    )
    bottleneck_score = shrunk_scores[bottleneck_dim]
    bottleneck_raw = available_scores[bottleneck_dim]
    composite = (1.0 - lam) * mean_score + lam * bottleneck_score
    cji = round(100.0 * composite, 1)
    evidence = available_weight / total_weight

    # 各维度对加权均值 A 的贡献（贡献之和等于 A）
    contributions = {
        k: round(
            (wmap[k] * dimensions[k]["reliability"]) * available_scores[k] / available_weight,
            6,
        )
        for k in DIMENSION_ORDER
        if k in available_scores
    }

    notes = []
    if p_res.estimated:
        notes.append(
            f"未提供 IPA：语音负荷由拼写规则估计，可靠性折减为 {RELIABILITY['P_spelling']:.2f}"
        )
    if "F" not in available_scores:
        notes.append("未提供词频（zipf）：频率与接触度维度未参与计算")
    if "C" not in available_scores:
        notes.append("未提供具象度：语义抽象度维度未参与计算")
    if "X" not in available_scores:
        notes.append("未提供词性/语域标注：句法-语用维度未参与计算")
    if any(auto_flags.values()):
        auto_names = [
            zh
            for zh, flag in (
                ("词性", auto_flags["pos"]),
                ("语域", auto_flags["register"]),
                ("具象度", auto_flags["concreteness"]),
            )
            if flag
        ]
        notes.append(
            "已启用自动标注：" + "、".join(auto_names) + " 为启发式估计，对应可靠性已折减"
        )

    stage = stage_for(cji, boundaries=prof["boundaries"])  # type: ignore[arg-type]
    axes = {
        "form": _axis_mean(available_scores, wmap, reliability_map, ("P", "O", "M")),
        "meaning": _axis_mean(available_scores, wmap, reliability_map, ("F", "C", "X")),
    }
    axes["gap_meaning_minus_form"] = (
        None
        if axes["form"] is None or axes["meaning"] is None
        else round(axes["meaning"] - axes["form"], 6)
    )

    return {
        "word": word.strip(),
        "algorithm_version": ALGORITHM_VERSION,
        "profile": profile_key,
        "lemma": _canonical(lemma),
        "sense": _canonical(sense),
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
        "axes": axes,
        "aggregation": {
            "method": "reliability_weighted_mean_with_shrunk_bottleneck",
            "lambda": lam,
            "mean": round(mean_score, 6),
            "bottleneck_dimension": bottleneck_dim,
            "bottleneck_score": round(bottleneck_score, 6),
            "bottleneck_raw_score": round(bottleneck_raw, 6),
            "bottleneck_formula": "0.5 + q*(score-0.5)",
            "composite": round(composite, 6),
            "contributions": contributions,
        },
        "evidence_ratio": round(evidence, 4),
        "confidence": _confidence(evidence),
        "auto_annotated": auto_flags,
        "notes": notes,
    }


def estimate_uncertainty(
    result: Mapping[str, Any],
    *,
    n_samples: int = 2000,
    seed: int = 42,
    boundary_samples: Optional[Iterable[Iterable[float]]] = None,
    calibrate_probabilities: bool = False,
) -> Dict[str, Any]:
    """基于测量可靠性的 Monte Carlo 不确定性估计（敏感性分析，不是频率学派置信区间）。

    误差模型：对每个可用维度 k，假设观测分 d_k 的抽样方差上界为 0.25（[0,1] 均匀先验），
    其中误差方差占 (1-q_k)，故 sigma_k = 0.5*sqrt(1-q_k)，在 [0,1] 截断正态下抽样；
    权重、可靠性、lambda 固定，B 仍用收缩瓶颈。确定性种子保证可复现。

    boundary_samples 可选：传入 `validation.bootstrap_boundary_samples(...)["samples"]`
    时，每个 Monte Carlo 抽样随机使用一组 bootstrap 边界，把边界估计不确定性也计入阶段概率。

    calibrate_probabilities：默认 False，保留原始 Monte Carlo 敏感性概率；设为 True 时，
    对六阶概率额外应用锚点拟合的温度缩放 + 均匀混合（见 calibration.PROBABILITY_CALIBRATION），
    并在结果中同时保留 `stage_probability_raw` 与校准参数。校准只改置信度，不改排序。
    """
    if n_samples < 100:
        raise ValueError("n_samples 至少为 100")
    dims = result["dimensions"]
    profile = get_profile(str(result.get("profile", "balanced")))
    boundaries = profile["boundaries"]  # type: ignore[assignment]
    b_list: Optional[list] = None
    if boundary_samples is not None:
        b_list = []
        for b in boundary_samples:
            edge = tuple(float(x) for x in b)
            if len(edge) != 5 or list(edge) != sorted(edge):
                raise ValueError("boundary_samples 中每组边界需为 5 个升序数值")
            b_list.append(edge)
        if not b_list:
            raise ValueError("boundary_samples 不能为空")
    lam = float(result["aggregation"]["lambda"])
    keys: Dict[str, Dict[str, float]] = {}
    for k in DIMENSION_ORDER:
        d = dims[k]
        if not d["available"]:
            continue
        q = float(d["reliability"])
        eff = float(d["effective_weight"])
        if eff <= 0:
            continue
        keys[k] = {
            "score": float(d["score"]),
            "q": q,
            "eff": eff,
            "sigma": 0.5 * math.sqrt(max(0.0, 1.0 - q)),
        }
    if len(keys) < 2:
        raise ValueError("可用维度不足 2 个，无法估计不确定性")
    eff_total = sum(v["eff"] for v in keys.values())
    rng = random.Random(seed)
    samples = []
    stage_counts = {st.code: 0 for st in STAGES}
    for _ in range(n_samples):
        a_sum = 0.0
        b_max = -1.0
        for v in keys.values():
            d = v["score"]
            if v["sigma"] > 0:
                d = d + rng.gauss(0.0, v["sigma"])
                d = min(1.0, max(0.0, d))
            a_sum += v["eff"] * d
            shrunk = shrunk_score(d, v["q"])
            if shrunk > b_max:
                b_max = shrunk
        a = a_sum / eff_total
        cji = round(100.0 * ((1.0 - lam) * a + lam * b_max), 1)
        samples.append(cji)
        use_bnd = b_list[rng.randrange(len(b_list))] if b_list else boundaries
        stage_counts[stage_for(cji, boundaries=use_bnd).code] += 1
    ordered = sorted(samples)
    n = len(ordered)

    def qtl(p: float) -> float:
        pos = p * (n - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        frac = pos - lo
        return ordered[lo] * (1 - frac) + ordered[hi] * frac

    stage_prob = {
        code: round(count / n_samples, 4)
        for code, count in stage_counts.items()
        if count > 0
    }
    out: Dict[str, Any] = {
        "method": "monte_carlo_reliability_sensitivity",
        "assumption": (
            "sigma_k = 0.5*sqrt(1-q_k), truncated normal on [0,1]; fixed weights/lambda"
            + ("; bootstrap boundary samples integrated" if b_list else "; boundaries fixed")
        ),
        "n_samples": n_samples,
        "seed": seed,
        "boundary_model": (
            f"bootstrap_samples(n={len(b_list)})" if b_list else "frozen_profile_boundaries"
        ),
        "mean": round(sum(samples) / n, 2),
        "low": round(qtl(0.025), 2),
        "high": round(qtl(0.975), 2),
        "stage_probability": stage_prob,
        "median_stage": stage_for(qtl(0.5), boundaries=boundaries).code,
        "probability_model": "raw_monte_carlo_sensitivity",
    }
    if calibrate_probabilities:
        calibrated = transform_stage_probabilities(
            stage_prob,
            temperature=PROBABILITY_CALIBRATION["temperature"],
            uniform_mix=PROBABILITY_CALIBRATION["uniform_mix"],
        )
        out["stage_probability_raw"] = stage_prob
        out["stage_probability"] = calibrated
        out["probability_model"] = "temperature_uniform_calibrated"
        out["probability_calibration"] = {
            "method": PROBABILITY_CALIBRATION["method"],
            "temperature": PROBABILITY_CALIBRATION["temperature"],
            "uniform_mix": PROBABILITY_CALIBRATION["uniform_mix"],
            "fit_source": PROBABILITY_CALIBRATION["fit_source"],
            "caveat": PROBABILITY_CALIBRATION["caveat"],
        }
    return out


def analyze_with_uncertainty(
    word: str,
    *,
    n_samples: int = 2000,
    seed: int = 42,
    boundary_samples: Optional[Iterable[Iterable[float]]] = None,
    calibrate_probabilities: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    result = analyze(word, **kwargs)
    result["uncertainty"] = estimate_uncertainty(
        result,
        n_samples=n_samples,
        seed=seed,
        boundary_samples=boundary_samples,
        calibrate_probabilities=calibrate_probabilities,
    )
    return result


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
    lines.append(f"单词：{result['word']}（算法版本 {result['algorithm_version']}）")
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
            lines.append(
                f"  {key} {d['name_zh']}：{d['score'] * 100:5.1f}  "
                f"权重 {d['weight']:.2f} × 可靠性 {d['reliability']:.2f} "
                f"= 有效权重 {d['effective_weight']:.3f}（来源：{d['source']}）"
            )
        else:
            lines.append(f"  {key} {d['name_zh']}：未参与（缺少证据）")
    agg = result["aggregation"]
    lines.append("")
    lines.append(
        f"加权均值 A = {agg['mean'] * 100:.1f}；瓶颈项 = {agg['bottleneck_dimension']}"
        f"（{agg['bottleneck_score'] * 100:.1f}）；"
        f"CJI = (1-λ)·A + λ·B = {result['cji']:.1f}（λ={agg['lambda']}；B 为可靠性收缩后瓶颈）"
    )
    if result.get("uncertainty"):
        u = result["uncertainty"]
        probs = "，".join(f"{k}:{v * 100:.0f}%" for k, v in u["stage_probability"].items())
        model = u.get("probability_model", "raw_monte_carlo_sensitivity")
        lines.append(
            f"不确定性（Monte Carlo 敏感性，{u['n_samples']} 次）："
            f"CJI 约 [{u['low']:.1f}, {u['high']:.1f}]；阶别概率（{model}）{probs}"
        )
        if "stage_probability_raw" in u:
            raw = "，".join(
                f"{k}:{v * 100:.0f}%" for k, v in u["stage_probability_raw"].items()
            )
            lines.append(f"  原始未校准阶别概率：{raw}")
    if result.get("notes"):
        lines.append("")
        lines.append("提示：")
        for n in result["notes"]:
            lines.append(f"  - {n}")
    return "\n".join(lines)