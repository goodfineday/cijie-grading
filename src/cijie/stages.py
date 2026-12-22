"""六阶映射（Six-Stage Mapping）。

阶段边界由 data/anchor_lexicon.tsv 中的人工锚点按「相邻阶中位数中点」规则冻结，
详见 docs/CALIBRATION.md。修改边界前请先运行 `python -m cijie benchmark`。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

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


# 相邻阶边界（CJI 下限，升序）——由 150 条原创锚点按「相邻阶中位数中点」规则冻结
# 校准数据：六维完整证据（IPA + 标注 + wordfreq 词频），见 docs/CALIBRATION.md
BOUNDARIES: Tuple[float, ...] = (26.7, 41.4, 56.0, 63.0, 70.8)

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


def stage_for(cji: float) -> Stage:
    """把 0~100 的 CJI 分数映射到六阶之一（边界左闭右开，最后一阶右闭）。"""
    value = float(cji)
    if value < 0 or value > 100:
        raise ValueError(f"CJI 超出 0~100 范围：{cji}")
    for st in STAGES:
        if st.low <= value < st.high:
            return st
    return STAGES[-1]


def stage_by_code(code: str) -> Stage:
    for st in STAGES:
        if st.code == code.upper():
            return st
    raise KeyError(code)