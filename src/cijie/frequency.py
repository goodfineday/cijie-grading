"""自有词频访问层（CiJie-Original-Frequency-1.4）。

v1.30 起，默认词库的 ``zipf`` 来自本项目自建词频画像
（``data/own_corpus/own_frequency_profile.tsv``：Project Gutenberg 公版文本 +
儿童/校园题材加权 + 65 篇本项目原创语料（约 10,700 词），自写脚本计算；
现代语料独有词用经验贝叶斯收缩，v1.35 起形态回退词归零）。本模块让库内评测/诊断
工具默认读取随包词库的自有 ``zipf``；wordfreq 兼容路径已在 v1.33 彻底移除。
"""

from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path
from typing import Callable, Dict, Optional

OWN_FREQUENCY_PROFILE = "CiJie-Original-Frequency-1.4"


def _default_lexicon_path() -> Path:
    from .lexicon import default_data_dir

    return default_data_dir() / "cijie_lexicon.tsv"


@lru_cache(maxsize=4)
def _load_zipf_map(path_str: str) -> Dict[str, float]:
    path = Path(path_str)
    out: Dict[str, float] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = str(row.get("word", "")).strip().lower()
            z = str(row.get("zipf", "")).strip()
            if w and z:
                try:
                    out[w] = float(z)
                except ValueError:
                    continue
    return out


def own_zipf_frequency(word: str, lexicon_path: Optional[str] = None) -> Optional[float]:
    """返回随包词库（自有词频画像）中该词的 zipf；未收录返回 None。"""
    path = Path(lexicon_path) if lexicon_path else _default_lexicon_path()
    key = str(path.resolve()) if path.exists() else str(path)
    return _load_zipf_map(key).get(str(word or "").strip().lower())


def own_zipf_provider(lexicon_path: Optional[str] = None) -> Callable[[str], Optional[float]]:
    """返回 ``word -> zipf | None`` 的自有词频查询函数。"""
    return lambda word: own_zipf_frequency(word, lexicon_path)