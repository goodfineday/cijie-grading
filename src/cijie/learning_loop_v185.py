# -*- coding: utf-8 -*-
"""词阶 CiJie v1.85 学习闭环 2.0 引擎。

本版在 v1.84 六学段 300 词核心课程包之上做「连续性与闭环」升级：
- 每学段新增进阶课程包（G1/G2 用尽剩余 100 词；G3–G7 各 300 词），共 1,400 词；
  核心 1,800 + 进阶 1,400 = 3,200 词，形成「核心 12 周 → 进阶 → 拓展阅读」的连续路径；
- 为高中 G7 核心包 206 个缺深度词补原创搭配短语与用法（独立补充 TSV，不改冻结主内容库）；
- 每周增加 5 题句内填空、阅读问答题、写作工作台、跟读自评、错因诊断与复习自评；
- 增加单元可解码性画像、AI 模拟评审团（规则多视角，非真人、非真实大模型）、
  375 行工作台 AI 分流建议、6,400 行音频生产与权属清单；
- 所有新增内容与模拟证据仍为 synthetic=true / human_review=false，真实学生数据 0、
  真人教师评分 0；不宣称提分、不宣称绝对零法律风险。
"""
from __future__ import annotations

import copy
import csv
import random
import re
from collections import Counter
from datetime import date as _date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from . import learning_loop_v184 as v184

COURSE_SCHEMA_V185 = "cijie-stage-course-v185-1.0"
COURSE_PACK_SCHEMA_V185 = "cijie-stage-course-pack-v185-1.0"
APP_SCHEMA_V185 = "cijie-learning-app-v185-1.0"
PACK_SCHEMA_V185 = "cijie-learning-pack-v185-1.0"
PLACEMENT_SCHEMA_V185 = "cijie-placement-v185-1.0"
PLACEMENT_RESULT_SCHEMA_V185 = "cijie-placement-result-v185-1.0"
LEARNER_SCHEMA_V185 = "cijie-learning-state-v185-1.0"
LEARNER_SUMMARY_SCHEMA_V185 = "cijie-learner-summary-v185-1.0"
DAILY_PLAN_SCHEMA_V185 = "cijie-daily-plan-v185-1.0"
PARENT_SUMMARY_SCHEMA_V185 = "cijie-parent-summary-v185-1.0"
TEACHER_CLASS_SCHEMA_V185 = "cijie-teacher-class-report-v185-1.0"
AUDIO_MANIFEST_SCHEMA_V185 = "cijie-audio-manifest-v185-1.0"
SEMANTIC_PRECHECK_SCHEMA_V185 = "cijie-semantic-precheck-v185-1.0"
READABILITY_SCHEMA_V185 = "cijie-readability-v185-1.0"
AI_PANEL_SCHEMA_V185 = "cijie-ai-panel-review-v185-1.0"
COURSE_MAP_SCHEMA_V185 = "cijie-course-map-v185-1.0"

TRACK_ORDER_V185 = ("core", "advanced")
TRACK_NAMES_V185 = {"core": "核心课程包", "advanced": "进阶课程包"}
REVIEW_INTERVALS_V185 = v184.REVIEW_INTERVALS_V184
REVIEW_RATINGS_V185 = ("easy", "ok", "hard")
MISTAKE_LABELS_V185 = {
    "spelling": ("拼写", "按音节拆词，听写前先默读一遍，再逐字母回写。"),
    "listening": ("听辨", "先听清元音和重音位置，再对照文本跟读两遍。"),
    "meaning": ("词义", "回到词卡看核心义和例句，用中文复述例句再选。"),
    "context": ("语境", "先读完整句，找主语和动作线索，再判断空缺词性。"),
    "production": ("产出", "从中文回译到英文，先口头说出再写，避免只背字母顺序。"),
    "grammar": ("语法", "圈出句子的主语和谓语，检查时态、单复数与搭配。"),
    "speaking": ("发音", "放慢速度跟读，录下自己再对比，重点听重音和尾音。"),
    "other": ("其他", "把错题放回本周词卡，隔天再测一次。"),
}
BAND_ORDER_V185 = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")


# ---------------------------------------------------------------------------
# 课程深度补充：G7 核心包 206 词（独立 TSV，不改冻结主内容库）
# ---------------------------------------------------------------------------

def _data_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "course_depth_supplement_v185.tsv"


@lru_cache(maxsize=1)
def load_course_depth_supplement_v185() -> Dict[str, Dict[str, str]]:
    path = _data_path()
    out: Dict[str, Dict[str, str]] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = str(row.get("word") or "").strip().lower()
            if not w:
                continue
            out[w] = {
                "word": w,
                "collocation": str(row.get("collocation") or "").strip(),
                "collocation_zh": str(row.get("collocation_zh") or "").strip(),
                "l1_pitfall_zh": str(row.get("l1_pitfall_zh") or "").strip(),
                "example_original": str(row.get("example_original") or "").strip(),
                "example_zh": str(row.get("example_zh") or "").strip(),
            }
    return out


def depth_supplement_stats_v185() -> Dict[str, Any]:
    rows = load_course_depth_supplement_v185()
    return {
        "rows": len(rows),
        "words": len(rows),
        "all_have_six_fields": all(all(r.get(k) for k in ("word", "collocation", "collocation_zh", "l1_pitfall_zh", "example_original", "example_zh")) for r in rows.values()),
        "synthetic": True,
        "human_review": False,
        "source_layer": "course_depth_supplement_v185.tsv",
        "note": "只作为学习端课程补充层，不修改冻结主词库/主内容库；仍待真人复核。",
    }


# ---------------------------------------------------------------------------
# 句子练习与阅读画像
# ---------------------------------------------------------------------------

def _sentence_items_for_week(stage: str, track: str, week: int, target_words: Sequence[str],
                             cards_by_word: Mapping[str, Mapping[str, Any]],
                             pool: Sequence[Mapping[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    rng = random.Random(185000 + week * 97 + len(target_words))
    for w in target_words:
        if len(items) >= limit:
            break
        card = cards_by_word.get(w)
        if not card:
            continue
        ex = str(card.get("ex") or "")
        if not ex or w.lower() not in ex.lower():
            continue
        blanked = v184._blank_word(ex, w)
        if "______" not in blanked:
            continue
        opts = [w] + v184._distractors([c for c in pool if c.get("w") != w], card, "w", 3)
        opts = list(dict.fromkeys(opts))
        if len(opts) < 4:
            continue
        rng.shuffle(opts)
        ans = opts.index(w)
        items.append({
            "id": f"{stage}-{track}-w{week}-q{len(items) + 1}",
            "word": w,
            "prompt": "选择最合适的词填入句子：" + blanked,
            "sentence": ex,
            "sentence_zh": str(card.get("ex_zh") or ""),
            "options": opts,
            "answer": ans,
            "answer_text": w,
            "skill": "context_cloze",
        })
    return items


def _passage_metrics(passage: Mapping[str, Any], target_words: Sequence[str], lex_set: set) -> Dict[str, Any]:
    text = str(passage.get("text") or "")
    tokens = [t.lower() for t in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)]
    target = [str(w).lower() for w in target_words]
    target_set = set(target)
    target_hits = {w for w in target_set if any(t == w or t.startswith(w) for t in tokens)}
    target_token_count = sum(1 for t in tokens if any(t == w or t.startswith(w) for w in target_set))
    in_lex = sum(1 for t in tokens if t in lex_set)
    sents = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    return {
        "passage_id": passage.get("id"),
        "title": passage.get("title"),
        "grade_band": passage.get("grade_band"),
        "word_count": len(tokens),
        "unique_words": len(set(tokens)),
        "sentence_count": max(1, len(sents)),
        "avg_sentence_len": round(len(tokens) / max(1, len(sents)), 1),
        "in_lexicon_token_ratio": round(in_lex / len(tokens), 3) if tokens else 0.0,
        "target_word_count": len(target_set),
        "target_word_hits": len(target_hits),
        "target_word_coverage": round(len(target_hits) / len(target_set), 3) if target_set else 0.0,
        "target_token_density": round(target_token_count / len(tokens), 3) if tokens else 0.0,
        "out_of_lexicon_token_ratio": round(1 - (in_lex / len(tokens)), 3) if tokens else 0.0,
    }


# ---------------------------------------------------------------------------
# 六学段核心包（v1.84 + G7 深度补充 + 周练习）+ 六学段进阶包
# ---------------------------------------------------------------------------

def _patch_core_pack_v185(code: str, pack: Dict[str, Any], supplement: Mapping[str, Mapping[str, str]]) -> Dict[str, Any]:
    p = copy.deepcopy(pack)
    p["schema"] = COURSE_SCHEMA_V185
    p["version"] = __version__
    p["track"] = "core"
    p["track_name_zh"] = TRACK_NAMES_V185["core"]
    p["next_track"] = "advanced"
    p["next_track_name_zh"] = TRACK_NAMES_V185["advanced"]
    p["next_track_hint"] = "完成本学段核心 12 周后，进入同主题进阶课程包；进阶后再按课程地图进入拓展阅读。"
    if code == "senior":
        for c in p["cards"]:
            row = supplement.get(str(c.get("w") or "").lower())
            if not row:
                continue
            changed = False
            if not c.get("usage"):
                c.setdefault("usage", []).append({
                    "c": row["collocation"], "zh": row["collocation_zh"], "tip": row["l1_pitfall_zh"],
                    "ex": row["example_original"], "ex_zh": row["example_zh"],
                    "source": "course_depth_supplement_v185",
                })
                changed = True
            if not c.get("phrases"):
                c.setdefault("phrases", []).append({
                    "p": row["collocation"], "zh": row["collocation_zh"],
                    "ex": row["example_original"], "ex_zh": row["example_zh"],
                    "source": "course_depth_supplement_v185",
                })
                changed = True
            if changed:
                c["has_depth"] = True
                c["depth_supplement"] = "course_depth_supplement_v185"
    cards_by_word = {str(c["w"]): c for c in p["cards"]}
    lex_set = set(v184._lexicon_by_word().keys())
    for wk in p["weeks"]:
        wk["track"] = "core"
        wk["sentence_practice"] = _sentence_items_for_week(code, "core", int(wk["week"]), wk["target_words"], cards_by_word, p["cards"])
        wk["readability"] = _passage_metrics(wk.get("passage") or {}, wk["target_words"], lex_set)
    p["stats"] = v184._course_stats(p["cards"], p["weeks"])
    return p


def _build_advanced_pack_v185(code: str, core: Mapping[str, Any], lex_rows: Sequence[Mapping[str, Any]],
                              senses, phrases, usage) -> Dict[str, Any]:
    used = {str(c["w"]) for c in core["cards"]}
    candidates = [r for r in lex_rows if r.get("grade_band") in set(v184.STAGE_BANDS_V184[code]) and v184._norm(r.get("word")) not in used]
    ranked = sorted(candidates, key=lambda r: (-v184._selection_score(r, senses, phrases, usage), v184._norm(r.get("word"))))
    chosen = ranked[:v184.STAGE_WORDS_V184]
    cards = [v184._card_from_word(v184._norm(r.get("word")), r, senses, phrases, usage) for r in chosen]
    if not cards:
        raise ValueError(f"no advanced words for {code}")
    weeks_count = max(1, len(cards) // v184.WEEK_WORDS_V184)
    themes = [w["theme"] for w in core["weeks"][:weeks_count]]
    buckets = v184._assign_weeks(cards, themes)
    cards_by_word = {str(c["w"]): c for c in cards}
    lex_set = set(v184._lexicon_by_word().keys())
    weeks: List[Dict[str, Any]] = []
    for i in range(weeks_count):
        cw = core["weeks"][i]
        target = [c["w"] for c in buckets[i]]
        daily = [[c["w"] for c in buckets[i][j * 5:(j + 1) * 5]] for j in range(5)]
        passage = copy.deepcopy(cw.get("passage") or {})
        output = copy.deepcopy(cw.get("output_task") or {})
        output["prompt"] = ("从进阶包本周 25 词中选 5–8 个，" + str(output.get("prompt") or "完成一次口头或书面输出。")
                            + "（" + str(v184.STAGE_EXPECTATION_V184[code]) + "）")
        weeks.append({
            "week": i + 1,
            "theme": cw.get("theme"),
            "phase": cw.get("phase"),
            "phase_focus": cw.get("phase_focus"),
            "checkpoint": bool(cw.get("checkpoint") or (i + 1) in (4, 8, 12)),
            "track": "advanced",
            "reading_mode": "revisit_core_passage",
            "target_words": target,
            "daily_words": daily,
            "passage": passage,
            "phonics_focus": copy.deepcopy(cw.get("phonics_focus") or {}),
            "language_focus": copy.deepcopy(cw.get("language_focus") or {}),
            "output_task": output,
            "can_do": list(cw.get("can_do") or []),
            "sentence_practice": _sentence_items_for_week(code, "advanced", i + 1, target, cards_by_word, cards),
            "readability": _passage_metrics(passage, target, lex_set),
        })
    stats = v184._course_stats(cards, weeks)
    return {
        "schema": COURSE_PACK_SCHEMA_V185,
        "version": __version__,
        "stage": code,
        "name_zh": core["name_zh"],
        "grade_bands": list(core["grade_bands"]),
        "daily_minutes": int(core["daily_minutes"]),
        "weeks_count": weeks_count,
        "week_words": v184.WEEK_WORDS_V184,
        "word_count": len(cards),
        "track": "advanced",
        "track_name_zh": TRACK_NAMES_V185["advanced"],
        "next_track": None,
        "next_track_hint": "完成进阶包后，回到课程地图按本学段拓展词表继续阅读；建议以教师或家长推荐为主。",
        "cards": cards,
        "weeks": weeks,
        "stats": stats,
        "boundary": _boundary_v185(),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
    }


@lru_cache(maxsize=1)
def _build_all_packs_v185() -> Dict[str, Dict[str, Any]]:
    raw = v184.build_course_packs_v184()
    supplement = load_course_depth_supplement_v185()
    lex_rows = list(v184._lexicon_by_word().values())
    senses, phrases, usage = v184._depth_indexes()
    core: Dict[str, Dict[str, Any]] = {}
    advanced: Dict[str, Dict[str, Any]] = {}
    for code in v184.STAGE_ORDER_V184:
        core[code] = _patch_core_pack_v185(code, raw[code], supplement)
        advanced[code] = _build_advanced_pack_v185(code, core[code], lex_rows, senses, phrases, usage)
    return {"core": core, "advanced": advanced}


def build_course_packs_v185() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v185()["core"])


def build_advanced_packs_v185() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v185()["advanced"])


def build_stage_course_pack_v185(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in v184.STAGE_ORDER_V184:
        stage = "primary_high"
    if track not in TRACK_ORDER_V185:
        track = "core"
    return copy.deepcopy(_build_all_packs_v185()[track][stage])


def build_course_map_v185(packs: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = packs or build_course_packs_v185()
    adv = advanced or build_advanced_packs_v185()
    lex_rows = v184._lexicon_by_word().values()
    stage_totals: Dict[str, int] = {}
    for code in v184.STAGE_ORDER_V184:
        bands = set(v184.STAGE_BANDS_V184[code])
        stage_totals[code] = sum(1 for r in lex_rows if r.get("grade_band") in bands)
    stages: List[Dict[str, Any]] = []
    for code in v184.STAGE_ORDER_V184:
        c_words = int(core[code]["word_count"])
        a_words = int(adv[code]["word_count"])
        total = stage_totals[code]
        covered = c_words + a_words
        stages.append({
            "stage": code, "name_zh": core[code]["name_zh"], "grade_bands": list(core[code]["grade_bands"]),
            "stage_lexicon_words": total, "core_words": c_words, "advanced_words": a_words,
            "course_covered_words": covered, "remaining_after_advanced": max(0, total - covered),
            "coverage_pct": round(covered / total * 100, 1) if total else 0.0,
            "core_weeks": len(core[code]["weeks"]), "advanced_weeks": len(adv[code]["weeks"]),
            "route": ["core", "advanced", "extension_reading"],
            "next_after_core": "advanced", "next_after_advanced": "extension_reading",
            "advanced_depth": adv[code]["stats"],
        })
    return {
        "schema": COURSE_MAP_SCHEMA_V185, "version": __version__,
        "stages": stages,
        "totals": {
            "stage_count": len(stages),
            "core_words": sum(s["core_words"] for s in stages),
            "advanced_words": sum(s["advanced_words"] for s in stages),
            "course_covered_words": sum(s["course_covered_words"] for s in stages),
            "stage_lexicon_words": sum(s["stage_lexicon_words"] for s in stages),
            "core_weeks": sum(s["core_weeks"] for s in stages),
            "advanced_weeks": sum(s["advanced_weeks"] for s in stages),
            "total_weeks": sum(s["core_weeks"] + s["advanced_weeks"] for s in stages),
        },
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "课程地图为项目原创课程连续性设计，不是官方课标或教材目录；进阶包阅读为核心包分级阅读回看。",
    }


# ---------------------------------------------------------------------------
# 42 题定级（沿用 v1.84 题目 + 置信提示）
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _placement_cached_v185() -> Dict[str, Any]:
    t = copy.deepcopy(v184._build_placement_cached_v184())
    t["schema"] = PLACEMENT_SCHEMA_V185
    t["version"] = __version__
    t["confidence_rule"] = "按与最近阈值距离给出粗略置信提示（高/中/低/临界），不是统计置信区间，也不是标准化测评。"
    t["teacher_override_allowed"] = True
    return t


def build_placement_test_v185() -> Dict[str, Any]:
    return copy.deepcopy(_placement_cached_v185())


def score_placement_v185(answers: Any) -> Dict[str, Any]:
    r = v184.score_placement_v184(answers)
    r["schema"] = PLACEMENT_RESULT_SCHEMA_V185
    r["version"] = __version__
    thresholds = sorted(v184.PLACEMENT_THRESHOLDS_V184.values())
    correct = int(r.get("correct") or 0)
    nearest = min(thresholds, key=lambda t: abs(correct - t))
    dist = abs(correct - nearest)
    if dist == 0:
        level, note = "borderline", "刚好落在阈值上：建议先按推荐学段起步，1 周后按真实练习表现复测或由教师/家长调整。"
    elif dist <= 2:
        level, note = "low", "离阈值很近：分档可能随几道题变化，建议结合日常表现确认，可在 1 周后复测。"
    elif dist <= 4:
        level, note = "medium", "与阈值有一定距离：可先按推荐学段学习，前两周观察正确率再决定是否调整。"
    else:
        level, note = "high", "与阈值距离较远：本次结果相对稳定，但仍只作课程起点建议。"
    r["confidence_level"] = level
    r["confidence_note"] = note
    r["teacher_override_allowed"] = True
    return r


# ---------------------------------------------------------------------------
# 状态、练习记录、自适应复习与错因诊断
# ---------------------------------------------------------------------------

def _course_for_state(st: Mapping[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any], str]:
    track = st.get("track") if st.get("track") in TRACK_ORDER_V185 else "core"
    code = st.get("stage") if st.get("stage") in v184.STAGE_ORDER_V184 else "primary_high"
    course = build_stage_course_pack_v185(code, track)
    try:
        wk = max(1, min(len(course["weeks"]), int(st.get("week", 1))))
    except (TypeError, ValueError):
        wk = 1
    return st, course, track


def _add_days(day: str, n: int) -> str:
    y, m, d = (int(x) for x in day.split("-"))
    return (_date(y, m, d) + timedelta(days=int(n))).isoformat()


def new_learning_state_v185(stage: str = "primary_high", week: int = 1, track: str = "core") -> Dict[str, Any]:
    if stage not in v184.STAGE_ORDER_V184:
        stage = "primary_high"
    if track not in TRACK_ORDER_V185:
        track = "core"
    st = v184.new_learning_state_v184(stage, week)
    st["schema"] = LEARNER_SCHEMA_V185
    st["version"] = __version__
    st["track"] = track
    st["writing"] = {"checks_done": 0, "draft": "", "saved": {}}
    st["reading_answers"] = {}
    st["speaking"] = {"sessions": 0, "ratings": []}
    st["mistake_stats"] = {}
    st["ratings"] = {}
    return st


def _ensure_state_v185(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v184._ensure_state_v184(state)
    st["schema"] = LEARNER_SCHEMA_V185
    st["version"] = __version__
    if st.get("track") not in TRACK_ORDER_V185:
        st["track"] = "core"
    if not isinstance(st.get("writing"), dict):
        st["writing"] = {"checks_done": 0, "draft": "", "saved": {}}
    st["writing"].setdefault("checks_done", 0)
    st["writing"].setdefault("draft", "")
    st["writing"].setdefault("saved", {})
    st.setdefault("reading_answers", {})
    if not isinstance(st.get("speaking"), dict):
        st["speaking"] = {"sessions": 0, "ratings": []}
    st["speaking"].setdefault("sessions", 0)
    st["speaking"].setdefault("ratings", [])
    st.setdefault("mistake_stats", {})
    st.setdefault("ratings", {})
    # clamp week to selected track length
    _, course, _ = _course_for_state(st)
    st["week"] = max(1, min(len(course["weeks"]), int(st.get("week", 1) or 1)))
    return st


def _mistake_type_for_mode(mode: str) -> str:
    m = str(mode or "").lower()
    if m in ("dictation", "spelling"):
        return "spelling"
    if m.startswith("listen"):
        return "listening"
    if m in ("word_to_meaning", "meaning_to_word", "meaning"):
        return "meaning"
    if m in ("sentence_gap", "sentence_cloze", "context"):
        return "context"
    if m in ("translation", "production", "writing"):
        return "production"
    if m in ("grammar", "language_focus"):
        return "grammar"
    if m in ("speaking", "shadow", "shadowing"):
        return "speaking"
    return "other"


def record_practice_v185(state: Optional[Mapping[str, Any]], word: str, correct: bool, mode: str = "dictation",
                         date: Optional[str] = None, rating: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v185(state)
    day = v184._today(date)
    nxt = v184.record_practice_v184(st, word, correct, mode, day)
    nxt["schema"] = LEARNER_SCHEMA_V185
    nxt["version"] = __version__
    nxt["track"] = st.get("track", "core")
    w = v184._norm(word)
    card = (nxt.get("cards") or {}).get(w)
    if not isinstance(card, dict):
        return _ensure_state_v185(nxt)
    if correct and rating in REVIEW_RATINGS_V185:
        streak = int(card.get("streak") or 0)
        if rating == "easy":
            interval = 14 if streak >= 2 else 7
        elif rating == "hard":
            interval = 3
        else:
            interval = int(card.get("interval_days") or (7 if streak >= 2 else 3))
        card["interval_days"] = interval
        card["due"] = _add_days(day, interval)
        card["last_rating"] = rating
        if nxt.get("history"):
            nxt["history"][-1]["rating"] = rating
            nxt["history"][-1]["interval_days"] = interval
        nxt.setdefault("ratings", {})[w] = rating
    elif rating in REVIEW_RATINGS_V185:
        card["last_rating"] = rating
        if nxt.get("history"):
            nxt["history"][-1]["rating"] = rating
        nxt.setdefault("ratings", {})[w] = rating
    if not correct:
        etype = _mistake_type_for_mode(mode)
        ms = nxt.setdefault("mistake_stats", {})
        ms[etype] = int(ms.get(etype) or 0) + 1
        if nxt.get("history"):
            nxt["history"][-1]["mistake_type"] = etype
    nxt["updated"] = day
    return _ensure_state_v185(nxt)


def due_cards_v185(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> List[str]:
    return v184.due_cards_v184(_ensure_state_v185(state), date)


def record_self_assessment_v185(state: Optional[Mapping[str, Any]], kind: str, score: int,
                                date: Optional[str] = None) -> Dict[str, Any]:
    """记录口语/阅读/写作自评（1–3），只作学习观察，不是评分。"""
    st = _ensure_state_v185(state)
    kind = str(kind or "other")
    sc = max(1, min(3, int(score)))
    if kind == "speaking":
        sp = st.setdefault("speaking", {"sessions": 0, "ratings": []})
        sp["sessions"] = int(sp.get("sessions") or 0) + 1
        sp["ratings"] = (list(sp.get("ratings") or []) + [sc])[-50:]
    elif kind == "reading":
        ra = st.setdefault("reading_answers", {})
        ra["last_score"] = sc
        ra["last_date"] = v184._today(date)
    elif kind == "writing":
        wr = st.setdefault("writing", {"checks_done": 0, "draft": "", "saved": {}})
        wr["checks_done"] = int(wr.get("checks_done") or 0) + 1
    else:
        st.setdefault("self_assessments", []).append({"kind": kind, "score": sc, "date": v184._today(date)})
    st["updated"] = v184._today(date)
    return _ensure_state_v185(st)


def _diagnosis_v185(ms: Mapping[str, Any]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for key, count in sorted((ms or {}).items(), key=lambda kv: (-int(kv[1] or 0), str(kv[0])))[:6]:
        label, advice = MISTAKE_LABELS_V185.get(str(key), MISTAKE_LABELS_V185["other"])
        out.append({"type": key, "label": label, "count": int(count or 0), "advice": advice})
    return out


def summarize_learning_state_v185(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                                  pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v185(state)
    _, course, track = _course_for_state(st)
    course = dict(pack or course)
    s = v184.summarize_learning_state_v184(st, date, pack=course)
    s["schema"] = LEARNER_SUMMARY_SCHEMA_V185
    s["version"] = __version__
    s["track"] = track
    s["track_name"] = TRACK_NAMES_V185[track]
    s["week"] = int(st.get("week") or 1)
    s["course_words"] = course["word_count"]
    s["diagnosis"] = _diagnosis_v185(st.get("mistake_stats") or {})
    s["track_hint"] = _track_hint_v185(st, course, track)
    return s


def _track_hint_v185(st: Mapping[str, Any], course: Mapping[str, Any], track: str) -> str:
    cards = st.get("cards") or {}
    words = [c["w"] for c in course.get("cards") or []]
    touched = sum(1 for w in words if w in cards and cards[w].get("attempts"))
    if track == "core" and touched >= len(words):
        return "核心课程包已全部接触，可进入同主题进阶课程包。"
    if track == "advanced" and touched >= len(words):
        return "进阶课程包已全部接触，可按课程地图进入拓展阅读。"
    return ""


def _week_for_plan_v185(st: Mapping[str, Any], course: Mapping[str, Any]) -> Tuple[int, Dict[str, Any]]:
    cards = st.get("cards") or {}
    weeks = course.get("weeks") or []
    start = max(1, min(len(weeks), int(st.get("week") or 1))) if weeks else 1
    for wk in range(start, len(weeks) + 1):
        week = weeks[wk - 1]
        if any(w not in cards for w in week.get("target_words") or []):
            return wk, week
    return start, weeks[start - 1]


def build_daily_plan_v185(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                          pack: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v185(state)
    _, course, track = _course_for_state(st)
    course = dict(pack or course)
    day = v184._today(date)
    wk, week = _week_for_plan_v185(st, course)
    cards = st.get("cards") or {}
    due = due_cards_v185(st, day)[:10]
    weak = [w["word"] for w in summarize_learning_state_v185(st, day, course).get("weak_words", [])]
    weak = [w for w in weak if w not in due][:5]
    week_words = list(week.get("target_words") or [])
    unseen = [w for w in week_words if w not in cards and w not in due][: (4 if st["stage"] in ("primary_low", "primary_mid") else 5)]
    warm = week_words[:2]
    passage = week.get("passage") or {}
    questions = list(passage.get("questions") or [])
    sentence_practice = list(week.get("sentence_practice") or [])
    tasks = [
        {"order": 1, "type": "review_due", "label": "复习到期词（先回忆再看答案）", "words": due, "count": len(due)},
        {"order": 2, "type": "weak_words", "label": "错词回炉（隔天再测）", "words": weak, "count": len(weak)},
        {"order": 3, "type": "warmup", "label": "本周主题听音/拼读热身", "words": warm, "count": len(warm)},
        {"order": 4, "type": "new_words", "label": f"第 {wk} 周「{week['theme']}」目标词（听—读—拼）", "words": unseen, "count": len(unseen)},
        {"order": 5, "type": "dictation", "label": "拼写/听写（本周新词 + 到期词）", "words": (unseen + due)[:6], "count": len((unseen + due)[:6])},
        {"order": 6, "type": "reading", "label": "本周分级阅读（先读后答题）", "passage_id": passage.get("id"),
         "passage_title": passage.get("title"), "count": 1 if passage else 0},
        {"order": 7, "type": "language_focus", "label": "本周语言功能输出", "function_zh": (week.get("language_focus") or {}).get("function_zh"),
         "prompt": (week.get("language_focus") or {}).get("prompt"), "count": 1},
        {"order": 8, "type": "output", "label": "本周输出任务", "task": copy.deepcopy(week.get("output_task") or {}), "count": 1},
        {"order": 9, "type": "reading_questions", "label": "阅读问答题（先写答案再看参考）", "passage_id": passage.get("id"),
         "questions": copy.deepcopy(questions), "count": len(questions)},
        {"order": 10, "type": "sentence_cloze", "label": "句内填空（本周目标词 5 题）", "items": copy.deepcopy(sentence_practice), "count": len(sentence_practice)},
        {"order": 11, "type": "speaking_shadow", "label": "跟读自评（听—跟读—回听）", "words": warm, "sentence": str(passage.get("text") or "")[:180],
         "count": 1},
    ]
    return {
        "schema": DAILY_PLAN_SCHEMA_V185, "version": __version__, "date": day, "stage": st["stage"],
        "stage_name": course["name_zh"], "grade_bands": list(course["grade_bands"]),
        "track": track, "track_name": TRACK_NAMES_V185[track],
        "week": wk, "week_theme": week["theme"], "daily_minutes": course["daily_minutes"],
        "week_word_count": len(week_words), "course_word_count": course["word_count"],
        "review_due_count": len(due), "new_word_count": len(unseen),
        "tasks": tasks,
        "passage": copy.deepcopy(passage),
        "phonics_focus": copy.deepcopy(week.get("phonics_focus")),
        "language_focus": copy.deepcopy(week.get("language_focus")),
        "output_task": copy.deepcopy(week.get("output_task")),
        "reading_questions": copy.deepcopy(questions),
        "sentence_practice": copy.deepcopy(sentence_practice),
        "writing_prompt": copy.deepcopy(week.get("output_task")),
        "speaking_prompt": {"words": warm, "sentence": str(passage.get("text") or "")[:180]},
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS_V185), "wrong_next_day": True,
                          "ratings": list(REVIEW_RATINGS_V185),
                          "rating_policy": {"easy": "7–14 天", "ok": "3/7/14 天", "hard": "3 天", "wrong": "次日"},
                          "max_new_per_day": 4 if st["stage"] in ("primary_low", "primary_mid") else 5,
                          "mastery_levels": ["未接触", "见过", "能辨认", "能拼写", "已掌握"]},
        "next_step": summarize_learning_state_v185(st, day, course).get("next_step", ""),
        "synthetic": True, "human_review": False, "real_student_data": False, "boundary": _boundary_v185(),
    }


def build_parent_summary_v185(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v185(state)
    p = v184.build_parent_summary_v184(st, date)
    p["schema"] = PARENT_SUMMARY_SCHEMA_V185
    p["version"] = __version__
    p["track"] = st.get("track", "core")
    p["track_name"] = TRACK_NAMES_V185.get(st.get("track", "core"), TRACK_NAMES_V185["core"])
    p["diagnosis"] = _diagnosis_v185(st.get("mistake_stats") or {})
    p["speaking_sessions"] = int((st.get("speaking") or {}).get("sessions") or 0)
    p["writing_checks"] = int((st.get("writing") or {}).get("checks_done") or 0)
    return p


def build_teacher_class_report_v185(students: Any, date: Optional[str] = None) -> Dict[str, Any]:
    r = v184.build_teacher_class_report_v184(students, date)
    r["schema"] = TEACHER_CLASS_SCHEMA_V185
    r["version"] = __version__
    r["course_version"] = "v1.85"
    r["track_support"] = list(TRACK_ORDER_V185)
    return r


def render_teacher_class_report_markdown_v185(report: Mapping[str, Any]) -> str:
    return v184.render_teacher_class_report_markdown_v184(report).replace("v1.84", "v1.85")


# ---------------------------------------------------------------------------
# 音频清单、可解码性画像、语义预审、AI 模拟评审团、工作台分流
# ---------------------------------------------------------------------------

def build_audio_manifest_v185(packs: Optional[Mapping[str, Any]] = None,
                              advanced: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    core = packs or build_course_packs_v185()
    adv = advanced or build_advanced_packs_v185()
    items: List[Dict[str, Any]] = []
    n = 0
    for track, collection in (("core", core), ("advanced", adv)):
        for code in v184.STAGE_ORDER_V184:
            for card in collection[code]["cards"]:
                n += 1
                w = str(card["w"])
                items.append({
                    "asset_id": f"W{n:04d}", "stage": code, "track": track, "kind": "word", "text": w,
                    "meaning_zh": card.get("zh", ""), "grade_band": card.get("band", ""),
                    "planned_filename": f"audio/word/{w}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    n = 0
    for track, collection in (("core", core), ("advanced", adv)):
        for code in v184.STAGE_ORDER_V184:
            for card in collection[code]["cards"]:
                n += 1
                w = str(card["w"])
                items.append({
                    "asset_id": f"S{n:04d}", "stage": code, "track": track, "kind": "sentence",
                    "text": str(card.get("ex") or ""), "meaning_zh": str(card.get("ex_zh") or ""),
                    "grade_band": card.get("band", ""),
                    "planned_filename": f"audio/sentence/{w}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    word_rows = sum(1 for x in items if x["kind"] == "word")
    sent_rows = sum(1 for x in items if x["kind"] == "sentence")
    return {
        "schema": AUDIO_MANIFEST_SCHEMA_V185, "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "bundled_audio_files": 0, "items": items,
        "stages": list(v184.STAGE_ORDER_V184), "tracks": list(TRACK_ORDER_V185),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


def audit_readability_v185(core: Optional[Mapping[str, Any]] = None,
                           advanced: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v185()
    adv = advanced or build_advanced_packs_v185()
    rows: List[Dict[str, Any]] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in v184.STAGE_ORDER_V184:
            for wk in collection[code]["weeks"]:
                ps = wk.get("passage") or {}
                m = copy.deepcopy(wk.get("readability") or {})
                m.update({"stage": code, "track": track, "week": wk.get("week"), "reading_mode": wk.get("reading_mode", "new_passage")})
                rows.append(m)
    cov = [r.get("target_word_coverage", 0.0) for r in rows]
    inlex = [r.get("in_lexicon_token_ratio", 0.0) for r in rows]
    wc = [r.get("word_count", 0) for r in rows]
    low = [r for r in rows if r.get("target_word_coverage", 0.0) < 0.2]
    return {
        "schema": READABILITY_SCHEMA_V185, "version": __version__,
        "passages": len(rows), "core_passages": sum(1 for r in rows if r["track"] == "core"),
        "advanced_revisit_rows": sum(1 for r in rows if r["track"] == "advanced"),
        "avg_target_word_coverage": round(sum(cov) / len(cov), 3) if cov else 0.0,
        "avg_in_lexicon_token_ratio": round(sum(inlex) / len(inlex), 3) if inlex else 0.0,
        "avg_word_count": round(sum(wc) / len(wc), 1) if wc else 0.0,
        "low_target_coverage_rows": len(low),
        "rows": rows,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "note": "画像用于发现阅读与本周目标词重合偏低或生词比例偏高的情况，不等于真实学生可解码性测量。",
    }


def precheck_course_semantics_v185(core: Optional[Mapping[str, Any]] = None,
                                   advanced: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import precheck_pack_semantic as _pre183
    core = core or build_course_packs_v185()
    adv = advanced or build_advanced_packs_v185()
    cards = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in v184.STAGE_ORDER_V184:
            for c in collection[code]["cards"]:
                cards.append({"w": c["w"], "ex": c["ex"], "ex_zh": c["ex_zh"], "stage": code, "track": track})
    sem = _pre183({"cards": cards})
    sem["schema"] = SEMANTIC_PRECHECK_SCHEMA_V185
    sem["version"] = __version__
    sem["stages"] = list(v184.STAGE_ORDER_V184)
    sem["tracks"] = list(TRACK_ORDER_V185)
    sem["cards"] = len(cards)
    return sem


def _card_panel_scores_v185(c: Mapping[str, Any]) -> Dict[str, Any]:
    w = str(c.get("w") or "")
    ex = str(c.get("ex") or "")
    zh = str(c.get("ex_zh") or "")
    toks = ex.split()
    flags: List[str] = []
    naturalness = 5.0
    if not (4 <= len(toks) <= 24):
        naturalness -= 1.0; flags.append("example_length")
    if not re.search(r"[.!?]$", ex.strip()):
        naturalness -= 0.5; flags.append("example_punctuation")
    if "  " in ex:
        naturalness -= 0.5; flags.append("double_space")
    if w.lower() not in ex.lower():
        naturalness -= 2.0; flags.append("word_missing_in_example")
    age = 5.0
    band = str(c.get("band") or "")
    if band in ("G1", "G2") and len(toks) > 14:
        age -= 1.0; flags.append("long_for_primary_low")
    if band == "G3" and len(toks) > 18:
        age -= 0.5; flags.append("long_for_primary_high")
    translation = 5.0
    if not zh.strip():
        translation = 1.0; flags.append("missing_translation")
    else:
        ratio = len(zh) / max(1, len(ex))
        if ratio < 0.2 or ratio > 2.6:
            translation -= 1.0; flags.append("translation_ratio")
        if re.search(r"[A-Za-z]", zh):
            translation -= 0.5; flags.append("latin_in_translation")
    example_quality = 5.0
    if ex.lower().count(w.lower()) > 1:
        example_quality -= 0.5; flags.append("word_repeated")
    if not str(c.get("zh") or "").strip():
        example_quality -= 1.5; flags.append("missing_meaning")
    primary = round(naturalness * 0.25 + age * 0.35 + translation * 0.20 + example_quality * 0.20, 2)
    secondary = round(naturalness * 0.30 + age * 0.20 + translation * 0.25 + example_quality * 0.25, 2)
    native = round(naturalness * 0.40 + age * 0.15 + translation * 0.20 + example_quality * 0.25, 2)
    consensus = round((primary + secondary + native) / 3, 2)
    if consensus >= 4.5 and not flags:
        action = "accept_ai_simulated"
    elif consensus >= 3.8 or flags:
        action = "revise_hint"
    else:
        action = "needs_human_review"
    return {"primary_teacher": primary, "secondary_teacher": secondary, "native_editor": native,
            "consensus": consensus, "action": action, "flags": flags}


def build_ai_panel_review_v185(core: Optional[Mapping[str, Any]] = None,
                               advanced: Optional[Mapping[str, Any]] = None,
                               workbench_csv: Optional[Path] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v185()
    adv = advanced or build_advanced_packs_v185()
    card_rows: List[Dict[str, Any]] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in v184.STAGE_ORDER_V184:
            for c in collection[code]["cards"]:
                s = _card_panel_scores_v185(c)
                card_rows.append({"stage": code, "track": track, "word": c["w"], "band": c.get("band"),
                                  "zh": c.get("zh"), "ex": c.get("ex"), "ex_zh": c.get("ex_zh"), **s})
    counts = Counter(r["action"] for r in card_rows)
    flag_counts = Counter(f for r in card_rows for f in r["flags"])
    flagged = [r for r in card_rows if r["action"] != "accept_ai_simulated" or r["flags"]]
    # workbench: read v1.84 375 rows, attach AI panel triage; never change human status
    wb_path = workbench_csv or (Path(__file__).resolve().parents[2] / "reports" / "v1.18" / "review_workbench_v184.csv")
    wb_rows: List[Dict[str, Any]] = []
    if wb_path.exists():
        with wb_path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                en = str(row.get("en") or ""); zh = str(row.get("zh") or "")
                flags = []
                score = 5.0
                if len(en.split()) < 4:
                    score -= 1.0; flags.append("short_example")
                if not zh:
                    score -= 2.0; flags.append("missing_zh")
                elif len(zh) / max(1, len(en)) > 2.6:
                    score -= 0.5; flags.append("long_zh")
                if str(row.get("category") or "") == "sensitive_word":
                    score -= 0.5; flags.append("sensitive_word_human_first")
                if score >= 4.5:
                    action = "hold_low_priority"
                elif score >= 3.5:
                    action = "recommend_human_review"
                else:
                    action = "recommend_rewrite_before_human_review"
                out = dict(row)
                out["ai_panel_score"] = round(score, 2)
                out["ai_panel_flags"] = ";".join(flags)
                out["ai_panel_action"] = action
                out["ai_panel_status"] = "suggested_only_not_human_review"
                wb_rows.append(out)
    return {
        "schema": AI_PANEL_SCHEMA_V185, "version": __version__,
        "panel": ["primary_teacher", "secondary_teacher", "native_editor"],
        "reviewer_type": "ai_simulated_panel_rules_v185",
        "cards": len(card_rows), "action_counts": dict(counts), "flag_counts": dict(flag_counts),
        "flagged_cards": len(flagged), "card_rows": card_rows, "flagged_rows": flagged,
        "workbench_rows": len(wb_rows), "workbench_rows_detail": wb_rows,
        "workbench_status": "all suggestions only; human status unchanged; reviewed=0",
        "workbench_action_counts": dict(Counter(r["ai_panel_action"] for r in wb_rows)),
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "AI 模拟评审团是透明规则多视角分流，不是大模型语义判断，也不是真人教师；不改变 human_review=false，不替代真人复核。",
    }


# ---------------------------------------------------------------------------
# 学习包
# ---------------------------------------------------------------------------

def _boundary_v185() -> str:
    return ("本页为项目原创学段课程工具（synthetic=true / human_review=false）：六学段核心包 1,800 词 + 进阶包 1,400 词，"
            "共 3,200 词来自本项目 15,753 词主词库；高阶词补充为课程补充层；定级、每日计划与自评仅作学习建议，"
            "不是标准化测评、不排名、不预测考试成绩；真实学生数据 0、真人教师评分 0；不随包分发音频，朗读仅调用设备本地语音；"
            "学段课程与能力目标是项目原创设计，不是官方课标或教材目录；不宣称提分。")


def build_learning_pack_v185() -> Dict[str, Any]:
    core = build_course_packs_v185()
    adv = build_advanced_packs_v185()
    placement = build_placement_test_v185()
    audio = build_audio_manifest_v185(core, adv)
    course_map = build_course_map_v185(core, adv)
    readability = audit_readability_v185(core, adv)
    panel = build_ai_panel_review_v185(core, adv)
    supplement = depth_supplement_stats_v185()
    senior_stats = core["senior"]["stats"]
    panel_summary = {
        "cards": panel["cards"], "action_counts": panel["action_counts"], "flagged_cards": panel["flagged_cards"],
        "workbench_rows": panel["workbench_rows"], "workbench_action_counts": panel["workbench_action_counts"],
        "reviewer_type": panel["reviewer_type"], "synthetic": True, "human_review": False,
    }
    return {
        "schema": PACK_SCHEMA_V185, "app_schema": APP_SCHEMA_V185, "version": __version__,
        "kind": "learning_engine_v185", "synthetic": True, "human_review": False, "real_student_data": False,
        "calibrated": False, "not_official_curriculum": True,
        "stage_paths": copy.deepcopy(v184.stage_paths()),
        "stage_course_packs": core,
        "stage_advanced_packs": adv,
        "course_map": course_map,
        "placement": placement,
        "entry_routes": [
            {"code": "zero_start", "name_zh": "零起点入口", "entry_stage": "primary_low",
             "grade_note": "适用于尚未系统学过英语或基础薄弱的学习者（不按年龄硬性限制）。",
             "diagnostic_focus": ["听音辨词", "字母音", "基础词汇认读"],
             "bridge_plan": "从 primary_low 核心包 12 周开始，完成 300 词后进入 100 词进阶包（G1 全量覆盖）。"},
            {"code": "primary_grade3", "name_zh": "小学中段入口", "entry_stage": "primary_mid",
             "grade_note": "适用于已接触少量英语、需要补齐高频词与拼读的学习者。",
             "diagnostic_focus": ["高频词认读", "听写", "短句理解"],
             "bridge_plan": "先做 42 题定级；从 primary_mid 核心包开始，必要时回补 primary_low，完成后进入 100 词进阶包。"},
            {"code": "junior_grade7", "name_zh": "初中起点入口", "entry_stage": "bridge",
             "grade_note": "适用于小学毕业或初中起始，需要从 G4 衔接进入 G5/G6 的学习者。",
             "diagnostic_focus": ["句子理解", "词义辨析", "拼写与语法线索"],
             "bridge_plan": "先走 bridge 核心 12 周，再进入 bridge 进阶 12 周，然后进入 junior 核心包。"},
            {"code": "senior_start", "name_zh": "高中起点入口", "entry_stage": "senior",
             "grade_note": "适用于高中阶段，需要学术词汇、阅读与观点表达的学习者。",
             "diagnostic_focus": ["学术词义", "语篇理解", "观点表达"],
             "bridge_plan": "直接进入 senior 核心 12 周（已补 206 词搭配与用法），再进入 senior 进阶 12 周。"},
        ],
        "capability_map": v184._capability_map_v184(),
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS_V185), "wrong_next_day": True,
                          "ratings": list(REVIEW_RATINGS_V185),
                          "rating_policy": {"easy": "7–14 天", "ok": "3/7/14 天", "hard": "3 天", "wrong": "次日"},
                          "max_new_per_day": 5, "mastery_levels": ["未接触", "见过", "能辨认", "能拼写", "已掌握"]},
        "listening_policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                             "note": "单词与例句朗读只调用设备本地语音，无音频文件随包。"},
        "writing_progression": copy.deepcopy(v184.WRITING_PROGRESSION),
        "phonics_support": copy.deepcopy(v184.PHONICS_SUPPORT),
        "semantic_rubric": v184._semantic_rubric_v184(),
        "audio_manifest_summary": {"rows": audio["rows"], "word_rows": audio["word_rows"],
                                   "sentence_rows": audio["sentence_rows"], "bundled_audio_files": 0},
        "course_summary": {
            "stage_count": len(core),
            "core_words_per_stage": v184.STAGE_WORDS_V184,
            "core_words_total": sum(p["word_count"] for p in core.values()),
            "advanced_words_total": sum(p["word_count"] for p in adv.values()),
            "total_course_words": sum(p["word_count"] for p in core.values()) + sum(p["word_count"] for p in adv.values()),
            "core_weeks_total": sum(len(p["weeks"]) for p in core.values()),
            "advanced_weeks_total": sum(len(p["weeks"]) for p in adv.values()),
            "total_weeks": sum(len(p["weeks"]) for p in core.values()) + sum(len(p["weeks"]) for p in adv.values()),
            "placement_items": placement["item_count"],
            "total_reading_weeks": sum(len(p["weeks"]) for p in core.values()) + sum(len(p["weeks"]) for p in adv.values()),
        },
        "depth_supplement_summary": {**supplement, "senior_core_stats": senior_stats},
        "readability_summary": {"passages": readability["passages"], "avg_target_word_coverage": readability["avg_target_word_coverage"],
                                "avg_in_lexicon_token_ratio": readability["avg_in_lexicon_token_ratio"],
                                "low_target_coverage_rows": readability["low_target_coverage_rows"]},
        "ai_panel_summary": panel_summary,
        "product_features": [
            "core_plus_advanced_tracks", "course_map", "reading_questions", "sentence_cloze", "translation_mode",
            "writing_workspace", "speaking_shadow_self_assessment", "mistake_diagnosis", "review_ratings",
            "backup_import_restore", "multi_profile", "print_sheet", "teacher_class_report",
        ],
        "boundary": _boundary_v185(),
    }