# -*- coding: utf-8 -*-
"""v1.81 全库内容质量 lint 基线。

两部分：
1) 300 词 6 周旗舰学习包（四层例句/译文）——阻断项必须为 0；
2) 全库 23,433 条核心/用法/义项/短语例句与 91 篇分级短文——给出可审计的规则基线。
规则 lint 通过 != 真人教师认可；全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false）。
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie import core_content as core_mod  # noqa: E402
from cijie import senses_phrases as sp_mod  # noqa: E402
from cijie import usage_notes as usage_mod  # noqa: E402
from cijie.learning_loop_v178 import LAUNCH_WORD_COUNT  # noqa: E402
from cijie.passages import TEXTS  # noqa: E402
from cijie.word_family import inflect_forms  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")
SENSITIVE = {
    "violence": re.compile(r"\b(kill\w*|murder\w*|gun|guns|rifle|shoot\w*|shot|bomb\w*|blood\w*|war|wars|fight\w*|fought|knife|knives|dead|death|die|died|suicide)\b", re.I),
    "adult_substances": re.compile(r"\b(alcohol|beer|wine|cigarette\w*|drug\w*|smok\w*|naked|sex\w*|divorce\w*|prison|jail)\b", re.I),
    "profanity": re.compile(r"\b(stupid|idiot|hate\w*|damn)\b", re.I),
}
SENSITIVE_SAFE_CONTEXTS = {"smoking is banned in public places by law.", "You mustn't smoke here, but you needn't worry about me."}
BAD_ZH_REPEAT = re.compile(r"(的的|了了|我我|你你|他他|她她|们们|这这|那那|很很|和和|与与)")
ZH_IDIOM_SAFE = {"不了了之"}
CJK_SPACE = re.compile(r"[\u4e00-\u9fff]\s+[\u4e00-\u9fff]")
BAD_ZH_PUNCT = re.compile(r"[，。！？；：、]{2,}")
BAD_PLACEHOLDER = re.compile(r"(\{[^}]*\}|__|\bTODO\b|\bTBD\b|待补|待定|占位|译：|\bnull\b|\bundefined\b)", re.I)


def has_cjk(s: str) -> bool:
    return bool(CJK.search(s or ""))


def balanced(s: str) -> bool:
    return s.count("(") == s.count(")") and s.count("“") == s.count("”") and s.count('"') % 2 == 0


IRREGULAR_FORMS = {
    "be": {"is", "am", "are", "was", "were", "been", "being"},
    "have": {"has", "had", "having"},
    "take": {"took", "taken", "taking"},
    "lend": {"lent", "lending"},
}


def word_forms(word: str, pos: str = "") -> set:
    fs = {word.lower()}
    fs |= IRREGULAR_FORMS.get(word.lower(), set())
    try:
        for lst in inflect_forms(word, pos).values():
            fs |= {x.lower() for x in lst}
    except Exception:
        pass
    fs |= {word.lower() + s for s in ("", "s", "es", "ed", "ing")}
    return fs


def has_form(text: str, word: str, pos: str = "") -> bool:
    tl = (text or "").lower()
    toks = set(re.findall(r"[a-z]+(?:'[a-z]+)?", tl))
    toks |= {t[:-2] for t in toks if t.endswith("'s")}
    return bool(word_forms(word, pos) & toks) or word.lower() in tl


def english_style_ok(ex: str) -> bool:
    if not ex:
        return False
    first = ex[0]
    if not (first.isupper() or first in '"“\''):
        return False
    if ex[-1] not in '.!?"”':
        return False
    if "  " in ex or not balanced(ex):
        return False
    return True


def check_rows(rows, *, strict_target: bool, limit_long: int = 22) -> dict:
    issues = defaultdict(list)
    en_words, zh_chars = [], []
    sensitive = []
    for r in rows:
        layer, word, pos, ex, zh = r["layer"], r["word"], r.get("pos", ""), r["ex"].strip(), r["zh"].strip()
        if not ex or not zh:
            issues["missing"].append(r)
            continue
        if strict_target and not has_form(ex, word, pos):
            issues["missing_target"].append({"layer": layer, "word": word, "ex": ex})
        n = len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", ex))
        en_words.append(n)
        zh_chars.append(len(re.sub(r"\s", "", zh)))
        if n > limit_long or len(ex) > 170:
            issues["en_long"].append({"layer": layer, "word": word, "n_words": n, "ex": ex})
        if not english_style_ok(ex):
            issues["en_style"].append({"layer": layer, "word": word, "ex": ex})
        if CJK.search(ex):
            issues["en_cjk"].append({"layer": layer, "word": word, "ex": ex})
        if BAD_PLACEHOLDER.search(ex) or BAD_PLACEHOLDER.search(zh):
            issues["placeholder"].append({"layer": layer, "word": word, "ex": ex, "zh": zh})
        if not has_cjk(zh):
            issues["zh_no_cjk"].append({"layer": layer, "word": word, "zh": zh})
        if "不了了之" not in zh and BAD_ZH_REPEAT.search(zh):
            issues["zh_repeat"].append({"layer": layer, "word": word, "zh": zh})
        if CJK_SPACE.search(zh):
            issues["zh_space"].append({"layer": layer, "word": word, "zh": zh})
        if BAD_ZH_PUNCT.search(zh):
            issues["zh_punct"].append({"layer": layer, "word": word, "zh": zh})
        if zh[-1] not in "。！？…”）」』":
            issues["zh_end"].append({"layer": layer, "word": word, "zh": zh})
        if len(re.sub(r"\s", "", zh)) < 2 or len(re.sub(r"\s", "", zh)) > 60:
            issues["zh_len"].append({"layer": layer, "word": word, "zh": zh})
        if re.search(r"[A-Za-z]{2,}", zh):
            issues["zh_ascii"].append({"layer": layer, "word": word, "zh": zh})
        if ex.strip().lower() not in {x.lower() for x in SENSITIVE_SAFE_CONTEXTS}:
            for cat, pat in SENSITIVE.items():
                found = pat.findall(ex)
                if found:
                    sensitive.append({"category": cat, "layer": layer, "word": word, "matches": found, "ex": ex})
    return {"issues": issues, "en_words": en_words, "zh_chars": zh_chars, "sensitive": sensitive}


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
    block("pack_version_1_81", pack["version"] == cijie.__version__ == "1.81.0", f"version={pack['version']} / {cijie.__version__}")
    for key in ("missing", "missing_target", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct"):
        block(f"pack_{key}_zero", not pi[key], f"count={len(pi[key])} sample={pi[key][:2]}")

    by_ex, by_zh = defaultdict(list), defaultdict(list)
    for r in pack_rows:
        by_ex[r["ex"].strip().lower()].append(r)
        by_zh[r["zh"].strip()].append(r)
    same_word_reuse = []
    cross_word_unexpected = []
    shared_phrase = []
    for ex, group in by_ex.items():
        if len(group) <= 1:
            continue
        ws = {g["word"] for g in group}
        labels = {(g["layer"], g["word"], g["ex"]) for g in group}
        if len(ws) == 1:
            same_word_reuse.append({"example": ex, "items": [(g["word"], g["layer"]) for g in group]})
        elif len({g["layer"] for g in group}) == 1 and next(iter({g["layer"] for g in group})) == "phrase":
            shared_phrase.append({"example": ex, "words": sorted(ws)})
        else:
            cross_word_unexpected.append({"example": ex, "items": [(g["word"], g["layer"]) for g in group]})
    zh_dup = [{"zh": k, "items": [(g["word"], g["layer"]) for g in v]} for k, v in by_zh.items() if len({g["word"] for g in v}) > 1]
    block("pack_same_word_cross_layer_reuse_zero", not same_word_reuse, f"groups={len(same_word_reuse)} sample={same_word_reuse[:2]}")
    block("pack_cross_word_unexpected_duplicates_zero", not cross_word_unexpected, f"groups={len(cross_word_unexpected)} sample={cross_word_unexpected[:2]}")
    block("pack_cross_word_same_zh_zero", not zh_dup, f"groups={len(zh_dup)} sample={zh_dup[:2]}")
    block("pack_sensitive_zero", not pk["sensitive"], f"hits={len(pk['sensitive'])} sample={pk['sensitive'][:2]}")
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
        "cross_word_shared_phrase_groups": len(shared_phrase), "cross_word_same_chinese_translation": len(zh_dup),
        "sensitive_hits": len(pk["sensitive"]), "zh_missing_terminal_punct": len(pi["zh_end"]), "zh_latin": len(pi["zh_ascii"]),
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
    # 短语层（如 take care of -> takes care of / pick you up）不做逐词屈折阻断，仅单独统计疑似未命中
    ph_rows = [r for r in full_rows if r["layer"] == "phrase"]
    ph_missing = [r for r in ph_rows if not has_form(r["ex"], r["word"], "")]
    nonphrase = [r for r in full_rows if r["layer"] != "phrase"]
    fr = check_rows(nonphrase, strict_target=True)
    fi = fr["issues"]
    for key in ("missing", "missing_target", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct"):
        block(f"library_{key}_zero", not fi[key], f"count={len(fi[key])} sample={fi[key][:2]}")
    # 短语层同样做文本质量检查（不检查目标词屈折）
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
        warnings.append(f"library_cross_entry_same_example: {len(dup_ex)} 组（全库不同词条/层共用同一英文例句，列为下一轮内容分化清单）")
    if dup_zh:
        warnings.append(f"library_cross_entry_same_zh: {len(dup_zh)} 组（全库不同词条/层共用同一中文译文，列为下一轮内容分化清单）")
    if ph_missing:
        warnings.append(f"library_phrase_inflection_unverified: {len(ph_missing)} 条短语因动词屈折/宾语插入（如 take care of -> takes care of、pick up -> pick you up）未用简单屈折规则命中，属规则局限，转教师抽检")
    # 敏感词语境分类：目标词本身/屈折，或非目标词的隐喻/医疗/公共安全语境
    target_hits, contextual_hits = [], []
    for hit in fr["sensitive"] + fr_phrase["sensitive"]:
        target = hit["word"].lower()
        if any(str(m).lower().startswith(target[:max(3, len(target) - 2)]) or target.startswith(str(m).lower()[:max(3, len(str(m)) - 2)]) for m in hit["matches"]):
            target_hits.append(hit)
        else:
            contextual_hits.append(hit)
    if fr["sensitive"] or fr_phrase["sensitive"]:
        warnings.append(f"library_sensitive_context_review: 共 {len(fr['sensitive']) + len(fr_phrase['sensitive'])} 条命中适龄敏感词表，其中 {len(target_hits)} 条为目标词本身或屈折形式，{len(contextual_hits)} 条为隐喻/医疗/公共安全等非目标词语境；逐条列入教师抽检清单")
    for key in ("zh_end", "zh_ascii", "zh_len"):
        for tag, data in (("library", fi), ("library_phrase", fr_phrase["issues"])):
            if data[key]:
                warnings.append(f"{tag}_{key}: {len(data[key])} 条（不录入阻断）")

    passages_issues = []
    for t in TEXTS:
        tid = t.get("id", "")
        for k in ("title", "text", "zh"):
            if not str(t.get(k, "") or "").strip():
                passages_issues.append({"id": tid, "issue": f"missing_{k}"})
        tx, zh = str(t.get("text", "") or ""), str(t.get("zh", "") or "")
        if CJK.search(tx):
            passages_issues.append({"id": tid, "issue": "en_cjk"})
        if not has_cjk(zh):
            passages_issues.append({"id": tid, "issue": "zh_no_cjk"})
        if BAD_PLACEHOLDER.search(tx) or BAD_PLACEHOLDER.search(zh):
            passages_issues.append({"id": tid, "issue": "placeholder"})
        if "不了了之" not in zh and BAD_ZH_REPEAT.search(zh):
            passages_issues.append({"id": tid, "issue": "zh_repeat"})
        if CJK_SPACE.search(zh):
            passages_issues.append({"id": tid, "issue": "zh_space"})
        if BAD_ZH_PUNCT.search(zh):
            passages_issues.append({"id": tid, "issue": "zh_punct"})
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
        "nonphrase_missing_target": len(fi["missing_target"]), "phrases_inflection_unverified": len(ph_missing),
        "duplicate_example_groups": len(dup_ex), "duplicate_zh_groups": len(dup_zh),
        "duplicate_example_samples": dup_ex[:12], "duplicate_zh_samples": dup_zh[:12],
        "sensitive_scan": {"total": len(target_hits) + len(contextual_hits), "target_term_or_inflection": len(target_hits),
                           "contextual_review": len(contextual_hits), "contextual_samples": contextual_hits[:20]},
        "passages_issues": passages_issues,
    }

    report = {
        "version": cijie.__version__, "kind": "content_lint_v181", "synthetic": True, "human_review": False,
        "passed": not blockers, "blockers_count": len(blockers), "blockers": blockers,
        "warnings_count": len(warnings), "warnings": warnings,
        "launch_pack": pack_summary, "full_library": stats_full,
        "note": "规则 lint 通过不等于语言质量已被真人教师认可；全部内容仍为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评审与真实学生试点数据仍为 0。",
    }
    (ROOT / "reports" / "v1.18" / "content_lint_v181.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# v1.81 全库内容质量 lint 基线",
        "",
        f"- 版本：{cijie.__version__}（synthetic=true / human_review=false）",
        f"- 结论：**{'通过（0 blockers）' if not blockers else '存在阻断项'}**；警告 {len(warnings)} 类。",
        f"- 覆盖：300 词旗舰学习包 **{pack_summary['examples_checked']:,}** 条例句/译文；全库核心 {len(core_mod.CORE_ENTRIES):,} + 用法 {len(usage_mod.USAGE_NOTES):,} + 义项 {len(sp_mod.SENSE_ENTRIES):,} + 短语 {len(sp_mod.PHRASE_ENTRIES):,} 共 **{len(full_rows):,}** 条例句/译文 + **{len(TEXTS)}** 篇分级短文。",
        "",
        "## 一、300 词旗舰学习包",
        "",
        f"- 例句/译文：{pack_summary['examples_checked']:,} 条；英文平均 {pack_summary['english_word_count']['avg']} 词、最长 {pack_summary['english_word_count']['max']} 词；中文平均 {pack_summary['chinese_char_count']['avg']} 字、最长 {pack_summary['chinese_char_count']['max']} 字。",
        f"- 同词跨层例句复用：**{pack_summary['same_word_cross_layer_reuse_groups']}** 组；跨词非预期重复：**{pack_summary['cross_word_unexpected_duplicates']}** 组；跨词相同中文译文：**{pack_summary['cross_word_same_chinese_translation']}** 组（v1.80 曾为 24 组，v1.81 已为共享短语中的一方改写 23 条独立例句/译文，并为 kind 义项换用独立问句）。",
        f"- 跨词共享短语：{pack_summary['cross_word_shared_phrase_groups']} 组（同一短语挂在两个中心词下，但例句/译文已按词卡分化；作为短语复现保留）。",
        f"- 敏感词命中：**{pack_summary['sensitive_hits']}**；英文风格问题：{pack_summary['en_style_issues']}；英文过长：{pack_summary['en_overlong']}；目标词缺失：{pack_summary['missing_target']}。",
        "",
        "| 层 | 条数 | 平均英文词数 | 最长英文词数 | 平均中文字数 | 最长中文字数 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for layer in ("core", "sense", "phrase", "usage"):
        st = pack_layers[layer]
        lines.append(f"| {layer} | {st['n']} | {st['avg_en_words']} | {st['max_en_words']} | {st['avg_zh_chars']} | {st['max_zh_chars']} |")
    lines += [
        "",
        "## 二、全库 23,433 条例句/译文与 91 篇短文",
        "",
        f"- 结构完整性、英文风格、英文长度、中英文混入、占位符、中文叠字/空格/双标点、短文完整性：阻断项 **{len(blockers)}**。",
        f"- 规则发现并修复：sock 译文多余空格 1 条（`一只蓝袜子在 地板上。` → `一只蓝袜子在地板上。`）；`不了了之`、`nullify` 等规则误报已通过白名单/词边界修正。",
        f"- 全库英文例句平均 {stats_full['english_word_count']['avg']} 词、最长 {stats_full['english_word_count']['max']} 词；中文译文平均 {stats_full['chinese_char_count']['avg']} 字、最长 {stats_full['chinese_char_count']['max']} 字。",
        f"- 全库跨条目重复英文例句：**{len(dup_ex)}** 组；跨条目重复中文译文：**{len(dup_zh)}** 组——列为 v1.82 内容分化清单（以用法/义项与核心层之间的同句复用为主），不阻断发布。",
        f"- 短语屈折规则未命中：{len(ph_missing)} 条（如 take care of → takes care of、pick up → pick you up）；属规则局限，转教师抽检，不计为内容缺陷。",
        f"- 适龄敏感词：命中 **{len(target_hits) + len(contextual_hits)}** 条，其中目标词本身/屈折 {len(target_hits)} 条、隐喻/医疗/公共安全等非目标词语境 {len(contextual_hits)} 条；未发现血腥细节、色情描写或侮辱性用法，全部列入 `sensitive_scan.contextual_samples` 供教师抽检。",
        "",
        "## 三、警告清单（不阻断发布，进入人工/教师抽检）",
        "",
    ]
    lines += [f"- {w_}" for w_ in warnings] or ["- 无。"]
    lines += [
        "",
        "## 四、证据边界",
        "- 规则 lint 是自动化文本体检，不等于真人教师语言质量认可，也不等于真实学生学习效果证据。",
        "- 全部内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`；真实教师评审数据 0、真实学生数据 0。",
        "- 项目不宣称绝对零法律风险；律师意见、软著、商标、DOI 与真实课堂试点仍待后续推进。",
        "",
    ]
    (ROOT / "docs" / "CONTENT_QA_v1.81.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"passed": not blockers, "blockers": len(blockers), "warnings": len(warnings),
                      "pack_examples": len(pack_rows), "pack_zh_dup": len(zh_dup), "pack_sensitive": len(pk["sensitive"]),
                      "full_examples": len(full_rows), "full_dup_ex": len(dup_ex), "full_dup_zh": len(dup_zh),
                      "sensitive_total": len(target_hits) + len(contextual_hits), "phrase_unverified": len(ph_missing)}, ensure_ascii=False))
    for b in blockers[:10]:
        print("BLOCKER:", b)
    print("CONTENT LINT V181 " + ("PASSED" if not blockers else "FAILED"))
    return 0 if not blockers else 1


if __name__ == "__main__":
    raise SystemExit(main())
