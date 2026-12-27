# v1.80 教师抽检工具包（真人与 AI 预审严格分开）

## 1. 目的

用尽可能少的时间（约 60–90 分钟）完成 300 词学习样板的真人语言质量抽检，输出可审计、可定位、可返修的记录。

## 2. 抽样方案

- 从 300 词中按 G 段与词性分层，抽 **60 词（20%）**；空白评分表已生成：`reports/v1.18/teacher_review_sheet_v180.csv`。
- 每个抽中词必须检查：核心词卡（释义 + 例句 + 译文）＋ 全部义项/短语/用法层；发现错误时把 `has_issue` 置 1 并记录 `issue_codes`。
- 另外优先复核 `docs/AI_SIMULATED_REVIEW_v1.80.md` 列出的共享译文/共享短语/偏长例句词（AI 预审只排序，不代替评分）。
- 每个词建议由 1 名教师评分；如条件允许，20% 的子样本由第二名教师独立评分以估计一致性（Cohen's kappa 可写入报告附录）。

## 3. 五维量表（1–5 分）

| 维度 id | 维度说明 | 1 分 | 3 分 | 5 分 |
|---|---|---|---|---|
| meaning_accuracy | 释义准确性 | 释义错误或歧义 | 基本正确但有生硬处 | 准确、适龄、无歧义 |
| example_naturalness | 例句自然度 | 明显不自然/语法错 | 可理解但不地道 | 地道、完整、像真实语境 |
| translation_naturalness | 译文自然度 | 误译/明显翻译腔 | 基本通顺但生硬 | 通顺、忠实、自然 |
| age_appropriateness | 适龄性 | 不适合本学段 | 基本适合 | 很适合小学高年级—初中衔接 |
| level_fit | 难度适切 | 与该词 G 段明显不符 | 大致匹配 | 与该词 G 段和例句长度高度匹配 |

## 4. 问题编码（填入 issue_codes，多个用分号）

- `MEANING_WRONG` 释义错误 / `MEANING_AMBIGUOUS` 释义歧义或超纲
- `EXAMPLE_UNNATURAL` 例句不地道 / `EXAMPLE_GRAMMAR` 例句语法错误 / `EXAMPLE_TOO_LONG` 例句过长
- `ZH_UNNATURAL` 译文生硬 / `ZH_MISTRANSLATED` 译文误译
- `AGE_INAPPROPRIATE` 不适龄 / `LEVEL_MISFIT` 难度与 G 段不符
- `SHARED_PHRASE_CONTEXT` 短语共享语境需确认 / `SHARED_ZH_TRANSLATION` 多词共用同一中文译文
- `OTHER` 其他（在 comment 说明）

## 5. 严重度与处置

- `severity_1_3`：1=建议优化；2=应修正（不影响理解但影响质量）；3=必须修正（错误/不适龄/侵权风险）。
- 3 级问题：进入下一版本必修清单；2 级问题：下一版本或内容返修批次；1 级问题：记录并按学期清理。
- 记录表 `reviewer_type` 初值为 `human_required`；真人评完后改为 `human_teacher` 并填 `human_review=true`。**不得把 AI 预审结果改写成真人评分。**

## 6. 交付物要求

- 已填写的 `teacher_review_sheet_v180.csv`（或等结构表格）
- 1 页抽检总结：抽检词数、均分、问题类型分布、3 级问题清单、返修建议、教师署名与日期
- 一致性附录（可选）：双评子样本的维度均分与分歧清单

## 7. 边界

- 抽检 60 词不等于全量 300 词全部通过；若 3 级问题 ≥ 3 个或任一维度均分 < 3.5，应扩大抽检到全量并暂缓对外试点。
- 真人复核未完成前，所有内容继续保持 `synthetic=true / human_review=false`。
