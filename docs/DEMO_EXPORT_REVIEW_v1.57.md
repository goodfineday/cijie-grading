# 多端学习导出与复习闭环演示（v1.57）

本报告由 `python scripts/demo_export_review_v157.py` 生成，使用 **15 词**样例与 20 条匿名模拟作答记录；所有内容为项目自有词库导出或合成演示，**没有真实学生数据**。

## 一、多端导出演示（15 词）

- 来源：自定义词表（15 词，未匹配 0 个）；生成日期：2026-12-25。
- 生成格式：json, csv, anki, quizlet, xlsx, html, miniprogram；共计 9 个文件；ZIP 大小 21093 字节。
- 导出内容覆盖：Anki 可导入 TSV、Quizlet 两列 TSV、XLSX 工作簿、A4 打印 HTML、JSON、CSV 与小程序离线包。

| 文件 | 字节数 | SHA-256（前 16 位） |
|---|---:|---|
| `anki_import.tsv` | 3299 | `c311885abaa50991` |
| `cijie_words.xlsx` | 6184 | `5d5ef13dd76c87e1` |
| `miniprogram/manifest.json` | 614 | `e6dc523e5c7e2337` |
| `miniprogram/plan.json` | 1385 | `b72b87d436672bce` |
| `miniprogram/words.jsonl` | 4651 | `d593dc192c0f33b8` |
| `printable.html` | 7215 | `a108b6567a4f3bbb` |
| `quizlet_import.tsv` | 1049 | `ead4c6745b35d869` |
| `words.csv` | 3015 | `2e20e241c184cfe0` |
| `words.json` | 30391 | `90712b47ca31cdac` |

## 二、间隔复习与错词诊断演示

- 匿名学习者：`demo_student_01`；作答记录 20 条；状态词卡 7 张。
- 错因计数：{"meaning": 2, "spelling": 2, "pronunciation": 1}；诊断汇总：{"n_cards": 7, "mastered": 0, "solid": 0, "learning": 7, "unmastered": 0, "weak_count": 4, "top_error_type": "meaning", "top_error_type_zh": "词义理解"}。
- 薄弱词：protect, healthy, improve, environment。

计划日期 `2026-12-22`：总计 **12**（到期复习 3 / 薄弱词 1 / 新词 8）。

| 模块 | 单词 |
|---|---|
| 到期复习 | protect, healthy, improve |
| 薄弱词 | environment |
| 今日新词 | being, near, the, and, was, his, you, for |

复习规则为项目原创透明阶段表（1/3/7/14/30/60 天）：第一次答对从未掌握进入初识，之后逐级前进；答错降两级并次日重来。完整计划见演示运行目录 `dist/demo_v157_export/review_plan.md`。

## 三、复现命令

```bash
PYTHONPATH=src python scripts/demo_export_review_v157.py
# 或直接使用 CLI：
cijie export --words "apple, water, family" --out exports/demo
cijie review init --learner-id demo_student_01 --preset junior_core --state var/demo.json
cijie review update --state var/demo.json --input responses.csv
cijie review plan --state var/demo.json --out var/plan.md --json-out var/plan.json
```

## 四、边界声明

- 11 档学段预设是项目原创可配置预设，**不是官方课标**、教材或考试范围。
- 释义/例句/用法与导出内容为 AI 辅助原创内容，标注 `synthetic=true / human_review=false`；错因仅用于安排复习，不替代教师判断。
- Anki/Quizlet/XLSX 文件是可导入的本地导出文件，不包含第三方模板、媒体或受版权保护内容。
- 当前仍没有真实学生数据；真实效度、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成，不宣称绝对零法律风险。
