# -*- coding: utf-8 -*-
"""v1.88 学习应用 4.0 增量层：存储韧性契约、PWA 契约、学习洞察与质量提示校准。

设计约束：
- 不改写 v1.87 及更早模块、主词库（15,753 词）与冻结主内容库；
- 学习洞察为规则统计，不是测评、不是提分承诺；
- 所有新增内容保持 synthetic=true / human_review=false / real_student_data=false。
"""
from __future__ import annotations

import copy
import re
from datetime import date as _date, datetime, timedelta, timezone
from typing import Any, Dict, List, Mapping, Optional

from . import __version__
from . import learning_loop_v187 as v187
from . import learning_loop_v186 as v186
from . import learning_loop_v185 as v185
from . import learning_loop_v184 as v184

PACK_SCHEMA_V188 = "cijie-learning-pack-v188-1.0"
APP_SCHEMA_V188 = "cijie-learning-app-v188-1.0"
STATE_SCHEMA_V188 = "cijie-learning-state-v188-1.0"
INSIGHTS_SCHEMA_V188 = "cijie-learning-insights-v188-1.0"
STORAGE_SCHEMA_V188 = "cijie-storage-contract-v188-1.0"
PWA_SCHEMA_V188 = "cijie-pwa-contract-v188-1.0"
CALIBRATION_SCHEMA_V188 = "cijie-review-calibration-v188-1.0"

STORAGE_POLICY_V188: Dict[str, Any] = {
    "schema": STORAGE_SCHEMA_V188,
    "local_storage_prefix": "cijie_learning_loop_v188_state_",
    "profiles_key": "cijie_learning_loop_v188_profiles",
    "current_profile_key": "cijie_learning_loop_v188_current_profile",
    "legacy_prefixes": [
        "cijie_learning_loop_v187_state_",
        "cijie_learning_loop_v186_state_",
        "cijie_learning_loop_v185_state_",
    ],
    "legacy_exact_fallbacks": [
        "cijie_learning_loop_v185_state",
        "cijie_learning_loop_v184_state",
    ],
    "idb_name": "cijie_learning_v188",
    "idb_store": "state",
    "revision_field": "rev",
    "timestamp_field": "updated_at",
    "mirror_profiles": True,
    "snapshots_keep": 5,
    "snapshot_every_revisions": 10,
    "conflict_resolution": "higher_rev_then_updated_at",
    "corrupt_state_policy": "quarantine_raw_then_try_idb_then_fresh",
    "snapshot_on": ["load", "profile_switch", "every_10_revisions", "before_reset", "before_import"],
    "no_cloud": True,
    "export_import": True,
    "v185_migration_fix": "prefix_with_trailing_underscore",
}

PWA_POLICY_V188: Dict[str, Any] = {
    "schema": PWA_SCHEMA_V188,
    "name": "词阶 CiJie 学习闭环 4.0（离线 PWA）",
    "short_name": "词阶 CiJie",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "theme_color": "#0f5c5c",
    "background_color": "#f7f2e7",
    "lang": "zh-CN",
    "cache_name": "cijie-pwa-v1.88.0",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
    "precache": ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"],
    "fetch_strategy": "same_origin_cache_first_then_network",
    "offline_shell": True,
    "external_resources": 0,
    "install_button": True,
    "boundary": "PWA 解决可安装与离线壳缓存，不新增音频、不替代真人复核；真实手机浏览器矩阵仍待实测。",
}


def _norm_word(w: str) -> str:
    return v184._norm(w)


def new_learning_state_v188(stage: str = "primary_high", week: int = 1, track: str = "core",
                            load_level: str = "standard") -> Dict[str, Any]:
    """创建 v1.88 状态；保留 v1.87 全部字段并加入 rev / updated_at。"""
    st = v187.new_learning_state_v187(stage, week, track, load_level=load_level)
    st["schema"] = STATE_SCHEMA_V188
    st["version"] = __version__
    st["rev"] = 0
    st["updated_at"] = ""
    return st


def normalize_state_v188(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """把 v1.85–v1.87 旧状态无损升级到 v1.88，补齐 rev / updated_at。"""
    st = copy.deepcopy(dict(state or {}))
    st = v187._ensure_state_v187(st)
    st["schema"] = STATE_SCHEMA_V188
    st["version"] = __version__
    try:
        st["rev"] = max(0, int(st.get("rev") or 0))
    except Exception:
        st["rev"] = 0
    ua = str(st.get("updated_at") or st.get("updated") or "")
    if ua and "T" not in ua:
        # 旧版只存日期：保留日期，补上午夜时间戳，保持可比性
        ua = ua[:10] + "T00:00:00"
    st["updated_at"] = ua
    return st


def record_practice_v188(state: Optional[Mapping[str, Any]], word: str, correct: bool,
                         mode: str = "dictation", date: Optional[str] = None,
                         rating: Optional[str] = None) -> Dict[str, Any]:
    st = normalize_state_v188(state)
    nxt = v187.record_practice_v187(st, word, correct, mode, date, rating=rating)
    nxt = normalize_state_v188(nxt)
    # 保留旧版 updated 日期字段（兼容教师报告/家长摘要），并推进修订号
    nxt["rev"] = int(st.get("rev") or 0) + 1
    day = v184._today(date)
    nxt["updated"] = day
    nxt["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    return nxt


def is_newer_state_v188(candidate: Optional[Mapping[str, Any]], current: Optional[Mapping[str, Any]]) -> bool:
    """判断 candidate 是否比 current 更新：先比 rev，再比 updated_at。"""
    if not isinstance(candidate, Mapping):
        return False
    if not isinstance(current, Mapping):
        return True

    def key(s: Mapping[str, Any]) -> tuple:
        try:
            rev = int(s.get("rev") or 0)
        except Exception:
            rev = 0
        return (rev, str(s.get("updated_at") or ""), str(s.get("updated") or ""))

    return key(candidate) > key(current)


def build_learning_insights_v188(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    """离线学习洞察：14 天练习趋势、连续打卡、到期量、易错词与下一步建议。

    纯粹是对本机历史记录的规则汇总，不做预测、不排名、不作为测评。
    """
    st = normalize_state_v188(state)
    today = v184._today(date)
    try:
        today_d = _date.fromisoformat(today)
    except Exception:
        today_d = _date.today()
        today = today_d.isoformat()
    history = [h for h in (st.get("history") or []) if isinstance(h, Mapping) and h.get("date")]
    by_day: Dict[str, Dict[str, int]] = {}
    for h in history:
        d = str(h.get("date"))[:10]
        row = by_day.setdefault(d, {"attempts": 0, "correct": 0})
        row["attempts"] += 1
        if h.get("correct"):
            row["correct"] += 1

    days: List[Dict[str, Any]] = []
    for offset in range(13, -1, -1):
        d = (today_d - timedelta(days=offset)).isoformat()
        row = by_day.get(d, {"attempts": 0, "correct": 0})
        acc = round(row["correct"] / row["attempts"], 3) if row["attempts"] else 0.0
        days.append({"date": d, "attempts": row["attempts"], "correct": row["correct"], "accuracy": acc})

    active = sorted(d for d, row in by_day.items() if row["attempts"] > 0)
    # 连续打卡：今天已练则从今天算，否则允许从昨天算（今天还没开始不打断）
    current_streak = 0
    cursor = today_d if today in by_day else today_d - timedelta(days=1)
    while cursor.isoformat() in by_day and by_day[cursor.isoformat()]["attempts"] > 0:
        current_streak += 1
        cursor -= timedelta(days=1)
    longest_streak = 0
    run = 0
    prev: Optional[_date] = None
    for d in active:
        try:
            cur = _date.fromisoformat(d)
        except Exception:
            continue
        run = run + 1 if prev is not None and (cur - prev).days == 1 else 1
        longest_streak = max(longest_streak, run)
        prev = cur

    total_attempts = len(history)
    total_correct = sum(1 for h in history if h.get("correct"))
    overall_accuracy = round(total_correct / total_attempts, 3) if total_attempts else 0.0

    cards = st.get("cards") or {}
    due_today = 0
    overdue = 0
    leech: List[Dict[str, Any]] = []
    for w, c in cards.items():
        if not isinstance(c, Mapping):
            continue
        due = str(c.get("due") or "")
        if due and due <= today:
            due_today += 1
        if due and due < today:
            overdue += 1
        attempts = int(c.get("attempts") or 0)
        correct = int(c.get("correct") or 0)
        if attempts >= 3 and correct / attempts < 0.6:
            leech.append({"word": w, "attempts": attempts, "correct": correct,
                          "accuracy": round(correct / attempts, 3)})
    leech.sort(key=lambda r: (r["accuracy"], -r["attempts"], r["word"]))

    mastery = v187.build_mastery_profile_v187(st, today)
    touched = int(mastery.get("words_profiled") or 0)
    stable = int(mastery.get("stable_words") or 0)
    mastered = int(mastery.get("mastered_words") or 0)
    dim_counts = mastery.get("level_counts") or {}

    if total_attempts == 0:
        rec = {"code": "start_today", "zh": "今天先完成 1 轮 5 分钟的听音选义或看词选义，建立第一份练习记录。"}
    elif due_today > 0:
        rec = {"code": "review_due", "zh": f"先复习 {due_today} 个到期词（其中 {overdue} 个已过期），再开始新词。"}
    elif len(leech) > 0:
        rec = {"code": "fix_leech", "zh": f"用听写或看中文写英文集中练 {min(3, len(leech))} 个易错词："
                                         + "、".join(x["word"] for x in leech[:3]) + "。"}
    elif current_streak >= 3:
        rec = {"code": "keep_streak", "zh": f"已连续练习 {current_streak} 天；今天保持 10–15 分钟，优先做 1 次口头复述。"}
    else:
        rec = {"code": "continue", "zh": "按今日计划完成核心任务，再用 3 分钟回看 2 个最不熟的词。"}

    next_actions: List[Dict[str, str]] = []
    if due_today > 0:
        next_actions.append({"type": "review_due", "label": f"到期复习 {due_today} 词",
                             "detail": "进入今日计划或练习队列，优先处理已过期词。"})
    if leech:
        next_actions.append({"type": "leech", "label": f"易错词 {len(leech)} 个",
                             "detail": "用听写与看中文写英文交替练习，答对后再隔日复习。"})
    if touched < 10:
        next_actions.append({"type": "explore", "label": "本周目标词 25 个",
                             "detail": "先读本周词境读本，再开始四维练习。"})
    if not next_actions:
        next_actions.append({"type": "output", "label": "3 分钟口头复述",
                             "detail": "读完本周读本后，用中文说出主要事件，再挑 1 个目标词造句。"})

    return {
        "schema": INSIGHTS_SCHEMA_V188,
        "version": __version__,
        "date": today,
        "rule_based": True,
        "not_assessment": True,
        "not_a_grade": True,
        "window_days": 14,
        "days": days,
        "active_days_14": sum(1 for d in days if d["attempts"] > 0),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_attempts": total_attempts,
        "overall_accuracy": overall_accuracy,
        "due_today": due_today,
        "overdue": overdue,
        "leech_words": leech[:8],
        "leech_count": len(leech),
        "touched_words": touched,
        "stable_words": stable,
        "mastered_words": mastered,
        "dimension_level_counts": dim_counts,
        "recommendation": rec,
        "next_actions": next_actions[:3],
        "boundary": "仅汇总本机练习记录，用于安排复习与家长沟通；不是标准化测评、不预测成绩、不排名。",
    }


def classify_review_hint_v188(row: Mapping[str, Any]) -> Dict[str, Any]:
    """对 v1.87 的 33 条 AI 模拟 revise_hint 做确定性复核校准。

    只改进规则误报判定，不改变 human_review=false，也不删除原始提示。
    """
    ex = str(row.get("ex") or "").strip()
    word = str(row.get("word") or "").strip().lower()
    codes: List[str] = []
    remaining: List[str] = []
    for raw in row.get("reasons") or []:
        code = str(raw).split(":", 1)[0].strip()
        if code == "example_punctuation":
            stripped = ex.rstrip("\"'”’)]}）】》」』")
            if stripped.endswith((".", "!", "?", "…")):
                codes.append("quoted_or_bracketed_sentence_end_is_valid")
            else:
                remaining.append(raw)
        elif code == "word_repeated":
            whole = len(re.findall(r"\b" + re.escape(word) + r"\b", ex, flags=re.IGNORECASE)) if word else 0
            if whole <= 1:
                codes.append("substring_or_hyphen_false_positive")
            elif word in {"paper", "zero"} or (word == "aid" and "first-aid" in ex.lower()):
                codes.append("natural_repetition_in_fixed_phrase_or_compound")
            elif whole == 2:
                codes.append("natural_repetition_does_not_hurt_naturalness")
            else:
                remaining.append(raw)
        elif code == "translation_ratio":
            codes.append("short_gloss_or_translation_ratio_threshold")
        else:
            remaining.append(raw)
    classification = "needs_human_spotcheck" if remaining else "likely_false_positive"
    if not codes:
        codes = ["no_rule_trigger"]
    return {
        "schema": CALIBRATION_SCHEMA_V188,
        "stage": row.get("stage"), "track": row.get("track"), "word": row.get("word"),
        "ex": ex, "flags": list(row.get("flags") or []),
        "original_reasons": list(row.get("reasons") or []),
        "v188_reason_codes": codes,
        "remaining_reasons": remaining,
        "classification": classification,
        "suggested_only_not_human_review": True,
        "human_review": False,
    }


def build_learning_pack_v188() -> Dict[str, Any]:
    """v1.88 学习包：在 v1.87 基础上加入存储韧性、PWA 契约与洞察说明。"""
    base = v187.build_learning_pack_v187()
    pack = copy.deepcopy(base)
    pack.update({
        "schema": PACK_SCHEMA_V188,
        "app_schema": APP_SCHEMA_V188,
        "version": __version__,
        "kind": "learning_engine_v188",
        "storage_contract": copy.deepcopy(STORAGE_POLICY_V188),
        "pwa_contract": copy.deepcopy(PWA_POLICY_V188),
        "insights_model": {
            "schema": INSIGHTS_SCHEMA_V188,
            "rule_based": True,
            "not_assessment": True,
            "window_days": 14,
            "metrics": ["active_days_14", "current_streak", "longest_streak", "overall_accuracy",
                        "due_today", "overdue", "leech_words", "stable_words", "mastered_words"],
            "note": "只汇总本机 history / cards / skill_mastery，不预测成绩、不排名。",
        },
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "可安装 PWA 离线包（manifest + service worker + 192/512 图标）",
            "数据防丢 3.0：rev/updated_at 冲突合并、IndexedDB 档案镜像、最近 5 次自动快照",
            "v1.85/v1.86/v1.87 旧状态迁移（修复 v1.85 前缀缺下划线问题）",
            "14 天学习洞察与下一步建议（规则统计，不是测评）",
            "33 条 AI 模拟提示确定性校准（规则复核，不冒充人工）",
        ])),
        "boundary": (base.get("boundary") or "") + " v1.88 新增 PWA 可安装包、存储快照/恢复与 14 天学习洞察；"
                    "仍为 synthetic=true / human_review=false，真实学生数据 0、随包音频 0；"
                    "PWA 仅完成桌面 Chromium 无头实测，真实手机浏览器矩阵仍待实测。",
    })
    return pack


def learning_pack_v188_public() -> Dict[str, Any]:
    return build_learning_pack_v188()