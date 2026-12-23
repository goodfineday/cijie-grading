"""自有语料词频发布门槛检查（v1.24）。

默认门槛（全部满足才允许把主词库的频率来源切换为自有语料）：
  - 总词次 >= 10,000,000
  - 词形数 >= 100,000
  - 词库覆盖率 >= 95%

当前规模远未达标，因此脚本给出 `passed=false` 与明确缺口；
只有 `--strict` 时才用非零退出码提醒发布阻断。

用法：
    python scripts/own_corpus_gate.py --report reports/v1.18/own_corpus_zipf_report.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

THRESHOLDS = {
    "total_tokens": 10_000_000,
    "n_types": 100_000,
    "lexicon_coverage_ratio": 0.95,
}

# 面向下一阶段的“最低可用”门槛：即使未达发布门槛，也至少有可统计的规模
MINIMUM_USABLE = {
    "total_tokens": 1_000_000,
    "n_types": 30_000,
    "lexicon_coverage_ratio": 0.80,
}


def evaluate(report: Dict[str, Any]) -> Dict[str, Any]:
    checks = {}
    for key, target in THRESHOLDS.items():
        value = report.get(key)
        ok = value is not None and float(value) >= target
        checks[key] = {
            "value": value,
            "target": target,
            "ok": ok,
            "gap": (round(target - float(value), 2) if value is not None else None),
        }
    passed = all(c["ok"] for c in checks.values())
    minimum_ok = all(
        report.get(k) is not None and float(report.get(k)) >= t
        for k, t in MINIMUM_USABLE.items()
    )
    return {
        "framework": "OwnCorpusGate-1.0",
        "thresholds": THRESHOLDS,
        "minimum_usable": MINIMUM_USABLE,
        "checks": checks,
        "passed": passed,
        "minimum_usable_met": minimum_ok,
        "can_replace_external_frequency": passed,
        "decision": (
            "可切换为自有语料频率"
            if passed
            else "继续保留外部频率并标注来源；自有语料仅作研究/对照，不得宣称完全脱离外部数据"
        ),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", type=Path, default=Path("reports/v1.18/own_corpus_zipf_report.json"))
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    result = evaluate(report)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("passed", "minimum_usable_met", "decision")}, ensure_ascii=False, indent=2))
    if args.strict and not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()