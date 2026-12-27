# -*- coding: utf-8 -*-
"""v1.82 AI 规则预审对抗校准：用人工植入缺陷 + 干净对照，测量规则预审的检出率与盲区。

这不是“AI 给内容打分 5.0 所以内容没问题”，而是一次诚实的校准实验：
- 干净对照（不植入缺陷）→ 观察误报；
- 可规则检测的植入缺陷 → 观察检出率；
- 语义错配（把译文替换成另一条完全不相关的中文译文）→ 明确作为规则预审的结构性盲区统计。
全部数据 synthetic=true / human_review=false。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cijie  # noqa: E402
from content_lint_v181 import check_rows  # noqa: E402

SAMPLE_N = 60
NEUTRAL_SENTENCES = [
    "The weather was pleasant during the afternoon walk.",
    "Our neighbors planned a quiet afternoon by the river.",
    "Several colorful kites rose above the open field.",
    "A cheerful song floated from the small stage.",
    "The museum opened a new room for local history.",
]


def pre_review(row: dict) -> dict:
    """透明规则预审：返回 codes、五维分数与 flag。"""
    res = check_rows([row], strict_target=True)
    issue = res["issues"]
    codes = set()
    if issue["missing"]:
        codes.add("missing")
    for k in ("missing_target", "en_long", "en_style", "en_cjk", "placeholder", "zh_no_cjk",
              "zh_repeat", "zh_space", "zh_punct", "zh_ascii", "zh_len"):
        if issue[k]:
            codes.add(k)
    if res["sensitive"]:
        codes.add("sensitive")
    scores = {
        "meaning_accuracy": 2 if codes & {"missing", "missing_target", "placeholder"} else 5,
        "example_naturalness": 2 if codes & {"en_style", "en_long", "en_cjk", "placeholder"} else 5,
        "translation_naturalness": 2 if codes & {"missing", "zh_no_cjk", "zh_repeat", "zh_space", "zh_punct", "zh_ascii"} else 5,
        "age_appropriateness": 2 if "sensitive" in codes else 5,
        "level_fit": 2 if codes & {"en_long", "zh_len", "missing_target"} else 5,
    }
    return {"codes": sorted(codes), "scores": scores, "flagged": bool(codes)}


def pick_neutral(word: str, pos: str) -> str:
    for s in NEUTRAL_SENTENCES:
        r = {"layer": "core", "word": word, "pos": pos, "ex": s, "zh": "一个安静的下午。"}
        rr = check_rows([r], strict_target=True)
        if not rr["issues"]["missing_target"] and not rr["issues"]["en_style"]:
            return s
    return NEUTRAL_SENTENCES[0]


def main() -> int:
    pack = cijie.build_launch_pack_v181()
    cards = pack["cards"][:: max(1, len(pack["cards"]) // SAMPLE_N)][:SAMPLE_N]
    assert len(cards) == SAMPLE_N, len(cards)
    conditions = {
        "clean": "干净对照（原始词卡）",
        "missing_target": "植入缺陷：英文例句不含目标词",
        "placeholder": "植入缺陷：英文例句含占位符 TODO",
        "en_cjk": "植入缺陷：英文例句混入中文",
        "en_overlong": "植入缺陷：英文例句超长（追加从句）",
        "zh_missing": "植入缺陷：中文译文缺失",
        "semantic_swap": "植入缺陷：中文译文替换为另一张词卡的译文（语义错配）",
    }
    expected_detect = {"clean": False, "missing_target": True, "placeholder": True, "en_cjk": True,
                       "en_overlong": True, "zh_missing": True, "semantic_swap": False}

    rows_out = []
    per_condition = {}
    for cname, desc in conditions.items():
        rows, hits, flags = [], 0, 0
        for i, c in enumerate(cards):
            word, pos = c["w"], c.get("pos", "")
            ex, zh = c["ex"], c["ex_zh"]
            if cname == "missing_target":
                ex = pick_neutral(word, pos)
            elif cname == "placeholder":
                ex = ex + " TODO"
            elif cname == "en_cjk":
                ex = ex + " （补充）"
            elif cname == "en_overlong":
                ex = (ex + " Everyone agreed that the plan would help many people in the town and that the next step "
                           "would be shared with all families before the end of the month.").strip()
            elif cname == "zh_missing":
                zh = ""
            elif cname == "semantic_swap":
                zh = cards[(i + 7) % SAMPLE_N]["ex_zh"]
            row = {"layer": "core", "word": word, "pos": pos, "ex": ex, "zh": zh}
            rr = pre_review(row)
            flagged = rr["flagged"]
            flags += int(flagged)
            if expected_detect[cname]:
                hits += int(flagged)
            rows.append({"word": word, "condition": cname, "flagged": flagged, "codes": rr["codes"],
                         "scores": rr["scores"], "ex": ex, "zh": zh, "synthetic": True, "human_review": False})
        n = len(cards)
        if expected_detect[cname]:
            rate = round(hits / n, 4)
        else:
            rate = round(flags / n, 4)
        per_condition[cname] = {"description": desc, "n": n, "expected_detect": expected_detect[cname],
                                "flagged": flags, "detection_rate": rate if expected_detect[cname] else None,
                                "false_positive_rate": rate if not expected_detect[cname] else None}
        rows_out.extend(rows)

    detectable = [c for c in conditions if expected_detect[c]]
    detectable_rows = [r for r in rows_out if r["condition"] in detectable]
    tp = sum(1 for r in detectable_rows if r["flagged"])
    detect_rates = [per_condition[c]["detection_rate"] for c in detectable]
    clean_fp = per_condition["clean"]["false_positive_rate"]
    blind_rate = 1 - per_condition["semantic_swap"]["false_positive_rate"]
    summary = {
        "version": cijie.__version__, "kind": "ai_review_calibration_v182",
        "synthetic": True, "human_review": False, "real_teacher_data": False,
        "sample_size": SAMPLE_N, "total_probes": len(rows_out),
        "per_condition": per_condition,
        "rule_detectable_recall": round(tp / max(1, len(detectable_rows)), 4),
        "mean_detectable_recall": round(sum(detect_rates) / len(detect_rates), 4),
        "clean_false_positive_rate": clean_fp,
        "semantic_swap_miss_rate": round(blind_rate, 4),
        "rule_detectable_tp": tp, "rule_detectable_n": len(detectable_rows),
        "boundary": "规则预审只能做表面与结构规则检查（缺词、占位符、中英混入、超长、空译文等），无法可靠判断语义错配、翻译腔或学段适切性；本校准为 AI 合成数据，不是真人教师评分。",
    }
    (ROOT / "reports" / "v1.18" / "ai_review_calibration_v182.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# v1.82 AI 规则预审对抗校准",
        "",
        "> 本实验为 AI 合成数据（`synthetic=true / human_review=false`），不是真人教师评分。目标不是证明“AI 预审已经很好”，而是量化它能抓到什么、抓不到什么。",
        "",
        f"- 抽样：300 词旗舰学习包中的 **{SAMPLE_N}** 张词卡；每张卡构造 {len(conditions)} 种条件，共 **{len(rows_out)}** 个探针。",
        f"- 规则可检出的植入缺陷平均召回率：**{summary['mean_detectable_recall']:.1%}**（{tp}/{len(detectable_rows)}）。",
        f"- 干净对照误报率：**{clean_fp:.1%}**（0 误报则说明规则在干净样本上未乱报警）。",
        f"- 语义错配（把译文替换为另一张卡的不相关译文）漏检率：**{blind_rate:.1%}** —— 这是当前规则预审的结构性盲区。",
        "",
        "## 一、逐条件结果",
        "",
        "| 条件 | 说明 | 期望规则检出 | 被标记数 | 检出率 / 误报率 |",
        "|---|---|---:|---:|---:|",
    ]
    for c, v in per_condition.items():
        rate = v["detection_rate"] if v["expected_detect"] else v["false_positive_rate"]
        label = "检出率" if v["expected_detect"] else "误报/漏检率"
        lines.append(f"| {c} | {v['description']} | {'是' if v['expected_detect'] else '否（盲区）'} | {v['flagged']}/{v['n']} | {label} {rate:.1%} |")
    lines += [
        "",
        "## 二、结论与后续",
        "",
        "1. 规则预审适合做**提交前自检**：缺目标词、占位符、中英混入、英文超长、空译文等能被稳定拦下。",
        "2. 规则预审**不能**判断语义错配、翻译腔、释义是否适龄、例句是否真正自然地使用该词——这些必须交由真人教师。",
        "3. 因此 v1.82 不再只报告“AI 预审全部 5.0 分”，而是同时披露植入缺陷检出率与语义错配盲区；内容权威结论仍只能来自 `content_review_queue_v182.csv` 的真人回填与真实课堂试点。",
        "4. 下一步可把语义错配样本作为真人教师培训与一致性检验的锚题（anchor items），并比较规则预审与真人判断的差异。",
        "",
        "## 三、边界",
        "",
        "- 本报告不含任何真实教师评分；`real_teacher_data=false`。",
        "- 探针由程序从 300 词包确定性构造，只用于测试预审工具本身，不代表主词库存在同样比例的真实缺陷。",
        "",
    ]
    (ROOT / "docs" / "AI_REVIEW_CALIBRATION_v1.82.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({k: summary[k] for k in ("rule_detectable_recall", "mean_detectable_recall", "clean_false_positive_rate", "semantic_swap_miss_rate", "total_probes")}, ensure_ascii=False))
    print("CALIBRATION " + ("OK" if summary["rule_detectable_recall"] >= 0.95 and clean_fp <= 0.05 else "CHECK"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())