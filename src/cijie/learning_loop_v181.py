# -*- coding: utf-8 -*-
"""v1.81 旗舰课程引擎：周输出任务、家长/教师/结营报告、学习档案备份与多档案状态。

设计边界：
- 所有报告只基于本机匿名学习记录做汇总，不是标准化测评、成绩单或教师诊断；
- 所有内容仍为项目原创或 AI 辅助原创（synthetic=true / human_review=false），报告不冒充真人评价；
- 不包含任何真实学生数据，也不宣称学习效果或提分。
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from . import __version__
from .learning_loop_v179 import CAMP_DAYS, CAMP_WEEKS, MASTERY_LABELS
from .learning_loop_v180 import (
    APP_STATE_SCHEMA as APP_STATE_SCHEMA_V180,
    ERROR_TYPE_LABELS,
    build_launch_pack_v180,
    pack_stats_v180,
    spelling_error_stats,
)

APP_STATE_SCHEMA = "cijie-learning-app-state-1.3"
LEGACY_APP_SCHEMAS = [
    APP_STATE_SCHEMA_V180,
    "cijie-learning-app-state-1.1",
    "cijie-learning-app-state-1.0",
]
BACKUP_SCHEMA = "cijie-learning-app-backup-1.0"
REPORT_SCHEMA = "cijie-learning-report-1.0"
COURSE_KIT_SCHEMA = "cijie-course-kit-1.0"
PARENT_REPORT_SCHEMA = "cijie-parent-report-1.0"
TEACHER_REPORT_SCHEMA = "cijie-teacher-report-1.0"
GRADUATION_REPORT_SCHEMA = "cijie-graduation-report-1.0"

MASTERY_KEYS = {4: "mastered", 3: "can_spell", 2: "recognize", 1: "seen", 0: "untouched"}
BAND_LABELS = {
    "G1": "G1 小学入门",
    "G2": "G2 小学中段",
    "G3": "G3 小学高段",
    "G4": "G4 初中衔接",
    "G5": "G5 初中中段",
    "G6": "G6 初中高段",
    "G7": "G7 高中进阶",
}

# 300 词卡片中存在 24 组“同一短语同时挂在两个目标词下”的情况；v1.81 为其中一个词卡改写独立例句/译文，
# 既保留同一短语的复现，又避免不同词卡出现完全相同的英文例句或中文译文。全部为项目原创。
PHRASE_CONTEXT_OVERRIDES: Dict[tuple, tuple] = {
    ("young", "a handsome young man"): (
        "A handsome young man played the piano at the school show.",
        "一位英俊的年轻人在学校演出上弹了钢琴。"),
    ("tree", "a tree house"): (
        "The tree house has a rope ladder and two small windows.",
        "这座树屋有一架绳梯和两扇小窗。"),
    ("open", "in the open air"): (
        "We had our science lesson in the open air by the lake.",
        "我们在湖边的露天场地上了科学课。"),
    ("go", "go to bed"): (
        "I usually go to bed at nine on school nights.",
        "上学日的晚上，我通常九点上床睡觉。"),
    ("read", "read a book"): (
        "My father likes to read a book on the train.",
        "我爸爸喜欢在火车上读书。"),
    ("small", "a small town"): (
        "My aunt runs a bakery in a small town.",
        "我姑姑在一个小镇上经营一家面包店。"),
    ("half", "half an hour"): (
        "We practiced the song for half an hour after lunch.",
        "午饭后我们练了半小时这首歌。"),
    ("tree", "a family tree"): (
        "Our teacher asked us to draw a family tree for homework.",
        "老师让我们回家画一张家谱。"),
    ("next", "the woman next door"): (
        "The woman next door teaches art at our school.",
        "隔壁的那位女士在我们学校教美术。"),
    ("fast", "fast food"): (
        "My cousin rarely eats fast food because he cooks at home.",
        "我表哥很少吃快餐，因为他常在家做饭。"),
    ("real", "a real friend"): (
        "A real friend shares your worries and your joy.",
        "真正的朋友会分担你的烦恼，也会分享你的快乐。"),
    ("kind", "a kind uncle"): (
        "My kind uncle always brings us fruit from his garden.",
        "好心的叔叔总是从自己的园子里给我们带水果来。"),
    ("deal", "a great deal"): (
        "The trip taught me a great deal about teamwork.",
        "这次旅行让我学到了很多关于团队合作的道理。"),
    ("feel", "feel like"): (
        "I feel like eating noodles after the long walk.",
        "走了很远的路以后，我想吃面条。"),
    ("big", "big sister"): (
        "My big sister taught me how to ride a bike.",
        "我姐姐教我骑自行车。"),
    ("big", "big brother"): (
        "Her big brother plays basketball with us on Saturdays.",
        "她哥哥每周六都和我们一起打篮球。"),
    ("make", "make sure"): (
        "Please make sure the windows are closed before you leave.",
        "离开前请确认窗户都关好了。"),
    ("black", "black and white"): (
        "The cat has black and white fur and green eyes.",
        "这只猫长着黑白相间的毛和绿色的眼睛。"),
    ("care", "take care of"): (
        "My neighbor helps take care of the flowers in our garden.",
        "邻居帮我们照料花园里的花。"),
    ("study", "study hard"): (
        "We should study hard and ask questions bravely.",
        "我们应该努力学习，勇敢提问。"),
    ("change", "small change"): (
        "He saves small change in a glass jar.",
        "他把零钱攒在一个玻璃罐里。"),
    ("stay", "stay up late"): (
        "Please do not stay up late watching videos.",
        "请不要熬夜看视频。"),
    ("fact", "as a matter of fact"): (
        "As a matter of fact, the museum is free on Mondays.",
        "事实上，这家博物馆周一免费开放。"),
}
# 300 词中 sort（core）与 kind（sense）的“哪一类”问句重复；为 kind 的义项换用独立例句。
KIND_SENSE_OVERRIDE = (
    "What kind of story do you like to read?",
    "你喜欢读哪种故事？",
)


def _apply_v181_context_overrides(pack: Dict[str, Any]) -> None:
    """在 v1.81 学习包上落实独立语境与译文，保持原有短语挂载结构不变。"""
    for card in pack.get("cards", []):
        w = str(card.get("w", "")).lower()
        for ph in card.get("phrases", []):
            key = (w, str(ph.get("p", "")).strip().lower())
            if key in PHRASE_CONTEXT_OVERRIDES:
                ph["ex"], ph["ex_zh"] = PHRASE_CONTEXT_OVERRIDES[key]
        if w == "kind":
            for sn in card.get("senses", []):
                if str(sn.get("ex", "")).strip().lower() == "what kind of music do you like?":
                    sn["ex"], sn["ex_zh"] = KIND_SENSE_OVERRIDE


# 6 周周输出任务：每周一个可家庭完成、可教师查看的产出任务（全部项目原创）。
WEEK_OUTPUT_TASKS: List[Dict[str, Any]] = [
    {
        "week": 1, "theme": "起步与日常", "title": "我的一天 · 五句卡",
        "output_type": "短句写作 + 口头朗读", "min_words_used": 5, "estimated_minutes": 15,
        "prompt": "从本周学过的词里选 5 个，写 5 句介绍你的一天；每句至少 4 个英文单词。",
        "sentence_starters": [
            "I get up at ...", "After breakfast, I ...", "At school, I ...",
            "In the evening, I ...", "I feel ... because ...",
        ],
        "checklist": ["5 个目标词用对意思", "每句有主语和动词", "任选 3 句大声读给家人听", "把最不确定的 1 句圈出来回查词卡"],
        "parent_prompt": "请孩子读 3 句给你听，只问“这句是什么意思”，不纠结发音细节。",
        "teacher_note": "重点看目标词词义是否匹配、句子是否有基本主谓结构。",
    },
    {
        "week": 2, "theme": "家人与朋友", "title": "人物卡 · 介绍一位家人或朋友",
        "output_type": "人物描写 + 口头介绍", "min_words_used": 5, "estimated_minutes": 20,
        "prompt": "选一位家人或朋友，写 4–5 句介绍他/她：外貌、性格、常做的事，至少用 5 个本周词。",
        "sentence_starters": [
            "This is my ...", "He / She is ...", "He / She often ...",
            "We ... together.", "I feel ... when we are together.",
        ],
        "checklist": ["至少 5 个本周词", "第三人称单数动词有 -s（如 likes / plays）", "外貌与性格各至少 1 句", "朗读一遍并录音自听（可选）"],
        "parent_prompt": "让孩子指着照片或家人说 3 句英文，你只需回应“我听到了”，不用逐句翻译。",
        "teacher_note": "适合观察第三人称单数、形容词位置和家庭成员词汇是否真正会用。",
    },
    {
        "week": 3, "theme": "校园与学习", "title": "学习小贴士 · 三张卡片",
        "output_type": "说明性短句 + 阅读任务", "min_words_used": 5, "estimated_minutes": 20,
        "prompt": "写 3 条校园学习小贴士，每条 1 句，至少用 5 个本周词；再完成 1 篇分级阅读的理解题。",
        "sentence_starters": [
            "First, you should ...", "It is a good idea to ...", "Remember to ...",
        ],
        "checklist": ["3 条小贴士各 1 句", "至少 5 个本周词", "完成 1 篇分级阅读的 2 道理解题", "把其中 1 条改成否定句或疑问句"],
        "parent_prompt": "请孩子把 3 条小贴士读给你听，并选 1 条说说为什么重要。",
        "teacher_note": "重点看 should / remember to 等建议表达与学习类词汇是否自然。",
    },
    {
        "week": 4, "theme": "城市与出行", "title": "周末路线图 · 4–5 句说明",
        "output_type": "路线说明 + 短语运用", "min_words_used": 4, "estimated_minutes": 20,
        "prompt": "设计一条周末出行路线，用 4–5 句说明去哪、怎么去、和谁去、做什么；至少用 4 个本周词和 2 个短语。",
        "sentence_starters": [
            "On Saturday morning, we ...", "We go there by ...", "First, we ... Then we ...",
            "After that, we ...", "We come back at ...",
        ],
        "checklist": ["4–5 句", "至少 4 个本周词", "至少 2 个本周短语", "用 first / then / after that 至少 1 个顺序词"],
        "parent_prompt": "让孩子当一次“小导游”，用英文给你讲一遍路线，听不懂时可以看路线图猜。",
        "teacher_note": "重点看出行短语搭配、顺序词和地点表达，不要求复杂从句。",
    },
    {
        "week": 5, "theme": "自然与观察", "title": "三分钟观察记录 · 五句",
        "output_type": "观察描写 + 口头分享", "min_words_used": 5, "estimated_minutes": 20,
        "prompt": "观察窗外、阳台或公园 3 分钟，用 5 个本周词写 5 句观察记录：看到什么、听到什么、感觉如何。",
        "sentence_starters": [
            "I can see ...", "It looks ...", "I can hear ...",
            "The air feels ...", "I think ...",
        ],
        "checklist": ["至少 5 个本周词", "至少 1 句写看到的、1 句写听到的、1 句写感受", "用 1 个形容词描述天气或场景", "读给家人听并补充 1 句新发现"],
        "parent_prompt": "陪孩子看 3 分钟窗外，让孩子用英文说 3 句，你帮他记下不会的词。",
        "teacher_note": "重点看感官动词、形容词与一般现在时的真实使用。",
    },
    {
        "week": 6, "theme": "综合复习与展示", "title": "1 分钟展示 / 一页小报",
        "output_type": "综合展示 + 自我复盘", "min_words_used": 8, "estimated_minutes": 30,
        "prompt": "从 6 周学过的词里选至少 8 个，做一页小报或 1 分钟口头展示；主题自选，最后写 2 句“我学会了什么 / 下一步想加强什么”。",
        "sentence_starters": [
            "My topic is ...", "I learned ...", "The most useful word for me is ... because ...",
            "Next, I want to ...",
        ],
        "checklist": ["至少 8 个本周之前学过的词", "有标题和至少 5 句英文", "完成 2 句自我复盘", "向家人或同学展示 1 分钟"],
        "parent_prompt": "做展示的听众，结束时说 2 个具体优点（如“你用对了 because”）和 1 个好奇的问题。",
        "teacher_note": "结营展示用于观察词汇提取与输出意愿，不作为考试分数或分级依据。",
    },
]

REPORT_BOUNDARY = (
    "本报告由本机匿名学习记录自动汇总，只用于安排下一步复习，不是标准化测评、成绩单、"
    "教师诊断或学习效果证明；内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），"
    "仍待真人教师复核。"
)


def _norm_state(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """把未知状态归一为安全结构（不修改调用方对象）。"""
    src = dict(state or {})
    cards = src.get("cards") if isinstance(src.get("cards"), Mapping) else {}
    history = src.get("history") if isinstance(src.get("history"), list) else []
    passed = src.get("passedDays") if isinstance(src.get("passedDays"), Mapping) else {}
    reading = src.get("reading") if isinstance(src.get("reading"), Mapping) else {}
    return {
        "schema": src.get("schema") or APP_STATE_SCHEMA,
        "version": src.get("version") or "",
        "created": src.get("created") or "",
        "diagnostic": src.get("diagnostic") if isinstance(src.get("diagnostic"), Mapping) else None,
        "startBand": src.get("startBand") if src.get("startBand") in BAND_LABELS else "G1",
        "cards": dict(cards),
        "passedDays": dict(passed),
        "history": list(history),
        "reading": dict(reading),
        "sessions": int(src.get("sessions") or 0),
        "dictation": src.get("dictation") if isinstance(src.get("dictation"), Mapping) else None,
    }


def _int(v: Any, default: int = 0) -> int:
    try:
        return int(v)
    except Exception:
        return default


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 1) if den else 0.0


def _completed_days(state: Mapping[str, Any]) -> int:
    passed = state.get("passedDays") or {}
    return sum(1 for k, v in passed.items() if v and str(k).isdigit() and 1 <= int(k) <= CAMP_DAYS)


def _day_of_entry(h: Mapping[str, Any]) -> Optional[int]:
    d = h.get("day")
    try:
        d = int(d)
    except Exception:
        return None
    return d if 1 <= d <= CAMP_DAYS else None


def mastery_of_card(rec: Optional[Mapping[str, Any]]) -> int:
    """与离线应用一致的 5 级掌握度映射（0=未接触）。"""
    if not rec:
        return 0
    if not _int(rec.get("attempts"), 0):
        return 0
    stage = max(0, min(4, _int(rec.get("stage"), 0)))
    return max(1, stage)


def _weak_words(state: Mapping[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
    wrong: Counter = Counter()
    for h in state["history"]:
        if isinstance(h, Mapping) and _int(h.get("correct"), 0) != 1 and h.get("word"):
            wrong[str(h["word"])] += 1
    rows = []
    for w, n in sorted(wrong.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]:
        rec = state["cards"].get(w) or {}
        rows.append({
            "word": w,
            "wrong_count": n,
            "mastery_level": mastery_of_card(rec),
            "mastery_label": MASTERY_LABELS.get(mastery_of_card(rec), ""),
        })
    return rows


def summarize_state(state: Optional[Mapping[str, Any]], *, weeks: int = CAMP_WEEKS) -> Dict[str, Any]:
    """汇总本机学习记录（与离线应用周报同口径）。"""
    s = _norm_state(state)
    hist = [h for h in s["history"] if isinstance(h, Mapping)]
    total = len(hist)
    correct = sum(1 for h in hist if _int(h.get("correct"), 0) == 1)
    out = [h for h in hist if h.get("type") == "production"]
    out_correct = sum(1 for h in out if _int(h.get("correct"), 0) == 1)
    spell = [h for h in hist if h.get("type") == "production" and h.get("kind") == "spell"]
    spell_correct = sum(1 for h in spell if _int(h.get("correct"), 0) == 1)
    translate = [h for h in hist if h.get("type") == "production" and h.get("kind") == "translate"]
    trans_correct = sum(1 for h in translate if _int(h.get("correct"), 0) == 1)
    dictation = [h for h in spell if h.get("mode") == "dictation"]
    recog = [h for h in hist if h.get("type") == "recognition"]
    recog_correct = sum(1 for h in recog if _int(h.get("correct"), 0) == 1)

    levels = {k: 0 for k in MASTERY_KEYS}
    touched = 0
    for rec in s["cards"].values():
        if isinstance(rec, Mapping) and _int(rec.get("attempts"), 0) > 0:
            touched += 1
            levels[mastery_of_card(rec)] += 1

    done_days = _completed_days(s)
    read_ids = [k for k, v in s["reading"].items() if isinstance(v, Mapping) and v.get("read")]
    es = spelling_error_stats(hist)
    dist = es.get("distribution", {})
    top_error = next(iter(dist), "")
    return {
        "total_answers": total,
        "correct_answers": correct,
        "accuracy_pct": _pct(correct, total),
        "output_total": len(out),
        "output_correct": out_correct,
        "output_accuracy_pct": _pct(out_correct, len(out)),
        "recognition_total": len(recog),
        "recognition_accuracy_pct": _pct(recog_correct, len(recog)),
        "spelling_total": len(spell),
        "spelling_correct": spell_correct,
        "spelling_accuracy_pct": _pct(spell_correct, len(spell)),
        "spelling_wrong": len(spell) - spell_correct,
        "spelling_error_distribution": dist,
        "top_error_type": top_error,
        "top_error_label": ERROR_TYPE_LABELS.get(top_error, ""),
        "translation_total": len(translate),
        "translation_correct": trans_correct,
        "translation_accuracy_pct": _pct(trans_correct, len(translate)),
        "dictation_total": len(dictation),
        "dictation_correct": sum(1 for h in dictation if _int(h.get("correct"), 0) == 1),
        "dictation_accuracy_pct": _pct(sum(1 for h in dictation if _int(h.get("correct"), 0) == 1), len(dictation)),
        "days_completed": done_days,
        "days_total": CAMP_DAYS,
        "completion_pct": _pct(done_days, CAMP_DAYS),
        "sessions": s["sessions"],
        "reading_read": len(read_ids),
        "touched": touched,
        "mastered": levels[4],
        "can_spell_plus": levels[3] + levels[4],
        "mastery_levels": levels,
        "weak_words": _weak_words(s, limit=10),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def current_week(state: Optional[Mapping[str, Any]], *, weeks: int = CAMP_WEEKS) -> int:
    done = _completed_days(_norm_state(state))
    if done <= 0:
        return 1
    if done >= weeks * 7:
        return weeks
    w = done // 7 + (0 if done % 7 == 0 else 1)
    return max(1, min(weeks, w))


def week_output_task(week: int) -> Dict[str, Any]:
    w = max(1, min(CAMP_WEEKS, _int(week, 1)))
    task = dict(WEEK_OUTPUT_TASKS[w - 1])
    task["schema"] = COURSE_KIT_SCHEMA
    task["synthetic"] = True
    task["human_review"] = False
    task["source"] = "cijie_original_ai_assisted_v1.81"
    return task


def weekly_output_tasks() -> List[Dict[str, Any]]:
    return [week_output_task(i) for i in range(1, CAMP_WEEKS + 1)]


def summarize_week(state: Optional[Mapping[str, Any]], week: int) -> Dict[str, Any]:
    """按周汇总：只统计 day 落在该周 7 天内的记录。"""
    s = _norm_state(state)
    w = max(1, min(CAMP_WEEKS, _int(week, 1)))
    lo, hi = (w - 1) * 7 + 1, w * 7
    hist = [h for h in s["history"] if isinstance(h, Mapping) and _day_of_entry(h) is not None and lo <= _day_of_entry(h) <= hi]
    correct = sum(1 for h in hist if _int(h.get("correct"), 0) == 1)
    days = [d for d in range(lo, hi + 1) if s["passedDays"].get(str(d)) or s["passedDays"].get(d)]
    task = week_output_task(w)
    return {
        "week": w,
        "day_range": [lo, hi],
        "theme": task["theme"],
        "days_completed": len(days),
        "days_in_week": 7,
        "answers": len(hist),
        "correct": correct,
        "accuracy_pct": _pct(correct, len(hist)),
        "output_task": task,
        "task_status": "completed" if len(days) >= 7 else ("in_progress" if days or hist else "not_started"),
    }


def _strengths(summary: Mapping[str, Any]) -> List[str]:
    out: List[str] = []
    if summary["days_completed"] >= 7:
        out.append(f"已坚持完成 {summary['days_completed']} 天计划，学习节奏稳定。")
    if summary["mastered"] >= 30:
        out.append(f"已有 {summary['mastered']} 个词达到“已掌握”，能拼写及以上共 {summary['can_spell_plus']} 个。")
    if summary["spelling_total"] >= 10 and summary["spelling_accuracy_pct"] >= 80:
        out.append(f"拼写输出正确率 {summary['spelling_accuracy_pct']}%，说明拼写规则掌握较好。")
    if summary["reading_read"] >= 2:
        out.append(f"已完成 {summary['reading_read']} 篇分级阅读。")
    if not out and summary["total_answers"] > 0:
        out.append(f"已经开始学习，累计完成 {summary['total_answers']} 次检索与输出。")
    return out[:3]


def _next_steps(summary: Mapping[str, Any]) -> List[str]:
    steps: List[str] = []
    if summary["total_answers"] == 0:
        return ["先完成 3 分钟定级测和 1 个学习日，再回来看报告。"]
    if summary["days_completed"] < CAMP_DAYS:
        steps.append(f"优先保持每天 10–15 分钟，当前完成 {summary['days_completed']}/{CAMP_DAYS} 天。")
    top = summary.get("top_error_type")
    if top == "missing_letter":
        steps.append("拼写常少字母：按音节分块读一遍，写完数一数字母个数。")
    elif top == "transposition":
        steps.append("相邻字母常写反：把易错字母对抄 3 遍，再遮住默写。")
    elif top == "vowel_confusion":
        steps.append("元音常混淆：先读出声，再按发音写元音字母，最后完整默写。")
    elif top in ("extra_letter", "letter_substitution", "multiple_errors"):
        steps.append("拼写细节出错较多：先朗读正确单词，再逐字母核对后重写 3 遍。")
    if summary["output_total"] < max(1, summary["spelling_total"] // 3) and summary["spelling_total"] > 0:
        steps.append("适当增加中译英输出，把“认识”练成“会用”。")
    if summary["reading_read"] < 2 and summary["days_completed"] >= 7:
        steps.append("本周安排 1 篇分级阅读，读完口头回答理解题。")
    if summary["weak_words"]:
        w = summary["weak_words"][:3]
        steps.append("优先复习错词：" + "、".join(x["word"] for x in w) + "。")
    if len(steps) < 2:
        steps.append("保持当前节奏，新词答对后尽量完成拼写输出。")
    return steps[:3]


def build_parent_report(state: Optional[Mapping[str, Any]], *, student_name: str = "同学") -> Dict[str, Any]:
    """给家长的一页纸摘要（只描述学习记录，不排名、不预测成绩）。"""
    s = _norm_state(state)
    summary = summarize_state(s)
    wk = current_week(s)
    return {
        "schema": PARENT_REPORT_SCHEMA,
        "student_name": str(student_name or "同学")[:24],
        "week": wk,
        "summary": summary,
        "strengths": _strengths(summary),
        "next_steps": _next_steps(summary),
        "week_output_task": week_output_task(wk),
        "reading_tip": "每天 10–15 分钟，先复习错词，再学新词；完成后请孩子用 1 句话说说今天学了什么。",
        "boundary": REPORT_BOUNDARY,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_standardized_assessment": True,
    }


def build_teacher_report(state: Optional[Mapping[str, Any]], *, student_name: str = "同学") -> Dict[str, Any]:
    """给教师的一页纸观察摘要（基于本机记录，不替代教师判断）。"""
    s = _norm_state(state)
    summary = summarize_state(s)
    wk = current_week(s)
    dist = summary["spelling_error_distribution"]
    err_rows = [
        {"error_type": k, "label": v.get("label", ""), "count": v.get("count", 0), "pct": v.get("pct", 0.0)}
        for k, v in dist.items()
    ]
    recommended = []
    if summary["touched"]:
        if summary["mastered"] + summary["can_spell_plus"] < summary["touched"] * 0.5:
            recommended.append("拼写巩固：优先安排错词重写与音节分块，不急于加新词。")
        if summary["output_total"] >= 5 and summary["output_accuracy_pct"] < 60:
            recommended.append("输出支持：先做口头造句，再落到书面拼写/中译英。")
        if summary["reading_read"] == 0 and summary["days_completed"] >= 7:
            recommended.append("阅读输入：安排 1 篇 G3/G4 分级短文，先读后答理解题。")
    if not recommended:
        recommended.append("按当前 6 周计划推进；重点观察错词是否在次日复习中纠正。")
    return {
        "schema": TEACHER_REPORT_SCHEMA,
        "student_name": str(student_name or "同学")[:24],
        "week": wk,
        "summary": summary,
        "error_distribution": err_rows,
        "weak_words": summary["weak_words"],
        "recommended_focus": recommended[:3],
        "week_output_task": week_output_task(wk),
        "boundary": REPORT_BOUNDARY,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_standardized_assessment": True,
    }


def build_graduation_report(state: Optional[Mapping[str, Any]], *, student_name: str = "同学") -> Dict[str, Any]:
    """6 周结营摘要：完成度、掌握度、错词与下一步建议。"""
    s = _norm_state(state)
    summary = summarize_state(s)
    completed = summary["days_completed"] >= CAMP_DAYS
    if completed:
        headline = "6 周计划已完成"
    elif summary["days_completed"] > 0:
        headline = f"已推进 {summary['days_completed']}/{CAMP_DAYS} 天，继续按节奏完成"
    else:
        headline = "尚未开始 6 周计划"
    next_plan = []
    if summary["weak_words"]:
        next_plan.append("把错词本里错误次数最多的 10 个词做一次遮住中文默写，直到连续两次全对。")
    if summary["mastered"] < 60:
        next_plan.append("进入下一轮前，优先复习“能辨认/能拼写”两档词，把拼写正确率稳定在 80% 左右。")
    next_plan.append("每周完成 1 次周输出任务（说或写 5 句），把词汇带进真实表达。")
    next_plan.append("如需继续，可从下一学段词包或分级阅读开始；不要用本报告与同学比较排名。")
    return {
        "schema": GRADUATION_REPORT_SCHEMA,
        "student_name": str(student_name or "同学")[:24],
        "headline": headline,
        "completed": completed,
        "summary": summary,
        "mastery_snapshot": {MASTERY_LABELS[k]: v for k, v in summary["mastery_levels"].items()},
        "next_plan": next_plan[:4],
        "boundary": REPORT_BOUNDARY,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_standardized_assessment": True,
    }


def build_learning_report(state: Optional[Mapping[str, Any]], *, student_name: str = "同学") -> Dict[str, Any]:
    """组合报告：家长一页纸 + 教师观察 + 6 周结营。"""
    s = _norm_state(state)
    return {
        "schema": REPORT_SCHEMA,
        "version": __version__,
        "student_name": str(student_name or "同学")[:24],
        "parent": build_parent_report(s, student_name=student_name),
        "teacher": build_teacher_report(s, student_name=student_name),
        "graduation": build_graduation_report(s, student_name=student_name),
        "week_output_tasks": weekly_output_tasks(),
        "boundary": REPORT_BOUNDARY,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def _summary_lines(summary: Mapping[str, Any]) -> List[str]:
    return [
        f"- 完成计划日：{summary['days_completed']}/{summary['days_total']}（{summary['completion_pct']}%）",
        f"- 累计作答：{summary['total_answers']} 次；总正确率 {summary['accuracy_pct']}%",
        f"- 输出练习：{summary['output_correct']}/{summary['output_total']}（{summary['output_accuracy_pct']}%）",
        f"- 拼写：{summary['spelling_correct']}/{summary['spelling_total']}（{summary['spelling_accuracy_pct']}%）；听写 {summary['dictation_correct']}/{summary['dictation_total']}",
        f"- 已接触 {summary['touched']} 词；能拼写及以上 {summary['can_spell_plus']} 词；已掌握 {summary['mastered']} 词",
        f"- 分级阅读：已读 {summary['reading_read']} 篇",
    ]


def render_parent_report_markdown(report: Mapping[str, Any]) -> str:
    s = report["summary"]
    t = report["week_output_task"]
    lines = [
        f"# {report['student_name']} 的家长一页纸 · 第 {report['week']} 周",
        "",
        "> " + REPORT_BOUNDARY,
        "",
        "## 这一周学得怎么样",
        *_summary_lines(s),
        "",
        "## 已经看到的进步",
        *[f"- {x}" for x in report["strengths"]],
        "",
        "## 接下来 3 件事",
        *[f"{i}. {x}" for i, x in enumerate(report["next_steps"], 1)],
        "",
        f"## 本周输出任务：{t['title']}",
        f"- 任务：{t['prompt']}",
        f"- 预计时间：约 {t['estimated_minutes']} 分钟；至少用 {t['min_words_used']} 个目标词。",
        f"- 家长怎么陪：{t['parent_prompt']}",
        "- 检查清单：" + "；".join(t["checklist"]),
        "",
        f"## 给家长的一句话",
        report["reading_tip"],
        "",
    ]
    return "\n".join(lines)


def render_teacher_report_markdown(report: Mapping[str, Any]) -> str:
    s = report["summary"]
    t = report["week_output_task"]
    lines = [
        f"# {report['student_name']} 的教师观察摘要 · 第 {report['week']} 周",
        "",
        "> " + REPORT_BOUNDARY,
        "",
        "## 客观记录",
        *_summary_lines(s),
        "",
        "## 拼写错因分布",
    ]
    if report["error_distribution"]:
        for e in report["error_distribution"]:
            lines.append(f"- {e['label'] or e['error_type']}：{e['count']} 次（{e['pct']}%）")
    else:
        lines.append("- 暂无拼写错误记录。")
    lines += ["", "## 薄弱词 Top 10"]
    if report["weak_words"]:
        for w in report["weak_words"]:
            lines.append(f"- {w['word']}：错误 {w['wrong_count']} 次，当前掌握度“{w['mastery_label']}”")
    else:
        lines.append("- 暂无错词记录。")
    lines += [
        "",
        "## 建议关注",
        *[f"- {x}" for x in report["recommended_focus"]],
        "",
        f"## 本周输出任务：{t['title']}",
        f"- {t['prompt']}",
        f"- 教师观察点：{t['teacher_note']}",
        "",
    ]
    return "\n".join(lines)


def render_graduation_report_markdown(report: Mapping[str, Any]) -> str:
    s = report["summary"]
    lines = [
        f"# {report['student_name']} 的 6 周结营报告",
        "",
        f"**{report['headline']}**",
        "",
        "> " + REPORT_BOUNDARY,
        "",
        "## 学习记录",
        *_summary_lines(s),
        "",
        "## 掌握度快照",
        *[f"- {k}：{v} 词" for k, v in report["mastery_snapshot"].items()],
        "",
        "## 下一步建议",
        *[f"{i}. {x}" for i, x in enumerate(report["next_plan"], 1)],
        "",
    ]
    return "\n".join(lines)


def render_learning_report_markdown(report: Mapping[str, Any]) -> str:
    """完整 Markdown：家长一页纸 + 教师观察 + 结营报告 + 6 周输出任务。"""
    parts = [
        render_parent_report_markdown(report["parent"]),
        "---",
        "",
        render_teacher_report_markdown(report["teacher"]),
        "---",
        "",
        render_graduation_report_markdown(report["graduation"]),
        "---",
        "",
        "# 附：6 周输出任务总表",
        "",
    ]
    for t in report["week_output_tasks"]:
        parts.append(f"## 第 {t['week']} 周 · {t['title']}（{t['theme']}）")
        parts.append(f"- 任务：{t['prompt']}")
        parts.append(f"- 清单：" + "；".join(t["checklist"]))
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def build_backup_envelope(profiles: Sequence[Mapping[str, Any]], active_id: str, *,
                          exported_at: Optional[str] = None) -> Dict[str, Any]:
    """生成多档案备份信封；每个档案必须含 id / name / state。"""
    rows = []
    seen = set()
    for p in profiles:
        if not isinstance(p, Mapping):
            continue
        pid = str(p.get("id") or "").strip()
        if not pid or pid in seen:
            continue
        seen.add(pid)
        rows.append({
            "id": pid,
            "name": str(p.get("name") or "学习档案")[:24],
            "created": str(p.get("created") or ""),
            "updated": str(p.get("updated") or ""),
            "state": _norm_state(p.get("state") if isinstance(p.get("state"), Mapping) else {}),
        })
    if not rows:
        raise ValueError("至少需要一个学习档案")
    active = active_id if any(r["id"] == active_id for r in rows) else rows[0]["id"]
    return {
        "schema": BACKUP_SCHEMA,
        "app_version": __version__,
        "exported_at": exported_at or datetime.now().isoformat(timespec="seconds"),
        "active_id": active,
        "profiles": rows,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def validate_backup_envelope(obj: Any) -> Optional[Dict[str, Any]]:
    """校验并归一化备份信封；非法返回 None。"""
    if not isinstance(obj, Mapping) or obj.get("schema") != BACKUP_SCHEMA:
        return None
    rows = obj.get("profiles")
    if not isinstance(rows, list) or not rows:
        return None
    out, seen = [], set()
    for p in rows:
        if not isinstance(p, Mapping):
            return None
        pid = str(p.get("id") or "").strip()
        if not pid or pid in seen:
            return None
        st = p.get("state")
        if not isinstance(st, Mapping):
            return None
        schema = st.get("schema")
        if schema not in [APP_STATE_SCHEMA] + LEGACY_APP_SCHEMAS:
            return None
        seen.add(pid)
        ns = _norm_state(st)
        ns["schema"] = APP_STATE_SCHEMA
        out.append({
            "id": pid,
            "name": str(p.get("name") or "学习档案")[:24],
            "created": str(p.get("created") or ""),
            "updated": str(p.get("updated") or ""),
            "state": ns,
        })
    active = obj.get("active_id")
    if active not in seen:
        active = out[0]["id"]
    return {"schema": BACKUP_SCHEMA, "active_id": active, "profiles": out}


def build_launch_pack_v181(*, limit: int = 300, seed: int = 178) -> Dict[str, Any]:
    """v1.81 学习包：在 v1.80 包上更新版本、状态 schema（1.3）、周输出任务与报告 schema。"""
    pack = build_launch_pack_v180(limit=limit, seed=seed)
    _apply_v181_context_overrides(pack)
    pack["version"] = __version__
    pack["app_schema"] = APP_STATE_SCHEMA
    pack["legacy_app_schemas"] = list(LEGACY_APP_SCHEMAS)
    pack["report_schema"] = REPORT_SCHEMA
    pack["backup_schema"] = BACKUP_SCHEMA
    pack["weekly_output_tasks"] = weekly_output_tasks()
    pack["course_kit"] = {
        "schema": COURSE_KIT_SCHEMA,
        "weeks": CAMP_WEEKS,
        "days": CAMP_DAYS,
        "weekly_output_tasks": CAMP_WEEKS,
        "report_schemas": [PARENT_REPORT_SCHEMA, TEACHER_REPORT_SCHEMA, GRADUATION_REPORT_SCHEMA],
        "note": "周输出任务、家长/教师/结营报告均为项目原创模板；报告只汇总本机学习记录，不是标准化测评或效果证明。",
    }
    return pack


def pack_stats_v181(pack: Mapping[str, Any]) -> Dict[str, Any]:
    st = pack_stats_v180(pack)
    st["version"] = pack.get("version", __version__)
    st["weekly_output_tasks"] = len(pack.get("weekly_output_tasks") or [])
    st["report_schema"] = pack.get("report_schema", REPORT_SCHEMA)
    return st