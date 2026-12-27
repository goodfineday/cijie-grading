# -*- coding: utf-8 -*-
"""v1.82 全库人工复核队列：把 lint 警告落成可逐条分派、回填的 CSV 与说明文档。"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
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
from content_lint_v181 import check_rows  # noqa: E402
from content_lint_v182 import phrase_forms_match  # noqa: E402

FIELDS = ["queue_id", "category", "priority", "layer", "word", "issue", "en", "zh", "detail",
          "suggested_action", "source_version", "status", "reviewer", "decision", "review_note"]
PRIORITY = {"sensitive_context": "P1_teacher", "duplicate_example": "P2", "duplicate_translation": "P2",
            "phrase_inflection_unverified": "P2", "zh_ascii": "P3"}


def main() -> int:
    rows = []
    for x in core_mod.CORE_ENTRIES:
        rows.append({"layer": "core", "word": x["word"], "pos": "", "ex": x["example_original"], "zh": x["example_zh"]})
    for x in usage_mod.USAGE_NOTES:
        rows.append({"layer": "usage", "word": x["word"], "pos": x.get("pos", ""), "ex": x["example_original"], "zh": x["example_zh"]})
    for x in sp_mod.SENSE_ENTRIES:
        rows.append({"layer": "sense", "word": x["word"], "pos": x.get("pos", ""), "ex": x["example_original"], "zh": x["example_zh"]})
    for x in sp_mod.PHRASE_ENTRIES:
        rows.append({"layer": "phrase", "word": x["phrase"], "pos": "", "ex": x["example_original"], "zh": x["example_zh"]})
    ph_rows = [r for r in rows if r["layer"] == "phrase"]
    nonphrase = [r for r in rows if r["layer"] != "phrase"]
    fr = check_rows(nonphrase, strict_target=True)
    fp = check_rows(ph_rows, strict_target=False)

    queue = []

    def add(cat, layer, word, issue, en, zh, detail, action):
        queue.append({"category": cat, "priority": PRIORITY[cat], "layer": layer, "word": word, "issue": issue,
                      "en": en, "zh": zh, "detail": detail, "suggested_action": action,
                      "source_version": cijie.__version__, "status": "pending_human_review",
                      "reviewer": "", "decision": "", "review_note": ""})

    # 1) 重复英文例句
    by_ex = defaultdict(list)
    for r in rows:
        by_ex[r["ex"].strip().lower()].append(r)
    for ex, g in sorted(by_ex.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        keys = sorted({(x["layer"], x["word"]) for x in g})
        if len(keys) > 1:
            add("duplicate_example", "/".join(sorted({x["layer"] for x in g})), " | ".join(f"{l}:{w}" for l, w in keys),
                "cross_entry_duplicate_example", ex, g[0]["zh"],
                f"{len(keys)} 个不同词条/层共用同一英文例句", "教师判断是否可接受：保留、为其中一方改写例句并同步改写中文译文")

    # 2) 重复中文译文
    by_zh = defaultdict(list)
    for r in rows:
        by_zh[r["zh"].strip()].append(r)
    for zh, g in sorted(by_zh.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        keys = sorted({(x["layer"], x["word"]) for x in g})
        if len(keys) > 1:
            add("duplicate_translation", "/".join(sorted({x["layer"] for x in g})), " | ".join(f"{l}:{w}" for l, w in keys),
                "cross_entry_duplicate_translation", g[0]["ex"], zh,
                f"{len(keys)} 个不同词条/层共用同一中文译文", "教师判断：保留公共译法，或改写其中一方英文例句与中文译文")

    # 3) 适龄敏感词命中
    for hit in fr["sensitive"] + fp["sensitive"]:
        add("sensitive_context", hit.get("layer", ""), hit.get("word", ""), "age_sensitive_hit:" + str(hit.get("category", "")),
            hit.get("ex", ""), "", "matches=" + ",".join(str(m) for m in hit.get("matches", [])),
            "教师结合学段与语境判定：目标词/正常用法保留，隐喻、暴力、医疗或公共安全等不适宜语境改写并同步译文")

    # 4) 短语规则未命中
    for r in ph_rows:
        if not phrase_forms_match(r["ex"], r["word"]):
            add("phrase_inflection_unverified", "phrase", r["word"], "phrase_rule_unverified", r["ex"], r["zh"],
                "例句未按词元屈折/宾语插入规则验证到短语", "教师确认短语在例句中是否真实出现且用法自然；必要时改写例句并同步译文")

    # 5) 中文译文含连续拉丁字母
    for tag, data in (("nonphrase", fr["issues"]["zh_ascii"]), ("phrase", fp["issues"]["zh_ascii"])):
        for r in data:
            add("zh_ascii", r.get("layer", ""), r.get("word", ""), "zh_contains_ascii", "", r.get("zh", ""),
                "中文译文含 2 个以上连续拉丁字母", "教师确认是否属于必要专名/缩写；非必要则改为自然中文")

    out_csv = ROOT / "reports" / "v1.18" / "content_review_queue_v182.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["queue_id"] + FIELDS)
        w.writeheader()
        for i, item in enumerate(queue, 1):
            item["queue_id"] = f"CRQ182-{i:04d}"
            w.writerow(item)

    counts = defaultdict(int)
    for x in queue:
        counts[x["category"]] += 1
    summary = {"version": cijie.__version__, "kind": "content_review_queue_v182", "synthetic": True, "human_review": False,
               "queue_rows": len(queue), "by_category": dict(counts), "reviewed": 0, "status": "awaiting_human_review",
               "csv_path": "reports/v1.18/content_review_queue_v182.csv"}
    (ROOT / "reports" / "v1.18" / "content_review_queue_v182.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# v1.82 全库内容人工复核队列",
        "",
        "> 队列共 **%d** 行，当前 `status=pending_human_review`、已复核 0 行。本队列是给真人教师/编辑使用的空白工作台，不含任何伪造的真人复核结果。" % len(queue),
        "",
        "## 一、队列分布",
        "",
        "| 类别 | 行数 | 优先级 | 说明 |",
        "|---|---:|---|---|",
        f"| 跨条目重复英文例句 | {counts['duplicate_example']} | P2 | 不同词条/层共用同一英文例句，教师判断保留或改写 |",
        f"| 跨条目重复中文译文 | {counts['duplicate_translation']} | P2 | 不同词条/层共用同一中文译文，教师判断保留公共译法或改写 |",
        f"| 适龄敏感词语境 | {counts['sensitive_context']} | P1 | 目标词/屈折与隐喻、医疗、公共安全等语境分开标注 |",
        f"| 短语规则未命中 | {counts['phrase_inflection_unverified']} | P2 | v1.81 为 522 条，v1.82 词元屈折 + 宾语插入规则降至 {counts['phrase_inflection_unverified']} 条 |",
        f"| 中文译文含拉丁字母 | {counts['zh_ascii']} | P3 | 确认是否必要专名/缩写 |",
        f"| **合计** | **{len(queue)}** | | |",
        "",
        "## 二、文件与字段",
        "",
        "- CSV：`reports/v1.18/content_review_queue_v182.csv`（UTF-8 BOM，Excel 可直接打开）。",
        "- 关键列：`queue_id`、`category`、`priority`、`layer`、`word`、`issue`、`en`、`zh`、`detail`、`suggested_action`、`status`、`reviewer`、`decision`、`review_note`。",
        "- 回填方式：教师逐行填写 `reviewer`（可用化名/工号）、`decision`（keep / rewrite / remove）、`review_note`，把 `status` 改为 `reviewed`；回填前请勿覆盖原 CSV。",
        "",
        "## 三、使用建议",
        "",
        "1. 先处理 P1 敏感词语境（126 行），确认是否适合目标学段；",
        "2. 再处理 80 组重复例句与 89 组重复译文，优先改写影响学习区分度的条目；",
        "3. 对 59 条短语未命中与 21 条中文含拉丁字母做抽检与必要改写；",
        "4. 改写英文例句时同步改写中文译文，避免“英文改了、译文没改”。",
        "",
        "## 四、边界",
        "",
        "- 队列是规则筛查结果，不是错误定罪；是否保留由真人教师判断。",
        "- 在真人回填前，任何报告都只应表述为 `0 条真人复核结果`，不得把 `pending_human_review` 写成“已通过教师审核”。",
        "",
    ]
    (ROOT / "docs" / "CONTENT_REVIEW_QUEUE_v1.82.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())