"""v1.79 学习引擎：300 词双层深度补充层、输出练习、掌握度状态与 6 周衔接营计划。

设计原则：
- 不修改 v1.78 冻结主词库与主内容库；58 条补充义项/短语放在独立 TSV 补充层，
  只在学习包构建时合并，并在每张卡上记录 supplement_layers 以便审计。
- 全部内容仍为 AI 辅助原创：synthetic=true / human_review=false。
- 掌握度与错词加练是项目原创透明规则，不是心理测量模型。
"""
from __future__ import annotations

import copy
import csv
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from . import __version__
from .learning_loop_v178 import (
    DIAGNOSTIC_SCHEMA,
    GRADE_ORDER,
    LAUNCH_PACK_SCHEMA,
    LAUNCH_WORD_COUNT,
    PLAN_REVIEW_OFFSETS,
    build_diagnostic_items,
    build_launch_cards,
    build_learner_summary,
    build_launch_plan,
    markdown_pilot_form,
    pack_stats,
    render_pilot_form_items,
    score_diagnostic,
    select_reading_passages,
)

MASTERY_SCHEMA = "cijie-mastery-2.0"
CAMP_PLAN_SCHEMA = "cijie-camp-plan-1.0"
CAMP_SUMMARY_SCHEMA = "cijie-camp-summary-1.0"
PRODUCTION_SCHEMA = "cijie-production-1.0"
APP_STATE_SCHEMA = "cijie-learning-app-state-1.1"
DEPTH_A_SCHEMA = "cijie-depth-a-v179"

CAMP_WEEKS = 6
CAMP_DAYS = 42
CAMP_DAILY_NEW = 8
CAMP_CHECKPOINT_EVERY = 7
REVIEW_DAYS_BY_STAGE = {1: 1, 2: 3, 3: 7, 4: 14}
MASTERY_LABELS = {0: "未接触", 1: "见过", 2: "能辨认", 3: "能拼写", 4: "已掌握"}

CAMP_WEEK_THEMES = [
    {"theme": "起步与日常", "can_do": ["能读懂并朗读本周词卡的例句", "能完成每日拼写输出", "能用本周 3 个词口头造句"]},
    {"theme": "家人与朋友", "can_do": ["能区分本周高频短语的基本含义", "能用 3 个本周词写 2 句简单的话", "能听懂并跟读例句"]},
    {"theme": "校园与学习", "can_do": ["能读懂 G3/G4 分级短文并回答理解题", "能正确拼写本周易错词", "能用目标词完成中译英句子"]},
    {"theme": "城市与出行", "can_do": ["能在语境中辨认本周一词多义", "能完成一周混合复习", "能口头复述一篇短文的大意"]},
    {"theme": "自然与观察", "can_do": ["能通过上下文猜测陌生词", "能用本周词描述一个观察到的场景", "能坚持每日 10–15 分钟学习"]},
    {"theme": "综合复习与展示", "can_do": ["能完成 300 词综合复习", "能独立完成一次前后测或展示", "能回顾自己的薄弱词并制定下一步计划"]},
]

SUPPLEMENT_FILE = "launch_depth_supplement_v179.tsv"
SUPPLEMENT_ORIGIN = "cijie_original_ai_assisted_v1.79"


def _pkg_data_dir() -> Path:
    return Path(__file__).resolve().with_name("data")


def _norm_spelling(value: Any) -> str:
    return "".join(ch for ch in str(value or "").strip().lower() if ch.isalpha() or ch == "'")


def load_launch_supplement(path: Optional[Path] = None) -> List[Dict[str, str]]:
    """读取 58 条 v1.79 学习端双层深度补充条目（28 条义项 + 30 条短语）。"""
    p = Path(path) if path else (_pkg_data_dir() / SUPPLEMENT_FILE)
    if not p.exists():
        return []
    rows: List[Dict[str, str]] = []
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            item = {k: str(v or "").strip() for k, v in r.items() if k}
            if not item.get("entry_type") or not item.get("word") or not item.get("meaning_zh"):
                continue
            if not item.get("example_original") or not item.get("example_zh"):
                continue
            item["word"] = item["word"].lower()
            rows.append(item)
    return rows


def supplement_stats(rows: Optional[Sequence[Mapping[str, str]]] = None) -> Dict[str, Any]:
    items = list(rows if rows is not None else load_launch_supplement())
    sense_words = sorted({r["word"] for r in items if r.get("entry_type") == "sense"})
    phrase_words = sorted({r["word"] for r in items if r.get("entry_type") == "phrase"})
    return {
        "total": len(items),
        "sense_entries": sum(1 for r in items if r.get("entry_type") == "sense"),
        "phrase_entries": sum(1 for r in items if r.get("entry_type") == "phrase"),
        "sense_words": len(sense_words),
        "phrase_words": len(phrase_words),
        "overlap_words": len(set(sense_words) & set(phrase_words)),
        "origin": SUPPLEMENT_ORIGIN,
        "synthetic": True,
        "human_review": False,
    }


def _production_items(card: Mapping[str, Any]) -> Dict[str, Any]:
    word = str(card.get("w", "")).strip()
    zh = str(card.get("zh", "")).strip()
    ex = str(card.get("ex", "")).strip()
    ex_zh = str(card.get("ex_zh", "")).strip()
    letters = len(_norm_spelling(word))
    hint = (word[0] + "_" * (len(word) - 1)) if word else ""
    return {
        "schema": PRODUCTION_SCHEMA,
        "quiz_spell": {
            "type": "spell",
            "prompt": f"根据释义拼写单词：{zh}（{letters} 个字母，首字母 {word[0] if word else ''}）",
            "meaning_zh": zh,
            "answer": word,
            "hint": hint,
            "letter_count": letters,
        },
        "quiz_zh": {
            "type": "translate",
            "prompt": "把下面的中文句子译成英文，并尽量用上目标词。",
            "meaning_zh": zh,
            "zh": ex_zh,
            "answer": ex,
            "target": word,
            "self_check": True,
        },
    }


def _apply_supplement(cards: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    items = load_launch_supplement()
    by_word: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for r in items:
        by_word[r["word"]].append(r)
    out: List[Dict[str, Any]] = []
    for raw in cards:
        c = copy.deepcopy(dict(raw))
        w = str(c.get("w", "")).lower()
        applied: List[str] = []
        for r in by_word.get(w, []):
            if r["entry_type"] == "sense":
                if not any(str(s.get("zh", "")) == r["meaning_zh"] for s in c.get("senses", [])):
                    c.setdefault("senses", []).append({
                        "zh": r["meaning_zh"], "ex": r["example_original"], "ex_zh": r["example_zh"],
                        "pos": r.get("pos", ""), "band": r.get("grade_band", ""), "origin": SUPPLEMENT_ORIGIN,
                        "synthetic": True, "human_review": False,
                    })
                    applied.append("sense")
            elif r["entry_type"] == "phrase":
                if not any(str(p.get("p", "")).strip().lower() == r["phrase"].strip().lower() for p in c.get("phrases", [])):
                    c.setdefault("phrases", []).append({
                        "p": r["phrase"], "zh": r["meaning_zh"], "ex": r["example_original"],
                        "ex_zh": r["example_zh"], "band": r.get("grade_band", ""), "origin": SUPPLEMENT_ORIGIN,
                        "synthetic": True, "human_review": False,
                    })
                    applied.append("phrase")
        c["supplement_layers"] = applied
        c.update(_production_items(c))
        out.append(c)
    return out


def build_launch_cards_v179(limit: int = LAUNCH_WORD_COUNT, seed: int = 178) -> List[Dict[str, Any]]:
    """在 v1.78 300 词基础上合并 58 条双层深度补充，并附带拼写/中译英输出练习。"""
    base = build_launch_cards(limit=limit, seed=seed)
    return _apply_supplement(base)


def build_launch_pack_v179(*, limit: int = LAUNCH_WORD_COUNT, seed: int = 178) -> Dict[str, Any]:
    cards = build_launch_cards_v179(limit=limit, seed=seed)
    diagnostic = build_diagnostic_items(cards, seed=seed)
    passages = select_reading_passages()
    if not cards:
        raise ValueError("学习包为空")
    return {
        "schema": LAUNCH_PACK_SCHEMA,
        "version": __version__,
        "app_schema": APP_STATE_SCHEMA,
        "preset": "junior_core",
        "launch_label": "小升初英语衔接 · 300 核心实词",
        "total_cards": len(cards),
        "diagnostic_items": len(diagnostic),
        "passage_count": len(passages),
        "plan_defaults": {
            "days": CAMP_DAYS, "weeks": CAMP_WEEKS, "daily_new": CAMP_DAILY_NEW,
            "review_offsets": list(PLAN_REVIEW_OFFSETS), "checkpoint_every": CAMP_CHECKPOINT_EVERY,
        },
        "camp_defaults": {
            "weeks": CAMP_WEEKS, "days": CAMP_DAYS, "daily_new": CAMP_DAILY_NEW,
            "checkpoint_every": CAMP_CHECKPOINT_EVERY, "review_offsets": list(PLAN_REVIEW_OFFSETS),
            "themes": copy.deepcopy(CAMP_WEEK_THEMES),
        },
        "mastery_policy": {
            "schema": MASTERY_SCHEMA,
            "labels": {str(k): v for k, v in MASTERY_LABELS.items()},
            "review_days_by_stage": {str(k): v for k, v in REVIEW_DAYS_BY_STAGE.items()},
            "extra_review_limit": 6,
            "note": "掌握度为项目原创透明规则：见过→能辨认→能拼写→已掌握；只用于复习安排，不是成绩评定。",
        },
        "supplement": supplement_stats(),
        "synthetic": True,
        "human_review": False,
        "calibrated": False,
        "real_student_data": False,
        "content_review_status": "ai_simulated_pass_pending_human",
        "audio_policy": {
            "bundled_audio_files": 0,
            "runtime_speech": "browser_local_speech_synthesis",
            "note": "离线应用不附带任何第三方音频文件；朗读按钮调用设备浏览器/系统自带语音，仅作辅助。",
        },
        "boundary": "词条、补充义项/短语、输出练习与短文为 AI 辅助原创并经规则校验，待真人复核；定级、掌握度与排程为项目原创透明启发式，未经真人效度校准，不用于考试、分班或高利害决策。",
        "cards": cards,
        "diagnostic": diagnostic,
        "passages": passages,
    }


def pack_stats_v179(pack: Mapping[str, Any]) -> Dict[str, Any]:
    base = pack_stats(pack)
    cards = list(pack.get("cards", []))
    base.update({
        "schema": DEPTH_A_SCHEMA,
        "version": __version__,
        "with_production_spell": sum(1 for c in cards if c.get("quiz_spell")),
        "with_production_zh": sum(1 for c in cards if c.get("quiz_zh")),
        "with_both_depths_complete": sum(1 for c in cards if c.get("senses") and c.get("phrases")),
        "supplemented_cards": sum(1 for c in cards if c.get("supplement_layers")),
        "supplement": supplement_stats(),
    })
    return base


def build_depth_a_rows_v179(pack: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """v1.79 深度审计表：在 v1.78 字段基础上增加补充层与输出题状态。"""
    rows: List[Dict[str, Any]] = []
    for i, c in enumerate(pack.get("cards", []), start=1):
        has_sense = bool(c.get("senses"))
        has_phrase = bool(c.get("phrases"))
        has_usage = bool(c.get("usage"))
        has_core = bool(c.get("zh") and c.get("ex") and c.get("ex_zh"))
        has_quiz = bool(c.get("quiz_m") and c.get("quiz_c"))
        has_prod = bool(c.get("quiz_spell") and c.get("quiz_zh"))
        missing: List[str] = []
        for flag, name in ((has_core, "core"), (has_usage, "usage"), (has_sense, "sense"),
                           (has_phrase, "phrase"), (has_quiz, "cloze_quiz"), (has_prod, "production")):
            if not flag:
                missing.append(name)
        rows.append({
            "rank": i,
            "word": c["w"],
            "grade_band": c["band"],
            "pos": c["pos"],
            "gai": c["gai"],
            "zipf": c["zipf"],
            "has_core": has_core,
            "has_usage": has_usage,
            "sense_n": len(c.get("senses", [])),
            "phrase_n": len(c.get("phrases", [])),
            "has_topic": bool(c.get("topics")),
            "has_cloze_quiz": has_quiz,
            "has_production": has_prod,
            "supplement_layers": ";".join(c.get("supplement_layers", [])),
            "a_depth_complete": not missing,
            "missing_layers": ";".join(missing),
        })
    return rows


def new_mastery_record() -> Dict[str, Any]:
    return {
        "stage": 0, "attempts": 0, "correct": 0, "streak": 0,
        "prod_attempts": 0, "prod_correct": 0, "lapses": 0,
        "lastDay": None, "lastResult": None, "next_due_days": None,
    }


def mastery_level(record: Optional[Mapping[str, Any]]) -> int:
    if not record:
        return 0
    try:
        return max(0, min(4, int(record.get("stage", 0) or 0)))
    except Exception:
        return 0


def update_mastery(record: Optional[Mapping[str, Any]], *, correct: bool, item_type: str = "recognition",
                   day: Optional[int] = None) -> Dict[str, Any]:
    """透明掌握度更新：识别正确→至少能辨认；输出正确→能拼写；连续 3 次且能拼写→已掌握。"""
    if item_type not in ("recognition", "production"):
        raise ValueError(f"未知题型：{item_type!r}")
    rec = new_mastery_record()
    if record:
        rec.update(dict(record))
    rec["attempts"] = int(rec.get("attempts", 0)) + 1
    if item_type == "production":
        rec["prod_attempts"] = int(rec.get("prod_attempts", 0)) + 1
    stage = mastery_level(rec)
    if correct:
        rec["correct"] = int(rec.get("correct", 0)) + 1
        rec["streak"] = int(rec.get("streak", 0)) + 1
        if item_type == "production":
            rec["prod_correct"] = int(rec.get("prod_correct", 0)) + 1
        stage = max(stage, 1)
        if item_type == "recognition":
            stage = max(stage, 2)
        else:
            stage = max(stage, 3)
        if stage >= 3 and int(rec["streak"]) >= 3:
            stage = 4
    else:
        rec["streak"] = 0
        rec["lapses"] = int(rec.get("lapses", 0)) + 1
        stage = max(1, stage - 1)
    rec["stage"] = stage
    rec["lastDay"] = day if day is not None else rec.get("lastDay")
    rec["lastResult"] = bool(correct)
    rec["next_due_days"] = 1 if (not correct or stage <= 1) else REVIEW_DAYS_BY_STAGE.get(stage, 14)
    return rec


def select_extra_review(card_records: Mapping[str, Mapping[str, Any]], scheduled_words: Iterable[str],
                        limit: int = 6) -> List[str]:
    """从有错误记录、尚未掌握且不在当天计划内的词中选最多 limit 个做“错词加练”。"""
    scheduled = {str(w) for w in scheduled_words}
    cand: List[tuple] = []
    for w, rec in card_records.items():
        if w in scheduled:
            continue
        lapses = int(rec.get("lapses", 0) or 0)
        stage = mastery_level(rec)
        if lapses > 0 and stage < 4:
            cand.append((-lapses, stage, str(w)))
    cand.sort()
    return [w for _, _, w in cand[: max(0, int(limit))]]


def build_camp_plan(cards: Sequence[Mapping[str, Any]], *, weeks: int = CAMP_WEEKS,
                    daily_new: int = CAMP_DAILY_NEW, start_band: str = "G1",
                    review_offsets: Sequence[int] = PLAN_REVIEW_OFFSETS) -> Dict[str, Any]:
    """6 周 42 天衔接营计划：每第 7 天为复盘日（无新词），其余 36 个学习日均分全部词池。"""
    if start_band not in GRADE_ORDER:
        raise ValueError(f"未知起始学段：{start_band!r}")
    if weeks < 1 or daily_new < 1:
        raise ValueError("weeks 与 daily_new 必须 >= 1")
    days = weeks * 7
    start_order = GRADE_ORDER[start_band]
    pool = [c for c in cards if GRADE_ORDER.get(str(c.get("band", "")), 99) >= start_order]
    pool.sort(key=lambda c: (float(c.get("gai", 0) or 0), -float(c.get("zipf", 0) or 0), str(c.get("w", ""))))
    checkpoint_days = set(range(7, days + 1, 7))
    study_days = [d for d in range(1, days + 1) if d not in checkpoint_days]
    new_by_day: Dict[int, List[str]] = {d: [] for d in range(1, days + 1)}
    intro_day: Dict[str, int] = {}
    if study_days:
        base, rem = divmod(len(pool), len(study_days))
        idx = 0
        for i, d in enumerate(study_days):
            take = base + (1 if i < rem else 0)
            words = [str(c["w"]) for c in pool[idx: idx + take]]
            idx += take
            new_by_day[d] = words
            for w in words:
                intro_day[w] = d
    review_map: Dict[int, List[str]] = {d: [] for d in range(1, days + 1)}
    for w, intro in intro_day.items():
        for off in review_offsets:
            due = intro + int(off)
            if due <= days:
                review_map[due].append(w)
    # 每个复盘日加入本周前 8 个新词作为“本周重点”，去重后并入当天复习队列。
    weekly_focus: Dict[int, List[str]] = {}
    week_infos: List[Dict[str, Any]] = []
    for wk in range(1, weeks + 1):
        start = (wk - 1) * 7 + 1
        end = wk * 7
        cp = end
        week_words: List[str] = []
        for d in range(start, end + 1):
            week_words.extend(new_by_day.get(d, []))
        focus = week_words[:8]
        weekly_focus[cp] = focus
        for w in focus:
            if w not in review_map[cp]:
                review_map[cp].append(w)
        theme = CAMP_WEEK_THEMES[(wk - 1) % len(CAMP_WEEK_THEMES)]
        week_infos.append({
            "week": wk, "start_day": start, "end_day": end, "checkpoint_day": cp,
            "theme": theme["theme"], "can_do": list(theme["can_do"]),
            "new_words": len(week_words), "checkpoint_focus": focus,
        })
    schedule: List[Dict[str, Any]] = []
    for d in range(1, days + 1):
        nw = new_by_day.get(d, [])
        rv = review_map.get(d, [])
        schedule.append({
            "day": d, "week": (d - 1) // 7 + 1,
            "is_checkpoint": d in checkpoint_days,
            "new": nw, "review": rv,
            "weekly_focus": weekly_focus.get(d, []),
            "new_count": len(nw), "review_count": len(rv),
        })
    return {
        "schema": CAMP_PLAN_SCHEMA,
        "version": __version__,
        "start_band": start_band,
        "weeks": weeks, "days": days, "daily_new": daily_new,
        "checkpoint_every": 7,
        "review_offsets": list(review_offsets),
        "pool_total": len(pool), "introduced_total": len(intro_day),
        "checkpoint_days": sorted(checkpoint_days),
        "review_events_total": sum(x["review_count"] for x in schedule),
        "weeks_info": week_infos,
        "schedule": schedule,
        "notes": [
            "每第 7 天为复盘日，不排新词；全部新词均分到其余学习日，保证 6 周覆盖 300 词（300÷36=8 余 12，前 12 个学习日各 9 个）。",
            "复习间隔为项目原创透明规则 1/3/7/14 天，不复制 Anki/FSRS/SM2 实现或数据。",
            "复盘日把本周前 8 个新词并入复习队列；错词加练由应用按错误记录额外选取，最多 6 个。",
        ],
    }


def build_camp_summary(history: Sequence[Mapping[str, Any]], *, weeks: int = CAMP_WEEKS) -> Dict[str, Any]:
    """按周汇总匿名作答记录（应用周报与测试共用纯函数）。"""
    week_rows = []
    for wk in range(1, weeks + 1):
        lo, hi = (wk - 1) * 7 + 1, wk * 7
        rows = [h for h in history if isinstance(h.get("day"), (int, float)) and lo <= int(h["day"]) <= hi]
        attempts = len(rows)
        correct = sum(1 for h in rows if int(h.get("correct", 0)) == 1)
        days_active = len({int(h["day"]) for h in rows})
        week_rows.append({
            "week": wk, "attempts": attempts, "correct": correct,
            "accuracy_pct": round(100.0 * correct / attempts, 1) if attempts else 0.0,
            "active_days": days_active,
        })
    total = sum(w["attempts"] for w in week_rows)
    corr = sum(w["correct"] for w in week_rows)
    return {
        "schema": CAMP_SUMMARY_SCHEMA,
        "weeks": week_rows,
        "total_attempts": total,
        "total_correct": corr,
        "accuracy_pct": round(100.0 * corr / total, 1) if total else 0.0,
        "synthetic": False,
        "note": "仅统计本机匿名作答记录，不是标准化测评。",
    }


__all__ = [
    "MASTERY_SCHEMA", "CAMP_PLAN_SCHEMA", "CAMP_SUMMARY_SCHEMA", "PRODUCTION_SCHEMA",
    "APP_STATE_SCHEMA", "DEPTH_A_SCHEMA", "CAMP_WEEKS", "CAMP_DAYS", "CAMP_DAILY_NEW",
    "CAMP_CHECKPOINT_EVERY", "REVIEW_DAYS_BY_STAGE", "MASTERY_LABELS", "CAMP_WEEK_THEMES",
    "SUPPLEMENT_FILE", "SUPPLEMENT_ORIGIN", "load_launch_supplement", "supplement_stats",
    "build_launch_cards_v179", "build_launch_pack_v179", "pack_stats_v179", "build_depth_a_rows_v179",
    "new_mastery_record", "mastery_level", "update_mastery", "select_extra_review",
    "build_camp_plan", "build_camp_summary", "build_launch_plan", "build_learner_summary",
    "render_pilot_form_items", "markdown_pilot_form", "score_diagnostic",
]