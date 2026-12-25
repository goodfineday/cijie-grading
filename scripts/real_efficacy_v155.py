"""v1.55 真实学习效度分析：匿名作答日志 → Rasch 词项难度 → CJI/GAI 效度报告。

用法:
    python scripts/real_efficacy_v155.py --input responses.csv --out reports/real_efficacy --cohort real --attest-real

严格区分真实数据与合成演示：
- `--cohort real` 必须同时提供 `--attest-real`，报告标记 data_origin=real / synthetic=false；
- `--cohort synthetic_demo` 强制标记 synthetic=true / real_evidence=false，仅用于工具自检。
不复制原始日志，只输出聚合报告与词项校准表。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.feedback import build_response_matrices, validate_response_log  # noqa: E402
from cijie.psychometrics import fit_rasch  # noqa: E402

REQUIRED = ("participant_id", "item_id", "correct")
BOOTSTRAP_N = 2000
SEED = 42

PILOT_MIN = {"participants": 50, "items": 100, "responses": 1000}
FORMAL_MIN = {"participants": 100, "items": 300, "responses": 10000}


def _rank(values: Sequence[float]) -> List[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x: Sequence[float], y: Sequence[float]) -> Optional[float]:
    if len(x) != len(y) or len(x) < 3:
        return None
    rx, ry = _rank(x), _rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def bootstrap_spearman_ci(x: Sequence[float], y: Sequence[float], n_boot: int = BOOTSTRAP_N, seed: int = SEED) -> Optional[List[float]]:
    m = len(x)
    if m < 4:
        return None
    rng = random.Random(seed)
    vals: List[float] = []
    for _ in range(n_boot):
        idx = [rng.randrange(m) for _ in range(m)]
        r = spearman([x[i] for i in idx], [y[i] for i in idx])
        if r is not None:
            vals.append(r)
    if len(vals) < 20:
        return None
    vals.sort()
    lo = vals[int(0.025 * (len(vals) - 1))]
    hi = vals[int(0.975 * (len(vals) - 1))]
    return [round(lo, 4), round(hi, 4)]


def read_table(path: Path) -> List[Dict[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        return []
    delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    if delimiter == "," and "\t" in text.splitlines()[0] and "," not in text.splitlines()[0]:
        delimiter = "\t"
    return [dict(r) for r in csv.DictReader(text.splitlines(), delimiter=delimiter)]


def load_lexicon(path: Path) -> Dict[str, Dict[str, float]]:
    out: Dict[str, Dict[str, float]] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            word = str(row.get("word", "")).strip().lower()
            if not word:
                continue
            rec: Dict[str, float] = {}
            for key in ("cji", "gai", "zipf"):
                try:
                    rec[key] = float(row.get(key, ""))
                except (TypeError, ValueError):
                    continue
            out[word] = rec
    return out


def sample_adequacy(n_participants: int, n_items: int, n_responses: int) -> str:
    if (
        n_participants >= FORMAL_MIN["participants"]
        and n_items >= FORMAL_MIN["items"]
        and n_responses >= FORMAL_MIN["responses"]
    ):
        return "formal"
    if (
        n_participants >= PILOT_MIN["participants"]
        and n_items >= PILOT_MIN["items"]
        and n_responses >= PILOT_MIN["responses"]
    ):
        return "pilot"
    return "insufficient"


def interpret_rho(rho: Optional[float]) -> str:
    if rho is None:
        return "不可计算（匹配词项不足或方差为零）"
    a = abs(rho)
    if a >= 0.7:
        band = "强"
    elif a >= 0.5:
        band = "中等"
    elif a >= 0.3:
        band = "弱到中等"
    else:
        band = "弱"
    direction = "正" if rho > 0 else "负"
    return f"{direction}相关（{band}）；相关不等于因果，需结合样本设计与置信区间解读"


def analyze_responses(
    rows: Sequence[Mapping[str, Any]],
    lexicon: Mapping[str, Mapping[str, float]],
    *,
    cohort: str = "real",
    attested: bool = False,
    min_matched: int = 20,
) -> Dict[str, Any]:
    validation = validate_response_log(rows)
    base: Dict[str, Any] = {
        "framework": "CiJie-Real-Efficacy-v1.55",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cohort": cohort,
        "data_origin": "real" if cohort == "real" else "synthetic_demo",
        "synthetic": cohort != "real",
        "real_evidence": False,
        "human_data": cohort == "real",
        "privacy": "只输出聚合统计与词项校准表；不复制原始日志。",
    }
    if cohort == "real" and not attested:
        return {**base, "ok": False, "error": "real cohort requires --attest-real confirmation"}
    if not validation.get("ok"):
        return {**base, "ok": False, "error": "response log validation failed", "validation": validation}

    participants, items, matrix = build_response_matrices(rows)
    n_responses = sum(1 for r in rows if str(r.get("correct", "")).strip() in ("0", "1", "0.0", "1.0"))
    try:
        rasch = fit_rasch(matrix, item_names=items, person_names=participants)
    except ValueError as exc:
        return {**base, "ok": False, "error": f"Rasch fit failed: {exc}", "n_participants": len(participants), "n_items": len(items)}

    active_items = set(rasch.get("active_items", []))
    fitted: List[Tuple[str, float, float, float, float]] = []
    for i, name in enumerate(items):
        b = rasch["item_difficulties"][i]
        if i not in active_items or b is None:
            continue
        se = rasch["item_standard_errors"][i]
        infit = rasch["item_infit"][i]
        outfit = rasch["item_outfit"][i]
        fitted.append((name, float(b), float(se) if se is not None else float("nan"), float(infit) if infit is not None else float("nan"), float(outfit) if outfit is not None else float("nan")))

    item_table = []
    for name, b, se, infit, outfit in fitted:
        word = name.lower()
        lex = lexicon.get(word, {})
        item_table.append({
            "item_id": name,
            "rasch_difficulty": round(b, 4),
            "rasch_se": None if math.isnan(se) else round(se, 4),
            "infit_mnsq": None if math.isnan(infit) else round(infit, 4),
            "outfit_mnsq": None if math.isnan(outfit) else round(outfit, 4),
            "cji": lex.get("cji"),
            "gai": lex.get("gai"),
            "zipf": lex.get("zipf"),
        })

    corr: Dict[str, Any] = {"n_matched": 0, "matched_item_ids": []}
    for metric in ("cji", "gai", "zipf"):
        pairs = [(it["rasch_difficulty"], it[metric], it["item_id"]) for it in item_table if it.get(metric) is not None]
        xs = [p[0] for p in pairs]
        ys = [float(p[1]) for p in pairs]
        rho = spearman(xs, ys) if len(pairs) >= min_matched else None
        corr[f"spearman_rasch_vs_{metric}"] = None if rho is None else round(rho, 4)
        corr[f"spearman_rasch_vs_{metric}_ci95"] = bootstrap_spearman_ci(xs, ys) if len(pairs) >= min_matched else None
        if metric == "cji":
            corr["n_matched"] = len(pairs)
            corr["matched_item_ids"] = [p[2] for p in pairs]
            corr["interpretation"] = interpret_rho(rho)

    adequacy = sample_adequacy(len(participants), len(items), n_responses)
    infit_vals = [it["infit_mnsq"] for it in item_table if it["infit_mnsq"] is not None]
    outfit_vals = [it["outfit_mnsq"] for it in item_table if it["outfit_mnsq"] is not None]
    report = {
        **base,
        "ok": True,
        "sample": {
            "n_participants": len(participants),
            "n_items": len(items),
            "n_responses": n_responses,
            "n_active_items": len(fitted),
            "n_active_participants": len(rasch.get("active_persons", [])),
            "dropped_items": rasch.get("dropped_items", []),
            "sample_adequacy": adequacy,
            "thresholds": {"pilot": PILOT_MIN, "formal": FORMAL_MIN},
        },
        "rasch": {
            "model": rasch.get("model"),
            "converged": rasch.get("converged"),
            "iterations": rasch.get("iterations"),
            "item_separation_reliability": rasch.get("item_separation_reliability"),
            "person_separation_reliability": rasch.get("person_separation_reliability"),
            "mean_infit_mnsq": round(sum(infit_vals) / len(infit_vals), 4) if infit_vals else None,
            "mean_outfit_mnsq": round(sum(outfit_vals) / len(outfit_vals), 4) if outfit_vals else None,
            "infit_outside_0_5_1_5": sum(1 for v in infit_vals if v < 0.5 or v > 1.5),
        },
        "validity": corr,
        "item_table": item_table,
        "notes": [
            "Rasch 词项难度越高表示越难；CJI 越高表示越难，理论上应为正相关。",
            "样本充分性阈值：pilot ≥50 人 / ≥100 词 / ≥1,000 次作答；formal ≥100 人 / ≥300 词 / ≥10,000 次作答。",
            "即使样本充分，相关也只支持排序一致性，不等同中国课标效度、因果效应或长期学习成效。",
        ],
    }
    if cohort == "real" and adequacy == "formal" and rasch.get("converged") and corr.get("spearman_rasch_vs_cji") is not None:
        report["real_evidence"] = True
    return report


def write_report(report: Mapping[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "real_efficacy_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = report.get("item_table") or []
    if rows:
        fields = ["item_id", "rasch_difficulty", "rasch_se", "infit_mnsq", "outfit_mnsq", "cji", "gai", "zipf"]
        with (out_dir / "item_calibration.tsv").open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", extrasaction="ignore")
            w.writeheader()
            for row in rows:
                w.writerow(row)
    s = report.get("sample", {})
    v = report.get("validity", {})
    lines = [
        "# 词阶 CiJie 真实学习效度报告",
        "",
        f"- 生成时间：{report.get('generated_at')}",
        f"- 数据来源：`{report.get('data_origin')}`（synthetic={str(report.get('synthetic')).lower()}，real_evidence={str(report.get('real_evidence')).lower()}）",
        f"- 样本：参与者 {s.get('n_participants')} / 题项 {s.get('n_items')} / 有效作答 {s.get('n_responses')} / 充分性 `{s.get('sample_adequacy')}`",
        f"- Rasch 收敛：{report.get('rasch', {}).get('converged')}；题项分离信度：{report.get('rasch', {}).get('item_separation_reliability')}",
        f"- Spearman ρ(Rasch, CJI)：{v.get('spearman_rasch_vs_cji')}，95% CI {v.get('spearman_rasch_vs_cji_ci95')}，匹配词项 {v.get('n_matched')}",
        f"- 解读：{v.get('interpretation', '')}",
        "",
        "> 本报告由 `scripts/real_efficacy_v155.py` 生成。若为合成演示数据，不得用于对外宣称真实验证。",
        "",
    ]
    (out_dir / "real_efficacy_report.md").write_text("\n".join(lines), encoding="utf-8")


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