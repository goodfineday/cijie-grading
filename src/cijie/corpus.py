"""从自有语料估计词频（维度 F 的 zipf 输入）。

用户可把自己拥有版权或公有领域的文本喂给 `build_frequency_table`，
得到每个词的 zipf 值（每十亿词频次的对数），完全不依赖外部词表。
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, Iterable, List

WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


def tokenize(text: str) -> List[str]:
    """切分为小写词形；保留内部撇号与连字符，并做简单规范化。"""
    tokens = []
    for tok in WORD_RE.findall(text):
        tok = tok.lower().replace("’", "'")
        tokens.append(tok)
    return tokens


def build_frequency_table(
    texts: Iterable[str], min_count: int = 1
) -> List[Dict[str, object]]:
    """统计词频并换算 zipf = log10(count / total * 1e9)。"""
    counter: Counter = Counter()
    for text in texts:
        counter.update(tokenize(text))
    total = sum(counter.values())
    if total == 0:
        return []
    rows: List[Dict[str, object]] = []
    for word, count in counter.most_common():
        if count < min_count:
            continue
        zipf = math.log10(count / total * 1e9)
        rows.append(
            {
                "word": word,
                "count": count,
                "share": count / total,
                "zipf": round(zipf, 3),
            }
        )
    return rows


def write_frequency_tsv(rows: Iterable[Dict[str, object]], out_path: str) -> int:
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write("word\tcount\tshare\tzipf\n")
        n = 0
        for r in rows:
            fh.write(f"{r['word']}\t{r['count']}\t{r['share']:.8f}\t{r['zipf']}\n")
            n += 1
    return n