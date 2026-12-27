# v1.81 AI 模拟教师预审（synthetic=true / human_review=false）

- 版本：1.81.0；样本：60 词等距抽取；全部 `ai_simulated=true`、`human_review=false`、`real_teacher_data=false`。
- 结论：**flagged 0 个**（v1.80 为 11 个：全部来自跨词共享短语语境/重复译文）。
- 五维均分：meaning_accuracy 5.0；example_naturalness 5.0；translation_naturalness 5.0；age_appropriateness 5.0；level_fit 5.0

## v1.81 做了什么
- 对 23 组共享短语中的一方改写独立英文例句与中文译文，并保留同一短语在两个中心词下的复现。
- 为 kind 义项的“哪一类”问句改写独立语境，消除与 sort 核心例句的重复译文。
- 因此本次 60 词样本中 `SHARED_PHRASE_CONTEXT`、`SHARED_ZH_TRANSLATION` 均为 0；如仍有个别 `LONG_EXAMPLE`，保留为教师抽检项而非阻断。

## 边界
- 这是规则驱动的 AI 自检，不是真人教师评审；不能宣称语言质量已被教师认可。
- 真实教师抽检表继续使用 `reports/v1.18/teacher_review_sheet_v180.csv`（60 词），待真人填写。
