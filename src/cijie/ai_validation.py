"""AI 模拟教师盲评与学生小样本试测（内部预验证，不是真人外部效度）。

本模块用可复现的合成评分者/合成学生模型做两件事：
1. 模拟 3–5 位独立教师，在**不读取 CJI/GAI** 的前提下，按另一套透明特征
   给出阶段评分，检查评分者一致性、与词库阶段的一致性；
2. 模拟各学段学生作答矩阵，拟合 Rasch 1PL，检查词项难度恢复与 CJI 排序相关。

重要边界：合成评分者/学生由本项目代码生成，不是真人数据，不能替代
`docs/VALIDATION_PROTOCOL.md` 的独立评分者与学生常模；只能用于内部预验证、
流程自检和版本回归，报告中必须保留 ``synthetic_ai_validation`` 标签。
"""

from __future__ import annotations

import csv
import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .calibration import spearman
from .grade_alignment import GRADE_BANDS, GRADE_BY_CODE
from .irr import cohen_kappa, icc_2_1, krippendorff_alpha
from .psychometrics import fit_rasch
from .stages import stage_for

LABEL = "synthetic_ai_validation"
EXTERNAL_VALIDITY = False

_POS_LOAD = {
    "art": 0.05, "prep": 0.05, "conj": 0.05, "pron": 0.08, "det": 0.05,
    "aux": 0.08, "modal": 0.10, "num": 0.15, "interj": 0.15, "noun": 0.30, "adj": 0.45,
    "verb": 0.50, "adv": 0.55, "phrase": 0.75, "idiom": 0.90,
}
_REG_LOAD = {"everyday": 0.0, "daily": 0.0, "core": 0.05, "school": 0.25, "formal": 0.60, "academic": 0.95}


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _float(value: Any, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def _suffix_morph(word: str) -> float:
    for suf in ("tion", "sion", "ment", "ity", "ous", "ive", "able", "ible", "ism", "ist", "ize", "ify", "ness", "ship"):
        if word.endswith(suf) and len(word) > len(suf) + 2:
            return 1.0
    return 0.0


def independent_difficulty(row: Mapping[str, Any]) -> float:
    """独立于 CJI/GAI 的合成难度特征（0–100），用于模拟盲评者/学生题项。"""
    word = str(row.get("word", "")).strip().lower()
    zipf = _float(row.get("zipf"), 3.0)
    concrete = _float(row.get("concreteness"), 3.0)
    pos = str(row.get("pos", "")).strip().lower()
    register = str(row.get("register", "")).strip().lower()
    l2 = _float(row.get("l2_zh_load"), 25.0) / 100.0
    freq = _clip01((8.0 - zipf) / 7.0)
    abstract = _clip01((5.0 - concrete) / 4.0)
    length = _clip01((len(word) - 2) / 10.0)
    pos_load = _POS_LOAD.get(pos, 0.35)
    reg_load = _REG_LOAD.get(register, 0.35)
    score = (
        0.30 * freq
        + 0.20 * abstract
        + 0.12 * length
        + 0.12 * pos_load
        + 0.16 * reg_load
        + 0.05 * l2
        + 0.05 * _suffix_morph(word)
    )
    return round(_clip01(score) * 100.0, 2)


def _sample_stratified(rows: Sequence[Mapping[str, Any]], n: int, seed: int) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    buckets: Dict[str, List[Dict[str, Any]]] = {b.code: [] for b in GRADE_BANDS}
    for r in rows:
        code = str(r.get("grade_band", "")).strip().upper()
        if code in buckets:
            buckets[code].append(dict(r))
    for v in buckets.values():
        rng.shuffle(v)
    quotas = {b.code: n // len(GRADE_BANDS) for b in GRADE_BANDS}
    for i in range(n % len(GRADE_BANDS)):
        quotas[GRADE_BANDS[i].code] += 1
    selected: List[Dict[str, Any]] = []
    for b in GRADE_BANDS:
        take = buckets[b.code][: quotas[b.code]]
        selected.extend(take)
    if len(selected) < n:
        chosen = {str(r.get("word")) for r in selected}
        pool = [dict(r) for r in rows if str(r.get("word")) not in chosen and r.get("grade_band")]
        rng.shuffle(pool)
        selected.extend(pool[: n - len(selected)])
    selected.sort(key=lambda r: (str(r.get("grade_band", "")), str(r.get("word", ""))))
    return selected[:n]


def simulate_teacher_ratings(
    rows: Sequence[Mapping[str, Any]],
    *,
    n_words: int = 350,
    n_raters: int = 3,
    seed: int = 42,
    noise_sd: float = 3.5,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """生成合成教师盲评数据与一致性/命中率指标。"""
    if n_raters < 2:
        raise ValueError("n_raters 至少为 2")
    sampled = _sample_stratified(rows, n_words, seed)
    biases = [-2.5, 0.0, 2.5] if n_raters == 3 else [(-3.0 + 6.0 * i / max(1, n_raters - 1)) for i in range(n_raters)]
    rngs = [random.Random(seed + 1009 * (i + 1)) for i in range(n_raters)]
    records: List[Dict[str, Any]] = []
    matrix: List[List[Optional[float]]] = []
    mean_scores: List[float] = []
    cji_values: List[float] = []
    exact = adjacent = 0
    abs_errors: List[int] = []
    for row in sampled:
        base = independent_difficulty(row)
        scores: List[float] = []
        stages: List[int] = []
        for i, rng in enumerate(rngs):
            s = max(0.0, min(100.0, base + biases[i] + rng.gauss(0.0, noise_sd)))
            scores.append(round(s, 2))
            stages.append(stage_for(s).level)
        consensus = max(1, min(6, int(round(sum(stages) / len(stages)))))
        truth = int(str(row.get("stage_code", "S1")).upper().lstrip("S") or 1)
        abs_errors.append(abs(consensus - truth))
        if consensus == truth:
            exact += 1
        if abs(consensus - truth) <= 1:
            adjacent += 1
        mean_scores.append(sum(scores) / len(scores))
        cji_values.append(_float(row.get("cji"), 0.0))
        matrix.append([float(s) for s in stages])
        rec: Dict[str, Any] = {
            "word": row.get("word", ""),
            "stage_code": row.get("stage_code", ""),
            "cji": row.get("cji", ""),
            "gai": row.get("gai", ""),
            "grade_band": row.get("grade_band", ""),
            "independent_difficulty": base,
            "mean_rater_score": round(sum(scores) / len(scores), 2),
            "consensus_stage": f"S{consensus}",
        }
        for i, v in enumerate(scores, start=1):
            rec[f"rater{i}_score"] = v
            rec[f"rater{i}_stage"] = f"S{stages[i - 1]}"
        records.append(rec)
    k_alpha = krippendorff_alpha(matrix, level="ordinal")
    kappa = cohen_kappa([m[0] for m in matrix], [m[1] for m in matrix], weights="quadratic")
    icc = icc_2_1(matrix)
    metrics = {
        "n_words": len(records),
        "n_raters": n_raters,
        "noise_sd": noise_sd,
        "krippendorff_alpha_ordinal": k_alpha["alpha"],
        "cohen_kappa_quadratic_first_two": kappa["kappa"],
        "icc_2_1": icc["icc_2_1"],
        "consensus_exact_accuracy": round(exact / len(records), 4) if records else 0.0,
        "consensus_adjacent_accuracy": round(adjacent / len(records), 4) if records else 0.0,
        "mean_absolute_stage_error": round(sum(abs_errors) / len(abs_errors), 3) if abs_errors else None,
        "spearman_mean_score_vs_cji": round(spearman(mean_scores, cji_values), 4) if len(records) > 2 else None,
        "note": "合成 AI 盲评者使用独立特征（不含 CJI/GAI）并加噪声；仅用于内部预验证。",
    }
    return records, metrics


def simulate_student_pilot(
    rows: Sequence[Mapping[str, Any]],
    *,
    items_per_band: int = 6,
    students_per_band: int = 30,
    seed: int = 42,
    ability_step: float = 0.62,
) -> Tuple[List[Dict[str, Any]], List[str], Dict[str, Any], List[List[int]]]:
    """生成合成学生作答矩阵并拟合 Rasch 1PL。"""
    items = _sample_stratified(rows, items_per_band * len(GRADE_BANDS), seed + 17)
    words = [str(r["word"]) for r in items]
    rng = random.Random(seed + 31)
    true_b: Dict[str, float] = {}
    for r in items:
        score = independent_difficulty(r)
        true_b[str(r["word"])] = (score - 50.0) / 12.0 + rng.gauss(0.0, 0.20)
    center = sum(true_b.values()) / len(true_b) if true_b else 0.0
    true_b_centered = {w: b - center for w, b in true_b.items()}
    students: List[Dict[str, Any]] = []
    responses: List[List[int]] = []
    for bi, band in enumerate(GRADE_BANDS, start=1):
        for j in range(students_per_band):
            theta = -2.0 + ability_step * (bi - 1) + rng.gauss(0.0, 0.70)
            row = []
            for w in words:
                p = 1.0 / (1.0 + math.exp(-(theta - true_b[w])))
                row.append(1 if rng.random() < p else 0)
            responses.append(row)
            students.append(
                {
                    "student_id": f"AI_{band.code}_{j + 1:02d}",
                    "grade_band": band.code,
                    "theta": round(theta, 3),
                }
            )
    result = fit_rasch(responses, item_names=words)
    fitted: List[Tuple[str, float]] = [
        (name, float(b))
        for name, b in zip(result.get("item_names", words), result.get("item_difficulties", []))
        if b is not None
    ]
    cji_by_word = {str(r["word"]): _float(r.get("cji"), 0.0) for r in items}
    fitted_names = [name for name, _ in fitted]
    fitted_b = [b for _, b in fitted]
    cji_vals = [cji_by_word.get(n, 0.0) for n in fitted_names]
    true_vals = [true_b_centered.get(n, 0.0) for n in fitted_names]
    rmse = None
    if fitted_b:
        rmse = round(math.sqrt(sum((a - b) ** 2 for a, b in zip(fitted_b, true_vals)) / len(fitted_b)), 4)
    metrics = {
        "n_items": len(items),
        "n_students": len(students),
        "n_fitted_items": len(fitted),
        "converged": result.get("converged"),
        "iterations": result.get("iterations"),
        "dropped_items": [w for w in words if w not in fitted_names],
        "rasch_vs_true_b_rmse": rmse,
        "spearman_rasch_b_vs_cji": round(spearman(fitted_b, cji_vals), 4) if len(fitted_b) > 2 else None,
        "spearman_rasch_b_vs_true_b": round(spearman(fitted_b, true_vals), 4) if len(fitted_b) > 2 else None,
        "note": "合成学生按学段潜能力生成作答；仅用于内部预验证，不是真实学生常模。",
    }
    return students, words, metrics, responses


def simulate_child_review(
    rows: Sequence[Mapping[str, Any]],
    *,
    n_raters: int = 3,
    seed: int = 42,
    noise_sd: float = 0.25,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """AI 模拟“儿童适龄审查员”对 G1/G2 词做 1–5 分适龄性评审。

    这是内部预验证：评分特征独立于 CJI/GAI，不使用 child_tier 标签；
    模拟评分员不是真人教师，报告保留 synthetic 标签。
    """
    if n_raters < 2:
        raise ValueError("n_raters 至少为 2")
    adult_themes = {"work", "law", "politics", "business", "finance", "military", "economy"}
    biases = [-0.30, 0.0, 0.30] if n_raters == 3 else [(-0.35 + 0.70 * i / max(1, n_raters - 1)) for i in range(n_raters)]
    rngs = [random.Random(seed + 7919 * (i + 1)) for i in range(n_raters)]
    records: List[Dict[str, Any]] = []
    matrix: List[List[Optional[float]]] = []
    for row in rows:
        if str(row.get("grade_band", "")).strip().upper() not in {"G1", "G2"}:
            continue
        word = str(row.get("word", "")).strip().lower()
        zipf = _float(row.get("zipf"), 3.0)
        concrete = _float(row.get("concreteness"), 3.0)
        theme = str(row.get("theme", "")).strip().lower()
        base = 5.05
        base -= max(0.0, 5.0 - concrete) * 0.30
        base -= max(0.0, 4.2 - zipf) * 0.45
        base -= max(0, len(word) - 6) * 0.12
        base -= 0.40 if _suffix_morph(word) else 0.0
        base -= 0.60 if theme in adult_themes else 0.0
        base = max(1.0, min(5.0, base))
        scores = [int(max(1, min(5, round(base + biases[i] + rngs[i].gauss(0.0, noise_sd))))) for i in range(n_raters)]
        consensus = round(sum(scores) / len(scores), 2)
        matrix.append(scores)
        rec = {
            "word": word,
            "grade_band": row.get("grade_band", ""),
            "theme": theme,
            "zipf": row.get("zipf", ""),
            "concreteness": row.get("concreteness", ""),
            "consensus_score": consensus,
            "acceptable": "1" if consensus >= 4.0 else "0",
        }
        for i, v in enumerate(scores, start=1):
            rec[f"rater{i}_score"] = v
        records.append(rec)
    records.sort(key=lambda r: (float(r["consensus_score"]), r["word"]))
    scores_all = [float(r["consensus_score"]) for r in records]
    metrics = {
        "n_words": len(records),
        "n_raters": n_raters,
        "noise_sd": noise_sd,
        "mean_score": round(sum(scores_all) / len(scores_all), 3) if scores_all else None,
        "acceptable_rate": round(sum(1 for r in records if r["acceptable"] == "1") / len(records), 4) if records else None,
        "borderline_or_low_count": sum(1 for r in records if r["acceptable"] == "0"),
        "lowest_20": [{"word": r["word"], "score": r["consensus_score"]} for r in records[:20]],
        "note": "AI 模拟儿童适龄审查员（1–5 分，≥4 视为适龄），特征独立于 CJI/GAI/child_tier；分数集中在高分区，故只报告共识均分与复核排序，不把 α/ICC 当作信度证据；不是真人教师评审。",
    }
    return records, metrics


def run_ai_validation(
    lexicon_rows: Sequence[Mapping[str, Any]],
    out_dir: str | Path,
    *,
    seed: int = 42,
    n_words: int = 350,
    n_raters: int = 3,
    items_per_band: int = 6,
    students_per_band: int = 30,
) -> Dict[str, Any]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    teacher_rows, teacher_metrics = simulate_teacher_ratings(
        lexicon_rows, n_words=n_words, n_raters=n_raters, seed=seed
    )
    students, words, student_metrics, responses = simulate_student_pilot(
        lexicon_rows, items_per_band=items_per_band, students_per_band=students_per_band, seed=seed
    )
    child_rows, child_metrics = simulate_child_review(lexicon_rows, n_raters=n_raters, seed=seed)
    child_path = out / "ai_child_review.csv"
    if child_rows:
        with child_path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(child_rows[0].keys()))
            writer.writeheader()
            writer.writerows(child_rows)
    # 教师盲评 CSV
    teacher_path = out / "ai_teacher_ratings.csv"
    if teacher_rows:
        with teacher_path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(teacher_rows[0].keys()))
            writer.writeheader()
            writer.writerows(teacher_rows)
    # 学生作答 CSV（首列 group 方便后续 DIF；0=小学 G1–G3，1=中学及以上 G4–G7）
    resp_path = out / "ai_student_responses.csv"
    with resp_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["group", "student_id", "grade_band", "theta", *words])
        for s, row in zip(students, responses):
            g = 0 if s["grade_band"] in ("G1", "G2", "G3") else 1
            writer.writerow([g, s["student_id"], s["grade_band"], s["theta"], *row])
    report = {
        "framework": "AI-VALIDATION-1.0",
        "label": LABEL,
        "external_validity": EXTERNAL_VALIDITY,
        "disclaimer": "本报告全部由合成 AI 评分者/学生生成，不是真人教师盲评或真实学生常模；只能作为内部预验证与回归基准。",
        "seed": seed,
        "teacher_blind_rating": teacher_metrics,
        "child_appropriateness_review": child_metrics,
        "student_pilot": student_metrics,
        "files": ["ai_teacher_ratings.csv", "ai_child_review.csv", "ai_student_responses.csv", "ai_validation.json"],
    }
    _write_report(out, report)
    return report


def _write_report(out: Path, report: Mapping[str, Any]) -> None:
    (out / "ai_validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )