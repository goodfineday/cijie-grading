# -*- coding: utf-8 -*-
"""词阶 CiJie v1.86 学习闭环 3.0：词境读本对齐、四维掌握度、学段化每日计划与产出反馈。

本版在 v1.85 课程连续性（核心 1,800 + 进阶 1,400 = 3,200 词 / 128 周）之上做增量升级，
不改写 v1.85 模块与冻结产物：
- 128 周各生成一篇独立的「词境读本」：由本周 25 个目标词的原创语境句按 5 个学习日分组组成，
  每个目标词至少复现 1 次；原分级故事保留为 `extension_passage`（拓展故事阅读）；
- 阅读画像改用精确目标词命中 + 词形还原后的已知词覆盖（不再用 startswith 误算）；
- 四维掌握度：认读 / 听辨 / 拼写 / 运用；每日计划按学段限时并区分核心任务与选做任务；
- 每学段 4 个语法—功能板块，每周附句型任务；写作与口语提供量表与规则反馈（不是评分）；
- 音频清单加入 128 篇读本朗读脚本（共 6,528 行，仍 0 个随包音频）；
- 全部仍为 synthetic=true / human_review=false，真实学生数据 0，不宣称提分或绝对零法律风险。
"""
from __future__ import annotations

import copy
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from . import learning_loop_v184 as v184
from . import learning_loop_v185 as v185
from .lemmatize import candidate_lemmas

PACK_SCHEMA_V186 = "cijie-learning-pack-v186-1.0"
APP_SCHEMA_V186 = "cijie-learning-app-v186-1.0"
COURSE_SCHEMA_V186 = "cijie-stage-course-v186-1.0"
READING_SCHEMA_V186 = "cijie-weekly-reader-v186-1.0"
READABILITY_SCHEMA_V186 = "cijie-readability-v186-1.0"
MASTERY_SCHEMA_V186 = "cijie-mastery-profile-v186-1.0"
LEARNER_SCHEMA_V186 = "cijie-learning-state-v186-1.0"
LEARNER_SUMMARY_SCHEMA_V186 = "cijie-learner-summary-v186-1.0"
DAILY_PLAN_SCHEMA_V186 = "cijie-daily-plan-v186-1.0"
PARENT_SUMMARY_SCHEMA_V186 = "cijie-parent-summary-v186-1.0"
TEACHER_CLASS_SCHEMA_V186 = "cijie-teacher-class-report-v186-1.0"
AUDIO_MANIFEST_SCHEMA_V186 = "cijie-audio-manifest-v186-1.0"
WRITING_RUBRIC_SCHEMA_V186 = "cijie-writing-rubric-v186-1.0"
SPEAKING_RUBRIC_SCHEMA_V186 = "cijie-speaking-rubric-v186-1.0"
GRAMMAR_SCOPE_SCHEMA_V186 = "cijie-grammar-scope-v186-1.0"
READER_AUDIT_SCHEMA_V186 = "cijie-reader-audit-v186-1.0"

TRACK_ORDER_V186 = v185.TRACK_ORDER_V185
STAGE_ORDER_V186 = v184.STAGE_ORDER_V184
SKILL_DIMENSIONS_V186 = ("recognize", "listen", "spell", "use")
SKILL_NAMES_ZH_V186 = {"recognize": "认读", "listen": "听辨", "spell": "拼写", "use": "运用"}
SKILL_LEVEL_LABELS_V186 = ("未接触", "见过", "能辨认", "能拼写", "能运用")
MODE_TO_SKILL_V186 = {
    "word_to_meaning": "recognize", "meaning_to_word": "recognize", "meaning": "recognize",
    "listen_word": "listen", "listen_meaning": "listen", "listening": "listen",
    "dictation": "spell", "spelling": "spell", "spelling_word": "spell",
    "sentence_gap": "use", "sentence_cloze": "use", "context": "use", "translation": "use",
    "production": "use", "writing": "use", "grammar": "use", "language_focus": "use",
    "speaking": "use", "shadow": "use", "shadowing": "use",
}

# 学段每日计划：核心任务控制在建议时长内；其余任务列为选做，避免低年级一次面对 11 类任务。
STAGE_TASK_PLAN_V186: Dict[str, Dict[str, Any]] = {
    "primary_low": {"minutes": 10, "core": ["review_due", "new_words", "reading", "speaking_shadow"],
                    "optional": ["warmup", "sentence_cloze", "output"]},
    "primary_mid": {"minutes": 12, "core": ["review_due", "warmup", "new_words", "reading", "speaking_shadow"],
                    "optional": ["dictation", "sentence_cloze", "output"]},
    "primary_high": {"minutes": 15, "core": ["review_due", "new_words", "dictation", "reading", "sentence_cloze"],
                     "optional": ["language_focus", "speaking_shadow", "output"]},
    "bridge": {"minutes": 18, "core": ["review_due", "weak_words", "new_words", "reading", "sentence_cloze", "language_focus"],
               "optional": ["dictation", "reading_questions", "output", "speaking_shadow"]},
    "junior": {"minutes": 20, "core": ["review_due", "weak_words", "new_words", "reading", "reading_questions", "sentence_cloze", "output"],
               "optional": ["dictation", "language_focus", "speaking_shadow"]},
    "senior": {"minutes": 25, "core": ["review_due", "weak_words", "new_words", "reading_questions", "sentence_cloze", "language_focus", "output"],
               "optional": ["dictation", "reading", "speaking_shadow"]},
}
TASK_MINUTES_V186 = {
    "review_due": 2, "weak_words": 2, "warmup": 1, "new_words": 3, "dictation": 2,
    "reading": 3, "language_focus": 2, "output": 4, "reading_questions": 2,
    "sentence_cloze": 2, "speaking_shadow": 2,
}

# 每学段 4 个语法—功能板块；核心 12 周与进阶 4/12 周按周次映射到板块。
GRAMMAR_SCOPE_V186: Dict[str, List[Dict[str, Any]]] = {
    "primary_low": [
        {"function_zh": "问候与介绍", "patterns": ["Hello, I'm ...", "This is ..."], "grammar_zh": "be 动词 am/is/are 与物主代词 my/your"},
        {"function_zh": "家庭与物品", "patterns": ["This is my ...", "I have ..."], "grammar_zh": "名词单复数与 have/has"},
        {"function_zh": "颜色、动作与喜好", "patterns": ["It is ...", "I like ...", "I can ..."], "grammar_zh": "一般现在时与情态动词 can"},
        {"function_zh": "日常与感受", "patterns": ["I often ...", "I feel ..."], "grammar_zh": "一般现在时与形容词"},
    ],
    "primary_mid": [
        {"function_zh": "自我介绍与朋友", "patterns": ["He/She is ...", "We are ..."], "grammar_zh": "be 动词与人称代词"},
        {"function_zh": "学校与日常活动", "patterns": ["There is/are ...", "We ... every day"], "grammar_zh": "there be 与一般现在时"},
        {"function_zh": "食物与喜好", "patterns": ["I would like ...", "Do you like ...?"], "grammar_zh": "一般疑问句与 like + doing"},
        {"function_zh": "周末与计划", "patterns": ["We are going to ...", "I want to ..."], "grammar_zh": "一般将来时 be going to 与 want to"},
    ],
    "primary_high": [
        {"function_zh": "校园生活", "patterns": ["We are going to ...", "Our class ..."], "grammar_zh": "一般将来时与现在进行时"},
        {"function_zh": "规则与习惯", "patterns": ["You must ...", "We should ..."], "grammar_zh": "情态动词 must/should 与频率副词"},
        {"function_zh": "故事与经历", "patterns": ["Last week, we ...", "While ..."], "grammar_zh": "一般过去时与 when/while"},
        {"function_zh": "比较与计划", "patterns": ["... is better than ...", "If ..., we will ..."], "grammar_zh": "比较级与 if 条件句"},
    ],
    "bridge": [
        {"function_zh": "学习与方法", "patterns": ["It is important to ...", "I find it ... to ..."], "grammar_zh": "it 形式主语与动词不定式"},
        {"function_zh": "旅行与经历", "patterns": ["Have you ever ...?", "I have been to ..."], "grammar_zh": "现在完成时"},
        {"function_zh": "环境与责任", "patterns": ["We should ... so that ...", "If we ..., ..."], "grammar_zh": "状语从句与情态动词"},
        {"function_zh": "未来与职业", "patterns": ["I want to be ... because ...", "By 2030, ..."], "grammar_zh": "原因状语从句与将来表达"},
    ],
    "junior": [
        {"function_zh": "自我管理与情绪", "patterns": ["It is ... that ...", "I was so ... that ..."], "grammar_zh": "宾语从句与 so...that"},
        {"function_zh": "人际关系", "patterns": ["... is what ...", "The more ..., the more ..."], "grammar_zh": "名词性从句与比较结构"},
        {"function_zh": "社会与科技", "patterns": ["... has changed ...", "Not only ..., but also ..."], "grammar_zh": "现在完成时与并列结构"},
        {"function_zh": "观点与论证", "patterns": ["Some people believe that ...", "Although ..., ..."], "grammar_zh": "让步状语从句与被动语态"},
    ],
    "senior": [
        {"function_zh": "学习与认知", "patterns": ["It is widely believed that ...", "What matters is ..."], "grammar_zh": "主语从句与表语从句"},
        {"function_zh": "社会与责任", "patterns": ["... plays a vital role in ...", "Only by ... can we ..."], "grammar_zh": "非谓语动词与倒装"},
        {"function_zh": "科技与未来", "patterns": ["... is likely to ...", "As ... develops, ..."], "grammar_zh": "定语从句与非限制性定语从句"},
        {"function_zh": "文化与发展", "patterns": ["Not only does ..., but ...", "It is ... that ..."], "grammar_zh": "强调句与高级衔接"},
    ],
}

WRITING_CONNECTORS_V186 = (
    "and", "but", "because", "so", "then", "first", "second", "finally", "however", "although",
    "when", "while", "if", "also", "after", "before", "that", "which", "for example", "in addition",
)


def _data_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "course_depth_supplement_v185.tsv"


def _tokens(text: str) -> List[str]:
    return [t.lower() for t in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", str(text or ""))]


def _matches_target(token: str, target_set: set) -> bool:
    if token in target_set:
        return True
    return any(c in target_set for c in candidate_lemmas(token))


def _is_known(token: str, lex_set: set) -> bool:
    if token in lex_set:
        return True
    return any(c in lex_set for c in candidate_lemmas(token))


# ---------------------------------------------------------------------------
# 词境读本：25 个目标词原创语境句，按 5 个学习日分组
# ---------------------------------------------------------------------------

def _build_weekly_reader_v186(stage: str, track: str, week_no: int, theme: str,
                              target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]],
                              old_passage: Mapping[str, Any]) -> Dict[str, Any]:
    sentences: List[str] = []
    zh_parts: List[str] = []
    questions: List[Dict[str, str]] = []
    for idx, w in enumerate(target_words):
        card = cards_by_word.get(w) or {}
        ex = str(card.get("ex") or "").strip()
        ex_zh = str(card.get("ex_zh") or "").strip()
        if not ex:
            ex = f"The word {w} appears in this week's reader."
        sentences.append(ex)
        if ex_zh:
            zh_parts.append(ex_zh)
        if idx in (0, 5, 10, 15, 20):
            questions.append({
                "q": f"Find the sentence with “{w}” in the reader. Read it aloud and explain its meaning in Chinese.",
                "answer": f"{ex}（{ex_zh}）" if ex_zh else ex,
            })
    # 每 5 句一个学习日，段落之间用空行；文本保持单空格分句，便于应用显示与朗读。
    paragraphs = [" ".join(sentences[i:i + 5]) for i in range(0, len(sentences), 5)]
    text = "\n\n".join(paragraphs)
    title = f"Week {week_no} Word Scenes"
    return {
        "id": f"wr186_{stage}_{track}_w{week_no:02d}",
        "title": title,
        "grade_band": (old_passage or {}).get("grade_band") or "G1",
        "theme": theme,
        "genre": "word_scenes_reader",
        "schema": READING_SCHEMA_V186,
        "text": text,
        "zh": " ".join(zh_parts),
        "questions": questions,
        "target_words": list(target_words),
        "paragraphs": len(paragraphs),
        "source": "cijie_original_example_sentences_v186",
        "cohesion_note": "由本周 25 个目标词的原创语境句按 5 个学习日分组组成，用于目标词在语境中复现；不是连续叙事故事。",
        "synthetic": True, "human_review": False,
    }


def _reader_metrics_v186(passage: Mapping[str, Any], target_words: Sequence[str], lex_set: set) -> Dict[str, Any]:
    text = str(passage.get("text") or "")
    toks = _tokens(text)
    target = [str(w).lower() for w in target_words]
    target_set = set(target)
    hits = {w for w in target_set if any(_matches_target(t, {w}) for t in toks)}
    target_token_count = sum(1 for t in toks if _matches_target(t, target_set))
    known = sum(1 for t in toks if _is_known(t, lex_set))
    exact_lex = sum(1 for t in toks if t in lex_set)
    sents = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    wc = len(toks)
    return {
        "passage_id": passage.get("id"),
        "title": passage.get("title"),
        "grade_band": passage.get("grade_band"),
        "genre": passage.get("genre", "word_scenes_reader"),
        "word_count": wc,
        "unique_words": len(set(toks)),
        "sentence_count": max(1, len(sents)),
        "avg_sentence_len": round(wc / max(1, len(sents)), 1),
        "in_lexicon_token_ratio": round(exact_lex / wc, 3) if wc else 0.0,
        "known_word_coverage": round(known / wc, 3) if wc else 0.0,
        "out_of_lexicon_token_ratio": round(1 - known / wc, 3) if wc else 0.0,
        "target_word_count": len(target_set),
        "target_word_hits": len(hits),
        "target_word_coverage": round(len(hits) / len(target_set), 3) if target_set else 0.0,
        "target_token_count": target_token_count,
        "target_token_density": round(target_token_count / wc, 3) if wc else 0.0,
        "targets_missing": sorted(target_set - hits),
        "low_target_coverage": (len(hits) / len(target_set) < 0.9) if target_set else True,
        "low_known_coverage": (known / wc < 0.95) if wc else True,
    }


def _word_tiers_v186(stage: str, target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    productive_n = 12 if stage in ("primary_low", "primary_mid") else 15
    ranked = sorted(target_words, key=lambda w: (-float((cards_by_word.get(w) or {}).get("zipf") or 0.0), str(w)))
    return {"productive": ranked[:productive_n], "receptive": ranked[productive_n:],
            "note": f"输出词 {min(productive_n, len(ranked))} 个要求拼写/运用；认读词 {max(0, len(ranked) - productive_n)} 个先做到认读与听辨。"}


def _grammar_block_v186(stage: str, week_no: int, weeks_total: int) -> Dict[str, Any]:
    blocks = GRAMMAR_SCOPE_V186[stage]
    idx = min(len(blocks) - 1, max(0, int((week_no - 1) * len(blocks) / max(1, weeks_total))))
    b = copy.deepcopy(blocks[idx])
    b["block"] = idx + 1
    b["patterns"] = list(b["patterns"])
    b["pattern_task"] = "用本周句型 " + " / ".join(b["patterns"]) + " 说或写 3 句，至少使用 3 个本周目标词。"
    b["schema"] = GRAMMAR_SCOPE_SCHEMA_V186
    return b


def _patch_pack_v186(code: str, pack: Mapping[str, Any], track: str) -> Dict[str, Any]:
    p = copy.deepcopy(dict(pack))
    p["schema"] = COURSE_SCHEMA_V186
    p["version"] = __version__
    p["track"] = track
    cards_by_word = {str(c["w"]): c for c in p["cards"]}
    lex_set = set(v184._lexicon_by_word().keys())
    weeks = p.get("weeks") or []
    for wk in weeks:
        week_no = int(wk["week"])
        target = list(wk.get("target_words") or [])
        old_story = copy.deepcopy(wk.get("passage") or {})
        reader = _build_weekly_reader_v186(code, track, week_no, str(wk.get("theme") or ""), target, cards_by_word, old_story)
        wk["passage"] = reader
        wk["extension_passage"] = old_story
        wk["extension_reading_mode"] = "revisit_core_passage" if track == "advanced" else "original_story_reading"
        wk["reading_mode"] = "word_scenes_reader"
        tiers = _word_tiers_v186(code, target, cards_by_word)
        wk["word_tiers"] = tiers
        wk["grammar_scope"] = _grammar_block_v186(code, week_no, len(weeks))
        wk["readability"] = _reader_metrics_v186(reader, target, lex_set)
        if track == "advanced":
            wk["reading_mode"] = "word_scenes_reader"
    for c in p["cards"]:
        w = str(c.get("w"))
        for wk in weeks:
            tiers = wk.get("word_tiers") or {}
            if w in (tiers.get("productive") or []):
                c["tier"] = "productive"
            elif w in (tiers.get("receptive") or []):
                c["tier"] = "receptive"
    if "next_track_hint" in p and track == "advanced":
        p["next_track_hint"] = "完成进阶包后，回到课程地图按本学段拓展词表继续阅读；每周词境读本可反复朗读用于复习。"
    p["synthetic"] = True
    p["human_review"] = False
    p["real_student_data"] = False
    p["not_official_curriculum"] = True
    return p


@lru_cache(maxsize=1)
def _build_all_packs_v186() -> Dict[str, Dict[str, Any]]:
    core185 = v185.build_course_packs_v185()
    adv185 = v185.build_advanced_packs_v185()
    core = {code: _patch_pack_v186(code, core185[code], "core") for code in STAGE_ORDER_V186}
    adv = {code: _patch_pack_v186(code, adv185[code], "advanced") for code in STAGE_ORDER_V186}
    return {"core": core, "advanced": adv}


def build_course_packs_v186() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v186()["core"])


def build_advanced_packs_v186() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v186()["advanced"])


def build_stage_course_pack_v186(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V186:
        stage = "primary_high"
    if track not in TRACK_ORDER_V186:
        track = "core"
    return copy.deepcopy(_build_all_packs_v186()[track][stage])


def build_course_map_v186(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v186()
    adv = advanced or build_advanced_packs_v186()
    cm = v185.build_course_map_v185(core, adv)
    cm["schema"] = "cijie-course-map-v186-1.0"
    cm["version"] = __version__
    for s in cm["stages"]:
        s["route"] = ["core", "advanced", "extension_reading"]
        s["weekly_reader_rows"] = s["core_weeks"] + s["advanced_weeks"]
        s["advanced_depth"] = adv[s["stage"]]["stats"]
    cm["totals"]["weekly_reader_rows"] = cm["totals"]["total_weeks"]
    cm["totals"]["unique_weekly_readers"] = cm["totals"]["total_weeks"]
    cm["boundary"] = ("课程地图为项目原创课程连续性设计，不是官方课标或教材目录；"
                      "128 周各配独立词境读本（25 个目标词原创语境句），原分级故事保留为拓展故事阅读。")
    return cm


def build_grammar_scope_v186() -> Dict[str, Any]:
    stages: Dict[str, Any] = {}
    for code in STAGE_ORDER_V186:
        blocks = []
        for i, b in enumerate(GRAMMAR_SCOPE_V186[code], 1):
            item = copy.deepcopy(b)
            item["block"] = i
            item["patterns"] = list(item["patterns"])
            item["pattern_task"] = "用本周句型 " + " / ".join(item["patterns"]) + " 说或写 3 句，至少使用 3 个本周目标词。"
            item["schema"] = GRAMMAR_SCOPE_SCHEMA_V186
            blocks.append(item)
        stages[code] = blocks
    return {
        "schema": GRAMMAR_SCOPE_SCHEMA_V186, "version": __version__,
        "stages": stages,
        "blocks_per_stage": 4, "total_blocks": 24,
        "synthetic": True, "human_review": False,
        "boundary": "句型与语法板块为项目原创学段功能梯度，不是官方课标语法条目；每周句型任务为输出提示，不自动评分。",
    }


# ---------------------------------------------------------------------------
# 阅读画像、读本审计与音频清单（含 128 篇朗读脚本）
# ---------------------------------------------------------------------------

def audit_readability_v186(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                           advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v186()
    adv = advanced or build_advanced_packs_v186()
    rows: List[Dict[str, Any]] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_V186:
            for wk in collection[code]["weeks"]:
                m = copy.deepcopy(wk.get("readability") or {})
                m.update({"stage": code, "track": track, "week": wk.get("week"),
                          "reading_mode": wk.get("reading_mode", "word_scenes_reader")})
                rows.append(m)
    n = len(rows) or 1
    cov = [r.get("target_word_coverage", 0.0) for r in rows]
    dens = [r.get("target_token_density", 0.0) for r in rows]
    known = [r.get("known_word_coverage", 0.0) for r in rows]
    wc = [r.get("word_count", 0) for r in rows]
    return {
        "schema": READABILITY_SCHEMA_V186, "version": __version__,
        "passages": len(rows), "core_passages": sum(1 for r in rows if r["track"] == "core"),
        "advanced_passages": sum(1 for r in rows if r["track"] == "advanced"),
        "unique_passage_ids": len({r.get("passage_id") for r in rows}),
        "avg_target_word_coverage": round(sum(cov) / n, 3),
        "min_target_word_coverage": round(min(cov) if cov else 0.0, 3),
        "avg_target_token_density": round(sum(dens) / n, 3),
        "avg_known_word_coverage": round(sum(known) / n, 3),
        "min_known_word_coverage": round(min(known) if known else 0.0, 3),
        "avg_word_count": round(sum(wc) / n, 1),
        "min_word_count": min(wc) if wc else 0,
        "max_word_count": max(wc) if wc else 0,
        "low_target_coverage_rows": sum(1 for r in rows if r.get("low_target_coverage")),
        "low_known_coverage_rows": sum(1 for r in rows if r.get("low_known_coverage")),
        "rows": rows,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "note": ("词境读本由本周目标词的原创语境句组成，目标词覆盖率与已知词覆盖率是文本工程指标；"
                 "不等于真实学生的可解码性测量，也不代表连续叙事阅读能力。"),
    }


def precheck_weekly_readers_v186(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                                 advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v186()
    adv = advanced or build_advanced_packs_v186()
    issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_V186:
            for wk in collection[code]["weeks"]:
                ps = wk.get("passage") or {}
                rd = wk.get("readability") or {}
                ids.append(str(ps.get("id")))
                if rd.get("target_word_hits") != 25 or rd.get("target_word_count") != 25:
                    issues.append({"id": ps.get("id"), "issue": "target_hits_not_25", "value": rd.get("target_word_hits")})
                if rd.get("known_word_coverage", 0.0) < 0.95:
                    issues.append({"id": ps.get("id"), "issue": "low_known_coverage", "value": rd.get("known_word_coverage")})
                if len(ps.get("questions") or []) < 5:
                    issues.append({"id": ps.get("id"), "issue": "questions_lt_5"})
                if "……" in str(ps.get("text") or ""):
                    issues.append({"id": ps.get("id"), "issue": "ellipsis_placeholder"})
    dup = len(ids) - len(set(ids))
    if dup:
        issues.append({"issue": "duplicate_reader_ids", "count": dup})
    return {
        "schema": READER_AUDIT_SCHEMA_V186, "version": __version__,
        "readers": len(ids), "unique_ids": len(set(ids)), "flagged": len(issues), "issues": issues,
        "passed": not issues, "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "读本审计只检查目标词覆盖、篇幅、问题数量与 ID 唯一性，不判断文学自然度或教学适切性。",
    }


def build_audio_manifest_v186(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                              advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v186()
    adv = advanced or build_advanced_packs_v186()
    base = v185.build_audio_manifest_v185(core, adv)
    items = list(base["items"])
    n = 0
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_V186:
            for wk in collection[code]["weeks"]:
                n += 1
                ps = wk.get("passage") or {}
                items.append({
                    "asset_id": f"P{n:04d}", "stage": code, "track": track, "kind": "passage",
                    "text": str(ps.get("text") or ""), "meaning_zh": str(ps.get("zh") or ""),
                    "grade_band": ps.get("grade_band", ""), "week": wk.get("week"),
                    "planned_filename": f"audio/passage/{ps.get('id')}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    word_rows = sum(1 for x in items if x["kind"] == "word")
    sent_rows = sum(1 for x in items if x["kind"] == "sentence")
    passage_rows = sum(1 for x in items if x["kind"] == "passage")
    return {
        "schema": AUDIO_MANIFEST_SCHEMA_V186, "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "passage_rows": passage_rows,
        "bundled_audio_files": 0, "items": items,
        "stages": list(STAGE_ORDER_V186), "tracks": list(TRACK_ORDER_V186),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


# ---------------------------------------------------------------------------
# 四维掌握度：认读 / 听辨 / 拼写 / 运用
# ---------------------------------------------------------------------------

def _skill_dim_for_mode(mode: str) -> str:
    return MODE_TO_SKILL_V186.get(str(mode or "").lower(), "use")


def _skill_level(rec: Mapping[str, Any]) -> int:
    att = int(rec.get("attempts") or 0)
    cor = int(rec.get("correct") or 0)
    streak = int(rec.get("streak") or 0)
    if not att:
        return 0
    acc = cor / att
    if att >= 4 and acc >= 0.9 and streak >= 3:
        return 4
    if att >= 3 and acc >= 0.75 and streak >= 2:
        return 3
    if att >= 2 and acc >= 0.5:
        return 2
    return 1


def new_learning_state_v186(stage: str = "primary_high", week: int = 1, track: str = "core") -> Dict[str, Any]:
    st = v185.new_learning_state_v185(stage, week, track)
    st["schema"] = LEARNER_SCHEMA_V186
    st["version"] = __version__
    st["skill_mastery"] = {}
    st["weekly_checks"] = {}
    return st


def _ensure_state_v186(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v185._ensure_state_v185(state)
    st["schema"] = LEARNER_SCHEMA_V186
    st["version"] = __version__
    if not isinstance(st.get("skill_mastery"), dict):
        st["skill_mastery"] = {}
    if not isinstance(st.get("weekly_checks"), dict):
        st["weekly_checks"] = {}
    return st


def record_practice_v186(state: Optional[Mapping[str, Any]], word: str, correct: bool, mode: str = "dictation",
                         date: Optional[str] = None, rating: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v186(state)
    nxt = v185.record_practice_v185(st, word, correct, mode, date, rating=rating)
    nxt["schema"] = LEARNER_SCHEMA_V186
    nxt["version"] = __version__
    if not isinstance(nxt.get("skill_mastery"), dict):
        nxt["skill_mastery"] = {}
    w = v184._norm(word)
    dim = _skill_dim_for_mode(mode)
    prof = nxt["skill_mastery"].setdefault(w, {d: {"attempts": 0, "correct": 0, "streak": 0, "level": 0, "last_mode": ""} for d in SKILL_DIMENSIONS_V186})
    rec = prof.setdefault(dim, {"attempts": 0, "correct": 0, "streak": 0, "level": 0, "last_mode": ""})
    rec["attempts"] = int(rec.get("attempts") or 0) + 1
    if correct:
        rec["correct"] = int(rec.get("correct") or 0) + 1
        rec["streak"] = int(rec.get("streak") or 0) + 1
    else:
        rec["streak"] = 0
    rec["last_mode"] = str(mode)
    rec["level"] = _skill_level(rec)
    rec["updated"] = v184._today(date)
    # 同步写入卡片，便于前端与导出记录向后兼容地看到四维等级
    card = (nxt.get("cards") or {}).get(w)
    if isinstance(card, dict):
        card.setdefault("skill_levels", {})[dim] = rec["level"]
    return _ensure_state_v186(nxt)


def build_mastery_profile_v186(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = _ensure_state_v186(state)
    sm = st.get("skill_mastery") or {}
    words = []
    counts = {d: {i: 0 for i in range(5)} for d in SKILL_DIMENSIONS_V186}
    for w in sorted(sm):
        prof = sm[w]
        levels = {}
        for d in SKILL_DIMENSIONS_V186:
            rec = prof.get(d) or {}
            lv = int(rec.get("level") or _skill_level(rec))
            levels[d] = lv
            counts[d][lv] += 1
        weakest = min(SKILL_DIMENSIONS_V186, key=lambda d: (levels[d], SKILL_DIMENSIONS_V186.index(d)))
        words.append({"word": w, "levels": levels, "weakest": weakest,
                      "weakest_name_zh": SKILL_NAMES_ZH_V186[weakest]})
    return {
        "schema": MASTERY_SCHEMA_V186, "version": __version__,
        "words_profiled": len(words), "level_counts": counts,
        "words": words,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "四维等级由本机练习记录按规则计算，只反映练习表现，不是心理测量或能力认证。",
    }


def summarize_learning_state_v186(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                                  pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v186(state)
    s = v185.summarize_learning_state_v185(st, date, pack=pack)
    s["schema"] = LEARNER_SUMMARY_SCHEMA_V186
    s["version"] = __version__
    prof = build_mastery_profile_v186(st)
    s["four_dimensional"] = {k: prof[k] for k in ("schema", "words_profiled", "level_counts")}
    weakest_counts = {d: 0 for d in SKILL_DIMENSIONS_V186}
    for row in prof["words"]:
        weakest_counts[row["weakest"]] += 1
    s["four_dimensional"]["weakest_counts"] = weakest_counts
    s["four_dimensional"]["weakest_names_zh"] = {SKILL_NAMES_ZH_V186[d]: c for d, c in weakest_counts.items()}
    s["four_dimensional"]["words"] = [w for w in prof["words"] if min(w["levels"].values()) < 3][:20]
    return s


def build_daily_plan_v186(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                          pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v186(state)
    course = pack or build_stage_course_pack_v186(st.get("stage", "primary_high"), st.get("track", "core"))
    plan = v185.build_daily_plan_v185(st, date, pack=course)
    stage = st.get("stage", "primary_high")
    cfg = STAGE_TASK_PLAN_V186.get(stage, STAGE_TASK_PLAN_V186["primary_high"])
    tasks = list(plan.get("tasks") or [])
    core_types = list(cfg["core"])
    opt_types = list(cfg["optional"])
    core_tasks = []
    opt_tasks = []
    for t in tasks:
        tt = {**t, "estimated_minutes": TASK_MINUTES_V186.get(t.get("type"), 1)}
        if t.get("type") in core_types:
            tt["slot"] = "core"
            core_tasks.append(tt)
        elif t.get("type") in opt_types:
            tt["slot"] = "optional"
            opt_tasks.append(tt)
        else:
            tt["slot"] = "optional"
            opt_tasks.append(tt)
    core_tasks.sort(key=lambda x: core_types.index(x["type"]))
    opt_tasks.sort(key=lambda x: (opt_types.index(x["type"]) if x["type"] in opt_types else 99, x.get("order", 99)))
    for i, t in enumerate(core_tasks, 1):
        t["order"] = i
    for i, t in enumerate(opt_tasks, len(core_tasks) + 1):
        t["order"] = i
    minutes = sum(t["estimated_minutes"] for t in core_tasks)
    out = copy.deepcopy(plan)
    out.update({
        "schema": DAILY_PLAN_SCHEMA_V186, "version": __version__,
        "plan_mode": "stage_time_budgeted",
        "time_budget_minutes": int(cfg["minutes"]), "estimated_core_minutes": minutes,
        "tasks": core_tasks, "optional_tasks": opt_tasks,
        "task_type_count_core": len(core_tasks), "task_type_count_optional": len(opt_tasks),
        "stage_plan_note": f"{course['name_zh']}核心任务 {len(core_tasks)} 类，预计 {minutes} 分钟（建议上限 {cfg['minutes']} 分钟）；其余 {len(opt_tasks)} 类为选做。",
    })
    out["review_policy"] = {**dict(plan.get("review_policy") or {}),
                            "skill_dimensions": list(SKILL_DIMENSIONS_V186),
                            "mastery_levels_v186": list(SKILL_LEVEL_LABELS_V186)}
    return out


def build_parent_summary_v186(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v186(state)
    p = v185.build_parent_summary_v185(st, date)
    p["schema"] = PARENT_SUMMARY_SCHEMA_V186
    p["version"] = __version__
    s = summarize_learning_state_v186(st, date)
    p["four_dimensional"] = s["four_dimensional"]
    p["stage_plan"] = {"stage": st.get("stage"), "time_budget_minutes": STAGE_TASK_PLAN_V186.get(st.get("stage"), {}).get("minutes", 20),
                       "core_task_types": STAGE_TASK_PLAN_V186.get(st.get("stage"), {}).get("core", [])}
    return p


def build_teacher_class_report_v186(students: Any, date: Optional[str] = None) -> Dict[str, Any]:
    r = v185.build_teacher_class_report_v185(students, date)
    r["schema"] = TEACHER_CLASS_SCHEMA_V186
    r["version"] = __version__
    r["course_version"] = "v1.86"
    r["weekly_reader_mode"] = "word_scenes_reader"
    return r


def render_teacher_class_report_markdown_v186(report: Mapping[str, Any]) -> str:
    return v185.render_teacher_class_report_markdown_v185(report).replace("v1.85", "v1.86")


# ---------------------------------------------------------------------------
# 写作 / 口语：量表与规则反馈（不是评分）
# ---------------------------------------------------------------------------

def build_writing_rubric_v186(stage: str = "primary_high") -> Dict[str, Any]:
    stage = stage if stage in STAGE_ORDER_V186 else "primary_high"
    targets = {"primary_low": 15, "primary_mid": 25, "primary_high": 40, "bridge": 60, "junior": 80, "senior": 100}
    max_sentence = {"primary_low": 10, "primary_mid": 12, "primary_high": 15, "bridge": 18, "junior": 20, "senior": 25}
    return {
        "schema": WRITING_RUBRIC_SCHEMA_V186, "version": __version__, "stage": stage,
        "min_words": targets[stage], "max_sentence_words": max_sentence[stage],
        "dimensions": [
            {"key": "task", "name_zh": "任务完成", "descriptors": ["未完成", "写到 1–2 句", "覆盖任务要求", "覆盖要求且有细节", "完整且读者清楚"]},
            {"key": "vocabulary", "name_zh": "目标词运用", "descriptors": ["未用目标词", "用 1–2 个", "用 3–4 个", "用 5–6 个且搭配基本正确", "自然使用 7 个以上"]},
            {"key": "grammar", "name_zh": "语法与句长", "descriptors": ["多处错误", "基本可读但错误较多", "句长合适、少量错误", "基本准确", "准确且有句式变化"]},
            {"key": "coherence", "name_zh": "连贯与衔接", "descriptors": ["句子罗列", "有 1 个连接词", "有 2–3 个连接词", "顺序清楚", "衔接自然"]},
        ],
        "rule_feedback_only": True, "synthetic": True, "human_review": False,
        "boundary": "写作量表用于自评、互评或教师抽评；规则反馈只检查词数、句长、目标词与连接词，不评判思想表达，也不是自动评分。",
    }


def evaluate_writing_v186(text: str, target_words: Sequence[str], stage: str = "primary_high") -> Dict[str, Any]:
    stage = stage if stage in STAGE_ORDER_V186 else "primary_high"
    rubric = build_writing_rubric_v186(stage)
    toks = _tokens(text)
    sents = [s.strip() for s in re.split(r"[.!?]+", str(text or "")) if s.strip()]
    target = [str(w).lower() for w in target_words]
    target_set = set(target)
    used = []
    for tok in toks:
        for w in target_set:
            if _matches_target(tok, {w}) and w not in used:
                used.append(w)
    conn = sum(1 for c in WRITING_CONNECTORS_V186 if f" {c} " in f" {str(text or '').lower()} ")
    max_sent = max((len(_tokens(s)) for s in sents), default=0)
    cap_ok = sum(1 for s in sents if s[:1].isupper())
    cap_ratio = round(cap_ok / len(sents), 3) if sents else 0.0
    suggestions: List[str] = []
    if len(toks) < rubric["min_words"]:
        suggestions.append(f"词数 {len(toks)}，建议至少 {rubric['min_words']} 词；先补一个原因或例子。")
    if len(used) < 3:
        suggestions.append("本周目标词使用少于 3 个；尝试把 1–2 个目标词放进句子。")
    if conn == 0:
        suggestions.append("没有找到常见连接词；尝试使用 and / but / because / then / finally 等。")
    if max_sent > rubric["max_sentence_words"]:
        suggestions.append(f"最长句 {max_sent} 词，超过本学段建议 {rubric['max_sentence_words']} 词；可拆成两句。")
    if sents and cap_ratio < 0.8:
        suggestions.append("有些句子没有大写开头；检查句首字母。")
    if not suggestions:
        suggestions.append("规则检查未发现明显问题；仍请按量表自评或请老师抽评。")
    words = len(toks)
    score_task = min(4, (1 if words > 0 else 0) + (1 if words >= rubric["min_words"] * 0.5 else 0) + (1 if words >= rubric["min_words"] else 0) + (1 if words >= rubric["min_words"] * 1.3 else 0))
    score_vocab = min(4, len(used) // 2 if len(used) < 8 else 4)
    score_grammar = max(0, 4 - (1 if max_sent > rubric["max_sentence_words"] else 0) - (1 if cap_ratio < 0.8 else 0))
    score_coherence = min(4, conn)
    return {
        "schema": "cijie-writing-feedback-v186-1.0", "version": __version__, "stage": stage,
        "word_count": words, "sentence_count": len(sents), "max_sentence_words": max_sent,
        "target_words_total": len(target), "target_words_used": len(used),
        "target_words_used_list": used, "target_word_use_ratio": round(len(used) / len(target), 3) if target else 0.0,
        "connector_count": conn, "capitalization_ratio": cap_ratio,
        "rule_scores_0_to_4": {"task": score_task, "vocabulary": score_vocab, "grammar": score_grammar, "coherence": score_coherence},
        "suggestions": suggestions,
        "rule_feedback_only": True, "not_a_grade": True,
        "synthetic": True, "human_review": False,
        "boundary": "规则反馈只做表面检查，不是自动评分，不能替代教师或同伴评价。",
    }


def build_speaking_rubric_v186(stage: str = "primary_high") -> Dict[str, Any]:
    stage = stage if stage in STAGE_ORDER_V186 else "primary_high"
    return {
        "schema": SPEAKING_RUBRIC_SCHEMA_V186, "version": __version__, "stage": stage,
        "dimensions": [
            {"key": "pronunciation", "name_zh": "发音清晰度", "levels": ["多处影响理解", "基本可懂", "清晰自然"]},
            {"key": "stress", "name_zh": "重音与语调", "levels": ["平直", "有关注重音", "重音与语调自然"]},
            {"key": "fluency", "name_zh": "流利度", "levels": ["频繁停顿", "有少量停顿", "连贯流畅"]},
            {"key": "content", "name_zh": "内容与目标词", "levels": ["少于 3 个目标词", "使用 3–5 个", "使用 6 个以上且切题"]},
        ],
        "self_assessment_levels": [1, 2, 3],
        "not_pronunciation_assessment": True, "synthetic": True, "human_review": False,
        "boundary": "口语量表用于自评、同伴互评或教师抽评；应用内录音只在本机回放，不是发音测评。",
    }


def build_weekly_check_v186(stage: str = "primary_high", track: str = "core", week: int = 1) -> Dict[str, Any]:
    pack = build_stage_course_pack_v186(stage, track)
    week = max(1, min(len(pack["weeks"]), int(week)))
    wk = pack["weeks"][week - 1]
    cards = {c["w"]: c for c in pack["cards"]}
    tiers = wk.get("word_tiers") or {}
    productive = list(tiers.get("productive") or [])
    spelling = [{"word": w, "zh": (cards.get(w) or {}).get("zh", "")} for w in productive[:5]]
    return {
        "schema": "cijie-weekly-check-v186-1.0", "version": __version__,
        "stage": stage, "track": track, "week": week, "theme": wk.get("theme"),
        "spelling": spelling,
        "sentence_cloze": copy.deepcopy(wk.get("sentence_practice") or []),
        "reading_questions": copy.deepcopy((wk.get("passage") or {}).get("questions") or []),
        "pattern_task": (wk.get("grammar_scope") or {}).get("pattern_task"),
        "writing_rubric": build_writing_rubric_v186(stage),
        "speaking_rubric": build_speaking_rubric_v186(stage),
        "synthetic": True, "human_review": False,
        "boundary": "周测用于形成性检查，不计入任何正式成绩；拼写与句内填空可客观核对，口头/书面输出需自评或教师抽评。",
    }


# ---------------------------------------------------------------------------
# 学习包与汇总
# ---------------------------------------------------------------------------

def _boundary_v186() -> str:
    return ("本页为项目原创学段课程工具（synthetic=true / human_review=false）：六学段核心包 1,800 词 + 进阶包 1,400 词 = 3,200 词 / 128 周；"
            "128 周各配独立词境读本（25 个目标词原创语境句，按 5 个学习日分组），不是连续叙事故事；原分级故事保留为拓展故事阅读；"
            "四维掌握度与写作规则反馈均为规则统计，不是测评；随包音频 0 个；真实学生数据 0、真人教师评分 0；"
            "不是官方课标、不是标准化测评；不宣称提分或绝对零法律风险；IPA 按项目决策暂不作为完全自有版权阻塞项。")


def build_learning_pack_v186() -> Dict[str, Any]:
    core = build_course_packs_v186()
    adv = build_advanced_packs_v186()
    base = v185.build_learning_pack_v185()
    rd = audit_readability_v186(core, adv)
    pre = precheck_weekly_readers_v186(core, adv)
    am = build_audio_manifest_v186(core, adv)
    cm = build_course_map_v186(core, adv)
    cmap_public = copy.deepcopy(cm)
    rg_public = copy.deepcopy(rd)
    rg_public.pop("rows", None)
    pack = copy.deepcopy(base)
    pack.update({
        "schema": PACK_SCHEMA_V186, "app_schema": APP_SCHEMA_V186, "version": __version__,
        "kind": "learning_engine_v186",
        "stage_course_packs": core, "stage_advanced_packs": adv, "course_map": cmap_public,
        "grammar_scope": build_grammar_scope_v186(),
        "writing_rubrics": {code: build_writing_rubric_v186(code) for code in STAGE_ORDER_V186},
        "speaking_rubrics": {code: build_speaking_rubric_v186(code) for code in STAGE_ORDER_V186},
        "stage_task_plan": copy.deepcopy(STAGE_TASK_PLAN_V186),
        "readability_summary": {k: rg_public[k] for k in (
            "schema", "passages", "core_passages", "advanced_passages", "unique_passage_ids",
            "avg_target_word_coverage", "min_target_word_coverage", "avg_target_token_density",
            "avg_known_word_coverage", "min_known_word_coverage", "avg_word_count", "min_word_count", "max_word_count",
            "low_target_coverage_rows", "low_known_coverage_rows", "note")},
        "reader_precheck_summary": pre,
        "audio_manifest_summary": {"rows": am["rows"], "word_rows": am["word_rows"], "sentence_rows": am["sentence_rows"],
                                   "passage_rows": am["passage_rows"], "bundled_audio_files": 0},
        "mastery_model": {"dimensions": list(SKILL_DIMENSIONS_V186), "names_zh": dict(SKILL_NAMES_ZH_V186),
                          "levels": list(SKILL_LEVEL_LABELS_V186), "rule_based": True, "not_assessment": True},
        "word_tier_summary": {
            "productive_total": sum(len(w.get("word_tiers", {}).get("productive", [])) for p in list(core.values()) + list(adv.values()) for w in p["weeks"]),
            "receptive_total": sum(len(w.get("word_tiers", {}).get("receptive", [])) for p in list(core.values()) + list(adv.values()) for w in p["weeks"]),
            "policy": {"primary_low": 12, "primary_mid": 12, "primary_high": 15, "bridge": 15, "junior": 15, "senior": 15},
        },
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "128 周独立词境读本（25 个目标词原创语境句）", "词形还原后的已知词覆盖画像", "四维掌握度（认读/听辨/拼写/运用）",
            "学段限时每日计划（核心任务 + 选做任务）", "写作规则反馈", "口语四维量表", "24 个语法—功能板块",
            "输出词/认读词分层", "128 篇读本朗读脚本（音频仍待制作）",
        ])),
        "boundary": _boundary_v186(),
    })
    pack["course_summary"].update({
        "total_weeks": cm["totals"]["total_weeks"],
        "weekly_reader_rows": cm["totals"]["weekly_reader_rows"],
        "unique_weekly_readers": cm["totals"]["unique_weekly_readers"],
        "total_reading_weeks": cm["totals"]["total_weeks"],
    })
    return pack


def learning_pack_v186_public() -> Dict[str, Any]:
    return build_learning_pack_v186()