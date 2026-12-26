"""v1.69 学习增益实验模拟与真实试点分析接口（pre / post / delayed post）。

定位：
- ``simulate_learning_trial`` 生成带处理组/对照组、前测、后测、延时后测与少量缺失的
  **合成**学习增益数据，用于验证分析管线和报告结构；
- ``analyze_learning_trial`` 可读取同结构 TSV/CSV，输出组间增益差、调整后组间差、
  Cohen's d、bootstrap 95% CI、分学段结果与缺失敏感性；
- 真实数据必须显式声明 ``data_origin="real"`` 且 ``attested=True``；即使如此，
  只有同时满足样本量、知情同意、伦理批准、预注册与低缺失门槛才可标记 real_evidence=True。

严格边界：合成演示结果固定 synthetic=true / human_data=false / real_evidence=false，
不是学习效果证据，不得用于宣传或论文。
"""
from __future__ import annotations

import csv
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .psychometrics_v168 import calibration_gate

GRADES = ("G4", "G5", "G6", "G7")
REQUIRED_COLUMNS = ("participant_id", "group", "grade_band", "pre", "post")
BOOTSTRAP_N = 1000
SEED = 20261269


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _sd(xs: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _quantile(xs: Sequence[float], q: float) -> Optional[float]:
    if not xs:
        return None
    s = sorted(xs)
    q = max(0.0, min(1.0, q))
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def simulate_learning_trial(
    *,
    n_per_group: int = 120,
    treatment_gain: float = 7.0,
    control_gain: float = 2.0,
    retention_bonus: float = 3.0,
    attrition: float = 0.06,
    seed: int = SEED,
) -> List[Dict[str, Any]]:
    """生成合成学习增益数据（分数 0–100），含处理组/对照组与延时后测缺失。"""
    if n_per_group < 10:
        raise ValueError("n_per_group 必须 >= 10")
    rng = random.Random(seed)
    rows: List[Dict[str, Any]] = []
    pid = 0
    for group in ("control", "treatment"):
        for _ in range(n_per_group):
            pid += 1
            grade = GRADES[rng.randrange(len(GRADES))]
            ability = rng.gauss(0.0, 1.0)
            pre = max(15.0, min(95.0, 55.0 + 12.0 * ability + rng.gauss(0, 3.0)))
            gain = control_gain + (treatment_gain - control_gain if group == "treatment" else 0.0)
            # 回归到均值 + 组间增益 + 个体噪声
            post = pre + gain - 0.15 * (pre - 55.0) + rng.gauss(0, 5.0)
            post = max(15.0, min(100.0, post))
            delayed: Optional[float]
            if rng.random() < attrition:
                delayed = None
            else:
                boost = retention_bonus if group == "treatment" else 0.0
                delayed = post + boost - 1.5 + rng.gauss(0, 5.5)
                delayed = max(15.0, min(100.0, delayed))
            rows.append({
                "participant_id": f"p{pid:04d}",
                "group": group,
                "grade_band": grade,
                "pre": round(pre, 2),
                "post": round(post, 2),
                "delayed": None if delayed is None else round(delayed, 2),
                "attended_sessions": max(0, min(12, int(round(rng.gauss(10.0, 1.5))))),
                "data_origin": "synthetic_demo",
                "synthetic": True,
                "human_data": False,
            })
    return rows


def write_trial_tsv(rows: Iterable[Mapping[str, Any]], path: Path | str) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["participant_id", "group", "grade_band", "pre", "post", "delayed", "attended_sessions", "data_origin", "synthetic", "human_data"]
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            rr = {k: ("" if r.get(k) is None else r.get(k)) for k in fields}
            w.writerow(rr)
    return out


def read_trial_file(path: Path | str) -> List[Dict[str, str]]:
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig")
    delim = "\t" if p.suffix.lower() in (".tsv", ".tab") else ","
    return [dict(r) for r in csv.DictReader(text.splitlines(), delimiter=delim)]


def _coerce(rows: Iterable[Mapping[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    out: List[Dict[str, Any]] = []
    errors: List[str] = []
    for i, r in enumerate(rows):
        pid = str(r.get("participant_id", "") or "").strip()
        group = str(r.get("group", "") or "").strip().lower()
        grade = str(r.get("grade_band", "") or "").strip().upper()
        if not pid:
            errors.append(f"row {i}: missing participant_id")
            continue
        if group not in ("treatment", "control"):
            errors.append(f"row {i}: group must be treatment/control")
            continue
        if grade not in GRADES:
            errors.append(f"row {i}: grade_band must be G4-G7")
            continue
        try:
            pre = float(r.get("pre"))
            post = float(r.get("post"))
        except (TypeError, ValueError):
            errors.append(f"row {i}: pre/post must be numeric")
            continue
        if not (0 <= pre <= 100 and 0 <= post <= 100):
            errors.append(f"row {i}: pre/post outside 0-100")
            continue
        delayed_raw = r.get("delayed")
        delayed: Optional[float] = None
        if delayed_raw not in (None, ""):
            try:
                delayed = float(delayed_raw)
                if not 0 <= delayed <= 100:
                    errors.append(f"row {i}: delayed outside 0-100")
                    delayed = None
            except (TypeError, ValueError):
                errors.append(f"row {i}: delayed must be numeric or empty")
        sessions_raw = r.get("attended_sessions")
        try:
            sessions = int(float(sessions_raw)) if sessions_raw not in (None, "") else None
        except (TypeError, ValueError):
            sessions = None
        out.append({
            "participant_id": pid,
            "group": group,
            "grade_band": grade,
            "pre": pre,
            "post": post,
            "delayed": delayed,
            "attended_sessions": sessions,
        })
    return out, errors


def _group_summary(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    pre = [r["pre"] for r in rows]
    post = [r["post"] for r in rows]
    gain = [r["post"] - r["pre"] for r in rows]
    delayed = [r["delayed"] for r in rows if r["delayed"] is not None]
    d_gain = [r["delayed"] - r["post"] for r in rows if r["delayed"] is not None]
    return {
        "n": len(rows),
        "pre_mean": round(_mean(pre), 3),
        "pre_sd": round(_sd(pre), 3),
        "post_mean": round(_mean(post), 3),
        "post_sd": round(_sd(post), 3),
        "gain_mean": round(_mean(gain), 3),
        "gain_sd": round(_sd(gain), 3),
        "delayed_n": len(delayed),
        "delayed_mean": round(_mean(delayed), 3) if delayed else None,
        "delayed_minus_post_mean": round(_mean(d_gain), 3) if d_gain else None,
    }


def _pooled_sd(a: Sequence[float], b: Sequence[float]) -> float:
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return 0.0
    va, vb = _sd(a) ** 2, _sd(b) ** 2
    return math.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))


def _cohen_d(a: Sequence[float], b: Sequence[float]) -> Optional[float]:
    sp = _pooled_sd(a, b)
    if sp <= 1e-12:
        return None
    return (_mean(a) - _mean(b)) / sp


def _boot_diff(a: Sequence[float], b: Sequence[float], *, n_boot: int = BOOTSTRAP_N, seed: int = SEED) -> Optional[List[float]]:
    if len(a) < 3 or len(b) < 3:
        return None
    rng = random.Random(seed)
    vals: List[float] = []
    for _ in range(n_boot):
        sa = [a[rng.randrange(len(a))] for _ in range(len(a))]
        sb = [b[rng.randrange(len(b))] for _ in range(len(b))]
        vals.append(_mean(sa) - _mean(sb))
    vals.sort()
    lo = vals[int(0.025 * (len(vals) - 1))]
    hi = vals[int(0.975 * (len(vals) - 1))]
    return [round(lo, 4), round(hi, 4)]


def _adjusted_post_diff(t_rows: Sequence[Dict[str, Any]], c_rows: Sequence[Dict[str, Any]]) -> Optional[float]:
    """以 pre 中心组间差为协变量近似调整后组间差：diff_post - b_pre * diff_pre。"""
    if not t_rows or not c_rows:
        return None
    all_rows = list(t_rows) + list(c_rows)
    x = [r["pre"] for r in all_rows]
    y = [r["post"] for r in all_rows]
    mx, my = _mean(x), _mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx <= 1e-12:
        return _mean([r["post"] for r in t_rows]) - _mean([r["post"] for r in c_rows])
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    b_pre = sxy / sxx
    return (_mean([r["post"] for r in t_rows]) - _mean([r["post"] for r in c_rows])) - b_pre * (
        _mean([r["pre"] for r in t_rows]) - _mean([r["pre"] for r in c_rows])
    )


def analyze_learning_trial(
    rows: Iterable[Mapping[str, Any]],
    *,
    data_origin: str = "synthetic_demo",
    attested: bool = False,
    ethics_approved: bool = False,
    guardian_consent: bool = False,
    pre_registered: bool = False,
    min_per_group: int = 30,
    seed: int = SEED,
) -> Dict[str, Any]:
    """分析 pre/post/delayed 学习增益数据；真实数据需显式声明与确认。"""
    origin = str(data_origin or "synthetic_demo").strip().lower()
    raw = list(rows)
    parsed, errors = _coerce(raw)
    base: Dict[str, Any] = {
        "framework": "CiJie-Learning-Gain-v1.69",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data_origin": origin,
        "synthetic": origin != "real",
        "human_data": origin == "real",
        "real_evidence": False,
        "input_rows": len(raw),
        "valid_rows": len(parsed),
        "validation_errors": errors[:50],
        "validation_error_count": len(errors),
    }
    if origin == "real" and not attested:
        return {**base, "ok": False, "error": "real data requires --attest-real confirmation"}
    if errors:
        return {**base, "ok": False, "error": "input validation failed"}
    # 去重：同一 participant_id 只保留第一行，避免重复导入夸大样本
    seen = set()
    deduped: List[Dict[str, Any]] = []
    for r in parsed:
        if r["participant_id"] in seen:
            continue
        seen.add(r["participant_id"])
        deduped.append(r)
    treatment = [r for r in deduped if r["group"] == "treatment"]
    control = [r for r in deduped if r["group"] == "control"]
    if len(treatment) < min_per_group or len(control) < min_per_group:
        return {
            **base, "ok": False,
            "error": f"insufficient group size: treatment={len(treatment)}, control={len(control)}, min_per_group={min_per_group}",
            "n_treatment": len(treatment), "n_control": len(control),
        }
    t_gain = [r["post"] - r["pre"] for r in treatment]
    c_gain = [r["post"] - r["pre"] for r in control]
    gain_diff = _mean(t_gain) - _mean(c_gain)
    d_gain = _cohen_d(t_gain, c_gain)
    adj = _adjusted_post_diff(treatment, control)
    boot_gain = _boot_diff(t_gain, c_gain, seed=seed)
    boot_adj = _boot_diff([r["post"] for r in treatment], [r["post"] for r in control], seed=seed + 1)

    # 延时后测：仅分析未缺失者，并比较两组 delayed-post
    t_delayed = [r for r in treatment if r["delayed"] is not None]
    c_delayed = [r for r in control if r["delayed"] is not None]
    t_ret = [r["delayed"] - r["post"] for r in t_delayed]
    c_ret = [r["delayed"] - r["post"] for r in c_delayed]
    delayed_avail = bool(t_delayed and c_delayed)
    delayed_ret_gain = (_mean(t_ret) - _mean(c_ret)) if delayed_avail else None
    delayed_ret_d = _cohen_d(t_ret, c_ret) if delayed_avail and len(t_ret) >= 2 and len(c_ret) >= 2 else None
    delayed_boot = _boot_diff(t_ret, c_ret, seed=seed + 2) if delayed_avail else None

    by_grade: Dict[str, Any] = {}
    for g in GRADES:
        tr = [r for r in treatment if r["grade_band"] == g]
        cr = [r for r in control if r["grade_band"] == g]
        if len(tr) < 5 or len(cr) < 5:
            by_grade[g] = {"n_treatment": len(tr), "n_control": len(cr), "gain_diff": None, "cohen_d": None}
            continue
        tg = [r["post"] - r["pre"] for r in tr]
        cg = [r["post"] - r["pre"] for r in cr]
        by_grade[g] = {
            "n_treatment": len(tr), "n_control": len(cr),
            "gain_diff": round(_mean(tg) - _mean(cg), 4),
            "cohen_d": None if _cohen_d(tg, cg) is None else round(_cohen_d(tg, cg), 4),
        }

    n_total = len(treatment) + len(control)
    missing_delayed = sum(1 for r in deduped if r["delayed"] is None)
    attrition = round(missing_delayed / max(1, n_total), 4)
    adequacy = "ok" if min(len(treatment), len(control)) >= 100 else ("pilot" if min(len(treatment), len(control)) >= min_per_group else "insufficient")
    gate = calibration_gate(
        data_origin=origin,
        n_participants=n_total,
        n_items=20,  # 学习增益试点不是词项校准，题项数门槛不适用，仅作护栏展示
        ethics_approved=ethics_approved,
        guardian_consent=guardian_consent,
        human_review=False,
        pre_registered=pre_registered,
    )
    report: Dict[str, Any] = {
        **base,
        "ok": True,
        "sample": {
            "n_total": n_total,
            "n_treatment": len(treatment),
            "n_control": len(control),
            "n_delayed_available": sum(1 for r in deduped if r["delayed"] is not None),
            "delayed_missing": missing_delayed,
            "delayed_missing_rate": attrition,
            "adequacy": adequacy,
            "min_per_group": min_per_group,
        },
        "groups": {
            "treatment": _group_summary(treatment),
            "control": _group_summary(control),
        },
        "primary": {
            "gain_diff_treatment_minus_control": round(gain_diff, 4),
            "gain_diff_bootstrap_ci95": boot_gain,
            "cohen_d_gain": None if d_gain is None else round(d_gain, 4),
            "adjusted_post_diff": None if adj is None else round(adj, 4),
            "post_diff_raw": round(_mean([r["post"] for r in treatment]) - _mean([r["post"] for r in control]), 4),
            "post_diff_bootstrap_ci95": boot_adj,
            "interpretation": "正增值表示处理组相对对照组提升更多；相关/增益不等于因果，需随机分组、盲法与预注册支持。",
        },
        "retention": {
            "available": delayed_avail,
            "treatment_mean_delayed_minus_post": round(_mean(t_ret), 4) if t_ret else None,
            "control_mean_delayed_minus_post": round(_mean(c_ret), 4) if c_ret else None,
            "retention_gain_diff": None if delayed_ret_gain is None else round(delayed_ret_gain, 4),
            "retention_bootstrap_ci95": delayed_boot,
            "cohen_d_retention": None if delayed_ret_d is None else round(delayed_ret_d, 4),
        },
        "by_grade": by_grade,
        "calibration_gate_demo": gate,
        "notes": [
            "该报告仅验证分析管线与报告结构；合成演示不是学习效果证据。",
            "真实数据需知情同意、伦理/学校审批、预注册、匿名化与脱敏聚合后才可分析。",
            "学习增益不等于词项校准；calibration_gate 仍要求真实数据、伦理批准与人工审校，本报告不改变任何词项参数。",
        ],
    }
    if origin == "real" and attested:
        report["real_evidence"] = bool(
            min(len(treatment), len(control)) >= 100
            and ethics_approved and guardian_consent and pre_registered
            and attrition <= 0.20
        )
    return report


def simulate_and_analyze(**kwargs: Any) -> Dict[str, Any]:
    """便捷函数：生成合成数据并分析，报告附带模拟配置。"""
    sim_keys = {"n_per_group", "treatment_gain", "control_gain", "retention_bonus", "attrition", "seed"}
    sim_kwargs = {k: v for k, v in kwargs.items() if k in sim_keys}
    rows = simulate_learning_trial(**sim_kwargs)
    rep = analyze_learning_trial(rows, data_origin="synthetic_demo", attested=False)
    rep["simulation"] = {
        "n_per_group": sim_kwargs.get("n_per_group", 120),
        "treatment_gain_points": sim_kwargs.get("treatment_gain", 7.0),
        "control_gain_points": sim_kwargs.get("control_gain", 2.0),
        "retention_bonus_points": sim_kwargs.get("retention_bonus", 3.0),
        "attrition": sim_kwargs.get("attrition", 0.06),
        "seed": sim_kwargs.get("seed", SEED),
        "note": "所有数值为模拟参数，不对应任何真实学校、教师或学生。",
    }
    return rep


__all__ = [
    "GRADES",
    "simulate_learning_trial",
    "write_trial_tsv",
    "read_trial_file",
    "analyze_learning_trial",
    "simulate_and_analyze",
]