# -*- coding: utf-8 -*-
"""v1.81 旗舰 6 周课程包：生成可离线打开/打印的 HTML 与 Markdown。

全部为项目原创模板；不包含真实学生数据，不冒充真人教师评价。
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v181 import CAMP_DAYS, CAMP_WEEKS, WEEK_OUTPUT_TASKS  # noqa: E402

OUT_MD = ROOT / "dist" / "cijie-6week-course-kit-v1.81.md"
OUT_HTML = ROOT / "dist" / "cijie-6week-course-kit-v1.81.html"
REPORT = ROOT / "reports" / "v1.18" / "course_kit_build_v181.json"

INTRO = [
    "词阶 CiJie 6 周旗舰课程包：面向小升初衔接与小学高段复习的 300 个核心实词，按 42 天（36 个学习日 + 6 个复盘日）推进。",
    "每天 10–15 分钟：先复习到期词与错词，再学 9 个新词；完成拼写与中译英输出；周末做一次周输出任务和复盘。",
    "课程含 6 个原创周输出任务、家长一页纸、教师观察摘要、学生 6 周结营报告与错词本；离线 HTML 可直接打开、打印为 A4。",
]
BOUNDARY = [
    "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实教师评审数据 0、真实学生数据 0。",
    "本课程不是教材同步材料，不照搬任何教材单元标题、目录、课文、例题或角色名；不标注“配套/同步教材”。",
    "报告只汇总本机学习记录，不是标准化测评、成绩单或教师诊断，不预测考试成绩，不宣称提分或学习效果；不与同学比较排名。",
    "项目不宣称绝对零法律风险；律师意见、软件著作权、商标与真实课堂试点仍待后续推进。",
]


def build_markdown() -> str:
    lines = [
        f"# 词阶 CiJie · 6 周旗舰课程包（v{cijie.__version__}）",
        "",
        "## 一、课程说明",
        "",
    ]
    lines += [f"- {x}" for x in INTRO]
    lines += ["", "## 二、6 周课程地图与周输出任务", "", "| 周 | 主题 | 周输出任务 | 输出形式 | 最少用词 | 预计用时 |", "|---|---|---|---|---:|---:|"]
    for t in WEEK_OUTPUT_TASKS:
        lines.append(f"| 第 {t['week']} 周 | {t['theme']} | {t['title']} | {t['output_type']} | {t['min_words_used']} 词 | {t['estimated_minutes']} 分钟 |")
    lines += [""]
    for t in WEEK_OUTPUT_TASKS:
        lines += [
            f"### 第 {t['week']} 周 · {t['title']}（{t['theme']}）",
            "",
            f"- 任务说明：{t['prompt']}",
            f"- 输出形式：{t['output_type']}；最少用词：{t['min_words_used']} 个；预计：{t['estimated_minutes']} 分钟。",
            f"- 句式支架：{' / '.join('“' + s + '”' for s in t.get('sentence_starters', []))}",
            f"- 完成标准：{'；'.join(t.get('checklist', [])) or '能独立完成并朗读一遍，家长或老师只听不改。'}",
            "",
        ]
    lines += [
        "## 三、家长一页纸（模板，可打印）",
        "",
        "- 学生姓名：________　当前周：第 ____ 周　日期：________",
        "- 本周完成天数：____ / 7　本周学习总时长约：____ 分钟",
        "- 本周最熟练的 3 件事（例如：坚持复习、拼写更稳、敢开口）：",
        "  1. ____________________　2. ____________________　3. ____________________",
        "- 本周遇到的 1 个困难：____________________________________________",
        "- 本周周输出任务完成情况：□ 已完成　□ 进行中　□ 需要帮助",
        "- 家长只想问孩子的 3 个问题：",
        "  1. 这周你最喜欢哪个新词？为什么？",
        "  2. 哪个词你最容易拼错？你打算怎么记住它？",
        "  3. 周输出任务里，你最满意哪一句？",
        "- 下周只约定 1 个小目标：__________________________________________",
        "",
        "## 四、教师观察摘要（模板，可打印）",
        "",
        "- 学生姓名：________　观察周期：第 ____ 周　填表人：________",
        "- 完成计划日：____ / 7；累计作答：____ 次；总正确率：____%",
        "- 拼写正确率：____%；听写正确：____ / ____；中译英输出：____ / ____",
        "- 主要错因（可多选）：□ 漏字母　□ 多字母　□ 字母顺序　□ 元音混淆　□ 辅音混淆　□ 其他",
        "- 需优先关注的 5 个词：____________________________________________",
        "- 下周教学建议（单选或补充）：□ 拼写巩固　□ 口头造句　□ 阅读输入　□ 保持节奏",
        "- 观察备注（只记录可见行为，不贴标签）：________________________________",
        "",
        "## 五、学生 6 周结营报告（模板，可打印）",
        "",
        "- 学生姓名：________　结营日期：________",
        "- 完成计划日：____ / 42；已接触：____ 词；能拼写及以上：____ 词；已掌握：____ 词",
        "- 分级阅读：已读 ____ 篇；听写：正确 ____ / ____；拼写正确率：____%",
        "- 我最有把握的 5 个词：____________________________________________",
        "- 我攻克的最难的 3 个词：__________________________________________",
        "- 6 个周输出任务中，我最想保存的作品是：____________________________",
        "- 下一轮我的 1 个目标：____________________________________________",
        "- 家长/教师寄语：__________________________________________________",
        "",
        "## 六、使用与打印建议",
        "",
        "- 建议 A4 双面打印；每周打印 1 张“家长一页纸”和 1 张“教师观察摘要”，结营时打印 1 张“结营报告”。",
        "- 离线应用 `cijie-learning-loop-v1.81.html` 中可导出学习报告 Markdown 与错词本，粘贴到本模板或直接打印。",
        "- 听写功能使用设备本地语音合成，不夹带任何预录音频；音频权利方案见 `docs/AUDIO_PLAN_v1.81.md`。",
        "",
        "## 七、证据与权利边界",
        "",
    ]
    lines += [f"- {x}" for x in BOUNDARY]
    lines += ["", "---", "", f"版本：{cijie.__version__}　许可：见仓库 LICENSE 与 NOTICE；原创内容版权归项目作者所有。", ""]
    return "\n".join(lines)


def build_html() -> str:
    esc = html.escape
    weeks_rows = "".join(
        f"<tr><td>第 {t['week']} 周</td><td>{esc(t['theme'])}</td><td>{esc(t['title'])}</td><td>{esc(t['output_type'])}</td><td>{t['min_words_used']} 词</td><td>{t['estimated_minutes']} 分钟</td></tr>"
        for t in WEEK_OUTPUT_TASKS)
    task_cards = "".join(
        f"""<section class="task"><h3>第 {t['week']} 周 · {esc(t['title'])} <span class="muted">（{esc(t['theme'])}）</span></h3>
        <p><b>任务说明：</b>{esc(t['prompt'])}</p>
        <p><b>输出形式：</b>{esc(t['output_type'])}　<b>最少用词：</b>{t['min_words_used']} 个　<b>预计：</b>{t['estimated_minutes']} 分钟</p>
        <p><b>句式支架：</b>{' / '.join('“' + esc(s) + '”' for s in t.get('sentence_starters', []))}</p>
        <p><b>完成标准：</b>{esc('；'.join(t.get('checklist', [])) or '能独立完成并朗读一遍，家长或老师只听不改。')}</p></section>"""
        for t in WEEK_OUTPUT_TASKS)
    lines_blank = "<div class='ruleline'></div>"
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>词阶 CiJie · 6 周旗舰课程包 v{cijie.__version__}</title>
<style>
:root{{--ink:#1f2a24;--muted:#5d6b62;--line:#cfd8d1;--soft:#f3f7f3;--accent:#1f6f54;}}
*{{box-sizing:border-box}} body{{margin:0;background:#eef2ee;color:var(--ink);font:15px/1.75 "Microsoft YaHei","PingFang SC",system-ui,sans-serif;}}
.page{{max-width:940px;margin:18px auto;background:#fff;padding:34px 40px;border:1px solid var(--line);border-radius:10px;}}
h1{{font-size:27px;margin:0 0 6px;letter-spacing:.3px}} h2{{font-size:20px;margin:28px 0 10px;color:var(--accent);border-bottom:2px solid #d7e6dd;padding-bottom:5px}}
h3{{font-size:16px;margin:14px 0 6px}} p{{margin:7px 0}} ul{{margin:6px 0 6px 20px;padding:0}} .muted{{color:var(--muted);font-weight:400;font-size:13px}}
.sub{{color:var(--muted);margin-bottom:18px}} table{{width:100%;border-collapse:collapse;margin:10px 0;font-size:14px}} th,td{{border:1px solid var(--line);padding:7px 8px;text-align:left}} th{{background:var(--soft)}}
.task{{border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:6px;padding:10px 14px;margin:10px 0;background:#fbfdfb;page-break-inside:avoid}}
.boundary{{background:#fff8e8;border:1px solid #ecd59c;border-radius:7px;padding:10px 14px}} .ruleline{{height:26px;border-bottom:1px solid #9aa8a0;margin:10px 0}}
.printbtn{{position:fixed;right:20px;top:18px;background:var(--accent);color:#fff;border:0;border-radius:999px;padding:9px 16px;font-size:14px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.18)}}
@media print{{body{{background:#fff}} .page{{margin:0;max-width:none;border:0;border-radius:0;padding:0 6mm}} .printbtn{{display:none}} h2{{break-after:avoid}} .task,table{{break-inside:avoid}} @page{{size:A4;margin:13mm}}}}
</style></head><body>
<button class="printbtn" onclick="window.print()">打印 / 存 PDF</button>
<main class="page">
<h1>词阶 CiJie · 6 周旗舰课程包</h1>
<p class="sub">300 核心实词 · 42 天（36 个学习日 + 6 个复盘日）· 每天 10–15 分钟 · 版本 v{esc(cijie.__version__)}</p>
<h2>一、课程说明</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in INTRO)}</ul>
<h2>二、6 周课程地图与周输出任务</h2>
<table><thead><tr><th>周</th><th>主题</th><th>周输出任务</th><th>输出形式</th><th>最少用词</th><th>预计用时</th></tr></thead><tbody>{weeks_rows}</tbody></table>
{task_cards}
<h2 style="break-before:page">三、家长一页纸（可打印）</h2>
<p>学生姓名：________　当前周：第 ____ 周　日期：________　　本周完成天数：____ / 7</p>
<div class='ruleline'></div><p><b>本周最熟练的 3 件事</b>（例如：坚持复习、拼写更稳、敢开口）：</p><div class='ruleline'></div><div class='ruleline'></div>
<p><b>本周遇到的 1 个困难：</b></p><div class='ruleline'></div>
<p><b>本周周输出任务完成情况：</b>□ 已完成　□ 进行中　□ 需要帮助</p>
<p><b>家长只想问孩子的 3 个问题：</b>1. 这周你最喜欢哪个新词？为什么？　2. 哪个词你最容易拼错？你打算怎么记住它？　3. 周输出任务里，你最满意哪一句？</p>
<p><b>下周只约定 1 个小目标：</b></p><div class='ruleline'></div>
<h2 style="break-before:page">四、教师观察摘要（可打印）</h2>
<p>学生姓名：________　观察周期：第 ____ 周　填表人：________</p>
<p>完成计划日：____ / 7；累计作答：____ 次；总正确率：____%；拼写正确率：____%；听写正确：____ / ____；中译英输出：____ / ____</p>
<p><b>主要错因（可多选）：</b>□ 漏字母　□ 多字母　□ 字母顺序　□ 元音混淆　□ 辅音混淆　□ 其他　□ 字母替换　□ 完全不会</p>
<p><b>需优先关注的 5 个词：</b></p><div class='ruleline'></div>
<p><b>下周教学建议：</b>□ 拼写巩固　□ 口头造句　□ 阅读输入　□ 保持节奏　补充：________________</p>
<p><b>观察备注（只记录可见行为，不贴标签）：</b></p><div class='ruleline'></div><div class='ruleline'></div>
<h2 style="break-before:page">五、学生 6 周结营报告（可打印）</h2>
<p>学生姓名：________　结营日期：________</p>
<p>完成计划日：____ / 42；已接触：____ 词；能拼写及以上：____ 词；已掌握：____ 词；分级阅读：____ 篇；听写正确：____ / ____</p>
<p><b>我最有把握的 5 个词：</b></p><div class='ruleline'></div>
<p><b>我攻克的最难的 3 个词：</b></p><div class='ruleline'></div>
<p><b>6 个周输出任务中，我最想保存的作品是：</b></p><div class='ruleline'></div>
<p><b>下一轮我的 1 个目标：</b></p><div class='ruleline'></div>
<p><b>家长/教师寄语：</b></p><div class='ruleline'></div><div class='ruleline'></div>
<h2>六、使用与打印建议</h2><ul>
<li>建议 A4 双面打印；每周打印 1 张“家长一页纸”和 1 张“教师观察摘要”，结营时打印 1 张“结营报告”。</li>
<li>离线应用 <code>cijie-learning-loop-v1.81.html</code> 可导出学习报告 Markdown 与错词本；听写使用设备本地语音合成，不夹带任何预录音频。</li>
<li>音频权利方案见 <code>docs/AUDIO_PLAN_v1.81.md</code>；课程地图见 <code>docs/COURSE_MAP_v1.81.md</code>。</li></ul>
<h2>七、证据与权利边界</h2><div class="boundary"><ul>{''.join(f'<li>{esc(x)}</li>' for x in BOUNDARY)}</ul></div>
<p class="muted">版本：{esc(cijie.__version__)}　许可：见仓库 LICENSE 与 NOTICE；原创内容版权归项目作者所有。</p>
</main></body></html>
"""


def main() -> int:
    md = build_markdown()
    html_text = build_html()
    OUT_MD.write_text(md, encoding="utf-8", newline="\n")
    OUT_HTML.write_text(html_text, encoding="utf-8", newline="\n")
    rep = {"version": cijie.__version__, "kind": "course_kit_build_v181", "synthetic": True, "human_review": False,
           "real_student_data": False, "weeks": CAMP_WEEKS, "days": CAMP_DAYS, "weekly_output_tasks": len(WEEK_OUTPUT_TASKS),
           "markdown_bytes": len(md.encode("utf-8")), "html_bytes": len(html_text.encode("utf-8")),
           "markdown": str(OUT_MD.relative_to(ROOT)).replace("\\", "/"), "html": str(OUT_HTML.relative_to(ROOT)).replace("\\", "/"),
           "note": "课程包为项目原创模板与学习任务，不含真实学生数据，不宣称提分或学习效果。"}
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rep, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
