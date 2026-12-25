"""v1.42 学段 × 话题覆盖矩阵：把“学段量级预设”与“原创话题索引”交叉起来。

输出：
- reports/v1.18/curriculum_matrix_v142.json
- docs/CURRICULUM_MATRIX_v1.42.md

说明：本矩阵只统计本项目词库与原创话题索引的内部覆盖，不代表任何官方课标
词表覆盖率；话题标签为规则 + 人工整理，不是完整语义分类器。
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from cijie.curriculum_topics import TOPIC_DEFS, TOPIC_ORDER
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    topic_rows = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
    topics_by_word: dict[str, set[str]] = defaultdict(set)
    for r in topic_rows:
        topics_by_word[r["word"].strip().lower()].add(r["topic"].strip())

    all_words = {r["word"].strip().lower() for r in rows}
    tagged_all = sum(1 for w in all_words if topics_by_word.get(w))
    overall = {
        "n_words": len(all_words),
        "tagged_words": tagged_all,
        "coverage": round(tagged_all / len(all_words), 4) if all_words else 0.0,
        "topics_n": len(TOPIC_DEFS),
        "topic_counts": {
            k: sum(1 for w in all_words if k in topics_by_word.get(w, set()))
            for k, *_ in TOPIC_DEFS
        },
    }

    presets = {}
    for key, cfg in SCHOOL_PRESETS.items():
        selected = select_school_preset(rows, key)
        words = {str(r["word"]).strip().lower() for r in selected}
        tagged = [w for w in words if topics_by_word.get(w)]
        counts = {
            k: sum(1 for w in words if k in topics_by_word.get(w, set()))
            for k, *_ in TOPIC_DEFS
        }
        band_counts = Counter(str(r.get("grade_band", "")) for r in selected)
        cji = [float(r["cji"]) for r in selected if str(r.get("cji", "")).strip()]
        presets[key] = {
            "label": cfg["label"],
            "target": cfg["target"],
            "selected": len(selected),
            "tagged": len(tagged),
            "topic_coverage": round(len(tagged) / len(words), 4) if words else 0.0,
            "band_counts": dict(sorted(band_counts.items())),
            "cji_mean": round(sum(cji) / len(cji), 2) if cji else None,
            "topic_counts": counts,
        }

    report = {
        "version": "1.46.0",
        "review_type": "internal_coverage_matrix_not_official_curriculum",
        "overall": overall,
        "presets": presets,
        "note": (
            "内部覆盖矩阵：11 档学段预设为本项目原创可配置产品档，课标数字仅作量级参考；"
            "话题只覆盖有主题线索的词，功能词与通用学术词可不带话题；"
            "覆盖率不代表官方课标词表覆盖率。"
        ),
    }
    out = ROOT / "reports" / "v1.18" / "curriculum_matrix_v146.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 学段 × 话题覆盖矩阵（v1.46）",
        "",
        "本文件由 `scripts/export_curriculum_matrix_v146.py` 生成，统计本项目主词库与原创话题索引的内部交叉覆盖。",
        "",
        "> 说明：11 档学段预设为本项目原创可配置产品档；课标数字只作量级参考；话题覆盖不等于官方课标词表覆盖率。",
        "",
        "## 总览",
        "",
        f"- 词库词条：{overall['n_words']}",
        f"- 有话题标签：{overall['tagged_words']}（{overall['coverage']*100:.2f}%）",
        f"- 话题数：{overall['topics_n']}",
        "",
        "## 各学段预设",
        "",
        "| 预设 | 目标 | 选中 | 有话题 | 话题覆盖 | CJI 均值 | G1–G5 分布 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for key, p in presets.items():
        bands = " / ".join(f"{b}:{p['band_counts'].get(b, 0)}" for b in ("G1", "G2", "G3", "G4", "G5"))
        lines.append(
            f"| {key} | {p['target']} | {p['selected']} | {p['tagged']} | "
            f"{p['topic_coverage']*100:.1f}% | {p['cji_mean']} | {bands} |"
        )
    lines += [
        "",
        "## 17 个原创话题覆盖（全库）",
        "",
        "| 话题 | 中文 | 词数 |",
        "|---|---|---:|",
    ]
    for k, zh, _en, _themes in TOPIC_DEFS:
        lines.append(f"| {k} | {zh} | {overall['topic_counts'].get(k, 0)} |")
    lines += [
        "",
        "## 诚实边界",
        "",
        "- 话题索引当前只覆盖有主题线索的词；功能词、通用动词/形容词和高阶学术词常无话题标签。",
        "- 学段预设按量级和课程优先分选取，不复制任何官方词表，也不宣称逐词对应课标。",
        "- 该矩阵用于发现内容缺口与资料编排，不用于对外宣称“课标覆盖率”。",
        "",
    ]
    md = ROOT / "docs" / "CURRICULUM_MATRIX_v1.46.md"
    md.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"ok": True, "presets": len(presets), "overall_coverage": overall["coverage"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())