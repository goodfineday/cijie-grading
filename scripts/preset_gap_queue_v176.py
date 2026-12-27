"""v1.76 跨预设多学段内容缺口队列：为 11 档原创预设分别输出教学有效目标的缺失层与优先级。

v1.76 起排除功能词/数词/感叹词/屈折/专名/缩写，不再把 he/was/two 等列为缺义项/缺短语。

只使用预设成员、词频与内容层计数；不使用 holdout 探针选词。
说明：11 档预设为项目原创量级锚点，不是官方课标或考试范围。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402
from cijie.teaching_targets import teaching_eligibility  # noqa: E402


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    core = {r["word"].strip().lower() for r in rows(ROOT / "data" / "cijie_core_content.tsv")}
    usage, senses = {}, {}
    for r in rows(ROOT / "data" / "cijie_usage_notes.tsv"):
        w = r["word"].strip().lower(); usage[w] = usage.get(w, 0) + 1
    for r in rows(ROOT / "data" / "cijie_senses_phrases.tsv"):
        if r["type"] == "sense":
            w = r["text"].strip().lower(); senses[w] = senses.get(w, 0) + 1
    phrases = _phrase_index()
    topics = {}
    for r in rows(ROOT / "data" / "cijie_word_topics.tsv"):
        topics.setdefault(r["word"].strip().lower(), []).append(r["topic"])

    cols = ["preset", "rank", "word", "grade_band", "zipf", "cji", "gai", "missing_layers", "missing_count",
            "usage_n", "sense_n", "phrase_n", "topic_n"]
    all_rows = []
    presets_out = []
    summary_out = {"version": "1.76.0", "selection_basis": "preset membership + zipf + content counts; teaching targets only; holdout probes not used",
                   "note": "队列用于内容建设与教师复核排序；不是官方课标/考试范围；内容层 synthetic=true / human_review=false。",
                   "presets": {}}
    for preset in SCHOOL_PRESETS:
        words = [w.lower() for w in preset_word_list(preset)]
        quant = []
        excluded_n = 0
        for w in words:
            r = lex.get(w, {})
            if not r:
                continue
            if not teaching_eligibility(r)["eligible"]:
                excluded_n += 1
                continue
            try: zipf = float(r.get("zipf", "0") or 0)
            except Exception: zipf = 0.0
            u, s, p = usage.get(w, 0), senses.get(w, 0), len(phrases.get(w, []))
            missing = []
            if w not in core: missing.append("core")
            if u == 0: missing.append("usage")
            if s == 0: missing.append("sense")
            if p == 0: missing.append("phrase")
            if not missing:
                continue
            g = r.get("grade_band", "")
            quant.append({"preset": preset, "word": w, "grade_band": g, "zipf": round(zipf, 4),
                          "cji": r.get("cji", ""), "gai": r.get("gai", ""),
                          "missing_layers": ";".join(missing), "missing_count": len(missing),
                          "usage_n": u, "sense_n": s, "phrase_n": p, "topic_n": len(topics.get(w, []))})
        quant.sort(key=lambda x: (-x["missing_count"], -x["zipf"], x["word"]))
        for i, x in enumerate(quant, 1):
            x["rank"] = i
            all_rows.append(x)
        n = len(words) - excluded_n
        by_layer = {k: sum(1 for x in quant if k in x["missing_layers"].split(";")) for k in ("core", "usage", "sense", "phrase")}
        summary_out["presets"][preset] = {
            "label": SCHOOL_PRESETS[preset].get("label", preset), "preset_words": len(words), "teaching_targets": n, "excluded_non_teaching": excluded_n,
            "gap_words": len(quant), "complete_words": n - len(quant),
            "complete_coverage_pct": round((n - len(quant)) / n * 100, 2) if n else 0.0,
            "missing_core_words": by_layer["core"], "missing_usage_words": by_layer["usage"],
            "missing_sense_words": by_layer["sense"], "missing_phrase_words": by_layer["phrase"],
            "top_priority": [{"rank": x["rank"], "word": x["word"], "zipf": x["zipf"], "missing_layers": x["missing_layers"]} for x in quant[:40]],
        }
        presets_out.append(quant)

    rep = ROOT / "reports" / "v1.18"
    with (rep / "preset_gap_queues_v176.tsv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t"); w.writeheader(); w.writerows(all_rows)
    (rep / "preset_gap_queues_v176.json").write_text(json.dumps(summary_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = ["# 跨预设学段内容缺口队列 v1.76.0", "",
          "> 11 档预设是项目原创量级锚点，不是官方课标或考试范围；holdout 探针不参与选词。",
          "> 内容层均为 AI 辅助原创（synthetic=true / human_review=false），本队列只用于下一轮建设与真人复核排序。", "",
          "| 预设 | 词数 | 教学实词 | 缺口词 | 三层完整 | 完整率 | 缺核心 | 缺用法 | 缺义项 | 缺短语 |",
          "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for k, v in summary_out["presets"].items():
        md.append(f"| `{k}` | {v['preset_words']} | {v['teaching_targets']} | {v['gap_words']} | {v['complete_words']} | {v['complete_coverage_pct']}% | {v['missing_core_words']} | {v['missing_usage_words']} | {v['missing_sense_words']} | {v['missing_phrase_words']} |")
    md += ["", "## 下一轮建议优先词（按缺失层数→词频排序，前 15 个）", ""]
    for k in ("junior_core", "senior_basic", "senior_core", "cet6_core"):
        v = summary_out["presets"][k]
        words = "、".join(x["word"] for x in v["top_priority"][:15])
        md.append(f"- `{k}`：{words}")
    md += ["", "> 完整逐词队列见 `reports/v1.18/preset_gap_queues_v176.tsv`；单列初中队列见 `reports/v1.18/junior_gap_queue_v176.tsv`。", ""]
    (ROOT / "docs" / "GRADE_GAP_QUEUES_v1.76.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({k: (v["gap_words"], v["missing_sense_words"], v["missing_phrase_words"]) for k, v in summary_out["presets"].items()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
