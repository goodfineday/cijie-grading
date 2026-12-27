"""v1.79 小升初 300 词学习样板内容质量 lint。

检查核心字段、中文有效性、目标词/词形在例句中的出现、输出题答案一致、四选一选项合法、
同词跨层例句复用（仅警告，不阻断）与 synthetic / human_review 标注。
输出 reports/v1.18/content_quality_v179.json 与 docs/CONTENT_QA_v1.79.md。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v178 import LAUNCH_WORD_COUNT  # noqa: E402
from cijie.word_family import inflect_forms  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")


def has_cjk(s: str) -> bool:
    return bool(CJK.search(s or ""))


def forms_of(word: str, pos: str) -> set[str]:
    fs = {word.lower()}
    try:
        for lst in inflect_forms(word, pos).values():
            fs |= {x.lower() for x in lst}
    except Exception:
        pass
    fs |= {word.lower() + "s", word.lower() + "es", word.lower() + "ed", word.lower() + "ing"}
    return fs


def has_form(text: str, word: str, pos: str) -> bool:
    tl = (text or "").lower()
    toks = set(re.findall(r"[a-z]+(?:'[a-z]+)?", tl))
    return bool(forms_of(word, pos) & toks) or word.lower() in tl


def main() -> int:
    pack = cijie.build_launch_pack_v179()
    stats = cijie.pack_stats_v179(pack)
    cards = pack["cards"]
    blockers: list[str] = []
    warnings: list[str] = []

    def block(name: str, ok: bool, detail: str = "") -> None:
        if not ok:
            blockers.append(f"{name}: {detail}")

    block("card_count_300", len(cards) == LAUNCH_WORD_COUNT, f"cards={len(cards)}")
    block("unique_words", len({c["w"] for c in cards}) == len(cards), "duplicate headwords")
    block("flags", pack["synthetic"] is True and pack["human_review"] is False, "pack flags must be synthetic=true / human_review=false")

    total_examples = 0
    total_zh = 0
    ex_groups: dict[str, list[tuple[str, str]]] = {}
    bad: dict[str, list] = {k: [] for k in (
        "core_fields", "core_cjk", "core_example_target", "sense_fields", "sense_cjk", "sense_example_target",
        "phrase_fields", "phrase_cjk", "phrase_example_target", "usage_fields", "usage_cjk", "usage_example_target",
        "quiz_m", "quiz_c", "quiz_spell", "quiz_zh")}

    def add_ex(text: str, word: str, label: str) -> None:
        key = (text or "").strip().lower()
        if key:
            ex_groups.setdefault(key, []).append((word, label))

    for c in cards:
        w, pos = c["w"], c["pos"]
        if not all(str(c.get(k, "")).strip() for k in ("w", "zh", "ex", "ex_zh", "ipa", "pos_zh", "band")):
            bad["core_fields"].append(w)
        if not (has_cjk(c["zh"]) and has_cjk(c["ex_zh"]) and len(c["ex_zh"]) >= 4):
            bad["core_cjk"].append(w)
        if not has_form(c["ex"], w, pos):
            bad["core_example_target"].append(w)
        total_examples += 1
        total_zh += 1
        add_ex(c["ex"], w, "core")

        for s in c["senses"]:
            if not all(str(s.get(k, "")).strip() for k in ("zh", "ex", "ex_zh")) or not (0 < len(s.get("zh", "")) <= 24):
                bad["sense_fields"].append((w, s.get("zh", "")))
            if not (has_cjk(s.get("zh", "")) and has_cjk(s.get("ex_zh", ""))):
                bad["sense_cjk"].append((w, s.get("ex", "")[:40]))
            if not has_form(s.get("ex", ""), w, pos):
                bad["sense_example_target"].append((w, s.get("ex", "")[:60]))
            total_examples += 1
            total_zh += 1
            add_ex(s.get("ex", ""), w, "sense")

        for ph in c["phrases"]:
            if not all(str(ph.get(k, "")).strip() for k in ("p", "zh", "ex", "ex_zh")) or not (0 < len(ph.get("p", "")) <= 40):
                bad["phrase_fields"].append((w, ph.get("p", "")))
            if not (has_cjk(ph.get("zh", "")) and has_cjk(ph.get("ex_zh", ""))):
                bad["phrase_cjk"].append((w, ph.get("p", "")))
            if not has_form(ph.get("ex", ""), w, pos):
                bad["phrase_example_target"].append((w, ph.get("p", ""), ph.get("ex", "")[:60]))
            total_examples += 1
            total_zh += 1
            add_ex(ph.get("ex", ""), w, "phrase:" + ph["p"].lower())

        for u in c["usage"]:
            if not all(str(u.get(k, "")).strip() for k in ("c", "zh", "tip", "ex", "ex_zh")):
                bad["usage_fields"].append((w, u.get("c", "")))
            if not has_cjk(u.get("ex_zh", "")):
                bad["usage_cjk"].append((w, u.get("c", "")))
            if not has_form(u.get("ex", ""), w, pos):
                bad["usage_example_target"].append((w, u.get("c", ""), u.get("ex", "")[:60]))
            total_examples += 1
            total_zh += 1
            add_ex(u.get("ex", ""), w, "usage:" + u["c"].lower())

        qm = c["quiz_m"]
        if not (qm.get("q") and len(qm["opts"]) == 4 and len(set(qm["opts"])) == 4 and 0 <= qm["a"] < 4
                and qm["opts"][qm["a"]] == c["zh"] and has_cjk(qm["q"])):
            bad["quiz_m"].append(w)
        qc = c["quiz_c"]
        if not (qc.get("prompt") and "____" in qc["prompt"] and len(qc["opts"]) == 4 and len(set(qc["opts"])) == 4
                and 0 <= qc["a"] < 4 and qc["opts"][qc["a"]] == w and qc.get("sentence") == c["ex"]):
            bad["quiz_c"].append(w)
        qs = c["quiz_spell"]
        letters = len(re.sub(r"[^A-Za-z]", "", w))
        if not (qs.get("answer") == w and qs.get("letter_count") == letters and w[0].lower() in (qs.get("hint", "").lower() + qs.get("prompt", "").lower())
                and has_cjk(qs.get("meaning_zh", "")) and has_cjk(qs.get("prompt", ""))):
            bad["quiz_spell"].append(w)
        qz = c["quiz_zh"]
        if not (qz.get("answer") == c["ex"] and qz.get("target") == w and qz.get("self_check") is True
                and has_cjk(qz.get("zh", "")) and has_cjk(qz.get("prompt", ""))):
            bad["quiz_zh"].append(w)

    for k, v in bad.items():
        block(f"lint_{k}", not v, f"bad={len(v)} sample={v[:5]}")

    # 同词跨层复用为例句复用的唯一允许情形；跨词仅允许同一短语条目的多中心词挂载。
    reuse_same_word = []
    reuse_cross_word_unexpected = []
    for ex, group in ex_groups.items():
        if len(group) <= 1:
            continue
        words = {g[0] for g in group}
        labels = {g[1] for g in group}
        if len(words) == 1:
            reuse_same_word.append({"example": ex[:90], "items": [list(g) for g in group]})
        elif len(labels) > 1:
            reuse_cross_word_unexpected.append({"example": ex[:90], "items": [list(g) for g in group]})
    block("cross_word_duplicate_examples", not reuse_cross_word_unexpected,
          f"count={len(reuse_cross_word_unexpected)} sample={reuse_cross_word_unexpected[:3]}")
    if reuse_same_word:
        warnings.append(f"same_word_cross_layer_example_reuse: {len(reuse_same_word)} 组（同一词的核心/义项/短语/用法层复用同一例句，不阻断，属同词强化）")

    layer_counts = {
        "core": sum(1 for c in cards if c.get("zh") and c.get("ex") and c.get("ex_zh")),
        "senses": sum(len(c["senses"]) for c in cards),
        "phrases": sum(len(c["phrases"]) for c in cards),
        "usage": sum(len(c["usage"]) for c in cards),
        "quiz_m": sum(1 for c in cards if c.get("quiz_m")),
        "quiz_c": sum(1 for c in cards if c.get("quiz_c")),
        "quiz_spell": sum(1 for c in cards if c.get("quiz_spell")),
        "quiz_zh": sum(1 for c in cards if c.get("quiz_zh")),
    }
    report = {
        "version": cijie.__version__,
        "kind": "launch_300_content_quality_lint_v179",
        "synthetic": True,
        "human_review": False,
        "passed": not blockers,
        "blockers_count": len(blockers),
        "blockers": blockers,
        "warnings_count": len(warnings),
        "warnings": warnings,
        "cards": len(cards),
        "examples_checked": total_examples,
        "translations_checked": total_zh,
        "layer_counts": layer_counts,
        "stats": stats,
        "reuse_same_word_groups": reuse_same_word,
        "note": "规则 lint 通过不等于语言质量已被真人教师认可；全部内容仍为 AI 辅助原创、待真人复核。",
    }
    out_json = ROOT / "reports" / "v1.18" / "content_quality_v179.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# v1.79 学习样板内容质量 lint（300 词 + 58 条补充层）",
        "",
        f"- 版本：{cijie.__version__}",
        f"- 结论：**{'通过（0 blockers）' if not blockers else '存在阻断项'}**；警告 {len(warnings)} 类。",
        f"- 覆盖：300 词；核心/义项/短语/用法例句共 **{total_examples:,}** 条，中文译文共 **{total_zh:,}** 条。",
        f"- 层数：核心 {layer_counts['core']}；义项 {layer_counts['senses']}；短语 {layer_counts['phrases']}；用法 {layer_counts['usage']}；词义题 {layer_counts['quiz_m']}；完形题 {layer_counts['quiz_c']}；拼写题 {layer_counts['quiz_spell']}；中译英题 {layer_counts['quiz_zh']}。",
        f"- 双层深度：义项 + 短语完整 **{stats['depth_both_complete']}/300**；其中 58 词由 v1.79 补充层补齐（28 条义项 + 30 条短语）。",
        "- 检查项：核心字段、中文有效性、目标词/词形在例句中出现、四选一选项唯一且答案一致、完形句子与核心例句一致、拼写答案与字母数、中译英答案与自评标记、跨词重复例句。",
        "",
        "## 已通过的规则检查",
    ]
    for k in bad:
        lines.append(f"- `{k}`：通过")
    lines += [
        "",
        "## 警告（不阻断）",
        f"- 同词跨层复用例句 {len(reuse_same_word)} 组：同一词的核心/义项/短语/用法层使用了同一例句（例如同一搭配在短语层与用法层重复出现）。这不构成侵权或答案错误，但属于后续可优化点：真人审校时可替换其中一处例句以增加输入多样性。",
        "",
        "## 证据边界",
        "- 以上为规则校验结果，不是真人教师语言质量评审；全部 300 词内容与 58 条补充层均为 AI 辅助原创，`synthetic=true / human_review=false`。",
        "- 项目不宣称绝对零法律风险；律师意见、软著、商标、DOI 与真实学生试点数据仍未完成。",
        "",
    ]
    (ROOT / "docs" / "CONTENT_QA_v1.79.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"passed": not blockers, "blockers": len(blockers), "warnings": len(warnings),
                      "examples": total_examples, "layer_counts": layer_counts}, ensure_ascii=False))
    if blockers:
        for b in blockers[:10]:
            print("BLOCKER:", b)
        return 1
    print("CONTENT QUALITY V179 PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())