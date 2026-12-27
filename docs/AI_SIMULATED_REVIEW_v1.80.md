# v1.80 AI 规则预审示例（synthetic=true / human_review=false）

- 样本：60 词分层抽检（从 300 词中等距抽取）；全部标记 `synthetic=true`、`real_teacher_data=false`。
- 用途：在**真人教师抽检前**做规则预审与风险排序；**不是真人教师评分**，也**不能**替代真人评分，也不能写入任何“真人验证通过”字段。
- 预审均分（1–5）：meaning_accuracy 5.0；example_naturalness 4.82；translation_naturalness 4.82；age_appropriateness 5.0；level_fit 5.0
- 预审标记优先复核：**11** 词（主要涉及共享短语语境、跨词相同中文译文或偏长例句）。

## 优先复核清单（前 20 词）

| 单词 | G 段 | 标记 | 核心例句 |
|---|---|---|---|
| man | G3 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | An old man fed the pigeons in the square. |
| air | G2 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | Fresh air filled the room when we opened the window. |
| book | G1 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | This book has a map of the stars. |
| woman | G2 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | A woman in a green coat opened the door. |
| sister | G1 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | My sister paints bright flowers on old boxes. |
| brother | G1 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | Her brother builds small boats from paper. |
| feel | G2 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | I feel happy when I hear music. |
| care | G3 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | Handle the glass bowl with care. |
| matter | G3 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | This small matter can wait until tomorrow. |
| family | G1 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | My family plays cards on rainy evenings. |
| study | G2 | SHARED_PHRASE_CONTEXT, SHARED_ZH_TRANSLATION | I study best in the quiet library. |

## 证据边界
- 以上为规则模拟，不是真人建议；真实试点前请由 1–2 名英语教师使用 `reports/v1.18/teacher_review_sheet_v180.csv` 独立评分。
- 汇总 AI 与真人评分时，必须分开列示；只有真人评分可写入 `human_review=true` 相关字段。
