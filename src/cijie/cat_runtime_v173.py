"""v1.73 可交互 CAT 原型：基于真实词库词条与原创释义的本地自适应测评。

重要边界
--------
- 题项参数（区分度 a、难度 b）由词条 CJI 与固定种子确定性映射生成，**不是真实标定参数**；
- 所有会话固定 ``synthetic_parameters=True / real_evidence=False``，仅供参考与产品演示，
  不得作为真实学生效度证据，不得用于高利害分流、排名或升学判断；
- 真实使用前必须完成伦理审批、监护人同意、真人试测与 2PL/IRT 参数标定。
"""
from __future__ import annotations

import hashlib
import math
import random
import uuid
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .cat_v169 import DEFAULT_MAX_ITEMS, DEFAULT_MIN_ITEMS, DEFAULT_SE_TARGET, eap_estimate, select_next_item
from .core_content import CORE_ENTRIES
from .sdk import _f, _lex_map

BANK_SEED = 20261273
BANK_SIZE = 120
NOTE = (
    "CAT 交互原型：题项难度由 CJI 映射为模拟参数，不是真实 IRT 标定；"
    "synthetic_parameters=true / real_evidence=false，仅供演示与试点前准备，不作高利害决策。"
)


def _key(seed: int, text: str) -> int:
    h = hashlib.sha256(f"{seed}:{text}".encode("utf-8")).hexdigest()
    return int(h[:12], 16)


def build_item_bank(n_items: int = BANK_SIZE, seed: int = BANK_SEED) -> Dict[str, Any]:
    """从核心原创内容构建确定性 4 选 1 词义选择题库（参数为模拟值）。"""
    n = max(12, min(int(n_items), 240))
    lex = _lex_map()
    by_word: Dict[str, Dict[str, str]] = {}
    for e in CORE_ENTRIES:
        w = str(e.get("word", "")).strip().lower()
        meaning = str(e.get("meaning_zh", "")).strip()
        if w and meaning and w in lex and w not in by_word:
            by_word[w] = e

    pool_by_grade: Dict[str, List[Dict[str, str]]] = {}
    for e in by_word.values():
        g = str(e.get("grade_band", "G1"))
        pool_by_grade.setdefault(g, []).append(e)
    for g in pool_by_grade:
        pool_by_grade[g].sort(key=lambda e: _key(seed, e["word"]))

    ordered: List[Dict[str, str]] = []
    grades = sorted(pool_by_grade)
    # 按学段轮转抽样，保证题库覆盖 G1-G7，而不是只落在低学段。
    idx = {g: 0 for g in grades}
    while len(ordered) < n and any(idx[g] < len(pool_by_grade[g]) for g in grades):
        for g in grades:
            if len(ordered) >= n:
                break
            if idx[g] < len(pool_by_grade[g]):
                ordered.append(pool_by_grade[g][idx[g]])
                idx[g] += 1

    items: List[Dict[str, Any]] = []
    for rank, e in enumerate(ordered):
        row = lex.get(e["word"], {})
        cji = _f(row.get("cji")) or 50.0
        b = max(-2.2, min(2.2, (cji - 50.0) / 15.0))
        a = round(0.8 + 0.8 * (_key(seed + 7, e["word"]) % 1000) / 999.0, 4)
        # 干扰项来自同学段或相邻学段，避免跨度过大造成送分/送命。
        g = str(e.get("grade_band", "G1"))
        gi = grades.index(g) if g in grades else 0
        near = [grades[j] for j in range(max(0, gi - 1), min(len(grades), gi + 2)) if grades[j] in pool_by_grade]
        dist_pool: List[str] = []
        source_grades = near + [x for x in grades if x not in near]
        for ng in source_grades:
            dist_pool.extend(str(x.get("meaning_zh", "")).strip() for x in pool_by_grade.get(ng, []))
        correct = str(e["meaning_zh"]).strip()
        uniq: List[str] = []
        seen_opt = {correct}
        for m in dist_pool:
            if m and m not in seen_opt:
                uniq.append(m)
                seen_opt.add(m)
            if len(uniq) >= 24:
                break
        rng = random.Random(_key(seed + 13, e["word"]))
        rng.shuffle(uniq)
        options = [correct] + uniq[:3]
        if len(options) < 4:
            continue
        rng.shuffle(options)
        items.append({
            "index": len(items),
            "item_id": e["word"],
            "word": e["word"],
            "prompt": f"请选择单词 “{e['word']}” 最接近的中文释义",
            "options": options,
            "answer_index": options.index(correct),
            "a": a,
            "b": round(b, 4),
            "grade_band": g,
            "cji": round(cji, 2),
        })
    return {
        "version": "1.73.0",
        "seed": seed,
        "requested_items": n,
        "n_items": len(items),
        "items": items,
        "synthetic_parameters": True,
        "real_evidence": False,
        "note": NOTE,
    }


def _bank_arrays(bank: Mapping[str, Any]):
    items = list(bank["items"])
    return items, [float(i["a"]) for i in items], [float(i["b"]) for i in items]


def public_question(item: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "item_id": item["item_id"],
        "word": item["word"],
        "prompt": item["prompt"],
        "options": list(item["options"]),
        "grade_band": item["grade_band"],
    }


def _find_item(bank: Mapping[str, Any], item_id: str) -> Optional[Dict[str, Any]]:
    for it in bank["items"]:
        if it["item_id"] == str(item_id).strip().lower():
            return it
    return None


def _current_item(state: Mapping[str, Any], bank: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    if state.get("completed"):
        return None
    if state.get("current_item_id"):
        return _find_item(bank, state["current_item_id"])
    return None


def _summary(state: Mapping[str, Any], bank: Mapping[str, Any], result_note: str = "") -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "session_id": state["session_id"],
        "answered": len(state.get("responses", [])),
        "max_items": state["max_items"],
        "min_items": state["min_items"],
        "theta": state["theta"],
        "se": state["se"],
        "completed": bool(state.get("completed")),
        "stop_reason": state.get("stop_reason", "in_progress"),
        "synthetic_parameters": True,
        "real_evidence": False,
        "note": NOTE,
    }
    if result_note:
        out["interpretation_hint"] = result_note
    return out


def start_session(
    *,
    max_items: int = DEFAULT_MAX_ITEMS,
    min_items: int = DEFAULT_MIN_ITEMS,
    se_target: float = DEFAULT_SE_TARGET,
    seed: int = BANK_SEED,
    bank_size: int = BANK_SIZE,
    session_id: Optional[str] = None,
) -> Dict[str, Any]:
    max_items = max(4, min(int(max_items), 60))
    min_items = max(2, min(int(min_items), max_items))
    bank = build_item_bank(bank_size, seed)
    if bank["n_items"] < 4:
        raise ValueError("item bank too small")
    items, av, bv = _bank_arrays(bank)
    administered: List[int] = []
    idx = select_next_item(0.0, administered, av, bv)
    if idx is None:
        raise ValueError("item bank exhausted")
    state: Dict[str, Any] = {
        "session_id": session_id or f"cat-{uuid.uuid4().hex[:12]}",
        "bank_seed": seed,
        "bank_size": bank["n_items"],
        "max_items": max_items,
        "min_items": min_items,
        "se_target": float(se_target),
        "administered": administered,
        "responses": [],
        "theta": 0.0,
        "se": 1.0,
        "current_item_id": items[idx]["item_id"],
        "completed": False,
        "stop_reason": "in_progress",
        "history": [],
        "synthetic_parameters": True,
        "real_evidence": False,
    }
    return {"state": state, "question": public_question(items[idx]), "summary": _summary(state, bank)}


def submit_answer(state: Mapping[str, Any], item_id: str, choice: int) -> Dict[str, Any]:
    """提交当前题目的选项索引（0-3），返回反馈、下一题或最终结果。"""
    if state.get("completed"):
        raise ValueError("session already completed")
    sid = str(item_id).strip().lower()
    if sid != str(state.get("current_item_id", "")).lower():
        raise ValueError(f"item_id is not the current question: {item_id}")
    try:
        ci = int(choice)
    except (TypeError, ValueError):
        raise ValueError("choice must be an integer 0-3")
    bank = build_item_bank(int(state.get("bank_size", BANK_SIZE)), int(state.get("bank_seed", BANK_SEED)))
    item = _find_item(bank, sid)
    if item is None:
        raise ValueError(f"unknown item_id: {item_id}")
    if ci < 0 or ci >= len(item["options"]):
        raise ValueError("choice out of range")

    items, av, bv = _bank_arrays(bank)
    correct = 1 if ci == int(item["answer_index"]) else 0
    administered = list(state.get("administered", [])) + [int(item["index"])]
    responses = list(state.get("responses", [])) + [correct]
    est = eap_estimate(responses, administered, av, bv)
    new_state: Dict[str, Any] = dict(state)
    new_state["administered"] = administered
    new_state["responses"] = responses
    new_state["theta"] = est["theta"]
    new_state["se"] = est["se"]
    new_state["history"] = list(state.get("history", [])) + [{
        "item_id": item["item_id"],
        "choice": ci,
        "correct": bool(correct),
    }]

    stop_reason = ""
    if len(responses) >= int(state["max_items"]):
        stop_reason = "max_items"
    elif len(responses) >= int(state["min_items"]) and est["se"] <= float(state["se_target"]):
        stop_reason = "se_target_reached"
    next_item = None
    if not stop_reason:
        nxt = select_next_item(est["theta"], administered, av, bv)
        if nxt is None:
            stop_reason = "bank_exhausted"
        else:
            next_item = items[nxt]
            new_state["current_item_id"] = next_item["item_id"]
    if stop_reason:
        new_state["completed"] = True
        new_state["stop_reason"] = stop_reason
        new_state["current_item_id"] = None

    out: Dict[str, Any] = {
        "state": new_state,
        "feedback": {
            "item_id": item["item_id"],
            "correct": bool(correct),
            "correct_index": int(item["answer_index"]),
            "correct_meaning": item["options"][int(item["answer_index"])],
            "your_choice": item["options"][ci],
        },
        "question": public_question(next_item) if next_item else None,
        "summary": _summary(new_state, bank),
    }
    if new_state["completed"]:
        out["result"] = {
            "theta": new_state["theta"],
            "se": new_state["se"],
            "n_items": len(responses),
            "stop_reason": stop_reason,
            "synthetic_parameters": True,
            "real_evidence": False,
            "interpretation_hint": "仅作原型体验参考；theta 为模拟参数下的能力估计，不是真实常模分数。",
            "note": NOTE,
        }
    return out


def session_status(state: Mapping[str, Any]) -> Dict[str, Any]:
    bank = build_item_bank(int(state.get("bank_size", BANK_SIZE)), int(state.get("bank_seed", BANK_SEED)))
    cur = _current_item(state, bank)
    return {
        "summary": _summary(state, bank),
        "question": public_question(cur) if cur else None,
    }


__all__ = [
    "BANK_SEED", "BANK_SIZE", "NOTE", "build_item_bank", "public_question",
    "start_session", "submit_answer", "session_status",
]