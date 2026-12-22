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
    return entries