"""文本级难度画像（Text Profile，原创轻量实现）。

把词库中的阶段/CJI/GAI 映射到一篇英文文本的词元上，输出：
- 词元数、不同词数；
- 词库覆盖率；
- 各阶段/学段词元占比；
- 平均 CJI / 平均学段；
- 相对某个已学学段的「新词」比例与词表。

它是词级算法的文本级聚合，不是完整的句法可读性公式；用于检查学习材料
是否真的落在目标学段附近，避免「单词表分级了，短文却超纲」。
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from .lemmatize import candidate_lemmas
from .stages import STAGES

_TOKEN_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
_GRADE_ORDER = {"G1": 1, "G2": 2, "G3": 3, "G4": 4, "G5": 5, "G6": 6, "G7": 7}
_STAGE_ORDER = {s.code: s.level for s in STAGES}


def load_lexicon_rows(path: str | Path) -> List[Dict[str, str]]:
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def tokenize_text(text: str) -> List[str]:
    return [m.group(0).lower().replace("’", "'") for m in _TOKEN_RE.finditer(text or "")]


def _lookup_token(token: str, lexicon: Mapping[str, Mapping[str, str]]) -> Optional[Mapping[str, str]]:
    if token in lexicon:
        return lexicon[token]
    if token.endswith("'s") and token[:-2] in lexicon:
        return lexicon[token[:-2]]
    for cand in candidate_lemmas(token):
        if cand in lexicon:
            return lexicon[cand]
    return None


def profile_text(
    text: str,
    lexicon_rows: Sequence[Mapping[str, str]],
    *,
    known_band: Optional[str] = None,
    known_stage: Optional[str] = None,
) -> Dict[str, Any]:
    """对文本做词级覆盖、阶段分布与新词分析。

    ``known_band``（G1–G7）或 ``known_stage``（S1–S6）表示学习者已掌握的边界；
    超出边界的词计入 ``new_words``。
    """
    lex = {str(r.get("word", "")).strip().lower(): r for r in lexicon_rows if r.get("word")}
    tokens = tokenize_text(text)
    known = 0
    stage_counts = {s.code: 0 for s in STAGES}
    grade_counts = {g: 0 for g in _GRADE_ORDER}
    cji_values: List[float] = []
    matched_tokens: List[Mapping[str, str]] = []
    unknown: List[str] = []
    new_words: List[str] = []
    seen_new = set()
    seen_unknown = set()
    lemmatized: List[Dict[str, str]] = []
    seen_lemma_pairs = set()

    known_band_level = _GRADE_ORDER.get((known_band or "").strip().upper())
    known_stage_level = _STAGE_ORDER.get((known_stage or "").strip().upper())
    if known_band and known_band_level is None:
        raise ValueError(f"未知 known_band：{known_band!r}")
    if known_stage and known_stage_level is None:
        raise ValueError(f"未知 known_stage：{known_stage!r}")

    for tok in tokens:
        row = _lookup_token(tok, lex)
        if row is None:
            if tok not in seen_unknown:
                seen_unknown.add(tok)
                unknown.append(tok)
            continue
        known += 1
        matched_tokens.append(row)
        base_word = str(row.get("word", "")).strip().lower()
        if base_word and tok != base_word and (tok, base_word) not in seen_lemma_pairs:
            seen_lemma_pairs.add((tok, base_word))
            lemmatized.append({"form": tok, "lemma": base_word})
        stage = str(row.get("stage_code", "")).strip().upper()
        if stage in stage_counts:
            stage_counts[stage] += 1
        band = str(row.get("grade_band", "")).strip().upper()
        if band in grade_counts:
            grade_counts[band] += 1
        try:
            cji_values.append(float(row.get("cji", "")))
        except ValueError:
            pass
        is_new = False
        if known_band_level is not None and band in _GRADE_ORDER:
            is_new = _GRADE_ORDER[band] > known_band_level
        elif known_stage_level is not None and stage in _STAGE_ORDER:
            is_new = _STAGE_ORDER[stage] > known_stage_level
        if is_new:
            key = base_word or tok
            if key not in seen_new:
                seen_new.add(key)
                new_words.append(key)

    n_tokens = len(tokens)
    n_unique = len(set(tokens))
    stage_share = {
        k: (round(v / known, 4) if known else 0.0) for k, v in stage_counts.items()
    }
    grade_share = {
        k: (round(v / known, 4) if known else 0.0) for k, v in grade_counts.items()
    }
    dominant_stage = None
    if known:
        dominant_stage = max(stage_counts, key=stage_counts.get)
    mean_stage_level = None
    if matched_tokens:
        levels = [_STAGE_ORDER.get(str(r.get("stage_code", "")).upper()) for r in matched_tokens]
        levels = [x for x in levels if x]
        if levels:
            mean_stage_level = round(sum(levels) / len(levels), 2)

    return {
        "n_tokens": n_tokens,
        "n_unique_tokens": n_unique,
        "n_known_tokens": known,
        "lexicon_coverage": round(known / n_tokens, 4) if n_tokens else 0.0,
        "mean_cji": round(sum(cji_values) / len(cji_values), 2) if cji_values else None,
        "mean_stage_level": mean_stage_level,
        "dominant_stage": dominant_stage,
        "stage_counts": stage_counts,
        "stage_share": stage_share,
        "grade_counts": grade_counts,
        "grade_share": grade_share,
        "unknown_words": sorted(unknown),
        "lemmatized_tokens": lemmatized[:40],
        "n_lemmatized_tokens": len(lemmatized),
        "known_band": known_band,
        "known_stage": known_stage,
        "new_words": sorted(new_words),
        "new_word_token_ratio": round(len(new_words) / n_unique, 4) if n_unique else 0.0,
        "note": "基于内置词表的词级画像，含轻量词形还原；未登录词和句法复杂度仍会影响判断，不能替代人工审读。",
    }