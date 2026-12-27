"""构建 v1.81 可打印错词本工具包：docs/MISTAKE_BOOK_v1.81.md 与 dist/cijie-v1.81-mistake-book.html。

示例采用 AI 构造的匿名学习记录（synthetic=true / real_human_data=false / human_review=false），
不是真实学生数据；真实使用时由离线学习应用从本机记录导出。
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v181 import build_launch_pack_v181  # noqa: E402
from cijie.learning_loop_v180 import build_mistake_book, render_mistake_book_markdown  # noqa: E402


def main() -> int:
    pack = build_launch_pack_v181()
    cards = pack["cards"]
    # AI 构造的匿名示例记录（仅用于演示错词本形态）
    demo_records = {
        "man": {"stage": 2, "attempts": 3, "correct": 1, "streak": 1, "lapses": 2, "prod_attempts": 3, "prod_correct": 1},
        "look": {"stage": 1, "attempts": 2, "correct": 1, "streak": 1, "lapses": 1, "prod_attempts": 2, "prod_correct": 1},
        "beautiful": {"stage": 2, "attempts": 3, "correct": 2, "streak": 1, "lapses": 1, "prod_attempts": 3, "prod_correct": 2},
        "evening": {"stage": 1, "attempts": 2, "correct": 1, "streak": 0, "lapses": 1, "prod_attempts": 2, "prod_correct": 1},
    }
    demo_history = [
        {"word": "man", "correct": 0, "type": "production", "kind": "spell", "error_type": "missing_letter"},
        {"word": "man", "correct": 0, "type": "recognition", "kind": "recognition"},
        {"word": "look", "correct": 0, "type": "production", "kind": "spell", "error_type": "transposition"},
        {"word": "beautiful", "correct": 0, "type": "production", "kind": "spell", "error_type": "vowel_confusion"},
        {"word": "evening", "correct": 0, "type": "production", "kind": "spell", "error_type": "extra_letter"},
        {"word": "man", "correct": 1, "type": "production", "kind": "spell"},
        {"word": "evening", "correct": 0, "type": "production", "kind": "spell", "mode": "dictation", "error_type": "missing_letter"},
    ]
    book = build_mistake_book(cards, demo_records, demo_history, limit=60)
    book["synthetic"] = True
    book["real_human_data"] = False
    book["human_review"] = False
    book["kind"] = "mistake_book_synthetic_demo_v181"
    book["note"] = "AI 构造示例，synthetic=true / real_human_data=false / human_review=false；不是真实学生数据，也不是测评报告。"

    md = render_mistake_book_markdown(book, title="我的错词本（v1.81 示例）")
    md = md.replace("> 词阶 CiJie v", "> 标记：AI 构造示例 · synthetic=true / human_review=false · 不是真实学生数据\n>\n> 词阶 CiJie v", 1)
    md_path = ROOT / "docs" / "MISTAKE_BOOK_v1.81.md"
    md_path.write_text(md, encoding="utf-8", newline="\n")

    # 独立可打印 HTML（无外链、无脚本）
    rows = []
    for idx, it in enumerate(book["items"], 1):
        rows.append(
            "<article class='item'>"
            f"<h2><span class='no'>{idx}</span><span class='word'>{html.escape(it['word'])}</span>"
            f"<span class='ipa'>/{html.escape(it['ipa'])}/</span>"
            f"<span class='tag'>{html.escape(it['band'])} · {html.escape(it['mastery_label'])}</span></h2>"
            f"<p class='zh'>{html.escape(it['zh'])}</p>"
            f"<p class='meta'>累计错误 {it['lapses']} 次；练习 {it['attempts']} 次，正确 {it['correct']} 次（{it['accuracy_pct']}%）"
            + (f" · 主要错因：{html.escape(it['top_error_label'])}" if it.get("top_error_label") else "")
            + "</p>"
            f"<p class='tip'><b>复习提示：</b>{html.escape(it['advice_zh'])}</p>"
            f"<p class='ex'><b>例句：</b>{html.escape(it['example'])}<br><span>{html.escape(it['example_zh'])}</span></p>"
            "<div class='lines'><div>重写：<span class='line'></span></div><div>遮住中文默写：<span class='line'></span></div></div>"
            "</article>"
        )
    by_type = book.get("by_error_type") or {}
    total_typed = sum(int(v.get("count", 0)) for v in by_type.values())
    chips = "".join(
        f"<span class='chip'>{html.escape(v['label'])} {v['count']} 次（{round(v['count'] / max(1, total_typed) * 100)}%）</span>"
        for v in sorted(by_type.values(), key=lambda x: -int(x.get("count", 0)))
    )
    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>词阶 CiJie v{html.escape(cijie.__version__)} · 可打印错词本（AI 构造示例）</title>
<style>
:root{{--ink:#1f2a24;--muted:#5f6b64;--line:#d9d4c7;--brand:#2f6b4f;--soft:#f3f7f4;--paper:#fffdf8}}
*{{box-sizing:border-box}}
body{{margin:0;background:#ece9e0;color:var(--ink);font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;line-height:1.55}}
.page{{max-width:820px;margin:0 auto;padding:26px 22px 40px;background:var(--paper)}}
.banner{{background:#fbf3df;border:1px solid #e8d5a8;border-radius:10px;padding:9px 12px;font-size:13px;margin-bottom:14px}}
h1{{font-size:24px;margin:0 0 4px}}
.sub{{color:var(--muted);font-size:13px;margin:0 0 14px}}
.summary{{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 16px}}
.chip{{border:1px solid var(--line);border-radius:999px;padding:3px 10px;font-size:12.5px;background:#fff}}
.item{{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-top:11px;background:#fff;break-inside:avoid}}
.item h2{{margin:0 0 4px;font-size:18px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}}
.no{{display:inline-flex;width:24px;height:24px;border-radius:50%;background:var(--brand);color:#fff;font-size:13px;justify-content:center;align-items:center}}
.ipa{{color:var(--muted);font-weight:500;font-size:14px}}
.tag{{font-size:12px;font-weight:600;color:var(--brand);background:var(--soft);border-radius:999px;padding:2px 8px}}
.item p{{margin:4px 0;font-size:14px}}
.zh{{font-weight:700}}
.meta{{color:var(--muted)}}
.lines{{display:grid;gap:6px;margin-top:8px;font-size:13.5px;color:var(--muted)}}
.line{{display:inline-block;border-bottom:1px solid #b9b4a7;min-width:62%;height:1.2em;vertical-align:middle;margin-left:4px}}
footer{{margin-top:16px;color:var(--muted);font-size:12.5px;border-top:1px dashed var(--line);padding-top:10px}}
@media print{{body{{background:#fff}}.page{{max-width:none;padding:0}}.banner{{border:1px solid #bbb}}}}
</style>
</head>
<body>
<main class="page">
<div class="banner"><b>AI 构造示例：</b>synthetic=true / real_human_data=false / human_review=false。本页用于展示错词本打印形态，不是真实学生数据；真实使用时由离线学习应用根据本机匿名记录导出后打印。</div>
<h1>我的错词本</h1>
<p class="sub">词阶 CiJie v{html.escape(cijie.__version__)} · 错词本（由本机匿名学习记录导出，不是成绩单或测评报告）</p>
<div class="summary"><span class="chip">错词 {book['total_words_with_mistakes']} 词</span>{chips}</div>
{''.join(rows)}
<footer>说明：错词本根据本机匿名学习记录自动生成，不是标准化测评、成绩单或教师诊断；建议打印后先看提示、再遮住中文默写，第二天回看一次。离线应用内可在“周报”页一键打印或导出 Markdown。</footer>
</main>
</body>
</html>
"""
    out_html = ROOT / "dist" / "cijie-v1.81-mistake-book.html"
    out_html.write_text(page, encoding="utf-8", newline="\n")
    summary = {
        "version": cijie.__version__,
        "kind": "mistake_book_print_kit_v181",
        "synthetic": True,
        "real_human_data": False,
        "human_review": False,
        "items": len(book["items"]),
        "words": [x["word"] for x in book["items"]],
        "by_error_type": book["by_error_type"],
        "md_path": "docs/MISTAKE_BOOK_v1.81.md",
        "html_path": "dist/cijie-v1.81-mistake-book.html",
        "html_bytes": out_html.stat().st_size,
        "note": "示例记录为 AI 构造，用于演示错词本格式；真实使用时由离线应用从本机匿名记录导出。",
    }
    rep = ROOT / "reports" / "v1.18" / "mistake_book_kit_v181.json"
    rep.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"items": len(book["items"]), "html_bytes": out_html.stat().st_size, "words": summary["words"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())