"""原创锚点词表加载。"""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

ANCHOR_FILENAME = "anchor_lexicon.tsv"

REQUIRED_COLUMNS = (
    "word",
    "ipa",
    "pos",
    "register",
    "concreteness",
    "opacity",
    "expect_stage",
    "example",
)


@dataclass(frozen=True)
class AnchorEntry:
    word: str
    ipa: str
    pos: str
    register: str
    concreteness: float
    opacity: float
    expect_stage: str
    example: str

    def to_kwargs(self) -> Dict[str, object]:
        return {
            "ipa": self.ipa,
            "concreteness": self.concreteness,
            "pos": self.pos,
            "register": self.register,
            "opacity": self.opacity,
        }


def default_data_dir() -> Path:
    """定位 data/ 目录：优先环境变量，其次仓库根目录（src 布局）。"""
    env = os.environ.get("CIJIE_DATA_DIR")
    if env:
        return Path(env)
    here = Path(__file__).resolve()
    # src/cijie/lexicon.py -> 仓库根 / data
    candidates = [
        here.parents[2] / "data",
        here.parent / "data",
        Path.cwd() / "data",
    ]
    for c in candidates:
        if (c / ANCHOR_FILENAME).exists():
            return c
    return candidates[0]


def load_anchor_lexicon(path: Optional[str] = None) -> List[AnchorEntry]:
    file_path = Path(path) if path else default_data_dir() / ANCHOR_FILENAME
    if not file_path.exists():
        raise FileNotFoundError(f"找不到锚点词表：{file_path}")
    entries: List[AnchorEntry] = []
    with file_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"锚点词表缺少列：{missing}")
        for i, row in enumerate(reader, start=2):
            try:
                entries.append(
                    AnchorEntry(
                        word=row["word"].strip(),
                        ipa=row["ipa"].strip(),
                        pos=row["pos"].strip(),
                        register=row["register"].strip(),
                        concreteness=float(row["concreteness"]),
                        opacity=float(row["opacity"]),
                        expect_stage=row["expect_stage"].strip().upper(),
                        example=row["example"].strip(),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"锚点词表第 {i} 行数据有误：{exc}") from exc
    if not entries:
        raise ValueError("锚点词表为空")
    words = [e.word for e in entries]
    if len(words) != len(set(words)):
        dups = sorted({w for w in words if words.count(w) > 1})
        raise ValueError(f"锚点词表存在重复词条：{dups}")
    for e in entries:
        if e.expect_stage not in ("S1", "S2", "S3", "S4", "S5", "S6"):
            raise ValueError(f"锚点词表 expect_stage 非法：{e.word} -> {e.expect_stage}")
        if not (1.0 <= e.concreteness <= 5.0):
            raise ValueError(f"锚点词表具象度越界：{e.word} -> {e.concreteness}")
        if not (0.0 <= e.opacity <= 1.0):
            raise ValueError(f"锚点词表 opacity 越界：{e.word} -> {e.opacity}")
    return entries


def validate_lexicon_file(path: str) -> Dict[str, object]:
    """独立数据质量检查：返回错误/警告列表，不抛异常，供 CLI `check-lexicon` 使用。"""
    file_path = Path(path)
    errors: List[str] = []
    warnings: List[str] = []
    if not file_path.exists():
        return {"file": str(file_path), "ok": False, "errors": [f"文件不存在：{file_path}"], "warnings": [], "n_rows": 0}
    with file_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fieldnames = [f.strip() for f in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing:
            errors.append(f"缺少列：{missing}")
        raw_rows = list(reader)
    valid_stages = {"S1", "S2", "S3", "S4", "S5", "S6"}
    allowed_pos = {"noun", "verb", "adj", "adv", "prep", "conj", "pron", "det", "aux", "modal", "art", "num", "interj", "phrase", "idiom"}
    allowed_reg = {"everyday", "school", "formal", "academic", "daily", "core"}
    seen: Dict[str, int] = {}
    stage_counts: Dict[str, int] = {}
    for i, row in enumerate(raw_rows, start=2):
        word = (row.get("word") or "").strip()
        if not word:
            errors.append(f"第 {i} 行 word 为空")
            continue
        if word in seen:
            errors.append(f"第 {i} 行重复词条 {word!r}（首次出现在第 {seen[word]} 行）")
        seen[word] = i
        if not all(ch.isalpha() or ch in "' -" for ch in word):
            errors.append(f"第 {i} 行 word 含非法字符：{word!r}")
        stage = (row.get("expect_stage") or "").strip().upper()
        if stage not in valid_stages:
            errors.append(f"第 {i} 行 expect_stage 非法：{stage!r}")
        else:
            stage_counts[stage] = stage_counts.get(stage, 0) + 1
        try:
            c = float(row.get("concreteness") or "")
            if not (1.0 <= c <= 5.0):
                errors.append(f"第 {i} 行 concreteness 越界：{c}")
        except ValueError:
            errors.append(f"第 {i} 行 concreteness 不是数字")
        try:
            o = float(row.get("opacity") or "")
            if not (0.0 <= o <= 1.0):
                errors.append(f"第 {i} 行 opacity 越界：{o}")
        except ValueError:
            errors.append(f"第 {i} 行 opacity 不是数字")
        pos = (row.get("pos") or "").strip().lower()
        if pos and pos not in allowed_pos:
            errors.append(f"第 {i} 行 pos 非法：{pos!r}")
        reg = (row.get("register") or "").strip().lower()
        if reg and reg not in allowed_reg:
            errors.append(f"第 {i} 行 register 非法：{reg!r}")
        for col in ("ipa", "example"):
            if not (row.get(col) or "").strip():
                warnings.append(f"第 {i} 行 {col} 为空")
    if len(set(stage_counts.values())) > 1:
        warnings.append(f"各阶样本数不均衡：{stage_counts}")
    return {
        "file": str(file_path),
        "ok": not errors,
        "n_rows": len(raw_rows),
        "stage_counts": stage_counts,
        "errors": errors,
        "warnings": warnings,
    }


GRADED_REQUIRED_COLUMNS = (
    "word",
    "ipa",
    "pos",
    "register",
    "concreteness",
    "opacity",
    "zipf",
    "stage_code",
    "cji",
    "confidence",
    "evidence_ratio",
    "source",
    "review_status",
)


def validate_graded_lexicon(path: str) -> Dict[str, object]:
    """检查轻量分级词库（自动标注版）的结构与取值范围。"""
    file_path = Path(path)
    errors: List[str] = []
    warnings: List[str] = []
    if not file_path.exists():
        return {
            "file": str(file_path),
            "ok": False,
            "errors": [f"文件不存在：{file_path}"],
            "warnings": [],
            "n_rows": 0,
        }
    with file_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fieldnames = [f.strip() for f in (reader.fieldnames or [])]
        missing = [c for c in GRADED_REQUIRED_COLUMNS if c not in fieldnames]
        if missing:
            errors.append(f"缺少列：{missing}")
        raw_rows = list(reader)
    valid_stages = {"S1", "S2", "S3", "S4", "S5", "S6"}
    allowed_pos = {
        "noun", "verb", "adj", "adv", "prep", "conj", "pron", "det",
        "aux", "modal", "art", "num", "interj", "phrase", "idiom",
    }
    allowed_reg = {"everyday", "school", "formal", "academic", "daily", "core"}
    seen: Dict[str, int] = {}
    stage_counts: Dict[str, int] = {}
    confidence_counts: Dict[str, int] = {}
    for i, row in enumerate(raw_rows, start=2):
        word = (row.get("word") or "").strip()
        if not word:
            errors.append(f"第 {i} 行 word 为空")
            continue
        if word in seen:
            errors.append(f"第 {i} 行重复词条 {word!r}（首次出现在第 {seen[word]} 行）")
        seen[word] = i
        if not all(ch.isalpha() or ch in "' -" for ch in word):
            errors.append(f"第 {i} 行 word 含非法字符：{word!r}")
        stage = (row.get("stage_code") or "").strip().upper()
        if stage not in valid_stages:
            errors.append(f"第 {i} 行 stage_code 非法：{stage!r}")
        else:
            stage_counts[stage] = stage_counts.get(stage, 0) + 1
        conf = (row.get("confidence") or "").strip()
        if conf not in {"高", "中", "低"}:
            errors.append(f"第 {i} 行 confidence 非法：{conf!r}")
        else:
            confidence_counts[conf] = confidence_counts.get(conf, 0) + 1
        for col, lo, hi, allow_blank in (
            ("concreteness", 1.0, 5.0, True),
            ("opacity", 0.0, 1.0, True),
            ("cji", 0.0, 100.0, False),
            ("evidence_ratio", 0.0, 1.0, False),
        ):
            raw_val = (row.get(col) or "").strip()
            if raw_val == "":
                if not allow_blank:
                    errors.append(f"第 {i} 行 {col} 为空")
                continue
            try:
                val = float(raw_val)
                if not (lo <= val <= hi):
                    errors.append(f"第 {i} 行 {col} 越界：{val}")
            except ValueError:
                errors.append(f"第 {i} 行 {col} 不是数字")
        try:
            float((row.get("zipf") or "").strip())
        except ValueError:
            errors.append(f"第 {i} 行 zipf 不是数字")
        pos = (row.get("pos") or "").strip().lower()
        if pos and pos not in allowed_pos:
            errors.append(f"第 {i} 行 pos 非法：{pos!r}")
        reg = (row.get("register") or "").strip().lower()
        if reg and reg not in allowed_reg:
            errors.append(f"第 {i} 行 register 非法：{reg!r}")
        if not (row.get("ipa") or "").strip():
            warnings.append(f"第 {i} 行 ipa 为空")
    if len(set(stage_counts.values())) > 1:
        warnings.append(f"各阶样本数不均衡：{stage_counts}")
    review_counts: Dict[str, int] = {}
    for row in raw_rows:
        status = (row.get("review_status") or "").strip()
        review_counts[status] = review_counts.get(status, 0) + 1
    grade_counts: Dict[str, int] = {}
    valid_grades = {"G1", "G2", "G3", "G4", "G5", "G6", "G7"}
    for i, row in enumerate(raw_rows, start=2):
        grade = (row.get("grade_band") or "").strip().upper()
        if grade:
            if grade not in valid_grades:
                errors.append(f"第 {i} 行 grade_band 非法：{grade!r}")
            else:
                grade_counts[grade] = grade_counts.get(grade, 0) + 1
        for col, lo, hi in (("gai", 0.0, 100.0), ("l2_zh_load", 0.0, 100.0)):
            raw_val = (row.get(col) or "").strip()
            if raw_val == "":
                continue
            try:
                val = float(raw_val)
                if not (lo <= val <= hi):
                    errors.append(f"第 {i} 行 {col} 越界：{val}")
            except ValueError:
                errors.append(f"第 {i} 行 {col} 不是数字")
        flag = (row.get("content_flag") or "").strip().lower()
        if flag and flag not in {"none", "medium", "high"}:
            errors.append(f"第 {i} 行 content_flag 非法：{flag!r}")
        lemma = (row.get("lemma_id") or "").strip().lower()
        if lemma and not all(ch.isalpha() or ch in "' -" for ch in lemma):
            errors.append(f"第 {i} 行 lemma_id 含非法字符：{lemma!r}")
    return {
        "file": str(file_path),
        "ok": not errors,
        "n_rows": len(raw_rows),
        "stage_counts": stage_counts,
        "grade_counts": grade_counts,
        "confidence_counts": confidence_counts,
        "review_counts": review_counts,
        "errors": errors,
        "warnings": warnings,
    }