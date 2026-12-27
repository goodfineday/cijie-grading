"""v1.73 junior_core 学段内容缺口优先队列。

只使用预设成员、词频与内容层计数，不使用 holdout 探针选词，保持独立评估集的隔离性。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    preset = "junior_core"
    words = [w.lower() for w in preset_word_list(preset)]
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

    quant = []
    for w in words:
        r = lex.get(w, {})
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
        # 优先级：缺失层数 > 高频 > G4/G5 学段词 > 主题索引存在 > 字母序
        g = r.get("grade_band", "")
        quant.append({
            "word": w,
            "grade_band": g,
            "zipf": round(zipf, 4),
            "cji": r.get("cji", ""),
            "gai": r.get("gai", ""),
            "content_flag": r.get("content_flag", "none"),
            "missing_layers": ";".join(missing),
            "missing_count": len(missing),
            "usage_n": u, "sense_n": s, "phrase_n": p,
            "topic_n": len(topics.get(w, [])),
            "topics": ";".join(topics.get(w, [])),
            "_priority": (len(missing), zipf, 1 if g in ("G4", "G5") else 0, 1 if topics.get(w) else 0, w),
        })
    quant.sort(key=lambda x: (-x["_priority"][0], -x["_priority"][1], -x["_priority"][2], -x["_priority"][3], x["_priority"][4]))
    for i, x in enumerate(quant, 1):
        x["rank"] = i
        x.pop("_priority", None)

    cols = ["rank", "word", "grade_band", "zipf", "cji", "gai", "content_flag", "missing_layers", "missing_count", "usage_n", "sense_n", "phrase_n", "topic_n", "topics"]
    tsv = ROOT / "reports" / "v1.18" / "junior_gap_queue_v173.tsv"
    with tsv.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader(); w.writerows(quant)
    summary = {
        "version": "1.73.0",
        "preset": preset,
        "selection_basis": "preset membership + zipf + content counts; holdout probes not used",
        "preset_words": len(words),
        "gap_words": len(quant),
        "complete_words": len(words) - len(quant),
        "complete_coverage_pct": round((len(words) - len(quant)) / len(words) * 100, 2),
        "missing_usage_words": sum(1 for x in quant if "usage" in x["missing_layers"]),
        "missing_sense_words": sum(1 for x in quant if "sense" in x["missing_layers"]),
        "missing_phrase_words": sum(1 for x in quant if "phrase" in x["missing_layers"]),
        "top_priority": [{"rank": x["rank"], "word": x["word"], "zipf": x["zipf"], "missing_layers": x["missing_layers"]} for x in quant[:40]],
        "tsv": "reports/v1.18/junior_gap_queue_v173.tsv",
        "note": "队列用于下一轮内容建设与教师复核排序，不是官方教材词表或考试范围；内容层 synthetic=true / human_review=false。",
    }
    (ROOT / "reports" / "v1.18" / "junior_gap_queue_v173.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print({k: summary[k] for k in ("preset_words", "gap_words", "complete_words", "complete_coverage_pct", "missing_usage_words", "missing_sense_words", "missing_phrase_words")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

