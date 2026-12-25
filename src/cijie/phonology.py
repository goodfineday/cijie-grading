"""维度 P：语音负荷（Phonological Load）。

优先使用标注的国际音标（IPA）计算；未提供 IPA 时退化为拼写估计（estimated=True）。
分量：音节数、最长辅音串、标记性音素、非首音节重音。
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

DIMENSION = "P"

STRESS_PRIMARY = "ˈ"
STRESS_SECONDARY = "ˌ"
_STRESS_MARKS = {STRESS_PRIMARY, STRESS_SECONDARY}

# 多字符 IPA 符号（按长度降序匹配）
_MULTI_SYMBOLS: Tuple[str, ...] = tuple(
    sorted(
        [
            "aɪə", "aʊə",
            "tʃ", "dʒ",
            "eɪ", "aɪ", "ɔɪ", "aʊ", "oʊ", "əʊ",
            "ɪə", "eə", "ʊə",
            "iː", "ɑː", "ɔː", "uː", "ɜː",
        ],
        key=len,
        reverse=True,
    )
)

VOWEL_PHONES = frozenset(
    [
        "iː", "ɪ", "e", "æ", "ɑː", "ɒ", "ɔː", "ʊ", "uː", "ʌ", "ɜː", "ə",
        "eɪ", "aɪ", "ɔɪ", "aʊ", "əʊ", "oʊ", "ɪə", "eə", "ʊə", "aɪə", "aʊə",
        "ɝ", "ɚ", "i", "u", "ɑ", "ɔ", "ɛ", "ɜ",
    ]
)

# 对二语学习者相对“标记性”更高的音素
MARKED_PHONES = frozenset(["ʒ", "ð", "θ", "ɜː", "ɔɪ", "ʊə", "eə", "aɪə", "aʊə"])

# 分量权重（IPA 模式）
W_SYLLABLE = 0.45
W_CLUSTER = 0.25
W_MARKED = 0.20
W_STRESS = 0.10

# 分量权重（拼写估计模式）
EW_SYLLABLE = 0.50
EW_CLUSTER = 0.30
EW_MARKED = 0.20

VOWEL_LETTERS = "aeiouy"


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def tokenize_ipa(ipa: str) -> List[str]:
    """把 IPA 字符串切分为音素序列，保留重音符号 ˈ / ˌ。"""
    s = ipa.strip().strip("/[]")
    for ch in (" ", ".", "‿", "|"):
        s = s.replace(ch, "")
    tokens: List[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch in _STRESS_MARKS:
            tokens.append(ch)
            i += 1
            continue
        matched = False
        for sym in _MULTI_SYMBOLS:
            if s.startswith(sym, i):
                tokens.append(sym)
                i += len(sym)
                matched = True
                break
        if matched:
            continue
        if ch == "ː" and tokens:
            tokens[-1] = tokens[-1] + "ː"
            i += 1
            continue
        tokens.append(ch)
        i += 1
    return tokens


def _max_consonant_run(phones: List[str]) -> int:
    best = 0
    run = 0
    for p in phones:
        if p in VOWEL_PHONES:
            run = 0
        else:
            run += 1
            best = max(best, run)
    return best


def _stress_shift(tokens: List[str], syllables: int) -> bool:
    if syllables <= 1 or STRESS_PRIMARY not in tokens:
        return False
    idx = tokens.index(STRESS_PRIMARY)
    nuclei_before = sum(1 for t in tokens[:idx] if t in VOWEL_PHONES)
    return nuclei_before >= 1


@dataclass
class PhonologyResult:
    dimension: str = DIMENSION
    score: float = 0.0
    estimated: bool = False
    syllables: int = 0
    phoneme_count: int = 0
    max_cluster: int = 0
    marked_phones: List[str] = field(default_factory=list)
    stress_shift: bool = False
    tokens: List[str] = field(default_factory=list)
    components: Dict[str, float] = field(default_factory=dict)


def score_phonology_ipa(ipa: str) -> PhonologyResult:
    """基于 IPA 计算语音负荷。

    P = clip(0.45*p_syl + 0.25*p_cluster + 0.20*p_marked + 0.10*p_stress, 0, 1)
        p_syl     = clip((音节数 - 1) / 4, 0, 1)
        p_cluster = clip((最长辅音串长度 - 1) / 3, 0, 1)
        p_marked  = min(1, 标记性音素数 / 2.5)
        p_stress  = 1 若多音节且主重音不在第一音节，否则 0
    """
    tokens = tokenize_ipa(ipa)
    phones = [t for t in tokens if t not in _STRESS_MARKS]
    syllables = sum(1 for t in phones if t in VOWEL_PHONES)
    if syllables == 0:
        raise ValueError(f"IPA {ipa!r} 中未识别到元音音素，无法计算音节数")

    max_cluster = _max_consonant_run(phones)
    marked = sorted({t for t in phones if t in MARKED_PHONES})
    shift = _stress_shift(tokens, syllables)

    p_syl = clip01((syllables - 1) / 4.0)
    p_cluster = clip01((max_cluster - 1) / 3.0)
    p_marked = min(1.0, len(marked) / 2.5)
    p_stress = 1.0 if shift else 0.0

    score = clip01(
        W_SYLLABLE * p_syl
        + W_CLUSTER * p_cluster
        + W_MARKED * p_marked
        + W_STRESS * p_stress
    )
    return PhonologyResult(
        score=round(score, 6),
        estimated=False,
        syllables=syllables,
        phoneme_count=len(phones),
        max_cluster=max_cluster,
        marked_phones=marked,
        stress_shift=shift,
        tokens=tokens,
        components={
            "syllables": round(p_syl, 6),
            "cluster": round(p_cluster, 6),
            "marked": round(p_marked, 6),
            "stress_shift": round(p_stress, 6),
        },
    )


def normalize_espeak_ipa(ipa_text: str) -> str:
    """把 piper-tts 内置 eSpeak NG 的 en-us 音素输出规范到词库的 CMU 风格。

    关键修复（v1.13）：
    - 保留成音节辅音（n̩/l̩/m̩）为 ə+n/l/m，避免 glutton 变成 glˈən；
    - 喉塞音 ʔ 在成音节鼻音前还原为 t（button/glutton → ...tən）；
    - 保留 ɜ/ɚ 的 r 色彩，ɹ→r、ɾ→t、ɡ→g，去掉 ʲ/ː/ˑ 与句末重音；
    - v1.59 起保留 ʌ（重读 STRUT）与 ɜ（r 化为 ɜr 或非重读 ər），不再把 ʌ 压成 ə。
    """
    if not ipa_text:
        return ""
    s = unicodedata.normalize("NFC", ipa_text)
    s = s.replace("ɡ", "g").replace("ɹ", "r").replace("ɾ", "t")
    for a, b in (
        ("n̩", "ən"), ("l̩", "əl"), ("m̩", "əm"),
        ("ŋ̩", "əŋ"), ("r̩", "ər"),
    ):
        s = s.replace(a, b)
    # eSpeak 用 ʔ 表示舌尖闪音/喉塞；成音节鼻音前应还原为 t。
    s = re.sub(r"ʔ(?=ə)", "t", s).replace("ʔ", "")
    for a, b in (
        ("ᵻ", "ɪ"), ("ɚ", "ər"), ("ɝ", "ər"),
        ("ɐ", "ə"), ("ʲ", ""), ("ː", ""), ("ˑ", ""),
        ("dʒ", "ʤ"), ("tʃ", "ʧ"), ("rr", "r"),
    ):
        s = s.replace(a, b)
    # eSpeak 的 ɜ 在重读音节对应 NURSE，保留为 ɜr；非重读再并回 ər。
    s = s.replace("ɜ", "\x01")
    s = re.sub(
        r"([ˈˌ][^əɪɛæʌɑɔʊuɐ]*?)\x01",
        lambda m: m.group(1) + "ɜr",
        s,
    )
    s = s.replace("\x01", "ər")
    s = re.sub(r"\s+", "", s)
    return re.sub(r"[ˈˌ]+$", "", s)


def estimate_syllables(letters: str) -> int:
    """无 IPA 时的音节数估计（元音组计数法，处理词尾不发音 e 与 -le 音节）。"""
    groups = re.findall(r"[aeiouy]+", letters)
    syllables = len(groups)
    if (
        letters.endswith("e")
        and not letters.endswith(("le", "re"))
        and len(letters) > 3
        and syllables >= 2
        and letters[-2] not in VOWEL_LETTERS
    ):
        syllables -= 1
    return max(1, syllables)


def score_phonology_spelling(word: str) -> PhonologyResult:
    """无 IPA 时的拼写估计（标注 estimated=True）。

    P_est = clip(0.50*p_syl + 0.30*p_cluster + 0.20*p_marked, 0, 1)
        p_syl     = clip((估计音节数 - 1) / 4, 0, 1)
        p_cluster = clip((最长辅音字母串 - 1) / 3, 0, 1)
        p_marked  = min(1, 二合/三合字母数 / 3)   # th/sh/ch/ph/gh/wh/ck/ng
    """
    letters = re.sub(r"[^a-z]", "", word.lower())
    if not letters:
        raise ValueError(f"无法从 {word!r} 中提取英文字母")

    syllables = estimate_syllables(letters)
    runs = [len(r) for r in re.findall(r"[^aeiouy]+", letters)]
    max_cluster = max(runs) if runs else 0
    digraphs = re.findall(r"th|sh|ch|ph|gh|wh|ck|ng", letters)

    p_syl = clip01((syllables - 1) / 4.0)
    p_cluster = clip01((max_cluster - 1) / 3.0)
    p_marked = min(1.0, len(digraphs) / 3.0)

    score = clip01(EW_SYLLABLE * p_syl + EW_CLUSTER * p_cluster + EW_MARKED * p_marked)
    return PhonologyResult(
        score=round(score, 6),
        estimated=True,
        syllables=syllables,
        phoneme_count=0,
        max_cluster=max_cluster,
        marked_phones=digraphs,
        stress_shift=False,
        tokens=[],
        components={
            "syllables": round(p_syl, 6),
            "cluster": round(p_cluster, 6),
            "marked": round(p_marked, 6),
            "stress_shift": 0.0,
        },
    )


def score_phonology(word: str, ipa: str | None = None) -> PhonologyResult:
    if ipa and ipa.strip():
        return score_phonology_ipa(ipa)
    return score_phonology_spelling(word)