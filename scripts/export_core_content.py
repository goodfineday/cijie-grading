"""导出原创核心释义、多义项与短语种子为 TSV，供小程序/资料管线直接使用。"""

from __future__ import annotations

import csv
from pathlib import Path

from cijie.core_content import CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    core_path = root / "data" / "cijie_core_content.tsv"
    with core_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(
            fh, delimiter="\t",
            fieldnames=["word", "meaning_zh", "example_original", "grade_band"],
        )
        writer.writeheader()
        writer.writerows(CORE_ENTRIES)
    sp_path = root / "data" / "cijie_senses_phrases.tsv"
    rows = [
        {
            "type": "sense", "id": e["sense_id"], "text": e["word"], "pos": e["pos"],
            "meaning_zh": e["meaning_zh"], "example_original": e["example_original"],
            "grade_band": e["grade_band"],
        }
        for e in SENSE_ENTRIES
    ] + [
        {
            "type": "phrase", "id": "", "text": e["phrase"], "pos": "phrase",
            "meaning_zh": e["meaning_zh"], "example_original": e["example_original"],
            "grade_band": e["grade_band"],
        }
        for e in PHRASE_ENTRIES
    ]
    with sp_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(
            fh, delimiter="\t",
            fieldnames=["type", "id", "text", "pos", "meaning_zh", "example_original", "grade_band"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"已导出 {len(CORE_ENTRIES)} 条核心释义 → {core_path}")
    print(f"已导出 {len(rows)} 条义项/短语 → {sp_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())