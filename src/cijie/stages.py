"""六阶映射（Six-Stage Mapping）。

阶段边界由 data/anchor_lexicon.tsv 中的人工锚点按「相邻阶中位数中点」规则冻结，
详见 docs/CALIBRATION.md。修改边界前请先运行 `python -m cijie benchmark`。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

INF = float("inf")


@dataclass(frozen=True)
class Stage:
    level: int
    code: str
    name_zh: str
    name_en: str
    low: float
    high: float
    tagline: str


# 相邻阶边界（CJI 下限，升序）——由 150 条原创锚点在 CGF-1.3（收缩瓶颈 + 经验可靠性）六维完整证据下
# 按「相邻阶中位数中点」规则冻结，见 docs/CALIBRATION.md
BOUNDARIES: Tuple[float, ...] = (29.6, 42.2, 56.0, 64.8, 72.7)

_STAGE_META = (
    ("S1", "萌发阶", "Emergent", "高频 · 具象 · 口语直指", "启蒙与小学低段"),
    ("S2", "具象阶", "Concrete", "生活场景 · 具体名词与常用形容词", "小学中段"),
    ("S3", "情境阶", "Situational", "校园与日常情境 · 多音节词开始增多", "小学高段至初一"),
    ("S4", "结构阶", "Structural", "派生词干活跃 · 需要句法结构意识", "初中至高一"),
    ("S5", "概念阶", "Conceptual", "抽象概念 · 学术语域 · 低频", "高中至大学四级"),
    ("S6", "学术阶", "Academic", "高形态负荷 · 高度抽象 · 学术书面", "大学进阶与学术阅读"),
)


def _build_stages() -> Tuple[Stage, ...]:
    stages = []
    lows = (0.0,) + tuple(BOUNDARIES)
    for i, (code, zh, en, tagline, band) in enumerate(_STAGE_META):
        low = lows[i]
        high = lows[i + 1] if i + 1 < len(lows) else INF
        stages.append(
            Stage(
                level=i + 1,
                code=code,
                name_zh=zh,
                name_en=en,
                low=low,
                high=high,
                tagline=f"{tagline}（参考学段：{band}）",
            )
        )
    return tuple(stages)


STAGES: Tuple[Stage, ...] = _build_stages()


def stage_for(cji: float, boundaries: Optional[Sequence[float]] = None) -> Stage:
    """把 0~100 的 CJI 分数映射到六阶之一（边界左闭右开，最后一阶右闭）。

    boundaries 缺省使用 balanced 画像的冻结边界；传入其他画像的 5 个边界即可。
    """
    value = float(cji)
    if value < 0 or value > 100:
        raise ValueError(f"CJI 超出 0~100 范围：{cji}")
    if boundaries is None:
        edges = BOUNDARIES
    else:
        edges = tuple(float(b) for b in boundaries)
        if len(edges) != 5 or list(edges) != sorted(edges):
            raise ValueError("boundaries 需要是 5 个升序边界")
    low = 0.0
    for i, st in enumerate(STAGES):
        high = edges[i] if i < len(edges) else INF
        if low <= value < high or (i == len(STAGES) - 1 and value >= low):
            if edges is BOUNDARIES:
                return st
            return Stage(
                level=st.level, code=st.code, name_zh=st.name_zh, name_en=st.name_en,
                low=low, high=high, tagline=st.tagline,
            )
        low = high
    return STAGES[-1]


def stage_by_code(code: str) -> Stage:
    for st in STAGES:
        if st.code == code.upper():
            return st
    raise KeyError(code)