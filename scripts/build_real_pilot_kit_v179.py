"""构建 v1.79 真人试点工具包（6 周衔接营）（可打印 HTML + Markdown + 机器可读元数据）。

说明：本工具包是给真实教师/家长/学生使用的空白材料，不包含任何伪造的真人数据。
"""
from __future__ import annotations

import html as html_lib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.learning_loop_v179 import (  # noqa: E402
    build_launch_pack_v179, markdown_pilot_form, render_pilot_form_items,
)

CONSENT_TEXT = """### 家长/监护人知情同意书（模板，供学校或机构按本地要求调整）

我们邀请您的孩子参加“词阶 CiJie 小升初英语衔接 6 周营”的小规模匿名试用。试用目的不是考试或分班，而是检查学习材料是否清楚、难度是否合适、使用流程是否顺畅。

- 试用时长：约 6 周，每周 3–5 次，每次 10–15 分钟；可随时退出，不影响孩子在学校的任何评价。
- 收集内容：匿名编号、前后测得分、学习完成天数、匿名作答对错记录与简短感受；**不收集姓名、手机号、身份证号、住址、照片或声音**。
- 数据保存：学习记录只保存在试用设备的浏览器本地；如需汇总给项目组，仅提交匿名编号的纸质/电子表格。
- 风险与收益：没有已知风险；孩子可能感到学习负担，可随时暂停。可能的收益是复习更有节奏，但不保证成绩提升。
- 自愿原则：孩子不参加或中途退出，不会受到任何不利影响。

家长/监护人签名：____________　　日期：____________
学生本人是否愿意参加：□ 愿意　□ 不愿意　　学生签名：____________
"""

ASSENT_TEXT = """### 学生知情同意（用孩子能懂的话读给他/她听）

我们在试用一个英语单词学习小工具。你可以自己决定要不要参加。如果不想参加，完全没关系；开始后也可以随时停下来。我们不会收集你的名字和电话号码，只会用一个小号码记录你答对了几道题。你愿意试一下吗？□ 愿意　□ 不愿意
"""

TEACHER_GUIDE = """### 教师/带教者使用说明（约 20 分钟准备）

1. **匿名编号**：为每位学生分配 `S01`–`S12` 之类的匿名编号；不要在任何材料上写姓名、手机号、身份证号或学校全称。
2. **前测（约 10 分钟）**：使用本工具包的表 A（20 题），学生独立完成；教师只读说明，不提示答案。收卷后按参考答案记录得分（每题 1 分，满分 20）。
3. **使用学习闭环（6 周）**：把 `cijie-learning-loop-v1.79.html` 拷到电脑或平板本地，学生用 Chrome/Edge/Safari 打开；完成 12 题定级测后按 6 周 42 天计划每次学 1 天（8–9 个新词 + 间隔复习，答对后做拼写输出，每第 7 天为周复盘日）。无需注册，不联网。
4. **每周记录**：每周填写一次“6 周观察记录表”，记录完成天数与 1–5 分的主观感受；不要强迫学生加量。
5. **后测（第 6 周末，约 10 分钟）**：使用表 B（20 题），流程同前测。
6. **可选的教师内容复核**：如果教师愿意，可另用 v1.77 的 `teacher_review_worksheet_v177.tsv` 抽评 10 条内容（准确性/自然度/适龄性/译文 1–5 分），这属于额外的内容质量证据，不是本试点的必需条件。
7. **回传**：只回传匿名编号的汇总表与（可选）导出 JSON；不要回传设备上的其他浏览记录。

> 重要边界：6 周、12 人以内属于**可行性预试点**，只能帮助发现流程问题，不能证明学习效果或产品优于其他方法；不得用于升学、分班或商业宣传中的效果承诺。
"""

RUBRIC = """### 教师内容抽评表（可选，每项 1–5 分，1=明显不足，5=很好）

| 匿名编号 | 抽评材料（词/句/短文 ID） | 准确性 | 自然度 | 适龄性 | 中文译文 | 备注 |
|---|---|---|---|---|---|---|
| T01 |  |  |  |  |  |  |
| T01 |  |  |  |  |  |  |
| T01 |  |  |  |  |  |  |

如发现明显错误（如释义错误、例句语法错误、译文误导），请直接抄写原条目与修改建议。
"""

LOG_TABLE = """### 6 周观察记录表（学生匿名编号：________）

| 周次 | 本周完成计划天数（0–7） | 每次大约用时 | 最难/最卡的环节 | 学生主观感受（1=很吃力，5=轻松） | 带教者观察 |
|---|---|---|---|---|---|
| 第 1 周 |  |  |  |  |  |
| 第 2 周 |  |  |  |  |  |
| 第 3 周 |  |  |  |  |  |
| 第 4 周 |  |  |  |  |  |
| 第 5 周 |  |  |  |  |  |
| 第 6 周 |  |  |  |  |  |

完成 6 周后，学生愿意继续使用吗？□ 愿意　□ 不确定　□ 不愿意
"""

SCORE_SHEET = f"""### 前测/后测汇总表（匿名，教师用）

| 匿名编号 | 前测得分（/20） | 后测得分（/20） | 差值 | 6 周完成天数 | 定级起点（G1/G2/G3） | 备注 |
|---|---|---|---|---|---|---|
| S01 |  |  |  |  |  |  |
| S02 |  |  |  |  |  |  |
| S03 |  |  |  |  |  |  |
| S04 |  |  |  |  |  |  |
| S05 |  |  |  |  |  |  |
| S06 |  |  |  |  |  |  |
| S07 |  |  |  |  |  |  |
| S08 |  |  |  |  |  |  |

> 样本量很小时，前后测差值只能作为个体观察线索，不能当作平均学习效果或统计显著性结论。请勿在正式宣传中使用“提分 X 分”等表述。
"""


def _items_html(items: list[dict], title: str) -> str:
    out = [f'<section class="sheet"><h1>{html_lib.escape(title)}</h1>',
           '<div class="meta">匿名编号：____________　　日期：____________　　用时：______ 分钟</div>',
           '<p class="hint">说明：本卷用于匿名教学试点前后测，不作为考试成绩或任何高利害评价。题目为项目原创 / AI 辅助原创内容。</p>']
    for i, it in enumerate(items, start=1):
        out.append(f'<div class="q"><div class="qq">{i}. {html_lib.escape(it["prompt"])}</div><ol type="A">')
        for opt in it["options"]:
            out.append(f'<li>{html_lib.escape(opt)}</li>')
        out.append('</ol></div>')
    out.append('</section>')
    return "\n".join(out)


def _key_html(items: list[dict], title: str) -> str:
    out = [f'<section class="sheet"><h1>{html_lib.escape(title)}（教师答案页，勿发给学生）</h1>',
           '<div class="meta">匿名编号：____________</div><table><tr><th>题号</th><th>答案</th><th>题号</th><th>答案</th></tr>']
    half = (len(items) + 1) // 2
    for i in range(half):
        left = f"{i+1}. {chr(65 + items[i]['answerIndex'])}"
        if i + half < len(items):
            j = i + half
            right = f"{j+1}. {chr(65 + items[j]['answerIndex'])}"
        else:
            right = ""
        out.append(f"<tr><td>{left.split('.')[0]}</td><td>{left.split(' ',1)[1]}</td><td>{right.split('.')[0] if right else ''}</td><td>{right.split(' ',1)[1] if right else ''}</td></tr>")
    out.append("</table></section>")
    return "\n".join(out)


def _md_to_html_block(md: str) -> str:
    """极简 Markdown 转 HTML，只覆盖本工具包的标题/列表/段落/表格/加粗。"""
    lines = md.splitlines()
    html_lines: list[str] = []
    in_table = False
    in_list = False
    for raw in lines:
        line = raw.strip()
        if not line:
            if in_list:
                html_lines.append("</ul>"); in_list = False
            if in_table:
                html_lines.append("</table>"); in_table = False
            continue
        if line.startswith("### "):
            if in_list: html_lines.append("</ul>"); in_list = False
            if in_table: html_lines.append("</table>"); in_table = False
            html_lines.append(f"<h2>{html_lib.escape(line[4:])}</h2>")
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                html_lines.append("<table>"); in_table = True
                html_lines.append("<tr>" + "".join(f"<th>{html_lib.escape(c)}</th>" for c in cells) + "</tr>")
            else:
                html_lines.append("<tr>" + "".join(f"<td>{html_lib.escape(c)}</td>" for c in cells) + "</tr>")
        elif line.startswith("- "):
            if not in_list:
                html_lines.append("<ul>"); in_list = True
            html_lines.append(f"<li>{html_lib.escape(line[2:])}</li>")
        else:
            if in_list: html_lines.append("</ul>"); in_list = False
            if in_table: html_lines.append("</table>"); in_table = False
            safe = html_lib.escape(line).replace("**", "")
            html_lines.append(f"<p>{safe}</p>")
    if in_list: html_lines.append("</ul>")
    if in_table: html_lines.append("</table>")
    return "\n".join(html_lines)


def main() -> int:
    pack = build_launch_pack_v179()
    cards = pack["cards"]
    form_a = render_pilot_form_items(cards, count=20, seed=7901)
    form_b = render_pilot_form_items(cards, count=20, seed=7902, exclude_words=[x["word"] for x in form_a])
    overlap = sorted({x["word"] for x in form_a} & {x["word"] for x in form_b})
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    reports = ROOT / "reports" / "v1.18"
    for d in (docs, dist, reports):
        d.mkdir(parents=True, exist_ok=True)

    # Markdown 版
    md_parts = [
        "# 词阶 CiJie v1.79 真人试点工具包（空白·6 周衔接营）",
        "",
        "> 状态：`awaiting_human_data`（等待真人填写）。本文件不包含任何真实师生数据；所有题目来自项目 AI 辅助原创学习包，仍待真人复核。",
        "",
        TEACHER_GUIDE,
        "",
        "---",
        "",
        "## 表 A：前测（20 题，约 10 分钟）",
        "",
        markdown_pilot_form(form_a, "词阶 CiJie 小升初衔接前测（表 A）", answer_key=False),
        "",
        "## 表 A 参考答案（教师用）",
        "",
        markdown_pilot_form(form_a, "表 A 参考答案", answer_key=True).split("## 参考答案（教师用）")[1],
        "",
        "---",
        "",
        "## 表 B：后测（20 题，约 10 分钟）",
        "",
        markdown_pilot_form(form_b, "词阶 CiJie 小升初衔接后测（表 B）", answer_key=False),
        "",
        "## 表 B 参考答案（教师用）",
        "",
        markdown_pilot_form(form_b, "表 B 参考答案", answer_key=True).split("## 参考答案（教师用）")[1],
        "",
        "---",
        "",
        CONSENT_TEXT,
        "",
        ASSENT_TEXT,
        "",
        LOG_TABLE,
        "",
        SCORE_SHEET,
        "",
        RUBRIC,
        "",
        "## 数据回收与边界声明",
        "",
        "- 仅回收匿名编号的汇总表；不得收集学生姓名、手机号、身份证号、住址、照片或声音。",
        "- 本工具包得到的是可行性预试点数据：样本小、周期短、无对照组，只能用于发现问题，不能用于证明学习效果、提分幅度或商业宣传。",
        "- 若未来扩大为正式研究，需另行完成伦理审批/监护人同意/学生同意/数据保护影响评估（DPIA）与预注册。",
    ]
    md_text = "\n".join(md_parts) + "\n"
    (docs / "REAL_PILOT_KIT_v1.79.md").write_text(md_text, encoding="utf-8", newline="\n")

    # 可打印 HTML
    css = """
    @page{size:A4;margin:16mm}
    *{box-sizing:border-box}
    body{font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;color:#1f2f28;line-height:1.65;margin:0;background:#f4f1e9}
    .page{max-width:820px;margin:0 auto;background:#fff;padding:34px 38px;box-shadow:0 8px 28px rgba(0,0,0,.06)}
    h1{font-size:24px;margin:0 0 10px;color:#17553f}
    h2{font-size:19px;margin:26px 0 10px;padding-top:8px;border-top:2px solid #2e8f6e;color:#17553f;break-after:avoid}
    p{margin:8px 0}
    .meta{background:#eef6f1;border-radius:8px;padding:9px 12px;font-weight:600;margin:10px 0}
    .hint{font-size:13px;color:#59675f;background:#fbf1df;border-radius:8px;padding:8px 11px}
    .q{border:1px solid #dcd6c7;border-radius:10px;padding:11px 14px;margin:10px 0;break-inside:avoid}
    .qq{font-weight:700;font-size:17px;margin-bottom:4px}
    ol{margin:4px 0 0 20px;padding:0;columns:2;column-gap:26px}
    li{margin:2px 0;font-size:15px}
    table{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:13px}
    th,td{border:1px solid #cfc8b7;padding:6px 7px;text-align:left;vertical-align:top;min-height:26px}
    th{background:#f0ede4}
    ul{margin:6px 0 10px 22px;padding:0}
    .sheet{break-after:page}
    .sheet:last-child{break-after:auto}
    @media print{body{background:#fff}.page{box-shadow:none;padding:0;max-width:none}h2{break-after:avoid}.q{break-inside:avoid}}
    """
    body_parts = [
        '<section class="sheet"><h1>词阶 CiJie v1.79 · 小升初英语衔接 6 周营真人试点工具包</h1>',
        '<div class="meta">状态：awaiting_human_data（空白工具包，不含真实师生数据） · 内容：AI 辅助原创，待真人复核</div>',
        _md_to_html_block(TEACHER_GUIDE),
        _md_to_html_block(CONSENT_TEXT),
        _md_to_html_block(ASSENT_TEXT),
        _md_to_html_block(LOG_TABLE),
        _md_to_html_block(SCORE_SHEET),
        _md_to_html_block(RUBRIC),
        '<p class="hint">边界：本工具包得到的是小样本可行性预试点数据，不可用于证明学习效果、提分幅度或商业宣传。请只回收匿名编号汇总表。</p></section>',
        _items_html(form_a, "表 A · 前测（20 题，约 10 分钟）"),
        _key_html(form_a, "表 A 参考答案"),
        _items_html(form_b, "表 B · 后测（20 题，约 10 分钟）"),
        _key_html(form_b, "表 B 参考答案"),
    ]
    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>词阶 CiJie v1.79 真人试点工具包</title><style>{css}</style></head>
<body><div class="page"><p class="hint no-print" style="font-size:14px">提示：用浏览器打开后按 Ctrl/Cmd+P 可打印或另存为 PDF；按页眉提示分发给学生。本文件不联网、无外部资源。</p>{"".join(body_parts)}</div></body></html>"""
    out_html = dist / "cijie-v1.79-real-pilot-kit.html"
    out_html.write_text(html, encoding="utf-8", newline="\n")

    meta = {
        "version": pack["version"],
        "kind": "real_pilot_kit_blank",
        "status": "awaiting_human_data",
        "real_human_data": False,
        "synthetic": True,
        "human_review": False,
        "form_a_items": len(form_a),
        "form_b_items": len(form_b),
        "form_word_overlap": overlap,
        "form_a_bands": sorted({x["band"] for x in form_a}),
        "form_b_bands": sorted({x["band"] for x in form_b}),
        "kit_markdown": "docs/REAL_PILOT_KIT_v1.79.md",
        "kit_html": "dist/cijie-v1.79-real-pilot-kit.html",
        "kit_html_bytes": out_html.stat().st_size,
        "note": "空白真人试点工具包；不包含任何真实师生数据；只能用于可行性预试点，不能证明学习效果。",
    }
    (reports / "real_pilot_kit_v179.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"form_a": len(form_a), "form_b": len(form_b), "overlap": overlap, "html_bytes": meta["kit_html_bytes"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
