"""词阶 CiJie 命令行工具。

用法示例：
    python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1
    python -m cijie batch words.csv --out scored.csv --use-wordfreq
    python -m cijie corpus book.txt --out freq.tsv
    python -m cijie benchmark
    python -m cijie calibrate labels.tsv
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
from .benchmark import evaluate_anchor, format_report
from .calibration import classify_with_boundaries, midpoint_boundaries
from .corpus import build_frequency_table, write_frequency_tsv
from .lexicon import default_data_dir
from .scoring import DIMENSION_ORDER, analyze, format_explanation
from .stages import BOUNDARIES

ANNOTATION_FIELDS = ("ipa", "zipf", "pos", "register", "concreteness", "opacity")


def _add_annotation_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--ipa", help="国际音标，如 \"kæt\"")
    p.add_argument("--zipf", type=float, help="词频 zipf 值（每十亿词频次的对数）")
    p.add_argument("--pos", help="词性：noun/verb/adj/adv/prep/conj/pron/det/aux/modal/art/num/phrase/idiom")
    p.add_argument("--register", help="语域：everyday/school/formal/academic")
    p.add_argument("--concreteness", type=float, help="具象度 1（最抽象）~ 5（最具体）")
    p.add_argument("--opacity", type=float, help="语义不透明性 0~1")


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


def cmd_score(args: argparse.Namespace) -> int:
    try:
        result = analyze(
            args.word,
            ipa=args.ipa,
            zipf=args.zipf,
            pos=args.pos,
            register=args.register,
            concreteness=args.concreteness,
            opacity=args.opacity,
        )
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
        "evidence_ratio",
        "confidence",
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
            zipf = _parse_float(raw.get("zipf"), "zipf")
            if zipf is None and zipf_fn is not None:
                zipf = zipf_fn(word)
            result = analyze(
                word,
                ipa=_optional_str(raw.get("ipa")),
                zipf=zipf,
                pos=_optional_str(raw.get("pos")),
                register=_optional_str(raw.get("register")),
                concreteness=_parse_float(raw.get("concreteness"), "concreteness"),
                opacity=_parse_float(raw.get("opacity"), "opacity"),
            )
            out["cji"] = result["cji"]
            out["stage_code"] = result["stage"]["code"]
            out["stage_name_zh"] = result["stage"]["name_zh"]
            out["evidence_ratio"] = result["evidence_ratio"]
            out["confidence"] = result["confidence"]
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
        )
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_report(result))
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
            zipf = _parse_float(raw.get("zipf"), "zipf")
            if zipf is None and zipf_fn is not None:
                zipf = zipf_fn(word)
            res = analyze(
                word,
                ipa=_optional_str(raw.get("ipa")),
                zipf=zipf,
                pos=_optional_str(raw.get("pos")),
                register=_optional_str(raw.get("register")),
                concreteness=_parse_float(raw.get("concreteness"), "concreteness"),
                opacity=_parse_float(raw.get("opacity"), "opacity"),
            )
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
        "note": "样本内阈值；正式使用请用独立测试集交叉验证。",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"已写入：{args.out}")
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    words = ["cat", "rabbit", "library", "environment", "ambiguous", "ubiquitous"]
    print(f"词阶 CiJie v{__version__}（{__algorithm_version__}）零标注基线演示")
    print(f"默认权重：{analyze('cat')['dimensions']['O']['weight']} 等，边界：{list(BOUNDARIES)}")
    print("")
    print(f"{'单词':<14s}{'CJI':>7s}  {'阶段':<4s}{'置信度':<5s} 阶段名")
    for w in words:
        r = analyze(w)
        print(
            f"{w:<14s}{r['cji']:>7.1f}  {r['stage']['code']:<6s}{r['confidence']:<6s} "
            f"{r['stage']['name_zh']}"
        )
    print("")
    print("提示：使用 `python -m cijie score <word> --json` 查看六维分解。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cijie",
        description="词阶 CiJie · 六维六阶词汇难度分级算法（CGF-1.0）",
    )
    parser.add_argument(
        "--version", action="version", version=f"cijie {__version__} ({__algorithm_version__})"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("score", help="给单个单词打分并解释")
    p.add_argument("word")
    _add_annotation_args(p)
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("batch", help="批量给词表打分（支持 CSV/TSV/TXT）")
    p.add_argument("input")
    p.add_argument("--out", help="输出 CSV 路径（默认：<输入名>_scored.csv）")
    p.add_argument("--use-wordfreq", action="store_true", help="用 wordfreq 自动补充 zipf")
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
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("calibrate", help="用自带的带阶段标签词表重新校准边界")
    p.add_argument("input", help="CSV/TSV，至少含 word 与 expect_stage（或 stage）列")
    p.add_argument("--out", help="输出 JSON 路径")
    p.add_argument("--use-wordfreq", action="store_true")
    p.add_argument("--encoding", default="utf-8-sig")
    p.set_defaults(func=cmd_calibrate)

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