"""v1.64：校验义项/短语中文译文并写入数据文件（原创译文，AI 辅助，synthetic=true）。"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sources" / "v1.64"
BATCH_DIR = OUT / "sense_batches"
RESP_DIR = OUT / "sense_responses"
DATA = ROOT / "data" / "cijie_senses_phrases.tsv"
PKG_ZH = ROOT / "src" / "cijie" / "data" / "cijie_senses_phrases_zh.tsv"
REPORT = ROOT / "reports" / "v1.18" / "sense_translations_v164.json"
HAN = re.compile(r"[\u4e00-\u9fff]")


def main() -> int:
    errors: list[str] = []
    pairs: dict[str, str] = {}
    batch_ids: list[str] = []
    for idx in range(1, 17):
        bpath = BATCH_DIR / f"sense_{idx:03d}.txt"
        rpath = RESP_DIR / f"sense_{idx:03d}.tsv"
        if not bpath.exists() or not rpath.exists():
            errors.append(f"missing batch/response {idx}")
            continue
        bids = [ln.split("\t")[0].strip() for ln in bpath.read_text(encoding="utf-8").splitlines() if ln.strip()]
        batch_ids.extend(bids)
        seen_local: set[str] = set()
        for ln in rpath.read_text(encoding="utf-8-sig").splitlines():
            if not ln.strip():
                continue
            parts = ln.split("\t")
            if len(parts) != 2:
                errors.append(f"{rpath.name}: bad column count: {ln[:40]}")
                continue
            key, zh = parts[0].strip(), parts[1].strip()
            if key in seen_local:
                errors.append(f"{rpath.name}: duplicate id {key}")
                continue
            seen_local.add(key)
            if not HAN.search(zh):
                errors.append(f"{rpath.name}: no Chinese {key}")
            if re.search(r"[A-Za-z]{2,}", zh):
                errors.append(f"{rpath.name}: latin text left {key}: {zh}")
            if key in pairs:
                errors.append(f"duplicate id across batches {key}")
            pairs[key] = zh
        if bids != [ln.split("\t")[0].strip() for ln in rpath.read_text(encoding="utf-8-sig").splitlines() if ln.strip()]:
            errors.append(f"{rpath.name}: id order/count mismatch with batch")

    with DATA.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    data_ids = [r["id"] for r in rows]
    if data_ids != batch_ids:
        errors.append("data id order differs from batch order")
    missing = [i for i in data_ids if not pairs.get(i)]
    if missing:
        errors.append(f"missing translations: {len(missing)}")
    dup_zh_map: dict[str, list[str]] = {}
    for k, v in pairs.items():
        dup_zh_map.setdefault(v, []).append(k)
    dup_zh = {v: ks for v, ks in dup_zh_map.items() if len(ks) > 1}
    if dup_zh:
        errors.append(f"duplicate zh: {len(dup_zh)} -> " + "; ".join(f"{v}:{','.join(ks)}" for v, ks in list(dup_zh.items())[:10]))

    report = {
        "version": "1.64.0",
        "rows": len(rows),
        "translated": sum(1 for i in data_ids if pairs.get(i)),
        "unique_zh": len(set(pairs.values())),
        "duplicate_zh": len(dup_zh),
        "errors": errors[:50],
        "error_count": len(errors),
        "provenance": {
            "origin": "cijie_original_ai_assisted_zh_v1.64",
            "synthetic": True,
            "human_review": False,
            "note": "中文译文为本项目基于原创英文例句独立撰写、由 AI 辅助批量产出并经规则校验；非人工逐条审校，不冒充实测真人审校。",
        },
        "passed": not errors,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if errors:
        print("FAILED", len(errors))
        for e in errors[:30]:
            print(" -", e)
        return 1

    # 包内译文表：按数据文件顺序写出，便于运行时加载。
    with PKG_ZH.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=["id", "example_zh", "origin", "synthetic", "human_review"])
        w.writeheader()
        for r in rows:
            w.writerow({
                "id": r["id"],
                "example_zh": pairs[r["id"]],
                "origin": "cijie_original_ai_assisted_zh_v1.64",
                "synthetic": "true",
                "human_review": "false",
            })

    # 数据文件新增 example_zh 列（保持原列顺序并在末尾追加）。
    fields = ["type", "id", "text", "pos", "meaning_zh", "example_original", "grade_band", "example_zh"]
    with DATA.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=fields)
        w.writeheader()
        for r in rows:
            r["example_zh"] = pairs[r["id"]]
            w.writerow(r)
    print(f"OK rows={len(rows)} translated={report['translated']} unique_zh={report['unique_zh']} dup_zh={report['duplicate_zh']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())