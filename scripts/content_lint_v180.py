"""v1.80 内容质量 lint：在 v1.79 契约检查之上增加适龄敏感词、中文自然度、句长分布与重复检测。

输出 reports/v1.18/content_lint_v180.json 与 docs/CONTENT_QA_v1.80.md。
规则 lint 通过 != 真人教师认可；全部内容仍为 AI 辅助原创，synthetic=true / human_review=false。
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
from cijie.learning_loop_v178 import LAUNCH_WORD_COUNT  # noqa: E402
from cijie.learning_loop_v179 import build_launch_pack_v179  # noqa: E402  (导入以便对比历史峰值)
from cijie.word_family import inflect_forms  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")
SENSITIVE = {
    "violence": re.compile(r"\b(kill\w*|murder\w*|gun|guns|rifle|shoot\w*|shot|bomb\w*|blood\w*|war|wars|fight\w*|fought|knife|knives|dead|death|die|died|suicide)\b", re.I),
    "adult_substances": re.compile(r"\b(alcohol|beer|wine|cigarette\w*|drug\w*|smok\w*|naked|sex\w*|divorce\w*|prison|jail)\b", re.I),
    "profanity": re.compile(r"\b(stupid|idiot|hate\w*|damn)\b", re.I),
}
# 明确为公共规则/健康语境的安全白名单（完整句子，大小写不敏感）
SENSITIVE_SAFE_CONTEXTS = {"smoking is banned in public places by law."}
BAD_ZH_REPEAT = re.compile(r"(的的|了了|我我|你你|他他|她她|们们|这这|那那|很很|和和|与与)")
CJK_SPACE = re.compile(r"[\u4e00-\u9fff]\s+[\u4e00-\u9fff]")
BAD_ZH_PUNCT = re.compile(r"[，。！？；：、]{2,}")
BAD_PLACEHOLDER = re.compile(r"(\{[^}]*\}|__|TODO|TBD|待补|待定|占位|译：|null|undefined)", re.I)


def has_cjk(s: str) -> bool:
    return bool(CJK.search(s or ""))


def word_forms(word: str, pos: str) -> set[str]:
    fs = {word.lower()}
    try:
        for lst in inflect_forms(word, pos).values():
            fs |= {x.lower() for x in lst}
    except Exception:
        pass
    fs |= {word.lower() + s for s in ("", "s", "es", "ed", "ing")}
    return fs


def has_form(text: str, word: str, pos: str) -> bool:
    tl = (text or "").lower()
    toks = set(re.findall(r"[a-z]+(?:'[a-z]+)?", tl))
    return bool(word_forms(word, pos) & toks) or word.lower() in tl


def balanced_quotes(s: str) -> bool:
    return all(s.count(a) == s.count(b) for a, b in (("(", ")"), ("“", "”"), ('"', '"'), ("'", "'")) if a != "'") or True


def check_balanced(s: str) -> bool:
    return s.count("(") == s.count(")") and s.count("“") == s.count("”") and s.count('"') % 2 == 0


def main() -> int:
    pack = cijie.build_launch_pack_v180()
    stats = cijie.pack_stats_v180(pack)
    cards = pack["cards"]
    blockers: list[str] = []
    warnings: list[str] = []

    def block(name: str, ok: bool, detail: str = "") -> None:
        if not ok:
            blockers.append(f"{name}: {detail}")

    block("card_count_300", len(cards) == LAUNCH_WORD_COUNT, f"cards={len(cards)}")
    block("unique_words", len({c["w"] for c in cards}) == len(cards), "duplicate headwords")
    block("flags", pack["synthetic"] is True and pack["human_review"] is False and pack["version"] == cijie.__version__,
          f"flags version={pack['version']}")

    examples: list[dict] = []

    def add(layer: str, word: str, label: str, ex: str, zh: str, pos: str) -> None:
        examples.append({"layer": layer, "word": word, "label": label, "ex": str(ex or "").strip(), "zh": str(zh or "").strip(), "pos": pos})

    for c in cards:
        w, pos = c["w"], c["pos"]
        add("core", w, "core", c["ex"], c["ex_zh"], pos)
        for s in c["senses"]:
            add("sense", w, "sense", s["ex"], s["ex_zh"], pos)
        for ph in c["phrases"]:
            add("phrase", w, "phrase:" + ph["p"], ph["ex"], ph["ex_zh"], pos)
        for u in c["usage"]:
            add("usage", w, "usage:" + u["c"], u["ex"], u["ex_zh"], pos)

    # ---------- 1. 逐条例句/译文检查 ----------
    issues = defaultdict(list)
    sensitive_hits: list[dict] = []
    zh_ascii: list[dict] = []
    zh_repeat: list[dict] = []
    zh_space: list[dict] = []
    zh_badpunct: list[dict] = []
    zh_end: list[dict] = []
    en_style: list[dict] = []
    en_cjk: list[dict] = []
    en_long: list[dict] = []
    zh_len: list[dict] = []
    missing_target: list[dict] = []
    missing_field: list[dict] = []
    en_words: list[int] = []
    zh_chars: list[int] = []

    for e in examples:
        ex, zh, w, layer, pos = e["ex"], e["zh"], e["word"], e["layer"], e["pos"]
        if not ex or not zh:
            missing_field.append(e)
            continue
        if not has_form(ex, w, pos):
            missing_target.append(e)
        words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", ex)
        en_words.append(len(words))
        zh_chars.append(len(re.sub(r"\s", "", zh)))
        if CJK.search(ex):
            en_cjk.append(e)
        if len(words) > 22 or len(ex) > 170:
            en_long.append({"word": w, "layer": layer, "n_words": len(words), "ex": ex})
        if not ex[0].isupper() or ex[-1] not in ".!?\"”" or "  " in ex or not check_balanced(ex):
            en_style.append({"word": w, "layer": layer, "ex": ex})
        if not has_cjk(zh):
            issues["zh_no_cjk"].append({"word": w, "layer": layer, "zh": zh})
        if BAD_PLACEHOLDER.search(zh) or BAD_PLACEHOLDER.search(ex):
            issues["placeholder"].append({"word": w, "layer": layer, "ex": ex, "zh": zh})
        if BAD_ZH_REPEAT.search(zh):
            zh_repeat.append({"word": w, "layer": layer, "zh": zh})
        if CJK_SPACE.search(zh):
            zh_space.append({"word": w, "layer": layer, "zh": zh})
        if BAD_ZH_PUNCT.search(zh):
            zh_badpunct.append({"word": w, "layer": layer, "zh": zh})
        if zh[-1] not in "。！？…”）」』":
            zh_end.append({"word": w, "layer": layer, "zh": zh})
        letters = re.findall(r"[A-Za-z]{2,}", zh)
        if letters:
            zh_ascii.append({"word": w, "layer": layer, "zh": zh, "ascii": letters})
        if len(re.sub(r"\s", "", zh)) < 4 or len(re.sub(r"\s", "", zh)) > 60:
            zh_len.append({"word": w, "layer": layer, "zh": zh})
        low = ex.strip().lower()
        if low not in SENSITIVE_SAFE_CONTEXTS:
            for cat, pat in SENSITIVE.items():
                found = pat.findall(ex)
                if found:
                    sensitive_hits.append({"category": cat, "word": w, "layer": layer, "matches": found, "ex": ex})

    block("examples_complete", not missing_field, f"missing={len(missing_field)}")
    block("target_word_present_all_layers", not missing_target,
          f"missing={len(missing_target)} sample={[(x['word'], x['layer']) for x in missing_target[:5]]}")
    block("translation_has_cjk", not issues["zh_no_cjk"], f"count={len(issues['zh_no_cjk'])}")
    block("no_placeholder_text", not issues["placeholder"], f"count={len(issues['placeholder'])}")
    block("age_sensitive_scan_clean", not sensitive_hits,
          f"hits={len(sensitive_hits)} sample={sensitive_hits[:3]}")
    block("chinese_no_repeated_chars", not zh_repeat, f"count={len(zh_repeat)} sample={zh_repeat[:3]}")
    block("chinese_no_cjk_spaces", not zh_space, f"count={len(zh_space)} sample={zh_space[:3]}")
    block("chinese_no_double_punct", not zh_badpunct, f"count={len(zh_badpunct)} sample={zh_badpunct[:3]}")
    block("english_complete_sentence_style", not en_style, f"count={len(en_style)} sample={en_style[:3]}")
    block("english_no_cjk", not en_cjk, f"count={len(en_cjk)}")
    block("english_not_overlong", not en_long, f"over22={len(en_long)} sample={en_long[:3]}")

    if zh_end:
        warnings.append(f"chinese_missing_terminal_punct: {len(zh_end)} 条译文未以句末标点结尾（不阻断，提示自然度可优化）")
    if zh_ascii:
        warnings.append(f"chinese_contains_latin: {len(zh_ascii)} 条译文含拉丁字母词（可能是专名/缩写，需教师复核）")
    if zh_len:
        warnings.append(f"chinese_length_outlier: {len(zh_len)} 条译文短于 4 字或长于 60 字（不阻断）")

    # ---------- 2. 重复/复用检查 ----------
    by_ex: dict[str, list[dict]] = defaultdict(list)
    for e in examples:
        by_ex[e["ex"].strip().lower()].append(e)
    same_word_reuse = []
    cross_word_unexpected = []
    cross_word_shared_phrase = []
    for ex, group in by_ex.items():
        if len(group) <= 1:
            continue
        ws = {g["word"] for g in group}
        labels = {g["label"] for g in group}
        if len(ws) == 1:
            same_word_reuse.append({"example": ex, "items": [(g["word"], g["layer"], g["label"]) for g in group]})
        elif len(labels) == 1 and all(g["layer"] == "phrase" for g in group):
            cross_word_shared_phrase.append({"example": ex, "label": next(iter(labels)), "words": sorted(ws)})
        else:
            cross_word_unexpected.append({"example": ex, "items": [(g["word"], g["label"]) for g in group]})
    block("same_word_cross_layer_reuse_zero", not same_word_reuse,
          f"groups={len(same_word_reuse)} sample={same_word_reuse[:3]}")
    block("cross_word_unexpected_duplicates_zero", not cross_word_unexpected,
          f"groups={len(cross_word_unexpected)} sample={cross_word_unexpected[:3]}")

    by_zh: dict[str, list[dict]] = defaultdict(list)
    for e in examples:
        by_zh[e["zh"].strip()].append(e)
    zh_dup = [{"zh": k, "items": [(g["word"], g["layer"]) for g in v]} for k, v in by_zh.items() if len(v) > 1 and len({g["word"] for g in v}) > 1]
    if zh_dup:
        warnings.append(f"cross_word_same_chinese_translation: {len(zh_dup)} 条中文译文对应多个词的不同英文例句（需教师复核是否自然）")

    # ---------- 3. 分层统计 ----------
    layer_stats = {}
    for layer in ("core", "sense", "phrase", "usage"):
        rows = [e for e in examples if e["layer"] == layer]
        wl = [len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", e["ex"])) for e in rows]
        zl = [len(re.sub(r"\s", "", e["zh"])) for e in rows]
        layer_stats[layer] = {"n": len(rows), "avg_en_words": round(sum(wl) / max(1, len(wl)), 2), "max_en_words": max(wl or [0]),
                              "avg_zh_chars": round(sum(zl) / max(1, len(zl)), 2), "max_zh_chars": max(zl or [0])}
    hist = Counter()
    for n in en_words:
        hist["1-6" if n <= 6 else "7-10" if n <= 10 else "11-14" if n <= 14 else "15-18" if n <= 18 else "19+"] += 1

    # v1.79 旧包当前同词复用组数（应已随 usage TSV 修复归零）
    v179_pack = build_launch_pack_v179()
    v179_groups: dict[str, set] = defaultdict(set)
    for c in v179_pack["cards"]:
        w = c["w"]
        v179_groups[c["ex"].strip().lower()].add((w, "core"))
        for s in c["senses"]:
            v179_groups[s["ex"].strip().lower()].add((w, "sense"))
        for ph in c["phrases"]:
            v179_groups[ph["ex"].strip().lower()].add((w, "phrase"))
        for u in c["usage"]:
            v179_groups[u["ex"].strip().lower()].add((w, "usage"))
    v179_same_word = sum(1 for g in v179_groups.values() if len(g) > 1 and len({w for w, _ in g}) == 1)

    report = {
        "version": cijie.__version__,
        "kind": "content_quality_lint_v180",
        "synthetic": True,
        "human_review": False,
        "passed": not blockers,
        "blockers_count": len(blockers),
        "blockers": blockers,
        "warnings_count": len(warnings),
        "warnings": warnings,
        "cards": len(cards),
        "examples_checked": len(examples),
        "translations_checked": sum(1 for e in examples if e["zh"]),
        "layer_stats": layer_stats,
        "english_word_count": {"avg": round(sum(en_words) / max(1, len(en_words)), 2), "max": max(en_words or [0]),
                               "min": min(en_words or [0]), "hist": dict(hist)},
        "chinese_char_count": {"avg": round(sum(zh_chars) / max(1, len(zh_chars)), 2), "max": max(zh_chars or [0]),
                               "min": min(zh_chars or [0])},
        "same_word_cross_layer_reuse_groups": len(same_word_reuse),
        "same_word_reuse_detail": same_word_reuse[:10],
        "cross_word_shared_phrase_groups": len(cross_word_shared_phrase),
        "cross_word_shared_phrase_note": "同一短语条目同时挂在两个中心词卡片下（如 a handsome young man 同属 man/young），属短语共享，非违规复用。",
        "cross_word_unexpected_duplicates": len(cross_word_unexpected),
        "cross_word_unexpected_detail": cross_word_unexpected[:10],
        "cross_word_same_chinese_translation": len(zh_dup),
        "sensitive_scan": {"categories": list(SENSITIVE), "safe_contexts": sorted(SENSITIVE_SAFE_CONTEXTS), "hits": sensitive_hits},
        "chinese_naturalness": {
            "no_cjk": len(issues["zh_no_cjk"]), "placeholder": len(issues["placeholder"]),
            "repeated_chars": len(zh_repeat), "cjk_spaces": len(zh_space), "double_punct": len(zh_badpunct),
            "missing_terminal_punct": len(zh_end), "latin_letters": len(zh_ascii), "length_outlier": len(zh_len),
            "latin_samples": zh_ascii[:8], "missing_terminal_samples": zh_end[:8],
        },
        "english_style": {"cjk": len(en_cjk), "overlong": len(en_long), "style_issues": len(en_style),
                          "style_samples": en_style[:8]},
        "missing_target": len(missing_target),
        "v179_legacy_same_word_reuse_after_fix": v179_same_word,
        "stats": stats,
        "note": "规则 lint 通过不等于语言质量已被真人教师认可；全部内容仍为 AI 辅助原创（synthetic=true / human_review=false），待教师抽检与真实学生试点。",
    }
    out_json = ROOT / "reports" / "v1.18" / "content_lint_v180.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# v1.80 学习内容质量 lint（300 词 · 四层例句与译文）",
        "",
        f"- 版本：{cijie.__version__}",
        f"- 结论：**{'通过（0 blockers）' if not blockers else '存在阻断项'}**；警告 {len(warnings)} 类。",
        f"- 覆盖：300 词；核心/义项/短语/用法例句共 **{len(examples):,}** 条，中文译文 **{sum(1 for e in examples if e['zh']):,}** 条。",
        f"- 英文句长：平均 {report['english_word_count']['avg']} 词，最长 {report['english_word_count']['max']} 词；分布 {json.dumps(dict(hist), ensure_ascii=False)}。",
        f"- 中文译文长度：平均 {report['chinese_char_count']['avg']} 字，最长 {report['chinese_char_count']['max']} 字。",
        f"- 同词跨层例句复用：**{len(same_word_reuse)} 组**（v1.79 曾为 8 组，v1.80 改写 8 条用法层例句后清零；对旧包重算同样为 {v179_same_word} 组）。",
        f"- 跨词共享短语例句：{len(cross_word_shared_phrase)} 组（同一短语挂在两个中心词卡片下，属正常共享）；跨词非预期重复 **{len(cross_word_unexpected)}** 组。",
        "",
        "## 分层统计",
        "",
        "| 层 | 条数 | 平均英文词数 | 最长英文词数 | 平均中文字数 | 最长中文字数 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for layer in ("core", "sense", "phrase", "usage"):
        st = layer_stats[layer]
        lines.append(f"| {layer} | {st['n']} | {st['avg_en_words']} | {st['max_en_words']} | {st['avg_zh_chars']} | {st['max_zh_chars']} |")
    lines += [
        "",
        "## 阻断项（必须为 0）",
        "",
        f"- 卡片数 / 唯一词：{'通过' if len(cards) == LAUNCH_WORD_COUNT else '失败'}",
        f"- 目标词（含常见词形）在所有例句层出现：缺失 {len(missing_target)} 条",
        f"- 中文译文含汉字且长度合理：缺失/异常 {len(issues['zh_no_cjk'])} 条；长度离群 {len(zh_len)} 条（警告）",
        f"- 适龄敏感词扫描（暴力/成人/药物/脏话）：命中 **{len(sensitive_hits)}** 条；安全语境白名单 {len(SENSITIVE_SAFE_CONTEXTS)} 条（`Smoking is banned in public places by law.` 属公共健康法规语境）",
        f"- 中文自然度（叠字、汉字间空格、双标点、占位符）：重复字 {len(zh_repeat)}；汉字间空格 {len(zh_space)}；双标点 {len(zh_badpunct)}；占位符 {len(issues['placeholder'])}",
        f"- 英文句子风格（首字母大写、句末标点、括号/引号配对、无双空格）：问题 **{len(en_style)}** 条",
        f"- 英文例句不含汉字 / 不超过 22 词：含汉字 {len(en_cjk)}；过长 {len(en_long)}",
        f"- 跨词非预期重复例句：**{len(cross_word_unexpected)}** 组；同词跨层复用：**{len(same_word_reuse)}** 组",
        "",
        "## 警告（不阻断，列入教师抽检）",
    ]
    if warnings:
        for w_ in warnings:
            lines.append(f"- {w_}")
    else:
        lines.append("- 无。")
    lines += [
        "",
        "## 证据边界",
        "- 以上为规则校验结果，不是真人教师语言质量评审；全部 300 词内容与 58 条补充层均为 AI 辅助原创，`synthetic=true / human_review=false`。",
        "- 适龄敏感词表为项目自建保守词表，只做正面筛查，不宣称覆盖所有语境风险；教师抽检工具见 `docs/TEACHER_REVIEW_KIT_v1.80.md`。",
        "- 项目不宣称绝对零法律风险；律师意见、软著、商标、DOI 与真实学生试点数据仍未完成。",
        "",
    ]
    (ROOT / "docs" / "CONTENT_QA_v1.80.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"passed": not blockers, "blockers": len(blockers), "warnings": len(warnings), "examples": len(examples),
                      "same_word_reuse": len(same_word_reuse), "v179_same_word": v179_same_word,
                      "shared_phrase": len(cross_word_shared_phrase), "sensitive_hits": len(sensitive_hits),
                      "zh_latin": len(zh_ascii), "zh_missing_end": len(zh_end), "en_style": len(en_style),
                      "zh_dup": len(zh_dup)}, ensure_ascii=False))
    if blockers:
        for b in blockers[:12]:
            print("BLOCKER:", b)
        return 1
    print("CONTENT LINT V180 PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())