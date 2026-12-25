"""v1.59 标准美式 IPA 转换与规范化工具（build-time only）。

约定（与主流美式学习词典一致，不再把 /ʌ/ 写成 /ə/）：
- 重读 STRUT 元音写作 ``ʌ``，非重读中央元音写作 ``ə``；
- 重读 NURSE 元音写作 ``ɜr``，非重读 r 化元音写作 ``ər``；
- 双元音写作 ``eɪ / aɪ / ɔɪ / aʊ / oʊ``；
- 塞擦音沿用项目记号 ``ʧ / ʤ``，长音不写 ``ː``；
- 多音节词必须带主重音 ``ˈ``；多读音词优先采用 CMUdict 的首个（citation）变体。
"""

from __future__ import annotations

import re
from typing import Iterable, List, Optional, Sequence, Tuple

VOWEL_PHONES = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}

_ARPABET_BASE = {
    "AA": "ɑ", "AE": "æ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ",
    "B": "b", "CH": "ʧ", "D": "d", "DH": "ð", "EH": "ɛ",
    "EY": "eɪ", "F": "f", "G": "g", "HH": "h", "IH": "ɪ",
    "IY": "i", "JH": "ʤ", "K": "k", "L": "l", "M": "m",
    "N": "n", "NG": "ŋ", "OW": "oʊ", "OY": "ɔɪ", "P": "p",
    "R": "r", "S": "s", "SH": "ʃ", "T": "t", "TH": "θ",
    "UH": "ʊ", "UW": "u", "V": "v", "W": "w", "Y": "j",
    "Z": "z", "ZH": "ʒ",
}


_VALID_ONSETS = frozenset({
    "p", "b", "t", "d", "k", "g", "f", "v", "θ", "ð", "s", "z", "ʃ", "ʒ", "h", "ʧ", "ʤ", "m", "n", "l", "r", "w", "j",
    "pl", "pr", "pj", "bl", "br", "bj", "tr", "tw", "dr", "dw", "kl", "kr", "kw", "gl", "gr", "gw", "fl", "fr", "fj",
    "θr", "θj", "ʃr", "ʃw", "sl", "sm", "sn", "sw", "sp", "st", "sk", "sf", "vj", "hj", "mj", "nj", "lj",
    "spl", "spr", "str", "skr", "skw", "spj", "stj", "skj",
})


def _onset_length(cluster: Sequence[str]) -> int:
    """在辅音串中选择最长的合法英语音节首（最多 3 个辅音），用于放置重音符号。"""
    if not cluster:
        return 0
    for n in (3, 2, 1):
        if len(cluster) >= n and "".join(cluster[-n:]) in _VALID_ONSETS:
            return n
    return 1


def _split_phone(token: str) -> Tuple[str, int]:
    m = re.fullmatch(r"([A-Z]+)([012])?", token.upper().strip())
    if not m:
        return token.upper(), 0
    return m.group(1), int(m.group(2) or 0)


def cmu_line_to_ipa(line: str) -> str:
    """把单行 ARPAbet（如 ``D AH1 Z``）转成项目标准 IPA。"""
    raw = [_split_phone(tok) for tok in str(line or "").split() if tok.strip()]
    if not raw:
        return ""
    vowel_indexes = [i for i, (base, _stress) in enumerate(raw) if base in VOWEL_PHONES]
    markers: List[str] = [""] * len(raw)
    if len(vowel_indexes) > 1:
        for i in vowel_indexes:
            base, stress = raw[i]
            if stress <= 0:
                continue
            prev_i = max([j for j in vowel_indexes if j < i], default=-1)
            onset = [_ARPABET_BASE.get(raw[j][0], raw[j][0]).lower() for j in range(prev_i + 1, i)] if prev_i >= 0 else [_ARPABET_BASE.get(raw[j][0], raw[j][0]).lower() for j in range(0, i)]
            start = i - _onset_length(onset)
            markers[start] = "ˈ" if stress == 1 else "ˌ"
        if "ˈ" not in markers:
            first_vowel = vowel_indexes[0]
            markers[0] = "ˈ"
    out: List[str] = []
    for i, (base, stress) in enumerate(raw):
        if markers[i]:
            out.append(markers[i])
        if base == "AH":
            out.append("ʌ" if stress > 0 else "ə")
        elif base == "ER":
            out.append("ɜr" if stress > 0 else "ər")
        elif base in _ARPABET_BASE:
            out.append(_ARPABET_BASE[base])
        # 未知符号直接跳过，避免把 ARPAbet 原样泄漏到词库
    s = "".join(out)
    s = re.sub(r"[ˈˌ]+", lambda m: "ˈ" if "ˈ" in m.group(0) else "ˌ", s)
    return single_primary_stress(s)


def choose_cmu_pronunciation(pronunciations: Sequence[str]) -> Optional[str]:
    """优先取首个 citation 读音；若它不含主重音而后续变体含主重音，则取首个含主重音的变体。"""
    vals = [p for p in pronunciations if p and "__IGNORE__" not in p]
    if not vals:
        return None
    first = vals[0]
    if any(_split_phone(t)[1] == 1 for t in first.split()):
        return first
    for p in vals[1:]:
        if any(_split_phone(t)[1] == 1 for t in p.split()):
            return p
    return first


def batch_cmu_pronunciations(words: Sequence[str]):
    """批量读取 CMUdict（通过 eng_to_ipa 的 SQL 词典），返回与输入等长的 ARPAbet 列表。"""
    try:
        import eng_to_ipa
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("构建 IPA 需要 eng-to-ipa（CMUdict）") from exc
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return eng_to_ipa.get_cmu(list(words))


def normalize_ipa_style(text: str) -> str:
    """规范化第三方 IPA 记号，保留 /ʌ/ 与 /ɜr/，不再压成 /ə/。"""
    if not text:
        return ""
    s = str(text).strip().strip("/[]")
    s = s.replace("ɡ", "g").replace("ɹ", "r").replace("ɾ", "t")
    s = s.replace("ᵊ", "ə").replace("ᵻ", "ɪ").replace("ɐ", "ə")
    s = s.replace("ʲ", "").replace("ˑ", "").replace("ː", "")
    s = s.replace("dʒ", "ʤ").replace("tʃ", "ʧ")
    s = re.sub(r"([bcdfgkptszvn])n$", r"\1ən", s)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[ˈˌ]+$", "", s)
    s = normalize_legacy_stress(s)
    return single_primary_stress(s)


def normalize_legacy_stress(text: str) -> str:
    """修正旧稿“重读音节也写 ə”的约定：重读 ə→ʌ，重读 ər→ɜr，非重读保持。"""
    s = str(text or "").strip()
    if not s:
        return ""
    parts = re.split(r"([ˈˌ])", s)
    out: List[str] = []
    i = 0
    vowels = set("aeiouæɑɔɛɜəɪʊʌ")
    while i < len(parts):
        part = parts[i]
        if part in ("ˈ", "ˌ") and i + 1 < len(parts):
            stress = part
            body = parts[i + 1]
            # 只看重读单元音节的第一个元音；后续非重读 ə 保持不变。
            vpos = next((k for k, ch in enumerate(body) if ch in vowels), None)
            if vpos is not None and body[vpos] == "ə":
                repl = "ɜr" if body[vpos:vpos + 2] == "ər" else "ʌ"
                body = body[:vpos] + repl + body[vpos + len(repl):]
            out.append(stress + body)
            i += 2
        else:
            out.append(part)
            i += 1
    return "".join(out)


def single_primary_stress(s: str) -> str:
    """保证多音节词只有一个主重音 ˈ；重复的额外主重音降为次重音 ˌ。"""
    if not s or s.count("ˈ") <= 1:
        return s
    out: List[str] = []
    seen = False
    for ch in s:
        if ch == "ˈ":
            if seen:
                out.append("ˌ")
                continue
            seen = True
        out.append(ch)
    return "".join(out)


def syllabify(ipa: str) -> List[str]:
    """极简切分（供调试/审计）：按元音音素计数。"""
    from .phonology import tokenize_ipa, VOWEL_PHONES as IPA_VOWELS
    toks = [t for t in tokenize_ipa(ipa) if t not in ("ˈ", "ˌ")]
    syl: List[str] = []
    cur: List[str] = []
    for t in toks:
        cur.append(t)
        if t in IPA_VOWELS:
            syl.append("".join(cur))
            cur = []
    if cur:
        if syl:
            syl[-1] += "".join(cur)
        else:
            syl.append("".join(cur))
    return syl
