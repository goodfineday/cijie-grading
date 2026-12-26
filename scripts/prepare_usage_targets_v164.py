from pathlib import Path
import csv

root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((root / "out/v164/usage_gap_top2000.tsv").open(encoding="utf-8"), delimiter="\t"))[:564]
out = root / "out/v164/usage_targets_564.txt"
out.write_text("\n".join("|".join([r["word"], r["pos"], r["grade_band"], r["meaning_zh"]]) for r in rows), encoding="utf-8")
print(len(rows))