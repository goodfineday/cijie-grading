"""v1.36 学段/课标阶段适配报告（原创对齐，不复制任何官方词表）。

输出：
- G1/G2 儿童池与学段分布；
- 五个累计学段预设（primary_core / junior_core / senior_core / cet4_core / cet6_core）
  的实际选词数量、学段来源、核心内容覆盖率与内容标记分布；
- 与常见“小学 800 / 初中 1800 / 高中 3500 / CET4 4500 / CET6 6000”累计量目标的
  对照（目标是产品配置，不是官方课标原文，也不复制任何官方词表）。
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cijie.core_content import CORE_BY_WORD  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset  # noqa: E402


def main() -> int:
    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    out: dict = {
        "framework": "CiJie Curriculum Alignment Report v1.36 (original alignment, not an official curriculum word list)",
        "note": "累计目标来自本项目可配置预设，用于近似对标中国英语学习常见阶段词汇量；不复制任何官方课标、教材目录或词表。",
        "grade_counts": dict(Counter(r["grade_band"] for r in rows)),
        "child_pool": {
            "tier_counts": dict(Counter(r.get("child_tier", "") for r in rows if str(r.get("child_tier", "")).strip() not in ("", "9"))),
            "g1_plus_g2": sum(1 for r in rows if r["grade_band"] in ("G1", "G2")),
        },
        "presets": {},
    }
    for key, cfg in SCHOOL_PRESETS.items():
        sel = select_school_preset(rows, key)
        words = [r["word"] for r in sel]
        core = [w for w in words if w in CORE_BY_WORD]
        rec = {
            "label": cfg["label"],
            "target": cfg["target"],
            "max_band": cfg["max_band"],
            "exclude_flags": sorted(cfg.get("exclude_flags") or []),
            "selected": len(sel),
            "grade_counts": dict(Counter(r["grade_band"] for r in sel)),
            "content_flag_counts": dict(Counter(r.get("content_flag", "none") for r in sel)),
            "stage_counts": dict(Counter(r.get("stage_code", "") for r in sel)),
            "core_covered": len(core),
            "core_coverage": round(len(core) / len(sel), 4) if sel else 0.0,
            "cji_mean": round(sum(float(r["cji"]) for r in sel) / len(sel), 2) if sel else None,
            "gai_mean": round(sum(float(r["gai"]) for r in sel) / len(sel), 2) if sel else None,
        }
        out["presets"][key] = rec
        print(key, rec["selected"], rec["grade_counts"], "core", rec["core_covered"], rec["core_coverage"])
    out["ok"] = all(v["selected"] == v["target"] for v in out["presets"].values())
    dst = ROOT / "reports" / "v1.18" / "curriculum_alignment_v136.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ok", out["ok"], "->", dst)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())