"""v1.77 条目级复核状态查询（数据文件由 scripts/build_review_status_v177.py 生成）。"""
from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path
from typing import Dict, Tuple

_DATA = Path(__file__).resolve().parent / "data" / "cijie_review_status_v177.tsv"


@lru_cache(maxsize=1)
def _index() -> Dict[Tuple[str, str], Dict[str, str]]:
    out: Dict[Tuple[str, str], Dict[str, str]] = {}
    if not _DATA.exists():
        return out
    with _DATA.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            out[(r["layer"], r["item_id"].strip().lower())] = dict(r)
    return out


def item_review_status(layer: str, item_id: str) -> Dict[str, str]:
    """返回条目级复核状态；未收录时返回明确的 unknown 状态。"""
    key = (str(layer).strip().lower(), str(item_id).strip().lower())
    hit = _index().get(key)
    if hit:
        return {k: hit[k] for k in ("layer", "item_id", "review_status", "human_reviewed", "evidence_level")}
    return {"layer": key[0], "item_id": key[1], "review_status": "unknown", "human_reviewed": "false", "evidence_level": "synthetic_ai_assisted"}


def review_status_summary() -> Dict[str, object]:
    idx = _index()
    return {"rows": len(idx), "human_reviewed_rows": sum(1 for v in idx.values() if v.get("human_reviewed") == "true"),
            "all_pending_human": all(v.get("human_reviewed") == "false" for v in idx.values()) if idx else True}