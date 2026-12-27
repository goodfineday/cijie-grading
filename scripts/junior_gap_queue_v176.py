"""v1.76 教学有效目标口径的内容缺口优先队列。

v1.75 的队列把 a/he/was/his 等功能词与屈折形式也列为“缺义项/缺短语”，
导致排在最前的全是功能词。v1.76 起：
- 只对 teaching target（排除功能词/屈折/专名/缩写）计算义项/短语/用法缺口；
- 保留 junior_core 预设队列（主输出）；
- 另输出真实初/高中学段带 G4/G5 队列（跨预设，按主词库 grade_band）。
只使用预设成员、学段带、词频与内容层计数，不使用 holdout 探针选词。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402
from cijie.teaching_targets import teaching_eligibility  # noqa: E402

COLS = ["rank", "word", "grade_band", "zipf", "cji", "gai", "content_flag", "missing_layers", "missing_count", "usage_n", "sense_n", "phrase_n", "topic_n", "topics"]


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

    def gap_rows(words, exclude_sensitive=False):
        quant, excluded, sensitive = [], [], []
        for w in words:
            r = lex.get(w, {})
            if not r:
                continue
            elig = teaching_eligibility(r)
            if not elig["eligible"]:
                excluded.append({"word": w, "grade_band": r.get("grade_band", ""), "reason": elig["reason"]})
                continue
            if exclude_sensitive and r.get("content_flag", "none") in ("medium", "high"):
                # 学段内容建设优先队列不把敏感/高风险词排在前面；仍保留在主词库与全局审计中。
                sensitive.append({"word": w, "grade_band": r.get("grade_band", ""), "content_flag": r.get("content_flag", "none")})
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
            quant.append({
                "word": w, "grade_band": g, "zipf": round(zipf, 4), "cji": r.get("cji", ""), "gai": r.get("gai", ""),
                "content_flag": r.get("content_flag", "none"), "missing_layers": ";".join(missing), "missing_count": len(missing),
                "usage_n": u, "sense_n": s, "phrase_n": p, "topic_n": len(topics.get(w, [])), "topics": ";".join(topics.get(w, [])),
                "_priority": (len(missing), zipf, 1 if g in ("G4", "G5") else 0, 1 if topics.get(w) else 0, w),
            })
        quant.sort(key=lambda x: (-x["_priority"][0], -x["_priority"][1], -x["_priority"][2], -x["_priority"][3], x["_priority"][4]))
        for i, x in enumerate(quant, 1):
            x["rank"] = i
            x.pop("_priority", None)
        return quant, excluded, sensitive

    def summarize(words, quant, excluded, sensitive_n=0):
        missing_u = sum(1 for x in quant if "usage" in x["missing_layers"])
        missing_s = sum(1 for x in quant if "sense" in x["missing_layers"])
        missing_p = sum(1 for x in quant if "phrase" in x["missing_layers"])
        eligible_n = len(words) - len(excluded)
        n = eligible_n - sensitive_n
        complete = n - len(quant)
        return {
            "words": len(words), "eligible_targets": eligible_n, "teaching_targets": n, "excluded_non_teaching": len(excluded),
            "sensitive_excluded": sensitive_n,
            "gap_words": len(quant), "complete_words": complete, "complete_coverage_pct": round(complete / n * 100, 2) if n else 0.0,
            "missing_usage_words": missing_u, "missing_sense_words": missing_s, "missing_phrase_words": missing_p,
        }

    def write_tsv(path, quant):
        with path.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS, delimiter="\t")
            w.writeheader(); w.writerows(quant)

    preset = "junior_core"
    words = [w.lower() for w in preset_word_list(preset)]
    quant, excluded, _ = gap_rows(words)
    s = summarize(words, quant, excluded)
    write_tsv(ROOT / "reports" / "v1.18" / "junior_gap_queue_v176.tsv", quant)
    summary = {
        "version": "1.76.0", "preset": preset,
        "selection_basis": "preset membership + zipf + content counts; teaching targets only; holdout probes not used",
        "preset_words": len(words), **{k: v for k, v in s.items() if k != "words"},
        "top_priority": [{"rank": x["rank"], "word": x["word"], "zipf": x["zipf"], "grade_band": x["grade_band"], "missing_layers": x["missing_layers"]} for x in quant[:40]],
        "excluded_non_teaching_sample": excluded[:20],
        "excluded_reasons": {k: sum(1 for e in excluded if e["reason"] == k) for k in sorted({e["reason"] for e in excluded})},
        "tsv": "reports/v1.18/junior_gap_queue_v176.tsv",
        "note": "队列用于下一轮内容建设与教师复核排序，不是官方教材词表或考试范围；已排除功能词/屈折/专名/缩写；内容层 synthetic=true / human_review=false。",
    }
    all_band_quant, bands = [], {}
    for g in ("G4", "G5"):
        bws = [w for w, r in lex.items() if r.get("grade_band") == g]
        q, ex, sens = gap_rows(bws, exclude_sensitive=True)
        bs = summarize(bws, q, ex, len(sens))
        bs["sensitive_excluded_sample"] = [x["word"] for x in sens[:15]]
        bands[g] = {**bs, "top_priority": [{"rank": x["rank"], "word": x["word"], "zipf": x["zipf"], "missing_layers": x["missing_layers"]} for x in q[:30]]}
        all_band_quant.extend({"band_queue": g, **x} for x in q)
    summary["grade_band_queues"] = bands
    with (ROOT / "reports" / "v1.18" / "grade_band_gap_queue_v176.tsv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["band_queue"] + COLS, delimiter="\t")
        w.writeheader(); w.writerows(all_band_quant)
    summary["grade_band_tsv"] = "reports/v1.18/grade_band_gap_queue_v176.tsv"
    (ROOT / "reports" / "v1.18" / "junior_gap_queue_v176.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"junior_core": s, "G4": {k: bands["G4"][k] for k in ("teaching_targets", "gap_words", "complete_coverage_pct", "missing_sense_words", "missing_phrase_words", "missing_usage_words")}, "G5": {k: bands["G5"][k] for k in ("teaching_targets", "gap_words", "complete_coverage_pct", "missing_sense_words", "missing_phrase_words", "missing_usage_words")}}, ensure_ascii=False))
    print("band_excluded", {g: {"sensitive": bands[g]["sensitive_excluded"], "targets": bands[g]["teaching_targets"]} for g in bands})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())