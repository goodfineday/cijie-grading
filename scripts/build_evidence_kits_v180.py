"""构建 v1.80 试点伦理与教师抽检工具包（文档 + 空白数据模板 + AI 预审示例）。

产物：
- docs/PILOT_PROTOCOL_v1.80.md（6 周试点方案、伦理与数据最小化、成功/停止标准）
- docs/TEACHER_REVIEW_KIT_v1.80.md（教师抽检方案、5 维量表、问题编码、复核流程）
- docs/ETHICS_CONSENT_v1.80.md（监护人知情同意、学生 assent、DPIA 模板）
- docs/USABILITY_SURVEY_v1.80.md（6 题可用性问卷；空白答卷保持 awaiting_human_data）
- docs/AI_SIMULATED_REVIEW_v1.80.md + reports/v1.18/ai_simulated_teacher_review_v180.json
- reports/v1.18/pilot_data_template_v180.csv（空白匿名记录模板）
- reports/v1.18/teacher_review_sheet_v180.csv（60 词分层抽检空白评分表）
- reports/v1.18/usability_survey_v180.json（空答卷汇总，status=awaiting_human_data）
- reports/v1.18/evidence_kits_v180.json（构建摘要）

所有 AI 预审结果均标记 synthetic=true / human_review=false，不冒充真人教师或真实学生数据。
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v180 import (  # noqa: E402
    APP_STATE_SCHEMA,
    USABILITY_ITEMS,
    USABILITY_SCALE,
    USABILITY_SURVEY_SCHEMA,
    build_launch_pack_v180,
    diagnose_spelling,
    summarize_usability,
)

RUBRIC = [
    ("meaning_accuracy", "释义准确性：中文释义是否准确、适龄、无歧义"),
    ("example_naturalness", "例句自然度：英文是否地道、完整、像真实语境"),
    ("translation_naturalness", "译文自然度：中文是否通顺、忠实、无翻译腔"),
    ("age_appropriateness", "适龄性：是否适合小学高年级—初中衔接学生"),
    ("level_fit", "难度适切：是否与该词 G 段和例句长度匹配"),
]


def sample_cards(cards: list[dict], n: int = 60) -> list[dict]:
    step = max(1, len(cards) // n)
    picked = cards[::step][:n]
    return picked


def main() -> int:
    pack = build_launch_pack_v180()
    cards = pack["cards"]
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    reports.mkdir(parents=True, exist_ok=True)
    docs.mkdir(parents=True, exist_ok=True)

    # ---------- 1. 教师抽检空白评分表（60 词分层样本） ----------
    sample = sample_cards(cards, 60)
    review_fields = ["review_id", "word", "band", "pos", "core_zh", "core_ex", "core_ex_zh", "example_word_count",
                     "sense_n", "phrase_n", "usage_n"] + [k for k, _ in RUBRIC] + [
        "has_issue", "issue_codes", "severity_1_3", "comment", "reviewer_type", "human_review"]
    review_sheet = reports / "teacher_review_sheet_v180.csv"
    with review_sheet.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=review_fields, delimiter=",", lineterminator="\n")
        w.writeheader()
        for i, c in enumerate(sample, 1):
            w.writerow({
                "review_id": f"R{i:03d}", "word": c["w"], "band": c["band"], "pos": c["pos"],
                "core_zh": c["zh"], "core_ex": c["ex"], "core_ex_zh": c["ex_zh"],
                "example_word_count": len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", c["ex"])),
                "sense_n": len(c["senses"]), "phrase_n": len(c["phrases"]), "usage_n": len(c["usage"]),
                "reviewer_type": "human_required", "human_review": "false",
            })

    # ---------- 2. 匿名试点记录空白模板 ----------
    pilot_fields = ["anonymous_id", "grade_band", "day_index", "date", "word", "item_type",
                    "correct_0_1", "error_type", "translation_precheck", "duration_sec", "notes_no_pii"]
    pilot_sheet = reports / "pilot_data_template_v180.csv"
    with pilot_sheet.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=pilot_fields, delimiter=",", lineterminator="\n")
        w.writeheader()
        # 两行“格式示例”只写列名不写个人数据；保持空表，避免被误当真实数据
    pilot_example = {
        "schema": "cijie-pilot-record-template-1.0",
        "synthetic": True,
        "real_human_data": False,
        "note": "字段说明；不是真实记录。真实试点按此结构本地匿名采集，upload=false。",
        "columns": {
            "anonymous_id": "班级内匿名编号（如 C1-S07），不得包含姓名、学号、手机号、身份证号",
            "grade_band": "实际年级（G1–G7）",
            "day_index": "第几天（1–42）",
            "date": "YYYY-MM-DD",
            "word": "当日学习的英文词",
            "item_type": "recognition / spell / translate",
            "correct_0_1": "0 或 1；translate 以学生对照参考自评为准",
            "error_type": "仅拼写：missing_letter / extra_letter / transposition / vowel_confusion / letter_substitution / multiple_errors；其余留空",
            "translation_precheck": "仅中译英：exact / likely_ok / too_short / missing_target / partial / empty",
            "duration_sec": "该题作答秒数（整数，可空）",
            "notes_no_pii": "仅写教学观察，不写任何可识别个人的信息",
        },
    }
    (reports / "pilot_data_template_v180.json").write_text(
        json.dumps(pilot_example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # ---------- 3. 可用性问卷（空答卷保持 awaiting_human_data） ----------
    usability = summarize_usability([])
    usability["version"] = cijie.__version__
    usability["schema"] = USABILITY_SURVEY_SCHEMA
    (reports / "usability_survey_v180.json").write_text(
        json.dumps(usability, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    survey_lines = [
        "# v1.80 学生可用性问卷（6 题，5 级量表）",
        "",
        "> 用途：只测量使用体验（可打开、能坚持、反馈有用、愿意继续），**不是学习效果或提分证据**。",
        "> 当前状态：`awaiting_human_data`（未收到真实答卷，不产生任何均值；AI 模拟答卷不得填入此处冒充真实数据）。",
        "",
        f"- 问卷 schema：`{USABILITY_SURVEY_SCHEMA}`",
        "- 适用对象：完成 6 周衔接营至少 20 个学习日的小学高年级—初中衔接学生（建议匿名）。",
        "- 施测方式：纸笔或离线表单，不收集姓名；由组织教师汇总每题 1–5 分人数后填入 `reports/v1.18/usability_survey_v180.json`。",
        "",
        "## 量表",
        "",
        "| 分值 | 含义 |",
        "|---|---|",
    ]
    for k, v in USABILITY_SCALE.items():
        survey_lines.append(f"| {k} | {v} |")
    survey_lines += ["", "## 题目", "", "| 题号 | 题目 |", "|---|---|"]
    for it in USABILITY_ITEMS:
        survey_lines.append(f"| {it['id']} | {it['text']} |")
    survey_lines += [
        "", "## 结果解释规则（汇总函数 `summarize_usability`）", "",
        "- 空答卷：`status=awaiting_human_data`，`overall_mean=null`，不允许展示均值。",
        "- 至少 1 份有效答卷：按题计算均值与 n；总分均值仅作体验描述，不换算成绩、不宣称提分。",
        "- 建议报告：6 题均值 + 最低两题作为改进项；同时记录缺答与退出原因。",
        "",
        "## 证据边界",
        "- 可用性问卷是主观体验，不是因果学习效果研究；不能替代前后测、对照或教师课堂观察。",
        "- 项目不收集、不上传任何真实学生数据；如学校自行组织，由学校按未成年人个人信息保护要求履行告知同意。",
        "",
    ]
    (docs / "USABILITY_SURVEY_v1.80.md").write_text("\n".join(survey_lines), encoding="utf-8", newline="\n")

    # ---------- 4. AI 规则预审（synthetic，不冒充真人） ----------
    by_ex: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for c in cards:
        by_ex[c["ex"].strip().lower()].append((c["w"], "core"))
        for s in c["senses"]:
            by_ex[s["ex"].strip().lower()].append((c["w"], "sense"))
        for ph in c["phrases"]:
            by_ex[ph["ex"].strip().lower()].append((c["w"], "phrase"))
        for u in c["usage"]:
            by_ex[u["ex"].strip().lower()].append((c["w"], "usage"))
    duplicated_zh = set()
    seen_zh: dict[str, set] = defaultdict(set)
    for c in cards:
        for ex, zh in [(c["ex"], c["ex_zh"])] + [(s["ex"], s["ex_zh"]) for s in c["senses"]] + [(p["ex"], p["ex_zh"]) for p in c["phrases"]] + [(u["ex"], u["ex_zh"]) for u in c["usage"]]:
            seen_zh[zh].add(c["w"])
    for zh, ws in seen_zh.items():
        if len(ws) > 1:
            duplicated_zh.add(zh)

    sim_rows = []
    flagged = []
    for c in sample:
        w = c["w"]
        ex_words = len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", c["ex"]))
        shared_phrase = any(len({x[0] for x in by_ex[e["ex"].strip().lower()]}) > 1 for e in c["phrases"])
        dup_zh = any(zh in duplicated_zh for zh in [c["ex_zh"]] + [p["ex_zh"] for p in c["phrases"]])
        long_flag = ex_words > 16
        scores = {
            "meaning_accuracy": 5 if c["zh"] and 1 <= len(c["zh"]) <= 24 else 4,
            "example_naturalness": 4 if (shared_phrase or long_flag) else 5,
            "translation_naturalness": 4 if dup_zh else 5,
            "age_appropriateness": 5,
            "level_fit": 4 if long_flag else 5,
        }
        codes = []
        if shared_phrase:
            codes.append("SHARED_PHRASE_CONTEXT")
        if dup_zh:
            codes.append("SHARED_ZH_TRANSLATION")
        if long_flag:
            codes.append("LONG_EXAMPLE")
        if codes:
            flagged.append({"word": w, "codes": codes, "core_ex": c["ex"]})
        sim_rows.append({"word": w, "band": c["band"], "scores": scores, "codes": codes,
                         "ai_simulated": True, "human_review": False})
    dim_means = {k: round(sum(r["scores"][k] for r in sim_rows) / max(1, len(sim_rows)), 2) for k, _ in RUBRIC}
    ai_report = {
        "version": cijie.__version__,
        "kind": "ai_simulated_teacher_review_v180",
        "synthetic": True,
        "human_review": False,
        "real_teacher_data": False,
        "sample_size": len(sim_rows),
        "rubric": [{"id": k, "text": t} for k, t in RUBRIC],
        "dimension_means": dim_means,
        "flagged_count": len(flagged),
        "flagged": flagged,
        "rows": sim_rows,
        "note": "规则驱动的 AI 预审（synthetic=true），用于教师抽检前排序与自检，不是真人教师评分，也不代表语言质量已被真人认可。",
    }
    (reports / "ai_simulated_teacher_review_v180.json").write_text(
        json.dumps(ai_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    ai_md = [
        "# v1.80 AI 规则预审示例（synthetic=true / human_review=false）",
        "",
        f"- 样本：60 词分层抽检（从 300 词中等距抽取）；全部标记 `synthetic=true`、`real_teacher_data=false`。",
        "- 用途：在**真人教师抽检前**做规则预审与风险排序；**不是真人教师评分**，也**不能**替代真人评分，也不能写入任何“真人验证通过”字段。",
        f"- 预审均分（1–5）：" + "；".join(f"{k} {v}" for k, v in dim_means.items()),
        f"- 预审标记优先复核：**{len(flagged)}** 词（主要涉及共享短语语境、跨词相同中文译文或偏长例句）。",
        "",
        "## 优先复核清单（前 20 词）",
        "",
        "| 单词 | G 段 | 标记 | 核心例句 |",
        "|---|---|---|---|",
    ]
    for f in flagged[:20]:
        ai_md.append(f"| {f['word']} | {next(r['band'] for r in sim_rows if r['word'] == f['word'])} | {', '.join(f['codes'])} | {f['core_ex']} |")
    ai_md += [
        "",
        "## 证据边界",
        "- 以上为规则模拟，不是真人建议；真实试点前请由 1–2 名英语教师使用 `reports/v1.18/teacher_review_sheet_v180.csv` 独立评分。",
        "- 汇总 AI 与真人评分时，必须分开列示；只有真人评分可写入 `human_review=true` 相关字段。",
        "",
    ]
    (docs / "AI_SIMULATED_REVIEW_v1.80.md").write_text("\n".join(ai_md), encoding="utf-8", newline="\n")

    # ---------- 5. 教师抽检工具包文档 ----------
    teacher_md = [
        "# v1.80 教师抽检工具包（真人与 AI 预审严格分开）",
        "",
        "## 1. 目的",
        "",
        "用尽可能少的时间（约 60–90 分钟）完成 300 词学习样板的真人语言质量抽检，输出可审计、可定位、可返修的记录。",
        "",
        "## 2. 抽样方案",
        "",
        "- 从 300 词中按 G 段与词性分层，抽 **60 词（20%）**；空白评分表已生成：`reports/v1.18/teacher_review_sheet_v180.csv`。",
        "- 每个抽中词必须检查：核心词卡（释义 + 例句 + 译文）＋ 全部义项/短语/用法层；发现错误时把 `has_issue` 置 1 并记录 `issue_codes`。",
        "- 另外优先复核 `docs/AI_SIMULATED_REVIEW_v1.80.md` 列出的共享译文/共享短语/偏长例句词（AI 预审只排序，不代替评分）。",
        "- 每个词建议由 1 名教师评分；如条件允许，20% 的子样本由第二名教师独立评分以估计一致性（Cohen's kappa 可写入报告附录）。",
        "",
        "## 3. 五维量表（1–5 分）",
        "",
        "| 维度 id | 维度说明 | 1 分 | 3 分 | 5 分 |",
        "|---|---|---|---|---|",
        "| meaning_accuracy | 释义准确性 | 释义错误或歧义 | 基本正确但有生硬处 | 准确、适龄、无歧义 |",
        "| example_naturalness | 例句自然度 | 明显不自然/语法错 | 可理解但不地道 | 地道、完整、像真实语境 |",
        "| translation_naturalness | 译文自然度 | 误译/明显翻译腔 | 基本通顺但生硬 | 通顺、忠实、自然 |",
        "| age_appropriateness | 适龄性 | 不适合本学段 | 基本适合 | 很适合小学高年级—初中衔接 |",
        "| level_fit | 难度适切 | 与该词 G 段明显不符 | 大致匹配 | 与该词 G 段和例句长度高度匹配 |",
        "",
        "## 4. 问题编码（填入 issue_codes，多个用分号）",
        "",
        "- `MEANING_WRONG` 释义错误 / `MEANING_AMBIGUOUS` 释义歧义或超纲",
        "- `EXAMPLE_UNNATURAL` 例句不地道 / `EXAMPLE_GRAMMAR` 例句语法错误 / `EXAMPLE_TOO_LONG` 例句过长",
        "- `ZH_UNNATURAL` 译文生硬 / `ZH_MISTRANSLATED` 译文误译",
        "- `AGE_INAPPROPRIATE` 不适龄 / `LEVEL_MISFIT` 难度与 G 段不符",
        "- `SHARED_PHRASE_CONTEXT` 短语共享语境需确认 / `SHARED_ZH_TRANSLATION` 多词共用同一中文译文",
        "- `OTHER` 其他（在 comment 说明）",
        "",
        "## 5. 严重度与处置",
        "",
        "- `severity_1_3`：1=建议优化；2=应修正（不影响理解但影响质量）；3=必须修正（错误/不适龄/侵权风险）。",
        "- 3 级问题：进入下一版本必修清单；2 级问题：下一版本或内容返修批次；1 级问题：记录并按学期清理。",
        "- 记录表 `reviewer_type` 初值为 `human_required`；真人评完后改为 `human_teacher` 并填 `human_review=true`。**不得把 AI 预审结果改写成真人评分。**",
        "",
        "## 6. 交付物要求",
        "",
        "- 已填写的 `teacher_review_sheet_v180.csv`（或等结构表格）",
        "- 1 页抽检总结：抽检词数、均分、问题类型分布、3 级问题清单、返修建议、教师署名与日期",
        "- 一致性附录（可选）：双评子样本的维度均分与分歧清单",
        "",
        "## 7. 边界",
        "",
        "- 抽检 60 词不等于全量 300 词全部通过；若 3 级问题 ≥ 3 个或任一维度均分 < 3.5，应扩大抽检到全量并暂缓对外试点。",
        "- 真人复核未完成前，所有内容继续保持 `synthetic=true / human_review=false`。",
        "",
    ]
    (docs / "TEACHER_REVIEW_KIT_v1.80.md").write_text("\n".join(teacher_md), encoding="utf-8", newline="\n")

    # ---------- 6. 试点方案 ----------
    protocol_md = [
        "# v1.80 六周衔接营试点方案（Pilot Protocol）",
        "",
        "## 1. 试点定位",
        "",
        "- 干预：词阶 CiJie 300 词 6 周衔接营（36 个学习日 + 6 个周复盘日），离线单文件 HTML，每天约 15 分钟。",
        "- 目标人群：小学高年级（G4–G6）至初中衔接（G7）学生，英语词汇基础在小学毕业水平附近。",
        "- 试点问题：① 学生能否独立打开并坚持每日使用？② 拼写错因与中译英预检是否被学生理解并用于改错？③ 周报/错词本是否帮助复习？",
        "- 证据定位：可行性/可用性试点（feasibility & usability pilot），**不是**随机对照试验，不宣称提分效果或学业成绩提升。",
        "",
        "## 2. 伦理与未成年人保护",
        "",
        "- 项目方不收集、不上传任何真实学生数据；所有学习记录只存在学生本机浏览器 localStorage，可随时导出或清空。",
        "- 如学校组织试点：由学校履行告知与同意程序（见 `docs/ETHICS_CONSENT_v1.80.md`），取得监护人书面同意 + 学生本人 assent，允许随时无理由退出且不影响学业评价。",
        "- 匿名编号规则：`C1-S07` 形式，禁止姓名、学号、手机号、身份证号、照片、语音等可识别信息进入任何表格。",
        "- 数据最小化：只采集试点记录表字段（匿名编号、年级、日期、词、题型、对错、错因、秒数、无个人信息的观察备注）。",
        "- 无惩罚：学习数据不纳入成绩、不公开个人排名；教师只看班级汇总与匿名示例。",
        "",
        "## 3. 试点流程（6 周）",
        "",
        "| 阶段 | 时间 | 内容 | 产出 |",
        "|---|---|---|---|",
        "| 准备 | 第 0 周 | 教师抽检（60 词）完成；设备检查（浏览器打开离线 HTML、本地朗读可选）；发放同意书 | 抽检表、同意书、设备清单 |",
        "| 前测 | 第 1 天 | 3 分钟启发式定位 + 学生自评（不称考试、不与成绩挂钩） | 匿名起点记录 |",
        "| 干预期 | 第 1–42 天 | 每天约 15 分钟：词卡→检索→拼写/中译英→阅读→复习；每周复盘日 | 学习记录表（班级匿名汇总） |",
        "| 后测 | 第 43–45 天 | 可用性问卷（6 题）+ 6 个词的拼写/中译英迁移小任务 + 教师访谈 2–3 人 | 问卷汇总、迁移任务表、访谈纪要 |",
        "| 收尾 | 第 46 天 | 数据分析、证据边界说明、修订清单 | 试点报告（含“未验证”清单） |",
        "",
        "## 4. 成功标准与停止规则",
        "",
        "- 可行性：至少 70% 的参与学生完成 ≥ 20 个学习日（共 36 个学习日）。",
        "- 可用性：6 题均值 ≥ 4.0，且没有任何一题均值 < 3.5（样本不足 5 人只报告人数与分布，不报告均值）。",
        "- 反馈理解：≥ 70% 的学生能说出至少一种自己的拼写错因（如“少写了字母 a”）。",
        "- 停止/返修规则：出现 3 级内容问题 ≥ 3 个、或任一内容维度真人教师均分 < 3.5、或学生反馈离线页无法打开 ≥ 2 人，暂停试点并在下一版本返修后重新评估。",
        "- 禁止推断：试点样本小、无对照组、使用自选内容且无标准化测验，**不得**据此宣称“提分 X 分”“学习效果提升 X%”。",
        "",
        "## 5. 数据管理（DPIA 摘要）",
        "",
        "- 数据类别：匿名学习记录（词、题型、对错、错因、预检结果、耗时）；不含特殊类别个人数据。",
        "- 存储：仅学生本机浏览器；学校如需汇总，由教师人工誊写匿名纸面记录到 CSV，不导出可识别个人。",
        "- 保留期：试点结束后 60 天内由学校将纸面记录归档或销毁；项目仓库只保存去标识化汇总和模板。",
        "- 风险：低风险（无姓名、无上传、无摄像头麦克风）；残余风险为小样本匿名编号在小班中可能被推断，缓解：仅班级汇总、不公开个人数据、教师不将数据带入课堂。",
        "- 详细 DPIA 模板见 `docs/ETHICS_CONSENT_v1.80.md`。",
        "",
        "## 6. 证据边界",
        "",
        "- 截至 v1.80：真实学生数据 = 0；真人教师抽检 = 0；真实可用性答卷 = 0。",
        "- 仓库中的错词本示例、AI 规则预审均为 `synthetic=true / human_review=false`，不得作为真人证据引用。",
        "- 对外发布与宣传应写：项目为原创 AI 辅助学习材料 + 规则校验 + 可复现试点工具包，待真人教师抽检与真实学生试点。",
        "",
    ]
    (docs / "PILOT_PROTOCOL_v1.80.md").write_text("\n".join(protocol_md), encoding="utf-8", newline="\n")

    # ---------- 7. 伦理同意与 DPIA 模板 ----------
    ethics_md = [
        "# v1.80 伦理、知情同意与 DPIA 模板",
        "",
        "> 本文件是可直接打印使用的模板，不构成法律意见；学校应按所在地未成年人个人信息保护规定与校规审核使用。",
        "",
        "## A. 监护人知情同意书（模板）",
        "",
        "尊敬的家长/监护人：",
        "",
        "学校拟邀请您的孩子参加“英语词汇学习衔接体验”项目。该项目使用一套离线学习页面，每天约 15 分钟，持续约 6 周，目标是帮助孩子巩固小学毕业阶段常用词汇并尝试拼写、翻译练习。",
        "",
        "1. **做什么**：孩子在电脑或平板上打开离线学习页面，完成每日词卡、拼写和小练习；不需要注册、不需要联网。",
        "2. **数据**：学习记录只保存在孩子使用的那台设备的浏览器里；项目方不收集、不上传任何信息。学校只使用匿名编号（如 C1-S07）做班级汇总，不写姓名、学号、手机号、照片或声音。",
        "3. **自愿**：参加完全自愿；孩子可随时退出，也可以跳过任何题目；退出不影响语文、数学、英语等任何学业评价。",
        "4. **风险**：预计风险很低；如孩子在使用中出现不适，可立即停止并告知老师。",
        "5. **用途**：只用于了解页面是否易用、内容是否适龄，以便改进；不用于考试、排名或分班。",
        "",
        "请勾选：",
        "- [ ] 我已阅读以上说明，同意我的孩子参加本次体验项目，并同意学校以匿名汇总方式记录学习情况。",
        "- [ ] 我不同意孩子参加。",
        "",
        "监护人签名：______________　日期：____年__月__日",
        "",
        "## B. 学生本人同意（assent，适合孩子阅读）",
        "",
        "老师邀请你试用一个每天 15 分钟的英语小练习页。",
        "",
        "- 你可以在电脑或平板上做词卡、拼写和小翻译，不需要登录，也不需要上网。",
        "- 只有你用的这台电脑会记住你做到哪里；老师不会看到你的名字，只看不写名字的总数。",
        "- 如果不想参加，或者某一天不想做，可以告诉老师，完全没关系，不会影响你的成绩。",
        "- 如果做题时觉得不舒服，可以马上停下来告诉老师。",
        "",
        "我愿意试一试：□ 愿意　□ 不愿意　　签名/昵称：________　日期：____年__月__日",
        "",
        "## C. 教师/研究记录者承诺",
        "",
        "- 我仅使用匿名编号记录数据；不把姓名、学号、照片、语音或可识别个人的信息写入任何 CSV、报告或聊天记录。",
        "- 我明确区分 AI 预审（synthetic=true）与真人教师评分（human_review=true），不混填、不把 AI 结果写成真人结果。",
        "- 我不把试点数据用于成绩、排名或分班，也不对外宣称提分效果。",
        "",
        "教师签名：______________　日期：____年__月__日",
        "",
        "## D. 数据保护影响评估（DPIA）模板",
        "",
        "| 项目 | 填写说明 |",
        "|---|---|",
        "| 处理活动名称 | 词阶 CiJie 6 周衔接营可行性试点 |",
        "| 控制者/组织者 | 学校名称/项目维护者（按实际填写） |",
        "| 数据主体 | 参与学生（未成年人）；仅匿名学习记录 |",
        "| 数据类型 | 匿名编号、年级、日期、词、题型、对错、拼写错因、预检结果、耗时、无个人信息备注 |",
        "| 不收集的数据 | 姓名、学号、手机号、身份证号、照片、音频、位置、设备标识 |",
        "| 处理目的 | 评估可行性与可用性，改进内容与学习体验 |",
        "| 法律/合规依据 | 监护人同意 + 学生 assent；学校校规与未成年人个人信息保护要求 |",
        "| 存储位置与期限 | 仅学生设备本地；学校匿名纸面汇总存档，试点结束后 60 天内归档或销毁 |",
        "| 共享与上传 | 不上传云端、不共享第三方、不用于广告或训练商业模型 |",
        "| 安全措施 | 离线单文件；匿名编号；班级汇总最小化；导出文件不带身份信息 |",
        "| 风险评估 | 低风险；小班匿名编号可能被推断 → 缓解：仅汇总报告、不公开个人级数据 |",
        "| 主体权利 | 随时退出、清空本机记录、要求删除纸面记录 |",
        "| 事件响应 | 若发现记录含可识别信息：立即删除该行并记录事件、通知负责人、复核流程 |",
        "| 结论与复审日期 | 待填写：□ 可开展　□ 需补充措施后开展；复审日期：____年__月__日 |",
        "",
        "## E. 数据事件处理简明流程",
        "",
        "1. 发现：任何教师或学生发现表格/导出文件含可识别信息。",
        "2. 止损：立即停止该文件流转，删除或打码相关行；不截图传播。",
        "3. 报告：当天告知试点负责人与学校数据保护联系人。",
        "4. 记录：在试点日志写明时间、内容、原因、影响人数与补救措施。",
        "5. 复盘：修订流程并在下一试点前复查。",
        "",
    ]
    (docs / "ETHICS_CONSENT_v1.80.md").write_text("\n".join(ethics_md), encoding="utf-8", newline="\n")

    summary = {
        "version": cijie.__version__,
        "kind": "pilot_evidence_kits_v180",
        "synthetic": True,
        "human_review": False,
        "real_student_data": 0,
        "real_teacher_reviews": 0,
        "usability_status": usability["status"],
        "teacher_review_sample_size": len(sample),
        "teacher_review_sheet": "reports/v1.18/teacher_review_sheet_v180.csv",
        "pilot_template": "reports/v1.18/pilot_data_template_v180.csv",
        "ai_simulated_review": {"sample_size": len(sim_rows), "dimension_means": dim_means, "flagged_count": len(flagged)},
        "files": {
            "PILOT_PROTOCOL": "docs/PILOT_PROTOCOL_v1.80.md",
            "TEACHER_REVIEW_KIT": "docs/TEACHER_REVIEW_KIT_v1.80.md",
            "ETHICS_CONSENT": "docs/ETHICS_CONSENT_v1.80.md",
            "USABILITY_SURVEY": "docs/USABILITY_SURVEY_v1.80.md",
            "AI_SIMULATED_REVIEW": "docs/AI_SIMULATED_REVIEW_v1.80.md",
        },
        "sha256": {},
        "note": "工具包只提供模板、规则预审与空白记录；真实数据仍未采集，AI 预审不冒充真人教师。",
    }
    for rel in ["docs/PILOT_PROTOCOL_v1.80.md", "docs/TEACHER_REVIEW_KIT_v1.80.md", "docs/ETHICS_CONSENT_v1.80.md",
                "docs/USABILITY_SURVEY_v1.80.md", "docs/AI_SIMULATED_REVIEW_v1.80.md", "reports/v1.18/usability_survey_v180.json"]:
        summary["sha256"][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    (reports / "evidence_kits_v180.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"sample": len(sample), "flagged": len(flagged), "dim_means": dim_means,
                      "usability": usability["status"], "docs": len(summary["files"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())