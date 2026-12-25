"""v1.55 真实学习效度分析入口（兼容脚本）。

核心实现已移入 ``cijie.efficacy``（v1.56 起安装包自带），本脚本保留原命令行接口与函数导出。

用法:
    python scripts/real_efficacy_v155.py --input responses.csv --out reports/real_efficacy --cohort real --attest-real

严格区分真实数据与合成演示：
- `--cohort real` 必须同时提供 `--attest-real`，报告标记 data_origin=real / synthetic=false；
- `--cohort synthetic_demo` 强制标记 synthetic=true / real_evidence=false，仅用于工具自检。
不复制原始日志，只输出聚合报告与词项校准表。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.efficacy import (  # noqa: E402,F401
    BOOTSTRAP_N,
    FORMAL_MIN,
    PILOT_MIN,
    REQUIRED,
    SEED,
    analyze_responses,
    bootstrap_spearman_ci,
    interpret_rho,
    load_lexicon_metrics as load_lexicon,
    read_response_table as read_table,
    sample_adequacy,
    spearman,
    write_report,
)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="CiJie real-data efficacy analysis (Rasch vs CJI)")
    ap.add_argument("--input", required=True, help="CSV/TSV with participant_id,item_id,correct")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--lexicon", default=str(ROOT / "data" / "cijie_lexicon.tsv"))
    ap.add_argument("--cohort", choices=["real", "synthetic_demo"], default="real")
    ap.add_argument("--attest-real", action="store_true", help="confirm input is real, de-identified data with consent")
    ap.add_argument("--min-matched", type=int, default=20)
    args = ap.parse_args(argv)
    rows = read_table(Path(args.input))
    lexicon = load_lexicon(Path(args.lexicon))
    report = analyze_responses(rows, lexicon, cohort=args.cohort, attested=args.attest_real, min_matched=args.min_matched)
    write_report(report, Path(args.out))
    print(json.dumps({k: report.get(k) for k in ("ok", "data_origin", "synthetic", "real_evidence", "sample", "validity", "error") if k in report}, ensure_ascii=False, indent=2))
    return 0 if report.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())