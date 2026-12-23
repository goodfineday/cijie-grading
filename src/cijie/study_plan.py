"""v1.33 学习路径生成层：把静态分级词库转成可执行的间隔复习计划。

本模块是 CiJie 原创的确定性排程器：不引入 Anki/FSRS/SuperMemo 等外部算法或数据，
只使用本项目词库字段（grade_band、gai、gai_margin、frequency_evidence、content_flag），
按“新词按 GAI 由易到难 + 1/3/7/14/30 天间隔回顾”的透明规则生成 N 天计划。
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

STUDY_PLAN_SCHEMA = "cijie-study-plan-1.0"
REVIEW_OFFSETS = (1, 3, 7, 14, 30)
_BAND_ORDER = {f"G{i}": i for i in range(1, 8)}


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def select_plan_words(
    rows: Sequence[Mapping[str, Any]],
    *,
    band: Optional[str] = None,
    max_words: int = 600,
    exclude_content_flags: Iterable[str] = ("high",),
    known: Optional[Iterable[str]] = None,
    min_evidence: Optional[Iterable[str]] = None,
) -> List[Dict[str, Any]]:
    """按学段与难度挑选候选词；GAI 升序、同 GAI 按词频降序、再按字母序稳定排序。"""
    known_set = {w.strip().lower() for w in (known or []) if w}
    ev_ok = {e.strip() for e in min_evidence} if min_evidence is not None else None
    banned_flags = {f.strip().lower() for f in exclude_content_flags}
    picked: List[Dict[str, Any]] = []
    for r in rows:
        w = str(r.get("word", "")).strip().lower()
        if not w or w in known_set:
            continue
        if band and str(r.get("grade_band", "")) != band:
            continue
        if str(r.get("content_flag", "none")).strip().lower() in banned_flags:
            continue
        if ev_ok is not None and str(r.get("frequency_evidence", "")) not in ev_ok:
            continue
        picked.append(
            {
                "word": w,
                "grade_band": r.get("grade_band", ""),
                "gai": _as_float(r.get("gai")),
                "cji": _as_float(r.get("cji")),
                "zipf": _as_float(r.get("zipf")),
                "frequency_evidence": r.get("frequency_evidence", ""),
            }
        )
    picked.sort(key=lambda x: (x["gai"], -x["zipf"], x["word"]))
    return picked[: max(0, int(max_words))]


def build_study_plan(
    rows: Sequence[Mapping[str, Any]],
    *,
    band: Optional[str] = None,
    days: int = 30,
    daily_new: int = 20,
    known: Optional[Iterable[str]] = None,
    include_review: bool = True,
    exclude_content_flags: Iterable[str] = ("high",),
) -> Dict[str, Any]:
    if days < 1 or daily_new < 1:
        raise ValueError("days 与 daily_new 必须 >= 1")
    words = select_plan_words(
        rows,
        band=band,
        max_words=days * daily_new,
        known=known,
        exclude_content_flags=exclude_content_flags,
    )
    schedule: List[Dict[str, Any]] = []
    review_map: Dict[int, List[str]] = {d: [] for d in range(1, days + 1)}
    for idx, item in enumerate(words):
        intro_day = idx // daily_new + 1
        if include_review:
            for off in REVIEW_OFFSETS:
                due = intro_day + off
                if due <= days:
                    review_map[due].append(item["word"])
    for day in range(1, days + 1):
        start = (day - 1) * daily_new
        new_words = [x["word"] for x in words[start : start + daily_new]]
        schedule.append(
            {
                "day": day,
                "new": new_words,
                "review": review_map.get(day, []),
                "new_count": len(new_words),
                "review_count": len(review_map.get(day, [])),
            }
        )
    introduced = len(words)
    return {
        "schema": STUDY_PLAN_SCHEMA,
        "band": band or "ALL",
        "days": days,
        "daily_new": daily_new,
        "review_offsets": list(REVIEW_OFFSETS),
        "introduced_total": introduced,
        "new_total": sum(len(x["new"]) for x in schedule),
        "review_events_total": sum(len(x["review"]) for x in schedule),
        "words": [x["word"] for x in words],
        "schedule": schedule,
        "notes": [
            "排程规则为项目原创的透明间隔序列 1/3/7/14/30 天，不复制 Anki/FSRS 实现或数据。",
            "计划只基于词库字段，不包含任何用户隐私或第三方学习记录。",
        ],
    }