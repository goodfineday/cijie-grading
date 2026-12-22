"""生成代表性词语的不确定性来源分解报告（纯标准库）。

用法：
    PYTHONPATH=src python scripts/uncertainty_attribution_report.py --out reports/v1.4/uncertainty_attribution.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cijie.diagnostics import uncertainty_attribution
from cijie.scoring import analyze

DEFAULT_WORDS = ["cat", "garden", "library", "community", "hypothesis", "ambiguous"]


def main() -> int:
    ap = argparse.ArgumentParser(description="不确定性来源分解报告")
    ap.add_argument("words", nargs="*", default=DEFAULT_WORDS)
    ap.add_argument("--samples", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="reports/v1.4/uncertainty_attribution.json")
    args = ap.parse_args()
    out = {
        "method": "sequential_monte_carlo_variance_decomposition",
        "seed": args.seed,
        "n_samples": args.samples,
        "words": {},
    }
    for word in args.words:
        res = analyze(word)
        out["words"][word] = {
            "cji": res["cji"],
            "stage_code": res["stage"]["code"],
            "evidence_ratio": res["evidence_ratio"],
            "attribution": uncertainty_attribution(
                res, n_samples=args.samples, seed=args.seed
            ),
        }
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已写入：{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())