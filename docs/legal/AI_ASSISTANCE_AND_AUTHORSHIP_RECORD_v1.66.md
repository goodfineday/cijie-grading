# 词阶 CiJie v1.66.0 AI 辅助创作与作者贡献记录

日期：2026-12-26
性质：内部事实记录，用于说明 AI 参与范围与人工决策边界；不是法律意见或权利证明。

## 1. 项目方（人类）贡献

- 确定产品目标、版权红线与“完全自有/可控来源”方向；
- 决定不复制教材标题/目录/课文/例题/角色名，不标注配套教材；
- 决定 IPA 暂不作为完全自有版权阻塞项，但保留逐词来源；
- 确定版本节奏、审核标准与发布范围；
- 对内容质量、合规边界与最终发布承担责任。

## 2. AI 辅助范围（v1.66）

- 用法易错层 200 条、义项/短语源条目 41 + 40 条、分级短文 14 篇的初稿生成与中文译文；
- 核心内容 8 条定点修订、`sharp` 用法 1 条修订；
- 审计脚本、报告、测试与文档的起草；
- 两位 AI 模拟评分员的独立评分与共识合并（明确标注为模拟，不冒充真人）；
- 未使用外部机器翻译 API，未接入外部词频表。

## 3. 标注与边界

- AI 生成/辅助内容统一 `synthetic=true`、`human_review=false`；
- AI 模拟审校 21,367 条、语义双评 120 条均不冒充真人教师或真人学生数据；
- 真人审校工作表 `reports/v1.18/human_review_worksheet_v166.tsv` 目前为空，待后续采集；
- AI 辅助内容的版权可保护性在不同法域存在不确定性，商业发布前建议律师评估；
- 本记录不改变项目方对内容选择、编排与发布承担的最终责任。

## 4. 可核验证据

| 证据 | 文件 |
|---|---|
| 用法/义项/短文来源 | `sources/v1.66/`、`src/cijie/senses_phrases_v166.py`、`src/cijie/passages_v166.py` |
| 定点修订 | `src/cijie/content_overrides_v166.py`、`scripts/export_usage_v166.py` |
| AI 审校留痕 | `reports/v1.18/content_review_ledger_v166.tsv`、`*_summary_v166.json` |
| AI 模拟双评 | `sources/v1.66/rater_a.json`、`rater_b.json`、`data/cijie_semantic_gold_v166.tsv` |
| 资产哈希 | `reports/v1.18/ip_asset_manifest_v166.tsv` / `.json` |
| 提交记录 | Git commit 与 GitHub Release v1.66.0 |