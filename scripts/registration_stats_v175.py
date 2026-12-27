"""v1.75 登记材料统计：源程序/文档规模与数据资产计数（供软著/作品登记草稿引用）。"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.passages import TEXTS as PASSAGES  # noqa: E402


def count_py(paths):
    files = 0
    lines = 0
    blank = 0
    for p in paths:
        files += 1
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            lines += 1
            if not line.strip():
                blank += 1
    return {"files": files, "total_lines": lines, "non_blank_lines": lines - blank}


def count_tsv_rows(path: Path) -> int:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return sum(1 for _ in csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    src_stats = count_py(sorted((SRC / "cijie").glob("*.py")))
    script_stats = count_py(sorted((ROOT / "scripts").glob("*.py")))
    test_stats = count_py(sorted((ROOT / "tests").glob("*.py")))
    doc_files = sorted((ROOT / "docs").rglob("*.md"))
    doc_lines = sum(len(p.read_text(encoding="utf-8", errors="replace").splitlines()) for p in doc_files)
    lines_per_page = 50
    pages = (src_stats["total_lines"] + lines_per_page - 1) // lines_per_page
    report = {
        "version": "1.75.0",
        "generated_for": "software_copyright_and_work_registration_draft",
        "submitted": False,
        "note": "仅用于登记草稿引用；所有登记/申请均未提交。源程序页数按每页50行估算，正式提交以中国版权保护中心要求与代理机构核对为准。",
        "source_code": {
            **src_stats,
            "estimated_pages_at_50_lines": pages,
            "submission_note": "一般提交前、后各连续30页（不足60页提交全部），页眉标注软件名称与版本号。",
        },
        "scripts": script_stats,
        "tests": test_stats,
        "docs": {"markdown_files": len(doc_files), "total_lines": doc_lines},
        "data_assets": {
            "lexicon_rows": count_tsv_rows(ROOT / "data" / "cijie_lexicon.tsv"),
            "core_content_rows": count_tsv_rows(ROOT / "data" / "cijie_core_content.tsv"),
            "usage_rows": count_tsv_rows(ROOT / "data" / "cijie_usage_notes.tsv"),
            "senses_phrases_rows": count_tsv_rows(ROOT / "data" / "cijie_senses_phrases.tsv"),
            "word_topics_rows": count_tsv_rows(ROOT / "data" / "cijie_word_topics.tsv"),
            "passages": len(PASSAGES),
            "semantic_gold_rows": count_tsv_rows(ROOT / "data" / "cijie_semantic_gold_v167.tsv"),
        },
        "registration_fields_pending": [
            "著作权人姓名/身份证号/地址/主体（不在仓库保存）",
            "首次发表日期与发表证明",
            "作品登记拆分方案与是否剔除第三方 IPA 字段",
            "商标类别与近似检索结果",
            "时间戳/公证机构与律师意见",
        ],
    }
    out = ROOT / "reports" / "v1.18" / "registration_stats_v175.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "src_lines": src_stats["total_lines"], "src_files": src_stats["files"], "est_pages": pages,
        "scripts": script_stats["files"], "tests": test_stats["files"], "docs": len(doc_files),
        "data_assets": report["data_assets"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

