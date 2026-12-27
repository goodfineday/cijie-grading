"""v1.78 学习闭环引擎：把小升初衔接的 300 个核心实词组织成可执行的每日学习路径。

本模块提供的是产品层的最小学习闭环：
- 原创 300 词“小升初衔接”深度样板（从 junior_core 的教学 depth 词中按 GAI 由易到难选取）；
- 12 题 3 分钟启发式定级测（不是标准化考试，也不用于高利害决策）；
- 28 天学习计划（每日新词 + 1/3/7/14 天原创透明间隔复习）；
- 词卡：音标、释义、原创例句与中文译文、义项、短语、用法易错提示；
- 检索练习：中文释义四选一、例句完形四选一；
- 分级阅读：只选可解码性审计 ≥95% 的 G3/G4 原创短文；
- 周报：基于本地匿名作答记录生成薄弱词与掌握分布。

边界与诚实标注：
- 所有词条与短文内容均为本项目 AI 辅助原创并经规则校验，仍为 synthetic=true / human_review=false；
- 组卷、定级与复习规则是项目原创的透明启发式，不是经真人校准的 IRT/IRT 等心理测量模型；
- 不包含任何真实学生数据，不宣称学习效果已被真实试验验证。
"""
from __future__ import annotations

import csv
import json
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from .exporters import preset_word_list
from .sdk import lookup_word
from .teaching_tiers_v177 import classify_teaching_tier

LEARNING_LOOP_SCHEMA = "cijie-learning-loop-1.0"
LAUNCH_PACK_SCHEMA = "cijie-launch-pack-1.0"
LAUNCH_PLAN_SCHEMA = "cijie-launch-plan-1.0"
DIAGNOSTIC_SCHEMA = "cijie-diagnostic-1.0"
LAUNCH_PRESET = "junior_core"
LAUNCH_WORD_COUNT = 300
DIAGNOSTIC_ITEM_COUNT = 12
PLAN_REVIEW_OFFSETS = (1, 3, 7, 14)
PLAN_DAYS = 28
PLAN_DAILY_NEW = 8
GRADE_ORDER = {f"G{i}": i for i in range(1, 8)}
POS_ZH = {
    "noun": "名词", "verb": "动词", "adj": "形容词", "adv": "副词",
    "prep": "介词", "pron": "代词", "det": "限定词", "conj": "连词",
    "aux": "助动词", "modal": "情态动词", "art": "冠词", "num": "数词", "interj": "感叹词",
}

# 小升初产品样板的编辑排除表：只用于学习端选词，不改动词库。
# 原因分三类：疑似屈折形/同形词元数据（thought/found/lay 等）、文学书面/宗教历史词（sir/lord/chapter 等）、
# 对小学高年级至初一学生优先级较低的称呼或旧式表达。每一项都可由文档逐条审计。
LAUNCH_EXCLUDE_WORDS = frozenset({
    # 疑似屈折形或同形词：优先留在识别/回退层，不作为本样板的主讲实词
    "thought", "found", "lay", "felt", "used", "left", "means", "learned", "being", "saw",
    "rose", "spoke", "bit", "had", "was", "went", "came", "made", "took", "gave", "knew",
    "told", "said", "got", "ran", "sat", "stood", "kept", "held", "brought", "bought",
    "caught", "taught", "meant", "lost", "met", "paid", "sent", "spent", "built", "heard",
    "wrote", "born", "done", "gone", "seen", "known", "grown", "shown", "given", "taken",
    "spoken", "broken", "chosen", "driven", "eaten", "fallen", "forgotten", "hidden",
    "ridden", "risen", "shaken", "stolen", "worn", "torn", "sworn", "woken",
    # 文学/历史/宗教语境或旧式称呼：保留在词库，不让它们挤占小升初起步席位
    "sir", "lord", "fellow", "frank", "captain", "king", "wife", "church", "soul", "spirit",
    "chapter", "master", "lady", "dear", "honour", "honor", "humble", "servant", "manner",
    "gentleman", "miss", "poor", "fine", "grand",
    # 主题优先级较低或同形/歧义风险较高的词：保留在完整词库，仅不进入起步 300
    "maid", "queen", "folk", "barn", "pat", "bill", "chief", "pride", "vast", "firm",
    "self", "further",
})

# 词性配额：避免纯按 GAI 排序让名词占满整个学习包；合计 300。
LAUNCH_POS_QUOTAS = {"noun": 140, "verb": 90, "adj": 70}

_EXAMPLE_RE_CACHE: Dict[str, re.Pattern[str]] = {}


def _pkg_data_dir() -> Path:
    return Path(__file__).resolve().parent / "data"


def _load_lexicon_rows() -> Dict[str, Dict[str, str]]:
    path = _pkg_data_dir() / "cijie_lexicon.tsv"
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return {r["word"]: r for r in csv.DictReader(fh, delimiter="\t")}


def _topic_map() -> Dict[str, List[str]]:
    """话题索引只作为可选增益：根目录 data/ 存在时读取，安装包环境缺失时不强依赖。"""
    root = Path(__file__).resolve().parents[2]
    candidates = [root / "data" / "cijie_word_topics.tsv", _pkg_data_dir() / "cijie_word_topics.tsv"]
    for p in candidates:
        if p.exists():
            out: Dict[str, List[str]] = defaultdict(list)
            with p.open(encoding="utf-8-sig", newline="") as fh:
                for r in csv.DictReader(fh, delimiter="\t"):
                    if r["word"] not in out[r["word"]]:
                        out[r["word"]].append(r["topic"])
            return dict(out)
    return {}


def _as_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def select_launch_words(limit: int = LAUNCH_WORD_COUNT) -> List[Dict[str, Any]]:
    """选出小升初衔接学习端 300 词，按 GAI 由易到难、同 GAI 词频降序的稳定顺序。"""
    lex = _load_lexicon_rows()
    members = set(preset_word_list(LAUNCH_PRESET))
    by_pos: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for word in members:
        row = lex.get(word)
        if not row:
            continue
        if word in LAUNCH_EXCLUDE_WORDS:
            continue
        if str(row.get("content_flag", "none")).lower() in ("high", "medium"):
            continue
        tier = classify_teaching_tier(row)
        if tier["tier"] != "depth":
            continue
        gai = _as_float(row.get("gai"), 999.0)
        zipf = _as_float(row.get("zipf"), 0.0)
        grade = GRADE_ORDER.get(str(row.get("grade_band", "")), 9)
        by_pos[tier["pos"]].append({
            "word": word,
            "grade_band": row.get("grade_band", ""),
            "pos": tier["pos"],
            "gai": round(gai, 4),
            "zipf": round(zipf, 4),
            "entry_type": row.get("entry_type", "base"),
            "_priority": zipf - 0.15 * max(0, grade - 3),
        })
    picked: List[Dict[str, Any]] = []
    for pos, quota in LAUNCH_POS_QUOTAS.items():
        lst = sorted(by_pos.get(pos, []), key=lambda x: (-x["_priority"], x["gai"], x["word"]))
        picked.extend(lst[:quota])
    if len(picked) < limit:
        used = {x["word"] for x in picked}
        rest = [x for lst in by_pos.values() for x in lst if x["word"] not in used]
        rest.sort(key=lambda x: (-x["_priority"], x["gai"], x["word"]))
        picked.extend(rest[: max(0, int(limit) - len(picked))])
    for x in picked:
        x.pop("_priority", None)
    picked.sort(key=lambda x: (x["gai"], -x["zipf"], x["word"]))
    return picked[: max(0, int(limit))]


def _word_re(word: str) -> re.Pattern[str]:
    pat = _EXAMPLE_RE_CACHE.get(word)
    if pat is None:
        pat = re.compile(r"\b" + re.escape(word) + r"\b", re.IGNORECASE)
        _EXAMPLE_RE_CACHE[word] = pat
    return pat


def _make_options(correct: str, candidates: Sequence[str], *, count: int = 4, rng: random.Random) -> Optional[List[str]]:
    pool: List[str] = []
    seen = {correct.strip().casefold()}
    for c in candidates:
        c = str(c).strip()
        if not c or c.casefold() in seen:
            continue
        seen.add(c.casefold())
        pool.append(c)
    if len(pool) < count - 1:
        return None
    distractors = rng.sample(pool, count - 1)
    opts = [correct, *distractors]
    rng.shuffle(opts)
    return opts


def _build_one_card(seed: Mapping[str, Any], pool_rows: Sequence[Mapping[str, Any]], topic_map: Mapping[str, List[str]], rng: random.Random) -> Dict[str, Any]:
    word = seed["word"]
    x = lookup_word(word) or {}
    pos = str(x.get("pos", seed.get("pos", "")) or "")
    meaning = str(x.get("meaning_zh", "") or "").strip()
    example = str(x.get("example_original", "") or "").strip()
    example_zh = str(x.get("example_zh", "") or "").strip()
    if not (meaning and example and example_zh):
        raise ValueError(f"学习端选词缺少核心释义/例句/译文：{word}")

    same_pos = [r for r in pool_rows if r["word"] != word and r.get("pos") == pos and r.get("meaning_zh")]
    meaning_candidates = [str(r["meaning_zh"]) for r in same_pos]
    if len(set(meaning_candidates)) < 3:
        meaning_candidates = [str(r["meaning_zh"]) for r in pool_rows if r["word"] != word and r.get("meaning_zh")]
    m_opts = _make_options(meaning, meaning_candidates, count=4, rng=rng)
    if not m_opts:
        raise ValueError(f"无法为 {word!r} 生成四个不同释义选项")
    meaning_quiz = {
        "q": "选择最接近的中文意思",
        "opts": m_opts,
        "a": m_opts.index(meaning),
    }

    cloze_quiz = None
    m = _word_re(word).search(example)
    if m:
        blanked = example[: m.start()] + "______" + example[m.end():]
        word_cands = [
            r["word"] for r in same_pos
            if not _word_re(r["word"]).search(blanked)
        ]
        if len(word_cands) < 3:
            word_cands = [r["word"] for r in pool_rows if r["word"] != word and not _word_re(r["word"]).search(blanked)]
        c_opts = _make_options(word, word_cands, count=4, rng=rng)
        if c_opts:
            cloze_quiz = {
                "q": "选择最合适的词填入句子",
                "prompt": blanked,
                "opts": c_opts,
                "a": c_opts.index(word),
                "sentence": example,
                "sentence_zh": example_zh,
            }

    senses = [
        {
            "zh": s.get("meaning_zh", ""),
            "ex": s.get("example_original", ""),
            "ex_zh": s.get("example_zh", ""),
        }
        for s in (x.get("senses") or [])[:2]
        if s.get("meaning_zh") and s.get("example_original") and s.get("example_zh")
    ]
    phrases = [
        {
            "p": p.get("phrase", ""),
            "zh": p.get("meaning_zh", ""),
            "ex": p.get("example_original", ""),
            "ex_zh": p.get("example_zh", ""),
        }
        for p in (x.get("phrases") or [])[:2]
        if p.get("phrase") and p.get("meaning_zh") and p.get("example_original") and p.get("example_zh")
    ]
    usage = [
        {
            "c": u.get("collocation", ""),
            "zh": u.get("collocation_zh", ""),
            "tip": u.get("l1_pitfall_zh", ""),
            "ex": u.get("example_original", ""),
            "ex_zh": u.get("example_zh", ""),
        }
        for u in (x.get("usage_notes") or [])[:2]
        if u.get("collocation") and u.get("collocation_zh")
    ]
    if not usage:
        raise ValueError(f"学习端选词缺少用法提示：{word}")

    topics = list(topic_map.get(word, []))
    depth_complete = bool(senses or phrases) and bool(usage) and bool(meaning and example and example_zh) and cloze_quiz is not None
    return {
        "w": word,
        "ipa": x.get("ipa", ""),
        "pos": pos,
        "pos_zh": POS_ZH.get(pos, pos),
        "band": x.get("grade_band", seed.get("grade_band", "")),
        "gai": round(_as_float(x.get("gai"), seed.get("gai", 0.0)), 2),
        "zipf": round(_as_float(x.get("zipf"), seed.get("zipf", 0.0)), 3),
        "zh": meaning,
        "ex": example,
        "ex_zh": example_zh,
        "senses": senses,
        "phrases": phrases,
        "usage": usage,
        "themes": x.get("themes", "general"),
        "topics": topics,
        "quiz_m": meaning_quiz,
        "quiz_c": cloze_quiz,
        "depth_complete": depth_complete,
        "content_review_status": "ai_simulated_pass_pending_human",
        "content_human_reviewed": False,
    }


def build_launch_cards(limit: int = LAUNCH_WORD_COUNT, seed: int = 178) -> List[Dict[str, Any]]:
    """生成小升初衔接 300 张学习卡（含检索题选项）。"""
    selected = select_launch_words(limit=limit)
    lex = _load_lexicon_rows()
    pool_rows: List[Dict[str, Any]] = []
    for item in selected:
        row = lex.get(item["word"], {})
        x = lookup_word(item["word"]) or {}
        pool_rows.append({
            "word": item["word"],
            "pos": item["pos"],
            "meaning_zh": str(x.get("meaning_zh", row.get("meaning_zh", "")) or "").strip(),
        })
    if len(pool_rows) < 60:
        # 小样本调用（如 limit=1）时补充干扰项池；limit=300 时不会进入此分支，产物保持不变。
        have = {r["word"] for r in pool_rows}
        for w in sorted(lex):
            if w in have:
                continue
            x = lookup_word(w) or {}
            m = str(x.get("meaning_zh", "") or "").strip()
            if m:
                pool_rows.append({"word": w, "pos": str(x.get("pos", "") or ""), "meaning_zh": m})
            if len(pool_rows) >= 80:
                break
    topic_map = _topic_map()
    rng = random.Random(seed)
    return [_build_one_card(item, pool_rows, topic_map, rng) for item in selected]


def build_diagnostic_items(cards: Sequence[Mapping[str, Any]], *, count: int = DIAGNOSTIC_ITEM_COUNT,
                           seed: int = 178, bands: Sequence[str] = ("G2", "G3", "G4"),
                           exclude_words: Optional[Iterable[str]] = None) -> List[Dict[str, Any]]:
    """从学习卡池生成定级/前测题：G2–G4 均衡抽取，释义题与完形题交替。

    题目只是启发式起点判断，不是标准化测评；所有题目与选项均为项目内原创内容派生。
    """
    rng = random.Random(seed)
    excluded = {w.lower() for w in (exclude_words or [])}
    by_band: Dict[str, List[Mapping[str, Any]]] = {b: [] for b in bands}
    for c in cards:
        if c["w"] in excluded or not c.get("quiz_c"):
            continue
        if c.get("band") in by_band:
            by_band[c["band"]].append(c)
    # 先按学段均衡抽，再用剩余卡片补齐
    per_band: Dict[str, List[Mapping[str, Any]]] = {}
    for b in bands:
        lst = sorted(by_band[b], key=lambda c: (-int(c.get("zipf", 0) >= 4.6), c["w"]))
        rng.shuffle(lst)
        per_band[b] = lst
    picked: List[Mapping[str, Any]] = []
    used: set[str] = set()
    idx = 0
    while len(picked) < count:
        added = False
        for b in bands:
            if len(picked) >= count:
                break
            pool = [c for c in per_band[b] if c["w"] not in used]
            if not pool:
                continue
            c = pool[0]
            picked.append(c)
            used.add(c["w"])
            added = True
        if not added:
            break
    # 打乱学段呈现顺序，再交替出题型（用确定性种子）
    rng.shuffle(picked)
    items: List[Dict[str, Any]] = []
    for i, c in enumerate(picked[:count], start=1):
        use_cloze = (i % 2 == 1) and bool(c.get("quiz_c"))
        q = c["quiz_c"] if use_cloze else c["quiz_m"]
        if use_cloze:
            prompt = "选择最合适的词填入句子：" + q["prompt"]
            qtype = "cloze"
        else:
            prompt = f"“{c['w']}”最接近下面哪个意思？"
            qtype = "meaning"
        items.append({
            "id": f"d{i:02d}",
            "word": c["w"],
            "band": c["band"],
            "type": qtype,
            "prompt": prompt,
            "options": list(q["opts"]),
            "answerIndex": int(q["a"]),
            "answerText": q["opts"][q["a"]],
            "explain": f"{c['w']} /{c['ipa']}/ {c['pos_zh']}：{c['zh']}。例句：{c['ex']}（{c['ex_zh']}）",
            "example": c["ex"],
            "example_zh": c["ex_zh"],
        })
    return items


def score_diagnostic(answers: Sequence[Optional[int]], items: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """按定级题答案给出启发式定级结果；答案可为 None。"""
    total = len(items)
    score = 0
    band_correct: Dict[str, int] = defaultdict(int)
    band_total: Dict[str, int] = defaultdict(int)
    for i, item in enumerate(items):
        band = str(item.get("band", ""))
        band_total[band] += 1
        ans = answers[i] if i < len(answers) else None
        if ans is not None and int(ans) == int(item["answerIndex"]):
            score += 1
            band_correct[band] += 1
    ratio = (score / total) if total else 0.0
    if ratio < 0.4:
        key, label, start_band = "foundation", "基础起步", "G1"
        advice = "先从 G1–G2 的高频核心实词开始，每天 6–8 个新词，先跟读例句，再做释义检测。"
    elif ratio < 0.7:
        key, label, start_band = "bridge", "稳步衔接", "G2"
        advice = "从 G2 起点开始，重点关注义项与固定搭配，每天 8 个新词，复习优先。"
    else:
        key, label, start_band = "accelerate", "加速提升", "G3"
        advice = "从 G3 起点开始，直接进入小升初衔接核心词，重点补用法易错点和例句输出。"
    return {
        "schema": DIAGNOSTIC_SCHEMA,
        "score": score,
        "total": total,
        "percent": round(ratio * 100, 1),
        "level_key": key,
        "level_label": label,
        "start_band": start_band,
        "advice": advice,
        "by_band": {
            b: {"correct": band_correct.get(b, 0), "total": band_total.get(b, 0)}
            for b in sorted(band_total, key=lambda x: GRADE_ORDER.get(x, 99))
        },
        "disclaimer": "这是项目原创的 12 题启发式起点判断，不是标准化分级测试，也不用于考试、分班或任何高利害决策；结果可在计划页手动调整。",
        "synthetic": True,
        "human_review": False,
    }


def build_launch_plan(cards: Sequence[Mapping[str, Any]], *, start_band: str = "G1",
                      days: int = PLAN_DAYS, daily_new: int = PLAN_DAILY_NEW,
                      review_offsets: Sequence[int] = PLAN_REVIEW_OFFSETS) -> Dict[str, Any]:
    """按起始学段生成 28 天计划：GAI 升序新词 + 1/3/7/14 天透明间隔复习。"""
    if start_band not in GRADE_ORDER:
        raise ValueError(f"未知起始学段：{start_band!r}")
    if days < 1 or daily_new < 1:
        raise ValueError("days 与 daily_new 必须 >= 1")
    start_order = GRADE_ORDER[start_band]
    pool = [c for c in cards if GRADE_ORDER.get(str(c.get("band", "")), 99) >= start_order]
    pool.sort(key=lambda c: (_as_float(c.get("gai")), -_as_float(c.get("zipf")), str(c.get("w", ""))))
    pool = pool[: days * daily_new]
    new_by_day: Dict[int, List[str]] = {}
    review_map: Dict[int, List[str]] = {d: [] for d in range(1, days + 1)}
    for idx, c in enumerate(pool):
        intro_day = idx // daily_new + 1
        new_by_day.setdefault(intro_day, []).append(str(c["w"]))
        for off in review_offsets:
            due = intro_day + int(off)
            if due <= days:
                review_map[due].append(str(c["w"]))
    schedule: List[Dict[str, Any]] = []
    for day in range(1, days + 1):
        new_words = new_by_day.get(day, [])
        rev_words = review_map.get(day, [])
        schedule.append({
            "day": day,
            "new": new_words,
            "review": rev_words,
            "new_count": len(new_words),
            "review_count": len(rev_words),
        })
    return {
        "schema": LAUNCH_PLAN_SCHEMA,
        "version": __version__,
        "start_band": start_band,
        "days": days,
        "daily_new": daily_new,
        "review_offsets": list(review_offsets),
        "pool_total": len(pool),
        "introduced_total": len(pool),
        "review_events_total": sum(x["review_count"] for x in schedule),
        "schedule": schedule,
        "notes": [
            "排程规则是项目原创的透明间隔 1/3/7/14 天，不复制 Anki/FSRS/SM2 实现或数据。",
            "28 天计划只覆盖学习包中的前 days×daily_new 个新词；剩余词在下一轮计划继续。",
            "起始学段来自启发式定级测或用户手动选择，必须允许随时调整。",
        ],
    }


def _load_decodability_items() -> List[Dict[str, Any]]:
    root = Path(__file__).resolve().parents[2]
    path = root / "reports" / "v1.18" / "passage_decodability_v177.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    return list(data.get("items", []))


def select_reading_passages(limit_per_band: int = 3, bands: Sequence[str] = ("G3", "G4")) -> List[Dict[str, Any]]:
    """选出 G3/G4 各 3 篇在 v1.77 审计中可解码性 ≥95% 的原创短文（含译文与理解题）。"""
    from .passages import TEXTS
    by_id = {t["id"]: t for t in TEXTS}
    audit = _load_decodability_items()
    picked: List[Dict[str, Any]] = []
    for band in bands:
        items = [x for x in audit if x.get("grade_band") == band and float(x.get("own_band_coverage_pct", 0)) >= 95.0]
        items.sort(key=lambda x: (-float(x.get("own_band_coverage_pct", 0)), x.get("id", "")))
        count = 0
        for it in items:
            p = by_id.get(it["id"])
            if not p or not p.get("questions") or not p.get("zh"):
                continue
            picked.append({
                "id": p["id"],
                "band": p["grade_band"],
                "kind": p.get("kind", "reading"),
                "title": p["title"],
                "theme": p.get("theme", ""),
                "text": p["text"],
                "zh": p["zh"],
                "questions": p["questions"],
                "own_band_coverage_pct": round(float(it.get("own_band_coverage_pct", 0.0)), 2),
                "decodable_95": True,
            })
            count += 1
            if count >= limit_per_band:
                break
    return picked


def build_launch_pack(*, limit: int = LAUNCH_WORD_COUNT, seed: int = 178) -> Dict[str, Any]:
    """构建离线学习应用所需的完整数据对象。"""
    cards = build_launch_cards(limit=limit, seed=seed)
    diagnostic = build_diagnostic_items(cards, seed=seed)
    passages = select_reading_passages()
    if not cards:
        raise ValueError("学习包为空")
    return {
        "schema": LAUNCH_PACK_SCHEMA,
        "version": __version__,
        "app_schema": "cijie-learning-app-state-1.0",
        "preset": LAUNCH_PRESET,
        "launch_label": "小升初英语衔接 · 300 核心实词",
        "total_cards": len(cards),
        "diagnostic_items": len(diagnostic),
        "passage_count": len(passages),
        "plan_defaults": {"days": PLAN_DAYS, "daily_new": PLAN_DAILY_NEW, "review_offsets": list(PLAN_REVIEW_OFFSETS)},
        "synthetic": True,
        "human_review": False,
        "calibrated": False,
        "real_student_data": False,
        "content_review_status": "ai_simulated_pass_pending_human",
        "audio_policy": {
            "bundled_audio_files": 0,
            "runtime_speech": "browser_local_speech_synthesis",
            "note": "离线应用不附带任何第三方音频文件；朗读按钮调用设备浏览器/系统自带语音，仅作辅助。正式原创音频或买断录音尚待录制与授权归档。",
        },
        "boundary": "词条与短文为 AI 辅助原创并经规则校验，待真人复核；定级与排程为项目原创透明启发式，未经真人效度校准，不用于考试、分班或高利害决策。",
        "cards": cards,
        "diagnostic": diagnostic,
        "passages": passages,
    }


def pack_stats(pack: Mapping[str, Any]) -> Dict[str, Any]:
    cards = list(pack.get("cards", []))
    bands: Dict[str, int] = defaultdict(int)
    pos: Dict[str, int] = defaultdict(int)
    for c in cards:
        bands[str(c.get("band", ""))] += 1
        pos[str(c.get("pos", ""))] += 1
    return {
        "card_count": len(cards),
        "diagnostic_count": len(pack.get("diagnostic", [])),
        "passage_count": len(pack.get("passages", [])),
        "by_band": dict(sorted(bands.items())),
        "by_pos": dict(sorted(pos.items())),
        "with_sense": sum(1 for c in cards if c.get("senses")),
        "with_phrase": sum(1 for c in cards if c.get("phrases")),
        "with_usage": sum(1 for c in cards if c.get("usage")),
        "with_cloze_quiz": sum(1 for c in cards if c.get("quiz_c")),
        # basic：核心+译文+用法+检索+至少一层深度（义项或短语之一）；both：义项与短语两层都具备。
        "depth_basic_complete": sum(1 for c in cards if (c.get("senses") or c.get("phrases")) and c.get("usage") and c.get("quiz_m") and c.get("quiz_c")),
        "depth_basic_complete_pct": round(100.0 * sum(1 for c in cards if (c.get("senses") or c.get("phrases")) and c.get("usage") and c.get("quiz_m") and c.get("quiz_c")) / max(1, len(cards)), 2),
        "depth_both_complete": sum(1 for c in cards if c.get("senses") and c.get("phrases")),
        "depth_both_complete_pct": round(100.0 * sum(1 for c in cards if c.get("senses") and c.get("phrases")) / max(1, len(cards)), 2),
        "synthetic": True,
        "human_review": False,
    }


def build_depth_a_rows(pack: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """把学习包转成 300 词 A 级深度样板审计表，供报告与缺口追踪使用。"""
    rows: List[Dict[str, Any]] = []
    for i, c in enumerate(pack.get("cards", []), start=1):
        has_sense = bool(c.get("senses"))
        has_phrase = bool(c.get("phrases"))
        has_usage = bool(c.get("usage"))
        has_core = bool(c.get("zh") and c.get("ex") and c.get("ex_zh"))
        has_quiz = bool(c.get("quiz_m") and c.get("quiz_c"))
        missing: List[str] = []
        if not has_sense:
            missing.append("sense")
        if not has_phrase:
            missing.append("phrase")
        if not has_usage:
            missing.append("usage")
        if not has_core:
            missing.append("core")
        if not has_quiz:
            missing.append("cloze_quiz")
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
            "a_depth_complete": not missing,
            "missing_layers": ";".join(missing),
        })
    return rows


def render_pilot_form_items(cards: Sequence[Mapping[str, Any]], *, count: int = 20, seed: int = 7801,
                            exclude_words: Optional[Iterable[str]] = None) -> List[Dict[str, Any]]:
    """生成纸笔前测/后测题（默认 20 题），供真人试点工具包使用。

    前测与后测应使用不同种子，题目与诊断测部分重叠是正常的；这里只负责组卷。
    """
    return build_diagnostic_items(cards, count=count, seed=seed, bands=("G1", "G2", "G3", "G4"), exclude_words=exclude_words)


def markdown_pilot_form(items: Sequence[Mapping[str, Any]], title: str, *, answer_key: bool = False) -> str:
    lines = [f"# {title}", "", "匿名编号：____________　　日期：____________　　用时：______ 分钟", ""]
    lines += ["> 说明：本卷用于匿名教学试点前后测，不作为考试成绩或任何高利害评价。题目为项目原创/AI 辅助原创内容。", ""]
    for i, it in enumerate(items, start=1):
        lines.append(f"**{i}. {it['prompt']}**")
        for j, opt in enumerate(it["options"]):
            lines.append(f"- {chr(65 + j)}. {opt}")
        lines.append("")
    if answer_key:
        lines += ["---", "", "## 参考答案（教师用）", ""]
        lines += [f"{i}. {chr(65 + it['answerIndex'])}（{it['answerText']}）" for i, it in enumerate(items, start=1)]
        lines.append("")
    return "\n".join(lines)


def build_learner_summary(history: Sequence[Mapping[str, Any]], *, week_days: int = 7) -> Dict[str, Any]:
    """从匿名作答历史计算周报摘要（纯函数，便于单元测试与 CLI 复用）。"""
    recent = list(history)[-max(0, int(week_days)) * 50:]
    total = len(recent)
    correct = sum(1 for h in recent if int(h.get("correct", 0)) == 1)
    by_day: Dict[str, Dict[str, int]] = {}
    weak: Dict[str, Dict[str, int]] = {}
    for h in recent:
        d = str(h.get("date", ""))
        w = str(h.get("word", ""))
        if not d or not w:
            continue
        day = by_day.setdefault(d, {"attempts": 0, "correct": 0})
        day["attempts"] += 1
        if int(h.get("correct", 0)) == 1:
            day["correct"] += 1
        wk = weak.setdefault(w, {"attempts": 0, "wrong": 0})
        wk["attempts"] += 1
        if int(h.get("correct", 0)) != 1:
            wk["wrong"] += 1
    weak_rows = [
        {"word": w, "attempts": v["attempts"], "wrong": v["wrong"], "accuracy": round(100.0 * (v["attempts"] - v["wrong"]) / v["attempts"], 1)}
        for w, v in weak.items() if v["wrong"] > 0
    ]
    weak_rows.sort(key=lambda x: (-x["wrong"], x["accuracy"], x["word"]))
    return {
        "schema": "cijie-weekly-report-1.0",
        "attempts": total,
        "correct": correct,
        "accuracy_pct": round(100.0 * correct / total, 1) if total else 0.0,
        "active_days": len(by_day),
        "by_day": {d: by_day[d] for d in sorted(by_day)},
        "weak_words": weak_rows[:10],
        "synthetic": False,
        "note": "统计对象仅为本地匿名作答记录；不包含姓名、手机号、邮箱或任何第三方账号信息。",
    }