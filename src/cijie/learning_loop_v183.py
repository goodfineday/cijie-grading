# -*- coding: utf-8 -*-
"""v1.83 学习引擎 2.0 与语义质检工具。

新增四块能力（全部离线、无外部依赖、无真实学生数据）：
1. 学段能力图谱与多入口路径（零起点 / 小学三年级起点 / 初中七年级起点 / 高中起点）；
2. 28 题诊断定级（G1–G7 各 4 题，原创题项），输出透明建议而非标准化成绩；
3. 每日学习计划、1/3/7/14 天间隔复习、透明掌握度、家长摘要与教师离线班级报告；
4. 语义预审（表面规则 + 跨词条重复检查）、对抗校准回归集、人工复核工作台与音频生产清单。

边界：全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；
定级与练习不是标准化测评；不随包分发音频；不替代真人教师评审与真实试点；不宣称提分。
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from datetime import date as _date, timedelta
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from .learning_loop_v181 import build_launch_pack_v181
from .learning_loop_v182 import BOUNDARY, STAGE_PATHS, build_stage_plan, stage_path

APP_SCHEMA_V183 = "cijie-learning-app-v183-1.0"
PACK_SCHEMA_V183 = "cijie-learning-pack-1.0"
PLACEMENT_SCHEMA = "cijie-placement-v183-1.0"
PLACEMENT_RESULT_SCHEMA = "cijie-placement-result-v183-1.0"
LEARNER_SCHEMA = "cijie-learner-summary-v183-1.0"
DAILY_PLAN_SCHEMA = "cijie-daily-plan-v183-1.0"
PARENT_SUMMARY_SCHEMA = "cijie-parent-summary-v183-1.0"
TEACHER_CLASS_SCHEMA = "cijie-teacher-class-report-v183-1.0"
SEMANTIC_RUBRIC_SCHEMA = "cijie-semantic-rubric-v183-1.0"
SEMANTIC_PRECHECK_SCHEMA = "cijie-semantic-precheck-v183-1.0"
SEMANTIC_CALIBRATION_SCHEMA = "cijie-semantic-calibration-v183-1.0"
REVIEW_WORKBENCH_SCHEMA = "cijie-review-workbench-v183-1.0"
AUDIO_MANIFEST_SCHEMA = "cijie-audio-manifest-v183-1.0"
REVIEW_INTERVALS = (1, 3, 7, 14)
BOUNDARY_V183 = (
    "本页为项目原创学习工具（synthetic=true / human_review=false）：定级与练习仅作学习建议，"
    "不是标准化测评、不排名、不预测考试成绩；真实学生数据 0、真人教师评分 0；"
    "不随包分发音频，朗读仅调用设备本地语音；学段能力图谱不是官方课标或教材目录；不宣称提分。"
)

# ---------------------------------------------------------------------------
# 1. 学段能力图谱与多入口路径
# ---------------------------------------------------------------------------
STAGE_CAPABILITY_MAP: List[Dict[str, Any]] = [
    {
        "stage": "primary_low", "name_zh": "小学低年级", "grade_bands": ["G1"],
        "dimensions": {
            "listening": "听音辨词、听懂 2–4 词短指令并做出动作或选择",
            "speaking": "模仿朗读单词与短句，用 2–4 个词说出完整意思",
            "reading": "认读高频词与字母音，借助图片理解极短句",
            "writing": "描摹/拼写已练基础词，抄写并补全简单句",
            "vocabulary": "围绕问候、颜色、数字、家人、食物等具体话题积累听说词汇",
            "grammar_pragmatics": "在情境中使用简单问候、请求与回答，不单独讲语法术语",
            "learning_strategy": "听后再读、先说后写，每日少量多次，敢于开口",
        },
    },
    {
        "stage": "primary_mid", "name_zh": "小学中年级", "grade_bands": ["G2"],
        "dimensions": {
            "listening": "听懂常见词与短句，抓住人物、地点、动作等关键信息",
            "speaking": "围绕熟悉话题做 3–5 句口头表达，语音基本清楚",
            "reading": "拼读辅助下朗读短文，找出明显信息并回应简单问题",
            "writing": "仿写 5 句左右的小段落，正确使用大小写与标点",
            "vocabulary": "扩展学校、家庭、健康、兴趣等话题词，开始按词族整理",
            "grammar_pragmatics": "在句子中感知一般现在时、现在进行时和常见句型",
            "learning_strategy": "用错因分类订正拼写，每周完成一次口头或书面输出",
        },
    },
    {
        "stage": "primary_high", "name_zh": "小学高年级", "grade_bands": ["G3"],
        "dimensions": {
            "listening": "听懂短文关键信息与顺序，完成 2–3 项听辨任务",
            "speaking": "围绕主题做 1 分钟表达，能借助关键词组织内容",
            "reading": "独立阅读分级短文，找出主旨与细节并复述 2–3 句",
            "writing": "写出结构完整的小段落，尝试使用连接词",
            "vocabulary": "按话题整理词汇，能通过上下文猜测生词大意",
            "grammar_pragmatics": "在语境中使用常见时态、比较与情态表达",
            "learning_strategy": "维护错词本，按 1/3/7/14 天回看，完成周输出任务",
        },
    },
    {
        "stage": "bridge", "name_zh": "小初衔接", "grade_bands": ["G4"],
        "dimensions": {
            "listening": "听懂短对话与说明，记录关键信息并完成选择",
            "speaking": "围绕熟悉话题做简短陈述并回答追问",
            "reading": "阅读 200 词左右适龄短文，运用略读、寻读策略",
            "writing": "用连接词写出 5–8 句连贯段落，表达原因与结果",
            "vocabulary": "建立话题词网，关注固定搭配与词性变化",
            "grammar_pragmatics": "在语篇中辨认常见时态、词性与固定搭配",
            "learning_strategy": "用自评清单修改作品，形成每日学习与每周复盘节奏",
        },
    },
    {
        "stage": "junior", "name_zh": "初中", "grade_bands": ["G5", "G6"],
        "dimensions": {
            "listening": "听懂较长对话与独白，抓主旨、细节和说话者意图",
            "speaking": "围绕校园、社会、科技、文化等话题表达观点并给出理由",
            "reading": "阅读 250–300 词短文，完成推理、主旨与词义猜测",
            "writing": "写出结构清楚、衔接自然的短文，能修改并解释修改理由",
            "vocabulary": "利用词根词缀和上下文扩展词汇网络，区分近义词用法",
            "grammar_pragmatics": "在语境中运用复合句、时态语态与语用礼貌",
            "learning_strategy": "独立维护错词本与复习计划，能做阶段复盘与作品展示",
        },
    },
    {
        "stage": "senior", "name_zh": "高中", "grade_bands": ["G7"],
        "dimensions": {
            "listening": "听懂较长句与学术/社会话题材料，区分事实、观点与态度",
            "speaking": "围绕社会、科技、文化议题做有依据的口头陈述或讨论",
            "reading": "阅读并分析说明文、议论文和科普文章的结构与论证",
            "writing": "使用学术词汇和衔接手段写出清晰段落、报告或议论文提纲",
            "vocabulary": "系统积累学术词族与抽象表达，关注语域与搭配",
            "grammar_pragmatics": "在长难句中分析结构，理解语篇衔接与作者立场",
            "learning_strategy": "以项目和作品驱动学习，独立设计并执行阶段学习计划",
        },
    },
]

ENTRY_ROUTES: List[Dict[str, Any]] = [
    {
        "code": "zero_start", "name_zh": "零起点入口", "entry_stage": "primary_low",
        "grade_note": "适用于尚未系统学过英语或基础薄弱的学习者（不按年龄硬性限制）。",
        "diagnostic_focus": ["听音辨词", "字母音", "基础词汇认读"],
        "bridge_plan": "先走 primary_low 12 周路径：听音—拼读—基础词—短句输出，每周只加少量新词。",
    },
    {
        "code": "primary_grade3", "name_zh": "小学三年级起点", "entry_stage": "primary_mid",
        "grade_note": "适用于从小学中段开始系统学习、已有少量字母与高频词基础的学习者。",
        "diagnostic_focus": ["拼读与拼写", "基础句型", "短文认读"],
        "bridge_plan": "先做 28 题定级；落在 G2–G3 时分别进入 primary_mid / primary_high，G1 缺口词加入复习队列。",
    },
    {
        "code": "junior_grade7", "name_zh": "初中七年级起点", "entry_stage": "bridge",
        "grade_note": "适用于小学毕业进入初中、需要系统梳理词网与阅读策略的学习者。",
        "diagnostic_focus": ["词性/时态在语境中的使用", "200 词短文阅读", "句段写作"],
        "bridge_plan": "先用 28 题定级；落在 G4 进入 bridge，落在 G5–G6 进入 junior，低于 G3 先补基础词与拼读。",
    },
    {
        "code": "senior_start", "name_zh": "高中起点", "entry_stage": "senior",
        "grade_note": "适用于高中阶段需要系统提升学术阅读与书面表达的学习者。",
        "diagnostic_focus": ["学术词族", "长难句与篇章逻辑", "议论文/说明文写作"],
        "bridge_plan": "先做 28 题定级；落在 G7 进入 senior，若基础层正确率低，先用 junior 路径补高频词与语篇衔接。",
    },
]

# ---------------------------------------------------------------------------
# 2. 28 题诊断定级（原创题项，来自项目自有核心例句）
# ---------------------------------------------------------------------------
_PLACEMENT_TYPES = ("word_to_meaning", "meaning_to_word", "sentence_gap")
_PLACEMENT_STAGE_FOR_BAND = {"G1": "primary_low", "G2": "primary_mid", "G3": "primary_high",
                             "G4": "bridge", "G5": "junior", "G6": "junior", "G7": "senior"}


def _pick_distractors(pool: Sequence[Mapping[str, Any]], target_word: str, key: str, k: int = 3) -> List[str]:
    out: List[str] = []
    n = len(pool)
    if n == 0:
        return out
    start = next((i for i, x in enumerate(pool) if x.get("word") == target_word), 0)
    step = 37
    j = (start + step) % n
    guard = 0
    while len(out) < k and guard < n * 3:
        cand = str(pool[j].get(key, "")).strip()
        if cand and cand != str(pool[start].get(key, "")).strip() and cand not in out:
            out.append(cand)
        j = (j + step + 1) % n
        guard += 1
    return out


def build_placement_test() -> Dict[str, Any]:
    """生成 28 题诊断定级：G1–G7 各 4 题，三种题型轮换，选项确定性生成。"""
    from .core_content import CORE_ENTRIES

    by_band: Dict[str, List[Dict[str, str]]] = {f"G{i}": [] for i in range(1, 8)}
    for e in CORE_ENTRIES:
        b = e.get("grade_band")
        if b in by_band:
            by_band[b].append(e)
    items: List[Dict[str, Any]] = []
    idx = 0
    for b in [f"G{i}" for i in range(1, 8)]:
        pool = by_band[b]
        if len(pool) < 8:
            continue
        step = max(1, len(pool) // 4)
        picks = [pool[(i * step) % len(pool)] for i in range(4)]
        for j, e in enumerate(picks):
            idx += 1
            typ = _PLACEMENT_TYPES[idx % 3]
            word = e["word"]
            if typ == "word_to_meaning":
                correct = e["meaning_zh"]
                opts = [correct] + _pick_distractors(pool, word, "meaning_zh", 3)
                prompt = f"“{word}” 最接近下面哪个中文意思？"
                speak_text = word
            elif typ == "meaning_to_word":
                correct = word
                opts = [correct] + _pick_distractors(pool, word, "word", 3)
                prompt = f"“{e['meaning_zh']}” 对应哪个英文词？"
                speak_text = word
            else:
                correct = word
                opts = [correct] + _pick_distractors(pool, word, "word", 3)
                blanked = re.sub(r"(?i)\b" + re.escape(word) + r"\b", "____", e["example_original"], count=1)
                prompt = f"选词补全句子：{blanked}"
                speak_text = e["example_original"]
            rot = idx % len(opts)
            opts = opts[rot:] + opts[:rot]
            items.append({
                "id": f"P{idx:02d}", "band": b, "type": typ, "word": word,
                "meaning_zh": e["meaning_zh"], "example": e["example_original"], "example_zh": e.get("example_zh", ""),
                "prompt": prompt, "speak_text": speak_text, "options": opts,
                "answer": opts.index(correct), "answer_text": correct,
            })
    return {
        "schema": PLACEMENT_SCHEMA,
        "version": __version__,
        "item_count": len(items),
        "bands": [f"G{i}" for i in range(1, 8)],
        "types": list(_PLACEMENT_TYPES),
        "scoring_thresholds": {"senior": 24, "junior": 20, "bridge": 17, "primary_high": 13,
                               "primary_mid": 8, "primary_low": 0},
        "items": items,
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "28 题仅作起点建议，不是标准化测评、不排名、不预测成绩；题项与选项均由项目自有原创内容生成。",
    }


def _placement_answers_to_map(answers: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if isinstance(answers, Mapping):
        for k, v in answers.items():
            out[str(k)] = v
    elif isinstance(answers, (list, tuple)):
        for a in answers:
            if isinstance(a, Mapping) and "id" in a:
                out[str(a["id"])] = a
    return out


def score_placement(answers: Any) -> Dict[str, Any]:
    """按 28 题作答给出透明定级建议。answers 可为 {id: chosen_index} 或 [{id, chosen/correct}]。"""
    test = build_placement_test()
    amap = _placement_answers_to_map(answers)
    band_stats: Dict[str, Dict[str, int]] = {f"G{i}": {"attempts": 0, "correct": 0} for i in range(1, 8)}
    total = correct = 0
    for it in test["items"]:
        total += 1
        b = it["band"]
        band_stats[b]["attempts"] += 1
        a = amap.get(it["id"])
        ok = False
        if isinstance(a, Mapping):
            if "correct" in a:
                ok = bool(a["correct"])
            elif "chosen" in a:
                ok = int(a["chosen"]) == int(it["answer"])
        elif isinstance(a, (int, float)):
            ok = int(a) == int(it["answer"])
        if ok:
            correct += 1
            band_stats[b]["correct"] += 1
    pct = round(correct / total * 100, 1) if total else 0.0
    th = test["scoring_thresholds"]
    if correct >= th["senior"]:
        stage = "senior"
    elif correct >= th["junior"]:
        stage = "junior"
    elif correct >= th["bridge"]:
        stage = "bridge"
    elif correct >= th["primary_high"]:
        stage = "primary_high"
    elif correct >= th["primary_mid"]:
        stage = "primary_mid"
    else:
        stage = "primary_low"
    sp = stage_path(stage)
    # 置信度仅表示题量覆盖程度，不是测量学信度
    confidence = "low" if total < 14 else ("medium" if correct < 8 or correct >= 24 else "moderate")
    return {
        "schema": PLACEMENT_RESULT_SCHEMA,
        "version": __version__,
        "total": total,
        "correct": correct,
        "pct": pct,
        "band_breakdown": {b: {"attempts": v["attempts"], "correct": v["correct"],
                               "pct": round(v["correct"] / v["attempts"] * 100, 1) if v["attempts"] else None}
                           for b, v in band_stats.items()},
        "recommended_stage": stage,
        "recommended_stage_name": sp["name_zh"],
        "recommended_grade_bands": list(sp["grade_bands"]),
        "confidence_hint": confidence,
        "next_step": f"建议从「{sp['name_zh']}」路径开始：先完成本周主题与每日 10–20 分钟任务；第 4 周复盘后再看是否需要调整。",
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "定级为项目原创启发式建议，不是标准化测评；低置信度或边界分数请结合教师观察。",
    }


# ---------------------------------------------------------------------------
# 3. 每日计划、间隔复习与掌握度
# ---------------------------------------------------------------------------
def _today(date_str: Optional[str] = None) -> str:
    if date_str:
        return str(date_str)
    return _date.today().isoformat()


def _add_days(date_str: str, days: int) -> str:
    return (_date.fromisoformat(date_str) + timedelta(days=days)).isoformat()


def new_learning_state(stage: str = "primary_high") -> Dict[str, Any]:
    return {
        "schema": APP_SCHEMA_V183,
        "stage": stage if any(s["code"] == stage for s in STAGE_PATHS) else "primary_high",
        "placement": {"done": False, "correct": 0, "total": 0, "pct": 0.0, "stage": "", "date": ""},
        "cards": {},
        "history": [],
        "writing": {"checks_done": 0, "draft": ""},
        "updated": "",
    }


def _mastery_of_card(card: Optional[Mapping[str, Any]]) -> Tuple[int, str]:
    if not card:
        return 0, "未接触"
    a = int(card.get("attempts") or 0)
    c = int(card.get("correct") or 0)
    streak = int(card.get("streak") or 0)
    if a <= 0:
        return 0, "未接触"
    acc = c / a
    if streak >= 3 and acc >= 0.8:
        return 4, "已掌握"
    if a >= 2 and streak >= 1 and acc >= 0.6:
        return 3, "能拼写"
    if acc >= 0.5:
        return 2, "能辨认"
    return 1, "见过"


def record_practice(state: Optional[Mapping[str, Any]], word: str, correct: bool, mode: str = "dictation",
                    date: Optional[str] = None) -> Dict[str, Any]:
    """记录一次练习并返回新状态（不修改入参）：更新掌握度与下次到期日。"""
    st = copy.deepcopy(dict(state or new_learning_state()))
    st.setdefault("cards", {})
    st.setdefault("history", [])
    st.setdefault("writing", {"checks_done": 0, "draft": ""})
    day = _today(date)
    w = str(word or "").strip().lower()
    if not w:
        return st
    card = st["cards"].get(w) if isinstance(st["cards"].get(w), Mapping) else {}
    card = dict(card)
    card.setdefault("attempts", 0); card.setdefault("correct", 0); card.setdefault("streak", 0)
    card.setdefault("best_streak", 0); card.setdefault("stage", st.get("stage", "primary_high"))
    card["attempts"] = int(card.get("attempts") or 0) + 1
    if correct:
        card["correct"] = int(card.get("correct") or 0) + 1
        card["streak"] = int(card.get("streak") or 0) + 1
        card["best_streak"] = max(int(card.get("best_streak") or 0), card["streak"])
        interval = 14 if card["streak"] >= 3 else (7 if card["streak"] >= 2 else 3)
    else:
        card["streak"] = 0
        interval = 1
    card["last"] = day
    card["due"] = _add_days(day, interval)
    card["last_mode"] = str(mode)
    st["cards"][w] = card
    hist = list(st.get("history") or [])
    hist.append({"date": day, "word": w, "mode": str(mode), "correct": bool(correct), "interval_days": interval})
    st["history"] = hist[-500:]
    st["updated"] = day
    return st


def due_cards(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> List[str]:
    day = _today(date)
    cards = (state or {}).get("cards") if isinstance(state, Mapping) else {}
    out = []
    if isinstance(cards, Mapping):
        for w, c in cards.items():
            if isinstance(c, Mapping) and c.get("due") and str(c.get("due")) <= day:
                out.append(str(w))
    return sorted(out)


def summarize_learning_state(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = dict(state or {})
    cards = st.get("cards") if isinstance(st.get("cards"), Mapping) else {}
    hist = st.get("history") if isinstance(st.get("history"), list) else []
    dist = {str(i): 0 for i in range(5)}
    total_a = total_c = 0
    weak: List[Dict[str, Any]] = []
    for w, c in cards.items():
        if not isinstance(c, Mapping):
            continue
        a = int(c.get("attempts") or 0); ok = int(c.get("correct") or 0)
        total_a += a; total_c += ok
        lv, label = _mastery_of_card(c)
        dist[str(lv)] += 1
        acc = round(ok / a * 100, 1) if a else 0.0
        if a >= 2 and acc < 70:
            weak.append({"word": w, "attempts": a, "correct": ok, "accuracy_pct": acc, "level": lv, "label": label})
    weak.sort(key=lambda x: (x["accuracy_pct"], -x["attempts"], x["word"]))
    dates = sorted({str(h.get("date")) for h in hist if isinstance(h, Mapping) and h.get("date")})
    streak = 0
    if dates:
        try:
            cur = _date.fromisoformat(dates[-1])
            ds = set(dates)
            while cur.isoformat() in ds:
                streak += 1
                cur -= timedelta(days=1)
        except ValueError:
            streak = 0
    due = due_cards(st, date)
    acc_total = round(total_c / total_a * 100, 1) if total_a else None
    if total_a < 10:
        next_step = "先完成 10 次练习（听音选词/听句选义/听写），建立本学段起点基线。"
    elif total_a and (total_c / total_a) < 0.7:
        next_step = "正确率偏低：今天只复习到期词与错词，隔天再听写；不要一次加太多新词。"
    elif len(weak) >= 3:
        next_step = "先清理错词本前 3 个词，再做 5 个新词与 1 次输出任务。"
    elif due:
        next_step = f"今天有 {len(due)} 个到期词：先完成间隔复习，再学新词。"
    else:
        next_step = "按当前学段路径推进本周主题，并完成本周输出任务。"
    return {
        "schema": LEARNER_SCHEMA,
        "version": __version__,
        "stage": st.get("stage") or "primary_high",
        "stage_name": stage_path(st.get("stage") if any(s["code"] == st.get("stage") for s in STAGE_PATHS) else "primary_high")["name_zh"],
        "touched": len(cards),
        "total_attempts": total_a,
        "total_correct": total_c,
        "accuracy_pct": acc_total,
        "mastery_counts": dist,
        "mastered": dist["4"],
        "weak_words": weak[:10],
        "due_count": len(due),
        "due_words": due[:20],
        "active_days": len(dates),
        "current_streak": streak,
        "writing_checks": int((st.get("writing") or {}).get("checks_done") or 0),
        "next_step": next_step,
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def build_daily_plan(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    """根据当前状态生成 10–20 分钟每日计划（复习优先、限制新词、保留一次输出）。"""
    st = dict(state or new_learning_state())
    day = _today(date)
    stage_code = st.get("stage") if any(s["code"] == st.get("stage") for s in STAGE_PATHS) else "primary_high"
    sp = stage_path(stage_code)
    pack = build_launch_pack_v181()
    words = [c["w"] for c in pack["cards"]]
    cards = st.get("cards") if isinstance(st.get("cards"), Mapping) else {}
    due = due_cards(st, day)
    weak = [w["word"] for w in summarize_learning_state(st, day)["weak_words"]]
    unseen = [w for w in words if w not in cards]
    new_limit = 4 if stage_code in ("primary_low", "primary_mid") else 5
    new_words = unseen[:new_limit]
    # 以第几次练习/活跃日决定热身词，保证同一天稳定
    seed = len([h for h in (st.get("history") or []) if isinstance(h, Mapping)])
    warm = [words[(seed * 7 + i * 17) % len(words)] for i in range(2)]
    plan = build_stage_plan(stage_code)
    week = min(12, max(1, (int((summarize_learning_state(st, day)["active_days"] or 0)) // sp["weekly_days"]) + 1))
    output_task = plan["weeks_detail"][week - 1]["output_task"]
    tasks = [
        {"order": 1, "type": "review_due", "label": "复习到期词（先回忆再看答案）", "words": due[:10], "count": len(due)},
        {"order": 2, "type": "weak_words", "label": "错词回炉（隔天再测）", "words": weak[:5], "count": len(weak[:5])},
        {"order": 3, "type": "warmup", "label": "听音/听句热身", "words": warm, "count": len(warm)},
        {"order": 4, "type": "new_words", "label": "学习少量新词（听—读—拼）", "words": new_words, "count": len(new_words)},
        {"order": 5, "type": "dictation", "label": "拼写/听写（新词 + 到期词各选几个）", "words": (new_words + due)[:6], "count": len((new_words + due)[:6])},
        {"order": 6, "type": "output", "label": "本周输出任务", "task": output_task, "count": 1},
    ]
    return {
        "schema": DAILY_PLAN_SCHEMA,
        "version": __version__,
        "date": day,
        "stage": stage_code,
        "stage_name": sp["name_zh"],
        "daily_minutes": sp["daily_minutes"],
        "week": week,
        "tasks": tasks,
        "review_due_count": len(due),
        "new_word_count": len(new_words),
        "output_task": output_task,
        "next_step": summarize_learning_state(st, day)["next_step"],
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS), "wrong_next_day": True,
                          "max_new_per_day": new_limit, "not_standardized_assessment": True},
        "boundary": BOUNDARY_V183,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def build_parent_summary(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    s = summarize_learning_state(state, date)
    strengths = []
    if s["total_attempts"] > 0:
        strengths.append(f"已完成 {s['total_attempts']} 次练习，正确率 {s['accuracy_pct']}%")
    if s["writing_checks"] > 0:
        strengths.append(f"完成 {s['writing_checks']} 项写作自评检查")
    if s["current_streak"] >= 3:
        strengths.append(f"已连续 {s['current_streak']} 天学习")
    focus = []
    if s["weak_words"]:
        focus.append("优先回看错词：" + "、".join(w["word"] for w in s["weak_words"][:5]))
    if s["due_count"]:
        focus.append(f"今天先复习 {s['due_count']} 个到期词")
    tip = "每天 10–20 分钟即可；先复习到期词，再学少量新词，最后完成一次口头或书面输出。不比较分数，不排名。"
    return {
        "schema": PARENT_SUMMARY_SCHEMA,
        "version": __version__,
        "stage_name": s["stage_name"],
        "headline": f"{s['stage_name']} · 已接触 {s['touched']} 词 · 已掌握 {s['mastered']} 词",
        "strengths": strengths or ["尚未开始：先做 28 题定级或完成第一次听音练习。"],
        "focus": focus or ["保持每日短时学习，完成本周输出任务。"],
        "home_tip": tip,
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "家长摘要仅汇总本机练习记录，不是标准化成绩，不用于排名或预测考试分数。",
    }


# ---------------------------------------------------------------------------
# 4. 教师离线班级报告
# ---------------------------------------------------------------------------
def build_teacher_class_report(records: Sequence[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    """从匿名学生导出记录汇总班级报告。records 每项为 {student_id, state} 或直接 state。"""
    students: List[Dict[str, Any]] = []
    weak_counter: Counter = Counter()
    stage_counter: Counter = Counter()
    mastery_sum = Counter()
    for i, rec in enumerate(records or []):
        if not isinstance(rec, Mapping):
            continue
        sid = str(rec.get("student_id") or rec.get("id") or f"S{i + 1:02d}")
        st = rec.get("state") if isinstance(rec.get("state"), Mapping) else rec
        s = summarize_learning_state(st, date)
        students.append({
            "student_id": sid, "stage": s["stage"], "stage_name": s["stage_name"],
            "total_attempts": s["total_attempts"], "accuracy_pct": s["accuracy_pct"],
            "mastered": s["mastered"], "touched": s["touched"], "active_days": s["active_days"],
        })
        stage_counter[s["stage"]] += 1
        for w in s["weak_words"]:
            weak_counter[w["word"]] += 1
        for k, v in s["mastery_counts"].items():
            mastery_sum[k] += v
    n = len(students)
    active = [x for x in students if x["total_attempts"] > 0]
    avg_acc = round(sum(x["accuracy_pct"] or 0 for x in active) / len(active), 1) if active else None
    avg_attempts = round(sum(x["total_attempts"] for x in students) / n, 1) if n else 0.0
    avg_mastered = round(sum(x["mastered"] for x in students) / n, 1) if n else 0.0
    suggestions = []
    if not n:
        suggestions.append("尚未导入学生记录：请先在离线应用中导出 JSON，再汇总。")
    if avg_acc is not None and avg_acc < 70:
        suggestions.append("班级平均正确率偏低：下周减少新词量，增加到期复习与听音热身。")
    if weak_counter:
        suggestions.append("班级高频错词：" + "、".join(w for w, _ in weak_counter.most_common(8)) + "；建议课前 3 分钟听写热身。")
    if n and len(active) < n:
        suggestions.append(f"有 {n - len(active)} 名学生尚无练习记录：先确认设备/离线应用是否可用，不公开比较。")
    if not suggestions:
        suggestions.append("保持当前节奏：每日短时练习 + 每周一次输出任务 + 第 4/8/12 周复盘。")
    return {
        "schema": TEACHER_CLASS_SCHEMA,
        "version": __version__,
        "date": _today(date),
        "student_count": n,
        "active_count": len(active),
        "avg_attempts": avg_attempts,
        "avg_accuracy_pct": avg_acc,
        "avg_mastered": avg_mastered,
        "stage_distribution": dict(stage_counter),
        "mastery_totals": {str(k): int(mastery_sum.get(str(k), 0)) for k in range(5)},
        "top_weak_words": [{"word": w, "students": c} for w, c in weak_counter.most_common(15)],
        "students": students,
        "teaching_suggestions": suggestions,
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "本报告仅汇总匿名本机练习记录，不是标准化测评、不排名、不预测考试成绩；不替代教师现场观察。",
    }


def render_teacher_class_report_markdown(report: Mapping[str, Any]) -> str:
    lines = [
        "# 词阶 CiJie v1.83 教师离线班级报告（草稿）",
        "",
        f"- 日期：{report.get('date')}；学生数：{report.get('student_count')}；有练习记录：{report.get('active_count')}",
        f"- 平均练习次数：{report.get('avg_attempts')}；平均正确率：{report.get('avg_accuracy_pct') if report.get('avg_accuracy_pct') is not None else '尚无'}；人均已掌握词：{report.get('avg_mastered')}",
        f"- 边界：{report.get('boundary')}",
        "",
        "## 一、班级教学建议",
        "",
    ]
    for s in report.get("teaching_suggestions") or []:
        lines.append(f"- {s}")
    lines += ["", "## 二、高频错词", "", "| 单词 | 学生人数 |", "|---|---:|"]
    for w in report.get("top_weak_words") or []:
        lines.append(f"| {w['word']} | {w['students']} |")
    if not report.get("top_weak_words"):
        lines.append("| （暂无） | 0 |")
    lines += ["", "## 三、学生匿名汇总", "", "| 编号 | 学段 | 练习次数 | 正确率 | 已掌握 |", "|---|---|---:|---:|---:|"]
    for s in report.get("students") or []:
        lines.append(f"| {s['student_id']} | {s['stage_name']} | {s['total_attempts']} | {s['accuracy_pct'] if s['accuracy_pct'] is not None else '—'} | {s['mastered']} |")
    if not report.get("students"):
        lines.append("| （暂无记录） | — | 0 | — | 0 |")
    lines += ["", "> synthetic=true / human_review=false / real_student_data=false；仅汇总本机匿名记录，不是标准化测评，不排名、不预测成绩。", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 5. 语义预审、回归校准与复核工作台
# ---------------------------------------------------------------------------
SEMANTIC_RUBRIC: List[Dict[str, Any]] = [
    {"code": "target_match", "name_zh": "目标词匹配", "question": "英文例句是否自然包含目标词或其屈折形式？", "severity": "blocker"},
    {"code": "translation_fidelity", "name_zh": "译文忠实", "question": "中文译文是否准确传达英文例句，无明显漏译/错译？", "severity": "blocker"},
    {"code": "pos_sense_fit", "name_zh": "词性义项一致", "question": "例句中的目标词词性与义项是否与词条释义一致？", "severity": "major"},
    {"code": "stage_fit", "name_zh": "学段适切", "question": "语境、抽象度与话题是否适合标注学段学生？", "severity": "major"},
    {"code": "naturalness", "name_zh": "语言自然", "question": "英文是否自然，中文是否无明显翻译腔？", "severity": "minor"},
]

_IRREGULAR_FORMS = {
    "be": ["is", "are", "was", "were", "been", "being", "am"], "go": ["went", "gone", "goes"], "have": ["has", "had"],
    "do": ["does", "did", "done"], "say": ["said"], "get": ["got", "gotten"], "make": ["made"], "take": ["took", "taken"],
    "come": ["came"], "see": ["saw", "seen"], "know": ["knew", "known"], "think": ["thought"], "give": ["gave", "given"],
    "find": ["found"], "tell": ["told"], "become": ["became"], "leave": ["left"], "feel": ["felt"], "put": ["put"],
    "bring": ["brought"], "begin": ["began", "begun"], "keep": ["kept"], "hold": ["held"], "write": ["wrote", "written"],
    "stand": ["stood"], "hear": ["heard"], "let": ["let"], "mean": ["meant"], "set": ["set"], "meet": ["met"],
    "run": ["ran"], "pay": ["paid"], "sit": ["sat"], "speak": ["spoke", "spoken"], "lead": ["led"], "read": ["read"],
    "grow": ["grew", "grown"], "lose": ["lost"], "fall": ["fell", "fallen"], "send": ["sent"], "build": ["built"],
    "understand": ["understood"], "draw": ["drew", "drawn"], "break": ["broke", "broken"], "spend": ["spent"],
    "cut": ["cut"], "rise": ["rose", "risen"], "drive": ["drove", "driven"], "buy": ["bought"], "wear": ["wore", "worn"],
    "choose": ["chose", "chosen"], "seek": ["sought"], "throw": ["threw", "thrown"], "catch": ["caught"],
    "win": ["won"], "forget": ["forgot", "forgotten"], "sell": ["sold"], "fight": ["fought"], "teach": ["taught"],
    "eat": ["ate", "eaten"], "drink": ["drank", "drunk"], "sleep": ["slept"], "swim": ["swam", "swum"],
    "sing": ["sang", "sung"], "ring": ["rang", "rung"], "fly": ["flew", "flown"], "child": ["children"],
    "man": ["men"], "woman": ["women"], "foot": ["feet"], "tooth": ["teeth"], "mouse": ["mice"],
    "good": ["better", "best"], "bad": ["worse", "worst"], "many": ["more", "most"], "much": ["more", "most"],
    "little": ["less", "least"], "life": ["lives"], "leaf": ["leaves"], "knife": ["knives"],
}


def _word_forms(word: str) -> set:
    w = str(word or "").strip().lower()
    forms = {w}
    if not w:
        return forms
    forms.update(_IRREGULAR_FORMS.get(w, []))
    if w.endswith("e"):
        forms.update({w + "d", w + "r", w + "st", w[:-1] + "ing"})
    elif w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        forms.update({w[:-1] + "ies", w[:-1] + "ied", w + "ing"})
    else:
        forms.update({w + "s", w + "ed", w + "ing", w + "er", w + "est"})
    if len(w) >= 3 and w[-1] not in "aeiouwxy" and w[-2] in "aeiou" and w[-3] not in "aeiou":
        forms.add(w + w[-1] + "ing"); forms.add(w + w[-1] + "ed")
    return forms


def _has_target(word: str, example: str) -> bool:
    toks = re.findall(r"[a-z]+(?:'[a-z]+)?", str(example or "").lower())
    forms = _word_forms(word)
    return any(t in forms for t in toks)


def _norm_text(s: Any) -> str:
    return " ".join(str(s or "").lower().split())


def _norm_zh(s: Any) -> str:
    return "".join(str(s or "").split())


def _cjk_count(s: Any) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", str(s or "")))


def precheck_card_semantic(card: Mapping[str, Any], corpus: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """单卡规则预审：只抓表面/结构/跨卡重复问题，不替代语义理解。"""
    word = str(card.get("w") or card.get("word") or "").strip()
    ex = str(card.get("ex") or card.get("example_original") or "")
    zh = str(card.get("ex_zh") or card.get("example_zh") or "")
    codes: List[str] = []
    if not word or not ex or not _has_target(word, ex):
        codes.append("missing_target")
    if re.search(r"(?i)\b(TODO|TBD|XXX|lorem ipsum)\b|\{\{|\}\}", ex):
        codes.append("placeholder")
    if _cjk_count(ex) > 0:
        codes.append("en_cjk")
    if len(ex.split()) > 22:
        codes.append("en_overlong")
    if _cjk_count(zh) < 2:
        codes.append("zh_missing")
    if corpus is not None:
        exn, zhn = _norm_text(ex), _norm_zh(zh)
        ex_map = corpus.get("by_example") or {}
        zh_map = corpus.get("by_zh") or {}
        if exn and exn in ex_map and any(str(w) != word for w in ex_map[exn]):
            codes.append("duplicate_example_cross_card")
        if zhn and zhn in zh_map and any(str(w) != word for w in zh_map[zhn]):
            codes.append("duplicate_translation_cross_card")
    return {
        "word": word,
        "flagged": bool(codes),
        "codes": codes,
        "severity": "blocker" if any(c in ("missing_target", "zh_missing", "placeholder", "en_cjk") for c in codes)
        else ("major" if codes else "none"),
        "needs_human_review": bool(codes),
        "rule_boundary": "规则只能检查表面结构、目标词形式和跨卡重复；语义错配/翻译腔仍需真人或语义模型评审。",
    }


def _semantic_corpus(pack: Mapping[str, Any]) -> Dict[str, Any]:
    by_ex: Dict[str, List[str]] = {}
    by_zh: Dict[str, List[str]] = {}
    for c in pack.get("cards") or []:
        w = str(c.get("w") or c.get("word") or "")
        exn, zhn = _norm_text(c.get("ex") or c.get("example_original")), _norm_zh(c.get("ex_zh") or c.get("example_zh"))
        if exn:
            by_ex.setdefault(exn, []).append(w)
        if zhn:
            by_zh.setdefault(zhn, []).append(w)
    return {"by_example": by_ex, "by_zh": by_zh}


def precheck_pack_semantic(pack: Mapping[str, Any]) -> Dict[str, Any]:
    corpus = _semantic_corpus(pack)
    cards = list(pack.get("cards") or [])
    issues = []
    code_counts: Counter = Counter()
    for c in cards:
        r = precheck_card_semantic(c, corpus)
        if r["flagged"]:
            issues.append({"word": r["word"], "codes": r["codes"], "severity": r["severity"],
                           "needs_human_review": True})
            code_counts.update(r["codes"])
    return {
        "schema": SEMANTIC_PRECHECK_SCHEMA,
        "version": __version__,
        "cards": len(cards),
        "flagged_cards": len(issues),
        "code_counts": dict(code_counts),
        "issues": issues,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "规则预审只覆盖目标词、占位符、中英混入、超长、空译文与跨卡重复；不能可靠判断新造语义错配、翻译腔与学段适切性，必须结合人工评分表。",
    }


def build_semantic_regression_v183(pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """60 卡 × 7 条件 = 420 探针的语义预审回归校准（合成数据，不是真人评分）。"""
    pack = dict(pack or build_launch_pack_v181())
    cards = pack["cards"]
    corpus = _semantic_corpus(pack)
    n = len(cards)
    sample_idx = [i for i in range(0, n, max(1, n // 60))][:60]
    conditions = ["clean", "missing_target", "placeholder", "en_cjk", "en_overlong", "zh_missing", "semantic_swap"]
    per: Dict[str, Dict[str, Any]] = {c: {"n": 0, "flagged": 0, "codes": Counter()} for c in conditions}
    for k, i in enumerate(sample_idx):
        base = cards[i]
        w = base["w"]
        other = cards[(i + 37) % n]
        # 找一条不含目标词的其他例句，确保 missing_target 条件真实缺词
        cand = other
        for step in range(1, 12):
            c2 = cards[(i + 37 * step) % n]
            if not _has_target(w, c2["ex"]):
                cand = c2
                break
        variants = {
            "clean": dict(base),
            "missing_target": {**base, "ex": cand["ex"]},
            "placeholder": {**base, "ex": base["ex"] + " TODO"},
            "en_cjk": {**base, "ex": base["ex"] + " 中文"},
            "en_overlong": {**base, "ex": base["ex"] + " and this extra clause keeps going for quite a long time in order to test the overlong sentence guard"},
            "zh_missing": {**base, "ex_zh": ""},
            "semantic_swap": {**base, "ex_zh": other["ex_zh"]},
        }
        for cond, card in variants.items():
            r = precheck_card_semantic(card, corpus)
            per[cond]["n"] += 1
            if r["flagged"]:
                per[cond]["flagged"] += 1
                per[cond]["codes"].update(r["codes"])
    for cond in conditions:
        d = per[cond]
        d["codes"] = dict(d["codes"])
        d["detection_rate"] = round(d["flagged"] / d["n"], 4) if d["n"] else None
        if cond == "clean":
            d["false_positive_rate"] = round(d["flagged"] / d["n"], 4) if d["n"] else None
    detectable = ["missing_target", "placeholder", "en_cjk", "en_overlong", "zh_missing", "semantic_swap"]
    tp = sum(per[c]["flagged"] for c in detectable)
    tn = sum(per[c]["n"] for c in detectable)
    return {
        "schema": SEMANTIC_CALIBRATION_SCHEMA,
        "version": __version__,
        "sample_size": len(sample_idx),
        "total_probes": len(sample_idx) * len(conditions),
        "per_condition": per,
        "rule_detectable_recall": round(tp / tn, 4) if tn else 0.0,
        "clean_false_positive_rate": per["clean"]["false_positive_rate"],
        "semantic_swap_copy_detection_rate": per["semantic_swap"]["detection_rate"],
        "novel_semantic_mismatch_rule_detection": 0.0,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "boundary": "420 探针全部为 AI 合成变体，不是真人评分；semantic_swap 只检测“整句复制另一张卡的译文”造成的跨卡重复，新造的近义错配/翻译腔规则仍无法可靠发现，必须由人工按 SEMANTIC_RUBRIC 评审。",
    }


def build_review_workbench_rows(queue_rows: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """把 v1.82 人工复核队列转成可填写的裁决工作台行；不伪造人工复核状态。"""
    action_map = {
        "duplicate_example": ("rewrite_example", "与其他词条共用英文例句：改写为只围绕目标词的独立语境"),
        "duplicate_translation": ("rewrite_translation", "与其他词条共用中文译文：改写为与当前例句一一对应的译文"),
        "sensitive_context": ("age_review", "适龄敏感语境：由教师判断是否保留、改写或调整学段"),
        "phrase_inflection_unverified": ("phrase_check", "短语屈折/搭配未命中：人工确认短语与例句是否自然匹配"),
        "zh_ascii": ("translation_polish", "中文译文含拉丁字母：确认是否必要，必要时改写为规范中文"),
    }
    out = []
    for r in queue_rows:
        cat = str(r.get("category") or "")
        action, hint = action_map.get(cat, ("manual_review", "人工复核"))
        row = dict(r)
        row["ai_precheck_action"] = action
        row["ai_precheck_hint"] = hint
        row["ai_precheck_status"] = "suggested_only_not_human_review"
        row.setdefault("review_decision", "")
        row.setdefault("reviewer_role", "")
        row.setdefault("reviewed_at", "")
        row.setdefault("final_text", "")
        row["status"] = "pending_human_review"
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# 6. 音频生产清单（权属先行，不伪造音频）
# ---------------------------------------------------------------------------
def build_audio_manifest(pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    pack = dict(pack or build_launch_pack_v181())
    rows: List[Dict[str, Any]] = []
    for i, c in enumerate(pack["cards"], 1):
        rows.append({
            "asset_id": f"W{i:03d}", "kind": "word", "text": c["w"], "meaning_zh": c.get("zh", ""),
            "grade_band": c.get("band", ""), "planned_filename": f"audio/word/w{i:03d}.mp3",
            "status": "pending_own_recording_or_buyout_license", "bundled": False,
            "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
        })
        rows.append({
            "asset_id": f"S{i:03d}", "kind": "sentence", "text": c["ex"], "meaning_zh": c.get("ex_zh", ""),
            "grade_band": c.get("band", ""), "planned_filename": f"audio/sentence/s{i:03d}.mp3",
            "status": "pending_own_recording_or_buyout_license", "bundled": False,
            "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
        })
    return {
        "schema": AUDIO_MANIFEST_SCHEMA,
        "version": __version__,
        "rows": len(rows),
        "word_rows": len(pack["cards"]),
        "sentence_rows": len(pack["cards"]),
        "bundled_audio_files": 0,
        "items": rows,
        "policy": {
            "bundled_audio_files": 0,
            "engine": "device_speechSynthesis_only",
            "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
            "not_pronunciation_assessment": True,
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def build_learning_pack_v183() -> Dict[str, Any]:
    """构建 v1.83 离线学习包（供 HTML 应用与审计使用）。"""
    from .learning_loop_v182 import build_stage_pack_v182

    base = build_stage_pack_v182()
    return {
        "schema": PACK_SCHEMA_V183,
        "app_schema": APP_SCHEMA_V183,
        "version": __version__,
        "kind": "learning_engine_v183",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "calibrated": False,
        "not_official_curriculum": True,
        "boundary": BOUNDARY_V183,
        "stage_paths": base["stage_paths"],
        "stage_plans": base["stage_plans"],
        "listening_lab": base["listening_lab"],
        "phonics_support": base["phonics_support"],
        "writing_progression": base["writing_progression"],
        "capability_map": [dict(x) for x in STAGE_CAPABILITY_MAP],
        "entry_routes": [dict(x) for x in ENTRY_ROUTES],
        "placement": build_placement_test(),
        "review_policy": {"intervals_days": list(REVIEW_INTERVALS), "wrong_next_day": True,
                          "max_new_per_day": 5, "mastery_levels": ["未接触", "见过", "能辨认", "能拼写", "已掌握"]},
        "audio_manifest_summary": {"rows": 600, "word_rows": 300, "sentence_rows": 300, "bundled_audio_files": 0},
        "semantic_rubric": [dict(x) for x in SEMANTIC_RUBRIC],
    }