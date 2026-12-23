"""对比默认版与 clean-room 版（无第三方 IPA）的差异，输出透明敏感性报告。"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(p: Path) -> list[dict[str, str]]:
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    a = {r["word"]: r for r in read(ROOT / "data" / "cijie_lexicon.tsv")}
    b = {r["word"]: r for r in read(ROOT / "data" / "cijie_lexicon_clean.tsv")}
    words = sorted(set(a) & set(b))
    da = [float(a[w]["cji"]) for w in words]
    db = [float(b[w]["cji"]) for w in words]
    n = len(words)
    ma, mb = sum(da) / n, sum(db) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(da, db))
    sa = math.sqrt(sum((x - ma) ** 2 for x in da))
    sb = math.sqrt(sum((y - mb) ** 2 for y in db))
    r = cov / (sa * sb) if sa and sb else 0.0
    diffs = [abs(x - y) for x, y in zip(da, db)]
    diffs_sorted = sorted(diffs)
    stage_same = sum(1 for w in words if a[w]["stage_code"] == b[w]["stage_code"])
    grade_same = sum(1 for w in words if a[w]["grade_band"] == b[w]["grade_band"])
    moves = Counter(f"{a[w]['grade_band']}->{b[w]['grade_band']}" for w in words if a[w]["grade_band"] != b[w]["grade_band"])
    report = {
        "comparison": "default (CMU/Misaki IPA) vs clean-room (no third-party IPA, P=spelling-estimate)",
        "n_words": n,
        "pearson_r_cji": round(r, 4),
        "mean_cji_default": round(ma, 2),
        "mean_cji_clean": round(mb, 2),
        "mean_abs_delta_cji": round(sum(diffs) / n, 3),
        "p50_abs_delta_cji": round(diffs_sorted[n // 2], 2),
        "p95_abs_delta_cji": round(diffs_sorted[int(n * 0.95)], 2),
        "max_abs_delta_cji": round(max(diffs), 2),
        "stage_agreement": round(stage_same / n, 4),
        "grade_agreement": round(grade_same / n, 4),
        "grade_moves_top10": moves.most_common(10),
        "clean_stage_counts": dict(Counter(b[w]["stage_code"] for w in words)),
        "clean_grade_counts": dict(Counter(b[w]["grade_band"] for w in words)),
        "caveat": "clean 版以拼写估计替代 IPA，P 维可靠性 r=0.76 低于音标版，仅用于对第三方音标零依赖的发行场景；默认版精度更高。"
    }
    (ROOT / "reports" / "v1.18" / "clean_room_sensitivity_v133.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("pearson_r_cji", "mean_abs_delta_cji", "stage_agreement", "grade_agreement", "grade_moves_top10")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())