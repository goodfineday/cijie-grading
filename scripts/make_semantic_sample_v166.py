"""v1.66 语义质量金标准分层抽样：120 条（核心/用法/义项/短语/短文），固定种子可复现。

样本仅供 AI 模拟双评与共识讨论，不是真人双盲样本；reviewer_type 与 synthetic 字段必须如实标注。
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "sources" / "v1.66" / "semantic_sample.json"
OUT_TXT = ROOT / "out" / "v166" / "semantic_sample_preview.txt"
RNG = random.Random(20261226)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    core = rows(ROOT / "data" / "cijie_core_content.tsv")
    usage_rows = rows(ROOT / "data" / "cijie_usage_notes.tsv")
    sp = rows(ROOT / "data" / "cijie_senses_phrases.tsv")
    from sys import path as spath
    spath.insert(0, str(ROOT / "src"))
    from cijie.passages import TEXTS

    usage_priority = {"extended", "meadow", "earn", "overcome", "dig", "crucial", "foster", "allocate", "advocate", "adapt"}
    core_priority = {"ostler", "cistern", "excellently"}
    items: list[dict] = []

    def add(kind, sid, en, zh, grade="", extra=None):
        items.append({"item_id": f"sg166-{len(items)+1:03d}", "item_type": kind, "source_id": sid, "grade_band": grade, "text_en": en, "text_zh": zh, "meta": extra or ""})

    # 1) core 32: 3 修复 + 按学段均衡 29
    picked_core = [r for r in core if r["word"] in core_priority]
    rest_core = [r for r in core if r["word"] not in core_priority]
    by_band: dict[str, list[dict]] = {}
    for r in rest_core:
        by_band.setdefault(r["grade_band"], []).append(r)
    quotas = {"G1": 5, "G2": 4, "G3": 4, "G4": 4, "G5": 4, "G6": 4, "G7": 4}
    for g, q in quotas.items():
        pool = by_band.get(g, [])
        for r in RNG.sample(pool, min(q, len(pool))):
            picked_core.append(r)
    picked_core = picked_core[:32]
    for r in picked_core:
        add("core", r["word"], r["example_original"], r["example_zh"], r["grade_band"], r["meaning_zh"])

    # 2) usage 32: 新批次词优先 16 + 全量 16
    usage_pri = [r for r in usage_rows if r["word"] in usage_priority]
    rest_usage = [r for r in usage_rows if r["word"] not in usage_priority]
    usage_pick_n = 32 - len(usage_pri)
    picked_usage = usage_pri + RNG.sample(rest_usage, usage_pick_n)
    for r in picked_usage:
        add("usage", r["word"], r["example_original"], r["example_zh"], r["grade_band"], f"{r.get('collocation','')} | {r.get('collocation_zh','')} | {r.get('l1_pitfall_zh','')}")

    # 3) sense 16: 优先 v1.66 新增义项
    senses = [r for r in sp if r["type"] == "sense"]
    # v166 新增条目依据词集合匹配
    from cijie.senses_phrases_v166 import SENSE_V166_ENTRIES
    v166_sense_words = {e["word"] for e in SENSE_V166_ENTRIES}
    sense_pri = [r for r in senses if r["text"] in v166_sense_words]
    rest_sense = [r for r in senses if r["text"] not in v166_sense_words]
    picked_sense = RNG.sample(sense_pri, min(10, len(sense_pri))) + RNG.sample(rest_sense, max(0, 16 - min(10, len(sense_pri))))
    for r in picked_sense:
        add("sense", r["id"], r["example_original"], r["example_zh"], r["grade_band"], f"{r['text']} | {r['meaning_zh']}")

    # 4) phrase 16: 优先 v1.66 新增短语
    phrases = [r for r in sp if r["type"] == "phrase"]
    from cijie.senses_phrases_v166 import PHRASE_V166_ENTRIES
    v166_phr = {e["phrase"].lower() for e in PHRASE_V166_ENTRIES}
    phrase_pri = [r for r in phrases if r["text"].strip().lower() in v166_phr]
    rest_phrase = [r for r in phrases if r["text"].strip().lower() not in v166_phr]
    picked_phrase = RNG.sample(phrase_pri, min(10, len(phrase_pri))) + RNG.sample(rest_phrase, max(0, 16 - min(10, len(phrase_pri))))
    for r in picked_phrase:
        add("phrase", r["id"], r["example_original"], r["example_zh"], r["grade_band"], f"{r['text']} | {r['meaning_zh']}")

    # 5) passage 12: v1.66 新 14 篇中 6 篇 + 既有 49 篇中 6 篇；文本取首段若干句，译文取开头对应片段
    from cijie.passages_v166 import EXTRA_TEXTS_V166
    new_ids = {p["id"] for p in EXTRA_TEXTS_V166}
    new_p = [p for p in TEXTS if p["id"] in new_ids]
    old_p = [p for p in TEXTS if p["id"] not in new_ids]
    picked_p = RNG.sample(new_p, 6) + RNG.sample(old_p, 6)
    for p in picked_p:
        add("passage", p["id"], p["title"] + " | " + p["text"], p["zh"], p["grade_band"], p.get("theme", ""))

    assert len(items) == 108, len(items)
    # 6) 补 12 条：core 6 + usage 6，达到 120
    used_core = {i["source_id"] for i in items if i["item_type"] == "core"}
    used_usage = {i["source_id"] for i in items if i["item_type"] == "usage"}
    for r in RNG.sample([r for r in rest_core if r["word"] not in used_core], 6):
        add("core", r["word"], r["example_original"], r["example_zh"], r["grade_band"], r["meaning_zh"])
    for r in RNG.sample([r for r in rest_usage if r["word"] not in used_usage], 6):
        add("usage", r["word"], r["example_original"], r["example_zh"], r["grade_band"], f"{r.get('collocation','')} | {r.get('collocation_zh','')} | {r.get('l1_pitfall_zh','')}")
    assert len(items) == 120, len(items)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = []
    for it in items:
        lines.append(f"{it['item_id']} [{it['item_type']}/{it['grade_band']}] {it['source_id']} || {it['text_en'][:230]} || {it['text_zh'][:180]} || {it['meta'][:80]}")
    OUT_TXT.parent.mkdir(parents=True, exist_ok=True)
    OUT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    from collections import Counter
    print(json.dumps({"sample": len(items), "by_type": Counter(i["item_type"] for i in items)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())