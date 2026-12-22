"""中文母语者的英语二语迁移负荷画像（L2-ZH Profile，原创启发式）。

这是一个可选的辅助画像，不改变 CGF-1.4 的六维 CJI 公式，也不是心理测量常模。
它只把英语音系中与普通话母语者学习经验相关的几个可观察特征（齿擦音 θ/ð、
/v/、/ʒ/、辅音丛、词尾辅音、长词、不规则拼写）汇总为 0–100 的 ``zh_load``，
用于学段选词时提示发音教学重点，必须结合教师判断使用。
"""

from __future__ import annotations

import re
from typing import Dict, List

from .phonology import STRESS_PRIMARY, STRESS_SECONDARY, VOWEL_PHONES, tokenize_ipa

_STRESS = {STRESS_PRIMARY, STRESS_SECONDARY}
_VOWELS = set(VOWEL_PHONES)
_LETTER_VOWELS = set("aeiouy")


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _max_consonant_run(phones: List[str]) -> int:
    best = 0
    run = 0
    for p in phones:
        if p in _VOWELS:
            run = 0
        else:
            run += 1
            best = max(best, run)
    return best


def zh_l2_load(ipa: str = "", word: str = "") -> Dict[str, object]:
    """计算中文母语者视角的英语发音/拼写迁移负荷（0–100，越高越需要显性教学）。

    返回字段：
      - ``zh_load``: 0–100
      - ``estimated``: 无 IPA 时用拼写估计
      - ``features``: 命中的可解释特征及计分
      - ``note``: 中文提示
    """
    word = (word or "").strip().lower()
    ipa = (ipa or "").strip().strip("/[]")
    features: Dict[str, float] = {}
    notes: List[str] = []

    if ipa:
        tokens = [t for t in tokenize_ipa(ipa) if t not in _STRESS]
        phones = [t for t in tokens if t not in _STRESS]
        if not phones:
            return {"zh_load": 0.0, "estimated": True, "features": {}, "note": "无可用音素"}
        has_theta = "θ" in phones
        has_eth = "ð" in phones
        if has_theta or has_eth:
            features["dental_fricative"] = 0.30
            notes.append("θ/ð 齿擦音")
        if "v" in phones:
            features["v"] = 0.15
            notes.append("/v/")
        if "ʒ" in phones:
            features["zh"] = 0.12
            notes.append("/ʒ/")
        if "r" in phones or "ɹ" in phones:
            features["r"] = 0.08
            notes.append("/r/ 舌位")
        if "æ" in phones:
            features["ash"] = 0.06
            notes.append("/æ/ 开口度")
        run = _max_consonant_run(phones)
        if run >= 2:
            val = min(0.25, 0.10 * (run - 1))
            features["consonant_cluster"] = val
            notes.append(f"辅音丛（最长 {run} 个辅音）")
        if tokens and tokens[-1] not in _VOWELS:
            features["final_consonant"] = 0.08
            notes.append("词尾辅音")
        vowels = sum(1 for t in tokens if t in _VOWELS)
        if vowels > 3:
            features["long_word"] = 0.05
            notes.append("多音节长词")
        if len(word) > 8:
            features.setdefault("long_word", 0.0)
            features["long_word"] = min(0.11, features["long_word"] + 0.06)
        estimated = False
    else:
        estimated = True
        lower = word
        if "th" in lower:
            features["dental_fricative"] = 0.30
            notes.append("th 拼写")
        if "v" in lower:
            features["v"] = 0.15
            notes.append("v 拼写")
        if "zh" in lower or "sion" in lower:
            features["zh"] = 0.10
            notes.append("zh/sion 拼写")
        if "r" in lower:
            features["r"] = 0.08
            notes.append("r 拼写")
        run = 0
        best = 0
        for ch in lower:
            if ch.isalpha() and ch not in _LETTER_VOWELS:
                run += 1
                best = max(best, run)
            else:
                run = 0
        if best >= 2:
            features["consonant_cluster"] = min(0.25, 0.10 * (best - 1))
            notes.append(f"拼写辅音丛（最长 {best}）")
        if lower and lower[-1].isalpha() and lower[-1] not in _LETTER_VOWELS:
            features["final_consonant"] = 0.08
            notes.append("词尾辅音")
        if len(lower) > 8:
            features["long_word"] = 0.06
        if re.search(r"ough|gh|kn|wr|mb$", lower):
            features["irregular_spelling"] = 0.05
            notes.append("不规则拼写")
        estimated = True

    if ipa:
        if re.search(r"ough|gh|kn|wr", word):
            features["irregular_spelling"] = 0.05
            notes.append("不规则拼写")
        if len(word) > 8:
            features["long_word"] = min(0.11, features.get("long_word", 0.0) + 0.05)

    score = 100.0 * _clip01(sum(features.values()))
    return {
        "zh_load": round(score, 1),
        "estimated": estimated,
        "features": {k: round(v, 3) for k, v in features.items()},
        "note": "；".join(dict.fromkeys(notes)),
    }