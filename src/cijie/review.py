"""v1.57 间隔复习与错词诊断层（原创透明规则，不复制 Anki/FSRS/SM2）。

目标：把 CiJie 的分级词库接到“今天学什么、错在哪、什么时候再复习”的学习闭环。
- 只使用匿名学习者 ID 与最少学习记录（word / correct / 可选 error_type / date）；
- 复习节奏由本项目原创的透明阶段表 1/3/7/14/30/60 天驱动；
- 错因仅作学习提示，不是诊断结论；所有内容仍标注 synthetic=true / human_review=false。
"""

from __future__ import annotations

import csv
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from .exporters import preset_word_list
from .grade_alignment import SCHOOL_PRESETS
from .sdk import BOUNDARY_NOTE, lookup_word

REVIEW_SCHEMA = "cijie-learner-state-1.0"
PLAN_SCHEMA = "cijie-review-plan-1.0"
DIAGNOSIS_SCHEMA = "cijie-error-diagnosis-1.0"

# 每个阶段对应的下次间隔（天）。这是项目自定义的透明规则，不是 SM2/FSRS 实现。
STAGE_INTERVALS: Dict[int, int] = {0: 1, 1: 1, 2: 3, 3: 7, 4: 14, 5: 30, 6: 60}
STAGE_LABELS: Dict[int, str] = {
    0: "未掌握",
    1: "初识",
    2: "再认",
    3: "不稳定",
    4: "熟悉",
    5: "稳固",
    6: "掌握",
}
MAX_HISTORY = 10000
MAX_ATTEMPTS_PER_WORD = 1000
ERROR_TYPES: Dict[str, str] = {
    "meaning": "词义理解",
    "spelling": "拼写",
    "pronunciation": "发音/音标",
    "usage": "用法/搭配",
    "listening": "听辨",
    "form": "词形变化",
    "other": "其他",
}
_ERROR_ALIASES: Dict[str, str] = {
    "meaning": "meaning", "释义": "meaning", "词义": "meaning",
    "spelling": "spelling", "拼写": "spelling", "拼错": "spelling",
    "pronunciation": "pronunciation", "发音": "pronunciation", "读音": "pronunciation", "音标": "pronunciation",
    "usage": "usage", "用法": "usage", "搭配": "usage",
    "listening": "listening", "听力": "listening", "听辨": "listening",
    "form": "form", "词形": "form", "变形": "form",
    "other": "other", "其他": "other", "": "other", "none": "other",
}
_FOCUS_HINTS: Dict[str, str] = {
    "meaning": "回看中文释义与例句，先建立词义—场景连接",
    "spelling": "做拼写默写或听写，重点标记易错字母组合",
    "pronunciation": "对照标准音标朗读，注意重音与易混音",
    "usage": "结合搭配和易错提示造一个自己的句子",
    "listening": "先听后辨，再做听写与跟读",
    "form": "复习词形变化（复数、时态、派生）并造句",
    "other": "安排一次短时再认，隔天复查",
}
_ID_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")
_PHONE_RE = re.compile(r"^\+?\d{11,}$")


def _as_date(value: Optional[Any]) -> date:
    if value is None or str(value).strip() == "":
        return date.today()
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise ValueError(f"日期格式应为严格的 YYYY-MM-DD：{value!r}")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"日期格式应为严格的 YYYY-MM-DD：{value!r}") from exc


def _iso(d: date) -> str:
    return d.isoformat()


def _parse_correct(value: Any) -> Optional[bool]:
    text = str(value).strip().lower()
    if text in ("1", "true", "yes", "y", "correct", "对", "正确", "会"):
        return True
    if text in ("0", "false", "no", "n", "wrong", "错", "错误", "不会"):
        return False
    return None


def normalize_error_type(value: Any) -> str:
    text = str(value or "").strip().lower().replace(" ", "")
    return _ERROR_ALIASES.get(text, "other")


def validate_learner_id(learner_id: str) -> str:
    text = str(learner_id or "").strip()
    if not text:
        raise ValueError("learner_id 不能为空；请使用匿名编号（如 student_01）")
    if not _ID_RE.match(text) or _PHONE_RE.match(text) or "@" in text:
        raise ValueError("learner_id 必须是 1–64 位匿名编号（字母/数字/下划线/连字符），不得使用手机号或邮箱")
    return text


def init_learner_state(
    learner_id: str,
    *,
    preset: Optional[str] = None,
    created_at: Optional[Any] = None,
) -> Dict[str, Any]:
    lid = validate_learner_id(learner_id)
    if preset and preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知学段预设：{preset!r}（可选：{', '.join(SCHOOL_PRESETS)}）")
    day = _iso(_as_date(created_at))
    return {
        "schema": REVIEW_SCHEMA,
        "version": __version__,
        "learner_id": lid,
        "preset": preset,
        "created_at": day,
        "updated_at": day,
        "cards": {},
        "history": [],
        "synthetic": True,
        "human_review": False,
        "boundary": BOUNDARY_NOTE,
    }


def validate_state(state: Mapping[str, Any]) -> Dict[str, Any]:
    if not isinstance(state, Mapping):
        raise ValueError("学习者状态必须是 JSON 对象")
    if state.get("schema") != REVIEW_SCHEMA:
        raise ValueError(f"不支持的学习者状态 schema：{state.get('schema')!r}")
    lid = validate_learner_id(str(state.get("learner_id", "")))
    cards_raw = state.get("cards")
    if not isinstance(cards_raw, Mapping):
        raise ValueError("学习者状态缺少 cards 对象")
    preset = state.get("preset")
    if preset and preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知学段预设：{preset!r}")
    cards: Dict[str, Dict[str, Any]] = {}
    for raw_key, raw_card in cards_raw.items():
        key = str(raw_key).strip().lower()
        if not key or not isinstance(raw_card, Mapping):
            raise ValueError(f"词卡结构无效：{raw_key!r}")
        card = dict(raw_card)
        card_word = str(card.get("word") or key).strip().lower()
        if card_word != key:
            raise ValueError(f"词卡键与 word 不一致：key={key!r}, word={card_word!r}")
        try:
            stage = int(card.get("stage", 0))
            attempts = int(card.get("attempts", 0))
            correct = int(card.get("correct", 0))
            lapses = int(card.get("lapses", 0))
            streak = int(card.get("streak", 0))
            accuracy = float(card.get("accuracy", 0.0) or 0.0)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"词卡 {key!r} 含无法解析的数值字段") from exc
        if not 0 <= stage <= 6:
            raise ValueError(f"词卡 {key!r} 的 stage 必须在 0–6：{stage!r}")
        if attempts < 0 or correct < 0 or lapses < 0 or streak < 0:
            raise ValueError(f"词卡 {key!r} 的计数不能为负数")
        if correct > attempts:
            raise ValueError(f"词卡 {key!r} 的 correct 不能大于 attempts")
        if not 0.0 <= accuracy <= 1.0:
            raise ValueError(f"词卡 {key!r} 的 accuracy 必须在 0–1：{accuracy!r}")
        # 允许历史版本四舍五入，但拒绝明显自相矛盾的 accuracy。
        expected_accuracy = correct / max(1, attempts)
        if attempts > 0 and abs(accuracy - expected_accuracy) > 0.02:
            raise ValueError(f"词卡 {key!r} 的 accuracy 与 correct/attempts 不一致")
        parsed_dates: Dict[str, Optional[date]] = {}
        for field_name in ("last_reviewed", "next_due", "first_seen"):
            raw_date = str(card.get(field_name, "")).strip()
            parsed_dates[field_name] = _as_date(raw_date) if raw_date else None
        fs, lr, nd = parsed_dates["first_seen"], parsed_dates["last_reviewed"], parsed_dates["next_due"]
        if fs and lr and lr < fs:
            raise ValueError(f"词卡 {key!r} 的 last_reviewed 不能早于 first_seen")
        if lr and nd and nd < lr:
            raise ValueError(f"词卡 {key!r} 的 next_due 不能早于 last_reviewed")
        if fs and nd and nd < fs:
            raise ValueError(f"词卡 {key!r} 的 next_due 不能早于 first_seen")
        card["word"] = card_word
        card["stage"] = stage
        card["attempts"] = attempts
        card["correct"] = correct
        card["lapses"] = lapses
        card["streak"] = streak
        card["accuracy"] = accuracy
        cards[key] = card
    history_raw = state.get("history") or []
    if not isinstance(history_raw, list):
        raise ValueError("学习者状态 history 必须是数组")
    history: List[Dict[str, Any]] = []
    for i, entry in enumerate(history_raw[-MAX_HISTORY:], start=1):
        if not isinstance(entry, Mapping):
            raise ValueError(f"history 第 {i} 条不是对象")
        word = str(entry.get("word", "")).strip().lower()
        if not word:
            raise ValueError(f"history 第 {i} 条缺少 word")
        try:
            correct_val = int(entry.get("correct", 1))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"history 第 {i} 条 correct 无法解析") from exc
        if correct_val not in (0, 1):
            raise ValueError(f"history 第 {i} 条 correct 必须为 0 或 1")
        day_text = _iso(_as_date(entry.get("date")))
        history.append({
            "date": day_text,
            "word": word,
            "correct": correct_val,
            "error_type": "" if correct_val else normalize_error_type(entry.get("error_type")),
            **({"attempt_id": str(entry.get("attempt_id", "") or "").strip()} if str(entry.get("attempt_id", "") or "").strip() else {}),
        })
    created = _iso(_as_date(state.get("created_at"))) if str(state.get("created_at", "")).strip() else _iso(date.today())
    updated = _iso(_as_date(state.get("updated_at"))) if str(state.get("updated_at", "")).strip() else created
    if updated < created:
        raise ValueError("学习者状态的 updated_at 不能早于 created_at")
    for h in history:
        if h["date"] < created:
            raise ValueError(f"历史记录的日期 {h['date']} 不能早于 created_at")
        if h["date"] > updated:
            raise ValueError(f"历史记录的日期 {h['date']} 不能晚于 updated_at")
    for word, card in cards.items():
        lr = str(card.get("last_reviewed", "")).strip()
        if lr and lr > updated:
            raise ValueError(f"词卡 {word!r} 的 last_reviewed 不能晚于 updated_at")
    return {
        "schema": REVIEW_SCHEMA,
        "version": __version__,
        "learner_id": lid,
        "preset": preset,
        "created_at": created,
        "updated_at": updated,
        "cards": cards,
        "history": history,
        "synthetic": True,
        "human_review": False,
        "boundary": BOUNDARY_NOTE,
    }


def load_learner_state(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到学习者状态文件：{p}")
    state = json.loads(p.read_text(encoding="utf-8"))
    return validate_state(state)


def save_learner_state(path: str | Path, state: Mapping[str, Any]) -> Path:
    clean = validate_state(state)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)
    return p


def load_response_rows(path: str | Path, *, delimiter: Optional[str] = None) -> List[Dict[str, str]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到作答记录：{p}")
    if delimiter is None:
        delimiter = "\t" if p.suffix.lower() == ".tsv" else ","
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh, delimiter=delimiter)]


def validate_response_rows(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    if not rows:
        return {"ok": False, "errors": ["作答记录为空"], "warnings": [], "n_rows": 0}
    fields = set(rows[0].keys())
    if "word" not in fields or "correct" not in fields:
        errors.append("缺字段：需要 word 与 correct（可选 error_type / date）")
        return {"ok": False, "errors": errors, "warnings": warnings, "n_rows": len(rows)}
    words = set()
    for i, row in enumerate(rows, start=2):
        w = str(row.get("word", "")).strip().lower()
        if not w:
            errors.append(f"第 {i} 行 word 为空")
            continue
        words.add(w)
        if _parse_correct(row.get("correct")) is None:
            errors.append(f"第 {i} 行 correct 无法解析：{row.get('correct')!r}（应为 0/1 或 true/false）")
        if str(row.get("date", "")).strip():
            try:
                _as_date(row.get("date"))
            except ValueError as exc:
                errors.append(f"第 {i} 行：{exc}")
    if len(rows) < 5:
        warnings.append("作答记录少于 5 条，计划仅作流程演示")
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "n_rows": len(rows),
        "n_words": len(words),
    }


def _new_card(word: str, day: date) -> Dict[str, Any]:
    return {
        "word": word,
        "stage": 0,
        "attempts": 0,
        "correct": 0,
        "streak": 0,
        "lapses": 0,
        "accuracy": 0.0,
        "last_error_type": "",
        "last_reviewed": _iso(day),
        "next_due": _iso(day),
        "first_seen": _iso(day),
    }


def _schedule(card: Dict[str, Any], correct: bool, day: date, error_type: str) -> Dict[str, Any]:
    card["attempts"] = min(MAX_ATTEMPTS_PER_WORD, int(card.get("attempts", 0)) + 1)
    if correct:
        # attempts 有上限，correct 同步封顶，避免长周期学习后 accuracy > 1。
        card["correct"] = min(int(card["attempts"]), int(card.get("correct", 0)) + 1)
        card["streak"] = int(card.get("streak", 0)) + 1
        stage = int(card.get("stage", 0))
        # 第一次答对从“未掌握(0)”进入“初识(1)”；之后逐级前进，最高 6。
        card["stage"] = 1 if stage <= 0 else min(6, stage + 1)
        card["last_error_type"] = ""
    else:
        card["streak"] = 0
        card["lapses"] = int(card.get("lapses", 0)) + 1
        stage = int(card.get("stage", 0))
        card["stage"] = max(0, stage - 2)
        card["last_error_type"] = error_type if error_type in ERROR_TYPES else "other"
    card["accuracy"] = round(card["correct"] / max(1, card["attempts"]), 4)
    # v1.59：答错无论此前处于哪个阶段，下次一律次日重来；不再套用降级后阶段的
    # 3/7/14 天间隔（那会让高阶段答错反而更晚复习）。
    interval = STAGE_INTERVALS[int(card["stage"])] if correct else 1
    card["last_reviewed"] = _iso(day)
    card["next_due"] = _iso(day + timedelta(days=interval))
    return card


def apply_responses(
    state: Mapping[str, Any],
    rows: Sequence[Mapping[str, Any]],
    *,
    as_of: Optional[Any] = None,
) -> Dict[str, Any]:
    """把作答记录按日期稳定排序后合并进学习者状态；返回 ``{state, summary}``。

    v1.59 起：答错一律次日重来；可选 ``attempt_id`` 支持同日多次练习。
    v1.58 起：
    - 乱序 CSV 先按 (date, 原始顺序) 稳定排序，避免旧日期把新阶段回滚；
    - 同一 (date, word) 重复且内容一致时跳过（幂等）；内容冲突时报错；
    - 作答日期早于该词上次复习日期时拒绝写入，保护状态时间线；
    - ``attempts`` 封顶时 ``correct`` 同步封顶，保证 accuracy 始终在 0–1。
    """
    clean = validate_state(state)
    check = validate_response_rows(rows)
    if not check["ok"]:
        raise ValueError("；".join(check["errors"]))
    default_day = _as_date(as_of)
    created_day = _as_date(clean["created_at"])
    cards = {str(k): dict(v) for k, v in clean["cards"].items()}
    history = list(clean["history"])
    skipped_unknown: List[str] = []
    parsed: List[Tuple[date, int, str, bool, str, str]] = []
    for idx, row in enumerate(rows):
        raw_word = str(row.get("word", "")).strip()
        rec = lookup_word(raw_word, include_content=False)
        if rec is None:
            w = raw_word.lower()
            if w not in skipped_unknown:
                skipped_unknown.append(w)
            continue
        word = str(rec["word"]).strip().lower()
        correct = _parse_correct(row.get("correct"))
        if correct is None:
            continue
        day = _as_date(row.get("date")) if str(row.get("date", "")).strip() else default_day
        error_type = normalize_error_type(row.get("error_type")) if not correct else ""
        attempt_id = str(row.get("attempt_id", "") or "").strip()
        parsed.append((day, idx, word, correct, error_type, attempt_id))
    parsed.sort(key=lambda item: (item[0], item[1]))

    # 幂等键：默认 (date, word)；提供 attempt_id 时使用 (date, word, attempt_id)，
    # 从而支持同一天同一词的多次独立练习，同时保持重复导入幂等。
    existing: Dict[Tuple[str, str, str], Tuple[int, str]] = {}
    for entry in history:
        try:
            aid = str(entry.get("attempt_id", "") or "").strip()
            key = (str(entry.get("date", "")), str(entry.get("word", "")).lower(), aid)
            old_correct = int(entry.get("correct", 1))
            existing[key] = (old_correct, "" if old_correct else normalize_error_type(entry.get("error_type")))
        except (TypeError, ValueError):
            continue
    applied = 0
    skipped_duplicates: List[str] = []
    error_counts: Dict[str, int] = {k: 0 for k in ERROR_TYPES}
    applied_dates: List[date] = []
    for day, _idx, word, correct, error_type, attempt_id in parsed:
        if day < created_day:
            raise ValueError(f"作答日期 {day.isoformat()} 早于学习者创建日期 {created_day.isoformat()}")
        day_iso = _iso(day)
        key = (day_iso, word, attempt_id)
        if key in existing:
            old_correct, old_error = existing[key]
            if old_correct == (1 if correct else 0) and old_error == error_type:
                skipped_duplicates.append(f"{day_iso}:{word}")
                continue
            raise ValueError(f"同一日期、同一单词存在冲突作答：{day_iso}:{word}" + (f"#{attempt_id}" if attempt_id else ""))
        card = cards.get(word)
        if card is not None and str(card.get("last_reviewed", "")).strip():
            last_day = _as_date(card["last_reviewed"])
            if day < last_day:
                raise ValueError(
                    f"作答日期 {day.isoformat()} 早于 {word!r} 上次复习日期 {last_day.isoformat()}；"
                    "请按时间顺序导入或先重建状态"
                )
        if card is None:
            card = _new_card(word, day)
            card["last_reviewed"] = day_iso
        card = _schedule(card, correct, day, error_type)
        card["word"] = word
        cards[word] = card
        existing[key] = (1 if correct else 0, error_type)
        if not correct:
            error_counts[error_type] += 1
        history.append({"date": day_iso, "word": word, "correct": 1 if correct else 0, "error_type": error_type, **({"attempt_id": attempt_id} if attempt_id else {})})
        applied_dates.append(day)
        applied += 1
    if applied == 0 and not skipped_duplicates:
        raise ValueError("没有可应用的作答记录：请检查 word 是否在 CiJie 词库中")
    clean["cards"] = cards
    clean["history"] = history[-MAX_HISTORY:]
    updated_candidates = [_as_date(clean["updated_at"])] + applied_dates
    clean["updated_at"] = _iso(max(updated_candidates))
    return {
        "state": clean,
        "summary": {
            "ok": True,
            "applied": applied,
            "skipped_unknown": skipped_unknown,
            "skipped_duplicates": skipped_duplicates,
            "n_cards": len(cards),
            "error_counts": {k: v for k, v in error_counts.items() if v > 0},
            "updated_at": clean["updated_at"],
            "synthetic": True,
            "human_review": False,
        },
    }


def _card_strength(card: Mapping[str, Any]) -> float:
    stage = int(card.get("stage", 0))
    accuracy = float(card.get("accuracy", 0.0) or 0.0)
    lapses = int(card.get("lapses", 0))
    streak = int(card.get("streak", 0))
    return max(0.0, min(1.0, 0.18 * stage + 0.35 * accuracy + 0.08 * min(streak, 3) - 0.12 * min(lapses, 3)))


def diagnose_state(state: Mapping[str, Any], *, top_n: Optional[int] = 10) -> Dict[str, Any]:
    clean = validate_state(state)
    cards = clean["cards"]
    error_counts: Dict[str, int] = {k: 0 for k in ERROR_TYPES}
    for entry in clean["history"]:
        if not int(entry.get("correct", 1)):
            et = normalize_error_type(entry.get("error_type"))
            error_counts[et] += 1
    weak: List[Dict[str, Any]] = []
    for word, card in cards.items():
        attempts = int(card.get("attempts", 0))
        if attempts <= 0:
            continue
        accuracy = float(card.get("accuracy", 0.0) or 0.0)
        lapses = int(card.get("lapses", 0))
        stage = int(card.get("stage", 0))
        if accuracy >= 0.8 and lapses == 0 and stage >= 1:
            continue
        risk = round((1.0 - accuracy) * 60 + lapses * 15 + max(0, 3 - stage) * 8, 2)
        et = str(card.get("last_error_type") or "") or ("meaning" if accuracy < 0.5 else "other")
        if et not in ERROR_TYPES:
            et = "other"
        weak.append(
            {
                "word": word,
                "risk": risk,
                "stage": stage,
                "stage_label": STAGE_LABELS.get(stage, str(stage)),
                "accuracy": accuracy,
                "attempts": attempts,
                "lapses": lapses,
                "last_error_type": et,
                "last_error_type_zh": ERROR_TYPES[et],
                "suggested_focus": _FOCUS_HINTS.get(et, _FOCUS_HINTS["other"]),
            }
        )
    weak.sort(key=lambda x: (-x["risk"], x["stage"], x["word"]))
    total = len(cards)
    mastered = sum(1 for c in cards.values() if int(c.get("stage", 0)) >= 6)
    solid = sum(1 for c in cards.values() if int(c.get("stage", 0)) >= 5)
    learning = sum(1 for c in cards.values() if 1 <= int(c.get("stage", 0)) <= 3)
    unmastered = sum(1 for c in cards.values() if int(c.get("stage", 0)) == 0)
    top_error = max(error_counts, key=error_counts.get) if any(error_counts.values()) else None
    return {
        "schema": DIAGNOSIS_SCHEMA,
        "learner_id": clean["learner_id"],
        "summary": {
            "n_cards": total,
            "mastered": mastered,
            "solid": solid,
            "learning": learning,
            "unmastered": unmastered,
            "weak_count": len(weak),
            "top_error_type": top_error,
            "top_error_type_zh": ERROR_TYPES.get(top_error, "") if top_error else None,
        },
        "error_counts": {k: v for k, v in error_counts.items() if v > 0},
        "error_labels": ERROR_TYPES,
        "weak_words": weak if top_n is None else weak[: max(0, int(top_n))],
        "note": "错因来自学习者/教师填写的 error_type，仅用于安排复习；不是临床或学术诊断。",
    }


def _word_plan_entry(word: str, card: Optional[Mapping[str, Any]] = None, *, focus: str = "") -> Optional[Dict[str, Any]]:
    rec = lookup_word(word, include_content=True)
    if rec is None:
        return None
    entry: Dict[str, Any] = {
        "word": rec["word"],
        "ipa": rec.get("ipa", ""),
        "pos": rec.get("pos", ""),
        "meaning_zh": rec.get("meaning_zh") or "",
        "example_original": rec.get("example_original") or "",
        "grade_band": rec.get("grade_band", ""),
        "grade_band_zh": rec.get("grade_band_zh", ""),
        "cji": rec.get("cji"),
        "gai": rec.get("gai"),
    }
    if card is not None:
        entry.update({
            "stage": int(card.get("stage", 0)),
            "stage_label": STAGE_LABELS.get(int(card.get("stage", 0)), ""),
            "accuracy": card.get("accuracy", 0.0),
            "attempts": card.get("attempts", 0),
            "lapses": card.get("lapses", 0),
            "next_due": card.get("next_due", ""),
            "last_error_type": card.get("last_error_type", ""),
        })
    if focus:
        entry["suggested_focus"] = focus
    return entry


def build_daily_plan(
    state: Mapping[str, Any],
    *,
    preset: Optional[str] = None,
    as_of: Optional[Any] = None,
    new_limit: int = 10,
    review_limit: int = 20,
    weak_limit: int = 5,
    include_new: bool = True,
) -> Dict[str, Any]:
    """生成某一天的复习 + 薄弱词 + 新词计划。"""
    clean = validate_state(state)
    day = _as_date(as_of)
    effective_preset = preset or clean.get("preset")
    if effective_preset and effective_preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知学段预设：{effective_preset!r}")
    for name, val in (("new_limit", new_limit), ("review_limit", review_limit), ("weak_limit", weak_limit)):
        if int(val) < 0:
            raise ValueError(f"{name} 不能为负数")
    cards = clean["cards"]
    due_cards: List[Tuple[date, Dict[str, Any]]] = []
    for word, card in cards.items():
        due_raw = str(card.get("next_due") or "")
        try:
            due_day = _as_date(due_raw)
        except ValueError:
            due_day = day
        if due_day <= day:
            due_cards.append((due_day, card))
    due_cards.sort(key=lambda x: (x[0], int(x[1].get("stage", 0)), -int(x[1].get("lapses", 0)), x[1]["word"]))
    due: List[Dict[str, Any]] = []
    for due_day, card in due_cards[: max(0, int(review_limit))]:
        entry = _word_plan_entry(card["word"], card, focus=_FOCUS_HINTS.get(str(card.get("last_error_type") or ""), ""))
        if entry:
            entry["overdue_days"] = max(0, (day - due_day).days)
            due.append(entry)

    diagnosis = diagnose_state(clean, top_n=None)
    due_words = {d["word"] for d in due}
    weak: List[Dict[str, Any]] = []
    for w in diagnosis["weak_words"]:
        if w["word"] in due_words:
            continue
        rec = lookup_word(w["word"], include_content=True)
        if rec is None:
            continue
        weak.append({
            "word": rec["word"],
            "ipa": rec.get("ipa", ""),
            "pos": rec.get("pos", ""),
            "meaning_zh": rec.get("meaning_zh") or "",
            "example_original": rec.get("example_original") or "",
            "risk": w["risk"],
            "stage": w["stage"],
            "stage_label": w["stage_label"],
            "accuracy": w["accuracy"],
            "lapses": w["lapses"],
            "last_error_type": w["last_error_type"],
            "last_error_type_zh": w["last_error_type_zh"],
            "suggested_focus": w["suggested_focus"],
        })
        if len(weak) >= max(0, int(weak_limit)):
            break

    new_entries: List[Dict[str, Any]] = []
    if include_new and effective_preset and int(new_limit) > 0:
        seen = set(cards)
        candidates = preset_word_list(effective_preset)
        primary_mode = effective_preset in ("primary_basic", "primary_core")
        # v1.58：初高中及以上预设优先安排 G3+ 新词，避免一上来把 the/and/was
        # 这类低学段功能词当作初高中“新词”；若 G3+ 已学完再回退到 G1/G2。
        phases = (0,) if primary_mode else (0, 1)
        for phase in phases:
            for w in candidates:
                if w in seen:
                    continue
                entry = _word_plan_entry(w, None)
                if not entry:
                    continue
                if phase == 0 and not primary_mode and str(entry.get("grade_band", "")).upper() in ("G1", "G2"):
                    continue
                new_entries.append(entry)
                seen.add(w)
                if len(new_entries) >= int(new_limit):
                    break
            if len(new_entries) >= int(new_limit):
                break

    counts = {
        "due": len(due),
        "weak": len(weak),
        "new": len(new_entries),
        "total": len(due) + len(weak) + len(new_entries),
        "review_cap": int(review_limit),
        "new_cap": int(new_limit),
        "weak_cap": int(weak_limit),
    }
    return {
        "schema": PLAN_SCHEMA,
        "version": __version__,
        "learner_id": clean["learner_id"],
        "date": _iso(day),
        "preset": effective_preset,
        "preset_label": SCHOOL_PRESETS[effective_preset].get("label", effective_preset) if effective_preset else None,
        "is_official_curriculum": False,
        "counts": counts,
        "due": due,
        "weak": weak,
        "new": new_entries,
        "diagnosis": diagnosis,
        "synthetic": True,
        "human_review": False,
        "boundary": BOUNDARY_NOTE,
        "notes": [
            "复习间隔为项目原创透明规则：1/3/7/14/30/60 天；答对升一级，答错降两级并次日重来。",
            "错词来自本地匿名作答记录，未上传云端；本计划不替代教师判断。",
        ],
    }


def _md_cell(v: Any) -> str:
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def render_plan_markdown(plan: Mapping[str, Any]) -> str:
    c = plan["counts"]
    lines: List[str] = []
    lines.append(f"# 词阶 CiJie 今日学习计划 · {plan['date']}")
    lines.append("")
    lines.append(f"- 学习者：`{plan['learner_id']}`")
    lines.append(f"- 目标预设：{plan.get('preset_label') or '未指定'}（原创可配置预设，非官方课标）")
    lines.append(f"- 今日总量：**{c['total']}**（到期复习 {c['due']} / 薄弱词 {c['weak']} / 新词 {c['new']}）")
    lines.append("")
    diag = plan.get("diagnosis", {})
    summ = diag.get("summary", {})
    lines.append("## 一、错因概览")
    lines.append("")
    lines.append(f"- 已学词：{summ.get('n_cards', 0)}；掌握 {summ.get('mastered', 0)}；稳固 {summ.get('solid', 0)}；学习中 {summ.get('learning', 0)}；未掌握 {summ.get('unmastered', 0)}")
    err_counts = diag.get("error_counts") or {}
    if err_counts:
        labels = diag.get("error_labels") or ERROR_TYPES
        lines.append("- 错因分布：" + "；".join(f"{labels.get(k, k)} {v} 次" for k, v in sorted(err_counts.items(), key=lambda x: -x[1])))
    else:
        lines.append("- 暂无错题记录。")
    lines.append("")
    lines.append(f"## 二、到期复习（{c['due']}）")
    lines.append("")
    if plan["due"]:
        lines.append("| 单词 | 音标 | 词性 | 释义 | 阶段 | 正确率 | 逾期天数 |")
        lines.append("|---|---|---|---|---|---:|---:|")
        for e in plan["due"]:
            lines.append(f"| **{_md_cell(e['word'])}** | /{_md_cell(e['ipa'])}/ | {_md_cell(e['pos'])} | {_md_cell(e['meaning_zh'])} | {_md_cell(e.get('stage_label', ''))} | {e.get('accuracy', 0)} | {e.get('overdue_days', 0)} |")
    else:
        lines.append("今天没有到期复习词。")
    lines.append("")
    lines.append(f"## 三、薄弱词诊断（{c['weak']}）")
    lines.append("")
    if plan["weak"]:
        lines.append("| 单词 | 释义 | 风险分 | 主要错因 | 建议动作 |")
        lines.append("|---|---|---:|---|---|")
        for e in plan["weak"]:
            lines.append(f"| **{_md_cell(e['word'])}** | {_md_cell(e['meaning_zh'])} | {e['risk']} | {_md_cell(e.get('last_error_type_zh', ''))} | {_md_cell(e.get('suggested_focus', ''))} |")
    else:
        lines.append("暂无薄弱词；继续保持。")
    lines.append("")
    lines.append(f"## 四、今日新词（{c['new']}）")
    lines.append("")
    if plan["new"]:
        lines.append("| 单词 | 音标 | 词性 | 释义 | 原创例句 | 学段 |")
        lines.append("|---|---|---|---|---|---|")
        for e in plan["new"]:
            lines.append(f"| **{_md_cell(e['word'])}** | /{_md_cell(e['ipa'])}/ | {_md_cell(e['pos'])} | {_md_cell(e['meaning_zh'])} | {_md_cell(e['example_original'])} | {_md_cell(e.get('grade_band', ''))} |")
    else:
        lines.append("今天没有新增词任务（或未指定预设）。")
    lines.append("")
    lines.append("> 边界：" + BOUNDARY_NOTE)
    lines.append("> 错因仅用于安排复习；复习规则为项目原创透明规则，不复制 Anki/FSRS/SM2。")
    return "\n".join(lines) + "\n"