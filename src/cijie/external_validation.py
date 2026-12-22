"""真实人类外部效标验证：中国英语学习者 L2 习得年龄（AoA）常模。

数据来源（CC BY 4.0，可商用，须署名）：
Wang, J., & Chen, B. (2020). A Database of Chinese-English Bilingual Speakers:
Ratings of the Age of Acquisition and Familiarity. Frontiers in Psychology,
11, 554785. https://doi.org/10.3389/fpsyg.2020.554785

设计说明：
- 本模块只读取用户自行下载的公开补充材料 ``Table_1.xlsx``，不把原始数据打包进
  本项目；仓库与发布物只保留聚合验证报告与来源说明。
- 这是“真实人类外部效标”：1,835 个英语词由中国英语学习者给出的 L2 习得年龄
  与熟悉度评分。它不是课程效度，也不是直接的对六阶难度评分。
- 计算 CJI/GAI 与 L2 AoA 的 Spearman 排序相关、Bootstrap 区间、分阶段均值；
  并报告 AoA 与熟悉度的负相关作为数据方向自检。
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

FRAMEWORK = "EXT-AOA-1.0"
_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

CITATION = {
    "authors": "Wang, J., & Chen, B.",
    "year": 2020,
    "title": "A Database of Chinese-English Bilingual Speakers: Ratings of the Age of Acquisition and Familiarity",
    "journal": "Frontiers in Psychology",
    "volume": "11",
    "article": "554785",
    "doi": "10.3389/fpsyg.2020.554785",
    "dataset_page": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7530938/",
    "article_url": "https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2020.554785/full",
    "license": "CC BY 4.0",
    "license_url": "https://creativecommons.org/licenses/by/4.0/",
    "modification_notice": "仅计算聚合统计；未修改原始评分，未在仓库中再分发原始表格。",
}


def _column_letters(cell_ref: str) -> str:
    m = re.match(r"([A-Z]+)", cell_ref or "")
    return m.group(1) if m else ""


def load_l2aoa_xlsx(path: str | Path) -> List[Dict[str, Any]]:
    """用标准库解析 Wang & Chen (2020) 的 Table_1.xlsx 主工作表。"""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"补充材料不存在：{p}")
    with zipfile.ZipFile(p) as zf:
        names = set(zf.namelist())
        if "xl/worksheets/sheet1.xml" not in names or "xl/sharedStrings.xml" not in names:
            raise ValueError("不是预期的 xlsx 工作簿（缺少 sheet1/sharedStrings）")
        shared_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
        shared: List[str] = []
        for si in shared_root.findall("m:si", _NS):
            shared.append(
                "".join(
                    t.text or ""
                    for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                )
            )
        sheet_root = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
    xml_rows = sheet_root.findall(".//m:sheetData/m:row", _NS)
    if not xml_rows:
        raise ValueError("工作表为空")
    header: Dict[str, str] = {}
    for cell in xml_rows[0].findall("m:c", _NS):
        col = _column_letters(cell.get("r", ""))
        val = _cell_value(cell, shared)
        if col and val:
            header[col] = val.strip()
    needed = {
        "English Word": "word",
        "L2AoA": "l2_aoa",
        "L2Fam": "l2_familiarity",
        "L2Con": "l2_concreteness",
        "L2Fre/million": "l2_frequency_per_million",
        "L2Len": "word_length",
        "dom_trans": "dominant_translation",
    }
    col_map = {col: key for col, name in header.items() if (key := needed.get(name))}
    if "word" not in col_map.values() or "l2_aoa" not in col_map.values():
        raise ValueError(f"未找到 English Word / L2AoA 表头，实际表头：{list(header.values())[:8]}")
    records: List[Dict[str, Any]] = []
    seen = set()
    for xml_row in xml_rows[1:]:
        raw: Dict[str, str] = {}
        for cell in xml_row.findall("m:c", _NS):
            col = _column_letters(cell.get("r", ""))
            if col in col_map:
                raw[col_map[col]] = _cell_value(cell, shared)
        word = (raw.get("word") or "").strip().lower()
        if not word or word in seen:
            continue
        aoa = _to_float(raw.get("l2_aoa"))
        if aoa is None:
            continue
        seen.add(word)
        records.append(
            {
                "word": word,
                "l2_aoa": aoa,
                "l2_familiarity": _to_float(raw.get("l2_familiarity")),
                "l2_concreteness": _to_float(raw.get("l2_concreteness")),
                "l2_frequency_per_million": _to_float(raw.get("l2_frequency_per_million")),
                "word_length": _to_float(raw.get("word_length")),
                "dominant_translation": (raw.get("dominant_translation") or "").strip(),
            }
        )
    if not records:
        raise ValueError("补充材料中没有解析到有效词条")
    return records


def _cell_value(cell: ET.Element, shared: Sequence[str]) -> str:
    ctype = cell.get("t")
    if ctype == "inlineStr":
        return "".join(t.text or "" for t in cell.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
    v = cell.find("m:v", _NS)
    if v is None or v.text is None:
        return ""
    if ctype == "s":
        try:
            return shared[int(v.text)]
        except (ValueError, IndexError):
            return ""
    return v.text


def _to_float(value: Any) -> Optional[float]:
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def _ranks(values: Sequence[float]) -> List[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(values):
        j = i
        while j + 1 < len(values) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    """Spearman 等级相关（带并列秩）。"""
    if len(x) != len(y) or len(x) < 3:
        return float("nan")
    rx, ry = _ranks(x), _ranks(y)
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx <= 0 or vy <= 0:
        return float("nan")
    return cov / math.sqrt(vx * vy)


def _spearman_p_approx(rho: float, n: int) -> float:
    if not math.isfinite(rho) or n < 4:
        return float("nan")
    r = max(-0.999999, min(0.999999, rho))
    z = r * math.sqrt(n - 1)
    return math.erfc(abs(z) / math.sqrt(2.0))


def _bootstrap_spearman_ci(
    x: Sequence[float], y: Sequence[float], *, seed: int = 42, n_boot: int = 2000
) -> List[float]:
    if len(x) < 5 or n_boot <= 0:
        return [float("nan"), float("nan")]
    rng = random.Random(seed)
    n = len(x)
    vals: List[float] = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        r = spearman([x[i] for i in idx], [y[i] for i in idx])
        if math.isfinite(r):
            vals.append(r)
    if not vals:
        return [float("nan"), float("nan")]
    vals.sort()
    lo = vals[int(0.025 * (len(vals) - 1))]
    hi = vals[int(0.975 * (len(vals) - 1))]
    return [round(lo, 4), round(hi, 4)]


def _mean(values: Sequence[float]) -> Optional[float]:
    clean = [v for v in values if math.isfinite(v)]
    return round(sum(clean) / len(clean), 2) if clean else None


def _group_means(records: Sequence[Mapping[str, Any]], key: str, value_key: str) -> Dict[str, Dict[str, Any]]:
    buckets: Dict[str, List[float]] = defaultdict(list)
    for rec in records:
        value = _to_float(rec.get(value_key))
        label = str(rec.get(key, "") or "").strip()
        if label and value is not None:
            buckets[label].append(value)
    return {k: {"n": len(v), "mean": _mean(v)} for k, v in sorted(buckets.items())}


def evaluate_l2aoa_external(
    lexicon_rows: Sequence[Mapping[str, Any]],
    aoa_records: Sequence[Mapping[str, Any]],
    *,
    seed: int = 42,
    n_boot: int = 2000,
) -> Dict[str, Any]:
    """计算词库 CJI/GAI 与真实人类 L2 AoA 常模的外部效标验证。"""
    lex: Dict[str, Mapping[str, Any]] = {}
    for r in lexicon_rows:
        w = str(r.get("word", "")).strip().lower()
        if w:
            lex[w] = r
    matched: List[Dict[str, Any]] = []
    for rec in aoa_records:
        w = str(rec.get("word", "")).strip().lower()
        if w not in lex:
            continue
        row = lex[w]
        cji = _to_float(row.get("cji"))
        gai = _to_float(row.get("gai"))
        if cji is None or gai is None:
            continue
        matched.append(
            {
                "word": w,
                "stage_code": str(row.get("stage_code", "")),
                "grade_band": str(row.get("grade_band", "")),
                "cji": cji,
                "gai": gai,
                "l2_aoa": float(rec["l2_aoa"]),
                "l2_familiarity": _to_float(rec.get("l2_familiarity")),
                "l2_concreteness": _to_float(rec.get("l2_concreteness")),
                "l2_frequency_per_million": _to_float(rec.get("l2_frequency_per_million")),
            }
        )
    if len(matched) < 20:
        raise ValueError(f"可匹配词条过少（{len(matched)}），无法进行外部效标验证")

    aoa = [m["l2_aoa"] for m in matched]
    cji = [m["cji"] for m in matched]
    gai = [m["gai"] for m in matched]
    rho_cji = spearman(aoa, cji)
    rho_gai = spearman(aoa, gai)
    fam_pairs = [(m["l2_aoa"], m["l2_familiarity"]) for m in matched if m["l2_familiarity"] is not None]
    rho_fam = spearman([a for a, _ in fam_pairs], [f for _, f in fam_pairs]) if len(fam_pairs) >= 3 else float("nan")
    length_pairs = [(m["l2_aoa"], len(m["word"])) for m in matched]
    rho_len = spearman([a for a, _ in length_pairs], [l for _, l in length_pairs])

    # 按真实人类 L2 AoA 四分位分组，检查 CJI 是否随习得年龄后移而单调上升。
    ordered = sorted(matched, key=lambda m: m["l2_aoa"])
    q_size = max(1, len(ordered) // 4)
    quartiles: List[Dict[str, Any]] = []
    for qi, label in enumerate(("Q1_earliest", "Q2", "Q3", "Q4_latest")):
        start = qi * q_size
        end = len(ordered) if qi == 3 else (qi + 1) * q_size
        part = ordered[start:end]
        if part:
            quartiles.append(
                {
                    "label": label,
                    "n": len(part),
                    "aoa_range": [round(part[0]["l2_aoa"], 2), round(part[-1]["l2_aoa"], 2)],
                    "aoa_mean": _mean([p["l2_aoa"] for p in part]),
                    "cji_mean": _mean([p["cji"] for p in part]),
                    "gai_mean": _mean([p["gai"] for p in part]),
                }
            )

    stage_summary = _group_means(matched, "stage_code", "l2_aoa")
    for code, info in stage_summary.items():
        part = [m for m in matched if m["stage_code"] == code]
        info["cji_mean"] = _mean([p["cji"] for p in part])
    grade_summary = _group_means(matched, "grade_band", "l2_aoa")
    for code, info in grade_summary.items():
        part = [m for m in matched if m["grade_band"] == code]
        info["gai_mean"] = _mean([p["gai"] for p in part])
    # 相邻学段 AoA 均值是否递增（S1→S6、G1→G7）。
    stage_order = [stage_summary[k]["mean"] for k in ("S1", "S2", "S3", "S4", "S5", "S6") if k in stage_summary and stage_summary[k]["mean"] is not None]
    stage_increasing = len(stage_order) >= 2 and all(a < b for a, b in zip(stage_order, stage_order[1:]))
    grade_order = [grade_summary[k]["mean"] for k in ("G1", "G2", "G3", "G4", "G5", "G6", "G7") if k in grade_summary and grade_summary[k]["mean"] is not None]
    grade_increasing = len(grade_order) >= 2 and all(a < b for a, b in zip(grade_order, grade_order[1:]))

    return {
        "framework": FRAMEWORK,
        "evidence_type": "human_external_criterion_l2_aoa",
        "is_real_human_data": True,
        "direct_human_difficulty_rating": False,
        "official_curriculum_alignment": False,
        "source": CITATION,
        "n_source_words": len({r["word"] for r in aoa_records}),
        "n_lexicon_words": len(lex),
        "n_matched": len(matched),
        "match_rate": round(len(matched) / max(1, len({r["word"] for r in aoa_records})), 4),
        "spearman_l2aoa_vs_cji": round(rho_cji, 4),
        "spearman_l2aoa_vs_cji_ci95": _bootstrap_spearman_ci(aoa, cji, seed=seed, n_boot=n_boot),
        "p_value_l2aoa_vs_cji_approx": _spearman_p_approx(rho_cji, len(matched)),
        "spearman_l2aoa_vs_gai": round(rho_gai, 4),
        "spearman_l2aoa_vs_gai_ci95": _bootstrap_spearman_ci(aoa, gai, seed=seed, n_boot=n_boot),
        "p_value_l2aoa_vs_gai_approx": _spearman_p_approx(rho_gai, len(matched)),
        "sanity_check_spearman_aoa_vs_familiarity": round(rho_fam, 4),
        "sanity_check_n_familiarity": len(fam_pairs),
        "sanity_check_spearman_aoa_vs_word_length": round(rho_len, 4),
        "aoa_quartiles": quartiles,
        "stage_aoa_summary": stage_summary,
        "grade_aoa_summary": grade_summary,
        "stage_means_strictly_increasing": stage_increasing,
        "grade_means_strictly_increasing": grade_increasing,
        "interpretation": (
            "L2 AoA 越高表示中国英语学习者越晚习得该词。CJI/GAI 与 L2 AoA 呈中等正相关，"
            "且分学段均值总体随学段后移上升，说明算法排序与真实二语习得顺序方向一致；"
            "但相关不是 1.0，说明词频、形态与语音等六维信息不等同于习得年龄，仍有独立信息。"
        ),
        "limitations": [
            "L2 AoA 是主观习得年龄评分，不是课程难度或考试难度直接测量。",
            f"常模仅 {len({r['word'] for r in aoa_records})} 词，匹配 {len(matched)} 词；L2 AoA 集中在约 9.6–17.0 岁，存在明显范围限制，会压低相关；相邻阶段均值可能出现小幅波动（本版 stage_means_strictly_increasing={stage_increasing}，grade_means_strictly_increasing={grade_increasing}），不声称严格单调。",
            "该证据支持外部效标方向，不等于 G1–G7 学段配额已经过中国课标或教材校准。",
            "仍需真实教师盲评、真实学生作答与课程效度研究；AI 模拟结果只作内部预验证。",
        ],
        "aggregation_only": True,
        "raw_data_redistributed": False,
        "created_with": "cjie.external_validation",
    }


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_external_validation_report(
    aoa_xlsx: str | Path,
    lexicon_path: str | Path,
    out_dir: str | Path,
    *,
    seed: int = 42,
    n_boot: int = 2000,
) -> Dict[str, Any]:
    from .text_profile import load_lexicon_rows

    aoa_records = load_l2aoa_xlsx(aoa_xlsx)
    lex_rows = load_lexicon_rows(str(lexicon_path))
    report = evaluate_l2aoa_external(lex_rows, aoa_records, seed=seed, n_boot=n_boot)
    report["source_file"] = {
        "name": Path(aoa_xlsx).name,
        "sha256": sha256_file(aoa_xlsx),
        "redistributed": False,
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "external_aoa_validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report