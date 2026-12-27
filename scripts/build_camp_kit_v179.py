"""构建 v1.79 小升初 6 周衔接营打印工具包（Markdown + 单文件 HTML + JSON 元数据）。

内容：6 周概览、42 天日程（每天新词/复习数/周复盘）、周词表（300 词含中文释义）、
家长一页纸、教师使用说明、空白周复盘与观察记录表。全部为空白模板，不含任何真实师生数据。
"""
from __future__ import annotations

import hashlib
import html as html_lib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402


def esc(v: object) -> str:
    return html_lib.escape(str(v))


def md_table(headers: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return out


def main() -> int:
    pack = cijie.build_launch_pack_v179()
    plan = cijie.build_camp_plan(pack["cards"])
    stats = cijie.pack_stats_v179(pack)
    card_by_w = {c["w"]: c for c in pack["cards"]}
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    reports = ROOT / "reports" / "v1.18"
    for d in (docs, dist, reports):
        d.mkdir(parents=True, exist_ok=True)

    # 每周词表（来自 42 天日程的新词）
    week_words: dict[int, list[str]] = {}
    for row in plan["schedule"]:
        week_words.setdefault(row["week"], []).extend(row["new"])

    md: list[str] = [
        "# 词阶 CiJie v1.79 · 小升初英语 6 周衔接营（打印工具包）",
        "",
        "> 性质：项目原创 / AI 辅助原创的空白营期工具，`synthetic=true / human_review=false`，不含任何真实学生数据；不是官方课标，不是标准化测试，不用于考试、分班或升学。",
        "",
        "## 一、6 周营总览",
        "",
        f"- 词量：{stats['card_count']} 个核心实词（名词 140 / 动词 90 / 形容词 70），全部具备核心释义、原创例句与中文译文、用法提示、义项与短语双层深度（{stats['depth_both_complete']}/300）以及拼写、中译英输出题。",
        "- 周期：6 周共 42 天，其中 36 个学习日 + 6 个周复盘日（每第 7 天不学新词）。",
        "- 每天节奏：约 15 分钟；学习日 8–9 个新词 + 1/3/7/14 天间隔复习；答对的新词立刻做一次拼写输出，可选做中译英；做错的词进入后续错词加练（最多 6 个/天）。",
        "- 定级：用离线应用 `dist/cijie-learning-loop-v1.79.html` 的 12 题启发式定级测决定 G1/G2/G3 起点；结果可手动调整，不是考试。",
        "- 配套短文：6 篇 G3/G4 可解码性 ≥95% 的原创短文（在离线应用“分级阅读”中）。",
        "- 进度记录：应用自动保存到本机浏览器；本打印工具包用于不上机时的周复盘、家长签字与带教记录。",
        "",
        "## 二、6 周主题与 can-do 自检",
        "",
    ]
    wrows = []
    for w in plan["weeks_info"]:
        wrows.append([f"第 {w['week']} 周", f"Day {w['start_day']}–{w['end_day']}", w["theme"], str(w["new_words"]), f"Day {w['checkpoint_day']}", "；".join(w["can_do"])])
    md += md_table(["周次", "日期编号", "主题", "新词数", "周复盘日", "本周 can-do 自检（项目原创，不是官方课标）"], wrows)
    md += [
        "",
        "## 三、42 天日程表",
        "",
        "> 计划按“天”编号而不是绑定真实日期；可以今天补昨天，也可提前查看。复盘日只复习本周词，不加新词。",
        "",
    ]
    day_rows = []
    for row in plan["schedule"]:
        nw = "、".join(row["new"]) if row["new"] else "—（周复盘，不加新词）"
        day_rows.append([f"Day {row['day']:02d}", f"W{row['week']}", "周复盘" if row["is_checkpoint"] else "学习日", str(row["new_count"]), str(row["review_count"]), nw])
    md += md_table(["天", "周", "类型", "新词数", "复习数", "新词"], day_rows)
    md += [
        "",
        "## 四、家长一页纸",
        "",
        "### 致家长",
        "",
        "这份 6 周营不是补课班，也不是考试集训。它只做一件事：用 6 周、每天约 15 分钟，把孩子小学阶段最常用的 300 个英语实词从“看着眼熟”推进到“听得懂、认得出、写得出、放进句子里用得上”。",
        "",
        "### 家长每天可以做的 3 件小事",
        "",
        "1. **保证时间，不催速度**：每天 15 分钟即可；如果当天很累，完成复习和错词加练就好，不必硬加新词。",
        "2. **听孩子读一遍例句**：不用懂英语，只要听孩子把词卡上的例句大声读出来；读完问一句“这句话什么意思？”，让孩子说中文。",
        "3. **每周复盘日签一次字**：每第 7 天是周复盘日，不加新词；看看孩子本周完成了几天，选 2–3 个仍会拼错的词，下周多想一遍。",
        "",
        "### 请避免",
        "",
        "- 不要用“考了多少分”“错了几个”评价孩子；应用里的掌握度只用于安排复习，不是成绩单。",
        "- 不要一次坐太久或连续补很多天；间隔复习（第 1/3/7/14 天）比一次背很多更有效。",
        "- 不要向孩子承诺“6 周一定提多少分”；项目和本材料均未做真实学生效度验证，不承诺提分。",
        "",
        "### 家长周签字表（空白）",
        "",
    ]
    md += md_table(["周次", "本周完成天数（0–7）", "孩子最轻松的一天", "孩子最卡的一个词", "家长签字/日期"], [[f"第 {i} 周", "", "", "", ""] for i in range(1, 7)])
    md += [
        "",
        "## 五、教师/带教者说明",
        "",
        "1. **班前准备**：把 `dist/cijie-learning-loop-v1.79.html` 拷到每台电脑/平板本地，用 Chrome/Edge/Safari 打开即可，无需安装、无需联网、无需账号。",
        "2. **第一天（约 25 分钟）**：学生完成 12 题启发式定级测（约 3 分钟），按结果或个人情况确认 G1/G2/G3 起点，然后开始 Day 1。",
        "3. **每天流程（约 15 分钟）**：先做错词加练 → 间隔复习 → 新词词卡 → 检索检测 → 答对后拼写输出（可选中译英）→ 当天结算。",
        "4. **周复盘日（每第 7 天）**：不排新词；完成复习队列后，用本工具包的“周复盘表”选 3 个薄弱词口头造句或听写。",
        "5. **第 6 周收尾**：完成 Day 42 复盘后，可用 `dist/cijie-v1.79-real-pilot-kit.html` 的表 B 做匿名后测（如需要前测对照，开营时用表 A）。",
        "6. **数据边界**：如需收集反馈，只使用匿名编号与空白记录表；不收集学生姓名、手机号、身份证号、住址、照片或声音。",
        "",
        "> 重要边界：本营期为可行性学习工具，不是经过效度校准的课程产品；未经真人教师复核的内容仅作试用，不得用于升学、分班或商业效果承诺。",
        "",
        "## 六、周复盘记录表（空白模板）",
        "",
    ]
    for wk in range(1, 7):
        w = plan["weeks_info"][wk - 1]
        md += [
            f"### 第 {wk} 周复盘表 · 主题：{w['theme']}（Day {w['start_day']}–{w['end_day']}）",
            "",
            f"- 本周 can-do：{'；'.join(w['can_do'])}",
            "",
        ]
        md += md_table(["项目", "记录"], [
            ["本周完成学习日（/6）", ""],
            ["本周复盘日是否完成（Day %d）" % w["checkpoint_day"], "□ 是　□ 否"],
            ["本周最熟的 3 个词", ""],
            ["本周仍需加练的 3 个词", ""],
            ["随机抽 5 词听写：写对数量（/5）", ""],
            ["孩子本周感受（1=很吃力，5=轻松）", ""],
            ["下周要调整的一件事", ""],
        ])
        md.append("")
    md += [
        "## 七、300 词分周词表（含中文释义）",
        "",
        "> 词表与离线应用同源；释义、例句、译文、义项、短语与用法均为项目 AI 辅助原创并经规则校验，仍待真人教师复核。",
        "",
    ]
    for wk in range(1, 7):
        w = plan["weeks_info"][wk - 1]
        md += [f"### 第 {wk} 周 · {w['theme']}（{len(week_words[wk])} 词）", ""]
        rows = []
        for word in week_words[wk]:
            c = card_by_w[word]
            rows.append([word, c["pos_zh"], c["zh"], c["band"], "齐全" if c.get("supplement_layers") else "原有"])
        md += md_table(["单词", "词性", "中文释义", "学段带", "双层深度来源"], rows)
        md.append("")

    md_text = "\n".join(md) + "\n"
    md_path = docs / "SIX_WEEK_CAMP_v1.79.md"
    md_path.write_text(md_text, encoding="utf-8", newline="\n")

    # ---------- 单文件可打印 HTML ----------
    def html_table(headers: list[str], rows: list[list[str]], cls: str = "") -> str:
        th = "".join(f"<th>{esc(h)}</th>" for h in headers)
        trs = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
        return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

    overview_rows = [[f"第 {w['week']} 周", f"Day {w['start_day']}–{w['end_day']}", w["theme"], str(w["new_words"]), f"Day {w['checkpoint_day']}", "；".join(w["can_do"])] for w in plan["weeks_info"]]
    day_html_rows = [[f"Day {r['day']:02d}", f"W{r['week']}", "周复盘" if r["is_checkpoint"] else "学习日", str(r["new_count"]), str(r["review_count"]), "、".join(r["new"]) if r["new"] else "—（周复盘，不加新词）"] for r in plan["schedule"]]
    parent_sign = [[f"第 {i} 周", "", "", "", ""] for i in range(1, 7)]
    week_review_html = []
    for wk in range(1, 7):
        w = plan["weeks_info"][wk - 1]
        rows = [
            ["本周完成学习日（/6）", ""], ["本周复盘日是否完成（Day %d）" % w["checkpoint_day"], "□ 是　□ 否"],
            ["本周最熟的 3 个词", ""], ["本周仍需加练的 3 个词", ""],
            ["随机抽 5 词听写：写对数量（/5）", ""], ["孩子本周感受（1=很吃力，5=轻松）", ""], ["下周要调整的一件事", ""],
        ]
        week_review_html.append(f'<div class="sheet"><h1>第 {wk} 周复盘表 · {esc(w["theme"])}</h1><p class="hint">Day {w["start_day"]}–{w["end_day"]} · 本周 can-do：{esc("；".join(w["can_do"]))}</p>{html_table(["项目", "记录"], rows, "form")}</div>')
    word_tables_html = []
    for wk in range(1, 7):
        w = plan["weeks_info"][wk - 1]
        rows = [[word, card_by_w[word]["pos_zh"], card_by_w[word]["zh"], card_by_w[word]["band"], "齐全" if card_by_w[word].get("supplement_layers") else "原有"] for word in week_words[wk]]
        word_tables_html.append(f'<section><h2>第 {wk} 周 · {esc(w["theme"])}（{len(week_words[wk])} 词）</h2>{html_table(["单词", "词性", "中文释义", "学段带", "双层深度来源"], rows, "words")}</section>')

    css = """
    @page{size:A4;margin:15mm}
    *{box-sizing:border-box}
    body{font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;color:#1f2f28;line-height:1.65;margin:0;background:#f4f1e9}
    .page{max-width:900px;margin:0 auto;background:#fff;padding:32px 36px;box-shadow:0 8px 28px rgba(0,0,0,.06)}
    h1{font-size:24px;margin:0 0 10px;color:#17553f}
    h2{font-size:19px;margin:26px 0 10px;padding-top:8px;border-top:2px solid #2e8f6e;color:#17553f;break-after:avoid}
    h3{font-size:16px;margin:16px 0 6px;color:#17553f}
    p{margin:8px 0}
    .meta{background:#eef6f1;border-radius:8px;padding:9px 12px;font-weight:600;margin:10px 0}
    .hint{font-size:13px;color:#59675f;background:#fbf1df;border-radius:8px;padding:8px 11px}
    table{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:12.5px}
    th,td{border:1px solid #cfc8b7;padding:5px 6px;text-align:left;vertical-align:top}
    th{background:#f0ede4;color:#44564d}
    table.form td{height:28px}
    table.words td,table.words th{font-size:12px}
    ol,ul{margin:6px 0 10px 22px;padding:0}
    .sheet{break-before:page}
    section{break-inside:auto}
    @media print{body{background:#fff}.page{box-shadow:none;padding:0;max-width:none}h2{break-after:avoid}tr{break-inside:avoid}.no-print{display:none!important}}
    """
    html_parts = [
        '<div class="page"><p class="hint no-print">提示：用浏览器打开后按 Ctrl/Cmd+P 可打印或另存为 PDF。本文件不联网、无外部资源、无音频。</p>',
        '<h1>词阶 CiJie v1.79 · 小升初英语 6 周衔接营</h1>',
        f'<div class="meta">空白打印工具包 · 300 词 · 6 周 / 42 天（36 个学习日 + 6 个周复盘日） · 内容 AI 辅助原创，待真人复核，不含真实师生数据，不是官方课标</div>',
        '<h2>一、6 周营总览</h2>',
        '<ul>',
        f'<li>词量：{stats["card_count"]} 个核心实词（名词 140 / 动词 90 / 形容词 70），全部具备核心释义、原创例句与中文译文、用法提示、义项与短语双层深度（{stats["depth_both_complete"]}/300）及拼写、中译英输出题。</li>',
        '<li>周期：6 周共 42 天，每第 7 天为周复盘日，不学新词。</li>',
        '<li>每天约 15 分钟：错词加练 → 间隔复习 → 新词词卡 → 检索检测 → 答对后拼写输出（可选中译英）。</li>',
        '<li>配套离线应用：<b>dist/cijie-learning-loop-v1.79.html</b>（无需联网、无需安装、无内嵌音频）。</li>',
        '</ul>',
        html_table(["周次", "日期编号", "主题", "新词数", "周复盘日", "本周 can-do 自检（项目原创，不是官方课标）"], overview_rows),
        '<h2>二、42 天日程表</h2>',
        '<p class="hint">计划按“天”编号而不绑定真实日期：可以今天补昨天，也可以提前看。复盘日只复习本周词。</p>',
        html_table(["天", "周", "类型", "新词数", "复习数", "新词"], day_html_rows),
        '<h2>三、家长一页纸</h2>',
        '<h3>致家长</h3><p>这份 6 周营不是补课班，也不是考试集训。它只做一件事：用 6 周、每天约 15 分钟，把孩子小学阶段最常用的 300 个英语实词从“看着眼熟”推进到“听得懂、认得出、写得出、放进句子里用得上”。</p>',
        '<h3>家长每天可以做的 3 件小事</h3><ol><li>保证 15 分钟，不催速度；太累时完成复习和错词加练即可。</li><li>听孩子大声读一遍词卡例句，再问一句“这句话什么意思？”。</li><li>每第 7 天周复盘日签一次字，看看孩子本周完成天数，选 2–3 个仍拼错的词。</li></ol>',
        '<h3>请避免</h3><ul><li>不要用分数或错题数评价孩子；掌握度只用于安排复习，不是成绩单。</li><li>不要一次学很久或连续补很多天；间隔复习比一次背很多更有效。</li><li>不要期待“6 周一定提多少分”；本项目未做真实学生效度验证，不承诺提分。</li></ul>',
        '<h3>家长周签字表（空白）</h3>',
        html_table(["周次", "本周完成天数（0–7）", "孩子最轻松的一天", "孩子最卡的一个词", "家长签字/日期"], parent_sign, "form"),
        '<h2>四、教师/带教者说明</h2>',
        '<ol><li><b>班前准备：</b>把离线应用 HTML 拷到每台设备本地，用 Chrome/Edge/Safari 打开，无需安装、联网或账号。</li>',
        '<li><b>第一天：</b>完成 12 题启发式定级测（约 3 分钟），确认 G1/G2/G3 起点，开始 Day 1。</li>',
        '<li><b>每天：</b>错词加练 → 间隔复习 → 新词词卡 → 检索检测 → 拼写输出（可选中译英）。</li>',
        '<li><b>周复盘日：</b>完成复习队列后，用周复盘表选 3 个薄弱词口头造句或听写。</li>',
        '<li><b>第 6 周收尾：</b>完成 Day 42 后，可用 v1.79 真人试点工具包的表 B 做匿名后测（需要对照时开营用表 A）。</li>',
        '<li><b>数据边界：</b>只使用匿名编号与空白记录表，不收集姓名、手机号、身份证号、住址、照片或声音。</li></ol>',
        '<p class="hint">重要边界：本营期为可行性学习工具，不是经过效度校准的课程产品；未经真人教师复核的内容仅作试用，不得用于升学、分班或商业效果承诺。</p>',
        '</div>',
    ]
    html_parts += week_review_html
    html_parts += ['<div class="page"><h1>300 词分周词表（含中文释义）</h1><p class="hint">词表与离线应用同源；释义、例句、译文、义项、短语与用法均为项目 AI 辅助原创并经规则校验，仍待真人教师复核。</p>'] + word_tables_html + ['</div>']
    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>词阶 CiJie v1.79 · 6 周衔接营打印工具包</title><style>{css}</style></head>
<body>{"".join(html_parts)}</body></html>"""
    html_path = dist / "cijie-v1.79-six-week-camp.html"
    html_path.write_text(html_doc, encoding="utf-8", newline="\n")

    meta = {
        "version": pack["version"],
        "kind": "six_week_camp_printable_kit",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "weeks": plan["weeks"],
        "days": plan["days"],
        "study_days": sum(1 for r in plan["schedule"] if not r["is_checkpoint"]),
        "checkpoint_days": plan["checkpoint_days"],
        "weekly_new_words": [w["new_words"] for w in plan["weeks_info"]],
        "week_themes": [w["theme"] for w in plan["weeks_info"]],
        "week_word_counts": {f"W{k}": len(v) for k, v in week_words.items()},
        "markdown": "docs/SIX_WEEK_CAMP_v1.79.md",
        "markdown_bytes": md_path.stat().st_size,
        "html": "dist/cijie-v1.79-six-week-camp.html",
        "html_bytes": html_path.stat().st_size,
        "html_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest(),
        "note": "空白打印工具包；不含真实师生数据；不是官方课标，不承诺提分。",
    }
    (reports / "camp_kit_v179.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"md_bytes": meta["markdown_bytes"], "html_bytes": meta["html_bytes"],
                      "weeks": meta["weeks"], "days": meta["days"], "study_days": meta["study_days"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())