"""原创学习资料生成与质检管线（Content Generation & Materials，CGM-1.0）。

输入：已分级词库（含 CJI/GAI/学段/阶段等字段）。
输出：词表、词卡、练习纸、答案页与 manifest。
所有标题、中文指令、练习模板、排版与学习提示均由本项目原创生成；
不复制任何教材课文、单元标题、词典释义或例句。生成器不编造中文释义，
如需释义请在输入词表中提供合法的 ``meaning_zh`` 列。
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from . import __version__
from .core_content import core_for_word
from .grade_alignment import GRADE_BY_CODE
from .phonology import score_phonology_ipa
from .senses_phrases import senses_for_word

FRAMEWORK = "CGM-1.1"
WORD_LIST_COLUMNS = [
    "word",
    "ipa",
    "ipa_source",
    "pos",
    "register",
    "concreteness",
    "opacity",
    "zipf",
    "stage_code",
    "stage_name_zh",
    "cji",
    "gai",
    "grade_band",
    "grade_band_zh",
    "gai_ease",
    "l2_zh_load",
    "theme",
    "lemma_id",
    "content_flag",
    "meaning_zh",
    "example_original",
    "sense_count",
    "confidence",
    "evidence_ratio",
    "review_status",
    "source",
]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def select_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    band: Optional[str] = None,
    words: Optional[Sequence[str]] = None,
    limit: int = 12,
    theme: Optional[str] = None,
    min_gai: Optional[float] = None,
    max_gai: Optional[float] = None,
    exclude_flagged: bool = False,
    exclude_espeak: bool = False,
) -> List[Dict[str, Any]]:
    """按学段、主题、词表和 GAI 范围选词；结果按 GAI 升序、词频降序、单词升序。"""
    work: List[Dict[str, Any]] = [dict(r) for r in rows if r.get("word")]
    if band:
        code = band.strip().upper()
        if code not in GRADE_BY_CODE:
            raise ValueError(f"未知学段：{band!r}")
        work = [r for r in work if str(r.get("grade_band", "")).strip().upper() == code]
    if theme:
        t = theme.strip().lower()
        work = [r for r in work if str(r.get("theme", "general")).strip().lower() == t]
    if min_gai is not None:
        work = [r for r in work if _num(r.get("gai"), _num(r.get("cji"))) >= min_gai]
    if max_gai is not None:
        work = [r for r in work if _num(r.get("gai"), _num(r.get("cji"))) <= max_gai]
    if exclude_flagged:
        work = [r for r in work if str(r.get("content_flag", "none")).strip().lower() not in ("high", "medium")]
    if exclude_espeak:
        work = [r for r in work if "espeak" not in str(r.get("ipa_source", "")).lower()]
    if words:
        wanted = [w.strip().lower() for w in words if w.strip()]
        by_word = {str(r["word"]).strip().lower(): r for r in work}
        ordered: List[Dict[str, Any]] = []
        for w in wanted:
            if w in by_word:
                ordered.append(by_word[w])
        return ordered[: max(0, int(limit))]
    work.sort(
        key=lambda r: (
            _num(r.get("gai"), _num(r.get("cji"))),
            -_num(r.get("zipf"), 0.0),
            str(r.get("word", "")).lower(),
        )
    )
    return work[: max(0, int(limit))]


def _syllables(row: Mapping[str, Any]) -> Optional[int]:
    ipa = str(row.get("ipa", "")).strip()
    if not ipa:
        return None
    try:
        return int(score_phonology_ipa(ipa).syllables)
    except Exception:
        return None


def _zh_tip(row: Mapping[str, Any]) -> str:
    load = _num(row.get("l2_zh_load"), 0.0)
    if load >= 45:
        return "重点练习：先分解音素跟读，再遮住音标拼写；注意本词的中文母语迁移难点。"
    if load >= 25:
        return "需要关注：听辨并跟读目标音，再放入短语中练习。"
    return "常规跟读与拼写即可；把重点放在词义与用法。"


def generate_word_cards(rows: Sequence[Mapping[str, Any]], title: str) -> str:
    lines = [
        f"# {title}",
        "",
        "> 词卡由词阶 CiJie 原创模板生成；音标、分级与提示来自可审计的词库字段。",
        "> 中文释义与例句仅使用本项目原创种子库或调用者提供的合法内容；未覆盖词不编造释义，请按合法来源补充。",
        "",
    ]
    for i, r in enumerate(rows, start=1):
        word = str(r.get("word", "")).strip()
        lines += [f"## {i}. {word}", ""]
        ipa = str(r.get("ipa", "")).strip()
        if ipa:
            lines.append(f"- 音标：`/{ipa}/`" + (f"（来源：{r.get('ipa_source')}）" if r.get("ipa_source") else ""))
        syl = _syllables(r)
        if syl is not None:
            lines.append(f"- 音节数：{syl}")
        pos = str(r.get("pos", "")).strip()
        if pos:
            lines.append(f"- 词性：{pos}")
        stage = str(r.get("stage_code", "")).strip()
        stage_zh = str(r.get("stage_name_zh", "")).strip()
        if stage:
            lines.append(f"- 词阶：{stage} {stage_zh}（CJI {r.get('cji', '')}）")
        gb = str(r.get("grade_band", "")).strip()
        gbz = str(r.get("grade_band_zh", "")).strip()
        if gb:
            lines.append(f"- 学段建议：{gb} {gbz}（GAI {r.get('gai', '')}）")
        if r.get("theme"):
            lines.append(f"- 主题：{r.get('theme')}")
        if r.get("meaning_zh"):
            lines.append(f"- 中文释义：{r.get('meaning_zh')}")
        if r.get("lemma_id") and str(r.get("lemma_id")).lower() != word.lower():
            lines.append(f"- 词元：{r.get('lemma_id')}")
        if r.get("l2_zh_load"):
            lines.append(f"- 中文母语迁移负荷：{r.get('l2_zh_load')}/100")
        if r.get("content_flag") in ("medium", "high"):
            lines.append(f"- 内容提示：{r.get('content_flag')}（已默认后置到较高学段）")
        if r.get("example_original"):
            lines.append(f"- 原创例句：{r.get('example_original')}")
        if r.get("sense_count") and str(r.get("sense_count")).isdigit() and int(r["sense_count"]) > 1:
            lines.append(f"- 多义词条：{r.get('sense_count')} 个义项（见独立义项表）")
        lines.append(f"- 学习提示：{_zh_tip(r)}")
        lines.append("- 复习任务：朗读 3 遍 → 遮住音标拼写 → 用该词写一句原创英文句子。")
        if r.get("review_status"):
            lines.append(f"- 复核状态：{r.get('review_status')}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def generate_worksheet(rows: Sequence[Mapping[str, Any]], title: str) -> str:
    lines = [
        f"# {title}",
        "",
        "> 原创练习模板：所有题目均由本项目生成，不改编任何教材练习或课文。",
        "",
        "## 一、看音标，写单词",
        "",
    ]
    for i, r in enumerate(rows, start=1):
        ipa = str(r.get("ipa", "")).strip()
        lines.append(f"{i}. `/{ipa}/`　________________")
    lines += ["", "## 二、按音节数分类", "", "把下列单词抄到对应的格子里：", ""]
    words_line = "、".join(str(r.get("word", "")).strip() for r in rows)
    lines += [f"词库：{words_line}", "", "| 1 个音节 | 2 个音节 | 3 个及以上音节 |", "|---|---|---|"]
    for _ in range(max(3, (len(rows) + 2) // 3)):
        lines.append("|  |  |  |")
    lines += ["", "## 三、发音重点", "", "先跟读，再圈出你认为最需要练习的单词：", ""]
    lines += [f"- {r.get('word', '')}（`/{r.get('ipa', '')}/`）" for r in rows]
    lines += ["", "## 四、原创造句", "", "用下列单词各写一句英文句子（不得抄写现成课文或例句）：", ""]
    for i, r in enumerate(rows, start=1):
        lines += [f"{i}. **{r.get('word', '')}**", "   ____________________________________________________________"]
    examples = [(str(r.get("word", "")), str(r.get("example_original", "")).strip()) for r in rows if r.get("example_original")]
    if examples:
        lines += ["", "## 五、读原创例句，再仿写", "", "先读例句，再换一个场景写自己的句子：", ""]
        for w, ex in examples:
            lines += [f"- **{w}**：{ex}", "  - 我的句子：________________________________________________"]
        check_no = "六"
    else:
        check_no = "五"
    lines += [
        "",
        f"## {check_no}、自我检查",
        "",
        "- [ ] 我能独立读出每个单词。",
        "- [ ] 我能根据音标写出单词。",
        "- [ ] 我能按音节数分类。",
        "- [ ] 我写出了原创英文句子，并请老师或同伴检查。",
        "",
    ]
    return "\n".join(lines)


def generate_answer_key(rows: Sequence[Mapping[str, Any]], title: str) -> str:
    lines = [f"# {title} · 参考答案", "", "## 一、看音标写单词", ""]
    for i, r in enumerate(rows, start=1):
        lines.append(f"{i}. `/{r.get('ipa', '')}/` → **{r.get('word', '')}**")
    lines += ["", "## 二、音节分类", ""]
    for r in rows:
        syl = _syllables(r)
        lines.append(f"- {r.get('word', '')}：{syl if syl is not None else '—'} 个音节")
    lines += ["", "## 三、发音提示（参考）", ""]
    for r in rows:
        lines.append(f"- {r.get('word', '')}：中文母语迁移负荷 {r.get('l2_zh_load', '')}/100")
    lines += ["", "> 第四题没有标准答案；使用者的原创句子由教师或同伴按语法、词义与原创性检查。", ""]
    return "\n".join(lines)


def write_materials(
    rows: Sequence[Mapping[str, Any]],
    out_dir: str | Path,
    *,
    band: Optional[str] = None,
    theme: Optional[str] = None,
    title: Optional[str] = None,
) -> Dict[str, Any]:
    if not rows:
        raise ValueError("没有可用的词条，无法生成学习资料")
    # 用原创种子层补齐释义/例句；不覆盖调用者已提供的合法内容。
    prepared: List[Dict[str, Any]] = []
    for raw in rows:
        r = dict(raw)
        word = str(r.get("word", "")).strip().lower()
        seed = core_for_word(word)
        if seed:
            if not str(r.get("meaning_zh", "")).strip():
                r["meaning_zh"] = seed["meaning_zh"]
            if not str(r.get("example_original", "")).strip():
                r["example_original"] = seed["example_original"]
        n_senses = len(senses_for_word(word))
        r["sense_count"] = str(n_senses) if n_senses > 1 else ""
        prepared.append(r)
    rows = prepared
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    band_label = ""
    if band:
        b = GRADE_BY_CODE.get(band.strip().upper())
        band_label = f" · {b.code} {b.name_zh}" if b else f" · {band}"
    doc_title = title or f"词阶 CiJie 学习资料{band_label}"

    # word_list.tsv
    word_list_path = out / "word_list.tsv"
    with word_list_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=WORD_LIST_COLUMNS, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in WORD_LIST_COLUMNS})

    cards = generate_word_cards(rows, doc_title + " · 词卡")
    (out / "word_cards.md").write_text(cards, encoding="utf-8")
    worksheet = generate_worksheet(rows, doc_title + " · 练习纸")
    (out / "worksheet.md").write_text(worksheet, encoding="utf-8")
    answer_key = generate_answer_key(rows, doc_title)
    (out / "answer_key.md").write_text(answer_key, encoding="utf-8")

    manifest: Dict[str, Any] = {
        "framework": FRAMEWORK,
        "package_version": __version__,
        "title": doc_title,
        "band": band.strip().upper() if band else None,
        "theme": theme.strip().lower() if theme else None,
        "n_words": len(rows),
        "n_core_glossed": sum(1 for r in rows if str(r.get("meaning_zh", "")).strip()),
        "n_original_examples": sum(1 for r in rows if str(r.get("example_original", "")).strip()),
        "n_polysemous": sum(1 for r in rows if str(r.get("sense_count", "")).isdigit() and int(r["sense_count"]) > 1),
        "words": [str(r.get("word", "")) for r in rows],
        "files": ["word_list.tsv", "word_cards.md", "worksheet.md", "answer_key.md"],
        "originality": "所有标题、中文指令、词卡排版、练习模板与提示均为本项目原创；未复制教材、词典或第三方例句。",
        "source_license": "CiJie-Original-Content-1.0（作者保留版权，允许含商业用途的使用并须署名；第三方来源另见 docs/PROVENANCE.md）",
        "review_notice": "词库仍为自动辅助/curated 未复核版；正式出版或商用前请按复核队列完成人工审校。",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    check = validate_materials(out, [str(r.get("word", "")) for r in rows])
    manifest["checks"] = check
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def validate_materials(out_dir: str | Path, expected_words: Sequence[str]) -> Dict[str, Any]:
    """检查生成目录的完整性、词条覆盖与 manifest 计数。"""
    out = Path(out_dir)
    errors: List[str] = []
    files = ["word_list.tsv", "word_cards.md", "worksheet.md", "answer_key.md", "manifest.json"]
    for name in files:
        p = out / name
        if not p.exists():
            errors.append(f"缺少文件：{name}")
        elif p.stat().st_size == 0:
            errors.append(f"文件为空：{name}")
    if errors:
        return {"ok": False, "errors": errors, "n_expected": len(expected_words)}
    cards = (out / "word_cards.md").read_text(encoding="utf-8")
    sheet = (out / "worksheet.md").read_text(encoding="utf-8")
    key = (out / "answer_key.md").read_text(encoding="utf-8")
    with (out / "word_list.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        listed = [r.get("word", "") for r in csv.DictReader(fh, delimiter="\t")]
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    if listed != list(expected_words):
        errors.append("word_list.tsv 的词条或顺序与预期不一致")
    if manifest.get("n_words") != len(expected_words):
        errors.append("manifest.n_words 与预期不一致")
    for w in expected_words:
        if w not in cards:
            errors.append(f"词卡缺少：{w}")
        if w not in sheet:
            errors.append(f"练习纸缺少：{w}")
        if w not in key:
            errors.append(f"答案页缺少：{w}")
    return {
        "ok": not errors,
        "errors": errors,
        "n_expected": len(expected_words),
        "n_listed": len(listed),
    }