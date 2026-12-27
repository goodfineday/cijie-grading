"""v1.67：从模块重建义项/短语数据与中文译文表，并校验全部译文完整、唯一。

输出：
- data/cijie_senses_phrases.tsv
- src/cijie/data/cijie_senses_phrases_zh.tsv
- reports/v1.18/sense_translations_v167.json
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES  # noqa: E402

DATA = ROOT / "data" / "cijie_senses_phrases.tsv"
PKG_ZH = SRC / "cijie" / "data" / "cijie_senses_phrases_zh.tsv"
REPORT = ROOT / "reports" / "v1.18" / "sense_translations_v167.json"
HAN = re.compile(r"[\u4e00-\u9fff]")
LATIN = re.compile(r"[A-Za-z]{2,}")


def main() -> int:
    errors: list[str] = []
    rows: list[dict[str, str]] = []
    zh_rows: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    seen_zh: dict[str, str] = {}

    for e in SENSE_ENTRIES:
        sid = e["sense_id"]
        if sid in seen_ids:
            errors.append(f"duplicate sense id {sid}")
        seen_ids.add(sid)
        zh = (e.get("example_zh") or "").strip()
        if not zh:
            errors.append(f"missing zh {sid}")
        elif not HAN.search(zh) or LATIN.search(zh):
            errors.append(f"bad zh {sid}: {zh}")
        rows.append({
            "type": "sense",
            "id": sid,
            "text": e["word"],
            "pos": e.get("pos", ""),
            "meaning_zh": e["meaning_zh"],
            "example_original": e["example_original"],
            "grade_band": e["grade_band"],
            "example_zh": zh,
        })
        zh_rows.append({"id": sid, "example_zh": zh})

    for idx, e in enumerate(PHRASE_ENTRIES, start=1):
        pid = f"phrase.{idx:04d}"
        if pid in seen_ids:
            errors.append(f"duplicate phrase id {pid}")
        seen_ids.add(pid)
        zh = (e.get("example_zh") or "").strip()
        if not zh:
            errors.append(f"missing zh {pid} ({e['phrase']})")
        elif not HAN.search(zh) or LATIN.search(zh):
            errors.append(f"bad zh {pid}: {zh}")
        rows.append({
            "type": "phrase",
            "id": pid,
            "text": e["phrase"],
            "pos": "",
            "meaning_zh": e["meaning_zh"],
            "example_original": e["example_original"],
            "grade_band": e["grade_band"],
            "example_zh": zh,
        })
        zh_rows.append({"id": pid, "example_zh": zh})

    for r in rows:
        z = r["example_zh"]
        if z in seen_zh:
            errors.append(f"duplicate zh {r['id']} vs {seen_zh[z]}: {z}")
        seen_zh.setdefault(z, r["id"])

    fields = ["type", "id", "text", "pos", "meaning_zh", "example_original", "grade_band", "example_zh"]
    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    PKG_ZH.parent.mkdir(parents=True, exist_ok=True)
    with PKG_ZH.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=["id", "example_zh", "origin", "synthetic", "human_review"])
        w.writeheader()
        for z in zh_rows:
            w.writerow({
                "id": z["id"],
                "example_zh": z["example_zh"],
                "origin": "cijie_original_ai_assisted_v1.76",
                "synthetic": "true",
                "human_review": "false",
            })

    senses = sum(1 for r in rows if r["type"] == "sense")
    phrases = sum(1 for r in rows if r["type"] == "phrase")
    by_grade: dict[str, int] = {}
    for r in rows:
        by_grade[r["grade_band"]] = by_grade.get(r["grade_band"], 0) + 1
    report = {
        "version": "1.76.0",
        "rows": len(rows),
        "senses": senses,
        "phrases": phrases,
        "translated": sum(1 for r in rows if r["example_zh"]),
        "unique_zh": len(set(r["example_zh"] for r in rows)),
        "duplicate_zh": len(rows) - len(set(r["example_zh"] for r in rows)),
        "by_grade": dict(sorted(by_grade.items())),
        "errors": errors[:60],
        "error_count": len(errors),
        "provenance": {
            "origin": "cijie_original_ai_assisted_v1.76",
            "synthetic": True,
            "human_review": False,
            "note": "义项/短语英文例句与中文译文均为本项目原创并由 AI 辅助撰写、经规则校验；非真人逐条审校。",
        },
        "passed": not errors,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())


