# -*- coding: utf-8 -*-
"""词阶 CiJie v1.84 学段课程引擎。

核心修复：v1.83 的学习闭环只使用 300 词小升初包，导致 G4–G7 学段没有真实词源。
v1.84 为六个学段各构建 300 词「学段课程包」（共 1,800 词，全部来自 15,753 词主词库），
并把 12 周主题、25 词/周、分级阅读、拼读重点、语言功能与输出任务绑定为可执行的周课程。

数据全部为项目自有原创 / AI 辅助原创（synthetic=true / human_review=false），
不冒充真人审校、真实学生数据或真实效度证据。
"""
from __future__ import annotations

import copy
import csv
import random
from collections import Counter
from datetime import date as _date
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__, core_content, lexicon, passages, senses_phrases, usage_notes
from .learning_loop_v182 import PHONICS_SUPPORT, WRITING_PROGRESSION, build_stage_plan, stage_path, stage_paths

COURSE_SCHEMA_V184 = "cijie-stage-course-v184-1.0"
COURSE_PACK_SCHEMA_V184 = "cijie-stage-course-pack-v184-1.0"
APP_SCHEMA_V184 = "cijie-learning-app-v184-1.0"
PACK_SCHEMA_V184 = "cijie-learning-pack-v184-1.0"
PLACEMENT_SCHEMA_V184 = "cijie-placement-v184-1.0"
PLACEMENT_RESULT_SCHEMA_V184 = "cijie-placement-result-v184-1.0"
LEARNER_SCHEMA_V184 = "cijie-learning-state-v184-1.0"
DAILY_PLAN_SCHEMA_V184 = "cijie-daily-plan-v184-1.0"
PARENT_SUMMARY_SCHEMA_V184 = "cijie-parent-summary-v184-1.0"
TEACHER_CLASS_SCHEMA_V184 = "cijie-teacher-class-report-v184-1.0"
AUDIO_MANIFEST_SCHEMA_V184 = "cijie-audio-manifest-v184-1.0"
SEMANTIC_PRECHECK_SCHEMA_V184 = "cijie-semantic-precheck-v184-1.0"

WEEK_WORDS_V184 = 25
WEEKS_V184 = 12
STAGE_WORDS_V184 = WEEK_WORDS_V184 * WEEKS_V184
STAGE_ORDER_V184 = ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")
STAGE_BANDS_V184 = {
    "primary_low": ["G1"],
    "primary_mid": ["G2"],
    "primary_high": ["G3"],
    "bridge": ["G4"],
    "junior": ["G5", "G6"],
    "senior": ["G7"],
}
PLACEMENT_ITEMS_PER_BAND_V184 = 6
PLACEMENT_THRESHOLDS_V184 = {
    "senior": 36, "junior": 30, "bridge": 24, "primary_high": 18, "primary_mid": 12, "primary_low": 0,
}
REVIEW_INTERVALS_V184 = (1, 3, 7, 14)

_FUNC_POS = {"art", "prep", "conj", "pron", "det", "num", "interj", "aux", "part", "modal", "abbr"}
_POS_ZH = {
    "noun": "名词", "verb": "动词", "adj": "形容词", "adv": "副词", "prep": "介词", "pron": "代词",
    "det": "限定词", "conj": "连词", "num": "数词", "interj": "感叹词", "aux": "助动词", "art": "冠词",
    "part": "小品词", "modal": "情态动词", "abbr": "缩写",
}

# 每周语言功能（原创交际任务，不对应任何教材单元）
LANGUAGE_FOCUS_V184: List[Dict[str, Any]] = [
    {"function_zh": "问候与介绍", "patterns": ["Hello, I'm ...", "This is ..."], "prompt": "用 1–3 句介绍自己或身边的人。"},
    {"function_zh": "描述人与物", "patterns": ["It is ...", "It has ..."], "prompt": "选本周一个词，描述它的样子、特点或用途。"},
    {"function_zh": "表达喜好", "patterns": ["I like ... because ...", "I don't like ..."], "prompt": "说/写一句你喜欢或不喜欢的理由。"},
    {"function_zh": "时间与顺序", "patterns": ["First, ... Then, ...", "At ... I ..."], "prompt": "用 2–3 句说明一件事的顺序。"},
    {"function_zh": "请求与礼貌回应", "patterns": ["Can I ...?", "Could you ...? / Here you are."], "prompt": "设计一个礼貌请求的小对话。"},
    {"function_zh": "能力与习惯", "patterns": ["I can ...", "I usually ..."], "prompt": "说/写一个你会做的事和一个日常习惯。"},
    {"function_zh": "比较与选择", "patterns": ["A is ... than B.", "I prefer ... because ..."], "prompt": "比较两个事物并说明选择。"},
    {"function_zh": "原因与结果", "patterns": ["... because ...", "... so ..."], "prompt": "用本周词说明一个原因和结果。"},
    {"function_zh": "计划与建议", "patterns": ["I'm going to ...", "We should ..."], "prompt": "给同学提一条学习或生活建议。"},
    {"function_zh": "观点与证据", "patterns": ["I think ... because ...", "For example, ..."], "prompt": "表达一个观点并给出一个例子。"},
    {"function_zh": "变化与趋势", "patterns": ["... becomes ...", "... is getting ..."], "prompt": "描述一个变化，并说明它带来的影响。"},
    {"function_zh": "总结与展示", "patterns": ["In short, ...", "The main point is ..."], "prompt": "用 3–5 句总结本周学习成果。"},
]
STAGE_EXPECTATION_V184 = {
    "primary_low": "1 句，能开口模仿即可",
    "primary_mid": "1–2 句，尽量说完整",
    "primary_high": "2–3 句，加入一个细节",
    "bridge": "2–3 句，注意时态与连接词",
    "junior": "3–4 句，给出理由或例子",
    "senior": "4–5 句，有观点、有证据、有总结",
}

# 周主题 -> 词话题索引（用于把本周目标词尽量分配到相关主题）
THEME_TOPIC_RULES: List[Tuple[Tuple[str, ...], Tuple[str, ...]]] = [
    (("问候", "名字", "朋友", "友谊", "家人", "家庭", "自我", "情绪", "人际"), ("self_family", "emotion_character")),
    (("颜色", "形状", "玩具", "衣服", "礼物", "节日"), ("clothing_shopping", "home_living", "culture_history")),
    (("数字", "年龄", "星期", "作息", "一天", "时间"), ("time_calendar", "school_learning")),
    (("宠物", "动物", "农场", "自然", "季节", "天气"), ("animals_plants", "nature_weather")),
    (("食物", "口味", "饮食", "营养", "健康"), ("food_health", "body_sports")),
    (("身体", "动作", "运动", "团队", "兴趣", "游戏"), ("body_sports")),
    (("教室", "文具", "学校", "校园", "学习", "阅读", "认知"), ("school_learning", "language_media")),
    (("位置", "房间", "家庭周末", "社区"), ("home_living", "geography_places")),
    (("交通", "旅行", "城市", "家乡"), ("travel_transport", "geography_places")),
    (("文化", "世界", "故事", "文学", "电影", "艺术", "审美"), ("culture_history", "art_music", "language_media")),
    (("科学", "发现", "科技", "网络", "媒体", "未来", "职业", "经济", "社会", "环境", "环保", "资源",
      "可持续", "全球", "公共安全", "灾害"), ("science_math_tech", "society_business", "academic_inquiry")),
    (("展示", "项目", "作品", "研究", "综合", "学期", "成果"), ("academic_inquiry", "school_learning")),
]


def _today(day: Optional[str] = None) -> str:
    if day:
        return str(day)
    return _date.today().isoformat()


def _norm(word: Any) -> str:
    return str(word or "").strip().lower()


def _data_dir() -> Path:
    return Path(lexicon.default_data_dir())


@lru_cache(maxsize=1)
def _lexicon_by_word() -> Dict[str, Dict[str, str]]:
    path = _data_dir() / "cijie_lexicon.tsv"
    out: Dict[str, Dict[str, str]] = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = _norm(row.get("word"))
            if w:
                out[w] = row
    return out


@lru_cache(maxsize=1)
def _topic_index() -> Dict[str, List[str]]:
    """word -> topic keys；文件缺失时优雅返回空索引。"""
    out: Dict[str, List[str]] = {}
    path = _data_dir() / "cijie_word_topics.tsv"
    if not path.exists():
        return out
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = _norm(row.get("word"))
            t = str(row.get("topic") or "").strip()
            if w and t:
                out.setdefault(w, [])
                if t not in out[w]:
                    out[w].append(t)
    return out


@lru_cache(maxsize=1)
def _depth_indexes() -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, List[Dict[str, Any]]],
                               Dict[str, List[Dict[str, Any]]]]:
    senses: Dict[str, List[Dict[str, Any]]] = {}
    for s in getattr(senses_phrases, "SENSE_ENTRIES", []):
        w = _norm(s.get("word") or s.get("text"))
        if w:
            senses.setdefault(w, []).append({
                "pos": str(s.get("pos") or ""),
                "zh": str(s.get("meaning_zh") or ""),
                "ex": str(s.get("example_original") or ""),
                "ex_zh": str(s.get("example_zh") or ""),
            })
    phrases: Dict[str, List[Dict[str, Any]]] = {}
    for p in getattr(senses_phrases, "PHRASE_ENTRIES", []):
        text = str(p.get("text") or p.get("phrase") or "").strip()
        if not text:
            continue
        low = text.lower()
        tokens = low.replace("-", " ").split()
        # 短语只挂到中心词（首词）或本身等于词头，避免 "the" 误挂大量短语
        heads = [tokens[0]] if tokens else []
        if low not in heads:
            heads.append(low)
        for w in heads:
            phrases.setdefault(w, []).append({
                "p": text,
                "zh": str(p.get("meaning_zh") or ""),
                "ex": str(p.get("example_original") or ""),
                "ex_zh": str(p.get("example_zh") or ""),
            })
    usage: Dict[str, List[Dict[str, Any]]] = {}
    raw_usage = getattr(usage_notes, "USAGE_BY_WORD", None)
    if isinstance(raw_usage, Mapping):
        for w, rows in raw_usage.items():
            if isinstance(rows, Mapping):
                rows = [rows]
            for r in rows if isinstance(rows, Iterable) else []:
                if not isinstance(r, Mapping):
                    continue
                usage.setdefault(_norm(w), []).append({
                    "c": str(r.get("collocation") or ""),
                    "zh": str(r.get("collocation_zh") or ""),
                    "tip": str(r.get("l1_pitfall_zh") or ""),
                    "ex": str(r.get("example_original") or ""),
                    "ex_zh": str(r.get("example_zh") or ""),
                })
    return senses, phrases, usage


def _topics_for_theme(theme: str) -> List[str]:
    out: List[str] = []
    for cues, topics in THEME_TOPIC_RULES:
        if any(c in theme for c in cues):
            for t in topics:
                if t not in out:
                    out.append(t)
    return out or ["academic_inquiry", "school_learning"]


def _selection_score(row: Mapping[str, Any], senses: Mapping[str, Any], phrases: Mapping[str, Any],
                     usage: Mapping[str, Any]) -> float:
    w = _norm(row.get("word"))
    try:
        zipf = float(row.get("zipf") or 0)
    except (TypeError, ValueError):
        zipf = 0.0
    score = zipf
    if usage.get(w):
        score += 0.45
    if senses.get(w):
        score += 0.30
    if phrases.get(w):
        score += 0.12
    if str(row.get("pos") or "") in _FUNC_POS:
        score -= 2.50
    return round(score, 6)


def _card_from_word(w: str, row: Mapping[str, Any], senses: Mapping[str, List[Dict[str, Any]]],
                    phrases: Mapping[str, List[Dict[str, Any]]], usage: Mapping[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    core = core_content.CORE_BY_WORD.get(w) or {}
    sense_rows = list(senses.get(w) or [])[:3]
    phrase_rows = list(phrases.get(w) or [])[:3]
    usage_rows = list(usage.get(w) or [])[:2]
    return {
        "w": w,
        "ipa": str(row.get("ipa") or ""),
        "pos": str(row.get("pos") or ""),
        "pos_zh": _POS_ZH.get(str(row.get("pos") or ""), str(row.get("pos") or "")),
        "zh": str(core.get("meaning_zh") or ""),
        "ex": str(core.get("example_original") or ""),
        "ex_zh": str(core.get("example_zh") or ""),
        "band": str(row.get("grade_band") or ""),
        "zipf": round(float(row.get("zipf") or 0), 3),
        "senses": sense_rows,
        "phrases": phrase_rows,
        "usage": usage_rows,
        "has_depth": bool(sense_rows or phrase_rows or usage_rows),
    }


def _passages_for_stage(code: str) -> List[Dict[str, Any]]:
    bands = set(STAGE_BANDS_V184[code])
    rows = [p for p in getattr(passages, "TEXTS", []) if p.get("grade_band") in bands]
    rows.sort(key=lambda p: (str(p.get("grade_band") or ""), str(p.get("id") or "")))
    if len(rows) < WEEKS_V184:
        return rows
    # 均匀抽取 12 篇，避免只取同一学段开头
    idxs = [round(i * (len(rows) - 1) / (WEEKS_V184 - 1)) for i in range(WEEKS_V184)]
    chosen: List[Dict[str, Any]] = []
    seen: set = set()
    for i in idxs:
        p = rows[i]
        if p.get("id") in seen:
            for q in rows:
                if q.get("id") not in seen:
                    p = q
                    break
        seen.add(p.get("id"))
        chosen.append({
            "id": p.get("id"), "title": p.get("title"), "grade_band": p.get("grade_band"),
            "theme": p.get("theme"), "text": p.get("text"), "zh": p.get("zh"),
            "questions": list(p.get("questions") or []),
        })
    return chosen[:WEEKS_V184]


def _assign_weeks(cards: List[Dict[str, Any]], themes: Sequence[str]) -> List[List[Dict[str, Any]]]:
    """按主题相关优先、频率顺序兜底，把 300 词尽量均匀分到 12 周。"""
    topics = _topic_index()
    week_topics = [_topics_for_theme(t) for t in themes]
    buckets: List[List[Dict[str, Any]]] = [[] for _ in themes]
    remaining: List[Dict[str, Any]] = []
    for c in cards:
        wtop = set(topics.get(c["w"], []))
        candidates = [i for i in range(len(themes)) if len(buckets[i]) < WEEK_WORDS_V184 and wtop.intersection(week_topics[i])]
        if candidates:
            # 主题匹配优先；同分时去当前词最少的周，保证均衡
            i = min(candidates, key=lambda x: (len(buckets[x]), x))
            buckets[i].append(c)
        else:
            remaining.append(c)
    # 兜底：均匀填入未满周
    for c in remaining:
        i = min((i for i in range(len(themes)) if len(buckets[i]) < WEEK_WORDS_V184), key=lambda x: (len(buckets[x]), x))
        buckets[i].append(c)
    # 若主题匹配导致个别周仍多/少，做一次尾部重平衡
    for i in range(len(buckets)):
        while len(buckets[i]) > WEEK_WORDS_V184:
            moved = buckets[i].pop()
            j = min((k for k in range(len(themes)) if k != i), key=lambda k: len(buckets[k]))
            buckets[j].append(moved)
    for i in range(len(buckets)):
        while len(buckets[i]) < WEEK_WORDS_V184:
            donor = max((k for k in range(len(themes)) if k != i), key=lambda k: len(buckets[k]))
            buckets[i].append(buckets[donor].pop())
    assert all(len(b) == WEEK_WORDS_V184 for b in buckets)
    return buckets


@lru_cache(maxsize=1)
def build_course_packs_v184() -> Dict[str, Dict[str, Any]]:
    """构建六个学段的 300 词课程包：每段 12 周 × 25 词，全部来自主词库本学段带。"""
    lex = _lexicon_by_word()
    senses, phrases, usage = _depth_indexes()
    v182 = stage_paths()
    v183_plans = {p["code"]: p for p in v182}
    out: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_V184:
        bands = STAGE_BANDS_V184[code]
        band_set = set(bands)
        candidates = [r for r in lex.values() if r.get("grade_band") in band_set and _norm(r.get("word"))]
        # 稳定性排序：分数降序 + 词形升序
        ranked = sorted(candidates, key=lambda r: (-_selection_score(r, senses, phrases, usage), _norm(r.get("word"))))
        selected = ranked[:STAGE_WORDS_V184]
        cards = [_card_from_word(_norm(r.get("word")), r, senses, phrases, usage) for r in selected]
        base = v183_plans[code]
        weeks_detail = build_stage_plan(code)["weeks_detail"]
        themes = [w["theme"] for w in weeks_detail]
        buckets = _assign_weeks(cards, themes)
        live_passages = _passages_for_stage(code)
        weeks: List[Dict[str, Any]] = []
        for i, detail in enumerate(weeks_detail):
            wk = i + 1
            words = buckets[i]
            wd = list(words)
            daily = [wd[j * 5:(j + 1) * 5] for j in range(5)]
            passage = copy.deepcopy(live_passages[i]) if i < len(live_passages) else None
            phonics = copy.deepcopy(PHONICS_SUPPORT[(wk - 1) % len(PHONICS_SUPPORT)])
            lang = copy.deepcopy(LANGUAGE_FOCUS_V184[i % len(LANGUAGE_FOCUS_V184)])
            lang["stage_expectation"] = STAGE_EXPECTATION_V184[code]
            output = copy.deepcopy(detail.get("output_task") or {})
            output["prompt"] = ("从本周 25 个目标词中选 5–8 个，" + str(output.get("prompt") or "完成一次口头或书面输出。")
                                + "（" + STAGE_EXPECTATION_V184[code] + "）")
            weeks.append({
                "week": wk,
                "theme": detail.get("theme"),
                "phase": detail.get("phase"),
                "phase_focus": detail.get("phase_focus"),
                "checkpoint": bool(detail.get("checkpoint") or wk in (4, 8, 12)),
                "target_words": [c["w"] for c in words],
                "daily_words": [[c["w"] for c in day] for day in daily],
                "passage": passage,
                "phonics_focus": phonics,
                "language_focus": lang,
                "output_task": output,
                "can_do": list(base.get("can_do") or []),
            })
        out[code] = {
            "schema": COURSE_SCHEMA_V184,
            "version": __version__,
            "stage": code,
            "name_zh": base["name_zh"],
            "grade_bands": list(bands),
            "daily_minutes": int(base.get("daily_minutes") or 15),
            "weeks_count": WEEKS_V184,
            "week_words": WEEK_WORDS_V184,
            "word_count": len(cards),
            "cards": cards,
            "weeks": weeks,
            "stats": _course_stats(cards, weeks),
            "boundary": _boundary_v184(),
            "synthetic": True,
            "human_review": False,
            "real_student_data": False,
            "not_official_curriculum": True,
        }
    return out


def _course_stats(cards: Sequence[Mapping[str, Any]], weeks: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    return {
        "words": len(cards),
        "bands": sorted({str(c.get("band")) for c in cards}),
        "with_senses": sum(1 for c in cards if c.get("senses")),
        "with_phrases": sum(1 for c in cards if c.get("phrases")),
        "with_usage": sum(1 for c in cards if c.get("usage")),
        "with_depth": sum(1 for c in cards if c.get("has_depth")),
        "weeks": len(weeks),
        "weeks_with_passage": sum(1 for w in weeks if w.get("passage")),
        "weeks_with_phonics": sum(1 for w in weeks if w.get("phonics_focus")),
        "weeks_with_language_focus": sum(1 for w in weeks if w.get("language_focus")),
        "weeks_with_output_task": sum(1 for w in weeks if w.get("output_task")),
        "target_words_total": sum(len(w.get("target_words") or []) for w in weeks),
    }


def build_stage_course_pack_v184(stage: str = "primary_high") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V184:
        stage = "primary_high"
    return copy.deepcopy(build_course_packs_v184()[stage])


def _boundary_v184() -> str:
    return ("本页为项目原创学段课程工具（synthetic=true / human_review=false）：六个学段各 300 词来自本项目 15,753 词"
            "主词库，按学段带、自有词频与内容深度优先选取；定级与练习仅作学习建议，不是标准化测评、不排名、"
            "不预测考试成绩；真实学生数据 0、真人教师评分 0；不随包分发音频，朗读仅调用设备本地语音；"
            "学段课程与能力目标是项目原创设计，不是官方课标或教材目录；不宣称提分。")


# ---------------------------------------------------------------------------
# 诊断定级：42 题（G1–G7 每学段 6 题），依据学段课程包生成
# ---------------------------------------------------------------------------

def _distractors(cards: Sequence[Mapping[str, Any]], target: Mapping[str, Any], field: str, n: int = 3) -> List[str]:
    vals: List[str] = []
    for c in cards:
        v = str(c.get(field) or "").strip()
        tv = str(target.get(field) or "").strip()
        if v and v != tv and v not in vals:
            vals.append(v)
        if len(vals) >= n:
            break
    return vals


@lru_cache(maxsize=1)
def _build_placement_cached_v184() -> Dict[str, Any]:
    packs = build_course_packs_v184()
    rng = random.Random(184)
    items: List[Dict[str, Any]] = []
    types = ("meaning_to_word", "word_to_meaning", "sentence_gap")
    idx = 0
    for band in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
        # 每个学段带取该带所在课程包中对应带的词；junior 同含 G5/G6，均分
        pool: List[Dict[str, Any]] = []
        for code in STAGE_ORDER_V184:
            if band in STAGE_BANDS_V184[code]:
                pool = [c for c in packs[code]["cards"] if c.get("band") == band]
                if len(pool) < PLACEMENT_ITEMS_PER_BAND_V184:
                    pool = list(packs[code]["cards"])
                break
        # 均匀取 6 个，稳定且覆盖高频到较低频
        step = max(1, len(pool) // PLACEMENT_ITEMS_PER_BAND_V184)
        chosen = [pool[min(len(pool) - 1, i * step)] for i in range(PLACEMENT_ITEMS_PER_BAND_V184)]
        for j, card in enumerate(chosen):
            idx += 1
            typ = types[j % len(types)]
            w = str(card["w"])
            zh = str(card["zh"])
            ex = str(card["ex"])
            ex_zh = str(card["ex_zh"])
            if typ == "meaning_to_word":
                opts = [w] + _distractors(pool, card, "w")
                prompt = f"“{zh}” 对应哪个英文词？"
                ans_text = w
            elif typ == "word_to_meaning":
                opts = [zh] + _distractors(pool, card, "zh")
                prompt = f"“{w}” 最接近哪个中文意思？"
                ans_text = zh
            else:
                # 用目标词所在例句挖空；确保挖空后仍可读
                blanked = _blank_word(ex, w)
                opts = [w] + _distractors(pool, card, "w")
                prompt = f"选择最合适的词填入句子：{blanked}"
                ans_text = w
            rng.shuffle(opts)
            items.append({
                "id": f"P{idx:02d}", "band": band, "type": typ, "word": w,
                "meaning_zh": zh, "example": ex, "example_zh": ex_zh,
                "prompt": prompt, "speak_text": ex if typ == "sentence_gap" else w,
                "options": opts, "answer": opts.index(ans_text), "answer_text": ans_text,
            })
        assert len(pool) > 4
    return {
        "schema": PLACEMENT_SCHEMA_V184, "version": __version__, "item_count": len(items),
        "bands": ["G1", "G2", "G3", "G4", "G5", "G6", "G7"],
        "types": list(types), "scoring_thresholds": dict(PLACEMENT_THRESHOLDS_V184),
        "items": items, "not_standardized_assessment": True,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": ("42 题分学段诊断仅用于给出课程起点建议，不是标准化测评、不分班、不排名、不预测成绩；"
                     "结果只决定从哪个学段课程包开始，允许学生和教师随时调整。"),
    }


def _blank_word(sentence: str, word: str) -> str:
    import re
    pattern = re.compile(r"\b" + re.escape(word) + r"(?:s|es|ed|ing)?\b", re.I)
    out, n = pattern.subn("______", sentence, count=1)
    return out if n else sentence.replace(word, "______", 1)


def build_placement_test_v184() -> Dict[str, Any]:
    return copy.deepcopy(_build_placement_cached_v184())


def score_placement_v184(answers: Any) -> Dict[str, Any]:
    test = _build_placement_cached_v184()
    items = test["items"]
    chosen_map: Dict[str, int] = {}
    correct_flags: Dict[str, bool] = {}
    if isinstance(answers, Mapping):
        for k, v in answers.items():
            try:
                chosen_map[str(k)] = int(v)
            except (TypeError, ValueError):
                pass
    elif isinstance(answers, (list, tuple)):
        for a in answers:
            if not isinstance(a, Mapping):
                continue
            qid = str(a.get("id") or a.get("qid") or "")
            if not qid:
                continue
            if "chosen" in a:
                try:
                    chosen_map[qid] = int(a.get("chosen"))
                except (TypeError, ValueError):
                    pass
            elif "correct" in a:
                correct_flags[qid] = bool(a.get("correct"))
            elif "chosen_index" in a:
                try:
                    chosen_map[qid] = int(a.get("chosen_index"))
                except (TypeError, ValueError):
                    pass
    total = len(items)
    correct = 0
    band_rows: Dict[str, Dict[str, int]] = {b: {"total": 0, "correct": 0} for b in test["bands"]}
    for it in items:
        qid = it["id"]
        ok = correct_flags.get(qid, chosen_map.get(qid) == it["answer"])
        band_rows[it["band"]]["total"] += 1
        if ok:
            correct += 1
            band_rows[it["band"]]["correct"] += 1
    pct = round(correct / total * 100, 1) if total else 0.0
    stage = "primary_low"
    for code, th in PLACEMENT_THRESHOLDS_V184.items():
        if correct >= th:
            stage = code
            break
    base = stage_path(stage)
    # 置信提示：只做透明说明，不伪装成统计置信区间
    if correct in (PLACEMENT_THRESHOLDS_V184.get("primary_mid", 12), PLACEMENT_THRESHOLDS_V184.get("primary_high", 18),
                   PLACEMENT_THRESHOLDS_V184.get("bridge", 24), PLACEMENT_THRESHOLDS_V184.get("junior", 30),
                   PLACEMENT_THRESHOLDS_V184.get("senior", 36)):
        conf = "刚过当前阈值，建议从当前学段起步并在一周后复测一次。"
    elif correct <= 3:
        conf = "接近起点，建议从 primary_low 开始；如已有基础可直接选更高学段。"
    else:
        conf = "结果仅反映本次 42 题表现，建议结合最近一次课堂表现或教师建议确认。"
    return {
        "schema": PLACEMENT_RESULT_SCHEMA_V184, "version": __version__, "total": total, "correct": correct,
        "pct": pct, "band_breakdown": band_rows, "recommended_stage": stage,
        "recommended_stage_name": base["name_zh"], "recommended_grade_bands": list(base["grade_bands"]),
        "confidence_hint": conf,
        "next_step": f"从 {base['name_zh']} 学段课程包第 1 周开始；先完成本周 25 词的听音与拼写，再逐步进入阅读与输出。",
        "not_standardized_assessment": True, "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": ("本结果仅作学习起点建议，不是标准化测评、不排名、不预测考试成绩；不代表真实语言能力证书。"),
    }


# ---------------------------------------------------------------------------
# 学习状态、每日计划、家长摘要、教师班级报告
# ---------------------------------------------------------------------------

def new_learning_state_v184(stage: str = "primary_high", week: int = 1) -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V184:
        stage = "primary_high"
    try:
        wk = max(1, min(WEEKS_V184, int(week)))
    except (TypeError, ValueError):
        wk = 1
    return {
        "schema": LEARNER_SCHEMA_V184,
        "stage": stage,
        "week": wk,
        "placement": {"done": False, "correct": 0, "total": 0, "pct": 0.0, "stage": "", "date": ""},
        "cards": {},
        "history": [],
        "writing": {"checks_done": 0, "draft": ""},
        "updated": "",
    }


def _ensure_state_v184(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = copy.deepcopy(dict(state or new_learning_state_v184()))
    st.setdefault("schema", LEARNER_SCHEMA_V184)
    st.setdefault("stage", "primary_high")
    if st["stage"] not in STAGE_ORDER_V184:
        st["stage"] = "primary_high"
    try:
        st["week"] = max(1, min(WEEKS_V184, int(st.get("week", 1))))
    except (TypeError, ValueError):
        st["week"] = 1
    st.setdefault("placement", {"done": False, "correct": 0, "total": 0, "pct": 0.0, "stage": "", "date": ""})
    st.setdefault("cards", {})
    st.setdefault("history", [])
    st.setdefault("writing", {"checks_done": 0, "draft": ""})
    st.setdefault("updated", "")
    return st


def record_practice_v184(state: Optional[Mapping[str, Any]], word: str, correct: bool, mode: str = "dictation",
                         date: Optional[str] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import record_practice as _rp183
    st = _ensure_state_v184(state)
    nxt = _rp183(st, word, correct, mode, date)
    nxt["schema"] = LEARNER_SCHEMA_V184
    nxt["week"] = st["week"]
    return _ensure_state_v184(nxt)


def due_cards_v184(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> List[str]:
    from .learning_loop_v183 import due_cards as _due183
    return _due183(_ensure_state_v184(state), _today(date))


def summarize_learning_state_v184(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                                  pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import summarize_learning_state as _sum183
    st = _ensure_state_v184(state)
    course = dict(pack or build_stage_course_pack_v184(st["stage"]))
    s = _sum183(st, _today(date))
    s["schema"] = "cijie-learner-summary-v184-1.0"
    s["version"] = __version__
    s["week"] = st["week"]
    s["week_theme"] = course["weeks"][st["week"] - 1]["theme"]
    s["course_words"] = course["word_count"]
    s["course_band"] = list(course["grade_bands"])
    return s


def _week_for_plan_v184(st: Mapping[str, Any], course: Mapping[str, Any]) -> Tuple[int, Dict[str, Any]]:
    cards = st.get("cards") or {}
    start = int(st.get("week") or 1)
    for wk in range(start, WEEKS_V184 + 1):
        week = course["weeks"][wk - 1]
        if any(w not in cards for w in week["target_words"]):
            return wk, week
    # 全部学段词都已接触：回退当前周用于复习计划
    return start, course["weeks"][start - 1]


def build_daily_plan_v184(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                          pack: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v184(state)
    course = dict(pack or build_stage_course_pack_v184(st["stage"]))
    day = _today(date)
    wk, week = _week_for_plan_v184(st, course)
    cards = st.get("cards") or {}
    due = due_cards_v184(st, day)[:10]
    weak = [w["word"] for w in summarize_learning_state_v184(st, day, course)["weak_words"]]
    weak = [w for w in weak if w not in due][:5]
    week_words = list(week["target_words"])
    unseen = [w for w in week_words if w not in cards and w not in due][: (4 if st["stage"] in ("primary_low", "primary_mid") else 5)]
    warm = week_words[:2]
    tasks = [
        {"order": 1, "type": "review_due", "label": "复习到期词（先回忆再看答案）", "words": due, "count": len(due)},
        {"order": 2, "type": "weak_words", "label": "错词回炉（隔天再测）", "words": weak, "count": len(weak)},
        {"order": 3, "type": "warmup", "label": "本周主题听音/拼读热身", "words": warm, "count": len(warm)},
        {"order": 4, "type": "new_words", "label": f"第 {wk} 周「{week['theme']}」目标词（听—读—拼）", "words": unseen, "count": len(unseen)},
        {"order": 5, "type": "dictation", "label": "拼写/听写（本周新词 + 到期词）", "words": (unseen + due)[:6], "count": len((unseen + due)[:6])},
        {"order": 6, "type": "reading", "label": "本周分级阅读（先读后答题）", "passage_id": (week.get("passage") or {}).get("id"),
         "passage_title": (week.get("passage") or {}).get("title"), "count": 1 if week.get("passage") else 0},
        {"order": 7, "type": "language_focus", "label": "本周语言功能输出", "function_zh": (week.get("language_focus") or {}).get("function_zh"),
         "prompt": (week.get("language_focus") or {}).get("prompt"), "count": 1},
        {"order": 8, "type": "output", "label": "本周输出任务", "task": copy.deepcopy(week.get("output_task") or {}), "count": 1},
    ]
    return {
        "schema": DAILY_PLAN_SCHEMA_V184, "version": __version__, "date": day, "stage": st["stage"],
        "stage_name": course["name_zh"], "grade_bands": list(course["grade_bands"]),
        "week": wk, "week_theme": week["theme"], "daily_minutes": course["daily_minutes"],
        "week_word_count": len(week_words), "course_word_count": course["word_count"],
        "review_due_count": len(due), "new_word_count": len(unseen),
        "tasks": tasks,
        "passage": copy.deepcopy(week.get("passage")),
        "phonics_focus": copy.deepcopy(week.get("phonics_focus")),
        "language_focus": copy.deepcopy(week.get("language_focus")),
        "output_task": copy.deepcopy(week.get("output_task")),
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS_V184), "wrong_next_day": True,
                          "max_new_per_day": 4 if st["stage"] in ("primary_low", "primary_mid") else 5,
                          "mastery_levels": ["未接触", "见过", "能辨认", "能拼写", "已掌握"]},
        "next_step": summarize_learning_state_v184(st, day, course)["next_step"],
        "synthetic": True, "human_review": False, "real_student_data": False, "boundary": _boundary_v184(),
    }


def build_parent_summary_v184(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import build_parent_summary as _parent183
    st = _ensure_state_v184(state)
    p = _parent183(st, _today(date))
    p["schema"] = PARENT_SUMMARY_SCHEMA_V184
    p["version"] = __version__
    p["week"] = st["week"]
    p["stage_course_words"] = STAGE_WORDS_V184
    return p


def build_teacher_class_report_v184(students: Any, date: Optional[str] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import build_teacher_class_report as _teacher183
    rows = []
    for item in list(students or []):
        if isinstance(item, Mapping) and "state" in item:
            st = _ensure_state_v184(item.get("state"))
            rows.append({"student_id": str(item.get("student_id") or ""), "state": st})
        elif isinstance(item, Mapping):
            rows.append(_ensure_state_v184(item))
        # 非 mapping 忽略
    r = _teacher183(rows, _today(date))
    r["schema"] = TEACHER_CLASS_SCHEMA_V184
    r["version"] = __version__
    r["course_version"] = "v1.84"
    r["stage_course_words"] = STAGE_WORDS_V184
    return r


def render_teacher_class_report_markdown_v184(report: Mapping[str, Any]) -> str:
    from .learning_loop_v183 import render_teacher_class_report_markdown as _md183
    return _md183(report).replace("v1.83", "v1.84")


# ---------------------------------------------------------------------------
# 音频权属清单 / 语义预审 / 课程总包
# ---------------------------------------------------------------------------

def build_audio_manifest_v184(packs: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    packs = packs or build_course_packs_v184()
    items: List[Dict[str, Any]] = []
    n = 0
    for code in STAGE_ORDER_V184:
        for card in packs[code]["cards"]:
            n += 1
            w = str(card["w"])
            items.append({
                "asset_id": f"W{n:04d}", "stage": code, "kind": "word", "text": w,
                "meaning_zh": card.get("zh", ""), "grade_band": card.get("band", ""),
                "planned_filename": f"audio/word/{w}.mp3",
                "status": "pending_own_recording_or_buyout_license", "bundled": False,
                "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
            })
    n = 0
    for code in STAGE_ORDER_V184:
        for card in packs[code]["cards"]:
            n += 1
            w = str(card["w"])
            items.append({
                "asset_id": f"S{n:04d}", "stage": code, "kind": "sentence", "text": str(card.get("ex") or ""),
                "meaning_zh": str(card.get("ex_zh") or ""), "grade_band": card.get("band", ""),
                "planned_filename": f"audio/sentence/{w}.mp3",
                "status": "pending_own_recording_or_buyout_license", "bundled": False,
                "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
            })
    word_rows = sum(1 for x in items if x["kind"] == "word")
    sent_rows = sum(1 for x in items if x["kind"] == "sentence")
    return {
        "schema": AUDIO_MANIFEST_SCHEMA_V184, "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "bundled_audio_files": 0, "items": items,
        "stages": list(STAGE_ORDER_V184),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


def precheck_course_semantics_v184(packs: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    from .learning_loop_v183 import precheck_pack_semantic as _pre183
    packs = packs or build_course_packs_v184()
    cards = []
    for code in STAGE_ORDER_V184:
        for c in packs[code]["cards"]:
            cards.append({"w": c["w"], "ex": c["ex"], "ex_zh": c["ex_zh"], "stage": code})
    sem = _pre183({"cards": cards})
    sem["schema"] = SEMANTIC_PRECHECK_SCHEMA_V184
    sem["version"] = __version__
    sem["stages"] = list(STAGE_ORDER_V184)
    sem["cards"] = len(cards)
    return sem


def _capability_map_v184() -> List[Dict[str, Any]]:
    from .learning_loop_v183 import STAGE_CAPABILITY_MAP
    return copy.deepcopy(STAGE_CAPABILITY_MAP)


def _semantic_rubric_v184() -> List[Dict[str, Any]]:
    from .learning_loop_v183 import SEMANTIC_RUBRIC
    return copy.deepcopy(SEMANTIC_RUBRIC)


def build_learning_pack_v184() -> Dict[str, Any]:
    packs = build_course_packs_v184()
    placement = build_placement_test_v184()
    audio = build_audio_manifest_v184(packs)
    # 压缩前先复制六学段课程包，保证 API 返回可序列化数据
    return {
        "schema": PACK_SCHEMA_V184, "app_schema": APP_SCHEMA_V184, "version": __version__,
        "kind": "learning_engine_v184", "synthetic": True, "human_review": False, "real_student_data": False,
        "calibrated": False, "not_official_curriculum": True,
        "stage_paths": copy.deepcopy(stage_paths()),
        "stage_course_packs": copy.deepcopy(packs),
        "placement": placement,
        "entry_routes": [
            {"code": "zero_start", "name_zh": "零起点入口", "entry_stage": "primary_low",
             "grade_note": "适用于尚未系统学过英语或基础薄弱的学习者（不按年龄硬性限制）。",
             "diagnostic_focus": ["听音辨词", "字母音", "基础词汇认读"],
             "bridge_plan": "从 primary_low 第 1 周开始，按 12 周主题课程学习 300 词并完成阅读与输出。"},
            {"code": "primary_grade3", "name_zh": "小学中段入口", "entry_stage": "primary_mid",
             "grade_note": "适用于已接触少量英语、需要补齐高频词与拼读的学习者。",
             "diagnostic_focus": ["高频词认读", "听写", "短句理解"],
             "bridge_plan": "先做 42 题定级；从 primary_mid 课程包开始，必要时回补 primary_low 主题。"},
            {"code": "junior_grade7", "name_zh": "初中起点入口", "entry_stage": "bridge",
             "grade_note": "适用于小学毕业或初中起始，需要从 G4 衔接进入 G5/G6 的学习者。",
             "diagnostic_focus": ["句子理解", "词义辨析", "拼写与语法线索"],
             "bridge_plan": "先走 bridge 12 周课程，再进入 junior 学段课程包。"},
            {"code": "senior_start", "name_zh": "高中起点入口", "entry_stage": "senior",
             "grade_note": "适用于高中阶段，需要学术词汇、阅读与观点表达的学习者。",
             "diagnostic_focus": ["学术词义", "语篇理解", "观点表达"],
             "bridge_plan": "直接进入 senior 12 周课程：每周 25 词 + 1 篇阅读 + 1 个语言功能 + 1 次输出。"},
        ],
        "capability_map": _capability_map_v184(),
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS_V184), "wrong_next_day": True,
                          "max_new_per_day": 5, "mastery_levels": ["未接触", "见过", "能辨认", "能拼写", "已掌握"]},
        "listening_policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                             "note": "单词与例句朗读只调用设备本地语音，无音频文件随包。"},
        "writing_progression": copy.deepcopy(WRITING_PROGRESSION),
        "phonics_support": copy.deepcopy(PHONICS_SUPPORT),
        "semantic_rubric": _semantic_rubric_v184(),
        "audio_manifest_summary": {"rows": audio["rows"], "word_rows": audio["word_rows"],
                                   "sentence_rows": audio["sentence_rows"], "bundled_audio_files": 0},
        "course_summary": {
            "stage_count": len(packs),
            "words_per_stage": STAGE_WORDS_V184,
            "total_course_words": sum(p["word_count"] for p in packs.values()),
            "weeks_per_stage": WEEKS_V184,
            "words_per_week": WEEK_WORDS_V184,
            "placement_items": placement["item_count"],
            "total_reading_weeks": sum(len(p["weeks"]) for p in packs.values()),
        },
        "boundary": _boundary_v184(),
    }