# 词阶 CiJie v1.64 内容审校留痕说明（Content Review Trail）

> 版本：1.64.0　日期：2026-12-26
> 结论先行：v1.64 对 **20,709 条**内容完成了一次可追溯的 AI 模拟教师规则审校，全部 `pass_rubric`；但 `reviewer_type=ai_simulated_teacher`、`synthetic=true`、`human_review=false`，**不是真人审校**，不能替代真人教师双评。

## 1. 为什么做留痕

v1.60–v1.63 的内容规模已覆盖 15,753 词核心释义/例句、3,046 条义项/短语与千级用法提示，但过去审计报告只给出汇总数字，无法回答“这一条是谁、按什么标准、在什么时候、得出什么结论”。v1.64 新增逐条台账，让每个内容条目的审校状态可查询、可复核、可被后续真人审校覆盖。

## 2. 审校范围与产出

| 层 | 条目数 | 文件 | 审校方式 |
|---|---:|---|---|
| 核心释义/例句/译文 | 15,753 | `data/cijie_core_content.tsv` | 规则：英文例句含目标词或允许的屈折、中文译文非空且含 CJK、中英比例 0.4–5.0、无模板句、无重复英文例句/中文译文、词条与学段一致 |
| 用法易错提示 | 1,875 | `data/cijie_usage_notes.tsv` | 规则：列完整、目标词强校验（词头或允许的屈折/派生，不做子串误配）、英文例句含搭配/词头、中文译文非空且含 CJK、语域受控、学段带有效、无重复例句/译文 |
| 义项/短语 | 3,046 | `data/cijie_senses_phrases.tsv` | 规则：类型受控、词头匹配、英文例句含目标词或短语、中文译文非空且含 CJK、唯一译文、无重复英文例句 |
| 分级短文/对话/听力 | 35 | `src/cijie/passages.py` + `passages_v164.py` | 规则：G1–G7 每学段 5 篇、每篇有英文正文/中文译文/理解题/原创声明、词库覆盖率 ≥0.85、词数符合学段梯度 |

产出文件：
- `reports/v1.18/content_review_ledger_v164.tsv`：20,709 行逐条台账，字段 `layer, item_id, word, grade_band, reviewer_id, reviewer_type, synthetic, human_review, reviewed_at, verdict, notes`；
- `reports/v1.18/content_review_summary_v164.json`：按层、按学段、按 verdict 汇总；
- 前置汇总报告：`reports/v1.18/quality_audit_v164.json`（`passed=true`）、`reports/v1.18/ai_simulated_review_v164.json`（`synthetic=true / human_review=false`）。

## 3. 本次审校与修正记录（节选）

- `center` 覆盖条例句改为 “The clock in the center of the hall keeps good time.” / “大厅正中的那座钟走得很准。”，避免与义项例句重复、并与 `centre` 英式例句区分；
- 用法层 564 条新增内容在合并前修复了词性/搭配不一致、译文重复与不规则动词例句问题（`shake/shoot/wake/draw/throw/drive/catch/build/strike/hide/tear/seek/feed/flee/kneel/deal/mean` 等不规则形式纳入校验表）；
- G1–G7 每学段补充 2 篇原创短文（G7 增 5 篇）并为原有 18 篇补齐中文译文，全部 35 篇含理解题。

## 4. 如何复现

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/quality_audit_v164.py
python scripts/review_trail_v164.py
python -m unittest tests.test_v64
```

## 5. 与真人审校的衔接

真实教师评审时，请保留同一台账 schema，将 `reviewer_id` 改为教师匿名编号、`reviewer_type=human_teacher`、`synthetic=false`、`human_review=true`，并记录评分、一致性（κ/ICC）与修订结果；流程见 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md`。在此之前，对外只能表述为“AI 模拟教师规则审校覆盖 20,709 条，待真人终审”，**不得表述为真人审校**。