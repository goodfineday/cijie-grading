"""v1.77 三层教学目标优先缺口队列。

- depth 目标（noun/verb/adj）：按期望深度缺口、词频、学段权重排序，输出义项/短语缺口；
- usage 目标（副词/介词/连词等功能词）：单列用法缺口，不再错误要求义项/短语；
- recognition 目标不进入内容缺口队列。
只使用预设成员、学段带、词频与既有内容计数，不使用 holdout 探针选词。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402
from cijie.lexical_overrides import effective_row  # noqa: E402
from cijie.teaching_tiers_v177 import GRADE_BANDS, classify_teaching_tier, depth_adequacy, priority_score  # noqa: E402

DEPTH_COLS = ["scope", "rank", "word", "grade_band", "zipf", "pos", "sense_n", "phrase_n", "usage_n",
              "expected_senses", "expected_phrases", "sense_adequacy", "phrase_adequacy", "depth_adequacy",
              "depth_gap_points", "missing_layers", "priority_score", "content_flag"]
USAGE_COLS = ["scope", "rank", "word", "grade_band", "zipf", "pos", "usage_n", "missing_layers", "priority_score", "content_flag"]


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
    phrases = {w: len({str(p.get("phrase", "")).lower() for p in ps}) for w, ps in _phrase_index().items()}

    def queue(words, scope, exclude_sensitive=False):
        depth, usage_q = [], []
        excluded = {"recognition": 0, "sensitive_deprioritized": 0}
        for w in words:
            base = lex.get(w)
            if not base:
                continue
            r = dict(effective_row(base), word=w)
            tier = classify_teaching_tier(r)["tier"]
            if tier == "recognition":
                excluded["recognition"] += 1
                continue
            flag = r.get("content_flag", "none") or "none"
            sensitive = flag in ("medium", "high")
            if exclude_sensitive and sensitive:
                excluded["sensitive_deprioritized"] += 1
                continue
            try:
                zipf = float(r.get("zipf", 0) or 0)
            except Exception:
                zipf = 0.0
            u, s, p = usage.get(w, 0), senses.get(w, 0), phrases.get(w, 0)
            if tier == "depth":
                ad = depth_adequacy(r, s, p)
                missing = []
                if w not in core:
                    missing.append("core")
                if u == 0:
                    missing.append("usage")
                if s < ad["expected_senses"]:
                    missing.append("sense")
                if p < ad["expected_phrases"]:
                    missing.append("phrase")
                if not missing:
                    continue
                ps = priority_score(r, s, p, u)
                depth.append({
                    "scope": scope, "word": w, "grade_band": r.get("grade_band", ""), "zipf": round(zipf, 4),
                    "pos": r.get("pos", ""), "sense_n": s, "phrase_n": p, "usage_n": u,
                    "expected_senses": ad["expected_senses"], "expected_phrases": ad["expected_phrases"],
                    "sense_adequacy": ad["sense_adequacy"], "phrase_adequacy": ad["phrase_adequacy"],
                    "depth_adequacy": ad["depth_adequacy"], "depth_gap_points": ad["depth_gap_points"],
                    "missing_layers": ";".join(missing), "priority_score": ps["score"],
                    "content_flag": flag, "_sort": (-ps["score"], -zipf, w),
                })
            else:  # usage tier
                if u > 0:
                    continue
                usage_q.append({
                    "scope": scope, "word": w, "grade_band": r.get("grade_band", ""), "zipf": round(zipf, 4),
                    "pos": r.get("pos", ""), "usage_n": 0, "missing_layers": "usage",
                    "priority_score": round((0.5 + max(0.0, min(1.0, (zipf - 2.0) / 5.0))) * (1.15 if r.get("grade_band") in ("G4", "G5", "G6") else 1.0), 4),
                    "content_flag": flag, "_sort": (-zipf, w),
                })
        depth.sort(key=lambda x: x["_sort"])
        usage_q.sort(key=lambda x: x["_sort"])
        for i, x in enumerate(depth, 1):
            x["rank"] = i; x.pop("_sort", None)
        for i, x in enumerate(usage_q, 1):
            x["rank"] = i; x.pop("_sort", None)
        return depth, usage_q, excluded

    all_depth, all_usage, summary = [], [], {"presets": {}, "grade_bands": {}, "excluded": {}}
    for name, cfg in SCHOOL_PRESETS.items():
        ws = [w.lower() for w in preset_word_list(name)]
        d, u, ex = queue(ws, f"preset:{name}")
        summary["presets"][name] = {"depth_gap_words": len(d), "usage_gap_words": len(u), "excluded": ex,
                                    "top20_depth": [x["word"] for x in d[:20]], "top20_usage": [x["word"] for x in u[:20]]}
        summary["excluded"][name] = ex
        all_depth.extend(d); all_usage.extend(u)
    for g in GRADE_BANDS:
        ws = [w for w, r in lex.items() if r.get("grade_band") == g]
        d, u, ex = queue(ws, f"band:{g}", exclude_sensitive=g in ("G4", "G5", "G6", "G7"))
        summary["grade_bands"][g] = {"depth_gap_words": len(d), "usage_gap_words": len(u), "excluded": ex,
                                     "top20_depth": [x["word"] for x in d[:20]], "top20_usage": [x["word"] for x in u[:20]]}
        summary["excluded"][f"band:{g}"] = ex
        all_depth.extend(d); all_usage.extend(u)
    rep = ROOT / "reports" / "v1.18"
    with (rep / "priority_depth_gap_queue_v177.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=DEPTH_COLS, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(all_depth)
    with (rep / "priority_usage_gap_queue_v177.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=USAGE_COLS, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(all_usage)
    out = {"version": "1.77.0", "kind": "three_tier_priority_gap_queue_ai_assisted", "synthetic": True, "human_review": False,
           "depth_queue_rows": len(all_depth), "usage_queue_rows": len(all_usage),
           "note": "优先队列为内部教学工程排序（期望深度缺口 × 学段权重 × 词频），不是官方课标或考试范围；不使用 holdout 探针。",
           **summary}
    (rep / "priority_gap_queues_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 三层教学目标优先缺口队列 v1.77.0", "",
          "> depth 队列只含 noun/verb/adj 实词，按期望义项/短语缺口与词频排序；usage 队列只含功能/话语词，只补用法。G4–G7 学段带对 medium/high 敏感标记词做降权排除（不计入该带队列）。",
          f"> 总计 depth 队列 {len(all_depth):,} 行 / usage 队列 {len(all_usage):,} 行；仅作候选优先级，不直接自动扩写。", "",
          "## 11 档预设概览", "", "| 预设 | depth 缺口词 | usage 缺口词 | recognition 排除 | 敏感排除 | depth Top 10 |", "|---|---:|---:|---:|---:|---|"]
    for name, s in summary["presets"].items():
        md.append(f"| {name} | {s['depth_gap_words']} | {s['usage_gap_words']} | {s['excluded']['recognition']} | {s['excluded']['sensitive_deprioritized']} | {', '.join(s['top20_depth'][:10])} |")
    md += ["", "## G1–G7 原始学段带", "", "| 学段 | depth 缺口词 | usage 缺口词 | recognition 排除 | 敏感排除 | depth Top 10 |", "|---|---:|---:|---:|---:|---|"]
    for g, s in summary["grade_bands"].items():
        md.append(f"| {g} | {s['depth_gap_words']} | {s['usage_gap_words']} | {s['excluded']['recognition']} | {s['excluded']['sensitive_deprioritized']} | {', '.join(s['top20_depth'][:10])} |")
    (ROOT / "docs" / "PRIORITY_GAP_QUEUE_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"depth_rows": len(all_depth), "usage_rows": len(all_usage), "junior_core": summary["presets"]["junior_core"]["depth_gap_words"], "G4": summary["grade_bands"]["G4"]["depth_gap_words"], "G5": summary["grade_bands"]["G5"]["depth_gap_words"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())