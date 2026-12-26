# 词阶 CiJie v1.65 内容审校留痕说明

> 本文件说明 **AI 模拟教师** 审校台账的生成方式、覆盖范围与边界。它不是真人审校记录，也不构成外部效度证据。

## 1. 输入与范围

| 层级 | 条目数 | 说明 |
|---|---:|---|
| 核心内容 | 15,753 | 核心释义/英文例句/中文译文，G1–G7 全覆盖 |
| 用法易错 | 2,135 | 覆盖 1,903 词（G6 283 / G7 86） |
| 义项/短语 | 3,146 | 1,371 义项 + 1,775 短语，全部含中文译文 |
| 分级短文 | 49 | G1–G7 每学段 7 篇，全部含中文译文与 2 道以上理解题 |
| **合计** | **21,083** | 逐条写入 `reports/v1.18/content_review_ledger_v165.tsv` |

## 2. 生成方式

- 脚本：`scripts/review_trail_v165.py`（复用 `scripts/quality_audit_v165.py` 的确定性检查函数）。
- 审校者：`reviewer_id=ai_sim_teacher_v165`、`reviewer_type=ai_simulated_teacher`。
- 时间：`2026-12-26`。
- 结论：全部 `pass_rubric`（核心/用法/义项短语/短文均 0 个规则失败）。
- 字段：`layer, item_id, word, grade_band, reviewer_id, reviewer_type, synthetic, human_review, reviewed_at, verdict, notes`。
- 所有行 `synthetic=true`、`human_review=false`；汇总见 `reports/v1.18/content_review_summary_v165.json`。

## 3. 规则覆盖

- 英文例句存在、首字母大写、以句末标点结尾、词数在合理区间；
- 英文例句包含词头或常见屈折；
- 中文译文存在且含汉字、无占位符、无替换字符；
- 中文译文与英文句长度比在 0.4–4.0（汉字数/英文词数）；
- 数字信息在中英文句中一致；
- 用法例句包含词头或常见屈折且 4–20 词；
- 短文含中文译文（CJK）、至少 2 道题且每题有答案。

## 4. 额外的 AI 模拟质量审计（与逐条台账分开）

- **语义质量金标准**：42 条分层样本，均分 **4.982**，4 项指标（accuracy / naturalness / age_fit / translation）；3 条非满分已记录（`ostler`、`cistern` 适龄性，`excellently` 搭配自然度）。见 `data/cijie_semantic_gold_v165.tsv`、`reports/v1.18/semantic_audit_v165.json`。
- **话题精度金标准**：98 条（72 主话题 / 12 负例 / 14 纠错），样本内三项 100%；见 `data/cijie_topic_gold_v165.tsv`、`reports/v1.18/topic_precision_v165.json`。该结果**不是全库精确率/召回率估计**。
- **分级短文审计**：`reports/v1.18/passage_quality_v165.json`，49 篇、词表可识别率 97.04%、内部 5/8-gram 重复 0。

## 5. 边界与待办

- 以上全部为 AI 模拟或规则审校，**不能冒充真人教师、教研员或出版机构审校**。
- 仍需真人教师双评（建议至少 2 名独立评分者、报告 ICC）、真实学生试测与外部效度验证；流程见 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md` 与 `docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md`。
- 3 条语义非满分项与 `junior_core` 留出 65.0% 的短板应在下一轮内容/预设优化中优先处理，但不得为指标好看而篡改数据。