"""v1.76 学段深度画像 A：11 档预设 + G1–G7 原始学段带 + 教学有效目标口径。

v1.75 用“词是否至少有一条义项/短语”衡量深度，且把功能词/屈折词也纳入分母，
容易掩盖真实教学深度。v1.76 增加：
- teaching_targets：排除功能词（prep/pron/det/conj/aux/modal/art）与屈折/专名/缩写；
- 多义/多短语加权：至少 2 条义项、至少 2 条短语、平均每教学实词义项/短语数；
- G1–G7 原始学段带画像：反映主词库真实学段分布，而非只看 11 档预设。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402
from cijie.teaching_targets import GRADE_BANDS, GRADE_BAND_LABELS, teaching_eligibility  # noqa: E402


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def pct(v: int, n: int) -> float:
    return round(v / n * 100, 2) if n else 0.0


def mean(vals) -> float:
    return round(sum(vals) / len(vals), 3) if vals else 0.0


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    core = {r["word"].strip().lower() for r in rows(ROOT / "data" / "cijie_core_content.tsv")}
    usage, senses = {}, {}
    for r in rows(ROOT / "data" / "cijie_usage_notes.tsv"):
        w = r["word"].strip().lower()
        usage[w] = usage.get(w, 0) + 1
    for r in rows(ROOT / "data" / "cijie_senses_phrases.tsv"):
        w = r["text"].strip().lower()
        if r["type"] == "sense":
            senses[w] = senses.get(w, 0) + 1
    phrase_index = _phrase_index()
    phrase_counts = {w: len({str(p.get("phrase", "")).lower() for p in ps}) for w, ps in phrase_index.items()}
    topics = {}
    for r in rows(ROOT / "data" / "cijie_word_topics.tsv"):
        topics[r["word"].strip().lower()] = topics.get(r["word"].strip().lower(), 0) + 1

    def metrics(rs):
        n = len(rs)
        ws = [r["word"].strip().lower() for r in rs]
        eligible = [r for r, w in zip(rs, ws) if teaching_eligibility(r)["eligible"]]
        tws = [r["word"].strip().lower() for r in eligible]
        nt = len(tws)

        def m_mean(col):
            vals = []
            for r in rs:
                try:
                    vals.append(float(r.get(col, "")))
                except Exception:
                    pass
            return round(sum(vals) / len(vals), 3) if vals else None

        def layer_counts(word_list):
            return (
                sum(1 for w in word_list if usage.get(w, 0) > 0),
                sum(1 for w in word_list if senses.get(w, 0) > 0),
                sum(1 for w in word_list if phrase_counts.get(w, 0) > 0),
            )

        aw, asn, ap = layer_counts(ws)
        tw, tsn, tp = layer_counts(tws)
        return {
            "n_words": n,
            "avg_cji": m_mean("cji"),
            "avg_gai": m_mean("gai"),
            "core_words": sum(1 for w in ws if w in core),
            "core_coverage_pct": pct(sum(1 for w in ws if w in core), n),
            "usage_words": aw, "usage_coverage_pct": pct(aw, n),
            "usage_entries": sum(usage.get(w, 0) for w in ws),
            "sense_words": asn, "sense_coverage_pct": pct(asn, n),
            "sense_entries": sum(senses.get(w, 0) for w in ws),
            "phrase_words": ap, "phrase_coverage_pct": pct(ap, n),
            "phrase_entries": sum(phrase_counts.get(w, 0) for w in ws),
            "multi_sense_words": sum(1 for w in ws if senses.get(w, 0) >= 2),
            "multi_phrase_words": sum(1 for w in ws if phrase_counts.get(w, 0) >= 2),
            "topic_words": sum(1 for w in ws if topics.get(w, 0) > 0),
            "topic_coverage_pct": pct(sum(1 for w in ws if topics.get(w, 0) > 0), n),
            "teaching_targets": nt,
            "teaching_target_pct": pct(nt, n),
            "teaching_usage_words": tw, "teaching_usage_coverage_pct": pct(tw, nt),
            "teaching_sense_words": tsn, "teaching_sense_coverage_pct": pct(tsn, nt),
            "teaching_phrase_words": tp, "teaching_phrase_coverage_pct": pct(tp, nt),
            "teaching_multi_sense_words": sum(1 for w in tws if senses.get(w, 0) >= 2),
            "teaching_multi_phrase_words": sum(1 for w in tws if phrase_counts.get(w, 0) >= 2),
            "avg_senses_per_teaching_word": mean([senses.get(w, 0) for w in tws]),
            "avg_phrases_per_teaching_word": mean([phrase_counts.get(w, 0) for w in tws]),
        }

    out = {
        "version": "1.76.0",
        "method": "11 presets + raw grade bands; all-word coverage plus teaching-target coverage excluding function words and inflected/proper_name/abbreviation entries",
        "note": "11 档预设与 G1–G7 学段带均为本项目原创内部口径，不是官方课标或教材词表；内容为 AI 辅助原创（synthetic=true / human_review=false）。",
        "presets": [],
        "grade_bands": [],
    }
    for name, cfg in SCHOOL_PRESETS.items():
        ws = [w.lower() for w in preset_word_list(name)]
        rs = [lex[w] for w in ws if w in lex]
        if not rs:
            continue
        entry = {"preset": name, "label": cfg.get("label", name), "target": cfg.get("target"), "max_band": cfg.get("max_band")}
        entry.update(metrics(rs))
        grades = {}
        for r in rs:
            g = r.get("grade_band", "")
            grades[g] = grades.get(g, 0) + 1
        entry["grade_distribution"] = dict(sorted(grades.items()))
        out["presets"].append(entry)

    for g in GRADE_BANDS:
        rs = [r for r in lex.values() if r.get("grade_band") == g]
        e = {"grade_band": g, "label": GRADE_BAND_LABELS[g]}
        e.update(metrics(rs))
        out["grade_bands"].append(e)

    rep = ROOT / "reports" / "v1.18" / "grade_depth_profile_v176.json"
    rep.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# 学段深度画像 v1.76.0",
        "",
        "> 口径：`all-word` 为词表内“至少含一条该层内容”的词占比；**教学有效目标（teaching target）**排除功能词（prep/pron/det/conj/aux/modal/art）与屈折/专名/缩写，避免用 he/was 等功能词拉低或虚增深度。",
        "> 11 档预设与 G1–G7 学段带均为本项目原创内部口径，不是官方课标或教材词表；内容层均为 AI 辅助原创（synthetic=true / human_review=false）。",
        "",
        "## 一、11 档学段预设",
        "",
        "| 预设 | 词数 | 教学实词 | 平均 CJI | 核心覆盖 | 教学用法 | 教学义项 | 教学短语 | 多义实词(≥2义项) | 多短语实词(≥2短语) | 平均义项/短语 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for e in out["presets"]:
        md.append(
            f"| `{e['preset']}` {e['label']} | {e['n_words']} | {e['teaching_targets']} | {e['avg_cji']} | {e['core_coverage_pct']:.2f}% | "
            f"{e['teaching_usage_coverage_pct']:.2f}% | {e['teaching_sense_coverage_pct']:.2f}% | {e['teaching_phrase_coverage_pct']:.2f}% | "
            f"{e['teaching_multi_sense_words']} ({pct(e['teaching_multi_sense_words'], e['teaching_targets']):.2f}%) | "
            f"{e['teaching_multi_phrase_words']} ({pct(e['teaching_multi_phrase_words'], e['teaching_targets']):.2f}%) | "
            f"{e['avg_senses_per_teaching_word']} / {e['avg_phrases_per_teaching_word']} |"
        )
    md += [
        "",
        "### 全词口径（对照，不作为教学深度主指标）",
        "",
        "| 预设 | 用法词占比 | 义项词占比 | 短语词占比 | 话题词占比 | 用法条数 | 义项条数 | 短语条数 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for e in out["presets"]:
        md.append(
            f"| `{e['preset']}` {e['label']} | {e['usage_coverage_pct']:.2f}% | {e['sense_coverage_pct']:.2f}% | {e['phrase_coverage_pct']:.2f}% | "
            f"{e['topic_coverage_pct']:.2f}% | {e['usage_entries']} | {e['sense_entries']} | {e['phrase_entries']} |"
        )
    md += ["", "## 二、G1–G7 原始学段带（主词库真实学段分布）", ""]
    md += [
        "| 学段带 | 含义 | 词数 | 教学实词 | 平均 CJI | 核心覆盖 | 教学用法 | 教学义项 | 教学短语 | 多义实词 | 多短语实词 | 平均义项/短语 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for e in out["grade_bands"]:
        md.append(
            f"| {e['grade_band']} | {e['label']} | {e['n_words']} | {e['teaching_targets']} | {e['avg_cji']} | {e['core_coverage_pct']:.2f}% | "
            f"{e['teaching_usage_coverage_pct']:.2f}% | {e['teaching_sense_coverage_pct']:.2f}% | {e['teaching_phrase_coverage_pct']:.2f}% | "
            f"{e['teaching_multi_sense_words']} | {e['teaching_multi_phrase_words']} | {e['avg_senses_per_teaching_word']} / {e['avg_phrases_per_teaching_word']} |"
        )
    md += ["", "## 三、学段 CJI 分布（11 档预设）", ""]
    md.append("| 预设 | G1 | G2 | G3 | G4 | G5 | G6 | G7 |")
    md.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for e in out["presets"]:
        d = e["grade_distribution"]
        md.append("| `" + e["preset"] + "` | " + " | ".join(str(d.get(f"G{i}", 0)) for i in range(1, 8)) + " |")
    md += ["", "## 四、关键结论与下一轮优先级", ""]
    by = {e["preset"]: e for e in out["presets"]}
    for k in ("primary_core", "junior_core", "senior_core", "cet6_core"):
        if k in by:
            e = by[k]
            md.append(
                f"- `{k}`（{e['label']}）：教学实词 {e['teaching_targets']}，教学用法 {e['teaching_usage_coverage_pct']:.2f}%、"
                f"教学义项 {e['teaching_sense_coverage_pct']:.2f}%、教学短语 {e['teaching_phrase_coverage_pct']:.2f}%；"
                f"多义实词 {e['teaching_multi_sense_words']}、多短语实词 {e['teaching_multi_phrase_words']}。"
            )
    gb = {e["grade_band"]: e for e in out["grade_bands"]}
    for g in ("G3", "G4", "G5", "G6"):
        if g in gb:
            e = gb[g]
            md.append(
                f"- 学段带 {g}（{e['label']}）：教学实词 {e['teaching_targets']}，教学用法 {e['teaching_usage_coverage_pct']:.2f}%、"
                f"教学义项 {e['teaching_sense_coverage_pct']:.2f}%、教学短语 {e['teaching_phrase_coverage_pct']:.2f}%；"
                f"这是“真实学段覆盖”而非仅看 11 档预设的关键读数。"
            )
    md += [
        "",
        "- 缺口优先级：见 `reports/v1.18/junior_gap_queue_v176.tsv` 与 `reports/v1.18/junior_gap_queue_v176.json`（已排除功能词/屈折词，并按 G4/G5 真实学段带给出队列）。",
        "- 边界：本画像只统计结构覆盖、条目数与多义/多短语加权，不代表真实课堂效果；真实效度需按 `docs/PILOT_PROTOCOL_v1.76.md` 与 `docs/MEASUREMENT_BLUEPRINT_v1.76.md` 独立采集。",
        "",
    ]
    (ROOT / "docs" / "GRADE_DEPTH_PROFILE_v1.76.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({
        "presets": {e["preset"]: {"n": e["n_words"], "t": e["teaching_targets"], "u": e["teaching_usage_coverage_pct"], "s": e["teaching_sense_coverage_pct"], "p": e["teaching_phrase_coverage_pct"]} for e in out["presets"]},
        "bands": {e["grade_band"]: {"n": e["n_words"], "t": e["teaching_targets"], "u": e["teaching_usage_coverage_pct"], "s": e["teaching_sense_coverage_pct"], "p": e["teaching_phrase_coverage_pct"]} for e in out["grade_bands"]},
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())