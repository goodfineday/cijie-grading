# 词阶 CiJie 内容审校留痕（v1.68）

> **性质声明**：v1.68 的留痕全部由 AI 模拟教师按确定性规则生成，`synthetic=true / human_review=false`，不是真人教师审校，不得对外表述为“已人工审校”或“真人双评”。

## 1. 逐条留痕

- 文件：`reports/v1.18/content_review_ledger_v168.tsv`
- 汇总：`reports/v1.18/content_review_summary_v168.json`
- 生成脚本：`scripts/review_trail_v168.py`
- 审校日期：2026-12-26
- 审校者：`ai_sim_teacher_v168`（`reviewer_type=ai_simulated_teacher`）

| 层级 | 条目数 | pass_rubric | needs_edit |
|---|---:|---:|---:|
| core | 15,753 | 15,753 | 0 |
| usage | 2,581 | 2,581 | 0 |
| senses_phrases | 3,295 | 3,295 | 0 |
| passage | 91 | 91 | 0 |
| 合计 | **21,720** | **21,720** | **0** |

## 2. 分层扩展规则审校（500 条）

- 报告：`reports/v1.18/ai_human_sim_review_v168.json`；样本与模拟评分：`sources/v1.68/review_sample.json`、`review_rater_a.json`、`review_rater_b.json`。
- 抽样：core 147（21×7）/ usage 140（20×7）/ sense 61 / phrase 61 / passage 91 = 500。
- 维度：accuracy / naturalness / age_fit / translation（1–5）。
- 总体均分 4.9825，pass≥4 100%，below4 0，all-5 94%；适龄性非满分 24 个评分单元、译文非满分 6 个；双评精确一致率 98.8%。
- 用途：回归与风险定位；规则代理无法判断真正的教学幽默、文化适切性与细微语义偏差。

## 3. 真人复核工具

- 空白工作表：`reports/v1.18/human_review_worksheet_v168.tsv`（500 行，不预填任何分数，避免 AI 评分锚定）。
- 使用说明：`docs/HUMAN_REVIEW_KIT_v1.68.md`。
- 汇总脚本：`scripts/analyze_human_review_v168.py`（仅接受真人填写的完整工作表；空白/不完整会被拒绝）。
- 当前状态：**尚未有真人填写**。