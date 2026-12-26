"""导出原创核心释义、多义项与短语种子为 TSV，供小程序/资料管线直接使用。"""

from __future__ import annotations

import csv
from pathlib import Path

from cijie.core_content import CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    lex_path = root / "data" / "cijie_lexicon.tsv"
    lex_grade = {}
    if lex_path.exists():
        with lex_path.open("r", encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("word") and r.get("grade_band"):
                    lex_grade[r["word"].strip().lower()] = r["grade_band"]
    core_rows = []
    for e in CORE_ENTRIES:
        row = dict(e)
        row["grade_band"] = lex_grade.get(e["word"].strip().lower(), row.get("grade_band", ""))
        row["example_zh"] = row.get("example_zh", "")
        core_rows.append(row)
    core_path = root / "data" / "cijie_core_content.tsv"
    with core_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(
            fh, delimiter="\t",
            fieldnames=["word", "meaning_zh", "example_original", "example_zh", "grade_band"],
        )
        writer.writeheader()
        writer.writerows(core_rows)
    sp_path = root / "data" / "cijie_senses_phrases.tsv"
    rows = [
        {
            "type": "sense", "id": e["sense_id"], "text": e["word"], "pos": e["pos"],
            "meaning_zh": e["meaning_zh"], "example_original": e["example_original"],
            "grade_band": e["grade_band"], "example_zh": e.get("example_zh", ""),
        }
        for e in SENSE_ENTRIES
    ] + [
        {
            "type": "phrase", "id": f"phrase.{idx:04d}", "text": e["phrase"], "pos": "phrase",
            "meaning_zh": e["meaning_zh"], "example_original": e["example_original"],
            "grade_band": e["grade_band"], "example_zh": e.get("example_zh", ""),
        }
        for idx, e in enumerate(PHRASE_ENTRIES, start=1)
    ]
    with sp_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(
            fh, delimiter="\t",
            fieldnames=["type", "id", "text", "pos", "meaning_zh", "example_original", "grade_band", "example_zh"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"已导出 {len(CORE_ENTRIES)} 条核心释义 → {core_path}")
    print(f"已导出 {len(rows)} 条义项/短语 → {sp_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())