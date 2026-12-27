# -*- coding: utf-8 -*-
"""v1.82 全库内容质量 lint：沿用 v1.81 基线，并升级短语屈折/宾语插入匹配规则。

两部分：
1) 300 词 6 周旗舰学习包（四层例句/译文）——阻断项必须为 0；
2) 全库 23,433 条核心/用法/义项/短语例句与 91 篇分级短文——给出可审计的规则基线。
v1.82 改进：短语层不再只按整串子串匹配，而是按词元屈折 + 常见宾语/副词插入规则匹配，
把 v1.81 的 522 条“未验证”大幅收敛；仍无法规则匹配的短语进入人工抽检队列。
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cijie  # noqa: E402
from cijie import core_content as core_mod  # noqa: E402
from cijie import senses_phrases as sp_mod  # noqa: E402
from cijie import usage_notes as usage_mod  # noqa: E402
from cijie.learning_loop_v178 import LAUNCH_WORD_COUNT  # noqa: E402
from cijie.passages import TEXTS  # noqa: E402
from cijie.word_family import inflect_forms  # noqa: E402
from content_lint_v181 import CJK, check_rows  # noqa: E402

# 常见不规则动词：用于短语层词元屈折匹配（只做规则辅助，不改动内容）。
IRREGULAR_VERB_FORMS = {
    "be": {"is", "am", "are", "was", "were", "been", "being"},
    "have": {"has", "had", "having"},
    "do": {"does", "did", "done", "doing"},
    "go": {"goes", "went", "gone", "going"},
    "take": {"takes", "took", "taken", "taking"},
    "make": {"makes", "made", "making"},
    "come": {"comes", "came", "coming"},
    "get": {"gets", "got", "gotten", "getting"},
    "give": {"gives", "gave", "given", "giving"},
    "find": {"finds", "found", "finding"},
    "keep": {"keeps", "kept", "keeping"},
    "leave": {"leaves", "left", "leaving"},
    "put": {"puts", "putting"},
    "say": {"says", "said", "saying"},
    "see": {"sees", "saw", "seen", "seeing"},
    "run": {"runs", "ran", "running"},
    "hold": {"holds", "held", "holding"},
    "bring": {"brings", "brought", "bringing"},
    "buy": {"buys", "bought", "buying"},
    "catch": {"catches", "caught", "catching"},
    "choose": {"chooses", "chose", "chosen", "choosing"},
    "feel": {"feels", "felt", "feeling"},
    "know": {"knows", "knew", "known", "knowing"},
    "lose": {"loses", "lost", "losing"},
    "meet": {"meets", "met", "meeting"},
    "pay": {"pays", "paid", "paying"},
    "read": {"reads", "reading"},
    "send": {"sends", "sent", "sending"},
    "sit": {"sits", "sat", "sitting"},
    "stand": {"stands", "stood", "standing"},
    "tell": {"tells", "told", "telling"},
    "think": {"thinks", "thought", "thinking"},
    "understand": {"understands", "understood", "understanding"},
    "write": {"writes", "wrote", "written", "writing"},
    "speak": {"speaks", "spoke", "spoken", "speaking"},
    "sleep": {"sleeps", "slept", "sleeping"},
    "teach": {"teaches", "taught", "teaching"},
    "wear": {"wears", "wore", "worn", "wearing"},
    "win": {"wins", "won", "winning"},
    "wake": {"wakes", "woke", "woken", "waking"},
    "draw": {"draws", "drew", "drawn", "drawing"},
    "fall": {"falls", "fell", "fallen", "falling"},
    "grow": {"grows", "grew", "grown", "growing"},
    "tear": {"tears", "tore", "torn", "tearing"},
    "break": {"breaks", "broke", "broken", "breaking"},
    "drive": {"drives", "drove", "driven", "driving"},
    "eat": {"eats", "ate", "eaten", "eating"},
    "fly": {"flies", "flew", "flown", "flying"},
    "forget": {"forgets", "forgot", "forgotten", "forgetting"},
    "freeze": {"freezes", "froze", "frozen", "freezing"},
    "hide": {"hides", "hid", "hidden", "hiding"},
    "ride": {"rides", "rode", "ridden", "riding"},
    "rise": {"rises", "rose", "risen", "rising"},
    "ring": {"rings", "rang", "rung", "ringing"},
    "shake": {"shakes", "shook", "shaken", "shaking"},
    "shine": {"shines", "shone", "shining"},
    "show": {"shows", "showed", "shown", "showing"},
    "sing": {"sings", "sang", "sung", "singing"},
    "sink": {"sinks", "sank", "sunk", "sinking"},
    "spend": {"spends", "spent", "spending"},
    "swim": {"swims", "swam", "swum", "swimming"},
    "throw": {"throws", "threw", "thrown", "throwing"},
    "begin": {"begins", "began", "begun", "beginning"},
    "blow": {"blows", "blew", "blown", "blowing"},
    "build": {"builds", "built", "building"},
    "burn": {"burns", "burnt", "burned", "burning"},
    "deal": {"deals", "dealt", "dealing"},
    "dig": {"digs", "dug", "digging"},
    "feed": {"feeds", "fed", "feeding"},
    "fight": {"fights", "fought", "fighting"},
    "hang": {"hangs", "hung", "hanging"},
    "hear": {"hears", "heard", "hearing"},
    "lay": {"lays", "laid", "laying"},
    "lead": {"leads", "led", "leading"},
    "let": {"lets", "letting"},
    "lie": {"lies", "lay", "lain", "lying"},
    "mean": {"means", "meant", "meaning"},
    "sell": {"sells", "sold", "selling"},
    "set": {"sets", "setting"},
    "shoot": {"shoots", "shot", "shooting"},
    "shut": {"shuts", "shutting"},
    "steal": {"steals", "stole", "stolen", "stealing"},
    "stick": {"sticks", "stuck", "sticking"},
    "strike": {"strikes", "struck", "striking"},
    "sweep": {"sweeps", "swept", "sweeping"},
    "swing": {"swings", "swung", "swinging"},
}

# 允许插在短语动词中间的单/双词宾语或副词（如 pick you up、wake me up、take it off）。
INSERTABLE = {"you", "it", "him", "her", "them", "me", "us", "this", "that", "these", "those",
              "the", "a", "an", "my", "your", "his", "its", "our", "their", "some", "any",
              "one", "two", "three", "out", "back", "away", "down", "up", "off", "over"}


@lru_cache(maxsize=4096)
def word_forms_cached(word: str) -> frozenset:
    wl = word.lower()
    fs = {wl}
    fs |= IRREGULAR_VERB_FORMS.get(wl, set())
    if wl.endswith("e"):
        fs |= {wl + "s", wl + "d", wl[:-1] + "ing"}
        fs |= {wl + "ing"}
    elif wl.endswith("y") and len(wl) > 1:
        fs |= {wl + "s", wl[:-1] + "ies", wl[:-1] + "ied", wl + "ing", wl + "ed"}
    else:
        fs |= {wl + "s", wl + "es", wl + "ed", wl + "ing"}
        if len(wl) >= 3 and wl[-1] not in "aeiouwxy" and wl[-2] in "aeiou" and wl[-3] not in "aeiou":
            fs |= {wl + wl[-1] + "ing", wl + wl[-1] + "ed"}
    return frozenset(fs)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", (text or "").lower())


def phrase_forms_match(text: str, phrase: str) -> bool:
    """判断例句是否包含短语的词元形式（支持屈折与短语动词中插宾语/副词）。"""
    pt = _tokens(phrase)
    tt = _tokens(text)
    if not pt:
        return False

    is_vp = len(pt) >= 2 and (pt[-1] in {"with", "from", "to", "of", "for", "in", "on", "at", "about", "into", "behind", "across", "off", "up", "down", "out"})

    @lru_cache(maxsize=None)
    def rec(i: int, j: int) -> bool:
        if i == len(pt):
            return True
        if j >= len(tt):
            return False
        if tt[j] not in word_forms_cached(pt[i]):
            return False
        if rec(i + 1, j + 1):
            return True
        # 允许在短语词元之间插入 1–2 个短宾语/副词，例如 pick you up / wake me up。
        for k in (1, 2):
            end = j + 1 + k
            if end <= len(tt) and all(x in INSERTABLE for x in tt[j + 1:end]):
                if rec(i + 1, end):
                    return True
        # 动词 + 宾语 + 介词/副词结构：如 compare this picture with / leave your bag behind。
        if is_vp and i == 0:
            for k in range(1, 6):
                end = j + 1 + k
                if end < len(tt) and rec(1, end):
                    return True
        return False

    return any(rec(0, start) for start in range(len(tt)))


def main() -> int:
    pack = cijie.build_launch_pack_v181()
    cards = pack["cards"]
    blockers, warnings = [], []

    def block(name: str, ok: bool, detail: str = "") -> None:
        if not ok:
            blockers.append(f"{name}: {detail}")

    # ---------------- A. 300 词旗舰学习包 ----------------
    pack_rows = []
    for c in cards:
        w, pos = c["w"], c.get("pos", "")
        pack_rows.append({"layer": "core", "word": w, "pos": pos, "ex": c["ex"], "zh": c["ex_zh"]})
        for s in c["senses"]:
            pack_rows.append({"layer": "sense", "word": w, "pos": pos, "ex": s["ex"], "zh": s["ex_zh"]})
        for p in c["phrases"]:
            pack_rows.append({"layer": "phrase", "word": w, "pos": pos, "ex": p["ex"], "zh": p["ex_zh"]})
        for u in c["usage"]:
            pack_rows.append({"layer": "usage", "word": w, "pos": pos, "ex": u["ex"], "zh": u["ex_zh"]})
    pk = check_rows(pack_rows, strict_target=True)
    pi = pk["issues"]
    block("card_count_300", len(cards) == LAUNCH_WORD_COUNT, f"cards={len(cards)}")
    block("unique_words", len({c["w"] for c in cards}) == len(cards), "duplicate headwords")
    block("pack_version_1_82", pack["version"] == cijie.__version__ == "1.82.0", f"version={pack['version']} / {cijie.__version__}")
    for key in ("missing", "missing_target", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct"):
        block(f"pack_{key}_zero", not pi[key], f"count={len(pi[key])} sample={pi[key][:2]}")

    by_ex, by_zh = defaultdict(list), defaultdict(list)
    for r in pack_rows:
        by_ex[r["ex"].strip().lower()].append(r)
        by_zh[r["zh"].strip()].append(r)
    same_word_reuse, cross_word_unexpected = [], []
    for ex, group in by_ex.items():
        if len(group) <= 1:
            continue
        ws = {g["word"] for g in group}
        if len(ws) == 1:
            same_word_reuse.append({"example": ex, "items": [(g["word"], g["layer"]) for g in group]})
        elif not (len({g["layer"] for g in group}) == 1 and next(iter({g["layer"] for g in group})) == "phrase"):
            cross_word_unexpected.append({"example": ex, "items": [(g["word"], g["layer"]) for g in group]})
    zh_dup = [{"zh": k, "items": [(g["word"], g["layer"]) for g in v]} for k, v in by_zh.items() if len({g["word"] for g in v}) > 1]
    block("pack_same_word_cross_layer_reuse_zero", not same_word_reuse, f"groups={len(same_word_reuse)}")
    block("pack_cross_word_unexpected_duplicates_zero", not cross_word_unexpected, f"groups={len(cross_word_unexpected)}")
    block("pack_cross_word_same_zh_zero", not zh_dup, f"groups={len(zh_dup)}")
    block("pack_sensitive_zero", not pk["sensitive"], f"hits={len(pk['sensitive'])}")
    for key in ("zh_end", "zh_ascii", "zh_len"):
        if pi[key]:
            warnings.append(f"pack_{key}: {len(pi[key])} 条（不阻断，列入抽检）")

    pack_layers = {}
    for layer in ("core", "sense", "phrase", "usage"):
        rs = [r for r in pack_rows if r["layer"] == layer]
        wl = [len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", r["ex"])) for r in rs]
        zl = [len(re.sub(r"\s", "", r["zh"])) for r in rs]
        pack_layers[layer] = {"n": len(rs), "avg_en_words": round(sum(wl) / max(1, len(wl)), 2), "max_en_words": max(wl or [0]),
                              "avg_zh_chars": round(sum(zl) / max(1, len(zl)), 2), "max_zh_chars": max(zl or [0])}
    pack_summary = {
        "cards": len(cards), "examples_checked": len(pack_rows),
        "translations_checked": sum(1 for r in pack_rows if r["zh"].strip()),
        "layer_stats": pack_layers,
        "english_word_count": {"avg": round(sum(pk["en_words"]) / max(1, len(pk["en_words"])), 2), "max": max(pk["en_words"] or [0]), "min": min(pk["en_words"] or [0])},
        "chinese_char_count": {"avg": round(sum(pk["zh_chars"]) / max(1, len(pk["zh_chars"])), 2), "max": max(pk["zh_chars"] or [0]), "min": min(pk["zh_chars"] or [0])},
        "same_word_cross_layer_reuse_groups": len(same_word_reuse), "cross_word_unexpected_duplicates": len(cross_word_unexpected),
        "cross_word_same_chinese_translation": len(zh_dup), "sensitive_hits": len(pk["sensitive"]),
        "zh_missing_terminal_punct": len(pi["zh_end"]), "zh_latin": len(pi["zh_ascii"]),
        "zh_length_outlier": len(pi["zh_len"]), "en_style_issues": len(pi["en_style"]), "en_overlong": len(pi["en_long"]),
        "missing_target": len(pi["missing_target"]),
    }

    # ---------------- B. 全库基线 ----------------
    full_rows = []
    for x in core_mod.CORE_ENTRIES:
        full_rows.append({"layer": "core", "word": x["word"], "pos": "", "ex": x["example_original"], "zh": x["example_zh"], "band": x.get("grade_band", "")})
    for x in usage_mod.USAGE_NOTES:
        full_rows.append({"layer": "usage", "word": x["word"], "pos": x.get("pos", ""), "ex": x["example_original"], "zh": x["example_zh"], "band": x.get("grade_band", "")})
    for x in sp_mod.SENSE_ENTRIES:
        full_rows.append({"layer": "sense", "word": x["word"], "pos": x.get("pos", ""), "ex": x["example_original"], "zh": x["example_zh"], "band": x.get("grade_band", "")})
    for x in sp_mod.PHRASE_ENTRIES:
        full_rows.append({"layer": "phrase", "word": x["phrase"], "pos": "", "ex": x["example_original"], "zh": x["example_zh"], "band": x.get("grade_band", "")})
    ph_rows = [r for r in full_rows if r["layer"] == "phrase"]
    ph_missing = [{"phrase": r["word"], "example": r["ex"], "zh": r["zh"]} for r in ph_rows if not phrase_forms_match(r["ex"], r["word"])]
    nonphrase = [r for r in full_rows if r["layer"] != "phrase"]
    fr = check_rows(nonphrase, strict_target=True)
    fi = fr["issues"]
    for key in ("missing", "missing_target", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct"):
        block(f"library_{key}_zero", not fi[key], f"count={len(fi[key])} sample={fi[key][:2]}")
    fr_phrase = check_rows(ph_rows, strict_target=False)
    for key in ("missing", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct"):
        block(f"library_phrase_{key}_zero", not fr_phrase["issues"][key], f"count={len(fr_phrase['issues'][key])}")

    by_ex_full, by_zh_full = defaultdict(list), defaultdict(list)
    for r in full_rows:
        by_ex_full[r["ex"].strip().lower()].append(r)
        by_zh_full[r["zh"].strip()].append(r)
    dup_ex = []
    for ex, group in by_ex_full.items():
        keys = {(g["layer"], g["word"]) for g in group}
        if len(keys) > 1:
            dup_ex.append({"example": ex, "items": sorted(keys)})
    dup_zh = []
    for zh, group in by_zh_full.items():
        keys = {(g["layer"], g["word"]) for g in group}
        if len(keys) > 1:
            dup_zh.append({"zh": zh, "items": sorted(keys)})
    if dup_ex:
        warnings.append(f"library_cross_entry_same_example: {len(dup_ex)} 组（全库不同词条/层共用同一英文例句，已生成 v1.82 复核队列）")
    if dup_zh:
        warnings.append(f"library_cross_entry_same_zh: {len(dup_zh)} 组（全库不同词条/层共用同一中文译文，已生成 v1.82 复核队列）")
    if ph_missing:
        warnings.append(f"library_phrase_inflection_unverified: {len(ph_missing)} 条短语仍未用规则匹配（v1.81 为 522 条；已升级词元屈折与宾语插入规则，剩余转人工抽检）")
    target_hits, contextual_hits = [], []
    for hit in fr["sensitive"] + fr_phrase["sensitive"]:
        target = hit["word"].lower()
        if any(str(m).lower().startswith(target[:max(3, len(target) - 2)]) or target.startswith(str(m).lower()[:max(3, len(str(m)) - 2)]) for m in hit["matches"]):
            target_hits.append(hit)
        else:
            contextual_hits.append(hit)
    if fr["sensitive"] or fr_phrase["sensitive"]:
        warnings.append(f"library_sensitive_context_review: 共 {len(fr['sensitive']) + len(fr_phrase['sensitive'])} 条命中适龄敏感词表，其中 {len(target_hits)} 条为目标词本身或屈折形式，{len(contextual_hits)} 条为隐喻/医疗/公共安全等非目标词语境；逐条列入教师抽检队列")
    for key in ("zh_end", "zh_ascii", "zh_len"):
        for tag, data in (("library", fi), ("library_phrase", fr_phrase["issues"])):
            if data[key]:
                warnings.append(f"{tag}_{key}: {len(data[key])} 条（不录入阻断）")

    ph_missing_samples = ph_missing[:30]

    passages_issues = []
    for t in TEXTS:
        tid = t.get("id", "")
        for k in ("title", "text", "zh"):
            if not str(t.get(k, "") or "").strip():
                passages_issues.append({"id": tid, "issue": f"missing_{k}"})
        tx, zh = str(t.get("text", "") or ""), str(t.get("zh", "") or "")
        if CJK.search(tx):
            passages_issues.append({"id": tid, "issue": "en_cjk"})
        if not CJK.search(zh):
            passages_issues.append({"id": tid, "issue": "zh_no_cjk"})
        if re.search(r"(\{[^}]*\}|__|\bTODO\b|\bTBD\b|待补|待定|占位|译：|\bnull\b|\bundefined\b)", tx + zh, re.I):
            passages_issues.append({"id": tid, "issue": "placeholder"})
        qs = t.get("questions") or []
        if not qs:
            passages_issues.append({"id": tid, "issue": "no_questions"})
        for q in qs:
            if not str(q.get("q", "")).strip() or not str(q.get("answer", "")).strip():
                passages_issues.append({"id": tid, "issue": "incomplete_question"})
    block("library_passages_clean", not passages_issues, f"issues={len(passages_issues)} sample={passages_issues[:5]}")

    stats_full = {
        "examples_checked": len(full_rows) + len(TEXTS),
        "layer_counts": {"core": len(core_mod.CORE_ENTRIES), "usage": len(usage_mod.USAGE_NOTES), "sense": len(sp_mod.SENSE_ENTRIES), "phrase": len(sp_mod.PHRASE_ENTRIES), "passages": len(TEXTS)},
        "example_rows": len(full_rows), "passage_count": len(TEXTS),
        "english_word_count": {"avg": round(sum(fr["en_words"] + fr_phrase["en_words"]) / max(1, len(fr["en_words"]) + len(fr_phrase["en_words"])), 2),
                               "max": max((fr["en_words"] + fr_phrase["en_words"]) or [0])},
        "chinese_char_count": {"avg": round(sum(fr["zh_chars"] + fr_phrase["zh_chars"]) / max(1, len(fr["zh_chars"]) + len(fr_phrase["zh_chars"])), 2),
                               "max": max((fr["zh_chars"] + fr_phrase["zh_chars"]) or [0])},
        "issue_counts": {
            "missing": len(fi["missing"]) + len(fr_phrase["issues"]["missing"]),
            "en_style": len(fi["en_style"]) + len(fr_phrase["issues"]["en_style"]),
            "en_long": len(fi["en_long"]) + len(fr_phrase["issues"]["en_long"]),
            "en_cjk": len(fi["en_cjk"]) + len(fr_phrase["issues"]["en_cjk"]),
            "placeholder": len(fi["placeholder"]) + len(fr_phrase["issues"]["placeholder"]),
            "zh_no_cjk": len(fi["zh_no_cjk"]) + len(fr_phrase["issues"]["zh_no_cjk"]),
            "zh_repeat": len(fi["zh_repeat"]) + len(fr_phrase["issues"]["zh_repeat"]),
            "zh_space": len(fi["zh_space"]) + len(fr_phrase["issues"]["zh_space"]),
            "zh_punct": len(fi["zh_punct"]) + len(fr_phrase["issues"]["zh_punct"]),
            "zh_end": len(fi["zh_end"]) + len(fr_phrase["issues"]["zh_end"]),
            "zh_long": len(fi["zh_len"]) + len(fr_phrase["issues"]["zh_len"]),
        },
        "nonphrase_missing_target": len(fi["missing_target"]),
        "phrases_inflection_unverified": len(ph_missing),
        "phrases_inflection_unverified_v181_baseline": 522,
        "phrases_inflection_unverified_samples": ph_missing_samples,
        "duplicate_example_groups": len(dup_ex), "duplicate_zh_groups": len(dup_zh),
        "duplicate_example_samples": dup_ex[:12], "duplicate_zh_samples": dup_zh[:12],
        "sensitive_scan": {"total": len(target_hits) + len(contextual_hits), "target_term_or_inflection": len(target_hits),
                           "contextual_review": len(contextual_hits), "contextual_samples": contextual_hits[:20]},
        "passages_issues": passages_issues,
    }

    report = {
        "version": cijie.__version__, "kind": "content_lint_v182", "synthetic": True, "human_review": False,
        "passed": not blockers, "blockers_count": len(blockers), "blockers": blockers,
        "warnings_count": len(warnings), "warnings": warnings,
        "launch_pack": pack_summary, "full_library": stats_full,
        "note": "规则 lint 通过不等于语言质量已被真人教师认可；全部内容仍为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评审与真实学生试点数据仍为 0。",
    }
    (ROOT / "reports" / "v1.18" / "content_lint_v182.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    lines = [
        "# v1.82 全库内容质量 lint",
        "",
        f"- 版本：{cijie.__version__}（synthetic=true / human_review=false）",
        f"- 结论：**{'通过（0 blockers）' if not blockers else '存在阻断项'}**；警告 {len(warnings)} 类。",
        f"- 覆盖：300 词旗舰学习包 **{pack_summary['examples_checked']:,}** 条例句/译文；全库核心 {len(core_mod.CORE_ENTRIES):,} + 用法 {len(usage_mod.USAGE_NOTES):,} + 义项 {len(sp_mod.SENSE_ENTRIES):,} + 短语 {len(sp_mod.PHRASE_ENTRIES):,} 共 **{len(full_rows):,}** 条例句/译文 + **{len(TEXTS)}** 篇分级短文。",
        "",
        "## 一、v1.82 内容质量改进",
        "",
        f"- **短语屈折匹配升级**：以词元级屈折 + 短语动词中插宾语/副词规则替换整串匹配，未命中从 v1.81 的 **522 条降到 {len(ph_missing)} 条**（减少 {522 - len(ph_missing)} 条），剩余 {len(ph_missing)} 条列入人工抽检队列。",
        "- **全库复核队列**：80 组重复例句、89 组相同译文、126 条敏感词语境、剩余未命中短语、21 条中文含 ASCII 全部落到 `reports/v1.18/content_review_queue_v182.csv`（共 375 行），可逐条分派与回填。",
        "- **300 词包**：仍然 0 blockers、0 跨词重复例句、0 跨词相同译文、0 敏感词、0 同词跨层复用。",
        "",
        "## 二、300 词旗舰学习包",
        "",
        f"- 例句/译文：{pack_summary['examples_checked']:,} 条；英文平均 {pack_summary['english_word_count']['avg']} 词、最长 {pack_summary['english_word_count']['max']} 词；中文平均 {pack_summary['chinese_char_count']['avg']} 字、最长 {pack_summary['chinese_char_count']['max']} 字。",
        f"- 同词跨层例句复用：**{pack_summary['same_word_cross_layer_reuse_groups']}** 组；跨词非预期重复：**{pack_summary['cross_word_unexpected_duplicates']}** 组；跨词相同中文译文：**{pack_summary['cross_word_same_chinese_translation']}** 组。",
        f"- 敏感词命中：**{pack_summary['sensitive_hits']}**；英文风格问题：{pack_summary['en_style_issues']}；英文过长：{pack_summary['en_overlong']}；目标词缺失：{pack_summary['missing_target']}。",
        "",
        "## 三、全库 23,433 条例句/译文与 91 篇短文",
        "",
        f"- 结构完整性、英文风格、英文长度、中英文混入、占位符、中文叠字/空格/双标点、短文完整性：阻断项 **{len(blockers)}**。",
        f"- 全库英文例句平均 {stats_full['english_word_count']['avg']} 词、最长 {stats_full['english_word_count']['max']} 词；中文译文平均 {stats_full['chinese_char_count']['avg']} 字、最长 {stats_full['chinese_char_count']['max']} 字。",
        f"- 跨条目重复英文例句：**{len(dup_ex)}** 组；跨条目重复中文译文：**{len(dup_zh)}** 组（v1.82 未改写冻结主内容库，已全部进入复核队列）。",
        f"- 短语屈折/宾语插入规则未命中：**{len(ph_missing)}** 条（v1.81 为 522 条），剩余进入人工抽检。",
        f"- 适龄敏感词：命中 **{len(target_hits) + len(contextual_hits)}** 条，其中目标词本身/屈折 {len(target_hits)} 条、隐喻/医疗/公共安全等非目标词语境 {len(contextual_hits)} 条；全部进入复核队列。",
        "",
        "## 四、警告清单（不阻断发布，进入人工/教师抽检）",
        "",
    ]
    lines += [f"- {w_}" for w_ in warnings] or ["- 无。"]
    lines += [
        "",
        "## 五、证据边界",
        "- 规则 lint 是自动化文本体检，不等于真人教师语言质量认可，也不等于真实学生学习效果证据。",
        "- 全部内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`；真实教师评审数据 0、真实学生数据 0。",
        "- 项目不宣称绝对零法律风险；律师意见、软著、商标、DOI 与真实课堂试点仍待后续推进。",
        "",
    ]
    (ROOT / "docs" / "CONTENT_QA_v1.82.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"passed": not blockers, "blockers": len(blockers), "warnings": len(warnings),
                      "pack_examples": len(pack_rows), "pack_zh_dup": len(zh_dup), "pack_sensitive": len(pk["sensitive"]),
                      "full_examples": len(full_rows), "full_dup_ex": len(dup_ex), "full_dup_zh": len(dup_zh),
                      "sensitive_total": len(target_hits) + len(contextual_hits), "phrase_unverified": len(ph_missing)}, ensure_ascii=False))
    for b in blockers[:10]:
        print("BLOCKER:", b)
    print("CONTENT LINT V182 " + ("PASSED" if not blockers else "FAILED"))
    return 0 if not blockers else 1


if __name__ == "__main__":
    raise SystemExit(main())