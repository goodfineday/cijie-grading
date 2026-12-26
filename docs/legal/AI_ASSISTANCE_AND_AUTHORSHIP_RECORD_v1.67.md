# 词阶 CiJie v1.67.0 AI 辅助创作与作者贡献记录

日期：2026-12-26
性质：内部事实记录，用于说明 AI 参与范围与人工/项目方决策边界；不构成法律意见或权利证明。

## 1. 项目方（人类）贡献

- 确定产品目标、版权红线与“完全自有/可控来源”方向；
- 决定不复制教材单元标题/目录/课文/例题/阅读理解材料/教材专属角色名，不标注“配套/同步教材”；
- 决定 IPA 暂不作为完全自有版权阻塞项，但保留逐词来源记录与第三方许可提示；
- 确定版本节奏、审核标准与发布范围；
- 对内容筛选、编排、质量判断、合规边界与最终发布承担责任。

## 2. AI 辅助范围（v1.67 增量）

- 用法易错层 200 条（`sources/v1.67/usage_new_01..04.txt`）：原创搭配、汉语母语者负迁移提示、语域与原创例句/中文译文初稿；
- 义项/短语源条目 40 + 40 条（`src/cijie/senses_phrases_v167.py`）：原创义项辨析、短语释义、原创例句与中文译文初稿；
- 分级短文 14 篇（`src/cijie/passages_v167.py`）：原创虚构短文/对话、中文译文与理解题初稿；
- 话题索引第三轮高精度补标规则（`src/cijie/curriculum_topics_v167.py`）：多字专业名词线索、匹配约束与误标回归样本整理；
- v1.67 增量语义金标准 80 条：两位确定性规则的 AI 模拟评分员独立评分（`scripts/semantic_audit_v167.py`），明确 `reviewer_type=ai_simulated_teacher_dual`、`synthetic=true`、`human_review=false`；
- 效度管线自检：AI 模拟学生作答 300 人 × 100 词 = 30,000 条，用于验证 Rasch/2PL/信度/MH-DIF 工具链（`scripts/validity_sim_v167.py`、`src/cijie/psychometrics_v167.py`），明确 `synthetic=true / human_data=false / real_evidence=false`；
- 审计脚本、报告、测试与文档起草。

## 3. 未使用的来源与工具

- 未使用外部机器翻译 API；所有中文译文为项目方规则下的原创/自校文本；
- 未接入新第三方词表、词频表或教材文本；
- 未抓取或改编任何教材课文、例题、阅读理解材料或角色名；
- 未将 AI 模拟结果冒充真人教师双评或真人学生试测。

## 4. 标注与边界

- AI 生成/辅助内容统一 `synthetic=true`、`human_review=false`；
- v1.67 语义金标准 80 条均为 AI 模拟双评；真人审校工作表仍为空，待后续采集；
- 效度自检全部基于模拟数据，**不是真实效度证据**；真实试点工具包已就绪；
- AI 辅助内容的独创性与可版权性在不同法域存在争议，商业发布前请律师评估；
- 本记录不改变项目方对内容选择、编排与发布承担的最终责任。

## 5. 可核验证据

| 证据 | 文件 |
|---|---|
| 用法增量 | `sources/v1.67/usage_new_01.txt`..`04.txt`、`scripts/export_usage_v167.py` |
| 义项/短语增量 | `src/cijie/senses_phrases_v167.py`、`reports/v1.18/sense_translations_v167.json` |
| 短文增量 | `src/cijie/passages_v167.py`、`reports/v1.18/passage_quality_v167.json` |
| 话题索引 | `src/cijie/curriculum_topics_v167.py`、`reports/v1.18/topic_precision_v167.json`、`word_topics_v140.json` |
| 语义双评（AI 模拟） | `sources/v1.67/rater_a.json`、`rater_b.json`、`data/cijie_semantic_gold_v167.tsv`、`reports/v1.18/semantic_audit_v167.json` |
| 效度管线自检（模拟） | `scripts/validity_sim_v167.py`、`reports/v1.18/validity_study_v167.json`、`*.md`、`*_2pl.tsv`、`*_dif.tsv` |
| 资产哈希 | `reports/v1.18/ip_asset_manifest_v167.tsv` / `.json` |
| 提交记录 | Git commit 与 GitHub Release v1.67.0 |