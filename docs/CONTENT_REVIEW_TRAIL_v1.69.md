# 词阶 CiJie 内容审校留痕说明（v1.69）

更新时间：2026-12-26  
台账：`reports/v1.18/content_review_ledger_v169.tsv`（21,784 行）  
汇总：`reports/v1.18/content_review_summary_v169.json`  
性质：**AI 模拟教师按确定性规则逐条留痕（synthetic=true / human_review=false），不是真人教师审校**。

## 1. 覆盖范围

| 层 | 条目数 | 说明 |
|---|---:|---|
| core | 15,753 | 核心词条例句/译文/模板开头/重复/标点/比例 |
| usage | 2,645 | 用法提示、L1 负迁移、例句/译文、重复与标点 |
| senses_phrases | 3,295 | 义项 1,452 + 短语 1,843 |
| passage | 91 | 分级短文词元识别、长度、问题数量、译文 |
| **合计** | **21,784** | 全部 `verdict=pass_rubric` |

## 2. 审校者与规则

- `reviewer_id=ai_sim_teacher_v169`，`reviewer_type=ai_simulated_teacher`。
- 规则检查项包括：英文/中文非空、中文译文重复、英文例句重复、模板化开头、标点/空格、中文/英文长度比极端、层级结构完整性、短文词元是否可在自有词库还原等。
- 每条留痕含条目 ID、层级、单词、判定、原因、`synthetic=true`、`human_review=false`、审校日期。

## 3. 500 条扩展 AI 模拟双评

`reports/v1.18/ai_human_sim_review_v169.json` 为 500 条分层样本的 AI 模拟评分（两位 AI 评分者，非真人）：

- 样本构成：core 147 / usage 140 / sense 61 / phrase 61 / passage 91。
- 总均分 **4.983**；pass≥4 = 1.0；below4 = 0。
- 分类型均分：core 4.9881 / usage 4.9946 / sense 4.9877 / phrase 5.0 / passage 4.9423。
- 精确一致率 0.9885，PABAK 1.0。
- 用途：工程自检与规则校准；**不能**写成“真人教师双评已完成”或“教师认证”。

## 4. 真人复核（尚未发生）

- 空白盲评表：`reports/v1.18/human_review_worksheet_v169.tsv`（500 行，评分列全空）。
- 流程说明：`docs/HUMAN_REVIEW_KIT_v1.69.md`。
- 汇总脚本：`scripts/analyze_human_review_v169.py rater_a.tsv rater_b.tsv`，输出 `reports/v1.18/human_review_summary_v169.json`。
- 当前**尚无任何真人填写数据**；不得把模拟评分填入真人表或对外宣称真人审校。

## 5. 复核优先队列

- `reports/v1.18/content_remediation_queue_v169.tsv`：标记 1,181 行，导出前 300 条（high 5 / medium 447 / low 729）。
- 主要问题：模板化开头、译文长度比例极端、标点与空格等低风险项。
- 后续：优先处理 high/medium；修改后重新跑质量审计与规则台账，并保留修订记录。

## 6. 诚实边界

- 规则台账 `pass_rubric` 表示通过当前确定性规则，不等于文学质量、教学适切性或外部专家认可。
- AI 模拟审校均分仅作为工程参考；真实课堂效果未验证。
- 所有对外材料必须同时说明 `synthetic=true / human_review=false` 与“尚无真人填写”。