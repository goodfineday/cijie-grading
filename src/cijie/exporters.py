"""v1.57 多端学习导出层：把 CiJie 分级结果变成可直接使用的学习材料。

导出格式全部由标准库生成，不依赖第三方库、不复制任何外部词表或模板：
- ``json`` / ``csv``：结构化词表与 Excel 友好表格；
- ``anki``：Anki 可导入 TSV（正面=单词+音标，背面=词性+释义+原创例句，标签=CJiJie 学段）；
- ``quizlet``：Quizlet 可导入两列 TSV；
- ``xlsx``：最小 OOXML 工作簿（词表 + 说明页），可用 Excel/WPS/LibreOffice 打开；
- ``html``：自包含 A4 打印页，浏览器直接打印或另存 PDF；
- ``miniprogram``：小程序离线包（manifest.json + words.jsonl + plan.json）；
- ``bundle``：把以上文件打成确定性 ZIP，并附 SHA-256 清单。

边界：词表与内容均为本项目原创/自有版权；释义、例句、用法是 AI 辅助原创内容
（``synthetic=true / human_review=false``），11 档预设不是官方课标。
"""

from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple
from xml.sax.saxutils import escape as xml_escape

from . import __algorithm_version__, __version__
from .grade_alignment import SCHOOL_PRESETS, select_school_preset
from .sdk import BOUNDARY_NOTE, lookup_word
from .text_profile import load_lexicon_rows

EXPORT_SCHEMA = "cijie-export-1.0"
DEFAULT_FORMATS = ("json", "csv", "anki", "quizlet", "xlsx", "html", "miniprogram")
MAX_EXPORT_WORDS = 6000
_FORMAT_ALIASES = {
    "all": "all",
    "json": "json",
    "csv": "csv",
    "anki": "anki",
    "anki_tsv": "anki",
    "quizlet": "quizlet",
    "xlsx": "xlsx",
    "excel": "xlsx",
    "html": "html",
    "print": "html",
    "miniprogram": "miniprogram",
    "mp": "miniprogram",
}
_XLSX_COLUMNS: Tuple[Tuple[str, str, int], ...] = (
    ("word", "单词", 18),
    ("ipa", "音标", 18),
    ("pos", "词性", 10),
    ("meaning_zh", "中文释义", 24),
    ("example_original", "原创例句", 48),
    ("example_zh", "例句译文", 36),
    ("senses_text", "义项", 36),
    ("phrases_text", "常用短语", 36),
    ("usage_text", "易错用法", 36),
    ("cji", "CJI", 9),
    ("cji_low", "CJI 下限", 10),
    ("cji_high", "CJI 上限", 10),
    ("gai", "GAI", 9),
    ("grade_band", "学段", 8),
    ("grade_band_zh", "学段中文", 16),
    ("zipf", "词频 zipf", 10),
    ("themes", "话题", 24),
    ("content_status", "内容状态", 12),
)


def _esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _clean_line(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value if value is not None else "")).strip()


def _write_text_lf(path: Path, text: str, *, encoding: str = "utf-8") -> Path:
    """跨平台按 LF 写入并原子替换，避免 Windows/Linux 生成字节不一致。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding=encoding, newline="\n") as fh:
        fh.write(text)
    tmp.replace(path)
    return path


def _write_bytes_atomic(path: Path, data: bytes) -> Path:
    """原子写入二进制内容（先写同目录临时文件，再替换）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)
    return path


def _as_float(value: Any) -> Optional[float]:
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def normalize_formats(formats: Optional[Iterable[str]]) -> List[str]:
    if formats is None:
        return list(DEFAULT_FORMATS)
    raw = [str(f).strip().lower() for f in formats if str(f).strip()]
    if not raw or "all" in raw:
        return list(DEFAULT_FORMATS)
    out: List[str] = []
    for f in raw:
        key = _FORMAT_ALIASES.get(f, f)
        if key not in DEFAULT_FORMATS:
            raise ValueError(f"未知导出格式：{f!r}（可选：{', '.join(DEFAULT_FORMATS)}）")
        if key not in out:
            out.append(key)
    return out


def preset_word_list(preset: str) -> List[str]:
    """按学段预设的稳定选词顺序返回单词列表。"""
    key = (preset or "").strip().lower()
    if key not in SCHOOL_PRESETS:
        raise ValueError(f"未知学段预设：{preset!r}（可选：{', '.join(SCHOOL_PRESETS)}）")
    rows = load_lexicon_rows(Path(__file__).resolve().parent / "data" / "cijie_lexicon.tsv")
    selected = select_school_preset(rows, key)
    return [str(r.get("word", "")).strip().lower() for r in selected if str(r.get("word", "")).strip()]


def resolve_export_records(
    words: Optional[Iterable[str]] = None,
    *,
    preset: Optional[str] = None,
    include_content: bool = True,
    max_words: int = MAX_EXPORT_WORDS,
) -> Tuple[List[Dict[str, Any]], List[str], Dict[str, Any]]:
    """把预设或显式词表解析成导出记录（含词形还原、去重与上限保护）。"""
    source: Dict[str, Any]
    if words is not None:
        raw_words = [str(w).strip() for w in words if str(w).strip()]
        if not raw_words:
            raise ValueError("导出词表为空")
        if len(raw_words) > max_words:
            raise ValueError(f"导出词表过大：最多 {max_words} 个词，当前 {len(raw_words)}")
        source = {"type": "wordlist", "preset": preset}
    elif preset:
        preset_key = str(preset).strip().lower()
        if preset_key not in SCHOOL_PRESETS:
            raise ValueError(f"未知学段预设：{preset!r}")
        raw_words = preset_word_list(preset_key)
        source = {"type": "preset", "preset": preset_key, "label": SCHOOL_PRESETS[preset_key].get("label", preset_key)}
    else:
        raise ValueError("必须提供 words 或 preset 之一")

    records: List[Dict[str, Any]] = []
    unknown: List[str] = []
    seen = set()
    for raw in raw_words:
        rec = lookup_word(raw, include_content=include_content)
        if rec is None:
            w = raw.lower()
            if w not in unknown:
                unknown.append(w)
            continue
        word = rec["word"]
        if word in seen:
            continue
        seen.add(word)
        records.append(rec)
        if len(records) >= max_words:
            break
    if not records:
        raise ValueError("没有任何单词匹配到 CiJie 词库，无法导出")
    return records, unknown, source


def _senses_text(rec: Mapping[str, Any]) -> str:
    parts = []
    for s in rec.get("senses") or []:
        parts.append(f"{s.get('pos', '')} {s.get('meaning_zh', '')}".strip())
    return "；".join(p for p in parts if p)


def _phrases_text(rec: Mapping[str, Any]) -> str:
    parts = []
    for p in rec.get("phrases") or []:
        parts.append(f"{p.get('phrase', '')}：{p.get('meaning_zh', '')}".strip("："))
    return "；".join(p for p in parts if p)


def _usage_text(rec: Mapping[str, Any]) -> str:
    parts = []
    for u in rec.get("usage_notes") or []:
        c = str(u.get("collocation") or "").strip()
        zh = str(u.get("collocation_zh") or "").strip()
        pit = str(u.get("l1_pitfall_zh") or "").strip()
        piece = f"{c}（{zh}）" if c else zh
        if pit:
            piece += f"：{pit}"
        if piece:
            parts.append(piece)
    return "；".join(parts)


def _flat_record(rec: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "word": rec.get("word", ""),
        "ipa": rec.get("ipa", ""),
        "pos": rec.get("pos", ""),
        "meaning_zh": rec.get("meaning_zh") or "",
        "example_original": rec.get("example_original") or "",
        "example_zh": rec.get("example_zh") or "",
        "senses_text": _senses_text(rec),
        "phrases_text": _phrases_text(rec),
        "usage_text": _usage_text(rec),
        "cji": rec.get("cji"),
        "cji_low": rec.get("cji_low"),
        "cji_high": rec.get("cji_high"),
        "gai": rec.get("gai"),
        "grade_band": rec.get("grade_band", ""),
        "grade_band_zh": rec.get("grade_band_zh", ""),
        "zipf": rec.get("zipf"),
        "themes": rec.get("themes", ""),
        "content_status": rec.get("content_status", ""),
    }


def build_export_manifest(
    records: Sequence[Mapping[str, Any]],
    *,
    source: Mapping[str, Any],
    unknown_words: Sequence[str],
    generated_at: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "schema": EXPORT_SCHEMA,
        "version": __version__,
        "algorithm_version": __algorithm_version__,
        "source": dict(source),
        "count": len(records),
        "unknown_count": len(unknown_words),
        "unknown_words": list(unknown_words),
        "generated_at": generated_at,
        "synthetic": True,
        "human_review": False,
        "is_official_curriculum": False,
        "boundary": BOUNDARY_NOTE,
        "files": {},
    }


def write_json_export(records: Sequence[Mapping[str, Any]], out_dir: Path, manifest: Mapping[str, Any]) -> Path:
    path = out_dir / "words.json"
    payload = {
        "schema": EXPORT_SCHEMA,
        "version": __version__,
        "algorithm_version": __algorithm_version__,
        "source": manifest.get("source"),
        "count": len(records),
        "synthetic": True,
        "human_review": False,
        "boundary": BOUNDARY_NOTE,
        "words": [dict(r) for r in records],
    }
    _write_text_lf(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return path


def write_csv_export(records: Sequence[Mapping[str, Any]], out_dir: Path) -> Path:
    """写出 UTF-8 BOM + LF 的 CSV，并保证原子替换（失败不留半截文件）。"""
    path = out_dir / "words.csv"
    fields = [k for k, _, _ in _XLSX_COLUMNS]
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for rec in records:
        w.writerow(_flat_record(rec))
    _write_bytes_atomic(path, ("\ufeff" + buf.getvalue()).encode("utf-8"))
    return path


def _anki_front(rec: Mapping[str, Any]) -> str:
    word = _esc(rec.get("word", ""))
    ipa = _clean_line(rec.get("ipa", ""))
    if ipa:
        return f"<b>{word}</b><br><span style=\"color:#555\">/{_esc(ipa)}/</span>"
    return f"<b>{word}</b>"


def _anki_back(rec: Mapping[str, Any]) -> str:
    parts: List[str] = []
    pos = _clean_line(rec.get("pos", ""))
    meaning = _clean_line(rec.get("meaning_zh", ""))
    if pos or meaning:
        parts.append(f"<b>{_esc(pos)}</b> {_esc(meaning)}".strip())
    example = _clean_line(rec.get("example_original", ""))
    if example:
        parts.append(f"<i>{_esc(example)}</i>")
    example_zh = _clean_line(rec.get("example_zh", ""))
    if example_zh:
        parts.append(f"<span style=\"color:#555\">{_esc(example_zh)}</span>")
    usage = _clean_line(_usage_text(rec))
    if usage:
        parts.append(f"<span style=\"color:#8a4b08\">易错：{_esc(usage)}</span>")
    return "<br>".join(parts) if parts else _esc(rec.get("word", ""))


def _anki_tags(rec: Mapping[str, Any], source: Mapping[str, Any]) -> str:
    tags = ["CiJie"]
    grade = _clean_line(rec.get("grade_band", ""))
    if grade:
        tags.append(f"CiJie::{grade}")
    preset = source.get("preset") if isinstance(source, Mapping) else None
    if preset:
        tags.append(f"CiJie::preset_{preset}")
    return " ".join(tags)


def write_anki_export(records: Sequence[Mapping[str, Any]], out_dir: Path, manifest: Mapping[str, Any]) -> Path:
    path = out_dir / "anki_import.tsv"
    source = manifest.get("source") or {}
    lines = ["#separator:tab\n", "#html:true\n", "#columns:Front\tBack\tTags\n"]
    for rec in records:
        front = _anki_front(rec)
        back = _anki_back(rec)
        tags = _anki_tags(rec, source)
        lines.append("\t".join([front, back, tags]) + "\n")
    return _write_text_lf(path, "".join(lines))


def write_quizlet_export(records: Sequence[Mapping[str, Any]], out_dir: Path) -> Path:
    path = out_dir / "quizlet_import.tsv"
    lines: List[str] = []
    for rec in records:
        term = _clean_line(rec.get("word", ""))
        ipa = _clean_line(rec.get("ipa", ""))
        if ipa:
            term = f"{term} /{ipa}/"
        definition = _clean_line(rec.get("meaning_zh", ""))
        example = _clean_line(rec.get("example_original", ""))
        example_zh = _clean_line(rec.get("example_zh", ""))
        if example:
            block = example + (f" | {example_zh}" if example_zh else "")
            definition = f"{definition} | {block}" if definition else block
        term = term.replace("\t", " ")
        definition = definition.replace("\t", " ")
        lines.append(f"{term}\t{definition}\n")
    return _write_text_lf(path, "".join(lines))


def _col_letter(index: int) -> str:
    out = ""
    while index > 0:
        index, rem = divmod(index - 1, 26)
        out = chr(65 + rem) + out
    return out


def _xlsx_cell(ref: str, value: Any, style: int = 0) -> str:
    if value is None or value == "":
        return f'<c r="{ref}" s="{style}"/>'
    if isinstance(value, bool):
        value = str(value)
    if isinstance(value, (int, float)):
        return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'
    text = xml_escape(str(value))
    return f'<c r="{ref}" t="inlineStr" s="{style}"><is><t xml:space="preserve">{text}</t></is></c>'


def _xlsx_sheet_xml(rows: Sequence[Sequence[Any]], *, header: bool = True, widths: Sequence[int] = ()) -> str:
    cols_xml = ""
    if widths:
        pieces = []
        for i, w in enumerate(widths, start=1):
            pieces.append(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>')
        cols_xml = "<cols>" + "".join(pieces) + "</cols>"
    row_xml = []
    for r_idx, row in enumerate(rows, start=1):
        cells = []
        for c_idx, val in enumerate(row, start=1):
            ref = f"{_col_letter(c_idx)}{r_idx}"
            style = 1 if header and r_idx == 1 else (2 if isinstance(val, str) and len(val) > 28 else 0)
            cells.append(_xlsx_cell(ref, val, style))
        row_xml.append(f'<row r="{r_idx}">' + "".join(cells) + "</row>")
    dim = f"A1:{_col_letter(max((len(r) for r in rows), default=1))}{max(len(rows), 1)}"
    freeze = '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>' if header and len(rows) > 1 else '<sheetViews><sheetView workbookViewId="0"/></sheetViews>'
    autofilter = f'<autoFilter ref="{dim}"/>' if header and len(rows) > 1 else ""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        + freeze
        + cols_xml
        + "<sheetData>"
        + "".join(row_xml)
        + "</sheetData>"
        + autofilter
        + "</worksheet>"
    )


def _xlsx_styles_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="3"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF2F5597"/><bgColor indexed="64"/></patternFill></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="3">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"><alignment vertical="top"/></xf>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"><alignment horizontal="center" vertical="center"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>'
        '</cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        '</styleSheet>'
    )


def write_xlsx_export(records: Sequence[Mapping[str, Any]], out_dir: Path, manifest: Mapping[str, Any]) -> Path:
    path = out_dir / "cijie_words.xlsx"
    flat = [_flat_record(r) for r in records]
    header = [label for _, label, _ in _XLSX_COLUMNS]
    widths = [w for _, _, w in _XLSX_COLUMNS]
    rows: List[List[Any]] = [header]
    for row in flat:
        rows.append([row.get(key) if row.get(key) not in (None, "") else "" for key, _, _ in _XLSX_COLUMNS])
    sheet1 = _xlsx_sheet_xml(rows, header=True, widths=widths)

    source = manifest.get("source") or {}
    info_rows: List[List[Any]] = [
        ["项目", "内容"],
        ["导出格式", "CiJie XLSX " + EXPORT_SCHEMA],
        ["软件版本", __version__],
        ["算法版本", __algorithm_version__],
        ["来源", json.dumps(source, ensure_ascii=False)],
        ["词数", len(records)],
        ["未匹配词数", len(manifest.get("unknown_words") or [])],
        ["内容边界", BOUNDARY_NOTE],
        ["数据性质", "AI 辅助原创内容：synthetic=true / human_review=false；11 档预设不是官方课标"],
    ]
    sheet2 = _xlsx_sheet_xml(info_rows, header=True, widths=(18, 110))

    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="词表" sheetId="1" r:id="rId1"/><sheet name="说明" sheetId="2" r:id="rId2"/></sheets></workbook>'
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '</Relationships>'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '</Types>'
    )
    xlsx_parts = {
        "[Content_Types].xml": content_types,
        "_rels/.rels": root_rels,
        "xl/workbook.xml": workbook,
        "xl/_rels/workbook.xml.rels": workbook_rels,
        "xl/styles.xml": _xlsx_styles_xml(),
        "xl/worksheets/sheet1.xml": sheet1,
        "xl/worksheets/sheet2.xml": sheet2,
    }
    tmp = path.with_name(path.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname in sorted(xlsx_parts):
            info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, xlsx_parts[arcname].encode("utf-8"))
    tmp.replace(path)
    return path


def _html_rows(records: Sequence[Mapping[str, Any]]) -> str:
    chunks: List[str] = []
    for idx, rec in enumerate(records, start=1):
        word = _esc(rec.get("word", ""))
        ipa = _esc(rec.get("ipa", ""))
        pos = _esc(rec.get("pos", ""))
        meaning = _esc(rec.get("meaning_zh", ""))
        example = _esc(rec.get("example_original", ""))
        example_zh = _esc(rec.get("example_zh", ""))
        band = _esc(rec.get("grade_band", ""))
        cji = _esc(rec.get("cji", ""))
        chunks.append(
            f'<tr><td class="num">{idx}</td><td class="word"><b>{word}</b><div class="ipa">/{ipa}/</div></td>'
            f'<td class="pos">{pos}</td><td class="meaning">{meaning}</td>'
            f'<td class="example">{example}<div class="zh">{example_zh}</div></td><td class="meta">{band}<br><span class="muted">CJI {cji}</span></td></tr>'
        )
    return "\n".join(chunks)


def write_html_export(records: Sequence[Mapping[str, Any]], out_dir: Path, manifest: Mapping[str, Any]) -> Path:
    path = out_dir / "printable.html"
    source = manifest.get("source") or {}
    title = "CiJie 词阶学习词表"
    label = source.get("label") or source.get("preset") or "自定义词表"
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)} · {_esc(label)}</title>
<style>
  @page {{ size: A4; margin: 12mm 10mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", Arial, sans-serif; color:#1f2937; margin:0; padding:14mm 10mm; background:#f8fafc; }}
  .sheet {{ max-width: 980px; margin: 0 auto; background:#fff; padding:18px 20px 24px; border:1px solid #dbe3ef; border-radius:10px; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:16px; border-bottom:2px solid #2f5597; padding-bottom:10px; margin-bottom:12px; }}
  h1 {{ font-size:20px; margin:0 0 4px; color:#1e3a6e; }}
  .sub {{ font-size:12px; color:#5b6b82; }}
  .badge {{ font-size:12px; color:#1e3a6e; background:#eef4ff; padding:6px 10px; border-radius:999px; white-space:nowrap; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
  th {{ background:#2f5597; color:#fff; font-weight:600; text-align:left; padding:7px 6px; }}
  td {{ border-bottom:1px solid #e5eaf2; padding:6px; vertical-align:top; line-height:1.45; }}
  tbody tr {{ page-break-inside: avoid; }}
  tbody tr:nth-child(even) td {{ background:#f8fafc; }}
  .num {{ width:34px; color:#6b7280; text-align:right; }}
  .word {{ width:132px; word-break:break-word; }}
  .ipa {{ font-family: "Charis SIL", "Gentium Plus", "DejaVu Sans", Arial, sans-serif; color:#475569; font-size:12px; }}
  .pos {{ width:68px; color:#7c3aed; }}
  .meaning {{ width:150px; }}
  .meta {{ width:64px; color:#475569; text-align:center; }}
  .muted {{ color:#94a3b8; font-size:11px; }}
  .zh {{ color:#475569; margin-top:2px; }}
  footer {{ margin-top:14px; padding-top:10px; border-top:1px solid #e5eaf2; font-size:11px; color:#64748b; line-height:1.6; }}
  @media print {{
    body {{ background:#fff; padding:0; }}
    .sheet {{ max-width: none; border:none; border-radius:0; padding:0; }}
  }}
</style>
</head>
<body>
<div class="sheet">
  <header>
    <div><h1>{_esc(title)}</h1><div class="sub">来源：{_esc(label)} · 共 {len(records)} 词 · 软件版本 v{_esc(__version__)}</div></div>
    <div class="badge">CJI 为难度排序 · 非官方课标</div>
  </header>
  <table>
    <thead><tr><th>#</th><th>单词 / 音标</th><th>词性</th><th>中文释义</th><th>原创例句</th><th>学段</th></tr></thead>
    <tbody>
{_html_rows(records)}
    </tbody>
  </table>
  <footer>
    内容边界：{_esc(BOUNDARY_NOTE)}<br>
    本页为自包含 HTML，可浏览器打开后打印或“另存为 PDF”；请勿将本页内容冒充官方教材或考试范围。
  </footer>
</div>
</body>
</html>
"""
    _write_text_lf(path, doc)
    return path


MINIPROGRAM_PLAN_DAYS = 7
MINIPROGRAM_DAILY_NEW_LIMIT = 20


def write_miniprogram_export(records: Sequence[Mapping[str, Any]], out_dir: Path, manifest: Mapping[str, Any]) -> List[Path]:
    mp_dir = out_dir / "miniprogram"
    mp_dir.mkdir(parents=True, exist_ok=True)
    words_path = mp_dir / "words.jsonl"
    compact_keys = (
        "word", "ipa", "pos", "meaning_zh", "example_original", "example_zh",
        "cji", "cji_low", "cji_high", "gai", "grade_band", "grade_band_zh", "stage_code", "themes",
    )
    lines: List[str] = []
    for rec in records:
        row = {k: rec.get(k) for k in compact_keys if rec.get(k) not in (None, "")}
        row["synthetic"] = True
        row["human_review"] = False
        if rec.get("content_status") == "missing":
            row["content_status"] = "missing"
        lines.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    _write_text_lf(words_path, "".join(lines))
    days = MINIPROGRAM_PLAN_DAYS
    cap = MINIPROGRAM_DAILY_NEW_LIMIT
    schedule = []
    cursor = 0
    for d in range(1, days + 1):
        chunk = [r["word"] for r in records[cursor : cursor + cap]]
        cursor += len(chunk)
        schedule.append({"day": d, "new": chunk, "new_count": len(chunk)})
    introduced = cursor
    remaining = len(records) - introduced
    plan_path = mp_dir / "plan.json"
    _write_text_lf(
        plan_path,
        json.dumps(
            {
                "schema": "cijie-miniprogram-plan-1.1",
                "source": manifest.get("source"),
                "days": days,
                "daily_new_limit": cap,
                "total_words": len(records),
                "introduced_total": introduced,
                "remaining_count": remaining,
                "truncated": remaining > 0,
                "next_plan_day": (days + 1) if remaining > 0 else None,
                "order_rule": (
                    "保留来源选词顺序（预设词表按学段与课程优先顺序），每天最多安排 "
                    f"{cap} 个新词；7 天先覆盖前 {days * cap} 个词，未排入的词按同一顺序留到下一轮计划，"
                    "不把上千词硬塞进 7 天"
                ),
                "schedule": schedule,
                "boundary": BOUNDARY_NOTE,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
    )
    mp_manifest = mp_dir / "manifest.json"
    _write_text_lf(
        mp_manifest,
        json.dumps(
            {
                "schema": "cijie-miniprogram-offline-1.0",
                "version": __version__,
                "algorithm_version": __algorithm_version__,
                "source": manifest.get("source"),
                "count": len(records),
                "files": {"words": "words.jsonl", "plan": "plan.json"},
                "synthetic": True,
                "human_review": False,
                "is_official_curriculum": False,
                "boundary": BOUNDARY_NOTE,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
    )
    return [words_path, plan_path, mp_manifest]


_GENERATED_FILES_V157 = (
    "words.json",
    "words.csv",
    "anki_import.tsv",
    "quizlet_import.tsv",
    "cijie_words.xlsx",
    "printable.html",
    "manifest.json",
)
_GENERATED_DIRS_V157 = ("miniprogram",)


def _remove_generated_artifacts(out_dir: Path) -> None:
    """清理上一次导出留下的已知产物，避免不同格式/词表混用。"""
    if not out_dir.exists():
        return
    for name in _GENERATED_FILES_V157:
        p = out_dir / name
        if p.is_file():
            p.unlink()
    for name in _GENERATED_DIRS_V157:
        p = out_dir / name
        if p.is_dir():
            shutil.rmtree(p)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_bundle_zip(out_dir: Path, bundle_path: Path, file_entries: Mapping[str, Path], manifest_path: Path) -> None:
    """生成确定性 ZIP：固定时间戳、固定顺序，便于校验与复现。"""
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    items: List[Tuple[str, Path]] = []
    for rel in sorted(file_entries):
        items.append((rel.replace("\\", "/"), file_entries[rel]))
    items.append(("manifest.json", manifest_path))
    tmp_path = bundle_path.with_name(bundle_path.name + ".tmp")
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, src in items:
            info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, src.read_bytes())
    tmp_path.replace(bundle_path)


def export_learning_pack(
    *,
    words: Optional[Iterable[str]] = None,
    preset: Optional[str] = None,
    out_dir: str | Path,
    formats: Optional[Iterable[str]] = None,
    include_content: bool = True,
    bundle: bool = True,
    generated_at: Optional[str] = None,
) -> Dict[str, Any]:
    """导出学习包到 ``out_dir``；先在同级 staging 目录生成全部产物，成功后再替换旧产物。

    任一格式写出失败都不会破坏上一次已成功导出的文件；用户放在目录里的其他文件会保留。
    """
    fmt_list = normalize_formats(formats)
    records, unknown, source = resolve_export_records(words, preset=preset, include_content=include_content)
    out = Path(out_dir)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    manifest = build_export_manifest(records, source=source, unknown_words=unknown, generated_at=generated_at)
    staging = Path(tempfile.mkdtemp(prefix=f".{out.name}.stage-", dir=str(out.parent)))
    backup = Path(tempfile.mkdtemp(prefix=f".{out.name}.backup-", dir=str(out.parent)))
    try:
        file_entries: Dict[str, Path] = {}
        for fmt in fmt_list:
            if fmt == "json":
                file_entries["words.json"] = write_json_export(records, staging, manifest)
            elif fmt == "csv":
                file_entries["words.csv"] = write_csv_export(records, staging)
            elif fmt == "anki":
                file_entries["anki_import.tsv"] = write_anki_export(records, staging, manifest)
            elif fmt == "quizlet":
                file_entries["quizlet_import.tsv"] = write_quizlet_export(records, staging)
            elif fmt == "xlsx":
                file_entries["cijie_words.xlsx"] = write_xlsx_export(records, staging, manifest)
            elif fmt == "html":
                file_entries["printable.html"] = write_html_export(records, staging, manifest)
            elif fmt == "miniprogram":
                for p in write_miniprogram_export(records, staging, manifest):
                    rel = p.relative_to(staging).as_posix()
                    file_entries[rel] = p
        manifest["files"] = {
            rel: {"bytes": p.stat().st_size, "sha256": _sha256_file(p)}
            for rel, p in sorted(file_entries.items())
        }
        stage_manifest = staging / "manifest.json"
        _write_text_lf(stage_manifest, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

        # 把旧的已知产物移到备份目录，再将 staging 中的新产物移入；任何一步失败都回滚。
        moved_old: List[Tuple[Path, Path]] = []
        moved_new: List[Path] = []
        try:
            for name in _GENERATED_FILES_V157:
                p = out / name
                if p.is_file():
                    dst = backup / name
                    shutil.move(str(p), str(dst))
                    moved_old.append((p, dst))
            for name in _GENERATED_DIRS_V157:
                p = out / name
                if p.is_dir():
                    dst = backup / name
                    shutil.move(str(p), str(dst))
                    moved_old.append((p, dst))
            for child in list(staging.iterdir()):
                dst = out / child.name
                shutil.move(str(child), str(dst))
                moved_new.append(dst)
        except Exception:
            for p in moved_new:
                if p.is_dir():
                    shutil.rmtree(p, ignore_errors=True)
                elif p.exists():
                    p.unlink(missing_ok=True)
            for orig, saved in moved_old:
                if saved.exists():
                    shutil.move(str(saved), str(orig))
            raise
        bundle_path: Optional[Path] = None
        if bundle:
            bundle_path = out.parent / f"{out.name}.zip"
            final_entries = {rel: out / rel for rel in file_entries}
            _write_bundle_zip(out, bundle_path, final_entries, out / "manifest.json")
        return {
            "ok": True,
            "schema": EXPORT_SCHEMA,
            "out_dir": str(out.resolve()),
            "bundle": str(bundle_path.resolve()) if bundle_path else None,
            "formats": fmt_list,
            "count": len(records),
            "unknown_words": unknown,
            "manifest": manifest,
            "manifest_path": str((out / "manifest.json").resolve()),
        }
    finally:
        shutil.rmtree(staging, ignore_errors=True)
        shutil.rmtree(backup, ignore_errors=True)
