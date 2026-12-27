"""v1.80 学习引擎：输出反馈（拼写错因诊断 + 中译英自动预检）、错词本导出与真实试点可用性问卷工具。

设计原则：
- 不增删冻结主词库/主内容库；在 v1.79 300 词学习包基础上补齐“输出之后怎么反馈、错词怎么带走”。
- 所有诊断规则为项目原创、透明、可解释的启发式，不是心理测量模型，也不冒充教师评分。
- 全部词卡内容仍为 AI 辅助原创：synthetic=true / human_review=false；本模块不产生真实学生数据。
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from . import __version__
from .learning_loop_v179 import (
    APP_STATE_SCHEMA as APP_STATE_SCHEMA_V179,
    MASTERY_LABELS,
    build_launch_pack_v179,
    pack_stats_v179,
)

APP_STATE_SCHEMA = "cijie-learning-app-state-1.2"
FEEDBACK_SCHEMA = "cijie-output-feedback-1.0"
SPELLING_DIAGNOSIS_SCHEMA = "cijie-spelling-diagnosis-1.0"
MISTAKE_BOOK_SCHEMA = "cijie-mistake-book-1.0"
USABILITY_SURVEY_SCHEMA = "cijie-usability-survey-1.0"

VOWELS = set("aeiou")
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "so", "to", "of", "in", "on", "at", "for", "with", "from",
    "by", "as", "is", "are", "was", "were", "be", "been", "am", "do", "does", "did", "has", "have",
    "had", "it", "its", "this", "that", "these", "those", "i", "you", "he", "she", "we", "they",
    "my", "your", "his", "her", "our", "their", "me", "him", "us", "them", "there", "here",
}

_CONTRACTIONS = {
    "i'm": "i am", "it's": "it is", "he's": "he is", "she's": "she is", "that's": "that is",
    "there's": "there is", "what's": "what is", "we're": "we are", "they're": "they are",
    "you're": "you are", "don't": "do not", "doesn't": "does not", "didn't": "did not",
    "isn't": "is not", "aren't": "are not", "wasn't": "was not", "weren't": "were not",
    "can't": "cannot", "cannot": "can not", "couldn't": "could not", "won't": "will not",
    "wouldn't": "would not", "shouldn't": "should not", "haven't": "have not",
    "hasn't": "has not", "hadn't": "had not", "let's": "let us",
}

_IRREGULAR_FORMS = {
    "be": ("am", "is", "are", "was", "were", "been", "being"),
    "have": ("has", "had", "having"), "do": ("does", "did", "done", "doing"),
    "go": ("goes", "went", "gone", "going"), "make": ("makes", "made", "making"),
    "take": ("takes", "took", "taken", "taking"), "see": ("sees", "saw", "seen", "seeing"),
    "come": ("comes", "came", "coming"), "get": ("gets", "got", "gotten", "getting"),
    "give": ("gives", "gave", "given", "giving"), "know": ("knows", "knew", "known", "knowing"),
    "think": ("thinks", "thought", "thinking"), "find": ("finds", "found", "finding"),
    "tell": ("tells", "told", "telling"), "say": ("says", "said", "saying"), "put": ("puts", "putting"),
    "read": ("reads", "reading"), "write": ("writes", "wrote", "written", "writing"),
    "buy": ("buys", "bought", "buying"), "bring": ("brings", "brought", "bringing"),
    "eat": ("eats", "ate", "eaten", "eating"), "drink": ("drinks", "drank", "drunk", "drinking"),
    "run": ("runs", "ran", "running"), "sit": ("sits", "sat", "sitting"),
    "stand": ("stands", "stood", "standing"), "teach": ("teaches", "taught", "teaching"),
    "learn": ("learns", "learned", "learnt", "learning"), "leave": ("leaves", "left", "leaving"),
    "feel": ("feels", "felt", "feeling"), "sleep": ("sleeps", "slept", "sleeping"),
    "speak": ("speaks", "spoke", "spoken", "speaking"), "swim": ("swims", "swam", "swum", "swimming"),
    "sing": ("sings", "sang", "sung", "singing"), "draw": ("draws", "drew", "drawn", "drawing"),
    "grow": ("grows", "grew", "grown", "growing"), "throw": ("throws", "threw", "thrown", "throwing"),
    "fly": ("flies", "flew", "flown", "flying"), "wear": ("wears", "wore", "worn", "wearing"),
    "win": ("wins", "won", "winning"), "lose": ("loses", "lost", "losing"),
    "meet": ("meets", "met", "meeting"), "send": ("sends", "sent", "sending"),
    "spend": ("spends", "spent", "spending"), "build": ("builds", "built", "building"),
    "keep": ("keeps", "kept", "keeping"), "hold": ("holds", "held", "holding"),
    "hear": ("hears", "heard", "hearing"), "pay": ("pays", "paid", "paying"),
    "sell": ("sells", "sold", "selling"), "drive": ("drives", "drove", "driven", "driving"),
    "ride": ("rides", "rode", "ridden", "riding"), "wake": ("wakes", "woke", "woken", "waking"),
    "choose": ("chooses", "chose", "chosen", "choosing"), "forget": ("forgets", "forgot", "forgotten", "forgetting"),
    "begin": ("begins", "began", "begun", "beginning"), "break": ("breaks", "broke", "broken", "breaking"),
    "child": ("children",), "man": ("men",), "woman": ("women",), "person": ("people",),
    "foot": ("feet",), "tooth": ("teeth",), "mouse": ("mice",), "goose": ("geese",),
    "good": ("better", "best"), "bad": ("worse", "worst"), "many": ("more", "most"),
    "much": ("more", "most"), "little": ("less", "least"), "far": ("farther", "farthest", "further", "furthest"),
}


def _is_cvc(w: str) -> bool:
    return (len(w) >= 3 and w[-1] not in VOWELS and w[-1] not in "wxy" and w[-2] in VOWELS
            and w[-3] not in VOWELS)


def target_word_forms(word: str) -> List[str]:
    """返回目标词常见屈折/大小写不敏感形式，用于中译英“是否用上目标词”的宽松预检。"""
    w = re.sub(r"[^a-z]", "", str(word or "").lower())
    if not w:
        return []
    forms = {w}
    forms.update(_IRREGULAR_FORMS.get(w, ()))
    forms.add(w + "s")
    if w.endswith(("s", "x", "z", "ch", "sh", "o")):
        forms.add(w + "es")
    if w.endswith("y") and len(w) > 1 and w[-2] not in VOWELS:
        forms.update({w[:-1] + "ies", w[:-1] + "ied", w[:-1] + "ier", w[:-1] + "iest"})
    else:
        forms.add(w + "ed")
        forms.add(w + "ing")
        forms.add(w + "er")
        forms.add(w + "est")
    if w.endswith("e") and len(w) > 2:
        stem = w[:-1]
        forms.update({stem + "ing", stem + "er", stem + "est"})
    if _is_cvc(w):
        forms.update({w + w[-1] + "ed", w + w[-1] + "ing", w + w[-1] + "er", w + w[-1] + "est"})
    return sorted(f for f in forms if f)


def normalize_answer(text: str) -> str:
    """中译英预检归一化：小写、展开常见缩写、去标点、压缩空白。"""
    s = str(text or "").lower().replace("’", "'").replace("‘", "'")
    s = re.sub(r"[^a-z0-9'\s]", " ", s)
    tokens: List[str] = []
    for tok in s.split():
        tok = tok.strip("'")
        if tok in _CONTRACTIONS:
            tokens.extend(_CONTRACTIONS[tok].split())
        else:
            tokens.append(tok.replace("'", ""))
    return " ".join(t for t in tokens if t)


def _target_used(target: str, normalized_answer: str) -> bool:
    tokens = set(normalized_answer.split())
    forms = set(target_word_forms(target))
    if not forms:
        return False
    if tokens & forms:
        return True
    # 允许简单地去掉词尾 e 的常见派生拼写（如 make→making 已覆盖；这里兜底）
    stems = {f[:-1] for f in forms if len(f) > 3 and f.endswith("e")}
    return bool(tokens & stems)


def check_translation_answer(user_answer: str, quiz_zh: Mapping[str, Any], *,
                             acceptable: Optional[Sequence[str]] = None,
                             min_word_ratio: float = 0.55) -> Dict[str, Any]:
    """中译英“轻量自动预检”。只检查目标词与长度，不判语法对错；最终仍由学生对照参考自评。"""
    reference = str(quiz_zh.get("answer", "") or "")
    target = str(quiz_zh.get("target", "") or "")
    user_norm = normalize_answer(user_answer)
    ref_norm = normalize_answer(reference)
    ref_tokens = ref_norm.split()
    u_tokens = user_norm.split()
    ratio = round(len(u_tokens) / max(1, len(ref_tokens)), 2) if ref_norm else 0.0
    result: Dict[str, Any] = {
        "schema": FEEDBACK_SCHEMA, "kind": "translation_precheck",
        "user_normalized": user_norm, "reference_normalized": ref_norm, "target": target,
        "target_used": False, "length_ratio": ratio, "accepted": False, "verdict": "empty",
        "codes": [], "message_zh": "", "self_check_required": True,
    }
    if not user_norm:
        result.update({"codes": ["empty"], "message_zh": "还没有写句子。可以先写一版，再对照参考答案自评。"})
        return result
    exact = bool(ref_norm) and user_norm == ref_norm
    alternates = [normalize_answer(a) for a in (acceptable or []) if str(a or "").strip()]
    if not exact and alternates and user_norm in alternates:
        exact = True
    used = _target_used(target, user_norm) if target else True
    result["target_used"] = used
    if exact:
        result.update({"accepted": True, "verdict": "exact", "codes": ["exact_match"],
                       "message_zh": "自动预检：和参考答案完全一致（忽略大小写、标点与缩写写法）。"})
        return result
    if used and ratio >= min_word_ratio:
        result.update({"accepted": True, "verdict": "likely_ok", "codes": ["target_used", "meaning_check_needed"],
                       "message_zh": f"自动预检：已用上目标词 “{target}”，句子长度也接近参考答案。请对照参考答案，自己检查句意和语法是否基本正确。"})
    elif used:
        result.update({"verdict": "too_short", "codes": ["target_used", "too_short"],
                       "message_zh": f"自动预检：已用上目标词 “{target}”，但句子明显比参考答案短，可能少了主语、动作或地点。可以补全后再对照参考答案。"})
    elif ratio >= min_word_ratio:
        result.update({"verdict": "missing_target", "codes": ["missing_target", "meaning_check_needed"],
                       "message_zh": f"自动预检：没有检测到目标词 “{target}”（含常见变形）。题目要求尽量用上它，可以改写后对照参考答案；如果你用了同义表达，以自评时对照参考答案为准。"})
    else:
        result.update({"verdict": "partial", "codes": ["missing_target", "too_short"],
                       "message_zh": f"自动预检：既没有检测到目标词 “{target}”，句子也偏短。先补全句子，再对照参考答案自评。"})
    return result


def _edit_ops(user: str, target: str) -> List[tuple]:
    """最小编辑脚本（替换/删除/插入），用于拼写错因归类。"""
    n, m = len(user), len(target)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if user[i - 1] == target[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j - 1] + cost, dp[i - 1][j] + 1, dp[i][j - 1] + 1)
    ops: List[tuple] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + (0 if user[i - 1] == target[j - 1] else 1):
            ops.append(("match" if user[i - 1] == target[j - 1] else "sub", user[i - 1], target[j - 1]))
            i -= 1
            j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(("extra", user[i - 1], ""))
            i -= 1
        else:
            ops.append(("missing", "", target[j - 1]))
            j -= 1
    ops.reverse()
    return ops


def diagnose_spelling(user_answer: str, target_word: str) -> Dict[str, Any]:
    """拼写错因诊断：正确 / 少字母 / 多字母 / 相邻换位 / 元音混淆 / 字母替换 / 多处差异。"""
    raw = str(user_answer or "").strip()
    u = re.sub(r"[^a-z]", "", raw.lower())
    t = re.sub(r"[^a-z]", "", str(target_word or "").lower())
    out: Dict[str, Any] = {
        "schema": SPELLING_DIAGNOSIS_SCHEMA, "kind": "spelling_diagnosis", "user": raw, "target": target_word,
        "correct": False, "error_type": "empty", "distance": len(t),
        "missing_letters": [], "extra_letters": [], "substitutions": [], "swapped_pair": "",
        "message_zh": "", "hint_zh": "",
    }
    if not u:
        out.update({"message_zh": "还没有输入拼写。", "hint_zh": f"提示：共 {len(t)} 个字母，首字母 {t[:1].upper()}。"})
        return out
    if u == t:
        out.update({"correct": True, "error_type": "correct", "distance": 0, "message_zh": "拼写正确。"})
        return out
    # 相邻字母换位：长度相同且恰有一对相邻字符互换
    if len(u) == len(t):
        diff = [k for k in range(len(u)) if u[k] != t[k]]
        if (len(diff) == 2 and diff[1] == diff[0] + 1 and u[diff[0]] == t[diff[1]]
                and u[diff[1]] == t[diff[0]]):
            pair = t[diff[0]:diff[1] + 1]
            out.update({"error_type": "transposition", "distance": 1, "swapped_pair": pair,
                        "message_zh": f"相邻字母写反了：应该是 “{pair}”，你写成了 “{pair[::-1]}”。",
                        "hint_zh": f"记住正确顺序 {pair}，把单词分成小块再写一遍。"})
            return out
    ops = _edit_ops(u, t)
    missing = [b for op, a, b in ops if op == "missing"]
    extra = [a for op, a, b in ops if op == "extra"]
    subs = [(a, b) for op, a, b in ops if op == "sub"]
    dist = len(missing) + len(extra) + len(subs)
    out.update({"distance": dist, "missing_letters": missing, "extra_letters": extra,
                "substitutions": [f"{a}→{b}" for a, b in subs]})
    if subs and not missing and not extra:
        if all(a in VOWELS and b in VOWELS for a, b in subs):
            pairs = "、".join(f"{a}→{b}" for a, b in subs)
            out.update({"error_type": "vowel_confusion",
                        "message_zh": f"元音字母写错了（{pairs}）。",
                        "hint_zh": "结合发音核对元音字母，再完整写一遍。"})
        else:
            pairs = "、".join(f"{a}→{b}" for a, b in subs)
            out.update({"error_type": "letter_substitution",
                        "message_zh": f"有字母写成了别的字母（{pairs}）。",
                        "hint_zh": "逐字母核对正确拼写，标出写错的那一位。"})
    elif missing and not extra and not subs:
        letters = "、".join(missing)
        out.update({"error_type": "missing_letter",
                    "message_zh": f"少写了字母：{letters}。",
                    "hint_zh": f"正确单词共 {len(t)} 个字母，可以按音节分块记忆，再完整写一遍。"})
    elif extra and not missing and not subs:
        letters = "、".join(extra)
        out.update({"error_type": "extra_letter",
                    "message_zh": f"多写了字母：{letters}。",
                    "hint_zh": f"正确单词共 {len(t)} 个字母，写完从左到右逐个核对。"})
    else:
        out.update({"error_type": "multiple_errors",
                    "message_zh": f"有多处拼写差异（少 {len(missing)} 个、多 {len(extra)} 个、替换 {len(subs)} 处）。",
                    "hint_zh": f"正确单词：{t}。先读两遍，再遮住分音节重写。"})
    return out


ERROR_TYPE_LABELS = {
    "correct": "正确", "empty": "未作答", "missing_letter": "少写字母", "extra_letter": "多写字母",
    "transposition": "相邻字母写反", "vowel_confusion": "元音混淆", "letter_substitution": "字母替换",
    "multiple_errors": "多处差异",
}
ERROR_ADVICE = {
    "missing_letter": "按音节分块记忆，写完数一数字母个数。",
    "extra_letter": "写完逐字母核对，特别留意不发音字母。",
    "transposition": "记住易错字母对的顺序，抄写 3 遍并遮住默写。",
    "vowel_confusion": "结合发音核对元音字母，再完整默写。",
    "letter_substitution": "标出写错的位置，逐字母核对后默写。",
    "multiple_errors": "先朗读正确单词，再分音节重写 3 遍。",
}


def spelling_error_stats(history: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """统计拼写作答的错因分布（仅基于本机匿名记录）。"""
    counts: Counter = Counter()
    total = 0
    wrong = 0
    for h in history or []:
        if not isinstance(h, Mapping) or h.get("type") != "production" or h.get("kind") != "spell":
            continue
        total += 1
        if int(h.get("correct", 0)) == 1:
            continue
        wrong += 1
        etype = str(h.get("error_type") or "unknown")
        counts[etype] += 1
    dist = {k: {"count": v, "label": ERROR_TYPE_LABELS.get(k, "其他"),
                "pct": round(100.0 * v / wrong, 1) if wrong else 0.0}
            for k, v in counts.most_common()}
    return {"total_spelling": total, "wrong_spelling": wrong, "distribution": dist}


def build_launch_pack_v180(*, limit: int = 300, seed: int = 178) -> Dict[str, Any]:
    """v1.80 学习包：在 v1.79 包上更新版本、状态 schema（1.2）与输出反馈策略说明。"""
    pack = build_launch_pack_v179(limit=limit, seed=seed)
    pack["version"] = __version__
    pack["app_schema"] = APP_STATE_SCHEMA
    pack["legacy_app_schemas"] = [APP_STATE_SCHEMA_V179, "cijie-learning-app-state-1.0"]
    pack["feedback_policy"] = {
        "schema": FEEDBACK_SCHEMA,
        "spelling_diagnosis": SPELLING_DIAGNOSIS_SCHEMA,
        "translation_precheck": "目标词命中（含常见变形）+ 长度比例预检；只做提示，不判语法对错，最终由学生对照参考自评。",
        "error_types": ERROR_TYPE_LABELS,
        "note": "项目原创透明启发式，不是自动评分或教师评分。",
    }
    return pack


def pack_stats_v180(pack: Mapping[str, Any]) -> Dict[str, Any]:
    st = pack_stats_v179(pack)
    st["version"] = pack.get("version", __version__)
    return st


def _mistake_items(cards: Sequence[Mapping[str, Any]], records: Mapping[str, Mapping[str, Any]],
                   history: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    err_by_word: Dict[str, Counter] = {}
    for h in history or []:
        if not isinstance(h, Mapping) or int(h.get("correct", 0)) == 1:
            continue
        w = str(h.get("word") or "")
        etype = str(h.get("error_type") or "")
        if not w:
            continue
        err_by_word.setdefault(w, Counter())
        if etype:
            err_by_word[w][etype] += 1
    items: List[Dict[str, Any]] = []
    for c in cards:
        w = c.get("w")
        rec = records.get(w) if isinstance(records, Mapping) else None
        if not isinstance(rec, Mapping):
            continue
        lapses = int(rec.get("lapses", 0) or 0)
        wrong_hist = err_by_word.get(w, Counter())
        if lapses <= 0 and not wrong_hist:
            continue
        attempts = int(rec.get("attempts", 0) or 0)
        correct = int(rec.get("correct", 0) or 0)
        stage = int(rec.get("stage", 0) or 0)
        top_type = wrong_hist.most_common(1)[0][0] if wrong_hist else ""
        advice = ERROR_ADVICE.get(top_type, "先看例句与译文，再遮住中文默写一遍。")
        items.append({
            "word": w,
            "zh": c.get("zh", ""),
            "ipa": c.get("ipa", ""),
            "pos_zh": c.get("pos_zh", ""),
            "band": c.get("band", ""),
            "attempts": attempts,
            "correct": correct,
            "accuracy_pct": round(100.0 * correct / attempts, 1) if attempts else 0.0,
            "lapses": lapses,
            "stage": stage,
            "mastery_label": MASTERY_LABELS.get(stage, MASTERY_LABELS[0]),
            "error_types": dict(wrong_hist),
            "top_error_type": top_type,
            "top_error_label": ERROR_TYPE_LABELS.get(top_type, ""),
            "advice_zh": advice,
            "spell_hint": (c.get("quiz_spell") or {}).get("hint", ""),
            "example": c.get("ex", ""),
            "example_zh": c.get("ex_zh", ""),
        })
    items.sort(key=lambda x: (-x["lapses"], x["accuracy_pct"], x["word"]))
    return items


def build_mistake_book(cards: Sequence[Mapping[str, Any]],
                       records: Mapping[str, Mapping[str, Any]],
                       history: Optional[Sequence[Mapping[str, Any]]] = None, *,
                       limit: int = 60) -> Dict[str, Any]:
    """根据本机匿名作答记录生成错词本（不含任何真实学生身份信息）。"""
    hist = list(history or [])
    items = _mistake_items(cards, records or {}, hist)
    total_errors = sum(len(x["error_types"]) for x in items)
    type_totals: Counter = Counter()
    for x in items:
        for k, v in x["error_types"].items():
            type_totals[k] += v
    by_type = {k: {"count": v, "label": ERROR_TYPE_LABELS.get(k, "其他")} for k, v in type_totals.most_common()}
    truncated = max(0, len(items) - max(0, int(limit)))
    shown = items[: max(0, int(limit))]
    return {
        "schema": MISTAKE_BOOK_SCHEMA,
        "version": __version__,
        "kind": "mistake_book_from_local_anonymous_state" if shown else "mistake_book_blank",
        "synthetic": False,
        "real_human_data": False,
        "human_review": False,
        "local_anonymous_only": True,
        "items": shown,
        "total_words_with_mistakes": len(items),
        "truncated_count": truncated,
        "by_error_type": by_type,
        "spelling_stats": spelling_error_stats(hist),
        "note": "仅根据当前浏览器导出的匿名学习记录汇总；不是标准化测评或教师诊断。",
    }


def render_mistake_book_markdown(book: Mapping[str, Any], *, title: str = "我的错词本") -> str:
    lines = [f"# {title}", "",
             f"> 词阶 CiJie v{book.get('version', __version__)} · 错词本（由本机匿名学习记录导出，不是成绩单或测评报告）",
             ""]
    if not book.get("items"):
        lines += ["## 暂无错词记录", "",
                  "完成离线学习应用中的每日学习后，拼写或中译英做错的词会自动进入错词本。",
                  "", "重写练习区：", "", "1. __________　2. __________　3. __________", ""]
        return "\n".join(lines)
    if book.get("synthetic") is True:
        lines += ["> 标记：本文件由 AI 构造示例或规则测试生成（synthetic=true / human_review=false），不是真实学生数据。", ""]
    by_type = book.get("by_error_type") or {}
    total_typed = sum(int(v.get("count", 0)) for v in by_type.values() if isinstance(v, dict))
    type_text = "、".join(
        f"{v.get('label', k)} {v.get('count', 0)} 次（{round(v.get('count', 0) / max(1, total_typed) * 100)}%）"
        for k, v in sorted(by_type.items(), key=lambda kv: (-int(kv[1].get("count", 0)), kv[0]))
        if isinstance(v, dict)
    ) or "暂无"
    lines += [f"- 错词数量：{book.get('total_words_with_mistakes', 0)} 词"
              + (f"（本页显示前 {len(book.get('items', []))} 词，其余 {book.get('truncated_count', 0)} 词请在应用中查看）" if book.get("truncated_count") else ""),
              f"- 拼写错因分布：{type_text}", ""]
    for idx, it in enumerate(book.get("items", []), 1):
        lines += [
            f"## {idx}. {it['word']}　/{it['ipa']}/　{it['band']} · {it['mastery_label']}",
            f"- 释义：{it['zh']}",
            f"- 出错情况：累计错误 {it['lapses']} 次；练习 {it['attempts']} 次，正确 {it['correct']} 次（{it['accuracy_pct']}%）"
            + (f"；主要错因：{it['top_error_label']}" if it.get("top_error_label") else ""),
            f"- 复习提示：{it['advice_zh']}",
            f"- 例句：{it['example']}",
            f"- 译文：{it['example_zh']}",
            "- 重写：____________________　遮住中文默写：____________________",
            "",
        ]
    lines += ["---", "", "说明：错词本根据本机匿名学习记录自动生成，不是标准化测评、成绩单或教师诊断；建议打印后先看提示、再遮住中文默写，第二天回看一次。", ""]
    return "\n".join(lines)


USABILITY_ITEMS: List[Dict[str, str]] = [
    {"id": "u1", "text": "打开离线学习页就能开始学，不需要额外安装或登录。"},
    {"id": "u2", "text": "每天 15 分钟左右的节奏，我能坚持完成。"},
    {"id": "u3", "text": "拼写后告诉我错在哪里（漏字母、写反顺序等）的提示对我有帮助。"},
    {"id": "u4", "text": "中译英自动预检让我更清楚自己的句子缺什么。"},
    {"id": "u5", "text": "周报和错词本能帮助我知道下一步该复习什么。"},
    {"id": "u6", "text": "我愿意在接下来 6 周继续使用这套衔接营。"},
]
USABILITY_SCALE = {"1": "很不同意", "2": "不太同意", "3": "一般", "4": "比较同意", "5": "很同意"}


def summarize_usability(responses: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """汇总可用性问卷（1–5 分）。没有 responses 时如实标记 awaited，不生成任何虚构结果。"""
    per_item: Dict[str, Dict[str, Any]] = {}
    valid_total = 0
    all_scores: List[int] = []
    for item in USABILITY_ITEMS:
        scores = []
        for row in responses or []:
            if not isinstance(row, Mapping):
                continue
            raw = row.get(item["id"])
            if raw is None:
                continue
            try:
                val = int(raw)
            except (TypeError, ValueError):
                continue
            if 1 <= val <= 5:
                scores.append(val)
        per_item[item["id"]] = {
            "text": item["text"], "n": len(scores),
            "mean": round(sum(scores) / len(scores), 2) if scores else None,
        }
        valid_total += len(scores)
        all_scores.extend(scores)
    overall = round(sum(all_scores) / len(all_scores), 2) if all_scores else None
    return {
        "schema": USABILITY_SURVEY_SCHEMA,
        "kind": "usability_survey_aggregate",
        "items": per_item,
        "total_valid_item_responses": valid_total,
        "overall_mean": overall,
        "scale": USABILITY_SCALE,
        "status": "awaiting_human_data" if not valid_total else "computed_from_supplied_responses",
        "evidence_note": "可用性问卷只反映使用体验，不是学习效果或提分证据；未收到真实答卷时不产生任何结果。",
    }


__all__ = [
    "APP_STATE_SCHEMA", "FEEDBACK_SCHEMA", "SPELLING_DIAGNOSIS_SCHEMA", "MISTAKE_BOOK_SCHEMA",
    "USABILITY_SURVEY_SCHEMA", "ERROR_TYPE_LABELS", "ERROR_ADVICE", "USABILITY_ITEMS", "USABILITY_SCALE",
    "target_word_forms", "normalize_answer", "check_translation_answer", "diagnose_spelling",
    "spelling_error_stats", "build_launch_pack_v180", "pack_stats_v180", "build_mistake_book",
    "render_mistake_book_markdown", "summarize_usability",
]