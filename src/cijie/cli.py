"""词阶 CiJie 命令行工具。

用法示例：
    python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1
    python -m cijie batch words.csv --out scored.csv --use-wordfreq --auto-annotate
    python -m cijie corpus book.txt --out freq.tsv
    python -m cijie benchmark
    python -m cijie benchmark --auto
    python -m cijie autolabel-eval
    python -m cijie validate
    python -m cijie calibrate labels.tsv
    python -m cijie fit-weights data/anchor_lexicon.tsv --use-wordfreq
    python -m cijie rasch responses.csv
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import __algorithm_version__, __version__
from .ai_validation import run_ai_validation
from .benchmark import (
    evaluate_anchor,
    evaluate_autolabel,
    format_autolabel_report,
    format_report,
    wordfreq_available,
)
from .calibration import classify_with_boundaries, midpoint_boundaries
from .corpus import build_frequency_table, write_frequency_tsv
from .external_validation import write_external_validation_report
from .feedback import write_feedback_report
from .exporters import DEFAULT_FORMATS as EXPORT_FORMATS, export_learning_pack
from .teacher_pack import DEFAULT_TEACHER_LIMIT, MAX_TEACHER_WORDS, export_teacher_pack
from .pilot import analyze_pilot, write_pilot_kit
from .review import (
    apply_responses,
    build_daily_plan,
    diagnose_state,
    init_learner_state,
    load_learner_state,
    load_response_rows,
    render_plan_markdown,
    save_learner_state,
)
from .sdk import analyze_wordlist, batch_grade, lookup_word, render_wordlist_markdown
from .api_server import create_server
from .cat_runtime_v173 import session_status as cat_session_status
from .cat_runtime_v173 import start_session as cat_start_session
from .cat_runtime_v173 import submit_answer as cat_submit_answer
from .diagnostics import (
    ablation_analysis,
    dimension_correlations,
    model_variant_analysis,
    probability_calibration_from_lexicon,
    subgroup_diagnostics,
    uncertainty_attribution,
)
from .grade_alignment import enrich_rows as enrich_grade_rows
from .grade_alignment import grade_summary, select_school_preset, SCHOOL_PRESETS
from .irr import cohen_kappa, icc_2_1, krippendorff_alpha
from .lexicon import load_anchor_lexicon, validate_graded_lexicon, validate_lexicon_file
from .materials import select_rows as select_material_rows
from .materials import write_materials as write_material_files
from .passages import build_passages
from .provenance import audit_lexicon
from .senses_phrases import content_seed_summary
from .text_profile import load_lexicon_rows, profile_text
from .profiles import PROFILES, get_profile, profile_names
from .reliability import calibrate_reliability
from .simulation import run_simulation_suite
from .psychometrics import (
    fit_rasch,
    learn_dimension_weights,
    mantel_haenszel_dif,
)
from .scoring import (
    DIMENSION_ORDER,
    analyze,
    analyze_with_uncertainty,
    estimate_uncertainty,
    format_explanation,
)
from .stages import BOUNDARIES, STAGES
from .validation import (
    bootstrap_boundary_samples,
    bootstrap_confidence_intervals,
    cross_validate_boundaries,
    nested_cross_validate,
    paired_bootstrap_comparison,
    repeated_nested_cv,
)

ANNOTATION_FIELDS = ("ipa", "zipf", "pos", "register", "concreteness", "opacity")


def _add_annotation_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--ipa", help="国际音标，如 \"kæt\"")
    p.add_argument("--zipf", type=float, help="词频 zipf 值（每十亿词频次的对数）")
    p.add_argument("--pos", help="词性：noun/verb/adj/adv/prep/conj/pron/det/aux/modal/art/num/phrase/idiom")
    p.add_argument("--register", help="语域：everyday/school/formal/academic")
    p.add_argument("--concreteness", type=float, help="具象度 1（最抽象）~ 5（最具体）")
    p.add_argument("--opacity", type=float, help="语义不透明性 0~1")


def _add_profile_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--profile",
        default="balanced",
        choices=list(profile_names()),
        help="学习者画像：balanced（默认）/ receptive（听读）/ productive（说写）",
    )


def _parse_float(value: Any, field: str) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError as exc:
        raise ValueError(f"{field} 不是数字：{value!r}") from exc


def _optional_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    s = str(value).strip()
    return s or None


def _get_wordfreq_fn():
    raise RuntimeError("v1.33 起已移除 wordfreq 兼容路径；请使用默认自有词频画像。")


def _read_table(path: Path, encoding: str) -> Tuple[List[Dict[str, str]], List[str]]:
    if not path.exists():
        raise FileNotFoundError(f"找不到输入文件：{path}")
    text = path.read_text(encoding=encoding)
    if path.suffix.lower() == ".txt":
        rows = [{"word": line.strip()} for line in text.splitlines() if line.strip()]
        return rows, ["word"]
    first_line = text.splitlines()[0] if text.strip() else ""
    delimiter = "\t" if "\t" in first_line else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    fieldnames = list(reader.fieldnames or [])
    rows = []
    for raw in reader:
        row = {(k or "").strip().lower(): (v if v is not None else "") for k, v in raw.items()}
        rows.append(row)
    return rows, [f.strip().lower() for f in fieldnames]


def _analyze_row(
    raw: Dict[str, str],
    zipf_fn,
    *,
    auto_annotate: bool = False,
    profile: str = "balanced",
    use_manual: bool = True,
) -> Dict[str, Any]:
    word = str(raw.get("word", "")).strip()
    if not word:
        raise ValueError("空词条")
    zipf = _parse_float(raw.get("zipf"), "zipf") if use_manual else None
    if zipf is None and zipf_fn is not None:
        zipf = zipf_fn(word)
    if use_manual:
        return analyze(
            word,
            ipa=_optional_str(raw.get("ipa")),
            zipf=zipf,
            pos=_optional_str(raw.get("pos")),
            register=_optional_str(raw.get("register")),
            concreteness=_parse_float(raw.get("concreteness"), "concreteness"),
            opacity=_parse_float(raw.get("opacity"), "opacity"),
            auto_annotate=auto_annotate,
            profile=profile,
            lemma=_optional_str(raw.get("lemma")),
            sense=_optional_str(raw.get("sense")),
        )
    return analyze(word, zipf=zipf, auto_annotate=True, profile=profile)


def cmd_score(args: argparse.Namespace) -> int:
    common = dict(
        ipa=args.ipa,
        zipf=args.zipf,
        pos=args.pos,
        register=args.register,
        concreteness=args.concreteness,
        opacity=args.opacity,
        auto_annotate=args.auto_annotate,
        profile=args.profile,
        lemma=args.lemma,
        sense=args.sense,
    )
    try:
        if args.interval:
            result = analyze_with_uncertainty(
                args.word,
                n_samples=args.samples,
                seed=42,
                calibrate_probabilities=bool(args.calibrate_probabilities),
                **common,
            )
        else:
            result = analyze(args.word, **common)
        if args.decompose_uncertainty:
            result["uncertainty_decomposition"] = uncertainty_attribution(
                result, n_samples=args.samples, seed=42
            )
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_explanation(result))
        if result.get("uncertainty_decomposition"):
            ud = result["uncertainty_decomposition"]
            shares = ud["variance_share"]
            print(
                "不确定性来源："
                + "，".join(f"{k}={v * 100:.1f}%" for k, v in shares.items())
            )
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    try:
        rows, fieldnames = _read_table(in_path, args.encoding)
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if rows and "word" not in rows[0] and "word" not in fieldnames:
        print("错误：输入文件缺少 word 列（.txt 文件则每行一个单词）", file=sys.stderr)
        return 2

    zipf_fn = None
    if args.use_wordfreq:
        try:
            zipf_fn = _get_wordfreq_fn()
        except RuntimeError as exc:
            print(f"错误：{exc}", file=sys.stderr)
            return 2

    out_fields = list(fieldnames) if fieldnames else ["word"]
    extra = [
        "cji",
        "stage_code",
        "stage_name_zh",
        "profile",
        "evidence_ratio",
        "confidence",
        "auto_annotated",
        "cji_low",
        "cji_high",
        "stage_probability",
        "stage_probability_raw",
        "probability_model",
        "lemma",
        "sense",
        *[f"score_{k}" for k in DIMENSION_ORDER],
        "error",
    ]
    for e in extra:
        if e not in out_fields:
            out_fields.append(e)

    out_rows: List[Dict[str, Any]] = []
    for raw in rows:
        word = str(raw.get("word", "")).strip()
        out: Dict[str, Any] = {k: raw.get(k, "") for k in (fieldnames or ["word"])}
        out.update({e: "" for e in extra})
        if not word:
            out["error"] = "空词条"
            out_rows.append(out)
            continue
        try:
            result = _analyze_row(
                raw,
                zipf_fn,
                auto_annotate=args.auto_annotate,
                profile=args.profile,
                use_manual=True,
            )
            out["cji"] = result["cji"]
            out["stage_code"] = result["stage"]["code"]
            out["stage_name_zh"] = result["stage"]["name_zh"]
            out["profile"] = result["profile"]
            out["evidence_ratio"] = result["evidence_ratio"]
            out["confidence"] = result["confidence"]
            out["auto_annotated"] = ",".join(
                k for k, v in result.get("auto_annotated", {}).items() if v
            )
            out["lemma"] = result.get("lemma") or ""
            out["sense"] = result.get("sense") or ""
            if args.interval:
                result["uncertainty"] = estimate_uncertainty(
                    result,
                    n_samples=args.samples,
                    seed=42,
                    calibrate_probabilities=bool(args.calibrate_probabilities),
                )
                u = result["uncertainty"]
                out["cji_low"] = u["low"]
                out["cji_high"] = u["high"]
                out["stage_probability"] = ",".join(
                    f"{k}:{v:.2f}" for k, v in u["stage_probability"].items()
                )
                out["probability_model"] = u.get("probability_model", "raw_monte_carlo_sensitivity")
                if "stage_probability_raw" in u:
                    out["stage_probability_raw"] = ",".join(
                        f"{k}:{v:.2f}" for k, v in u["stage_probability_raw"].items()
                    )
            for k in DIMENSION_ORDER:
                d = result["dimensions"][k]
                out[f"score_{k}"] = d["score"] if d["available"] else ""
        except ValueError as exc:
            out["error"] = str(exc)
        out_rows.append(out)

    out_path = Path(args.out) if args.out else in_path.with_name(in_path.stem + "_scored.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=out_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(out_rows)

    ok = sum(1 for r in out_rows if r.get("cji") != "" and r.get("error") in ("", None))
    errors = len(out_rows) - ok
    print(f"已处理 {len(out_rows)} 行，成功 {ok} 行，失败 {errors} 行")
    print(f"结果文件：{out_path}")
    return 0 if errors == 0 or not args.strict else 1


def cmd_corpus(args: argparse.Namespace) -> int:
    texts = []
    for f in args.inputs:
        p = Path(f)
        if not p.exists():
            print(f"错误：找不到文件 {p}", file=sys.stderr)
            return 2
        texts.append(p.read_text(encoding=args.encoding))
    rows = build_frequency_table(texts, min_count=args.min_count)
    if not rows:
        print("错误：语料中没有可统计的英文单词", file=sys.stderr)
        return 2
    out_path = Path(args.out) if args.out else Path("frequency.tsv")
    n = write_frequency_tsv(rows, str(out_path))
    print(f"已写入 {n} 个词条：{out_path}")
    print("高频 Top 10：")
    for r in rows[:10]:
        print(f"  {r['word']:<15s} count={r['count']:<5d} zipf={r['zipf']:.2f}")
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    try:
        result = evaluate_anchor(
            lexicon_path=args.data,
            use_wordfreq=(False if args.no_wordfreq else None),
            auto_annotate=bool(args.auto),
            profile=args.profile,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_report(result))
    if getattr(args, "out", None):
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def cmd_autolabel_eval(args: argparse.Namespace) -> int:
    try:
        result = evaluate_autolabel(
            lexicon_path=args.data,
            use_wordfreq=(False if args.no_wordfreq else None),
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_autolabel_report(result))
    if getattr(args, "out", None):
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        base = evaluate_anchor(
            lexicon_path=args.data,
            use_wordfreq=(False if args.no_wordfreq else None),
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    items = base["items"]
    levels = [int(it["expect_level"]) for it in items]
    scores = [float(it["cji"]) for it in items]
    try:
        cv = cross_validate_boundaries(levels, scores, k=args.folds, seed=args.seed)
        boot = bootstrap_confidence_intervals(
            levels, scores, BOUNDARIES, n_boot=args.bootstrap, seed=args.seed
        )
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2

    out = {
        "n": base["n"],
        "mode": base["mode"],
        "frequency_source": base.get("frequency_source"),
        "wordfreq_used": base["wordfreq_used"],
        "in_sample": {
            "spearman_rho": base["spearman_rho"],
            "exact_accuracy": base["exact_accuracy"],
            "adjacent_accuracy": base["adjacent_accuracy"],
        },
        "cross_validation": cv,
        "bootstrap": boot,
        "note": "交叉验证每折仅用训练折重拟合边界；bootstrap 使用当前冻结边界评估固定分数。",
    }
    freq_src = base.get("frequency_source") or ("wordfreq" if base.get("wordfreq_used") else "none")
    if args.nested:
        if freq_src == "none":
            print("错误：--nested 需要词频维度，请勿同时使用 --no-wordfreq", file=sys.stderr)
            return 2
        try:
            if freq_src == "wordfreq":
                zipf_fn = _get_wordfreq_fn()
            else:
                from .frequency import own_zipf_provider

                zipf_fn = own_zipf_provider(args.data)
            entries = load_anchor_lexicon(args.data)
            recs = []
            for e in entries:
                _z = zipf_fn(e.word)
                res = analyze(e.word, **e.to_kwargs(), zipf=1.0 if _z is None else _z)
                recs.append(
                    {
                        "expect_level": int(e.expect_stage[1]),
                        "dim_scores": {
                            k: res["dimensions"][k]["score"] for k in DIMENSION_ORDER
                        },
                        "reliability": {
                            k: res["dimensions"][k]["reliability"] for k in DIMENSION_ORDER
                        },
                    }
                )
            if args.repeats > 1:
                out["repeated_nested_cv"] = repeated_nested_cv(
                    recs,
                    repeats=args.repeats,
                    k=args.folds,
                    ridge=args.ridge,
                    seed=args.seed,
                    n_boot=min(200, args.bootstrap),
                )
            out["nested_cv"] = nested_cross_validate(
                recs,
                k=args.folds,
                ridge=args.ridge,
                seed=args.seed,
                n_boot=min(500, args.bootstrap),
            )
        except Exception as exc:
            print(f"错误：{exc}", file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("词阶 CiJie · 验证报告（分层 K 折 + Bootstrap）")
        print(
            f"样本量：{out['n']}　模式：{'自动' if out['mode'] == 'auto' else '手动'}　"
            f"词频：{ {'wordfreq': 'wordfreq', 'none': '未启用'}.get(freq_src, 'CiJie 自有词频画像') }"
        )
        print(
            f"样本内：ρ={out['in_sample']['spearman_rho']:.3f}，"
            f"精确={out['in_sample']['exact_accuracy'] * 100:.1f}%，"
            f"相邻={out['in_sample']['adjacent_accuracy'] * 100:.1f}%"
        )
        print(
            f"{cv['k']} 折交叉验证（重拟合边界）："
            f"精确={cv['mean_exact'] * 100:.1f}%±{cv['sd_exact'] * 100:.1f}，"
            f"相邻={cv['mean_adjacent'] * 100:.1f}%±{cv['sd_adjacent'] * 100:.1f}"
        )
        print(
            f"  （留出折合并后：精确={cv['pooled_exact_accuracy'] * 100:.1f}%，"
            f"相邻={cv['pooled_adjacent_accuracy'] * 100:.1f}%）"
        )
        b = boot
        print(
            f"Bootstrap 95% CI（{b['n_boot']} 次）："
            f"ρ [{b['spearman']['low']:.3f}, {b['spearman']['high']:.3f}]，"
            f"精确 [{b['exact_accuracy']['low'] * 100:.1f}%, {b['exact_accuracy']['high'] * 100:.1f}%]，"
            f"相邻 [{b['adjacent_accuracy']['low'] * 100:.1f}%, {b['adjacent_accuracy']['high'] * 100:.1f}%]"
        )
        print("说明：" + out["note"])
        if "nested_cv" in out:
            nc = out["nested_cv"]
            print(
                f"嵌套 {nc['k']} 折（训练折内重学权重+选 λ+拟合边界）："
                f"精确={nc['nested']['mean_exact'] * 100:.1f}%±{nc['nested']['sd_exact'] * 100:.1f}，"
                f"相邻={nc['nested']['mean_adjacent'] * 100:.1f}%±{nc['nested']['sd_adjacent'] * 100:.1f}"
            )
            print(
                f"  对照（先验权重+固定 λ=0.25，仅重拟合边界）："
                f"精确={nc['fixed_prior']['mean_exact'] * 100:.1f}%，"
                f"相邻={nc['fixed_prior']['mean_adjacent'] * 100:.1f}%；"
                f"嵌套增益 Δ精确={nc['delta_pooled_exact'] * 100:+.1f} 个百分点"
            )
            pb = nc.get("paired_bootstrap", {}).get("exact_accuracy")
            if pb:
                print(
                    f"  配对 Bootstrap（嵌套−对照，95% CI）："
                    f"Δ精确 [{pb['diff_low'] * 100:+.1f}, {pb['diff_high'] * 100:+.1f}] 个百分点，"
                    f"双侧 p={pb['p_two_sided']:.3f}"
                )
            if "repeated_nested_cv" in out:
                rc = out["repeated_nested_cv"]["summary"]
                print(
                    f"  重复嵌套 CV（{out['repeated_nested_cv']['repeats']} 次）："
                    f"嵌套精确 {rc['nested_pooled_exact']['mean'] * 100:.1f}%±{rc['nested_pooled_exact']['sd'] * 100:.1f}，"
                    f"对照 {rc['fixed_pooled_exact']['mean'] * 100:.1f}%±{rc['fixed_pooled_exact']['sd'] * 100:.1f}"
                )
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入：{args.out}")
    return 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    try:
        rows, _ = _read_table(in_path, args.encoding)
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    zipf_fn = None
    if args.use_wordfreq:
        try:
            zipf_fn = _get_wordfreq_fn()
        except RuntimeError as exc:
            print(f"错误：{exc}", file=sys.stderr)
            return 2

    scores_by_stage: Dict[int, List[float]] = {i: [] for i in range(1, 7)}
    records = []
    skipped = 0
    for raw in rows:
        word = str(raw.get("word", "")).strip()
        stage_raw = str(raw.get("expect_stage", raw.get("stage", ""))).strip().upper()
        if not word or not stage_raw:
            skipped += 1
            continue
        try:
            level = int(stage_raw.lstrip("S"))
            if not 1 <= level <= 6:
                raise ValueError
        except ValueError:
            skipped += 1
            continue
        try:
            res = _analyze_row(raw, zipf_fn, profile="balanced", use_manual=True)
        except ValueError:
            skipped += 1
            continue
        scores_by_stage[level].append(res["cji"])
        records.append((level, res["cji"]))

    missing = [k for k, v in scores_by_stage.items() if not v]
    if missing:
        print(f"错误：以下阶段没有可用样本：{missing}（跳过 {skipped} 行）", file=sys.stderr)
        return 2
    boundaries = midpoint_boundaries(scores_by_stage)
    exact = sum(
        1 for lv, cji in records if classify_with_boundaries(cji, boundaries) == lv
    )
    result = {
        "n": len(records),
        "skipped": skipped,
        "boundaries": boundaries,
        "in_sample_exact_accuracy": round(exact / len(records), 4),
        "stage_counts": {f"S{k}": len(v) for k, v in scores_by_stage.items()},
        "note": "样本内阈值；请用 validate 子命令查看交叉验证结果。",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"已写入：{args.out}")
    return 0


def cmd_fit_weights(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    try:
        rows, _ = _read_table(in_path, args.encoding)
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    zipf_fn = None
    if args.use_wordfreq:
        try:
            zipf_fn = _get_wordfreq_fn()
        except RuntimeError as exc:
            print(f"错误：{exc}", file=sys.stderr)
            return 2

    records: List[Dict[str, Any]] = []
    skipped = 0
    for raw in rows:
        stage_raw = str(raw.get("expect_stage", raw.get("stage", ""))).strip().upper()
        try:
            level = int(stage_raw.lstrip("S"))
            if not 1 <= level <= 6:
                raise ValueError
            res = _analyze_row(raw, zipf_fn, profile="balanced", use_manual=True)
        except ValueError:
            skipped += 1
            continue
        dim_scores = {
            k: (res["dimensions"][k]["score"] if res["dimensions"][k]["available"] else None)
            for k in DIMENSION_ORDER
        }
        if any(v is None for v in dim_scores.values()):
            skipped += 1
            continue
        records.append(
            {"word": str(raw.get("word", "")).strip(), "expect_level": level, "dim_scores": dim_scores}
        )
    try:
        result = learn_dimension_weights(records, ridge=args.ridge)
    except ValueError as exc:
        print(f"错误：{exc}（已跳过 {skipped} 行）", file=sys.stderr)
        return 2
    result["skipped"] = skipped
    result["note"] = "数据驱动权重仅用于对照/研究，默认先验权重不随单次拟合自动替换。"
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_rasch(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    if not in_path.exists():
        print(f"错误：找不到输入文件 {in_path}", file=sys.stderr)
        return 2
    text = in_path.read_text(encoding=args.encoding)
    reader = csv.reader(io.StringIO(text))
    all_rows = [r for r in reader if any(cell.strip() for cell in r)]
    if len(all_rows) < 2:
        print("错误：Rasch 输入需要表头行 + 至少一行作答数据", file=sys.stderr)
        return 2
    header = [h.strip() for h in all_rows[0]]
    responses: List[List[Optional[int]]] = []
    for r in all_rows[1:]:
        row: List[Optional[int]] = []
        for idx in range(len(header)):
            cell = r[idx].strip() if idx < len(r) else ""
            if cell in ("", "NA", "na", "null", "None", "-"):
                row.append(None)
            else:
                try:
                    v = int(float(cell))
                except ValueError:
                    print(f"错误：无法解析作答值 {cell!r}", file=sys.stderr)
                    return 2
                row.append(v)
        responses.append(row)
    try:
        result = fit_rasch(responses, item_names=header)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Rasch 1PL 拟合结果（b 越高越难，θ 越高能力越强，均中心化为均值 0）：")
        print(f"  收敛：{result['converged']}（{result['iterations']} 轮）")
        print("  题项难度 b：")
        pairs = [
            (name, b) for name, b in zip(result["item_names"], result["item_difficulties"]) if b is not None
        ]
        for name, b in sorted(pairs, key=lambda x: x[1], reverse=True):
            print(f"    {name:<14s} {b:+.3f}")
        if result["dropped_items"]:
            print("  剔除题项（全对/全错/无区分度）：" + ", ".join(result["dropped_items"]))
        print(f"  有效被试：{len(result['active_persons'])}/{len(result['person_names'])}")
    return 0


def cmd_check_lexicon(args: argparse.Namespace) -> int:
    result = validate_lexicon_file(args.path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"词表检查：{result['file']}")
        print(f"  行数：{result.get('n_rows', 0)}，阶段分布：{result.get('stage_counts', {})}")
        print(f"  结果：{'通过' if result['ok'] else '未通过'}（错误 {len(result['errors'])}，警告 {len(result['warnings'])}）")
        for e in result["errors"]:
            print("  [错误] " + e)
        for w in result["warnings"]:
            print("  [警告] " + w)
    return 0 if result["ok"] else 1


def cmd_check_graded_lexicon(args: argparse.Namespace) -> int:
    result = validate_graded_lexicon(args.path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"分级词库检查：{result['file']}")
        print(
            f"  行数：{result.get('n_rows', 0)}，阶段分布：{result.get('stage_counts', {})}，"
            f"置信度分布：{result.get('confidence_counts', {})}"
        )
        print(
            f"  结果：{'通过' if result['ok'] else '未通过'}"
            f"（错误 {len(result['errors'])}，警告 {len(result['warnings'])}）"
        )
        for e in result["errors"]:
            print("  [错误] " + e)
        for w in result["warnings"][:10]:
            print("  [警告] " + w)
        if len(result["warnings"]) > 10:
            print(f"  ... 其余 {len(result['warnings']) - 10} 条警告省略")
    return 0 if result["ok"] else 1


def cmd_irr(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    if not in_path.exists():
        print(f"错误：找不到输入文件 {in_path}", file=sys.stderr)
        return 2
    text = in_path.read_text(encoding=args.encoding)
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if len(rows) < 3:
        print("错误：ratings CSV 需要表头 + 至少 2 个被评对象", file=sys.stderr)
        return 2
    raters = [c.strip() for c in rows[0][1:]]
    if len(raters) < 2:
        print("错误：至少需要 2 名评分者", file=sys.stderr)
        return 2
    matrix = []
    all_numeric = True
    for r in rows[1:]:
        row = []
        for idx in range(len(raters)):
            cell = r[idx + 1].strip() if idx + 1 < len(r) else ""
            if cell == "":
                row.append(None)
            else:
                try:
                    row.append(float(cell))
                except ValueError:
                    row.append(cell)
                    all_numeric = False
        matrix.append(row)
    try:
        alpha = krippendorff_alpha(matrix, level=args.level)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    col0 = [row[0] for row in matrix]
    col1 = [row[1] for row in matrix]
    try:
        kappa = cohen_kappa(col0, col1, weights="quadratic" if all_numeric else "nominal")
    except ValueError:
        kappa = None
    icc = icc_2_1(matrix) if all_numeric else None
    out = {
        "n_units": len(matrix),
        "raters": raters,
        "krippendorff": alpha,
        "cohen_kappa_first_two": kappa,
        "icc_2_1": icc,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_dif(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    if not in_path.exists():
        print(f"错误：找不到输入文件 {in_path}", file=sys.stderr)
        return 2
    text = in_path.read_text(encoding=args.encoding)
    all_rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if len(all_rows) < 3:
        print("错误：DIF CSV 需要表头 + 至少 2 行数据", file=sys.stderr)
        return 2
    header = [h.strip() for h in all_rows[0]]
    if not header or header[0].lower() not in ("group", "l1", "cohort"):
        print("错误：第一列必须是分组列 group（0=参照组，1=焦点组）", file=sys.stderr)
        return 2
    groups = []
    responses = []
    for r in all_rows[1:]:
        try:
            groups.append(int(float(r[0])))
        except (IndexError, ValueError):
            print("错误：分组列只能为 0 或 1", file=sys.stderr)
            return 2
        row = []
        for idx in range(1, len(header)):
            cell = r[idx].strip() if idx < len(r) else ""
            if cell in ("", "NA", "na", "null", "None", "-"):
                row.append(None)
            else:
                try:
                    row.append(int(float(cell)))
                except ValueError:
                    print(f"错误：无法解析作答值 {cell!r}", file=sys.stderr)
                    return 2
        responses.append(row)
    try:
        res = mantel_haenszel_dif(responses, groups)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    item_names = header[1:]
    for item, name in zip(res["items"], item_names):
        item["item"] = name
    res["items"] = [
        {"item": it["item"], **{k: v for k, v in it.items() if k != "item"}}
        for it in res["items"]
    ]
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_calibrate_reliability(args: argparse.Namespace) -> int:
    try:
        result = calibrate_reliability(
            args.data,
            use_wordfreq=(False if args.no_wordfreq else None),
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("词阶 CiJie · 经验可靠性校准（作者锚点，非独立评分者）")
        est = result["estimates"]
        for key in ("P_spelling", "C_auto", "X_auto", "M_heuristic"):
            item = est[key]
            val = item.get("estimate")
            method = item.get("method") or result.get("method")
            print(f"  {key}: {val}（{method}，n={item.get('n')}）")
        print(
            f"  自动词性：覆盖 {est['pos_auto']['coverage']}，覆盖内准确率 {est['pos_auto']['accuracy']}"
        )
        print(
            f"  自动语域：覆盖 {est['register_auto']['coverage']}，覆盖内准确率 {est['register_auto']['accuracy']}"
        )
    if args.out:
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入：{args.out}")
    return 0


def _diagnostic_records(data_path: Optional[str], use_wordfreq: Optional[bool]) -> list:
    from .benchmark import _resolve_zipf_provider

    zipf_fn, _source = _resolve_zipf_provider(use_wordfreq)
    entries = load_anchor_lexicon(data_path)
    recs = []
    for e in entries:
        kwargs = e.to_kwargs()
        if zipf_fn is not None:
            kwargs["zipf"] = zipf_fn(e.word)
        res = analyze(e.word, **kwargs)
        recs.append(
            {
                "word": e.word,
                "expect_level": int(e.expect_stage[1]),
                "pred_level": int(res["stage"]["level"]),
                "cji": float(res["cji"]),
                "length": len(e.word),
                "zipf": kwargs.get("zipf"),
                "dim_scores": {k: res["dimensions"][k]["score"] for k in DIMENSION_ORDER},
                "reliability": {k: res["dimensions"][k]["reliability"] for k in DIMENSION_ORDER},
            }
        )
    return recs


def cmd_diagnostics(args: argparse.Namespace) -> int:
    try:
        use_flag: Optional[bool] = False if args.no_wordfreq else None
        if getattr(args, "use_wordfreq", False) and not args.no_wordfreq:
            if not wordfreq_available():
                print("错误：指定了 --use-wordfreq，但当前环境未安装 wordfreq", file=sys.stderr)
                return 2
            use_flag = True
        recs = _diagnostic_records(args.data, use_flag)
        freq_src = "wordfreq" if use_flag is True else ("none" if use_flag is False else "own_lexicon")
        out = {
            "algorithm_version": __algorithm_version__,
            "n": len(recs),
            "frequency_source": freq_src,
            "wordfreq_used": use_flag is True,
            "dimension_structure": dimension_correlations(recs),
            "ablation": ablation_analysis(recs, n_boot=args.bootstrap, seed=args.seed),
            "model_variants": model_variant_analysis(
                recs, n_boot=args.bootstrap, seed=args.seed
            ),
            "subgroup_fairness": subgroup_diagnostics(recs),
        }
        if not args.no_probability:
            out["stage_probability_calibration"] = probability_calibration_from_lexicon(
                args.data,
                use_wordfreq=use_flag,
                n_samples=args.prob_samples,
                seed=args.seed,
                limit=args.limit,
            )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("词阶 CiJie · 维度结构诊断")
        print("  VIF：" + "，".join(f"{k}={v}" for k, v in out["dimension_structure"]["vif"].items()))
        full = out["ablation"]["full"]
        print(
            f"  完整模型：ρ={full['spearman_rho']:.3f}，精确={full['exact_accuracy'] * 100:.1f}%，"
            f"相邻={full['adjacent_accuracy'] * 100:.1f}%"
        )
        for d, item in out["ablation"]["ablation"].items():
            dm = item["dropped_metrics"]
            print(
                f"  去掉 {d}：精确={dm['exact_accuracy'] * 100:.1f}%（Δ={item['delta_exact_full_minus_dropped'] * 100:+.1f}pp，"
                f"95%CI [{item['exact_diff_ci'][0] * 100:+.1f}, {item['exact_diff_ci'][1] * 100:+.1f}]，p={item['exact_p_two_sided']:.3f}）"
            )
        print("  影子结构实验（冻结边界不变）：")
        for name, item in out["model_variants"]["variants"].items():
            m = item["metrics"]
            ci = item.get("exact_diff_ci")
            ci_txt = (
                f"，Δ精确 95%CI [{ci[0] * 100:+.1f}, {ci[1] * 100:+.1f}]"
                if ci
                else ""
            )
            print(
                f"    {name}：精确={m['exact_accuracy'] * 100:.1f}%，相邻={m['adjacent_accuracy'] * 100:.1f}%，"
                f"ρ={m['spearman_rho']:.3f}{ci_txt}"
            )
        sf = out["subgroup_fairness"]
        gap_txt = "，".join(
            f"{k}={v * 100:.1f}pp" if v is not None else f"{k}=NA"
            for k, v in sf["exact_accuracy_gap"].items()
        )
        print(f"  分组公平性差距（精确命中）：{gap_txt}")
        if "stage_probability_calibration" in out:
            pc = out["stage_probability_calibration"]
            print(
                f"  阶段概率校准：Brier={pc['multiclass_brier']}，ECE={pc['top_label_ece']}，"
                f"top-1 准确={pc['top_label_accuracy'] * 100:.1f}%"
            )
            if "calibrated_oof" in pc:
                co = pc["calibrated_oof"]
                print(
                    f"  折外校准后：Brier={co['multiclass_brier']}，ECE={co['top_label_ece']}，"
                    f"log loss={co['log_loss']}"
                )
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入：{args.out}")
    return 0


def cmd_simulate(args: argparse.Namespace) -> int:
    try:
        out = run_simulation_suite(
            reps=args.reps,
            rasch_persons=args.persons,
            rasch_items=args.items,
            seed=args.seed,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("词阶 CiJie · 统计工具蒙特卡洛自检（合成数据，非真实效度）")
        r = out["rasch"]
        print(
            f"  Rasch：收敛 {r['converged_reps']}/{r['n_reps']}，难度相关={r['mean_difficulty_rho']}，"
            f"RMSE={r['mean_difficulty_rmse']}，SE 95%覆盖率={r['ci95_coverage']}，"
            f"Infit={r['mean_item_infit']}，分离信度={r['mean_item_separation_reliability']}"
        )
        print(
            f"  DIF 零效应：C 类误报率={out['dif_null']['false_or_true_positive_rate_any_C']}；"
            f"1.2 logit 信号：目标题 C 类检出率={out['dif_signal']['target_item_C_rate']}"
        )
        print(
            f"  Bradley–Terry：CI 覆盖率={out['bt']['ci95_coverage']}，能力 RMSE={out['bt']['ability_rmse']}"
        )
        print(
            f"  IRR：ICC(2,1) 均值={out['irr']['mean_icc_2_1']}，Krippendorff α 均值={out['irr']['mean_krippendorff_alpha_ordinal']}"
        )
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入：{args.out}")
    return 0


def _read_cat_state(path: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到 CAT 会话文件：{p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _write_cat_state(path: str, state: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"state": state}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _print_cat_question(q: Optional[Dict[str, Any]]) -> None:
    if not q:
        print("本轮测评已结束。")
        return
    print(f"\n题目：{q['prompt']}（{q['grade_band']}）")
    for i, opt in enumerate(q["options"], 1):
        print(f"  {i}. {opt}")


def cmd_cat_start(args: argparse.Namespace) -> int:
    try:
        out = cat_start_session(
            max_items=args.max_items, min_items=args.min_items,
            se_target=args.se_target, seed=args.seed, bank_size=args.bank_size,
        )
        _write_cat_state(args.state, out["state"])
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    payload = {"session_id": out["state"]["session_id"], "question": out["question"], "summary": out["summary"]}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"CAT 原型会话已创建：{payload['session_id']}（状态文件 {args.state}）")
        print("注意：题项参数为模拟值（synthetic=true / real_evidence=false），不作高利害决策。")
        _print_cat_question(out["question"])
        print(f"请用 `cijie cat answer --state \"{args.state}\" --choice <1-4>` 作答。")
    return 0


def cmd_cat_answer(args: argparse.Namespace) -> int:
    try:
        raw = _read_cat_state(args.state)
        state = raw["state"] if "state" in raw else raw
        cur = state.get("current_item_id")
        if args.item and cur and args.item.strip().lower() != cur.lower():
            raise ValueError(f"当前题目是 {cur}，不是 {args.item}")
        out = cat_submit_answer(state, str(cur or ""), int(args.choice) - 1)
        _write_cat_state(args.state, out["state"])
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        payload = {k: out[k] for k in ("feedback", "question", "summary", "result") if k in out}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        fb = out["feedback"]
        print(f"反馈：{'正确' if fb['correct'] else '未答对'}；正确答案是 {fb['correct_index'] + 1}. {fb['correct_meaning']}")
        if out.get("result"):
            r = out["result"]
            print(f"\n本轮结束（{r['stop_reason']}）：完成 {r['n_items']} 题，theta={r['theta']}，se={r['se']}")
            print("说明：theta 仅为模拟参数下的原型估计，不是真实常模分数；不作高利害决策。")
        else:
            _print_cat_question(out.get("question"))
            print(f"当前 theta={out['summary']['theta']}，se={out['summary']['se']}；继续用 `cijie cat answer --state \"{args.state}\" --choice <1-4>` 作答。")
    return 0


def cmd_cat_status(args: argparse.Namespace) -> int:
    try:
        raw = _read_cat_state(args.state)
        state = raw["state"] if "state" in raw else raw
        out = cat_session_status(state)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        s = out["summary"]
        print(f"会话 {s['session_id']}：已答 {s['answered']}/{s['max_items']}；theta={s['theta']}，se={s['se']}；状态={'已完成' if s['completed'] else '进行中'}")
        _print_cat_question(out.get("question"))
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    words = ["cat", "rabbit", "library", "environment", "ambiguous", "ubiquitous"]
    print(f"词阶 CiJie v{__version__}（{__algorithm_version__}）零标注基线演示")
    print(f"默认画像：balanced；边界：{list(BOUNDARIES)}；可选画像：{', '.join(profile_names())}")
    print("")
    print(f"{'单词':<14s}{'CJI':>7s}  {'阶段':<4s}{'置信度':<5s} 阶段名")
    for w in words:
        r = analyze(w)
        print(
            f"{w:<14s}{r['cji']:>7.1f}  {r['stage']['code']:<6s}{r['confidence']:<6s} "
            f"{r['stage']['name_zh']}"
        )
    print("")
    print("提示：使用 `python -m cijie score <word> --json` 查看六维分解与可靠性折减。")
    return 0


def cmd_grade_map(args: argparse.Namespace) -> int:
    quotas = None
    if getattr(args, "quotas", None):
        try:
            quotas = [int(x.strip()) for x in args.quotas.split(",")]
        except ValueError:
            print("错误：--quotas 需要 7 个逗号分隔的非负整数", file=sys.stderr)
            return 2
    try:
        rows = load_lexicon_rows(args.input)
        if not rows:
            print("错误：输入词库为空", file=sys.stderr)
            return 2
        enriched = enrich_grade_rows(rows, quotas=quotas)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    existing = list(rows[0].keys())
    extra = [
        "gai", "gai_ease", "gai_missing", "grade_band", "grade_band_zh",
        "grade_band_en", "grade_span", "grade_rank", "l2_zh_load", "theme",
        "content_flag", "lemma_id", "level", "level_label_zh", "level_label_en",
        "lemma", "pos_secondary", "child_eligible", "child_tier", "child_score",
    ]
    fieldnames = existing + [c for c in extra if c not in existing]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(enriched)
    summary = grade_summary(enriched)
    summary["package_version"] = __version__
    summary["input"] = str(args.input)
    summary["output"] = str(out_path)
    if args.summary:
        sp = Path(args.summary)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"已生成学段对齐词库：{out_path}")
        print(f"词条数：{summary['n_words']}，学段分布：{summary['grade_counts']}")
        print(f"GAI 范围：{summary['gai_min']}–{summary['gai_max']}（均值 {summary['gai_mean']}）")
        if args.summary:
            print(f"摘要：{args.summary}")
    return 0


def cmd_school_presets(args: argparse.Namespace) -> int:
    try:
        rows = load_lexicon_rows(args.input)
        names = [args.preset] if args.preset else list(SCHOOL_PRESETS)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        summary = {}
        for name in names:
            if name not in SCHOOL_PRESETS:
                print(f"错误：未知学段预设 {name!r}", file=sys.stderr)
                return 2
            selected = select_school_preset(rows, name)
            path = out_dir / f"{name}.tsv"
            if selected:
                with path.open("w", encoding="utf-8-sig", newline="") as fh:
                    writer = csv.DictWriter(fh, fieldnames=list(selected[0].keys()), delimiter="\t")
                    writer.writeheader()
                    writer.writerows(selected)
            summary[name] = {
                "label": SCHOOL_PRESETS[name]["label"],
                "target": SCHOOL_PRESETS[name]["target"],
                "selected": len(selected),
                "file": str(path),
            }
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def cmd_make_materials(args: argparse.Namespace) -> int:
    try:
        rows = load_lexicon_rows(args.input)
        words = [w.strip() for w in args.words.split(",") if w.strip()] if args.words else None
        selected = select_material_rows(
            rows,
            band=args.band,
            theme=args.theme,
            words=words,
            limit=args.limit,
            exclude_flagged=bool(getattr(args, "exclude_flagged", False)),
            exclude_espeak=bool(getattr(args, "exclude_espeak", False)),
        )
        if not selected:
            print("错误：没有匹配的词条，请检查 --band / --theme / --words / --input", file=sys.stderr)
            return 2
        manifest = write_material_files(
            selected,
            args.out,
            band=args.band,
            theme=args.theme,
            title=args.title,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        print(f"已生成 {manifest['n_words']} 词学习资料：{args.out}")
        print("文件：" + "、".join(manifest["files"]))
        print("质检：" + ("通过" if manifest["checks"]["ok"] else "未通过"))
        if not manifest["checks"]["ok"]:
            for e in manifest["checks"]["errors"]:
                print("  [错误] " + e)
            return 1
    return 0


def cmd_profile_text(args: argparse.Namespace) -> int:
    try:
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"错误：找不到文件 {in_path}", file=sys.stderr)
            return 2
        text = in_path.read_text(encoding=args.encoding)
        rows = load_lexicon_rows(args.lexicon)
        result = profile_text(
            text, rows, known_band=args.known_band, known_stage=args.known_stage
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"文本画像：{args.input}")
        print(
            f"  词元 {result['n_tokens']}（不同词 {result['n_unique_tokens']}），"
            f"词库覆盖 {result['lexicon_coverage'] * 100:.1f}%，平均 CJI {result['mean_cji']}"
        )
        print(f"  主导阶段：{result['dominant_stage']}，平均阶段：{result['mean_stage_level']}")
        print("  阶段占比：" + "，".join(f"{k}={v * 100:.1f}%" for k, v in result["stage_share"].items()))
        if result["unknown_words"]:
            print("  未登录词：" + ", ".join(result["unknown_words"][:20]))
        if result["new_words"]:
            print("  相对已学边界的新词：" + ", ".join(result["new_words"][:20]))
        if result.get("n_lemmatized_tokens"):
            print(f"  词形还原命中：{result['n_lemmatized_tokens']} 组")
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def cmd_license_audit(args: argparse.Namespace) -> int:
    report = audit_lexicon(args.path)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"许可与来源审计：{report.get('file', args.path)}")
        print(f"  结果：{'通过' if report.get('ok') else '未通过'}")
        print("  IPA 来源：" + "，".join(f"{k}={v}" for k, v in report.get("ipa_sources", {}).items()))
        print("  复核状态：" + "，".join(f"{k}={v}" for k, v in report.get("review_status", {}).items()))
        print("  学段分布：" + "，".join(f"{k}={v}" for k, v in report.get("grade_counts", {}).items()))
        print(f"  内容许可：{report.get('content_license')}（含商业用途，须署名）")
        for w in report.get("warnings", []):
            print("  [提示] " + w)
        for e in report.get("errors", []):
            print("  [错误] " + e)
        print("  说明：" + report.get("note", ""))
    return 0 if report.get("ok") else 1


def cmd_ai_validation(args: argparse.Namespace) -> int:
    try:
        rows = load_lexicon_rows(args.input)
        if not rows:
            print("错误：输入词库为空", file=sys.stderr)
            return 2
        report = run_ai_validation(
            rows,
            args.out,
            seed=args.seed,
            n_words=args.words,
            n_raters=args.raters,
            items_per_band=args.items_per_band,
            students_per_band=args.students_per_band,
        )
        report["content_seed"] = content_seed_summary(rows)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "ai_validation.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        t = report["teacher_blind_rating"]
        s = report["student_pilot"]
        print("AI 模拟内部预验证（synthetic_ai_validation；不是真人外部效度）")
        print(f"  AI 教师盲评：{t['n_words']} 词 × {t['n_raters']} 位；alpha={t['krippendorff_alpha_ordinal']}，"
              f"ICC={t['icc_2_1']}，相邻学段命中率={t['consensus_adjacent_accuracy'] * 100:.1f}%")
        print(f"  AI 学生试测：{s['n_students']} 人 × {s['n_items']} 题；Rasch 收敛={s['converged']}，"
              f"与 CJI 排序相关={s['spearman_rasch_b_vs_cji']}")
        print(f"  输出目录：{args.out}")
    return 0


def cmd_external_validation(args: argparse.Namespace) -> int:
    try:
        report = write_external_validation_report(
            args.aoa_xlsx,
            args.lexicon,
            args.out,
            seed=args.seed,
            n_boot=args.bootstrap,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("真实人类外部效标验证（Wang & Chen 2020, CC BY 4.0）")
        print(f"  匹配 {report['n_matched']}/{report['n_source_words']} 词（{report['match_rate'] * 100:.1f}%）")
        print(f"  L2 AoA vs CJI Spearman={report['spearman_l2aoa_vs_cji']}，"
              f"95% CI={report['spearman_l2aoa_vs_cji_ci95']}")
        print(f"  L2 AoA vs GAI Spearman={report['spearman_l2aoa_vs_gai']}")
        print(f"  方向自检：AoA vs 熟悉度={report['sanity_check_spearman_aoa_vs_familiarity']}（应为负）")
        print(f"  输出目录：{args.out}")
    return 0


def cmd_make_passages(args: argparse.Namespace) -> int:
    try:
        manifest = build_passages(
            args.out,
            args.lexicon,
            grade_band=args.grade,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        print("原创分级短文 / 对话 / 听力脚本")
        for item in manifest["items"]:
            s = item["stats"]
            print(
                f"  [{item['grade_band']}] {item['kind']}：{item['title']} | "
                f"{s['word_tokens']} 词 | 词库覆盖 {s['lexicon_coverage'] * 100:.1f}% | "
                f"平均 CJI {s['mean_cji_covered']}"
            )
        print(f"  共 {manifest['n_texts']} 篇；输出目录：{args.out}")
    return 0


def cmd_feedback_report(args: argparse.Namespace) -> int:
    try:
        lex_rows = load_lexicon_rows(args.lexicon) if args.lexicon else None
        report = write_feedback_report(args.input, args.out, lexicon_rows=lex_rows)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("匿名作答日志数据闭环报告")
        if not report.get("ok"):
            print("  未通过：字段/匿名化校验失败")
            for e in report.get("validation", {}).get("errors", []):
                print("  [错误] " + e)
            return 1
        print(f"  参与者 {report['n_participants']} 人，词项 {report['n_items']} 个，"
              f"已拟合 {report['n_fitted_items']} 个；收敛={report['converged']}")
        print(f"  Rasch 难度与 CJI 排序相关={report['spearman_rasch_vs_cji']}")
        print(f"  输出目录：{args.out}")
        for w in report.get("validation", {}).get("warnings", []):
            print("  [提示] " + w)
    return 0 if report.get("ok") else 1


def _read_words_for_analyze(args: argparse.Namespace) -> List[str]:
    if args.words:
        return [w.strip() for w in re.split(r"[,\n\r;，、\t ]+", args.words) if w.strip()]
    if args.input:
        path = Path(args.input)
        if not path.exists():
            raise ValueError(f"找不到文件 {path}")
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix.lower() in (".csv", ".tsv"):
            delim = "\t" if path.suffix.lower() == ".tsv" else ","
            rows = list(csv.DictReader(io.StringIO(text), delimiter=delim))
            if rows and "word" in rows[0]:
                return [str(r.get("word", "")).strip() for r in rows if str(r.get("word", "")).strip()]
        return [w.strip() for w in re.split(r"[,\n\r;，、\t ]+", text) if w.strip()]
    raise ValueError("请提供 --words 或 --input")


def cmd_lookup(args: argparse.Namespace) -> int:
    rec = lookup_word(args.word, include_content=not args.no_content)
    if rec is None:
        print(f"错误：词库未收录 {args.word!r}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rec, ensure_ascii=False, indent=2))
    else:
        print(f"{rec['word']}  /{rec['ipa']}/  {rec['pos']}")
        print(f"  CJI {rec['cji']}  95%区间 {rec['cji_interval']}  GAI {rec['gai']}（{rec['gai_level']}，置信 {rec['gai_confidence']}）")
        print(f"  学段 {rec['grade_band']} {rec['grade_band_zh']}  词频 zipf {rec['zipf']}  阶段 {rec['stage_code']} {rec['stage_name_zh']}")
        if rec.get("meaning_zh"):
            print(f"  释义：{rec['meaning_zh']}")
            print(f"  例句：{rec['example_original']}")
        if rec.get("senses"):
            print("  义项：" + "；".join(f"{s['pos']} {s['meaning_zh']}" for s in rec["senses"]))
        if rec.get("usage_notes"):
            print("  易错：" + "；".join(f"{u['collocation']}（{u['collocation_zh']}）" for u in rec["usage_notes"]))
        if rec.get("difficulty_notes"):
            print("  难度提示：" + "；".join(rec["difficulty_notes"]))
        print("  边界：CJI 为排序指标，不是官方课标或精确测量；AI 辅助原创内容 synthetic=true / human_review=false。")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    try:
        words = _read_words_for_analyze(args)
        report = analyze_wordlist(
            words,
            target_preset=args.preset,
            days=args.days,
            include_content=not args.no_content,
            include_markdown=True,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    md = report.get("markdown", "")
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
    if args.json_out:
        jp = Path(args.json_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        clean = {k: v for k, v in report.items() if k != "markdown"}
        jp.write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps({k: v for k, v in report.items() if k != "markdown"}, ensure_ascii=False, indent=2))
    elif args.quiet:
        s = report["summary"]
        print(f"matched={s['n_matched']} unknown={s['n_unknown']} target={report['target_preset']} coverage={report['target_preset_coverage']} need={report['target_preset_need_learning']}")
    else:
        print(md)
    if args.out:
        print(f"\n[已写入] {args.out}", file=sys.stderr)
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("[警告] 当前服务无鉴权；绑定非本机地址时请自行加反向代理、鉴权、限流与 HTTPS。", file=sys.stderr)
    srv = create_server(args.host, args.port, args.data_dir, args.cors_origin)
    host, port = srv.server_address[:2]
    print(f"CiJie API v{__version__} 已启动：http://{host}:{port}")
    print("端点：/health  /v1/presets  /v1/word/<word>  /v1/grade  /v1/analyze  /v1/profile-text  /v1/responses  /v1/responses/summary  /v1/cat/session  /v1/cat/answer")
    print(f"匿名作答日志目录：{Path(args.data_dir).resolve()}（仅本地；不复制原始日志到报告）")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭服务…", file=sys.stderr)
    finally:
        srv.server_close()
    return 0


def cmd_pilot_init(args: argparse.Namespace) -> int:
    try:
        manifest = write_pilot_kit(
            args.out,
            preset=args.preset,
            participants=args.participants,
            items=args.items,
            seed=args.seed,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        print(f"Pilot Kit 已生成：{manifest['out_dir']}")
        print(f"  预设 {manifest['preset']}（{manifest['preset_label']}）")
        print(f"  模板：{manifest['participants']} 人 × {manifest['items']} 词；分层：{manifest['strata_counts']}")
        print(f"  文件：{', '.join(manifest['files'].values())} + manifest.json")
        print("  注意：这是空白模板，不含真实学生作答；真实采集后请用 `cijie pilot analyze ... --cohort real --attest-real`。")
    return 0


def cmd_pilot_analyze(args: argparse.Namespace) -> int:
    try:
        report = analyze_pilot(
            args.input,
            args.out,
            cohort=args.cohort,
            attested=bool(args.attest_real),
            lexicon_path=args.lexicon or None,
            min_matched=args.min_matched,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({k: report.get(k) for k in ("ok", "data_origin", "synthetic", "real_evidence", "sample", "validity", "error") if k in report}, ensure_ascii=False, indent=2))
    else:
        s = report.get("sample", {})
        v = report.get("validity", {})
        print(f"ok={report.get('ok')}  data_origin={report.get('data_origin')}  synthetic={report.get('synthetic')}  real_evidence={report.get('real_evidence')}")
        print(f"样本：{s.get('n_participants')} 人 / {s.get('n_items')} 词 / {s.get('n_responses')} 次；充分性 {s.get('sample_adequacy')}")
        print(f"Rasch 收敛={report.get('rasch', {}).get('converged')}；ρ(Rasch,CJI)={v.get('spearman_rasch_vs_cji')}，95% CI {v.get('spearman_rasch_vs_cji_ci95')}")
        if report.get("error"):
            print(f"错误：{report['error']}")
        print(f"报告目录：{args.out}")
    return 0 if report.get("ok") else 2


def cmd_export(args: argparse.Namespace) -> int:
    try:
        words = _read_words_for_analyze(args) if (args.words or args.input) else None
        result = export_learning_pack(
            words=words,
            preset=args.preset,
            out_dir=args.out,
            formats=args.format or None,
            include_content=not args.no_content,
            bundle=not args.no_zip,
            generated_at=args.date,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"学习包已导出：{result['out_dir']}")
        print(f"  词数 {result['count']}；格式：{', '.join(result['formats'])}；未匹配 {len(result['unknown_words'])} 个")
        for name, meta in result["manifest"]["files"].items():
            print(f"  - {name}（{meta['bytes']} 字节）")
        if result.get("bundle"):
            print(f"  ZIP：{result['bundle']}")
        print("  边界：11 档预设不是官方课标；释义/例句/用法为 AI 辅助原创内容（synthetic=true / human_review=false）。")
    return 0


def cmd_teacher_pack(args: argparse.Namespace) -> int:
    try:
        words = _read_words_for_analyze(args) if (args.words or args.input) else None
        result = export_teacher_pack(
            words=words,
            preset=args.preset,
            out_dir=args.out,
            limit=args.limit,
            bundle=not args.no_zip,
            generated_at=args.date,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"教师产品包已导出：{result['out_dir']}")
        print(f"  词数 {result['count']}；未匹配 {len(result['unknown_words'])} 个；配套短文 {len(result['summary']['passages'])} 篇")
        for name, meta in result["manifest"]["files"].items():
            print(f"  - {name}（{meta['bytes']} 字节）")
        if result.get("bundle"):
            print(f"  ZIP：{result['bundle']}")
        print("  边界：教学建议为 AI 模拟教研建议（synthetic=true / human_review=false），不是真人教师课堂实践记录。")
    return 0


def cmd_review_init(args: argparse.Namespace) -> int:
    try:
        state = init_learner_state(args.learner_id, preset=args.preset, created_at=args.date)
        save_learner_state(args.state, state)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"ok": True, "state": str(Path(args.state).resolve()), "learner_id": state["learner_id"], "preset": state["preset"]}, ensure_ascii=False, indent=2))
    else:
        print(f"已创建匿名学习者状态：{args.state}")
        print(f"  learner_id={state['learner_id']}  preset={state['preset'] or '未指定'}  date={state['created_at']}")
        print("  下一步：用 `cijie review update --state ... --input responses.csv` 导入作答记录。")
    return 0


def cmd_review_update(args: argparse.Namespace) -> int:
    try:
        state = load_learner_state(args.state)
        rows = load_response_rows(args.input)
        result = apply_responses(state, rows, as_of=args.date)
        out_path = args.out or args.state
        save_learner_state(out_path, result["state"])
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    summary = result["summary"]
    summary["state"] = str(Path(out_path).resolve())
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"已更新学习者状态：{out_path}")
        print(f"  应用 {summary['applied']} 条；词卡 {summary['n_cards']} 张；未收录跳过 {len(summary['skipped_unknown'])} 个")
        if summary.get("skipped_duplicates"):
            print(f"  重复记录（同日期同词同结果）已跳过 {len(summary['skipped_duplicates'])} 条")
        if summary.get("error_counts"):
            print("  错因计数：" + "；".join(f"{k}={v}" for k, v in summary["error_counts"].items()))
    return 0


def cmd_review_plan(args: argparse.Namespace) -> int:
    try:
        state = load_learner_state(args.state)
        plan = build_daily_plan(
            state,
            preset=args.preset,
            as_of=args.date,
            new_limit=args.new_limit,
            review_limit=args.review_limit,
            weak_limit=args.weak_limit,
            include_new=not args.no_new,
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    md = render_plan_markdown(plan)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8", newline="\n")
    if args.json_out:
        jp = Path(args.json_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    elif args.quiet:
        c = plan["counts"]
        print(f"date={plan['date']} total={c['total']} due={c['due']} weak={c['weak']} new={c['new']}")
    else:
        print(md)
    if args.out:
        print(f"[已写入] {args.out}", file=sys.stderr)
    return 0


def cmd_review_diagnose(args: argparse.Namespace) -> int:
    try:
        diag = diagnose_state(load_learner_state(args.state), top_n=args.top_n)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(diag, ensure_ascii=False, indent=2))
    else:
        s = diag["summary"]
        print(f"学习者 {diag['learner_id']}：词卡 {s['n_cards']}，掌握 {s['mastered']}，稳固 {s['solid']}，学习中 {s['learning']}，未掌握 {s['unmastered']}；薄弱 {s['weak_count']}")
        if diag.get("error_counts"):
            labels = diag.get("error_labels") or {}
            print("错因分布：" + "；".join(f"{labels.get(k, k)} {v}" for k, v in diag["error_counts"].items()))
        for w in diag["weak_words"]:
            print(f"  - {w['word']}（风险 {w['risk']}，{w['last_error_type_zh']}）：{w['suggested_focus']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cijie",
        description="词阶 CiJie · 六维六阶词汇难度分级算法（CGF-1.4）",
    )
    parser.add_argument(
        "--version", action="version", version=f"cijie {__version__} ({__algorithm_version__})"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("score", help="给单个单词打分并解释")
    p.add_argument("word")
    _add_annotation_args(p)
    p.add_argument("--auto-annotate", action="store_true", help="缺失标注用自动标注器补齐（低可靠性）")
    p.add_argument("--interval", action="store_true", help="附带 Monte Carlo 不确定性区间与阶别概率")
    p.add_argument("--calibrate-probabilities", action="store_true", help="对阶别概率应用默认温度缩放+均匀混合校准（保留原始概率字段）")
    p.add_argument("--decompose-uncertainty", action="store_true", help="输出输入测量误差与权重/λ 的方差来源分解")
    p.add_argument("--samples", type=int, default=2000, help="不确定性抽样次数（默认 2000，至少 100）")
    p.add_argument("--lemma", help="词元（可选，原样回显，用于多义/多词性分词条管理）")
    p.add_argument("--sense", help="义项编号或说明（可选，原样回显）")
    _add_profile_arg(p)
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("batch", help="批量给词表打分（支持 CSV/TSV/TXT）")
    p.add_argument("input")
    p.add_argument("--out", help="输出 CSV 路径（默认：<输入名>_scored.csv）")
    p.add_argument("--use-wordfreq", action="store_true", help="用 wordfreq 自动补充 zipf")
    p.add_argument("--auto-annotate", action="store_true", help="缺失标注用自动标注器补齐")
    p.add_argument("--interval", action="store_true", help="输出 Monte Carlo 不确定性区间与阶别概率")
    p.add_argument("--calibrate-probabilities", action="store_true", help="对阶别概率应用默认温度缩放+均匀混合校准")
    p.add_argument("--samples", type=int, default=1000, help="不确定性抽样次数（默认 1000）")
    _add_profile_arg(p)
    p.add_argument("--encoding", default="utf-8-sig")
    p.add_argument("--strict", action="store_true", help="有失败行时返回非零退出码")
    p.set_defaults(func=cmd_batch)

    p = sub.add_parser("corpus", help="从自有语料估计词频（生成 zipf 表）")
    p.add_argument("inputs", nargs="+", help="一个或多个文本文件（.txt）")
    p.add_argument("--out", default="frequency.tsv")
    p.add_argument("--min-count", type=int, default=1)
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_corpus)

    p = sub.add_parser("benchmark", help="在原创锚点词表上评估算法")
    p.add_argument("--data", help="锚点词表路径（默认使用包内置原创锚点词表）")
    p.add_argument("--no-wordfreq", action="store_true", help="禁用 wordfreq 词频")
    p.add_argument("--auto", action="store_true", help="自动标注模式（不使用 IPA 与人工标注）")
    _add_profile_arg(p)
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="把 JSON 报告写入文件")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("autolabel-eval", help="评估自动标注器在锚点上的覆盖率与准确率")
    p.add_argument("--data", help="锚点词表路径（默认内置锚点词表）")
    p.add_argument("--no-wordfreq", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="把 JSON 报告写入文件")
    p.set_defaults(func=cmd_autolabel_eval)

    p = sub.add_parser("validate", help="分层 K 折交叉验证 + Bootstrap 置信区间")
    p.add_argument("--data", help="词表路径（默认使用包内置原创锚点词表）")
    p.add_argument("--no-wordfreq", action="store_true")
    p.add_argument("--folds", type=int, default=5)
    p.add_argument("--bootstrap", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--nested", action="store_true", help="完整嵌套交叉验证（训练折内重学权重/选 λ/拟合边界；需词频）")
    p.add_argument("--ridge", type=float, default=0.1, help="嵌套验证中岭回归正则系数")
    p.add_argument("--repeats", type=int, default=1, help="嵌套验证重复次数（不同随机种子，默认 1）")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="把报告写成 JSON 文件")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("calibrate-reliability", help="在锚点上经验校准代理测量可靠性系数")
    p.add_argument("--data", help="带人工标注的锚点词表（默认内置锚点词表）")
    p.add_argument("--no-wordfreq", action="store_true", help="禁用 wordfreq（拟校准词频相关特征时可关闭）")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="输出 JSON 文件")
    p.set_defaults(func=cmd_calibrate_reliability)

    p = sub.add_parser("diagnostics", help="六维结构、消融增量与阶段概率校准诊断")
    p.add_argument("--data", help="带人工标注的锚点词表（默认内置锚点词表）")
    p.add_argument("--no-wordfreq", action="store_true", help="不启用词频（诊断将偏离主配置）")
    p.add_argument("--use-wordfreq", action="store_true", help="显式使用可选 wordfreq 兼容路径（默认用随包词库的自有词频画像）")
    p.add_argument("--no-probability", action="store_true", help="跳过阶段概率校准（节省时间）")
    p.add_argument("--prob-samples", type=int, default=300, help="概率校准的 Monte Carlo 抽样次数")
    p.add_argument("--bootstrap", type=int, default=200, help="消融配对 Bootstrap 次数")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--limit", type=int, default=None, help="仅用前 N 条做概率校准（调试）")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="输出 JSON 文件")
    p.set_defaults(func=cmd_diagnostics)

    p = sub.add_parser("simulate", help="用已知真值合成数据自检 Rasch/DIF/BT/IRR 工具")
    p.add_argument("--reps", type=int, default=10, help="每个场景重复次数（默认 10）")
    p.add_argument("--persons", type=int, default=60, help="Rasch 模拟被试数")
    p.add_argument("--items", type=int, default=10, help="Rasch 模拟题项数")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="输出 JSON 文件")
    p.set_defaults(func=cmd_simulate)

    p = sub.add_parser("calibrate", help="用自带的带阶段标签词表重新校准边界")
    p.add_argument("input", help="CSV/TSV，至少含 word 与 expect_stage（或 stage）列")
    p.add_argument("--out", help="输出 JSON 路径")
    p.add_argument("--use-wordfreq", action="store_true")
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_calibrate)

    p = sub.add_parser("fit-weights", help="用岭回归从标注数据学习六维权重（研究/对照）")
    p.add_argument("input", help="含 word、expect_stage 与六维标注的 CSV/TSV")
    p.add_argument("--use-wordfreq", action="store_true")
    p.add_argument("--ridge", type=float, default=0.1)
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_fit_weights)

    p = sub.add_parser("rasch", help="对 0/1 作答矩阵拟合 Rasch 1PL 模型")
    p.add_argument("input", help="CSV：表头为词项名，每行为一名学习者的 0/1 作答")
    p.add_argument("--encoding", default="utf-8-sig")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_rasch)

    p = sub.add_parser("dif", help="Mantel–Haenszel DIF 筛查（CSV：第一列 group 0/1，其余列为题项）")
    p.add_argument("input")
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_dif)

    p = sub.add_parser("irr", help="评分者一致性：Krippendorff α、加权 Kappa、ICC(2,1)")
    p.add_argument("input", help="CSV：行=被评对象，列=评分者（首行表头）")
    p.add_argument("--level", default="ordinal", choices=["nominal", "ordinal", "interval"])
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_irr)

    p = sub.add_parser("check-lexicon", help="检查 TSV 词表的列、重复、阶段与取值范围")
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check_lexicon)

    p = sub.add_parser("check-graded-lexicon", help="检查轻量分级词库（自动标注版）")
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check_graded_lexicon)

    p = sub.add_parser("grade-map", help="为分级词库补充 GAI 学段对齐、中文迁移负荷与主题标签")
    p.add_argument("--input", default="data/cijie_lexicon.tsv", help="输入分级词库 TSV")
    p.add_argument("--out", default="data/cijie_grade_aligned.tsv", help="输出 TSV")
    p.add_argument("--quotas", help="可选：7 个逗号分隔的 G1–G7 配额，如 400,800,1100,1800,2400,3500,5312")
    p.add_argument("--summary", help="输出 GAI 摘要 JSON")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_grade_map)

    p = sub.add_parser("school-presets", help="按小学/初中/高中/CET 累计上限导出学段词表预设")
    p.add_argument("--input", default="data/cijie_lexicon.tsv", help="已分级词库 TSV")
    p.add_argument("--preset", help="单个预设名；省略则导出全部", choices=list(SCHOOL_PRESETS))
    p.add_argument("--out-dir", default="reports/v1.18/school_presets", help="输出目录")
    p.set_defaults(func=cmd_school_presets)

    p = sub.add_parser("make-materials", help="生成原创词卡、练习纸、答案页与 manifest")
    p.add_argument("--input", default="data/cijie_lexicon.tsv", help="已分级词库 TSV（建议含 GAI 列）")
    p.add_argument("--out", required=True, help="输出目录")
    p.add_argument("--band", help="学段：G1–G7")
    p.add_argument("--theme", help="主题标签，如 animals / school / science")
    p.add_argument("--words", help="逗号分隔的指定词表（覆盖 --band/--theme 排序）")
    p.add_argument("--limit", type=int, default=12, help="最多选词数（默认 12）")
    p.add_argument("--title", help="资料标题（可选）")
    p.add_argument("--exclude-flagged", action="store_true", help="排除 medium/high 内容敏感性词")
    p.add_argument("--exclude-espeak", action="store_true", help="排除 eSpeak 机器音标来源（仅保留 CMUdict）")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_make_materials)

    p = sub.add_parser("profile-text", help="对英文文本做阶段覆盖、平均 CJI 与新词画像")
    p.add_argument("input", help="文本文件（.txt）")
    p.add_argument("--lexicon", default="data/cijie_lexicon.tsv", help="词库 TSV")
    p.add_argument("--known-band", help="已学学段边界，如 G3")
    p.add_argument("--known-stage", help="已学词阶边界，如 S3")
    p.add_argument("--encoding", default="utf-8-sig")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="输出 JSON 路径")
    p.set_defaults(func=cmd_profile_text)

    p = sub.add_parser("license-audit", help="审计词库的来源、复核状态与许可提醒")
    p.add_argument("path", nargs="?", default="data/cijie_lexicon.tsv")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_license_audit)

    p = sub.add_parser("ai-validation", help="AI 模拟教师盲评与学生小样本试测（内部预验证）")
    p.add_argument("--input", default="data/cijie_lexicon.tsv", help="已分级词库 TSV")
    p.add_argument("--out", default="reports/v1.15", help="输出目录")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--words", type=int, default=350, help="教师盲评抽样词数（默认 350）")
    p.add_argument("--raters", type=int, default=3, help="AI 模拟评分者数（至少 2）")
    p.add_argument("--items-per-band", type=int, default=6)
    p.add_argument("--students-per-band", type=int, default=30)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ai_validation)

    p = sub.add_parser("external-validation", help="用 Wang & Chen (2020) 真实人类 L2 AoA 常模做外部效标验证")
    p.add_argument("--aoa-xlsx", required=True, help="自行从 PMC 下载的 Table_1.xlsx 路径")
    p.add_argument("--lexicon", default="data/cijie_lexicon.tsv", help="词库 TSV")
    p.add_argument("--out", default="reports/v1.16", help="输出目录")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--bootstrap", type=int, default=2000)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_external_validation)

    p = sub.add_parser("make-passages", help="生成原创分级短文、对话与听力脚本及其统计清单")
    p.add_argument("--out", default="reports/v1.16/passages", help="输出目录")
    p.add_argument("--lexicon", default="data/cijie_lexicon.tsv", help="词库 TSV")
    p.add_argument("--grade", help="仅生成指定学段（G1–G6）")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_make_passages)

    p = sub.add_parser("feedback-report", help="把匿名作答日志拟合成词项校准报告（不复制原始日志）")
    p.add_argument("--input", required=True, help="匿名作答 CSV/TSV：participant_id,item_id,correct")
    p.add_argument("--out", required=True, help="输出目录")
    p.add_argument("--lexicon", help="可选：词库 TSV，用于比较 Rasch 难度与 CJI")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_feedback_report)

    p = sub.add_parser("lookup", help="查询单词的标准 IPA、CJI 区间、GAI、学段、释义、例句与易错提示")
    p.add_argument("word")
    p.add_argument("--no-content", action="store_true", help="不加载释义/例句/义项/用法")
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.set_defaults(func=cmd_lookup)

    p = sub.add_parser("analyze", help="对一份词表做学段画像、11 档预设覆盖与学习路径（Markdown/JSON）")
    p.add_argument("--words", help="逗号/换行/空格分隔的词表")
    p.add_argument("--input", help="词表文件（TXT 或含 word 列的 CSV/TSV）")
    p.add_argument("--preset", choices=list(SCHOOL_PRESETS), help="目标学段预设；省略则自动推荐")
    p.add_argument("--days", type=int, default=7, help="学习路径天数（默认 7，最大 30）")
    p.add_argument("--no-content", action="store_true", help="不加载释义/例句等内容")
    p.add_argument("--out", help="输出 Markdown 报告路径")
    p.add_argument("--json-out", help="输出完整 JSON 路径")
    p.add_argument("--json", action="store_true", help="仅在标准输出打印 JSON")
    p.add_argument("--quiet", action="store_true", help="仅打印一行摘要")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("serve", help="启动本地 HTTP API（查询/批量分级/学段画像/匿名作答采集）")
    p.add_argument("--host", default="127.0.0.1", help="监听地址（默认仅本机 127.0.0.1）")
    p.add_argument("--port", type=int, default=8787)
    p.add_argument("--data-dir", default="var/pilot", help="匿名作答日志目录（仅本地）")
    p.add_argument("--cors-origin", default="", help="可选 CORS 允许来源；默认不开放跨域")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("pilot", help="真实效度 Pilot Kit：生成空白采集模板、运行 Rasch/CJI 分析")
    psub = p.add_subparsers(dest="pilot_command", required=True)
    q = psub.add_parser("init", help="生成 Pilot Kit（题项表、空白作答模板、协议与预注册模板）")
    q.add_argument("--out", default="pilot_kit", help="输出目录")
    q.add_argument("--preset", default="junior_core", choices=list(SCHOOL_PRESETS))
    q.add_argument("--participants", type=int, default=50)
    q.add_argument("--items", type=int, default=100)
    q.add_argument("--seed", type=int, default=42)
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_pilot_init)
    q = psub.add_parser("analyze", help="对采集到的匿名作答 CSV/TSV 运行 Rasch/CJI 效度分析")
    q.add_argument("--input", required=True, help="CSV/TSV：participant_id,item_id,correct（可选 group/grade）")
    q.add_argument("--out", required=True, help="输出目录")
    q.add_argument("--cohort", choices=["real", "synthetic_demo"], default="real")
    q.add_argument("--attest-real", action="store_true", help="确认输入为已获同意、去标识化的真实作答")
    q.add_argument("--lexicon", help="可选：自定义词库 TSV")
    q.add_argument("--min-matched", type=int, default=20)
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_pilot_analyze)

    p = sub.add_parser("export", help="导出多端学习包（Anki / Quizlet / XLSX / 打印 HTML / JSON / 小程序离线包 / ZIP）")
    p.add_argument("--preset", choices=list(SCHOOL_PRESETS), help="按 11 档学段预设导出（如 junior_core）")
    p.add_argument("--words", help="自定义词表：逗号/换行/空格分隔（与 --preset 二选一）")
    p.add_argument("--input", help="自定义词表文件（TXT 或含 word 列的 CSV/TSV）")
    p.add_argument("--out", required=True, help="输出目录")
    p.add_argument("--format", action="append", choices=list(EXPORT_FORMATS) + ["all"], help="导出格式，可重复指定；省略=全部")
    p.add_argument("--no-content", action="store_true", help="不加载释义/例句/义项/用法")
    p.add_argument("--no-zip", action="store_true", help="不生成同名 ZIP 学习包")
    p.add_argument("--date", help="可选：写入清单的生成日期 YYYY-MM-DD")
    p.add_argument("--json", action="store_true", help="输出 JSON 结果")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("review", help="匿名学习者间隔复习、错词诊断与每日计划（本地 JSON 状态）")
    rsub = p.add_subparsers(dest="review_command", required=True)
    q = rsub.add_parser("init", help="创建匿名学习者状态文件")
    q.add_argument("--learner-id", required=True, help="匿名编号（如 student_01；不得用手机号/邮箱）")
    q.add_argument("--preset", choices=list(SCHOOL_PRESETS), help="默认学段预设")
    q.add_argument("--state", required=True, help="状态 JSON 路径")
    q.add_argument("--date", help="创建日期 YYYY-MM-DD（默认今天）")
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_review_init)

    q = rsub.add_parser("update", help="导入匿名作答记录并更新复习阶段")
    q.add_argument("--state", required=True, help="状态 JSON 路径")
    q.add_argument("--input", required=True, help="作答 CSV/TSV：word,correct[,error_type,date]")
    q.add_argument("--out", help="可选：输出到新状态文件（默认覆盖 --state）")
    q.add_argument("--date", help="记录未带 date 时使用的默认日期 YYYY-MM-DD")
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_review_update)

    q = rsub.add_parser("plan", help="生成某天的到期复习 + 薄弱词 + 新词计划")
    q.add_argument("--state", required=True, help="状态 JSON 路径")
    q.add_argument("--preset", choices=list(SCHOOL_PRESETS), help="新词来源预设（默认用状态里的 preset）")
    q.add_argument("--date", help="计划日期 YYYY-MM-DD（默认今天）")
    q.add_argument("--new-limit", type=int, default=10)
    q.add_argument("--review-limit", type=int, default=20)
    q.add_argument("--weak-limit", type=int, default=5)
    q.add_argument("--no-new", action="store_true", help="不安排新词")
    q.add_argument("--out", help="输出 Markdown 路径")
    q.add_argument("--json-out", help="输出完整 JSON 路径")
    q.add_argument("--json", action="store_true")
    q.add_argument("--quiet", action="store_true")
    q.set_defaults(func=cmd_review_plan)

    q = rsub.add_parser("diagnose", help="查看错因分布与薄弱词")
    q.add_argument("--state", required=True, help="状态 JSON 路径")
    q.add_argument("--top-n", type=int, default=10)
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_review_diagnose)

    p = sub.add_parser("teacher-pack", help="导出教师产品包（预教词表/用法重点/复核清单/短文课卡/家长报告模板 + ZIP）")
    p.add_argument("--preset", choices=list(SCHOOL_PRESETS), help="按 11 档学段预设导出（如 junior_core）")
    p.add_argument("--words", help="自定义词表：逗号/换行/空格分隔（与 --preset 二选一）")
    p.add_argument("--input", help="自定义词表文件（TXT 或含 word 列的 CSV/TSV）")
    p.add_argument("--out", required=True, help="输出目录")
    p.add_argument("--limit", type=int, default=DEFAULT_TEACHER_LIMIT, help=f"按键位均匀抽取的教师包词数（默认 {DEFAULT_TEACHER_LIMIT}，最多 {MAX_TEACHER_WORDS}）")
    p.add_argument("--no-zip", action="store_true", help="不生成同名 ZIP 教师包")
    p.add_argument("--date", help="可选：写入清单的生成日期 YYYY-MM-DD")
    p.add_argument("--json", action="store_true", help="输出 JSON 结果")
    p.set_defaults(func=cmd_teacher_pack)

    p = sub.add_parser("cat", help="可交互自适应词汇测评原型（模拟参数，非真实标定；不作高利害决策）")
    csub = p.add_subparsers(dest="cat_command", required=True)
    q = csub.add_parser("start", help="创建本地 CAT 会话并写入状态文件")
    q.add_argument("--state", required=True, help="会话状态 JSON 路径")
    q.add_argument("--max-items", type=int, default=20, help="最多题数（默认 20，范围 4-60）")
    q.add_argument("--min-items", type=int, default=6, help="达到标准误目标前至少作答题数")
    q.add_argument("--se-target", type=float, default=0.32, help="后验标准误停止阈值（越小题越多）")
    q.add_argument("--seed", type=int, default=20261273, help="确定性题库种子")
    q.add_argument("--bank-size", type=int, default=120, help="题库题数（12-240）")
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_cat_start)
    q = csub.add_parser("answer", help="提交当前题目选项（1-4）并获取反馈/下一题")
    q.add_argument("--state", required=True, help="会话状态 JSON 路径")
    q.add_argument("--choice", type=int, required=True, choices=[1, 2, 3, 4], help="选项序号 1-4")
    q.add_argument("--item", help="可选：当前题词条，用于防止误答其他题")
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_cat_answer)
    q = csub.add_parser("status", help="查看会话进度与当前题目")
    q.add_argument("--state", required=True, help="会话状态 JSON 路径")
    q.add_argument("--json", action="store_true")
    q.set_defaults(func=cmd_cat_status)

    p = sub.add_parser("demo", help="运行一个最小演示")
    p.set_defaults(func=cmd_demo)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())