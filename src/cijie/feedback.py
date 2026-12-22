"""小程序匿名作答日志 → 词项校准的轻量数据闭环（原创实现）。

目标：把小程序里用户自愿产生的匿名「作答记录」汇总成词项难度估计，
用于后续校准 CJI/GAI 与间隔复习，而不是把真实姓名、手机号或答案原文
上传到分析流程。

输入最小字段：``participant_id, item_id, correct``（可附加 ``grade_band``）。
本模块只做：
1. 检查匿名化与字段合法性；
2. 构建 person × item 矩阵并拟合 Rasch 1PL；
3. 与词库 CJI 做排序相关比较（如提供词库）；
4. 写去标识化的汇总报告，不复制原始日志。
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .calibration import spearman
from .psychometrics import fit_rasch

FRAMEWORK = "CJI-FEEDBACK-1.0"
REQUIRED_COLUMNS = ("participant_id", "item_id", "correct")
_PHONE_RE = re.compile(r"^\+?\d{11,}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _parse_correct(value: Any) -> Optional[int]:
    text = str(value).strip().lower()
    if text in ("1", "true", "yes", "y", "correct", "对", "正确"):
        return 1
    if text in ("0", "false", "no", "n", "wrong", "错", "错误"):
        return 0
    return None


def load_response_log(path: str | Path, *, delimiter: Optional[str] = None) -> List[Dict[str, str]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到作答日志：{p}")
    if delimiter is None:
        delimiter = "\t" if p.suffix.lower() == ".tsv" else ","
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh, delimiter=delimiter)]


def validate_response_log(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    if not rows:
        return {"ok": False, "errors": ["作答日志为空"], "warnings": [], "n_rows": 0}
    fields = set(rows[0].keys())
    missing = [c for c in REQUIRED_COLUMNS if c not in fields]
    if missing:
        errors.append(f"缺少字段：{missing}")
        return {"ok": False, "errors": errors, "warnings": warnings, "n_rows": len(rows)}
    seen: set[Tuple[str, str]] = set()
    participants = set()
    items = set()
    pii_hits = 0
    for i, row in enumerate(rows, start=2):
        pid = str(row.get("participant_id", "")).strip()
        item = str(row.get("item_id", "")).strip()
        if not pid or not item:
            errors.append(f"第 {i} 行 participant_id 或 item_id 为空")
            continue
        if _EMAIL_RE.match(pid) or _PHONE_RE.match(pid):
            pii_hits += 1
            errors.append(f"第 {i} 行 participant_id 疑似邮箱/手机号；请改用随机匿名 ID")
        if (pid, item) in seen:
            errors.append(f"第 {i} 行重复作答：{pid} / {item}")
        seen.add((pid, item))
        if _parse_correct(row.get("correct")) is None:
            errors.append(f"第 {i} 行 correct 无法解析：{row.get('correct')!r}（应为 0/1 或 true/false）")
        participants.add(pid)
        items.add(item)
    if len(participants) < 10:
        warnings.append(f"参与者仅 {len(participants)} 人，Rasch 估计不稳定，仅作流程演示")
    if len(items) < 5:
        warnings.append(f"词项仅 {len(items)} 个，难度排序仅作流程演示")
    if pii_hits:
        warnings.append("检测到疑似个人身份信息；请删除原始日志中的 PII 后再运行分析")
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "n_rows": len(rows),
        "n_participants": len(participants),
        "n_items": len(items),
    }


def build_response_matrices(
    rows: Sequence[Mapping[str, Any]],
) -> Tuple[List[str], List[str], List[List[Optional[int]]]]:
    participants = sorted({str(r["participant_id"]).strip() for r in rows})
    items = sorted({str(r["item_id"]).strip() for r in rows})
    p_idx = {p: i for i, p in enumerate(participants)}
    i_idx = {w: j for j, w in enumerate(items)}
    matrix: List[List[Optional[int]]] = [[None] * len(items) for _ in participants]
    for r in rows:
        pid = str(r["participant_id"]).strip()
        item = str(r["item_id"]).strip()
        val = _parse_correct(r.get("correct"))
        if val is None:
            continue
        matrix[p_idx[pid]][i_idx[item]] = val
    return participants, items, matrix


def analyze_feedback(
    rows: Sequence[Mapping[str, Any]],
    *,
    lexicon_rows: Optional[Sequence[Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    validation = validate_response_log(rows)
    if not validation["ok"]:
        return {"framework": FRAMEWORK, "ok": False, "validation": validation}
    participants, items, matrix = build_response_matrices(rows)
    result = fit_rasch(matrix, item_names=items, person_names=participants)
    fitted = [
        (name, float(b))
        for name, b in zip(result.get("item_names", items), result.get("item_difficulties", []))
        if b is not None
    ]
    item_stats: Dict[str, Dict[str, Any]] = {}
    for j, item in enumerate(items):
        vals = [row[j] for row in matrix if row[j] is not None]
        item_stats[item] = {
            "n_attempts": len(vals),
            "accuracy": round(sum(vals) / len(vals), 4) if vals else None,
        }
    for item, b in fitted:
        item_stats[item]["rasch_difficulty"] = round(b, 4)
    cji_by_word: Dict[str, float] = {}
    if lexicon_rows:
        for r in lexicon_rows:
            w = str(r.get("word", "")).strip().lower()
            try:
                cji_by_word[w] = float(r.get("cji", ""))
            except (TypeError, ValueError):
                pass
    fitted_names = [n.lower() for n, _ in fitted]
    fitted_b = [b for _, b in fitted]
    cji_vals = [cji_by_word[n] for n in fitted_names if n in cji_by_word]
    cji_pairs_b = [b for n, b in zip(fitted_names, fitted_b) if n in cji_by_word]
    corr = round(spearman(cji_pairs_b, cji_vals), 4) if len(cji_vals) > 2 else None
    report = {
        "framework": FRAMEWORK,
        "ok": True,
        "validation": validation,
        "n_participants": len(participants),
        "n_items": len(items),
        "n_fitted_items": len(fitted),
        "converged": result.get("converged"),
        "iterations": result.get("iterations"),
        "dropped_items": [w for w in items if w not in {n for n, _ in fitted}],
        "spearman_rasch_vs_cji": corr,
        "n_matched_lexicon": len(cji_vals),
        "item_stats": dict(sorted(item_stats.items())),
        "privacy": {
            "required_fields": list(REQUIRED_COLUMNS),
            "do_not_collect": ["name", "phone", "email", "address", "free-text answers", "audio recordings"],
            "note": "原始日志不应离开业务端最小必要范围；本报告仅输出去标识化汇总。",
        },
        "note": "匿名作答日志拟合结果受样本量、题目质量与抽样偏差影响，需与教师评语一起解读。",
    }
    return report


def write_feedback_report(
    log_path: str | Path,
    out_dir: str | Path,
    *,
    lexicon_rows: Optional[Sequence[Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    rows = load_response_log(log_path)
    report = analyze_feedback(rows, lexicon_rows=lexicon_rows)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "feedback_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if report.get("ok"):
        with (out / "item_calibration.tsv").open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh, delimiter="\t")
            writer.writerow(["item_id", "n_attempts", "accuracy", "rasch_difficulty"])
            for item, st in report["item_stats"].items():
                writer.writerow([
                    item, st.get("n_attempts", ""), st.get("accuracy", ""), st.get("rasch_difficulty", ""),
                ])
    return report