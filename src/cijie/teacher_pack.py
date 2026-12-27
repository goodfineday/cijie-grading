"""教师产品包导出（Teacher Pack，CGM-TEACHER-1.0，v1.70）。

把「词阶 CiJie」的学段预设或自定义词表转成可直接用于备课与家校沟通的
原创资料包：预教词表、用法重点、复核清单、原创分级短文课卡、教师指南、
家长报告模板与 manifest/确定性 ZIP。

边界说明：包内教学建议为 AI 模拟教研建议（synthetic=true / human_review=false），
不是真实教师课堂实践记录；所有内容均来自本项目原创内容层，不复制任何教材文本。
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from .exporters import preset_word_list, resolve_export_records
from .grade_alignment import SCHOOL_PRESETS
from .lemmatize import candidate_lemmas
from .passages import CONTENT_LICENSE, TEXTS as PASSAGES

TEACHER_PACK_SCHEMA = "cijie-teacher-pack-1.0"
DEFAULT_TEACHER_LIMIT = 40
MAX_TEACHER_WORDS = 200
PACK_FILES = (
    "teacher_guide.md",
    "preteach_list.tsv",
    "usage_focus.md",
    "review_checklist.md",
    "passage_lesson.md",
    "parent_report_template.md",
)
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_text_lf(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.replace("\r\n", "\n").replace("\r", "\n")
    if not data.endswith("\n"):
        data += "\n"
    path.write_text(data, encoding="utf-8", newline="\n")
    return path


def _cell(value: Any) -> str:
    s = str(value if value is not None else "").strip().replace("\r", " ").replace("\n", " ")
    return s.replace("|", "\\|")


def _stratified(words: Sequence[str], limit: int) -> List[str]:
    """按稳定顺序在完整预设词表中均匀抽取，使教师包覆盖不同难度层级。"""
    n = len(words)
    if limit >= n:
        return list(words)
    if limit <= 1:
        return [words[0]]
    idxs: List[int] = []
    for i in range(limit):
        idx = round(i * (n - 1) / (limit - 1))
        if not idxs or idx != idxs[-1]:
            idxs.append(idx)
    return [words[i] for i in idxs]


def _usage_counts(rec: Mapping[str, Any]) -> Tuple[int, int, int]:
    return (
        len(rec.get("usage_notes") or []),
        len(rec.get("senses") or []),
        len(rec.get("phrases") or []),
    )


def _passage_overlap(text: str, targets: set[str]) -> int:
    hits = set()
    for tok in _TOKEN_RE.findall(text or ""):
        low = tok.lower()
        if low in targets:
            hits.add(low)
            continue
        for cand in candidate_lemmas(low):
            if cand in targets:
                hits.add(cand)
                break
    return len(hits)


def _pick_passages(words: Sequence[str], max_band: Optional[str], top_n: int = 3) -> List[Dict[str, Any]]:
    targets = {w.lower() for w in words}
    order = {"G1": 1, "G2": 2, "G3": 3, "G4": 4, "G5": 5, "G6": 6, "G7": 7}
    cap = order.get((max_band or "G7").upper(), 7)
    scored: List[Tuple[int, int, str, Dict[str, Any]]] = []
    for item in PASSAGES:
        g = str(item.get("grade_band") or "G7").upper()
        overlap = _passage_overlap(item.get("text", ""), targets)
        # 优先与所选词有交集的文本；无交集时保留最接近学段上限的文本作为课堂备选。
        over_cap = 0 if order.get(g, 7) <= cap else 1
        scored.append((-overlap, over_cap, abs(order.get(g, 7) - cap), str(item.get("id", "")), item))
    scored.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    return [dict(x[4], _overlap=-x[0]) for x in scored[:top_n]]


def _render_guide(
    *,
    preset: Optional[str],
    label: str,
    records: Sequence[Mapping[str, Any]],
    passages: Sequence[Mapping[str, Any]],
    source: Mapping[str, Any],
) -> str:
    n = len(records)
    usage_words = sum(1 for r in records if r.get("usage_notes"))
    sense_words = sum(1 for r in records if r.get("senses"))
    phrase_words = sum(1 for r in records if r.get("phrases"))
    flags = sum(1 for r in records if str(r.get("content_flag", "none")).lower() in ("high", "medium"))
    lines = [
        "# 词阶 CiJie 教师产品包 · 教师指南",
        "",
        "> 版权与边界：本包由「词阶 CiJie」原创内容层生成，文本许可 " + CONTENT_LICENSE + "；",
        "> 不复制任何教材单元标题、目录、课文、例题或角色名。所有教学建议为 **AI 模拟教研建议**",
        "> （synthetic=true / human_review=false），不是真实教师课堂实践或真人验证记录；正式出版或商用前请完成人工审校。",
        "",
        "## 1. 本包概况",
        "",
        f"- 学段来源：{label}" + (f"（预设 `{preset}`）" if preset else "（自定义词表）"),
        f"- 词条数：{n}",
        f"- 含用法易错重点：{usage_words} 词；含多义义项：{sense_words} 词；含固定短语：{phrase_words} 词",
        f"- 内容标记为 high/medium 的词：{flags} 个（请按校内规范复核）",
        f"- 推荐课堂短文：{len(passages)} 篇（见 `passage_lesson.md`，均附原创中文译文与理解题）",
        "- 配套文件：`preteach_list.tsv`（预教词表）、`usage_focus.md`（用法重点）、`review_checklist.md`（复核清单）、`passage_lesson.md`（短文课卡）、`parent_report_template.md`（家长报告模板）。",
        "",
        "## 2. 建议教学流程（5 课时循环，AI 模拟教研建议）",
        "",
        "1. **课前预教（5–8 分钟）**：从 `preteach_list.tsv` 中挑 8–10 个词，只出示英文、音标与例句，让学生先猜义，再核对中文释义。",
        "2. **语境输入（10–15 分钟）**：选用 `passage_lesson.md` 中的一篇原创短文，先整篇听读，再圈出本包目标词；不要求学生逐词翻译。",
        "3. **用法聚焦（10 分钟）**：从 `usage_focus.md` 选 3–5 条搭配，做“搭配替换 + 中文负迁移辨析”，重点讲清 `l1_pitfall_zh` 中的易错点。",
        "4. **输出练习（10 分钟）**：让学生用目标搭配各写 1 句校园/家庭场景原创句，同伴互查词形与搭配是否完整。",
        "5. **复盘与家校沟通（5 分钟）**：用 `review_checklist.md` 标记仍不熟的词；用 `parent_report_template.md` 给家长一份 3 条必读词 + 1 个听说任务的简短反馈。",
        "",
        "## 3. 课堂使用提醒",
        "",
        "- 11 档学段预设是原创词表锚点，不是官方课标或官方教材词表；不得对外表述为“配套教材/同步教材”。",
        "- CJI 是排序指标，不是精确难度测量或考试分数；GAI 表示学段适配程度，不能替代教师对学生个体差异的判断。",
        "- 释义、例句、用法提示、短文与中文译文均为 AI 辅助原创内容（synthetic=true / human_review=false）；真实学生效度与真人教师双评仍需按 Pilot 协议独立完成。",
        "- 若需修改词表，请直接编辑 `preteach_list.tsv` 或在导出时用 `--words/--input` 指定自己的词表。",
        "",
        "## 4. 内容统计（机器可读）",
        "",
        "```json",
        json.dumps(
            {
                "source_type": source.get("type"),
                "preset": preset,
                "n_words": n,
                "usage_words": usage_words,
                "sense_words": sense_words,
                "phrase_words": phrase_words,
                "flagged_words": flags,
                "passage_ids": [p.get("id") for p in passages],
            },
            ensure_ascii=False,
            indent=2,
        ),
        "```",
    ]
    return "\n".join(lines) + "\n"


def _render_usage(records: Sequence[Mapping[str, Any]]) -> str:
    lines = [
        "# 用法重点与中文负迁移提示",
        "",
        "> 全部搭配、例句与中文提示均由本项目原创撰写（synthetic=true / human_review=false）；请结合学情选用，不要求一次讲完。",
        "",
    ]
    any_usage = False
    for rec in records:
        notes = rec.get("usage_notes") or []
        if not notes:
            continue
        any_usage = True
        lines += [f"## {rec['word']}  /{rec.get('ipa', '')}/  {rec.get('pos', '')}", ""]
        for u in notes:
            any_usage = True
            lines += [
                f"- **{u.get('collocation', '')}**（{u.get('collocation_zh', '')}，语域：{u.get('register', 'neutral')}）",
                f"  - 易错提示：{u.get('l1_pitfall_zh', '')}",
                f"  - 原创例句：{u.get('example_original', '')}",
                f"  - 中文译文：{u.get('example_zh', '')}",
            ]
        lines.append("")
    if not any_usage:
        lines.append("本包所选词暂无用法易错条目；可在 `review_checklist.md` 中查看待补内容标记。")
    return "\n".join(lines) + "\n"


def _render_checklist(records: Sequence[Mapping[str, Any]]) -> str:
    lines = [
        "# 复核清单（教师人工复核用）",
        "",
        "> 以下条目标注了内容缺口或未复核状态。请逐项勾选并在 `复核意见` 栏写清修改建议；",
        "> 当前全部条目均为 AI 辅助原创内容（synthetic=true / human_review=false），本清单不等于真人复核已完成。",
        "",
        "| 复核 | 词 | 学段 | 释义 | 用法条数 | 义项数 | 短语数 | 内容标记 | 复核意见 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for rec in records:
        u, s, p = _usage_counts(rec)
        missing = (u == 0) or (s == 0) or (p == 0) or str(rec.get("content_status", "")).strip() != "ok"
        if not missing and str(rec.get("human_review", "")).lower() == "true":
            continue
        lines.append(
            "| [ ] | {word} | {band} | {meaning} | {u} | {s} | {p} | {flag} |  |".format(
                word=_cell(rec.get("word")),
                band=_cell(rec.get("grade_band")),
                meaning=_cell(rec.get("meaning_zh")),
                u=u,
                s=s,
                p=p,
                flag=_cell(rec.get("content_flag")),
            )
        )
    lines += [
        "",
        "## 优先检查项",
        "",
        "- 中文释义是否准确、是否符合本班学生年龄；英文例句是否自然、无歧义。",
        "- 用法搭配是否与例句一致，中文负迁移提示是否会造成新的误解。",
        "- 内容标记 high/medium 的词是否适合本班课堂公开讲练。",
        "- 短文中的虚构人物、场景与理解题是否与本校课程安排冲突。",
    ]
    return "\n".join(lines) + "\n"


def _render_passages(passages: Sequence[Mapping[str, Any]], words: Sequence[str]) -> str:
    lines = [
        "# 原创分级短文课卡",
        "",
        "> 以下文本均为本项目独立创作的虚构场景，不对应任何教材单元、课文、角色或练习；附原创中文译文与理解题。",
        "",
        f"本包目标词：{', '.join(words[:30])}" + (" 等" if len(words) > 30 else ""),
        "",
    ]
    for idx, p in enumerate(passages, 1):
        lines += [
            f"## {idx}. {p.get('title', '')}",
            "",
            f"- 编号：`{p.get('id', '')}`；学段梯度：{p.get('grade_band', '')}；类型：{p.get('kind', '')}；主题：{p.get('theme', '')}",
            f"- 与本包目标词的词汇交集数：{p.get('_overlap', 0)}",
            "",
            "### 文本",
            "",
            str(p.get("text", "")),
            "",
        ]
        if p.get("zh"):
            lines += ["### 中文译文（原创辅助译文）", "", str(p.get("zh")), ""]
        qs = p.get("questions") or []
        if qs:
            lines += ["### 理解题", ""]
            for qi, q in enumerate(qs, 1):
                lines.append(f"{qi}. {q.get('q', '')}  ")
                lines.append(f"   参考答案：{q.get('answer', '')}")
            lines.append("")
        lines += [
            "### 课堂活动建议（AI 模拟教研建议）",
            "",
            "- 第一遍：教师朗读或播放自录音频，学生只听不跟读，回答一道主旨问题。",
            "- 第二遍：学生默读并圈出本包目标词，尝试用中文说出每处大意。",
            "- 第三遍：同桌分角色朗读（对话类）或复述关键情节（短文/听力类），最后核对理解题。",
            "",
        ]
    return "\n".join(lines) + "\n"


def _render_parent_template(records: Sequence[Mapping[str, Any]]) -> str:
    sample = [str(r.get("word", "")) for r in records[:5]]
    words = "、".join(sample) if sample else "（待填写）"
    lines = [
        "# 家长报告模板（可复制填写）",
        "",
        "> 说明：本模板为 AI 模拟教研建议生成的通用框架，不是真实学生测评报告；请由教师根据日常观察如实填写，不夸大或作绝对化承诺。",
        "",
        "- 学生姓名/编号：{{student_name}}",
        "- 班级：{{class_name}}",
        "- 反馈周期：{{start_date}} 至 {{end_date}}",
        "- 本期学习主题：{{topic}}",
        f"- 本期重点词示例：{words}",
        "",
        "## 1. 本期学习概览",
        "",
        "{{learning_summary}}",
        "",
        "## 2. 掌握较好的地方",
        "",
        "- {{strength_1}}",
        "- {{strength_2}}",
        "",
        "## 3. 需要继续练习的地方",
        "",
        "- {{focus_1}}",
        "- {{focus_2}}",
        "",
        "## 4. 家庭共读小任务（每天 5–10 分钟即可）",
        "",
        "1. **听读**：家长读一个英文例句，孩子指出对应的中文意思或图片/物品。",
        "2. **替换**：孩子用当天的一个搭配替换主语或地点，口头造 1 个新句。",
        "3. **复盘**：周末从本周词表中随机抽 5 个，孩子说出中文并口头造句。",
        "",
        "## 5. 教师留言",
        "",
        "{{teacher_comment}}",
        "",
        "- 教师签名：{{teacher_name}}",
        "- 日期：{{report_date}}",
        "",
        "> 隐私提醒：本模板仅用于教师与家长之间的一对一沟通，请勿在群聊或公开平台填写学生真实姓名、联系方式或成绩排名。",
    ]
    return "\n".join(lines) + "\n"


def _write_bundle_zip(bundle_path: Path, entries: Mapping[str, Path], manifest_path: Path) -> None:
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    items: List[Tuple[str, Path]] = [(rel, entries[rel]) for rel in sorted(entries)]
    items.append(("manifest.json", manifest_path))
    tmp = bundle_path.with_name(bundle_path.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, src in items:
            info = zipfile.ZipInfo(arcname.replace("\\", "/"), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, src.read_bytes())
    tmp.replace(bundle_path)


def export_teacher_pack(
    *,
    words: Optional[Iterable[str]] = None,
    preset: Optional[str] = None,
    out_dir: str | Path,
    limit: int = DEFAULT_TEACHER_LIMIT,
    bundle: bool = True,
    generated_at: Optional[str] = None,
) -> Dict[str, Any]:
    """导出教师产品包到 ``out_dir``；先 staging 生成，成功后再替换，并输出确定性 ZIP。"""
    if preset is not None:
        preset = str(preset).strip().lower()
        if preset not in SCHOOL_PRESETS:
            raise ValueError(f"未知学段预设：{preset!r}（可选：{', '.join(SCHOOL_PRESETS)}）")
    if limit < 1 or limit > MAX_TEACHER_WORDS:
        raise ValueError(f"limit 必须在 1–{MAX_TEACHER_WORDS} 之间，当前 {limit}")
    if words is not None and preset is not None:
        raise ValueError("words 与 preset 只能二选一")
    resolved_words: Optional[List[str]] = None
    if words is not None:
        raw = [str(w).strip() for w in words if str(w).strip()]
        if not raw:
            raise ValueError("教师包词表为空")
        if len(raw) > MAX_TEACHER_WORDS:
            raise ValueError(f"教师包词表过大：最多 {MAX_TEACHER_WORDS} 个词，当前 {len(raw)}")
        resolved_words = raw
        source = {"type": "wordlist", "preset": preset}
        label = "自定义词表"
    elif preset:
        all_words = preset_word_list(preset)
        resolved_words = _stratified(all_words, limit)
        source = {"type": "preset", "preset": preset, "label": SCHOOL_PRESETS[preset].get("label", preset), "preset_n_words": len(all_words), "limit": limit}
        label = str(SCHOOL_PRESETS[preset].get("label", preset))
    else:
        raise ValueError("必须提供 words 或 preset 之一")

    records, unknown, resolved_source = resolve_export_records(resolved_words, preset=preset, include_content=True)
    if not records:
        raise ValueError("没有任何单词匹配到 CiJie 词库，无法导出教师包")
    if source.get("type") != "preset":
        source.update(resolved_source)

    selected_words = [str(r["word"]) for r in records]
    max_band = SCHOOL_PRESETS[preset].get("max_band") if preset else None
    passages = _pick_passages(selected_words, max_band)

    out = Path(out_dir)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{out.name}.stage-", dir=str(out.parent)))
    backup = Path(tempfile.mkdtemp(prefix=f".{out.name}.backup-", dir=str(out.parent)))
    try:
        entries: Dict[str, Path] = {}
        entries["teacher_guide.md"] = _write_text_lf(
            staging / "teacher_guide.md",
            _render_guide(preset=preset, label=label, records=records, passages=passages, source=source),
        )
        entries["usage_focus.md"] = _write_text_lf(staging / "usage_focus.md", _render_usage(records))
        entries["review_checklist.md"] = _write_text_lf(staging / "review_checklist.md", _render_checklist(records))
        entries["passage_lesson.md"] = _write_text_lf(staging / "passage_lesson.md", _render_passages(passages, selected_words))
        entries["parent_report_template.md"] = _write_text_lf(
            staging / "parent_report_template.md", _render_parent_template(records)
        )

        # preteach_list.tsv：UTF-8 BOM + LF，便于 Excel 直接打开。
        cols = [
            "word", "ipa", "pos", "grade_band", "grade_band_zh", "cji", "gai", "zipf",
            "meaning_zh", "example_original", "example_zh", "usage_count", "sense_count",
            "phrase_count", "content_flag", "review_status", "synthetic", "human_review",
        ]
        rows = []
        for r in records:
            u, s, p = _usage_counts(r)
            rows.append(
                "\t".join(
                    str(x).replace("\t", " ").replace("\r", " ").replace("\n", " ")
                    for x in [
                        r.get("word", ""), r.get("ipa", ""), r.get("pos", ""), r.get("grade_band", ""),
                        r.get("grade_band_zh", ""), r.get("cji", ""), r.get("gai", ""), r.get("zipf", ""),
                        r.get("meaning_zh", ""), r.get("example_original", ""), r.get("example_zh", ""),
                        u, s, p, r.get("content_flag", ""), r.get("review_status", ""), "true", "false",
                    ]
                )
            )
        preteach = staging / "preteach_list.tsv"
        preteach.write_bytes(("\ufeff" + "\t".join(cols) + "\n" + "\n".join(rows) + "\n").encode("utf-8"))
        entries["preteach_list.tsv"] = preteach

        usage_words = sum(1 for r in records if r.get("usage_notes"))
        sense_words = sum(1 for r in records if r.get("senses"))
        phrase_words = sum(1 for r in records if r.get("phrases"))
        manifest: Dict[str, Any] = {
            "schema": TEACHER_PACK_SCHEMA,
            "package_version": __version__,
            "content_license": CONTENT_LICENSE,
            "generated_at": generated_at,
            "source": source,
            "preset_label": label,
            "count": len(records),
            "words": selected_words,
            "unknown_words": unknown,
            "summary": {
                "usage_words": usage_words,
                "sense_words": sense_words,
                "phrase_words": phrase_words,
                "passages": [p.get("id") for p in passages],
            },
            "synthetic": True,
            "human_review": False,
            "originality": "全部教师包模板、指南文字与短文课卡均来自本项目原创内容层；未复制任何教材单元、课文、例题或角色名。",
            "review_notice": "教学建议为 AI 模拟教研建议（synthetic=true / human_review=false），不是真人教师课堂实践或真实效度验证；正式出版或商用前请完成人工审校。",
            "files": {},
        }
        manifest["files"] = {
            rel: {"bytes": p.stat().st_size, "sha256": _sha256_file(p)}
            for rel, p in sorted(entries.items())
        }
        manifest_path = staging / "manifest.json"
        _write_text_lf(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))

        moved_old: List[Tuple[Path, Path]] = []
        moved_new: List[Path] = []
        try:
            for name in PACK_FILES + ("manifest.json",):
                p = out / name
                if p.is_file():
                    dst = backup / name
                    shutil.move(str(p), str(dst))
                    moved_old.append((p, dst))
            for name in PACK_FILES + ("manifest.json",):
                src = staging / name
                dst = out / name
                shutil.move(str(src), str(dst))
                moved_new.append(dst)
        except Exception:
            for p in moved_new:
                p.unlink(missing_ok=True)
            for orig, saved in moved_old:
                if saved.exists():
                    shutil.move(str(saved), str(orig))
            raise

        bundle_path: Optional[Path] = None
        if bundle:
            bundle_path = out.parent / f"{out.name}.zip"
            _write_bundle_zip(bundle_path, {name: out / name for name in PACK_FILES}, out / "manifest.json")

        return {
            "ok": True,
            "schema": TEACHER_PACK_SCHEMA,
            "out_dir": str(out.resolve()),
            "bundle": str(bundle_path.resolve()) if bundle_path else None,
            "preset": preset,
            "count": len(records),
            "unknown_words": unknown,
            "summary": manifest["summary"],
            "manifest": manifest,
            "manifest_path": str((out / "manifest.json").resolve()),
        }
    finally:
        shutil.rmtree(staging, ignore_errors=True)
        shutil.rmtree(backup, ignore_errors=True)
