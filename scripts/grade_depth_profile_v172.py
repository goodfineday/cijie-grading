"""v1.72 学段深度画像：统计 11 档预设的用法/义项/短语/话题/核心内容覆盖。"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    core = {r["word"].strip().lower() for r in rows(ROOT / "data" / "cijie_core_content.tsv")}
    usage, senses = {}, {}
    for r in rows(ROOT / "data" / "cijie_usage_notes.tsv"):
        usage[r["word"].strip().lower()] = usage.get(r["word"].strip().lower(), 0) + 1
    for r in rows(ROOT / "data" / "cijie_senses_phrases.tsv"):
        w = r["text"].strip().lower()
        if r["type"] == "sense":
            senses[w] = senses.get(w, 0) + 1
    phrase_index = _phrase_index()
    topics = {}
    for r in rows(ROOT / "data" / "cijie_word_topics.tsv"):
        topics[r["word"].strip().lower()] = topics.get(r["word"].strip().lower(), 0) + 1

    out = {"version": "1.72.0", "presets": []}
    for name, cfg in SCHOOL_PRESETS.items():
        words = [w.lower() for w in preset_word_list(name)]
        rs = [lex[w] for w in words if w in lex]
        n = len(rs)
        def pct(v): return round(v / n * 100, 2) if n else 0.0
        def mean(col):
            vals = []
            for r in rs:
                try: vals.append(float(r.get(col, "")))
                except Exception: pass
            return round(sum(vals) / len(vals), 3) if vals else None
        grades = {}
        for r in rs:
            g = r.get("grade_band", "")
            grades[g] = grades.get(g, 0) + 1
        entry = {
            "preset": name,
            "label": cfg.get("label", name),
            "target": cfg.get("target"),
            "max_band": cfg.get("max_band"),
            "n_words": n,
            "avg_cji": mean("cji"),
            "avg_gai": mean("gai"),
            "grade_distribution": dict(sorted(grades.items())),
            "core_words": sum(1 for w in words if w in core),
            "core_coverage_pct": pct(sum(1 for w in words if w in core)),
            "usage_words": sum(1 for w in words if usage.get(w, 0) > 0),
            "usage_coverage_pct": pct(sum(1 for w in words if usage.get(w, 0) > 0)),
            "usage_entries": sum(usage.get(w, 0) for w in words),
            "sense_words": sum(1 for w in words if senses.get(w, 0) > 0),
            "sense_coverage_pct": pct(sum(1 for w in words if senses.get(w, 0) > 0)),
            "sense_entries": sum(senses.get(w, 0) for w in words),
            "phrase_words": sum(1 for w in words if phrase_index.get(w)),
            "phrase_coverage_pct": pct(sum(1 for w in words if phrase_index.get(w))),
            "phrase_entries": len({str(p.get("phrase", "")).lower() for w in words for p in phrase_index.get(w, [])}),
            "topic_words": sum(1 for w in words if topics.get(w, 0) > 0),
            "topic_coverage_pct": pct(sum(1 for w in words if topics.get(w, 0) > 0)),
        }
        out["presets"].append(entry)

    rep = ROOT / "reports" / "v1.18" / "grade_depth_profile_v172.json"
    rep.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# 学段深度画像 v1.72.0",
        "",
        "> 说明：覆盖率为 11 档原创预设词表内“至少含一条该层内容”的词占比；11 档预设不是官方课标或教材词表。",
        "> 内容层均为 AI 辅助原创（synthetic=true / human_review=false），本报告用于定位下一轮内容建设优先级。",
        "",
        "| 预设 | 词数 | 平均 CJI | 核心覆盖 | 用法词占比 | 义项词占比 | 短语词占比 | 话题词占比 | 用法条数 | 义项条数 | 短语条数 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for e in out["presets"]:
        md.append(
            f"| `{e['preset']}` {e['label']} | {e['n_words']} | {e['avg_cji']} | {e['core_coverage_pct']}% | "
            f"{e['usage_coverage_pct']:.2f}% | {e['sense_coverage_pct']:.2f}% | {e['phrase_coverage_pct']:.2f}% | "
            f"{e['topic_coverage_pct']:.2f}% | {e['usage_entries']} | {e['sense_entries']} | {e['phrase_entries']} |"
        )
    md += ["", "## 学段 CJI 分布", ""]
    md.append("| 预设 | G1 | G2 | G3 | G4 | G5 | G6 | G7 |")
    md.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for e in out["presets"]:
        d = e["grade_distribution"]
        md.append("| `" + e["preset"] + "` | " + " | ".join(str(d.get(f"G{i}", 0)) for i in range(1, 8)) + " |")
    md += ["", "## 结论与下一轮优先级", ""]
    by = {e["preset"]: e for e in out["presets"]}
    for k in ("primary_core", "junior_core", "senior_core", "cet6_core"):
        if k in by:
            e = by[k]
            md.append(f"- `{k}`：用法覆盖 {e['usage_coverage_pct']:.2f}%、义项 {e['sense_coverage_pct']:.2f}%、短语 {e['phrase_coverage_pct']:.2f}%；缺口与优先级见 `reports/v1.18/junior_gap_queue_v172.tsv`（以 `junior_core` 为例，方法可复用于其他预设）。")
    md += ["", "> 本画像只统计结构覆盖与条目数，不代表真实课堂效果；真实效度需按 `docs/PILOT_PROTOCOL_v1.72.md` 独立采集。", ""]
    (ROOT / "docs" / "GRADE_DEPTH_PROFILE_v1.72.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({e["preset"]: {"n": e["n_words"], "usage": e["usage_coverage_pct"], "sense": e["sense_coverage_pct"], "phrase": e["phrase_coverage_pct"]} for e in out["presets"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

