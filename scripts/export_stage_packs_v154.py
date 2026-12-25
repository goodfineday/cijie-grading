"""导出 v1.54 中国学段学习包（11 个原创累计预设）。

每个预设输出：
- ``<preset>.jsonl``：完整学习记录（音标、学段、释义、例句、义项、短语、用法提示、话题）；
- ``<preset>.tsv``：便于表格/小程序导入的扁平摘要；
- ``manifest.json``：预设配置、词数、核心覆盖、文件校验和。

预设为项目原创可配置累计档，不是官方课标词表；所有句子与释义均为项目原创内容，
用法层为 AI 辅助原创（synthetic=true / human_review=false）。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List

from cijie import __version__ as VERSION
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset
from cijie.senses_phrases import PHRASE_ENTRIES
from cijie.usage_notes import USAGE_COLUMNS

ROOT = Path(__file__).resolve().parent.parent

FLAT_FIELDS = [
    "rank",
    "word",
    "ipa",
    "pos",
    "grade_band",
    "zipf",
    "cji",
    "gai",
    "meaning_zh",
    "example_original",
    "example_zh",
    "senses_n",
    "phrases_n",
    "usage_notes_n",
    "topics",
]


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=ROOT / "dist_data" / f"cijie-{VERSION}" / "stage_packs")
    args = ap.parse_args()
    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core_rows = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    sp_rows = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    usage_rows = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    topic_rows = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")

    core = {r["word"].strip().lower(): r for r in core_rows}
    lex_words = {str(r.get("word", "")).strip().lower() for r in lex}
    senses: Dict[str, List[Dict[str, str]]] = {}
    for r in sp_rows:
        if r.get("type") != "sense":
            continue
        w = (r.get("text") or "").strip().lower()
        if not w:
            continue
        senses.setdefault(w, []).append({
            "id": r.get("id", ""),
            "pos": r.get("pos", ""),
            "meaning_zh": r.get("meaning_zh", ""),
            "example_original": r.get("example_original", ""),
            "grade_band": r.get("grade_band", ""),
        })

    # 短语没有独立 word 字段的历史条目，按首个实词回挂到词条；实在无法回挂则跳过。
    phrases: Dict[str, List[Dict[str, str]]] = {}
    _stop = {"a", "an", "the", "to", "of", "in", "on", "at", "for", "with", "up", "down", "out", "off", "by", "from", "as", "and", "or", "be", "is", "are", "was", "were"}
    for e in PHRASE_ENTRIES:
        head = str(e.get("word", "")).strip().lower()
        if not head:
            tokens = re.findall(r"[a-z][a-z'-]*", str(e.get("phrase", "")).lower())
            candidates = [t for t in tokens if t not in _stop and t in lex_words]
            if not candidates:
                candidates = [t for t in tokens if t in lex_words]
            head = candidates[0] if candidates else ""
        if not head:
            continue
        phrases.setdefault(head, []).append({
            "phrase": e.get("phrase", ""),
            "meaning_zh": e.get("meaning_zh", ""),
            "example_original": e.get("example_original", ""),
            "grade_band": e.get("grade_band", ""),
        })
    usage: Dict[str, List[Dict[str, str]]] = {}
    for r in usage_rows:
        w = (r.get("word") or "").strip().lower()
        if w:
            usage.setdefault(w, []).append({k: r.get(k, "") for k in USAGE_COLUMNS if k != "word"})
    topics: Dict[str, List[str]] = {}
    for r in topic_rows:
        w = (r.get("word") or "").strip().lower()
        t = (r.get("topic") or "").strip()
        if w and t and t not in topics.setdefault(w, []):
            topics[w].append(t)

    manifest: Dict[str, Any] = {
        "version": VERSION,
        "kind": "cijie_stage_packs",
        "note": "原创可配置累计预设，不是官方课标词表；用法层 synthetic=true / human_review=false。",
        "presets": {},
        "files": {},
        "totals": {"presets": 0, "rows": 0, "with_core": 0, "with_sense": 0, "with_phrase": 0, "with_usage": 0},
    }
    for preset, cfg in SCHOOL_PRESETS.items():
        selected = select_school_preset(lex, preset)
        if not selected:
            raise SystemExit(f"empty preset: {preset}")
        words_seen = set()
        with_core = with_sense = with_phrase = with_usage = 0
        jsonl_path = out_dir / f"{preset}.jsonl"
        tsv_path = out_dir / f"{preset}.tsv"
        with jsonl_path.open("w", encoding="utf-8", newline="\n") as fj, tsv_path.open("w", encoding="utf-8-sig", newline="") as ft:
            writer = csv.DictWriter(ft, fieldnames=FLAT_FIELDS, delimiter="\t")
            writer.writeheader()
            for rank, r in enumerate(selected, start=1):
                w = str(r.get("word", "")).strip().lower()
                if not w or w in words_seen:
                    raise SystemExit(f"duplicate/empty word in {preset}: {w!r}")
                words_seen.add(w)
                ipa = str(r.get("ipa", "")).strip()
                if not ipa:
                    raise SystemExit(f"missing IPA in {preset}: {w}")
                c = core.get(w, {})
                s_list = senses.get(w, [])
                p_list = phrases.get(w, [])
                u_list = usage.get(w, [])
                t_list = topics.get(w, [])
                if c:
                    with_core += 1
                if s_list:
                    with_sense += 1
                if p_list:
                    with_phrase += 1
                if u_list:
                    with_usage += 1
                record = {
                    "rank": rank,
                    "preset": preset,
                    "word": w,
                    "ipa": ipa,
                    "ipa_source": r.get("ipa_source", ""),
                    "pos": r.get("pos", ""),
                    "grade_band": r.get("grade_band", ""),
                    "zipf": float(r.get("zipf") or 0),
                    "cji": float(r.get("cji") or 0),
                    "gai": float(r.get("gai") or 0),
                    "topics": t_list,
                    "meaning_zh": c.get("meaning_zh", ""),
                    "example_original": c.get("example_original", ""),
                    "example_zh": c.get("example_zh", ""),
                    "senses": s_list,
                    "phrases": p_list,
                    "usage_notes": u_list,
                }
                fj.write(json.dumps(record, ensure_ascii=False) + "\n")
                writer.writerow({
                    "rank": rank,
                    "word": w,
                    "ipa": ipa,
                    "pos": r.get("pos", ""),
                    "grade_band": r.get("grade_band", ""),
                    "zipf": r.get("zipf", ""),
                    "cji": r.get("cji", ""),
                    "gai": r.get("gai", ""),
                    "meaning_zh": c.get("meaning_zh", ""),
                    "example_original": c.get("example_original", ""),
                    "example_zh": c.get("example_zh", ""),
                    "senses_n": len(s_list),
                    "phrases_n": len(p_list),
                    "usage_notes_n": len(u_list),
                    "topics": "|".join(t_list),
                })
        if len(selected) < int(cfg["target"]):
            raise SystemExit(f"preset {preset} selected {len(selected)} < target {cfg['target']}")
        manifest["presets"][preset] = {
            "label": cfg.get("label", ""),
            "target": int(cfg["target"]),
            "selected": len(selected),
            "selection_mode": cfg.get("selection_mode", ""),
            "max_band": cfg.get("max_band", ""),
            "reference": cfg.get("reference", ""),
            "with_core": with_core,
            "core_coverage": round(with_core / len(selected), 4),
            "with_sense": with_sense,
            "with_phrase": with_phrase,
            "with_usage_note": with_usage,
        }
        manifest["files"][jsonl_path.name] = {"bytes": jsonl_path.stat().st_size, "sha256": sha256_file(jsonl_path)}
        manifest["files"][tsv_path.name] = {"bytes": tsv_path.stat().st_size, "sha256": sha256_file(tsv_path)}
        manifest["totals"]["presets"] += 1
        manifest["totals"]["rows"] += len(selected)
        manifest["totals"]["with_core"] += with_core
        manifest["totals"]["with_sense"] += with_sense
        manifest["totals"]["with_phrase"] += with_phrase
        manifest["totals"]["with_usage"] += with_usage
        print(f"{preset:18s} selected={len(selected):5d} core={with_core:5d} sense={with_sense:5d} phrase={with_phrase:5d} usage={with_usage:5d}")

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {manifest_path}")
    print("totals=", manifest["totals"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())