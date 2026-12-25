"""可商用、非 eSpeak 的英语 IPA 生成桥（build-time only，v1.16）。

优先级：
1. 读取 Misaki（Apache-2.0）自带的英语 gold/silver 词典，取其标准美式音标；
2. 对本项目词库中的英式拼写、派生词、复合词，用本模块自有的拼写变体与
   词素组合规则生成 IPA（标注 ``cijie_morph_ipa``）；
3. 极少数词典与规则都未覆盖的词，用本项目手写的标准 IPA 例外表
   （标注 ``cijie_rule_ipa``）。

本模块不依赖 eSpeak NG / piper-tts，也不把 Misaki 原始词典打包进本项目；
只在构建期读取已安装的 Misaki 词典并将结果写入词库，来源在 ``ipa_source``
与 ``docs/PROVENANCE.md`` 中透明记录。
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, Mapping, Optional, Tuple

from .manual_ipa import MANUAL_IPA
from .ipa import normalize_ipa_style

MISAKI_LICENSE = "Apache-2.0"
_MANUAL_VARIANTS = {
    "manoeuvre": "maneuver",
    "pretence": "pretense",
    "sulphuric": "sulfuric",
    "liveable": "livable",
    "loveable": "lovable",
    "moveable": "movable",
    "knowledgable": "knowledgeable",
    "cancelation": "cancellation",
    "ostler": "hostler",
    "paneer": "panir",
    "medallist": "medalist",
}
_BASE_STRESS_PREFIXES = frozenset(
    {"over", "under", "re", "un", "pre", "post", "inter", "sub", "bio", "anti", "auto", "de", "dis", "mis", "non", "semi", "multi"}
)
_PREFIX_IPA = {
    "over": "ˌoʊvər",
    "under": "ˌəndər",
    "re": "ˌri",
    "un": "ˌən",
    "pre": "ˌpri",
    "post": "ˌpoʊst",
    "inter": "ˌɪntər",
    "sub": "ˌsəb",
    "bio": "ˌbaɪoʊ",
    "anti": "ˌænti",
    "auto": "ˌɔtoʊ",
    "de": "ˌdi",
    "dis": "ˌdɪs",
    "mis": "ˌmɪs",
    "non": "ˌnɑn",
    "semi": "ˌsɛmi",
    "multi": "ˌməlti",
}
_SUFFIX_IPA = {
    "able": "əbəl",
    "ible": "əbəl",
    "ism": "ɪzəm",
    "ist": "ɪst",
    "less": "ləs",
    "ness": "nəs",
    "ful": "fəl",
    "ment": "mənt",
    "ly": "li",
}
# 去掉词尾 -ical 的 /əl/ 得到 -ic 形容词读音。
_TRIM_ICAL = {"diabolic": "diabolical", "metaphoric": "metaphorical"}
# 极少数无法由词典+词素规则稳定生成的词，按标准美式 IPA 手写。
_RULE_OVERRIDES: Dict[str, str] = {
    "plugin": "ˈpləgɪn",
    "impulsivity": "ɪmˌpəlsˈɪvəti",
    "unironically": "ˌənˌaɪrˈɑnɪkli",
    "engadget": "ˈɛngæʤɪt",
    "chive": "ʧˈaɪv",
    "crenellation": "ˌkrɛnəˈleɪʃən",
    "medallist": "mˈɛdəlɪst",
}

_KOKORO_TO_IPA = {
    "A": "eɪ",
    "I": "aɪ",
    "O": "oʊ",
    "W": "aʊ",
    "Y": "ɔɪ",
}
_ALLOWED_RE = re.compile(r"[a-zʤʧəɪɛæʌʊɑɔˈˌŋθðʃʒɜ]+")


@lru_cache(maxsize=1)
def _misaki_entries() -> Dict[str, str]:
    """读取 Misaki 的英语 gold/silver 词典，转换为本项目 IPA 记号。"""
    try:
        import misaki
    except Exception as exc:  # pragma: no cover - build-time dependency
        raise RuntimeError(
            "构建 IPA 需要 misaki（Apache-2.0）：pip install --no-deps misaki"
        ) from exc
    data_dir = Path(misaki.__file__).resolve().parent / "data"
    entries: Dict[str, str] = {}
    for name in ("us_silver.json", "us_gold.json"):
        path = data_dir / name
        if not path.exists():
            continue
        raw = json.loads(path.read_text(encoding="utf-8"))
        for key, value in raw.items():
            if isinstance(value, dict):
                value = value.get("DEFAULT") or next(iter(value.values()), "")
            if value:
                entries[str(key).lower()] = str(value)
    if not entries:
        raise RuntimeError("未读取到 Misaki 英语词典（us_gold/us_silver）")
    return entries


def load_ipa_lexicon() -> Dict[str, str]:
    """公开的词典加载入口（带缓存），构建脚本可预加载一次。"""
    return _misaki_entries()


def normalize_ipa_style(text: str) -> str:
    """把 Misaki/Kokoro 音标规范到本项目 CMU 风格 IPA。"""
    if not text:
        return ""
    s = text.strip()
    for k, v in _KOKORO_TO_IPA.items():
        s = s.replace(k, v)
    s = s.replace("ɹ", "r").replace("ɾ", "t").replace("ɡ", "g")
    s = s.replace("ᵊ", "ə").replace("ᵻ", "ɪ").replace("ɐ", "ə")
    # v1.59：保留 /ʌ/，不再与 /ə/ 合并；旧稿重读 ə 在下方统一校正。
    s = s.replace("ʲ", "").replace("ˑ", "").replace("ː", "")
    s = s.replace("dʒ", "ʤ").replace("tʃ", "ʧ")
    # 成音节词尾 n：button /ˈbətn/ → /ˈbətən/，保证音节数正确。
    # 排除 r/l/m 等可合法作音节尾辅音的字母（corn/earn 不应加 ə）。
    s = re.sub(r"([bcdfgkptszvn])n$", r"\1ən", s)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[ˈˌ]+$", "", s)
    from .ipa import normalize_legacy_stress
    return normalize_legacy_stress(s)


def _spelling_variants(word: str) -> list[str]:
    out: list[str] = []
    if word in _MANUAL_VARIANTS:
        out.append(_MANUAL_VARIANTS[word])
    for a, b in (
        ("isations", "izations"),
        ("isation", "ization"),
        ("isers", "izers"),
        ("iser", "izer"),
        ("ised", "ized"),
        ("ises", "izes"),
        ("ising", "izing"),
        ("ise", "ize"),
        ("ysed", "yzed"),
        ("ysing", "yzing"),
        ("yse", "yze"),
    ):
        if word.endswith(a):
            out.append(word[: -len(a)] + b)
    if "our" in word:
        out.append(word.replace("our", "or"))
    if word.endswith("re"):
        out.append(word[:-2] + "er")
    if "ae" in word:
        out.append(word.replace("ae", "e"))
    if "oe" in word:
        out.append(word.replace("oe", "e"))
    if word.endswith("ogue"):
        out.append(word[:-4] + "og")
    if word.endswith("mme"):
        out.append(word[:-1])
    for a, b in (
        ("defence", "defense"),
        ("offence", "offense"),
        ("pretence", "pretense"),
        ("sulph", "sulf"),
    ):
        if a in word:
            out.append(word.replace(a, b))
    return [w for w in dict.fromkeys(out) if w != word]


def _strip_primary_stress(ipa: str) -> str:
    return ipa.replace("ˈ", "")


def _shift_primary_to_secondary(ipa: str) -> str:
    s = ipa.replace("ˈ", "ˌ")
    return re.sub(r"^ˌ", "", s)


def _compose_parts(a: str, b: str, left_word: str = "") -> str:
    """复合词组合：普通复合词主重音在第一成分；前缀派生词主重音在词根。"""
    if left_word in _PREFIX_IPA:
        base = b if "ˈ" in b else b
        return _PREFIX_IPA[left_word] + base
    right = _shift_primary_to_secondary(b)
    return a + right


def generate_ipa(word: str, entries: Optional[Mapping[str, str]] = None) -> Tuple[str, str]:
    """返回 ``(ipa, ipa_source)``。

    来源值：
    - ``misaki_lexicon_ipa``：Misaki Apache-2.0 英语词典；
    - ``cijie_morph_ipa``：本项目拼写变体/复合词/词素规则生成；
    - ``cijie_rule_ipa``：本项目手写例外表。
    """
    w = (word or "").strip().lower()
    if not w:
        return "", ""
    # v1.41：人工校订的标准美式 IPA 优先，覆盖所有非词典兜底词。
    if w in MANUAL_IPA:
        return normalize_ipa_style(MANUAL_IPA[w]), "cijie_manual_ipa"
    if w in _RULE_OVERRIDES:
        return _RULE_OVERRIDES[w], "cijie_rule_ipa"
    lex = entries if entries is not None else _misaki_entries()
    if w in lex:
        ipa = normalize_ipa_style(lex[w])
        if ipa and _ALLOWED_RE.fullmatch(ipa):
            return ipa, "misaki_lexicon_ipa"
    # 英式拼写/规则变体。
    for variant in _spelling_variants(w):
        if variant in lex:
            ipa = normalize_ipa_style(lex[variant])
            if ipa and _ALLOWED_RE.fullmatch(ipa):
                return ipa, "cijie_morph_ipa"
    # -ical → -ic 词尾裁剪。
    if w in _TRIM_ICAL and _TRIM_ICAL[w] in lex:
        base = normalize_ipa_style(lex[_TRIM_ICAL[w]])
        if base.endswith("əl"):
            ipa = base[:-2]
            if ipa and _ALLOWED_RE.fullmatch(ipa):
                return ipa, "cijie_morph_ipa"
    # 派生后缀：-able/-ism/-ness 等不能按独立词读音拼接（如 able 单独读 /eɪbəl/）。
    for suffix, suffix_ipa in _SUFFIX_IPA.items():
        if w.endswith(suffix) and len(w) > len(suffix) + 2:
            stem = w[: -len(suffix)]
            candidates = [stem, stem + "e"]
            if stem.endswith("i"):
                candidates.append(stem[:-1] + "y")
            if len(stem) > 2 and stem[-1] == stem[-2]:
                candidates.append(stem[:-1])
            for base_word in candidates:
                if base_word in lex:
                    base_ipa = normalize_ipa_style(lex[base_word])
                    if base_ipa and _ALLOWED_RE.fullmatch(base_ipa + suffix_ipa):
                        return base_ipa + suffix_ipa, "cijie_morph_ipa"
    # 复合词/词素组合：优先找能让两个成分都命中词典的切分；长成分优先。
    best: Optional[Tuple[int, int, str]] = None
    for i in range(2, len(w) - 1):
        left, right = w[:i], w[i:]
        if len(left) < 2 or len(right) < 2:
            continue
        if left in _PREFIX_IPA and right in lex:
            r_norm = normalize_ipa_style(lex[right])
            if r_norm:
                composed = _compose_parts("", r_norm, left)
                if _ALLOWED_RE.fullmatch(composed):
                    score = min(len(left), len(right)) * 10 + len(left) + len(right) + 5
                    if best is None or score > best[0]:
                        best = (score, i, composed)
            continue
        l_ipa = lex.get(left)
        r_ipa = lex.get(right)
        if l_ipa is None:
            for v in _spelling_variants(left):
                if v in lex:
                    l_ipa = lex[v]
                    l_src = "cijie_morph_ipa"
                    break
        if r_ipa is None:
            for v in _spelling_variants(right):
                if v in lex:
                    r_ipa = lex[v]
                    r_src = "cijie_morph_ipa"
                    break
            else:
                r_src = "misaki_lexicon_ipa"
        if l_ipa is None or r_ipa is None:
            continue
        l_norm = normalize_ipa_style(str(l_ipa))
        r_norm = normalize_ipa_style(str(r_ipa))
        if not l_norm or not r_norm:
            continue
        composed = _compose_parts(l_norm, r_norm, left)
        if not _ALLOWED_RE.fullmatch(composed):
            continue
        score = min(len(left), len(right)) * 10 + len(left) + len(right)
        if best is None or score > best[0]:
            best = (score, i, composed)
    if best is not None:
        return best[2], "cijie_morph_ipa"
    # 最后兜底：避免返回空串；正常构建时不应走到这里。
    return "", ""