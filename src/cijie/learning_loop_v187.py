# -*- coding: utf-8 -*-
"""词阶 CiJie v1.87 学习闭环 3.1：四维间隔掌握、学习强度、连续叙事锚定故事与写作反馈 2.0。

本版在 v1.86 学习闭环 3.0（128 周词境读本、四维掌握度、学段限时计划、写作规则反馈）之上做增量升级，
不改写 v1.86/v1.85 模块与冻结产物，不改写主词库与冻结主内容库：
- 四维掌握度 2.0：认读/听辨/拼写/运用各自记录跨日期成功次数与下次到期日；升级需跨 3 个不同日期成功，
  不再凭同一天连续答对直接判「能运用」；新增分维度到期复习队列；
- 学习强度：支持/标准/挑战三档，影响每日计划可选任务数量与挑战拓展故事；
- 连续叙事：新增 12 篇项目原创「锚定故事」（六学段各 2 篇，AI 辅助原创，synthetic=true / human_review=false），
  保留 128 周词境读本与原分级故事，形成「词境读本 + 拓展故事 + 连续叙事」三层阅读；
- 写作反馈 2.0：在词数/目标词/连接词之外增加标点、重复词、句首变化与可执行修订清单（仍不是评分）；
- 音频：清单追加 12 篇锚定故事朗读脚本（共 6,540 行），新增分层生产计划与 QC 清单，随包音频仍为 0；
- 全部仍为项目原创/AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0，
  不宣称提分或绝对零法律风险。
"""
from __future__ import annotations

import copy
import json
import re
from datetime import date as _date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from . import learning_loop_v184 as v184
from . import learning_loop_v185 as v185
from . import learning_loop_v186 as v186
from .lemmatize import candidate_lemmas

PACK_SCHEMA_V187 = "cijie-learning-pack-v187-1.0"
APP_SCHEMA_V187 = "cijie-learning-app-v187-1.0"
COURSE_SCHEMA_V187 = "cijie-stage-course-v187-1.0"
ANCHOR_STORY_SCHEMA_V187 = "cijie-anchor-story-v187-1.0"
ANCHOR_AUDIT_SCHEMA_V187 = "cijie-anchor-audit-v187-1.0"
MASTERY_SCHEMA_V187 = "cijie-mastery-profile-v187-1.0"
LEARNER_SCHEMA_V187 = "cijie-learning-state-v187-1.0"
LEARNER_SUMMARY_SCHEMA_V187 = "cijie-learner-summary-v187-1.0"
DAILY_PLAN_SCHEMA_V187 = "cijie-daily-plan-v187-1.0"
PARENT_SUMMARY_SCHEMA_V187 = "cijie-parent-summary-v187-1.0"
TEACHER_CLASS_SCHEMA_V187 = "cijie-teacher-class-report-v187-1.0"
AUDIO_MANIFEST_SCHEMA_V187 = "cijie-audio-manifest-v187-1.0"
AUDIO_PRODUCTION_SCHEMA_V187 = "cijie-audio-production-plan-v187-1.0"
WRITING_FEEDBACK_SCHEMA_V187 = "cijie-writing-feedback-v187-1.0"

TRACK_ORDER_V187 = v185.TRACK_ORDER_V185
STAGE_ORDER_V187 = v184.STAGE_ORDER_V184
SKILL_DIMENSIONS_V187 = v186.SKILL_DIMENSIONS_V186
SKILL_NAMES_ZH_V187 = dict(v186.SKILL_NAMES_ZH_V186)
SKILL_LEVEL_LABELS_V187 = ("未接触", "见过", "能辨认", "能拼写", "能运用")

# 学习强度：支持 / 标准 / 挑战。支持与标准保持学段基础时长，只调整选做任务上限；
# 挑战档增加 5 分钟并加入连续叙事锚定故事。
LOAD_LEVEL_POLICY_V187: Dict[str, Dict[str, Any]] = {
    "support": {"name_zh": "支持", "minutes_delta": 0, "optional_limit": 2, "challenge_extension": False,
                "note": "核心任务不变，选做任务最多 2 项；先保证每天完成核心任务。"},
    "standard": {"name_zh": "标准", "minutes_delta": 0, "optional_limit": 3, "challenge_extension": False,
                 "note": "核心任务 + 最多 3 项选做任务，按学段建议时长进行。"},
    "challenge": {"name_zh": "挑战", "minutes_delta": 5, "optional_limit": 5, "challenge_extension": True,
                  "note": "核心任务 + 最多 5 项选做任务，并增加 5 分钟连续叙事锚定故事拓展。"},
}

MASTERY_RULES_V187: Dict[str, Any] = {
    "dimensions": list(SKILL_DIMENSIONS_V187),
    "level_4_requirement": "至少 4 次练习、正确率 >= 90%、连续答对 >= 3 次，且在至少 3 个不同日期成功（间隔成功）",
    "level_3_requirement": "至少 3 次练习、正确率 >= 75%、连续答对 >= 2 次，且在至少 2 个不同日期成功",
    "level_2_requirement": "至少 2 次练习、正确率 >= 50%",
    "word_stable_requirement": "四个维度均达到 3 级",
    "word_mastered_requirement": "四个维度均达到 4 级（含跨日期间隔成功）",
    "not_assessment": True,
    "note": "四维等级与稳定/掌握判定均为本机规则统计，不是心理测量、能力认证或标准化测评。",
}

WRITING_STOPWORDS_V187 = {
    "a", "an", "the", "and", "but", "or", "so", "because", "then", "first", "second", "finally",
    "i", "you", "he", "she", "it", "we", "they", "my", "your", "his", "her", "our", "their",
    "is", "am", "are", "was", "were", "be", "been", "to", "of", "in", "on", "at", "for", "with",
    "this", "that", "these", "those", "have", "has", "had", "do", "does", "did", "not", "no",
}


def _stories_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "anchor_stories_v187.json"


def _add_days(iso: str, days: int) -> str:
    try:
        d = _date.fromisoformat(iso)
    except Exception:
        d = _date.today()
    return (d + timedelta(days=int(days))).isoformat()


def _blank_dim_v187() -> Dict[str, Any]:
    return {
        "attempts": 0, "correct": 0, "streak": 0, "best_streak": 0, "level": 0,
        "last_mode": "", "last_date": "", "last_success_date": "",
        "success_dates": [], "spaced_success": 0, "distinct_days": 0,
        "modes": [], "next_due": "", "updated": "",
    }


def _norm_dim_v187(rec: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    base = _blank_dim_v187()
    if isinstance(rec, Mapping):
        for k in base:
            if k in rec:
                base[k] = rec[k]
    base["attempts"] = int(base.get("attempts") or 0)
    base["correct"] = int(base.get("correct") or 0)
    base["streak"] = int(base.get("streak") or 0)
    base["best_streak"] = int(base.get("best_streak") or 0)
    base["spaced_success"] = int(base.get("spaced_success") or 0)
    base["distinct_days"] = int(base.get("distinct_days") or 0)
    dates = base.get("success_dates")
    if not isinstance(dates, list):
        dates = []
    base["success_dates"] = sorted({str(x) for x in dates if str(x)})[-30:]
    base["spaced_success"] = len(base["success_dates"])
    modes = base.get("modes")
    if not isinstance(modes, list):
        modes = []
    base["modes"] = sorted({str(x) for x in modes if str(x)})
    base["level"] = _skill_level_v187(base)
    return base


def _skill_level_v187(rec: Mapping[str, Any]) -> int:
    att = int(rec.get("attempts") or 0)
    cor = int(rec.get("correct") or 0)
    streak = int(rec.get("streak") or 0)
    spaced = len({str(x) for x in (rec.get("success_dates") or []) if str(x)})
    if not att:
        return 0
    acc = cor / att
    if att >= 4 and acc >= 0.9 and streak >= 3 and spaced >= 3:
        return 4
    if att >= 3 and acc >= 0.75 and streak >= 2 and spaced >= 2:
        return 3
    if att >= 2 and acc >= 0.5:
        return 2
    return 1


def _next_due_days_v187(rec: Mapping[str, Any], correct: bool) -> int:
    if not correct:
        return 1
    lv = int(rec.get("level") or 0)
    if lv >= 4:
        return 14
    if lv >= 3:
        return 7
    if lv >= 2:
        return 3
    return 1


# ---------------------------------------------------------------------------
# 连续叙事锚定故事：12 篇原创故事（六学段 × 2）
# ---------------------------------------------------------------------------

def _stage_course_target_words_v187() -> Dict[str, set]:
    core = v186.build_course_packs_v186()
    adv = v186.build_advanced_packs_v186()
    out: Dict[str, set] = {}
    for code in STAGE_ORDER_V187:
        words = set()
        for p in (core[code], adv[code]):
            for wk in p.get("weeks") or []:
                for w in wk.get("target_words") or []:
                    words.add(str(w).lower())
        out[code] = words
    return out


@lru_cache(maxsize=1)
def _anchor_stories_base_v187() -> Tuple[Dict[str, Any], ...]:
    raw = json.loads(_stories_path().read_text(encoding="utf-8"))
    lex = set(v184._lexicon_by_word().keys())
    stage_words = _stage_course_target_words_v187()
    out: List[Dict[str, Any]] = []
    for s in raw.get("stories") or []:
        item = copy.deepcopy(dict(s))
        text = str(item.get("text") or "")
        toks = v186._tokens(text)
        known = sum(1 for t in toks if v186._is_known(t, lex))
        stage = str(item.get("stage") or "")
        sw = stage_words.get(stage, set())
        focus = sorted(w for w in sw if any(v186._matches_target(t, {w}) for t in toks))
        item["schema"] = ANCHOR_STORY_SCHEMA_V187
        item["version"] = __version__
        item["word_count"] = len(toks)
        item["known_word_coverage"] = round(known / len(toks), 3) if toks else 0.0
        item["focus_words"] = focus
        item["focus_word_count"] = len(focus)
        item["question_count"] = len(item.get("questions") or [])
        item["readability"] = {
            "word_count": len(toks), "known_word_coverage": item["known_word_coverage"],
            "focus_word_hits": len(focus), "focus_word_count_in_text": len(focus),
            "note": "文本工程指标，不代表真实学生可解码性测量。",
        }
        item["synthetic"] = True
        item["human_review"] = False
        item["original"] = True
        out.append(item)
    return tuple(out)


def load_anchor_stories_v187() -> List[Dict[str, Any]]:
    return [copy.deepcopy(dict(s)) for s in _anchor_stories_base_v187()]


def stories_by_stage_v187() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {code: [] for code in STAGE_ORDER_V187}
    for s in load_anchor_stories_v187():
        if s.get("stage") in out:
            out[s["stage"]].append(s)
    return out


def audit_anchor_stories_v187(stories: Optional[Sequence[Mapping[str, Any]]] = None) -> Dict[str, Any]:
    rows = list(stories) if stories is not None else load_anchor_stories_v187()
    issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    by_stage = {code: 0 for code in STAGE_ORDER_V187}
    for s in rows:
        sid = str(s.get("id") or "")
        ids.append(sid)
        st = str(s.get("stage") or "")
        if st in by_stage:
            by_stage[st] += 1
        text = str(s.get("text") or "")
        wc = int(s.get("word_count") or len(v186._tokens(text)))
        if wc < 60:
            issues.append({"id": sid, "issue": "word_count_lt_60", "value": wc})
        if wc > 350:
            issues.append({"id": sid, "issue": "word_count_gt_350", "value": wc})
        if float(s.get("known_word_coverage") or 0.0) < 0.95:
            issues.append({"id": sid, "issue": "low_known_coverage", "value": s.get("known_word_coverage")})
        if len(s.get("questions") or []) < 3:
            issues.append({"id": sid, "issue": "questions_lt_3"})
        if not str(s.get("zh") or "").strip():
            issues.append({"id": sid, "issue": "missing_zh"})
        if int(s.get("focus_word_count") or 0) < 3:
            issues.append({"id": sid, "issue": "focus_words_lt_3", "value": s.get("focus_word_count")})
        if "……" in text or "..." in text:
            issues.append({"id": sid, "issue": "ellipsis_placeholder"})
        for q in s.get("questions") or []:
            if not str(q.get("q") or "").strip() or not str(q.get("answer") or "").strip():
                issues.append({"id": sid, "issue": "empty_question_or_answer"})
                break
    for code, n in by_stage.items():
        if n != 2:
            issues.append({"stage": code, "issue": "stage_story_count_not_2", "value": n})
    if len(ids) != len(set(ids)):
        issues.append({"issue": "duplicate_story_ids", "count": len(ids) - len(set(ids))})
    wc = [int(s.get("word_count") or 0) for s in rows] or [0]
    known = [float(s.get("known_word_coverage") or 0.0) for s in rows] or [0.0]
    focus = [int(s.get("focus_word_count") or 0) for s in rows] or [0]
    return {
        "schema": ANCHOR_AUDIT_SCHEMA_V187, "version": __version__,
        "stories": len(rows), "unique_ids": len(set(ids)), "by_stage": by_stage,
        "avg_word_count": round(sum(wc) / len(wc), 1), "min_word_count": min(wc), "max_word_count": max(wc),
        "avg_known_word_coverage": round(sum(known) / len(known), 3), "min_known_word_coverage": round(min(known), 3),
        "avg_focus_words": round(sum(focus) / len(focus), 1), "min_focus_words": min(focus),
        "flagged": len(issues), "issues": issues, "passed": not issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "12 篇锚定故事为项目原创/AI 辅助原创，未经真人教师复核；只覆盖六学段各 2 篇，不等同 128 周连续故事全覆盖。",
    }


# ---------------------------------------------------------------------------
# 课程包：保留 v1.86 全部字段，挂载锚定故事
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _build_all_packs_v187() -> Dict[str, Dict[str, Any]]:
    core186 = v186.build_course_packs_v186()
    adv186 = v186.build_advanced_packs_v186()
    by_stage = stories_by_stage_v187()

    def patch(pack: Mapping[str, Any], track: str) -> Dict[str, Any]:
        p = copy.deepcopy(dict(pack))
        p["schema"] = COURSE_SCHEMA_V187
        p["version"] = __version__
        p["track"] = track
        stage = str(p.get("stage") or "")
        stories = by_stage.get(stage) or []
        p["anchor_stories"] = copy.deepcopy(stories)
        p["anchor_story_count"] = len(stories)
        assignments = 0
        for wk in p.get("weeks") or []:
            wno = int(wk.get("week") or 0)
            story = None
            if wno == 1 and len(stories) >= 1:
                story = stories[0]
            elif wno == 9 and len(stories) >= 2:
                story = stories[1]
            if story is not None:
                assignments += 1
                wk["anchor_story"] = copy.deepcopy(story)
                wk["anchor_story_role"] = ("continuous_narrative_anchor" if track == "core"
                                           else "continuous_narrative_review")
                wk["reading_tracks"] = ["word_scenes_reader", "extension_passage", "anchor_story"]
        p["anchor_story_assignments"] = assignments
        p["synthetic"] = True
        p["human_review"] = False
        p["real_student_data"] = False
        p["not_official_curriculum"] = True
        return p

    core = {code: patch(core186[code], "core") for code in STAGE_ORDER_V187}
    adv = {code: patch(adv186[code], "advanced") for code in STAGE_ORDER_V187}
    return {"core": core, "advanced": adv}


def build_course_packs_v187() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v187()["core"])


def build_advanced_packs_v187() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v187()["advanced"])


def build_stage_course_pack_v187(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V187:
        stage = "primary_high"
    if track not in TRACK_ORDER_V187:
        track = "core"
    return copy.deepcopy(_build_all_packs_v187()[track][stage])


def build_course_map_v187(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v187()
    adv = advanced or build_advanced_packs_v187()
    cm = v186.build_course_map_v186(core, adv)
    cm["schema"] = "cijie-course-map-v187-1.0"
    cm["version"] = __version__
    assignments = sum(int(p.get("anchor_story_assignments") or 0) for p in list(core.values()) + list(adv.values()))
    cm["anchor_stories_unique"] = len(load_anchor_stories_v187())
    cm["anchor_story_assignments"] = assignments
    for s in cm["stages"]:
        code = s["stage"]
        s["anchor_stories"] = len(stories_by_stage_v187().get(code, []))
    cm["totals"]["anchor_stories_unique"] = cm["anchor_stories_unique"]
    cm["totals"]["anchor_story_assignments"] = assignments
    cm["boundary"] = ("课程地图为项目原创课程连续性设计，不是官方课标或教材目录；128 周各配独立词境读本"
                      "（25 个目标词原创语境句），并另配 12 篇原创连续叙事锚定故事（六学段各 2 篇，不等同 128 周全覆盖）。")
    return cm


# ---------------------------------------------------------------------------
# 音频清单与分层生产计划（仍 0 个随包音频）
# ---------------------------------------------------------------------------

def build_audio_manifest_v187(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                              advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v187()
    adv = advanced or build_advanced_packs_v187()
    base = v186.build_audio_manifest_v186(core, adv)
    items = list(base["items"])
    stories = load_anchor_stories_v187()
    for i, s in enumerate(stories, 1):
        items.append({
            "asset_id": f"A{i:04d}", "stage": s.get("stage"), "track": "anchor_story", "kind": "anchor_story",
            "text": str(s.get("text") or ""), "meaning_zh": str(s.get("zh") or ""),
            "grade_band": str(s.get("stage") or ""), "week": None,
            "planned_filename": f"audio/anchor_story/{s.get('id')}.mp3",
            "status": "pending_own_recording_or_buyout_license", "bundled": False,
            "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
        })
    word_rows = sum(1 for x in items if x["kind"] == "word")
    sent_rows = sum(1 for x in items if x["kind"] == "sentence")
    passage_rows = sum(1 for x in items if x["kind"] == "passage")
    anchor_rows = sum(1 for x in items if x["kind"] == "anchor_story")
    return {
        "schema": AUDIO_MANIFEST_SCHEMA_V187, "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "passage_rows": passage_rows,
        "anchor_story_rows": anchor_rows, "bundled_audio_files": 0, "items": items,
        "stages": list(STAGE_ORDER_V187), "tracks": list(TRACK_ORDER_V187),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


def build_audio_production_plan_v187(manifest: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    manifest = manifest or build_audio_manifest_v187()
    per_item_seconds = {"word": 2.5, "sentence": 4.0, "passage": 90.0, "anchor_story": 75.0}
    tiers: Dict[str, Dict[str, Any]] = {
        "tier1_reader_and_primary_words": {"name_zh": "第一优先级：读本/锚定故事 + 小学低中核心词", "items": 0, "estimated_seconds": 0.0},
        "tier2_words_and_primary_sentences": {"name_zh": "第二优先级：其余学段单词 + 小学低中例句", "items": 0, "estimated_seconds": 0.0},
        "tier3_other_sentences": {"name_zh": "第三优先级：其余学段例句", "items": 0, "estimated_seconds": 0.0},
    }
    batches: Dict[str, Dict[str, Any]] = {}
    for it in manifest.get("items") or []:
        kind = str(it.get("kind") or "")
        stage = str(it.get("stage") or "")
        if kind in ("passage", "anchor_story"):
            tier = "tier1_reader_and_primary_words"
        elif kind == "word" and stage in ("primary_low", "primary_mid"):
            tier = "tier1_reader_and_primary_words"
        elif kind == "word" or (kind == "sentence" and stage in ("primary_low", "primary_mid")):
            tier = "tier2_words_and_primary_sentences"
        else:
            tier = "tier3_other_sentences"
        secs = float(per_item_seconds.get(kind, 3.0))
        t = tiers[tier]
        t["items"] += 1
        t["estimated_seconds"] = round(t["estimated_seconds"] + secs, 1)
        key = f"audio_pack_{stage}_{tier.split('_')[0]}"
        b = batches.setdefault(key, {"batch_id": key, "stage": stage, "tier": tier, "rows": 0,
                                     "estimated_seconds": 0.0, "planned_filename": f"audio/{key}.zip",
                                     "status": "pending_own_recording_or_buyout_license", "bundled": False})
        b["rows"] += 1
        b["estimated_seconds"] = round(b["estimated_seconds"] + secs, 1)
    for t in tiers.values():
        t["estimated_minutes"] = round(t["estimated_seconds"] / 60.0, 1)
    for b in batches.values():
        b["estimated_minutes"] = round(b["estimated_seconds"] / 60.0, 1)
    total_secs = sum(float(t["estimated_seconds"]) for t in tiers.values())
    return {
        "schema": AUDIO_PRODUCTION_SCHEMA_V187, "version": __version__,
        "rows": len(manifest.get("items") or []), "bundled_audio_files": 0,
        "tiers": tiers, "batches": sorted(batches.values(), key=lambda x: (x["stage"], x["tier"])),
        "total_estimated_seconds": round(total_secs, 1), "total_estimated_minutes": round(total_secs / 60.0, 1),
        "per_item_seconds_assumption": per_item_seconds,
        "qc_checklist": [
            "口音统一为美式 GA；单词与例句可提供常速/慢速两档",
            "音频格式 44.1 kHz / 16-bit / 单声道 WAV 母版，可转 MP3/AAC 分发",
            "响度目标约 -16 LUFS，真峰值不超过 -1 dBFS，无削波、无静音头尾",
            "脚本与清单 text 字段逐字核对；人名、数字、标点读法一致",
            "逐文件登记 rights_type（自有录制/书面买断）、权利人、日期、SHA-256 与时长",
            "未完成权属登记与 QC 前不得标记 bundled=true，也不得对外宣称已有随包音频",
        ],
        "rights_record_template": ["asset_id", "planned_filename", "rights_type", "rights_holder", "record_date", "sha256", "duration_seconds", "qc_status"],
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本计划只是音频生产排期与 QC/权属模板，不是已制作音频；随包音频 0 个，朗读仍仅调用设备本地语音。",
    }


# ---------------------------------------------------------------------------
# 四维间隔掌握度 2.0
# ---------------------------------------------------------------------------

def new_learning_state_v187(stage: str = "primary_high", week: int = 1, track: str = "core",
                            load_level: str = "standard") -> Dict[str, Any]:
    st = v186.new_learning_state_v186(stage, week, track)
    st["schema"] = LEARNER_SCHEMA_V187
    st["version"] = __version__
    st["load_level"] = load_level if load_level in LOAD_LEVEL_POLICY_V187 else "standard"
    st["skill_mastery"] = {}
    return st


def _ensure_state_v187(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v186._ensure_state_v186(state)
    st["schema"] = LEARNER_SCHEMA_V187
    st["version"] = __version__
    if st.get("load_level") not in LOAD_LEVEL_POLICY_V187:
        st["load_level"] = "standard"
    sm = st.get("skill_mastery")
    if not isinstance(sm, dict):
        sm = {}
        st["skill_mastery"] = sm
    for w in list(sm):
        prof = sm[w]
        if not isinstance(prof, dict):
            prof = {}
            sm[w] = prof
        for d in SKILL_DIMENSIONS_V187:
            prof[d] = _norm_dim_v187(prof.get(d))
    return st


def set_load_level_v187(state: Optional[Mapping[str, Any]], load_level: str) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    st["load_level"] = load_level if load_level in LOAD_LEVEL_POLICY_V187 else "standard"
    return st


def record_practice_v187(state: Optional[Mapping[str, Any]], word: str, correct: bool, mode: str = "dictation",
                         date: Optional[str] = None, rating: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    nxt = v186.record_practice_v186(st, word, correct, mode, date, rating=rating)
    nxt["schema"] = LEARNER_SCHEMA_V187
    nxt["version"] = __version__
    if nxt.get("load_level") not in LOAD_LEVEL_POLICY_V187:
        nxt["load_level"] = "standard"
    if not isinstance(nxt.get("skill_mastery"), dict):
        nxt["skill_mastery"] = {}
    w = v184._norm(word)
    dim = v186._skill_dim_for_mode(mode)
    day = v184._today(date)
    prof = nxt["skill_mastery"].setdefault(w, {})
    for d in SKILL_DIMENSIONS_V187:
        prof[d] = _norm_dim_v187(prof.get(d))
    rec = prof[dim]
    rec["updated"] = day
    if rec.get("last_date") != day:
        rec["last_date"] = day
        rec["distinct_days"] = int(rec.get("distinct_days") or 0) + 1
    if correct:
        rec["best_streak"] = max(int(rec.get("best_streak") or 0), int(rec.get("streak") or 0))
        dates = sorted({str(x) for x in (rec.get("success_dates") or []) if str(x)} | {day})[-30:]
        rec["success_dates"] = dates
        rec["spaced_success"] = len(dates)
        rec["last_success_date"] = day
    modes = sorted({str(x) for x in (rec.get("modes") or []) if str(x)} | {str(mode)})
    rec["modes"] = modes
    rec["level"] = _skill_level_v187(rec)
    rec["next_due"] = _add_days(day, _next_due_days_v187(rec, bool(correct)))
    nxt["skill_mastery"][w] = prof
    card = (nxt.get("cards") or {}).get(w)
    if isinstance(card, dict):
        card.setdefault("skill_levels", {})[dim] = rec["level"]
        card.setdefault("skill_due", {})[dim] = rec["next_due"]
        card["skill_spaced"] = {d: int((prof.get(d) or {}).get("spaced_success") or 0) for d in SKILL_DIMENSIONS_V187}
    return _ensure_state_v187(nxt)


def build_skill_review_queue_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                                  limit: int = 12) -> List[Dict[str, Any]]:
    st = _ensure_state_v187(state)
    today = v184._today(date)
    rows: List[Dict[str, Any]] = []
    for w in sorted(st.get("skill_mastery") or {}):
        prof = st["skill_mastery"][w]
        for d in SKILL_DIMENSIONS_V187:
            rec = prof.get(d) or {}
            nd = str(rec.get("next_due") or "")
            if int(rec.get("level") or 0) <= 0 or not nd or nd > today:
                continue
            try:
                overdue = (_date.fromisoformat(today) - _date.fromisoformat(nd)).days
            except Exception:
                overdue = 0
            rows.append({
                "word": w, "dim": d, "dim_zh": SKILL_NAMES_ZH_V187[d],
                "level": int(rec.get("level") or 0), "level_label_zh": SKILL_LEVEL_LABELS_V187[int(rec.get("level") or 0)],
                "next_due": nd, "overdue_days": max(0, overdue),
                "spaced_success": int(rec.get("spaced_success") or 0),
            })
    rows.sort(key=lambda r: (-r["overdue_days"], r["level"], r["word"], SKILL_DIMENSIONS_V187.index(r["dim"])))
    return rows[:max(0, int(limit))]


def build_mastery_profile_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    today = v184._today(date)
    sm = st.get("skill_mastery") or {}
    counts = {d: {i: 0 for i in range(5)} for d in SKILL_DIMENSIONS_V187}
    due_counts = {d: 0 for d in SKILL_DIMENSIONS_V187}
    words: List[Dict[str, Any]] = []
    spaced_total = 0
    stable_words = 0
    mastered_words = 0
    for w in sorted(sm):
        prof = sm[w]
        levels: Dict[str, int] = {}
        spaced: Dict[str, int] = {}
        next_due: Dict[str, str] = {}
        for d in SKILL_DIMENSIONS_V187:
            rec = prof.get(d) or {}
            lv = int(rec.get("level") or 0)
            levels[d] = lv
            counts[d][lv] += 1
            spaced[d] = int(rec.get("spaced_success") or 0)
            spaced_total += spaced[d]
            nd = str(rec.get("next_due") or "")
            if nd:
                next_due[d] = nd
                if lv > 0 and nd <= today:
                    due_counts[d] += 1
        stable = all(levels[d] >= 3 for d in SKILL_DIMENSIONS_V187)
        mastered = all(levels[d] >= 4 for d in SKILL_DIMENSIONS_V187)
        if stable:
            stable_words += 1
        if mastered:
            mastered_words += 1
        weakest = min(SKILL_DIMENSIONS_V187, key=lambda d: (levels[d], SKILL_DIMENSIONS_V187.index(d)))
        words.append({
            "word": w, "levels": levels, "spaced_success": spaced, "next_due": next_due,
            "stable": stable, "mastered": mastered, "weakest": weakest,
            "weakest_name_zh": SKILL_NAMES_ZH_V187[weakest],
        })
    return {
        "schema": MASTERY_SCHEMA_V187, "version": __version__,
        "words_profiled": len(words), "level_counts": counts, "dimension_due_counts": due_counts,
        "spaced_success_total": spaced_total, "stable_words": stable_words, "mastered_words": mastered_words,
        "words": words, "rules": copy.deepcopy(MASTERY_RULES_V187),
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "四维等级由本机练习记录按规则计算，只反映练习表现，不是心理测量或能力认证；稳定/掌握需跨日期间隔成功。",
    }


def summarize_learning_state_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                                  pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    s = v186.summarize_learning_state_v186(st, date, pack=pack)
    s["schema"] = LEARNER_SUMMARY_SCHEMA_V187
    s["version"] = __version__
    prof = build_mastery_profile_v187(st, date)
    s["four_dimensional"] = {
        "schema": MASTERY_SCHEMA_V187, "words_profiled": prof["words_profiled"],
        "level_counts": prof["level_counts"], "dimension_due_counts": prof["dimension_due_counts"],
        "stable_words": prof["stable_words"], "mastered_words": prof["mastered_words"],
        "spaced_success_total": prof["spaced_success_total"],
        "weakest_counts": {d: sum(1 for r in prof["words"] if r["weakest"] == d) for d in SKILL_DIMENSIONS_V187},
        "weakest_names_zh": {SKILL_NAMES_ZH_V187[d]: sum(1 for r in prof["words"] if r["weakest"] == d) for d in SKILL_DIMENSIONS_V187},
        "words": [w for w in prof["words"] if min(w["levels"].values()) < 3][:20],
    }
    s["load_level"] = st.get("load_level", "standard")
    s["skill_review_due"] = build_skill_review_queue_v187(st, date, limit=8)
    return s


def build_daily_plan_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None,
                          pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    course = pack or build_stage_course_pack_v187(st.get("stage", "primary_high"), st.get("track", "core"))
    plan = v186.build_daily_plan_v186(st, date, pack=course)
    load = st.get("load_level", "standard")
    if load not in LOAD_LEVEL_POLICY_V187:
        load = "standard"
    lcfg = LOAD_LEVEL_POLICY_V187[load]
    out = copy.deepcopy(plan)
    due = build_skill_review_queue_v187(st, date, limit=8)
    tasks = list(out.get("tasks") or [])
    opt = list(out.get("optional_tasks") or [])
    if due:
        brief = "；".join(f"{r['dim_zh']} {r['word']}（到期 {r['next_due']}）" for r in due[:4])
        for t in tasks:
            if t.get("type") == "review_due":
                t["skill_review"] = due
                t["skill_review_count"] = len(due)
                existing = str(t.get("body") or "")
                t["body"] = (existing + " " if existing else "") + f"四维到期复习 {len(due)} 项：{brief}。" + ("等" if len(due) > 4 else "")
                break
    base_minutes = int(out.get("time_budget_minutes") or (v186.STAGE_TASK_PLAN_V186.get(st.get("stage"), {}) or {}).get("minutes", 20))
    budget = base_minutes + int(lcfg["minutes_delta"])
    optional_total = len(opt)
    opt = opt[:int(lcfg["optional_limit"])]
    if lcfg.get("challenge_extension"):
        wk = None
        for w in course.get("weeks") or []:
            if int(w.get("week") or 0) == int(st.get("week") or 1):
                wk = w
                break
        wk = wk or ((course.get("weeks") or [{}])[0])
        story = wk.get("anchor_story") or wk.get("passage") or {}
        ext = {
            "order": 0, "type": "extension_reading", "slot": "optional", "estimated_minutes": 5,
            "label": "挑战拓展：连续叙事锚定故事" if wk.get("anchor_story") else "挑战拓展：本周词境读本回看",
            "title": "《" + str(story.get("title") or "Reader") + "》",
            "body": "连续叙事锚定故事（不是词境读本文体）；先默读，再用中文复述主要事件。" if wk.get("anchor_story") else "回看本周词境读本并朗读一遍。",
        }
        opt.insert(0, ext)
        ext_total = optional_total + 1
        optional_total = ext_total
        opt = opt[:int(lcfg["optional_limit"])]
    for i, t in enumerate(tasks, 1):
        t["order"] = i
    for i, t in enumerate(opt, len(tasks) + 1):
        t["order"] = i
    out.update({
        "schema": DAILY_PLAN_SCHEMA_V187, "version": __version__,
        "plan_mode": "stage_time_budgeted_v187",
        "load_level": load, "load_level_name_zh": lcfg["name_zh"], "load_level_note": lcfg["note"],
        "time_budget_minutes": budget,
        "estimated_core_minutes": sum(int(t.get("estimated_minutes") or 0) for t in tasks),
        "estimated_optional_minutes": sum(int(t.get("estimated_minutes") or 0) for t in opt),
        "optional_limit": int(lcfg["optional_limit"]), "optional_total_available": optional_total,
        "tasks": tasks, "optional_tasks": opt,
        "task_type_count_core": len(tasks), "task_type_count_optional": len(opt),
        "skill_review_due": due, "skill_review_count": len(due),
        "stage_plan_note": (f"{course.get('name_zh', '')} · {lcfg['name_zh']}档：核心任务 {len(tasks)} 类，"
                            f"预计 {sum(int(t.get('estimated_minutes') or 0) for t in tasks)} 分钟（建议上限 {budget} 分钟）；"
                            f"选做 {len(opt)} 类（可选 {optional_total} 类）。"),
    })
    out["review_policy"] = {
        **dict(out.get("review_policy") or {}),
        "skill_dimensions": list(SKILL_DIMENSIONS_V187),
        "mastery_levels_v187": list(SKILL_LEVEL_LABELS_V187),
        "spaced_rule": MASTERY_RULES_V187["level_4_requirement"],
        "next_steps": build_next_steps_v187(st, date),
    }
    return out


def build_next_steps_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> List[str]:
    st = _ensure_state_v187(state)
    steps: List[str] = []
    due = build_skill_review_queue_v187(st, date, limit=4)
    if due:
        steps.append("先做四维到期复习：" + "、".join(f"{r['dim_zh']} {r['word']}" for r in due[:3]))
    prof = build_mastery_profile_v187(st, date)
    if prof["words_profiled"]:
        weak_items = [(d, sum(cnt.get(i, 0) for i in (0, 1, 2))) for d, cnt in prof["level_counts"].items() if sum(cnt.get(i, 0) for i in (0, 1, 2)) > 0]
        if weak_items:
            wd = max(weak_items, key=lambda x: x[1])[0]
            steps.append(f"本周重点补弱：{SKILL_NAMES_ZH_V187.get(wd, wd)}（等级 0–2 的单词最多）")
    cards = st.get("cards") or {}
    due_cards = 0
    for c in cards.values():
        if isinstance(c, dict) and c.get("due") and str(c.get("due")) <= v184._today(date):
            due_cards += 1
    if due_cards:
        steps.append(f"复习到期词 {due_cards} 个，先回忆再看答案")
    if not steps:
        steps.append("按今日核心任务学习：复习到期词 → 新词 → 本周读本 → 简短输出。")
    extra = [
        "完成一次本周读本朗读或写作规则检查，并用一句话记录感受。",
        "把今天最容易错的 1 个词放进一句自己的英文里，明天再测一次。",
        "对照四维掌握度，挑一个低于 3 级的维度做 2 分钟专项练习。",
    ]
    for tip in extra:
        if len(steps) >= 3:
            break
        if tip not in steps:
            steps.append(tip)
    return steps[:3]


def build_parent_summary_v187(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = _ensure_state_v187(state)
    p = v186.build_parent_summary_v186(st, date)
    p["schema"] = PARENT_SUMMARY_SCHEMA_V187
    p["version"] = __version__
    prof = build_mastery_profile_v187(st, date)
    p["mastery_v187"] = {
        "words_profiled": prof["words_profiled"], "stable_words": prof["stable_words"],
        "mastered_words": prof["mastered_words"], "dimension_due_counts": prof["dimension_due_counts"],
        "spaced_success_total": prof["spaced_success_total"], "rules": copy.deepcopy(MASTERY_RULES_V187),
    }
    p["next_steps"] = build_next_steps_v187(st, date)
    p["load_level"] = st.get("load_level", "standard")
    return p


def build_teacher_class_report_v187(students: Any, date: Optional[str] = None) -> Dict[str, Any]:
    r = v186.build_teacher_class_report_v186(students, date)
    r["schema"] = TEACHER_CLASS_SCHEMA_V187
    r["version"] = __version__
    r["course_version"] = "v1.87"
    r["mastery_rules"] = copy.deepcopy(MASTERY_RULES_V187)
    return r


def render_teacher_class_report_markdown_v187(report: Mapping[str, Any]) -> str:
    return v186.render_teacher_class_report_markdown_v186(report).replace("v1.86", "v1.87")


# ---------------------------------------------------------------------------
# 写作反馈 2.0（仍不是评分）
# ---------------------------------------------------------------------------

def evaluate_writing_v187(text: str, target_words: Sequence[str], stage: str = "primary_high") -> Dict[str, Any]:
    base = v186.evaluate_writing_v186(text, target_words, stage)
    raw = str(text or "")
    toks = v186._tokens(raw)
    sents = [s.strip() for s in re.split(r"[.!?]+", raw) if s.strip()]
    lowered = raw.lower()
    conns = [c for c in v186.WRITING_CONNECTORS_V186 if f" {c} " in f" {lowered} "]
    # 句末标点：检查去掉末尾空白后是否以 . ! ? 结尾（空文本不判）
    missing_end = bool(raw.strip()) and raw.strip()[-1] not in ".!?"
    lowercase_i = len(re.findall(r"(?<![A-Za-z'])i(?![A-Za-z'])", raw))
    starters = []
    for s in sents:
        m = re.match(r"\s*([A-Za-z']+)", s)
        if m:
            starters.append(m.group(1).lower())
    starter_variety = len(set(starters))
    word_counts: Dict[str, int] = {}
    for t in toks:
        if t in WRITING_STOPWORDS_V187 or len(t) < 3:
            continue
        word_counts[t] = word_counts.get(t, 0) + 1
    repeated = [{"word": w, "count": n} for w, n in sorted(word_counts.items(), key=lambda kv: (-kv[1], kv[0])) if n >= 3][:5]
    tips: List[str] = list(base.get("suggestions") or [])
    if missing_end:
        tips.append("结尾缺少句末标点（. / ! / ?）；给最后一句补上标点。")
    if lowercase_i:
        tips.append("出现了小写 i；英语中的“我”应写成大写 I。")
    if sents and starter_variety <= max(1, len(sents) // 2) and len(sents) >= 3:
        tips.append("多句开头重复；尝试用连接词、时间词或不同主语开头。")
    if repeated:
        tips.append("重复较多的词：" + "、".join(f"{r['word']}×{r['count']}" for r in repeated[:3]) + "；可用同义词或代词替换。")
    next_steps: List[str] = []
    if int(base.get("target_words_used") or 0) < 3:
        next_steps.append("圈出并补用至少 3 个本周目标词，每个写进一个完整句。")
    if int(base.get("connector_count") or 0) == 0:
        next_steps.append("加入 1–2 个连接词（and / but / because / then / finally）。")
    if missing_end or lowercase_i:
        next_steps.append("通读一遍，修正大写与句末标点。")
    if len(sents) <= 1 and toks:
        next_steps.append("把长段落拆成 2–3 句，每句只讲一个主要意思。")
    if not next_steps:
        next_steps.append("按自评量表再读一遍：任务是否完整、目标词是否自然、句子是否连贯。")
    checklist = [
        "至少使用 3 个本周目标词，且搭配基本正确",
        "有清楚的顺序或连接词（and / but / because / then / finally）",
        "每句有句首大写和句末标点；I 大写",
        "最长句没有超过本学段建议长度，必要时拆句",
    ]
    out = dict(base)
    out.update({
        "schema": WRITING_FEEDBACK_SCHEMA_V187, "version": __version__,
        "connectors_used": conns, "missing_end_punctuation": missing_end,
        "lowercase_i_count": lowercase_i, "sentence_starters": starters,
        "sentence_starter_variety": starter_variety, "repeated_words": repeated,
        "suggestions": tips, "next_steps": next_steps[:3], "revision_checklist": checklist,
        "rule_feedback_only": True, "not_a_grade": True,
        "boundary": "规则反馈只做表面检查与修订提示，不是自动评分，不能替代教师或同伴评价。",
    })
    return out


def build_weekly_check_v187(stage: str = "primary_high", track: str = "core", week: int = 1) -> Dict[str, Any]:
    wc = v186.build_weekly_check_v186(stage, track, week)
    wc["schema"] = "cijie-weekly-check-v187-1.0"
    wc["version"] = __version__
    pack = build_stage_course_pack_v187(stage, track)
    wk = pack["weeks"][max(1, min(len(pack["weeks"]), int(week))) - 1]
    if wk.get("anchor_story"):
        wc["anchor_story"] = copy.deepcopy(wk["anchor_story"])
    return wc


# ---------------------------------------------------------------------------
# 学习包与汇总
# ---------------------------------------------------------------------------

def _boundary_v187() -> str:
    return ("本页为项目原创学段课程工具（synthetic=true / human_review=false）：六学段核心包 1,800 词 + 进阶包 1,400 词 = 3,200 词 / 128 周；"
            "128 周各配独立词境读本（25 个目标词原创语境句），并另配 12 篇原创连续叙事锚定故事（六学段各 2 篇，不等同 128 周全覆盖）；"
            "四维掌握度、稳定/掌握判定与写作规则反馈均为规则统计，不是测评；音频清单 6,540 行（含 12 篇锚定故事朗读脚本），随包音频 0 个；"
            "真实学生数据 0、真人教师评分 0；不是官方课标、不是标准化测评；不宣称提分或绝对零法律风险；"
            "IPA 按项目决策暂不作为完全自有版权阻塞项。")


def build_learning_pack_v187() -> Dict[str, Any]:
    core = build_course_packs_v187()
    adv = build_advanced_packs_v187()
    base = copy.deepcopy(v186.build_learning_pack_v186())
    stories = load_anchor_stories_v187()
    audit = audit_anchor_stories_v187(stories)
    manifest = build_audio_manifest_v187(core, adv)
    production = build_audio_production_plan_v187(manifest)
    cm = build_course_map_v187(core, adv)
    pack = base
    pack.update({
        "schema": PACK_SCHEMA_V187, "app_schema": APP_SCHEMA_V187, "version": __version__,
        "kind": "learning_engine_v187",
        "stage_course_packs": core, "stage_advanced_packs": adv, "course_map": cm,
        "anchor_stories": stories,
        "anchor_story_audit": audit,
        "audio_manifest_summary": {
            "schema": AUDIO_MANIFEST_SCHEMA_V187, "rows": manifest["rows"],
            "word_rows": manifest["word_rows"], "sentence_rows": manifest["sentence_rows"],
            "passage_rows": manifest["passage_rows"], "anchor_story_rows": manifest["anchor_story_rows"],
            "bundled_audio_files": 0,
        },
        "audio_production_plan": production,
        "load_level_policy": copy.deepcopy(LOAD_LEVEL_POLICY_V187),
        "mastery_model": {
            "schema": MASTERY_SCHEMA_V187, "dimensions": list(SKILL_DIMENSIONS_V187),
            "names_zh": dict(SKILL_NAMES_ZH_V187), "levels": list(SKILL_LEVEL_LABELS_V187),
            "rules": copy.deepcopy(MASTERY_RULES_V187), "rule_based": True, "not_assessment": True,
        },
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "12 篇原创连续叙事锚定故事（六学段 × 2，首批）",
            "四维分维度间隔复习与稳定/掌握判定（跨日期成功）",
            "学习强度三档（支持 / 标准 / 挑战）",
            "写作反馈 2.0（标点、重复词、句首变化、修订清单）",
            "音频分层生产计划与 QC 清单（仍 0 个随包音频）",
            "本机 IndexedDB 镜像存储（离线应用，实验性自动回退）",
        ])),
        "boundary": _boundary_v187(),
    })
    pack["course_summary"].update({
        "total_weeks": cm["totals"]["total_weeks"],
        "weekly_reader_rows": cm["totals"]["weekly_reader_rows"],
        "unique_weekly_readers": cm["totals"]["unique_weekly_readers"],
        "anchor_stories_unique": cm["anchor_stories_unique"],
        "anchor_story_assignments": cm["anchor_story_assignments"],
        "total_reading_weeks": cm["totals"]["total_weeks"],
    })
    # 顶层 readability_summary 仍保留 v1.86 词境读本口径，并补充锚定故事审计摘要
    pack["anchor_story_audit_summary"] = {k: audit[k] for k in (
        "schema", "stories", "unique_ids", "by_stage", "avg_word_count", "min_word_count", "max_word_count",
        "avg_known_word_coverage", "min_known_word_coverage", "avg_focus_words", "min_focus_words",
        "flagged", "passed", "boundary")}
    return pack


def learning_pack_v187_public() -> Dict[str, Any]:
    return build_learning_pack_v187()