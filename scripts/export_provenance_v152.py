"""v1.52 逐条来源台账：为 13,907 条原创核心内容记录来源模块与许可。

输出 ``data/cijie_core_provenance.tsv``，字段：
word, source_module, batch_version, origin, ai_assisted, human_review, license

说明：origin 表示本项目原创撰写；ai_assisted=true 表示 AI 辅助生成，
human_review=false 表示尚未经过真人逐条审读，不冒充真人研究成果。
"""

from __future__ import annotations

import csv
import importlib
import pkgutil
import re
from pathlib import Path
from typing import Dict, List

from cijie import core_content as core_module
import cijie as _pkg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "cijie_core_provenance.tsv"

FIELDS = [
    "word",
    "source_module",
    "batch_version",
    "origin",
    "ai_assisted",
    "human_review",
    "license",
]

# 聚合模块只是转发子模块条目，不作为来源模块。
AGGREGATE_MODULES = {"core_content", "core_content_v151", "core_content_v160"}


def _batch_version(module_name: str) -> str:
    m = re.search(r"_v(\d{3})", module_name)
    if m:
        digits = m.group(1)
        return f"1.{digits[1:]}" if digits.startswith("1") else f"1.{digits}"
    return "initial"


def _module_words(module) -> List[str]:
    words: List[str] = []
    for attr in dir(module):
        if not (attr.endswith("_ENTRIES") or attr == "ENTRIES"):
            continue
        val = getattr(module, attr)
        if not isinstance(val, list) or not val:
            continue
        first = val[0]
        if isinstance(first, dict) and "word" in first:
            words.extend(str(e.get("word", "")).strip().lower() for e in val if isinstance(e, dict))
        elif isinstance(first, (tuple, list)) and len(first) >= 3 and isinstance(first[0], str):
            words.extend(str(e[0]).strip().lower() for e in val if isinstance(e, (tuple, list)) and e)
    return words


def collect_sources() -> Dict[str, Dict[str, str]]:
    """返回 word -> 来源信息，优先采用非聚合的子批次模块。"""
    entries: Dict[str, Dict[str, str]] = {}
    candidates = []
    for modinfo in pkgutil.iter_modules(_pkg.__path__, prefix="cijie."):
        name = modinfo.name.split(".")[-1]
        if not name.startswith("core_content"):
            continue
        if name in ("core_content",):
            continue
        candidates.append(modinfo.name)
    # 子批次优先：聚合模块排在后面，不覆盖已有来源。
    candidates.sort(key=lambda n: (1 if n.split(".")[-1] in AGGREGATE_MODULES else 0, n))
    for modname in candidates:
        try:
            mod = importlib.import_module(modname)
        except Exception:
            continue
        short = modname.split(".")[-1]
        for w in _module_words(mod):
            if not w or w in entries:
                continue
            entries[w] = {
                "word": w,
                "source_module": short,
                "batch_version": _batch_version(short),
                "origin": "cijie_original_authorship",
                "ai_assisted": "true",
                "human_review": "false",
                "license": "CiJie-Original-Content-1.0",
            }
    # v1.58：同形词/多义词核心释义与例句覆盖，来源以覆盖模块为准。
    try:
        from cijie.content_overrides_v158 import CORE_CONTENT_OVERRIDES_V158
    except Exception:
        CORE_CONTENT_OVERRIDES_V158 = []
    for e in CORE_CONTENT_OVERRIDES_V158:
        w = str(e.get("word", "")).strip().lower()
        if not w:
            continue
        entries[w] = {
            "word": w,
            "source_module": "content_overrides_v158",
            "batch_version": "1.58",
            "origin": "cijie_original_authorship",
            "ai_assisted": "true",
            "human_review": "false",
            "license": "CiJie-Original-Content-1.0",
        }
    return entries


def main() -> int:
    sources = collect_sources()
    rows = []
    inline = 0
    for e in core_module.CORE_ENTRIES:
        w = e["word"].strip().lower()
        info = sources.get(w)
        if info is None:
            # 早期基础词条直接写在 core_content.py 内联列表中。
            inline += 1
            info = {
                "word": w,
                "source_module": "core_content_inline",
                "batch_version": "initial",
                "origin": "cijie_original_authorship",
                "ai_assisted": "true",
                "human_review": "false",
                "license": "CiJie-Original-Content-1.0",
            }
        rows.append(info)
    with OUT.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, delimiter="\t", fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"已导出 {len(rows)} 条核心内容来源台账 → {OUT}")
    print(f"覆盖 {len(rows)}/{len(core_module.CORE_ENTRIES)}；其中内联基础词条 {inline} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())