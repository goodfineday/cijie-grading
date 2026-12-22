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
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import __algorithm_version__, __version__
from .benchmark import (
    evaluate_anchor,
    evaluate_autolabel,
    format_autolabel_report,
    format_report,
    wordfreq_available,
)
from .calibration import classify_with_boundaries, midpoint_boundaries
from .corpus import build_frequency_table, write_frequency_tsv
from .irr import cohen_kappa, icc_2_1, krippendorff_alpha
from .lexicon import load_anchor_lexicon, validate_lexicon_file
from .profiles import PROFILES, get_profile, profile_names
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
    bootstrap_confidence_intervals,
    cross_validate_boundaries,
    nested_cross_validate,
    paired_bootstrap_comparison,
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
    try:
        from wordfreq import zipf_frequency
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "未检测到 wordfreq，无法使用 --use-wordfreq；可先执行 `pip install wordfreq`"
        ) from exc
    return lambda w: zipf_frequency(w, "en")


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
                args.word, n_samples=args.samples, seed=42, **common
            )
        else:
            result = analyze(args.word, **common)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_explanation(result))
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
                    result, n_samples=args.samples, seed=42
                )
                u = result["uncertainty"]
                out["cji_low"] = u["low"]
                out["cji_high"] = u["high"]
                out["stage_probability"] = ",".join(
                    f"{k}:{v:.2f}" for k, v in u["stage_probability"].items()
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
    if args.nested:
        if not base["wordfreq_used"]:
            print("错误：--nested 需要词频维度，请勿同时使用 --no-wordfreq 并确保已安装 wordfreq", file=sys.stderr)
            return 2
        try:
            zipf_fn = _get_wordfreq_fn()
            entries = load_anchor_lexicon(args.data)
            recs = []
            for e in entries:
                res = analyze(e.word, **e.to_kwargs(), zipf=zipf_fn(e.word))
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
            out["nested_cv"] = nested_cross_validate(
                recs, k=args.folds, ridge=args.ridge, seed=args.seed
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
            f"词频：{'wordfreq' if out['wordfreq_used'] else '未启用'}"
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cijie",
        description="词阶 CiJie · 六维六阶词汇难度分级算法（CGF-1.2）",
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
    p.add_argument("--data", help="锚点词表路径（默认 data/anchor_lexicon.tsv）")
    p.add_argument("--no-wordfreq", action="store_true", help="禁用 wordfreq 词频")
    p.add_argument("--auto", action="store_true", help="自动标注模式（不使用 IPA 与人工标注）")
    _add_profile_arg(p)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("autolabel-eval", help="评估自动标注器在锚点上的覆盖率与准确率")
    p.add_argument("--data", help="锚点词表路径（默认 data/anchor_lexicon.tsv）")
    p.add_argument("--no-wordfreq", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_autolabel_eval)

    p = sub.add_parser("validate", help="分层 K 折交叉验证 + Bootstrap 置信区间")
    p.add_argument("--data", help="词表路径（默认 data/anchor_lexicon.tsv）")
    p.add_argument("--no-wordfreq", action="store_true")
    p.add_argument("--folds", type=int, default=5)
    p.add_argument("--bootstrap", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--nested", action="store_true", help="完整嵌套交叉验证（训练折内重学权重/选 λ/拟合边界；需词频）")
    p.add_argument("--ridge", type=float, default=0.1, help="嵌套验证中岭回归正则系数")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="把报告写成 JSON 文件")
    p.set_defaults(func=cmd_validate)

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