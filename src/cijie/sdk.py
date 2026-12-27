"""词阶 CiJie 高层 SDK（v1.56）：面向老师、家长与开发者的最小可用接口。

设计原则：
- 默认输出“人能直接使用”的字段（学段、难度区间、释义、例句、易错提示），而不是 60 列原始表；
- CJI 是排序指标，默认同时给出 95% 区间与 GAI 学段概率，避免伪精确；
- 明确标注内容边界：AI 辅助原创内容 ``synthetic=true / human_review=false``，11 档预设不是官方课标。
"""

from __future__ import annotations

import math
import re
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __algorithm_version__, __version__
from .core_content import CORE_BY_WORD, core_for_word
from .evidence import evidence_profile
from .review_status import item_review_status
from .grade_alignment import SCHOOL_PRESETS, gai_level_posterior, select_school_preset
from .lemmatize import candidate_lemmas
from .lexicon import default_data_dir
from .senses_phrases import PHRASE_ENTRIES, senses_for_word
from .text_profile import load_lexicon_rows, profile_text, tokenize_text
from .usage_notes import usage_notes_for_word

BOUNDARY_NOTE = (
    "CJI 是相对难度排序指标，不是精确测量或官方课标；学段与 11 档学习包为原创可配置预设，"
    "不是官方词表或考试范围；释义/例句/用法为 AI 辅助原创内容（synthetic=true / human_review=false）。"
)
_PRESET_ORDER = list(SCHOOL_PRESETS)
_STOP = {
    "a", "an", "the", "to", "of", "in", "on", "at", "for", "with", "up", "down", "out", "off",
    "by", "from", "as", "and", "or", "be", "is", "are", "was", "were",
}
_GRADE_ORDER = [f"G{i}" for i in range(1, 8)]
_STAGE_ORDER = [f"S{i}" for i in range(1, 7)]
_TOKEN_SPLIT = re.compile(r"[,\n\r;，、\t]+")


def _f(value: Any) -> Optional[float]:
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _i(value: Any) -> Optional[int]:
    f = _f(value)
    return None if f is None else int(f)


def _median(values: Sequence[float]) -> Optional[float]:
    if not values:
        return None
    s = sorted(values)
    n = len(s)
    mid = n // 2
    return round(s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2.0, 2)


@lru_cache(maxsize=1)
def _rows() -> Tuple[Dict[str, str], ...]:
    path = default_data_dir() / "cijie_lexicon.tsv"
    return tuple(load_lexicon_rows(path))


@lru_cache(maxsize=1)
def _lex_map() -> Dict[str, Dict[str, str]]:
    return {str(r.get("word", "")).strip().lower(): r for r in _rows() if r.get("word")}


@lru_cache(maxsize=1)
def _phrase_index() -> Dict[str, List[Dict[str, str]]]:
    lex_words = set(_lex_map())
    out: Dict[str, List[Dict[str, str]]] = {}
    for e in PHRASE_ENTRIES:
        # v1.59：短语按全部实词中心词挂载（take care of → take / care；make a decision → make / decision），
        # 不再只挂到首个实词，查 care 或 decision 也能看到相关短语。
        tokens = re.findall(r"[a-z][a-z'-]*", str(e.get("phrase", "")).lower())
        explicit = str(e.get("word", "")).strip().lower()
        cands = []
        if explicit:
            cands.append(explicit)
        for t in tokens:
            if t in lex_words and t not in _STOP and t not in cands:
                cands.append(t)
        if not cands:
            for t in tokens:
                if t in lex_words and t not in cands:
                    cands.append(t)
        for head in cands:
            bucket = out.setdefault(head, [])
            if e not in bucket:
                bucket.append(e)
    return out


@lru_cache(maxsize=1)
def _preset_sets() -> Dict[str, frozenset]:
    rows = list(_rows())
    return {name: frozenset(str(r.get("word", "")).strip().lower() for r in select_school_preset(rows, name)) for name in _PRESET_ORDER}


def _resolve(query: str) -> Tuple[Optional[Dict[str, str]], str]:
    q = (query or "").strip().lower().replace("’", "'")
    q = q.strip(".,!?;:\"'()[]{}")
    if not q:
        return None, q
    lex = _lex_map()
    if q in lex:
        row = lex[q]
        # v1.59：词库内屈折形（was/is/broken 等）统一归到基础词元，matched_form 与 word 一致指向词元。
        if str(row.get("entry_type", "")).strip().lower() == "inflected":
            base = str(row.get("lemma", "")).strip().lower()
            if base and base != q and base in lex:
                return lex[base], base
        return row, q
    if q.endswith("'s") and q[:-2] in lex:
        return lex[q[:-2]], q[:-2]
    for cand in candidate_lemmas(q):
        if cand in lex:
            return lex[cand], cand
    return None, q


def _clean_ipa(ipa: str) -> str:
    return (ipa or "").strip().strip("/")


def _difficulty_notes(row: Mapping[str, Any], senses: Sequence[Mapping[str, Any]], usage: Sequence[Mapping[str, Any]]) -> List[str]:
    notes: List[str] = []
    zipf = _f(row.get("zipf"))
    cji, lo, hi = _f(row.get("cji")), _f(row.get("cji_low")), _f(row.get("cji_high"))
    margin = _f(row.get("gai_margin"))
    syl = _i(row.get("syllable_count"))
    conc = _f(row.get("concreteness"))
    if zipf is not None and zipf < 3.0:
        notes.append(f"词频较低（zipf {zipf:.2f}）")
    if hi is not None and lo is not None and (hi - lo) > 25:
        notes.append("难度区间较宽，建议结合真实作答复核")
    if margin is not None and margin < 5:
        notes.append("学段边界余量较小")
    if syl is not None and syl >= 4:
        notes.append(f"音节较多（{syl} 个）")
    if conc is not None and conc <= 2:
        notes.append("抽象度较高")
    if len(senses) >= 2:
        notes.append(f"多义词（{len(senses)} 个义项）")
    if usage:
        notes.append("有易错搭配提示")
    if str(row.get("register_est", "")).strip().lower() == "academic":
        notes.append("学术语域")
    return notes[:5]


def _word_record(row: Mapping[str, Any], *, include_content: bool = True, max_senses: int = 3, max_phrases: int = 3, max_usage: int = 3) -> Dict[str, Any]:
    word = str(row.get("word", "")).strip().lower()
    cji, lo, hi = _f(row.get("cji")), _f(row.get("cji_low")), _f(row.get("cji_high"))
    gai = _f(row.get("gai"))
    gap = _f(row.get("gai_margin"))
    post = gai_level_posterior(gai) if gai is not None else {}
    gai_level = max(post, key=post.get) if post else None
    gai_confidence = round(post.get(gai_level, 0.0), 4) if gai_level else None
    stage_p = {}
    raw_sp = str(row.get("stage_probability", "")).strip()
    for part in raw_sp.split(","):
        if ":" in part:
            k, v = part.split(":", 1)
            fv = _f(v)
            if fv is not None:
                stage_p[k.strip()] = round(fv, 4)
    rec: Dict[str, Any] = {
        "word": word,
        "ipa": _clean_ipa(str(row.get("ipa", ""))),
        "ipa_source": row.get("ipa_source", ""),
        "pos": row.get("pos", ""),
        "cji": cji,
        "cji_low": lo,
        "cji_high": hi,
        "cji_interval": [lo, hi] if lo is not None and hi is not None else None,
        "gai": gai,
        "gai_margin": gap,
        "gai_level": gai_level,
        "gai_confidence": gai_confidence,
        "gai_posterior": {k: round(v, 4) for k, v in post.items()},
        "grade_band": row.get("grade_band", ""),
        "grade_band_zh": row.get("grade_band_zh", ""),
        "zipf": _f(row.get("zipf")),
        "frequency_evidence": row.get("frequency_evidence", ""),
        "stage_code": row.get("stage_code", ""),
        "stage_name_zh": row.get("stage_name_zh", ""),
        "stage_probability": stage_p,
        "confidence": row.get("confidence", ""),
        "review_status": row.get("review_status", ""),
        "content_flag": row.get("content_flag", ""),
        # v1.59：对外暴露词元、词条类型、词族与次词性，便于上层做词形归并与多词性展示。
        "lemma": row.get("lemma", word) or word,
        "entry_type": row.get("entry_type", "base") or "base",
        "word_family_id": row.get("word_family_id", word) or word,
        "family_method": row.get("family_method", ""),
        "pos_secondary": row.get("pos_secondary", ""),
        "syllable_count": _i(row.get("syllable_count")),
        "themes": row.get("themes", ""),
        "source": f"cijie_lexicon_v{__version__}",
        "synthetic": True,
        "human_review": False,
    }
    senses = senses_for_word(word) if include_content else []
    phrases = _phrase_index().get(word, []) if include_content else []
    usage = usage_notes_for_word(word) if include_content else []
    core = core_for_word(word) if include_content else None
    rec["meaning_zh"] = (core or {}).get("meaning_zh")
    rec["example_original"] = (core or {}).get("example_original")
    rec["example_zh"] = (core or {}).get("example_zh")
    if include_content:
        rec["content_status"] = "available" if core else "missing"
        if not core:
            rec["missing_content"] = ["meaning_zh", "example_original", "example_zh"]
    else:
        rec["content_status"] = "not_requested"
    rec["senses_n"] = len(senses)
    rec["phrases_n"] = len(phrases)
    rec["usage_notes_n"] = len(usage)
    if include_content:
        rec["senses"] = [{"pos": s.get("pos"), "meaning_zh": s.get("meaning_zh"), "example_original": s.get("example_original"), "example_zh": s.get("example_zh", ""), "grade_band": s.get("grade_band")} for s in senses[:max_senses]]
        rec["phrases"] = [{"phrase": p.get("phrase"), "meaning_zh": p.get("meaning_zh"), "example_original": p.get("example_original"), "example_zh": p.get("example_zh", ""), "grade_band": p.get("grade_band")} for p in phrases[:max_phrases]]
        rec["usage_notes"] = [{"collocation": u.get("collocation"), "collocation_zh": u.get("collocation_zh"), "l1_pitfall_zh": u.get("l1_pitfall_zh"), "register": u.get("register"), "grade_band": u.get("grade_band"), "example_original": u.get("example_original"), "example_zh": u.get("example_zh")} for u in usage[:max_usage]]
    rec["difficulty_notes"] = _difficulty_notes(row, senses, usage)
    return rec


def list_presets() -> List[Dict[str, Any]]:
    """返回 11 档原创学段预设的公开元数据（含实际选词数与核心覆盖）。"""
    out: List[Dict[str, Any]] = []
    core_words = set(CORE_BY_WORD)
    for name in _PRESET_ORDER:
        cfg = SCHOOL_PRESETS[name]
        words = _preset_sets()[name]
        out.append({
            "name": name,
            "label": cfg.get("label", name),
            "target": cfg.get("target"),
            "selected": len(words),
            "max_band": cfg.get("max_band", ""),
            "selection_mode": cfg.get("selection_mode", ""),
            "reference": cfg.get("reference", ""),
            "core_coverage": round(len(words & core_words) / len(words), 4) if words else None,
            "is_official_curriculum": False,
            "note": "原创可配置累计预设，不是官方课标词表",
        })
    return out


def lookup_word(word: str, *, include_content: bool = True) -> Optional[Dict[str, Any]]:
    """按词形（含常见屈折）查询单个词；未收录返回 None。"""
    row, lemma = _resolve(word)
    if row is None:
        return None
    rec = _word_record(row, include_content=include_content)
    rec["query"] = (word or "").strip()
    rec["matched_form"] = lemma
    ev = evidence_profile()
    rec["evidence_level"] = ev["evidence_level"]
    rec["human_reviewed"] = ev["human_reviewed"]
    rec["calibrated"] = ev["calibrated"]
    rs = item_review_status("core", lemma)
    rec["content_review_status"] = rs["review_status"]
    rec["content_human_reviewed"] = rs["human_reviewed"] == "true"
    return rec


def batch_grade(words: Iterable[str], *, include_content: bool = False, target_preset: Optional[str] = None) -> Dict[str, Any]:
    """批量分级：返回已匹配词、未收录词与聚合摘要。"""
    if target_preset and target_preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知 target_preset: {target_preset!r}")
    target_words = _preset_sets()[target_preset] if target_preset else None
    results: List[Dict[str, Any]] = []
    unknown: List[str] = []
    seen = set()
    for raw in words:
        q = (raw or "").strip()
        if not q:
            continue
        row, lemma = _resolve(q)
        key = (lemma or q.lower())
        if key in seen:
            continue
        seen.add(key)
        if row is None:
            unknown.append(q.lower())
            continue
        rec = _word_record(row, include_content=include_content)
        rec["query"] = q
        rec["matched_form"] = lemma
        if target_words is not None:
            rec["in_target_preset"] = rec["word"] in target_words
        results.append(rec)
    return {"results": results, "unknown": unknown, "summary": _summary(results, unknown)}


def _summary(records: Sequence[Mapping[str, Any]], unknown: Sequence[str]) -> Dict[str, Any]:
    cjis = [float(r["cji"]) for r in records if r.get("cji") is not None]
    gais = [float(r["gai"]) for r in records if r.get("gai") is not None]
    grade_counts = {g: 0 for g in _GRADE_ORDER}
    stage_counts = {s: 0 for s in _STAGE_ORDER}
    low_gai = 0
    for r in records:
        if r.get("grade_band") in grade_counts:
            grade_counts[r["grade_band"]] += 1
        if r.get("stage_code") in stage_counts:
            stage_counts[r["stage_code"]] += 1
        if r.get("gai_confidence") is not None and float(r["gai_confidence"]) < 0.8:
            low_gai += 1
    n = len(records)
    return {
        "n_input_unique": n + len(unknown),
        "n_matched": n,
        "n_unknown": len(unknown),
        "mean_cji": round(sum(cjis) / len(cjis), 2) if cjis else None,
        "median_cji": _median(cjis),
        "mean_gai": round(sum(gais) / len(gais), 2) if gais else None,
        "grade_counts": grade_counts,
        "stage_counts": stage_counts,
        "low_gai_confidence_n": low_gai,
        "low_gai_confidence_share": round(low_gai / n, 4) if n else None,
    }


def _split_words(words: Any) -> List[str]:
    if isinstance(words, str):
        return [w.strip() for w in _TOKEN_SPLIT.split(words) if w.strip()]
    return [str(w).strip() for w in words if str(w).strip()]


def _build_plan(records: Sequence[Mapping[str, Any]], days: int = 7) -> Dict[str, Any]:
    days = max(1, min(int(days), 30))
    ordered = sorted(records, key=lambda r: (float(r.get("gai") or 0), -(float(r.get("zipf") or 0)), r.get("word", "")))
    per_day = max(1, math.ceil(len(ordered) / days)) if ordered else 0
    new_by_day = {d: [r["word"] for r in ordered[(d - 1) * per_day: d * per_day]] for d in range(1, days + 1)}
    schedule = []
    for d in range(1, days + 1):
        review: List[str] = []
        for off in (1, 3, 7):
            if d - off >= 1:
                review.extend(new_by_day.get(d - off, []))
        schedule.append({"day": d, "new": new_by_day[d], "new_count": len(new_by_day[d]), "review": review, "review_count": len(review)})
    return {
        "days": days,
        "daily_new": per_day,
        "order_rule": "按 GAI 由易到难，同 GAI 按词频降序，再按字母序；复习间隔 1/3/7 天（短计划）",
        "introduced_total": len(ordered),
        "words": [r["word"] for r in ordered],
        "schedule": schedule,
    }


def analyze_wordlist(
    words: Any,
    *,
    target_preset: Optional[str] = None,
    days: int = 7,
    include_content: bool = True,
    include_markdown: bool = False,
    max_records: int = 2000,
) -> Dict[str, Any]:
    """对一份词表做“60 秒学段画像”：难度分布、11 档预设覆盖、超纲词与学习路径。"""
    if target_preset and target_preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知 target_preset: {target_preset!r}")
    if int(days) < 1 or int(days) > 30:
        raise ValueError(f"days 必须在 1–30 之间，当前 {days}")
    raw_words = _split_words(words)
    if len(raw_words) > max_records:
        raise ValueError(f"词表过大：最多 {max_records} 个词，当前 {len(raw_words)}")
    graded = batch_grade(raw_words, include_content=False)
    records = graded["results"]
    unknown = graded["unknown"]
    preset_sets = _preset_sets()
    matched_words = [r["word"] for r in records]
    coverage = []
    recommended = None
    for name in _PRESET_ORDER:
        pwords = preset_sets[name]
        hit = [w for w in matched_words if w in pwords]
        cov = round(len(hit) / len(matched_words), 4) if matched_words else None
        coverage.append({
            "preset": name,
            "label": SCHOOL_PRESETS[name].get("label", name),
            "target": SCHOOL_PRESETS[name].get("target"),
            "covered": len(hit),
            "coverage": cov,
            "meets_90pct": bool(cov is not None and cov >= 0.9),
        })
        if recommended is None and cov is not None and cov >= 0.9:
            recommended = name
    effective_target = target_preset or recommended or "cet6_core"
    tset = preset_sets[effective_target]
    for r in records:
        r["in_target_preset"] = r["word"] in tset
    if include_content:
        for r, full in zip(records, batch_grade(matched_words, include_content=True)["results"]):
            for k in ("meaning_zh", "example_original", "example_zh", "senses", "phrases", "usage_notes", "senses_n", "phrases_n", "usage_notes_n", "difficulty_notes"):
                r[k] = full.get(k)
    target_hit = [r for r in records if r["in_target_preset"]]
    need_learn = [r for r in records if not r["in_target_preset"]]
    plan = _build_plan(need_learn, days=days)
    report: Dict[str, Any] = {
        "schema": "cijie-wordlist-report-1.0",
        "version": __version__,
        "algorithm_version": __algorithm_version__,
        "generated_for": "wordlist",
        "summary": graded["summary"],
        "unknown_words": unknown,
        "recommended_preset": recommended,
        "target_preset": effective_target,
        "target_preset_label": SCHOOL_PRESETS[effective_target].get("label", effective_target),
        "target_preset_covered": len(target_hit),
        "target_preset_coverage": round(len(target_hit) / len(records), 4) if records else None,
        "target_preset_need_learning": len(need_learn),
        "preset_coverage": coverage,
        "grade_counts": graded["summary"]["grade_counts"],
        "stage_counts": graded["summary"]["stage_counts"],
        "records": records,
        "learning_plan": plan,
        "boundaries": [BOUNDARY_NOTE, "未收录词不参与统计；如需评估新词可改用零标注 analyze 接口并注明无词频证据。"],
        "synthetic": True,
        "human_review": False,
    }
    if include_markdown:
        report["markdown"] = render_wordlist_markdown(report)
    return report


def _md_cell(text: Any, width: int = 48) -> str:
    s = "" if text is None else str(text)
    s = s.replace("|", "\\|").replace("\n", " ").strip()
    return s if len(s) <= width else s[: width - 1] + "…"


def render_wordlist_markdown(report: Mapping[str, Any]) -> str:
    s = report.get("summary", {})
    lines: List[str] = [
        "# 词阶 CiJie 学段词表画像",
        "",
        f"- 版本：{report.get('version')}（{report.get('algorithm_version')}）",
        f"- 输入词数（去重）：{s.get('n_input_unique')}；已匹配：{s.get('n_matched')}；未收录：{s.get('n_unknown')}",
        f"- 推荐学段预设：`{report.get('recommended_preset') or '无（词表跨度过大，建议分学段处理）'}`；目标预设：`{report.get('target_preset')}`（{report.get('target_preset_label')}）",
        f"- 目标预设覆盖：{report.get('target_preset_covered')} / {s.get('n_matched')}（{(report.get('target_preset_coverage') or 0) * 100:.1f}%）；需补学：{report.get('target_preset_need_learning')}",
        f"- 平均 CJI：{s.get('mean_cji')}（中位数 {s.get('median_cji')}）；平均 GAI：{s.get('mean_gai')}",
        f"- GAI 低置信（<0.8）：{s.get('low_gai_confidence_n')} / {s.get('n_matched')}（{(s.get('low_gai_confidence_share') or 0) * 100:.1f}%）",
        "",
        "## 学段分布（G1–G7）",
        "",
        "| 学段 | 词数 | 占比 |",
        "|---|---:|---:|",
    ]
    n = max(1, s.get("n_matched") or 1)
    for g in _GRADE_ORDER:
        c = report.get("grade_counts", {}).get(g, 0)
        lines.append(f"| {g} | {c} | {c / n * 100:.1f}% |")
    lines += ["", "## 11 档原创学段预设覆盖", "", "| 预设 | 说明 | 目标量 | 覆盖词数 | 覆盖率 | ≥90% |", "|---|---|---:|---:|---:|:---:|"]
    for row in report.get("preset_coverage", []):
        cov = row.get("coverage")
        lines.append(
            f"| `{row['preset']}` | {_md_cell(row.get('label'), 24)} | {row.get('target')} | {row.get('covered')} | "
            f"{(cov or 0) * 100:.1f}% | {'是' if row.get('meets_90pct') else '否'} |"
        )
    lines += ["", "## 词表明细（按输入顺序，最多 40 条）", "", "| 单词 | 音标 | CJI [95% 区间] | GAI | 学段 | 释义 | 难度提示 | 在目标预设 |", "|---|---|---:|---:|---|---|---|:---:|"]
    for r in report.get("records", [])[:40]:
        cji = r.get("cji")
        interval = r.get("cji_interval")
        cji_s = f"{cji:.1f}" if cji is not None else "-"
        if interval:
            cji_s += f" [{interval[0]:.1f}, {interval[1]:.1f}]"
        lines.append(
            f"| {_md_cell(r.get('word'), 20)} | /{_md_cell(r.get('ipa'), 24)}/ | {cji_s} | {r.get('gai')} | "
            f"{r.get('grade_band')} {_md_cell(r.get('grade_band_zh'), 10)} | {_md_cell(r.get('meaning_zh') or '（未收录核心释义）', 26)} | "
            f"{_md_cell('；'.join(r.get('difficulty_notes') or []) or '-', 36)} | {'是' if r.get('in_target_preset') else '否'} |"
        )
    if len(report.get("records", [])) > 40:
        lines.append(f"\n> 仅展示前 40 条，完整记录见 JSON（共 {len(report.get('records', []))} 条）。")
    plan = report.get("learning_plan", {})
    lines += ["", f"## {plan.get('days', 7)} 天学习路径（针对目标预设外需补学词）", "", f"- 排序规则：{plan.get('order_rule')}", "", "| 天 | 新词 | 复习 |", "|---:|---|---|"]
    for d in plan.get("schedule", []):
        new = ", ".join(d.get("new") or []) or "-"
        rev = ", ".join(d.get("review") or []) or "-"
        lines.append(f"| Day {d['day']} | {_md_cell(new, 80)} | {_md_cell(rev, 80)} |")
    if not plan.get("words"):
        lines.append("\n> 输入词均在目标预设内，无需补学；可提高目标预设或直接生成间隔复习计划。")
    lines += ["", "## 边界说明", ""]
    for b in report.get("boundaries", []):
        lines.append(f"- {b}")
    lines.append("")
    return "\n".join(lines)


def analyze_text(text: str, *, known_preset: Optional[str] = None, days: int = 7) -> Dict[str, Any]:
    """对一段英文文本做学段画像（词形还原 + 预设覆盖 + 难词列表）。"""
    if known_preset and known_preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知 known_preset: {known_preset!r}")
    if int(days) < 1 or int(days) > 30:
        raise ValueError(f"days 必须在 1–30 之间，当前 {days}")
    rows = list(_rows())
    known_band = None
    if known_preset:
        known_band = SCHOOL_PRESETS[known_preset].get("max_band") or None
    prof = profile_text(text or "", rows, known_band=known_band)
    tokens = tokenize_text(text or "")
    unique = list(dict.fromkeys(tokens))
    wl = analyze_wordlist(unique, target_preset=known_preset, days=days, include_content=False, max_records=2000)
    hard = sorted(wl["records"], key=lambda r: (float(r.get("gai") or 0), -(float(r.get("zipf") or 0))), reverse=True)[:10]
    return {
        "schema": "cijie-text-report-1.0",
        "version": __version__,
        "algorithm_version": __algorithm_version__,
        "known_preset": known_preset,
        "profile": prof,
        "preset_coverage": wl["preset_coverage"],
        "recommended_preset": wl["recommended_preset"],
        "target_preset": wl["target_preset"],
        "difficult_words": [
            {"word": r["word"], "cji": r["cji"], "gai": r["gai"], "grade_band": r["grade_band"], "grade_band_zh": r["grade_band_zh"], "zipf": r["zipf"], "in_target_preset": r.get("in_target_preset")}
            for r in hard
        ],
        "learning_plan": wl["learning_plan"],
        "boundaries": [BOUNDARY_NOTE, "文本画像基于词库匹配与词形还原，不处理语义消歧、短语级难度或句法复杂度。"],
        "synthetic": True,
        "human_review": False,
    }


__all__ = [
    "BOUNDARY_NOTE",
    "list_presets",
    "lookup_word",
    "batch_grade",
    "analyze_wordlist",
    "analyze_text",
    "render_wordlist_markdown",
]


def export_teacher_pack(
    *,
    words: Optional[Iterable[str]] = None,
    preset: Optional[str] = None,
    out_dir: str | Path,
    limit: int = 40,
    bundle: bool = True,
    generated_at: Optional[str] = None,
) -> Dict[str, Any]:
    """导出教师产品包（延迟导入以避免与 exporters 循环依赖）。"""
    from .teacher_pack import export_teacher_pack as _impl

    return _impl(
        words=words, preset=preset, out_dir=out_dir, limit=limit, bundle=bundle, generated_at=generated_at
    )
