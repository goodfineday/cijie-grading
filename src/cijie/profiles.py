"""学习者画像预设（Learner Profiles）。

同一套六维分项，按「接收型（听/读）」与「产出型（说/写）」两种使用场景
调整维度权重，并用锚点在各自画像下重新冻结边界。画像属于**专家先验假设**，
尚未经学习者在真实任务中的表现数据验证；用于同一画像内的排序与相对分层，
不要拿不同画像的 CJI 直接比较，也不要视为实证效度证据。
"""

from __future__ import annotations

from typing import Dict, Tuple

DEFAULT_PROFILE = "balanced"


PROFILES: Dict[str, Dict[str, object]] = {
    "balanced": {
        "name_zh": "均衡画像",
        "name_en": "Balanced",
        "description": "默认六维权重：频率与句法-语用为主，语音/正字法/形态按可靠性折减参与。",
        "weights": {"F": 0.30, "P": 0.08, "O": 0.10, "M": 0.06, "C": 0.15, "X": 0.31},
        "boundaries": (29.6, 42.2, 56.0, 64.8, 72.7),
    },
    "receptive": {
        "name_zh": "接收型（听/读）",
        "name_en": "Receptive",
        "description": "听读理解更依赖接触频率与语义-语用线索，适当上调 F、C、X，下调拼写/形态/语音。",
        "weights": {"F": 0.34, "P": 0.07, "O": 0.08, "M": 0.05, "C": 0.16, "X": 0.30},
        "boundaries": (30.4, 42.7, 56.2, 65.2, 73.0),
    },
    "productive": {
        "name_zh": "产出型（说/写）",
        "name_en": "Productive",
        "description": "说写输出更依赖拼写、形态与发音提取，上调 O、M、P，下调 F、C。",
        "weights": {"F": 0.24, "P": 0.10, "O": 0.14, "M": 0.09, "C": 0.13, "X": 0.30},
        "boundaries": (28.5, 41.6, 55.7, 63.9, 71.6),
    },
}


def profile_names() -> Tuple[str, ...]:
    return tuple(PROFILES.keys())


def get_profile(name: str) -> Dict[str, object]:
    key = (name or "").strip().lower()
    if key not in PROFILES:
        raise ValueError(f"未知画像 {name!r}，可选：{', '.join(profile_names())}")
    return PROFILES[key]