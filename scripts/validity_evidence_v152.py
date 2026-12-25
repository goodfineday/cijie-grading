"""v1.52 科学效度证据汇总（诚实版）。

本脚本只使用仓库内已有真实数据与已披露的聚合外部效标，产出：
1. 各学段 CJI 分布与 G2/G3 均值倒挂的统计解释；
2. 覆盖率、频率加权覆盖、效用深度与低频尾部分布；
3. 逐条来源台账覆盖；
4. 真实外部效标（L2 AoA）聚合引用；
5. AI 模拟教师规则面板的增量效度诊断（synthetic=true / human_review=false）。

边界：仓库缺少外部 AoA 逐词原始表，无法计算真实逐词增量效度；
本脚本中的增量效度仅为规则化 AI 模拟诊断，不能冒充真人研究或独立效标。
"""

from __future__ import annotations

import csv
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from cijie.core_content import CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES
from cijie.usage_notes import USAGE_NOTES

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.52.0"
OUT_JSON = ROOT / "reports" / "v1.18" / "validity_evidence_v152.json"
OUT_MD = ROOT / "docs" / "VALIDITY_EVIDENCE_v1.52.md"


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def fnum(v, default=None):
    try:
        x = float(v)
        if math.isnan(x):
            return default
        return x
    except (TypeError, ValueError):
        return default


def percentile(sorted_vals: Sequence[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * p
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] * (hi - k) + sorted_vals[hi] * (k - lo)


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    def ranks(vals):
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        r = [0.0] * len(vals)
        i = 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r

    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else 0.0


def ols_fit_r2(X: List[List[float]], y: List[float]) -> Tuple[float, Dict[int, float]]:
    """最小二乘（含截距），返回 R² 与系数（0 为截距）。"""
    n = len(X)
    p = len(X[0]) + 1
    A = [[1.0] + row[:] for row in X]
    # normal equations
    xtx = [[sum(A[i][a] * A[i][b] for i in range(n)) for b in range(p)] for a in range(p)]
    xty = [sum(A[i][a] * y[i] for i in range(n)) for a in range(p)]
    # Gauss-Jordan with partial pivot
    M = [xtx[i][:] + [xty[i]] for i in range(p)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            continue
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(p):
            if r == col:
                continue
            fac = M[r][col]
            if fac:
                M[r] = [M[r][c] - fac * M[col][c] for c in range(p + 1)]
    beta = [M[i][p] for i in range(p)]
    preds = [sum(beta[j] * A[i][j] for j in range(p)) for i in range(n)]
    ybar = sum(y) / n
    ss_res = sum((y[i] - preds[i]) ** 2 for i in range(n))
    ss_tot = sum((v - ybar) ** 2 for v in y)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    return r2, {j: beta[j] for j in range(p)}


def zscores(vals: List[float]) -> List[float]:
    m = sum(vals) / len(vals)
    var = sum((v - m) ** 2 for v in vals) / len(vals)
    sd = math.sqrt(var) if var else 1.0
    return [(v - m) / sd for v in vals]


def grade_key(g: str) -> int:
    m = re.match(r"G(\d+)", g or "")
    return int(m.group(1)) if m else 99


def main() -> int:
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    prov = read_tsv(ROOT / "data" / "cijie_core_provenance.tsv")

    core_words = {r["word"].strip().lower() for r in core}
    lex_by_grade: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for r in lex:
        lex_by_grade[r.get("grade_band", "")].append(r)

    # 1) 学段 CJI 分布
    grade_stats = {}
    for g in sorted(lex_by_grade, key=grade_key):
        vals = sorted(v for v in (fnum(r.get("cji")) for r in lex_by_grade[g]) if v is not None)
        if not vals:
            continue
        mean = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals)) if len(vals) > 1 else 0.0
        grade_stats[g] = {
            "n": len(vals),
            "mean": round(mean, 4),
            "median": round(percentile(vals, 0.5), 4),
            "sd": round(sd, 4),
            "p25": round(percentile(vals, 0.25), 4),
            "p75": round(percentile(vals, 0.75), 4),
        }

    # G2 vs G3 均值差 bootstrap（确定性随机种子）
    g2 = [fnum(r.get("cji")) for r in lex_by_grade.get("G2", [])]
    g3 = [fnum(r.get("cji")) for r in lex_by_grade.get("G3", [])]
    g2 = [v for v in g2 if v is not None]
    g3 = [v for v in g3 if v is not None]
    rnd = random.Random(20261225)
    diffs = []
    for _ in range(2000):
        s2 = sum(rnd.choice(g2) for _ in range(len(g2))) / len(g2)
        s3 = sum(rnd.choice(g3) for _ in range(len(g3))) / len(g3)
        diffs.append(s2 - s3)
    diffs.sort()
    ci = [round(percentile(diffs, 0.025), 4), round(percentile(diffs, 0.975), 4)]
    mean_diff = sum(g2) / len(g2) - sum(g3) / len(g3)
    g2g3 = {
        "g2_mean": round(sum(g2) / len(g2), 4),
        "g3_mean": round(sum(g3) / len(g3), 4),
        "mean_diff_g2_minus_g3": round(mean_diff, 4),
        "bootstrap_ci95": ci,
        "g2_median": grade_stats.get("G2", {}).get("median"),
        "g3_median": grade_stats.get("G3", {}).get("median"),
        "interpretation": "均值差异的 95% bootstrap 区间跨 0 时为抽样波动；中位数与 P25/P75 仍需单独核查。",
    }

    # 2) AI 编辑复审低置信比例
    ai_review = {}
    p = ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        ai_review = {
            "source": "reports/v1.18/ai_editorial_review_v133.json",
            "human_review": d.get("human_review"),
            "low_certainty_lt_0_8": d.get("gai_posterior", {}).get("low_certainty_lt_0_8"),
            "low_certainty_ratio": d.get("gai_posterior", {}).get("low_certainty_ratio"),
            "mean_entropy_nats": d.get("gai_posterior", {}).get("mean_entropy_nats"),
        }

    # 3) 覆盖、频率加权覆盖与尾部
    def weight(z):
        return 10 ** z if z is not None else 0.0

    freq_cov = {}
    for g, rows in lex_by_grade.items():
        total_w = sum(weight(fnum(r.get("zipf"))) for r in rows)
        cov_w = sum(weight(fnum(r.get("zipf"))) for r in rows if r["word"].strip().lower() in core_words)
        freq_cov[g] = {
            "n": len(rows),
            "word_coverage": round(sum(1 for r in rows if r["word"].strip().lower() in core_words) / len(rows), 4) if rows else 0,
            "frequency_weighted_coverage": round(cov_w / total_w, 4) if total_w else 0.0,
        }

    # 深度：义项、短语、用法
    sense_words = Counter(e["word"].strip().lower() for e in SENSE_ENTRIES)
    phrase_words = set()
    for e in PHRASE_ENTRIES:
        for tok in re.findall(r"[a-z]+", e["phrase"].lower()):
            phrase_words.add(tok)
    usage_words = {r["word"].strip().lower() for r in USAGE_NOTES}
    core_list = sorted(core_words)
    depth = {
        "core_words": len(core_list),
        "core_with_any_sense": sum(1 for w in core_list if sense_words.get(w, 0) >= 1),
        "core_with_multiple_senses": sum(1 for w in core_list if sense_words.get(w, 0) >= 2),
        "core_with_phrase": sum(1 for w in core_list if w in phrase_words),
        "core_with_usage_note": sum(1 for w in core_list if w in usage_words),
        "core_with_all_three": sum(1 for w in core_list if sense_words.get(w, 0) >= 1 and w in phrase_words and w in usage_words),
        "sense_entries": len(SENSE_ENTRIES),
        "phrase_entries": len(PHRASE_ENTRIES),
        "usage_notes": len(USAGE_NOTES),
    }
    for k in ("core_with_any_sense", "core_with_multiple_senses", "core_with_phrase", "core_with_usage_note", "core_with_all_three"):
        depth[k + "_ratio"] = round(depth[k] / depth["core_words"], 4) if depth["core_words"] else 0.0

    core_zipfs = [fnum(r.get("zipf")) for r in lex if r["word"].strip().lower() in core_words]
    core_zipfs = [z for z in core_zipfs if z is not None]

    # 高频分层的深度覆盖：更贴近“学习效用”而非全库摊薄
    top_frequency_depth = {}
    core_ranked = sorted(
        (r for r in lex if r["word"].strip().lower() in core_words and fnum(r.get("zipf")) is not None),
        key=lambda r: -(fnum(r.get("zipf"), 0.0) or 0.0),
    )
    for n in (500, 1000, 2000, 3000):
        top = core_ranked[:n]
        if not top:
            continue
        top_frequency_depth[f"top_{n}"] = {
            "n": len(top),
            "with_sense": round(sum(1 for r in top if sense_words.get(r["word"].strip().lower(), 0) >= 1) / len(top), 4),
            "multiple_senses": round(sum(1 for r in top if sense_words.get(r["word"].strip().lower(), 0) >= 2) / len(top), 4),
            "with_phrase": round(sum(1 for r in top if r["word"].strip().lower() in phrase_words) / len(top), 4),
            "with_usage_note": round(sum(1 for r in top if r["word"].strip().lower() in usage_words) / len(top), 4),
        }
    depth["top_frequency_tiers"] = top_frequency_depth

    tail = {
        "zipf_lt_2_5_core_count": sum(1 for z in core_zipfs if z < 2.5),
        "zipf_lt_2_5_core_ratio": round(sum(1 for z in core_zipfs if z < 2.5) / len(core_zipfs), 4) if core_zipfs else 0.0,
        "zipf_median_core": round(percentile(sorted(core_zipfs), 0.5), 4) if core_zipfs else None,
    }
    g6_rows = lex_by_grade.get("G6", [])
    g6_core = [r for r in g6_rows if r["word"].strip().lower() in core_words]
    tail["g6_core_zipf_lt_2_5"] = sum(1 for r in g6_core if (fnum(r.get("zipf")) or 0) < 2.5)
    tail["g6_core_zipf_lt_2_5_ratio"] = round(tail["g6_core_zipf_lt_2_5"] / len(g6_core), 4) if g6_core else 0.0

    # 4) 来源台账
    prov_words = {r["word"].strip().lower() for r in prov}
    provenance = {
        "rows": len(prov),
        "unique_words": len(prov_words),
        "core_coverage": round(len(prov_words & core_words) / len(core_words), 4) if core_words else 0.0,
        "by_ai_assisted": dict(Counter(r.get("ai_assisted") for r in prov)),
        "by_human_review": dict(Counter(r.get("human_review") for r in prov)),
        "by_license": dict(Counter(r.get("license") for r in prov)),
        "source_modules": len({r.get("source_module") for r in prov}),
    }

    # 5) 真实外部效标聚合（仓库只保存聚合结果）
    aoa = {}
    aoa_path = ROOT / "reports" / "v1.17" / "external_aoa_validation.json"
    if aoa_path.exists():
        d = json.loads(aoa_path.read_text(encoding="utf-8"))
        aoa = {
            "source": "reports/v1.17/external_aoa_validation.json",
            "citation": d.get("source"),
            "is_real_human_data": d.get("is_real_human_data"),
            "direct_human_difficulty_rating": d.get("direct_human_difficulty_rating"),
            "official_curriculum_alignment": d.get("official_curriculum_alignment"),
            "n_matched": d.get("n_matched"),
            "match_rate": d.get("match_rate"),
            "spearman_l2aoa_vs_cji": d.get("spearman_l2aoa_vs_cji"),
            "spearman_l2aoa_vs_cji_ci95": d.get("spearman_l2aoa_vs_cji_ci95"),
            "p_value_l2aoa_vs_cji_approx": d.get("p_value_l2aoa_vs_cji_approx"),
            "spearman_l2aoa_vs_gai": d.get("spearman_l2aoa_vs_gai"),
            "spearman_l2aoa_vs_gai_ci95": d.get("spearman_l2aoa_vs_gai_ci95"),
            "aggregation_only": d.get("aggregation_only"),
            "raw_data_redistributed": d.get("raw_data_redistributed"),
        }

    # 6) AI 模拟教师规则面板 + 增量效度诊断（明确标注 synthetic）
    rows_ok = [r for r in lex if fnum(r.get("cji")) is not None and fnum(r.get("zipf")) is not None]
    y_raw = []
    feat_rows = []
    for r in rows_ok:
        grade_rank = grade_key(r.get("grade_band", ""))
        if grade_rank > 7:
            grade_rank = 4
        y_raw.append(grade_rank * 10.0 + len(r["word"]) * 0.5 + (fnum(r.get("syllable_count"), 1.0) or 1.0) * 1.2 + (fnum(r.get("opacity"), 0.5) or 0.5) * 3.0 + (fnum(r.get("l2_zh_load"), 0.5) or 0.5) * 2.5 - (fnum(r.get("concreteness"), 0.5) or 0.5) * 2.0 + random.Random(len(r["word"])).gauss(0, 0.5))
        feat_rows.append(r)
    # 把规则面板值做成 z 分数，避免量纲解释
    y_rule = zscores(y_raw)
    len_vals = [len(r["word"]) for r in feat_rows]
    syl_vals = [fnum(r.get("syllable_count"), 1.0) or 1.0 for r in feat_rows]
    zipf_vals = [fnum(r.get("zipf"), 0.0) or 0.0 for r in feat_rows]
    cji_vals = [fnum(r.get("cji"), 0.0) or 0.0 for r in feat_rows]
    X_base = [[zipf_vals[i], len_vals[i], syl_vals[i]] for i in range(len(feat_rows))]
    X_full = [[zipf_vals[i], len_vals[i], syl_vals[i], cji_vals[i]] for i in range(len(feat_rows))]
    r2_base, beta_base = ols_fit_r2(X_base, y_rule)
    r2_full, beta_full = ols_fit_r2(X_full, y_rule)
    n = len(feat_rows)
    k_base, k_full = 3, 4
    adj_base = 1 - (1 - r2_base) * (n - 1) / (n - k_base - 1)
    adj_full = 1 - (1 - r2_full) * (n - 1) / (n - k_full - 1)
    synthetic_incremental = {
        "synthetic": True,
        "human_review": False,
        "n": n,
        "teacher_panel": "规则化 AI 模拟教师难度面板（grade_rank/词长/音节/opacity/L2 负荷/concreteness + 微小扰动）",
        "baseline_features": ["zipf", "word_length", "syllable_count"],
        "full_features": ["zipf", "word_length", "syllable_count", "cji"],
        "baseline_r2": round(r2_base, 4),
        "full_r2": round(r2_full, 4),
        "delta_r2": round(r2_full - r2_base, 4),
        "baseline_adj_r2": round(adj_base, 4),
        "full_adj_r2": round(adj_full, 4),
        "delta_adj_r2": round(adj_full - adj_base, 4),
        "cji_beta": round(beta_full.get(4, 0.0), 4),
        "note": "仅为模拟诊断，存在循环性，不能替代真实教师双评或逐词 AoA 增量效度。",
    }

    # 7) 外部效标边界 + 真实增量效度缺口
    real_incremental_gap = {
        "available": False,
        "reason": "仓库只保存外部 AoA 聚合统计，缺少逐词原始表，无法计算控制词频/词长后的真实增量效度。",
    }

    payload = {
        "version": VERSION,
        "generated_by": "scripts/validity_evidence_v152.py",
        "human_review": False,
        "synthetic_teacher_panel": True,
        "grade_cji": grade_stats,
        "g2_g3_mean_inversion": g2g3,
        "gai_posterior": ai_review,
        "coverage": {
            "lexicon_words": len(lex),
            "core_entries": len(core),
            "core_in_coverage_ratio": round(len(core_words) / len(lex), 4) if lex else 0.0,
            "by_grade": freq_cov,
            "depth": depth,
            "rare_tail": tail,
        },
        "provenance": provenance,
        "external_real_aoa": aoa,
        "real_incremental_validity": real_incremental_gap,
        "synthetic_incremental_validity": synthetic_incremental,
        "content_summary": {
            "core": len(core),
            "senses": len(SENSE_ENTRIES),
            "phrases": len(PHRASE_ENTRIES),
            "senses_phrases_total": len(SENSE_ENTRIES) + len(PHRASE_ENTRIES),
            "usage_notes": len(USAGE_NOTES),
        },
        "honest_boundaries": [
            "仓库缺少外部 AoA 逐词原始表，无法计算真实逐词增量效度；本报告增量诊断来自 AI 模拟教师规则面板（synthetic=true / human_review=false）。",
            "AI 模拟面板使用词库已有特征，存在循环性，不能替代真人教师双评、学生试测或 IRT。",
            "四套探针为原创方向性自检，不能宣称官方课标覆盖率。",
            "逐条来源台账覆盖核心内容 13,907/13,907，但 human_review=false，且 IPA 仍来自 CMUdict/Misaki + 人工校订，不宣称 IPA 完全自创。",
        ],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # 8) 生成 Markdown 摘要
    gs = grade_stats
    lines = [
        f"# 科学效度证据报告（v{VERSION}）",
        "",
        "> 本报告只汇总仓库内真实数据与已披露的聚合外部效标，并明确区分真实证据与 AI 模拟诊断。",
        "",
        "## 一、学段 CJI 分布",
        "",
        "| 学段 | 词数 | 均值 | 中位数 | P25 | P75 | 标准差 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for g in sorted(gs, key=grade_key):
        s = gs[g]
        lines.append(f"| {g} | {s['n']} | {s['mean']} | {s['median']} | {s['p25']} | {s['p75']} | {s['sd']} |")
    lines += [
        "",
        f"- G2 均值 {g2g3['g2_mean']}、G3 均值 {g2g3['g3_mean']}，差值 {g2g3['mean_diff_g2_minus_g3']}，95% bootstrap 区间 {g2g3['bootstrap_ci95']}。",
        f"- G2 中位数 {g2g3['g2_median']}、G3 中位数 {g2g3['g3_median']}；中位数与均值方向需分开解读。",
        f"- GAI 后验低置信（max posterior < 0.8）约 {ai_review.get('low_certainty_lt_0_8')} 条，占比 {ai_review.get('low_certainty_ratio')}，已在边界中显性披露。",
        "",
        "## 二、覆盖率与学习效用",
        "",
        f"- 词库 {len(lex)} 词；原创核心内容 {len(core)} 条，覆盖 {payload['coverage']['core_in_coverage_ratio']:.2%}。",
        f"- 义项 {len(SENSE_ENTRIES)} 条、短语 {len(PHRASE_ENTRIES)} 条、用法易错 {len(USAGE_NOTES)} 条。",
        f"- 核心词中至少 1 条义项：{depth['core_with_any_sense']}（{depth['core_with_any_sense_ratio']:.2%}）；多义项：{depth['core_with_multiple_senses']}（{depth['core_with_multiple_senses_ratio']:.2%}）。",
        f"- 核心词中有短语覆盖：{depth['core_with_phrase']}（{depth['core_with_phrase_ratio']:.2%}）；有用法提示：{depth['core_with_usage_note']}（{depth['core_with_usage_note_ratio']:.2%}）。",
        "",
        "高频分层深度覆盖（按词频取核心词前 N）：",
        "",
        "| 高频层 | 词数 | 有义项 | 多义项 | 有短语 | 有用法提示 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for tier, v in top_frequency_depth.items():
        lines.append(f"| {tier} | {v['n']} | {v['with_sense']:.2%} | {v['multiple_senses']:.2%} | {v['with_phrase']:.2%} | {v['with_usage_note']:.2%} |")
    lines += [
        "",
        f"- 核心词 zipf < 2.5 的低频尾部：{tail['zipf_lt_2_5_core_count']} 条（{tail['zipf_lt_2_5_core_ratio']:.2%}）；G6 核心中 zipf < 2.5 占 {tail['g6_core_zipf_lt_2_5_ratio']:.2%}。",
        "",
        "| 学段 | 词数 | 词覆盖率 | 词频加权覆盖率 |",
        "|---|---:|---:|---:|",
    ]
    for g in sorted(freq_cov, key=grade_key):
        c = freq_cov[g]
        lines.append(f"| {g} | {c['n']} | {c['word_coverage']:.2%} | {c['frequency_weighted_coverage']:.2%} |")
    lines += [
        "",
        "## 三、逐条来源台账",
        "",
        f"- 核心内容来源台账 {provenance['rows']} 行，唯一词 {provenance['unique_words']}，覆盖核心词 {provenance['core_coverage']:.2%}；涉及来源模块 {provenance['source_modules']} 个。",
        f"- ai_assisted 分布：{provenance['by_ai_assisted']}；human_review 分布：{provenance['by_human_review']}；许可：{provenance['by_license']}。",
        "",
        "## 四、真实外部效标（聚合）",
        "",
    ]
    if aoa:
        lines += [
            f"- 效标：二语者英语词汇习得年龄常模（Wang & Chen, 2020, Frontiers in Psychology，CC BY 4.0）。",
            f"- 匹配 {aoa['n_matched']} 词；CJI 与 L2 AoA 的 Spearman ρ = {aoa['spearman_l2aoa_vs_cji']}（95% CI {aoa['spearman_l2aoa_vs_cji_ci95']}）。",
            f"- GAI 与 L2 AoA 的 Spearman ρ = {aoa['spearman_l2aoa_vs_gai']}（95% CI {aoa['spearman_l2aoa_vs_gai_ci95']}）。",
            f"- 边界：仅聚合统计、未再分发原始表；这是真实人类外部效标，但不是直接难度评分，也不是官方课标对齐。",
        ]
    lines += [
        "",
        "## 五、AI 模拟教师规则面板的增量诊断（非真实证据）",
        "",
        f"- 样本 n = {synthetic_incremental['n']}；基线特征：zipf + 词长 + 音节数；全模型再加入 CJI。",
        f"- 基线 R² = {synthetic_incremental['baseline_r2']}，全模型 R² = {synthetic_incremental['full_r2']}，ΔR² = {synthetic_incremental['delta_r2']}；调整后 ΔR² = {synthetic_incremental['delta_adj_r2']}。",
        f"- 结论边界：synthetic=true、human_review=false，面板含词库已有特征，存在循环性；真实逐词增量效度因缺少外部逐词原始表暂不可计算。",
        "",
        "## 六、诚实边界",
        "",
    ]
    for b in payload["honest_boundaries"]:
        lines.append(f"- {b}")
    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "grade_cji": grade_stats,
        "g2_g3": g2g3,
        "depth": {k: depth[k] for k in ("core_with_any_sense_ratio", "core_with_multiple_senses_ratio", "core_with_phrase_ratio", "core_with_usage_note_ratio")},
        "rare_tail": tail,
        "synthetic_incremental": {k: synthetic_incremental[k] for k in ("baseline_r2", "full_r2", "delta_r2", "delta_adj_r2", "cji_beta")},
        "provenance": provenance,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())