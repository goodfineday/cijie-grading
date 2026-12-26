# 词阶 CiJie v1.64.0 升级说明（内容深度、全量译文与可审计留痕）

> 发布日期：2026-12-26　上一版本：v1.63.0　算法：CGF-1.4 / GAI-1.2（冻结）　数据契约：cijie-data-contract-1.1
> 核心目标：按“还有哪些问题”的上一轮分析，把项目从“覆盖率高”推进到**高频词有深度、全量内容有译文、每条内容有审校留痕、证据边界可核查**，同时坚持完全自有内容与不冒充真人。

## 1. 本版解决的核心问题

| v1.63 的问题 | v1.64 的改进 | 结果 |
|---|---|---|
| 用法易错层仅 1,311 条，高频前 2,000 词覆盖率 51.8% | 新增 564 条原创用法提示，覆盖 332 个高频缺口词，并全量规范化 | **1,875 条 / 1,643 词**；词频前 2,000 覆盖 **80.0%** |
| 义项/短语 3,046 条中仅 1,331 条义项有中文译文，短语与部分义项缺译 | 新增 1,715 条短语及剩余义项译文，逐条校验唯一性 | **3,046 / 3,046 译文全覆盖，0 重复** |
| 话题索引仅 6,333 词（40.20%），大量词无法按话题筛选 | 新增 `curriculum_topics_v164.py`，以自有中文释义高精度线索补标，先剥离括号注释、单字线索整项匹配、功能词不补标 | **8,767 行 / 8,347 词（52.99%）** |
| 分级短文 18 篇、仅 G1–G6 且无中文译文 | 新增 17 篇原创短文（G1–G6 各 +2、G7 +5），为全部 35 篇补齐中文译文与理解题 | **35 篇，G1–G7 每学段 5 篇，全部含译文** |
| 审计只有汇总，无法逐条定位审校状态 | 新增逐条审校台账与汇总，AI 模拟教师按确定性规则留痕 | **20,709 条全部 pass_rubric；synthetic=true / human_review=false** |
| 历史测试与文档硬编码旧计数（1,311 / 6,333 / 1.63.0）导致升级易碎 | 新增 v1.64 测试与一致性脚本，旧测试改为动态读取当前口径 | 全量测试通过，文档—数据—报告一致 |
| 缺少真人试测与合规操作的成文流程 | 新增真人试测协议与合规/权属手册 | 流程就绪，但**尚未执行真人试测或律师复核** |

## 2. 数据变化（v1.63.0 → v1.64.0）

| 指标 | v1.63.0 | v1.64.0 |
|---|---:|---:|
| 主词库 | 15,753 | 15,753 |
| 核心释义/例句 | 15,753 | 15,753 |
| 核心例句中文译文 | 15,753 | 15,753（0 重复） |
| 义项/短语 | 3,046 | 3,046 |
| 义项/短语中文译文 | 1,331 | **3,046（100%）** |
| 用法提示 | 1,311 条 / 1,079 词 | **1,875 条 / 1,643 词** |
| 用法例句中文译文 | 1,311 | **1,875（100%）** |
| 高频前 2,000 词用法覆盖 | 51.8% | **80.0%** |
| 话题索引 | 6,595 行 / 6,333 词（40.20%） | **8,767 行 / 8,347 词（52.99%）** |
| 分级短文 | 18 篇（G1–G6，无译文） | **35 篇（G1–G7 各 5 篇，全部含译文）** |
| 逐条审校台账 | 无 | **20,709 条** |
| 核心英文例句/中文译文重复 | 0 / 0 | 0 / 0 |

## 3. 新增与修改的主要文件

- 源码：`src/cijie/curriculum_topics_v164.py`（新）、`src/cijie/passages_v164.py`（新）、`src/cijie/passages.py`、`src/cijie/usage_notes.py`、`src/cijie/content_overrides_v164.py`
- 数据：`data/cijie_usage_notes.tsv`、`src/cijie/data/cijie_usage_notes.tsv`、`data/cijie_word_topics.tsv`、`data/cijie_core_content.tsv`、`data/cijie_senses_phrases.tsv`
- 脚本：`scripts/export_usage_v164.py`、`scripts/build_topic_index_v140.py`（更新）、`scripts/quality_audit_v164.py`、`scripts/content_quality_audit_v164.py`、`scripts/review_trail_v164.py`、`scripts/project_health_v164.py`、`scripts/doc_consistency_v164.py`
- 报告：`reports/v1.18/quality_audit_v164.json`、`ai_simulated_review_v164.json`、`content_quality_v164.json`、`content_review_ledger_v164.tsv`、`content_review_summary_v164.json`、`word_topics_v140.json`（按 v1.64 口径重建）、`project_health_v164.json`
- 文档：`docs/CONTENT_QUALITY_v1.64.md`、`docs/PROJECT_HEALTH_v1.64.md`、`docs/CONTENT_REVIEW_TRAIL_v1.64.md`、`docs/HUMAN_PILOT_PROTOCOL_v1.64.md`、`docs/COMPLIANCE_AND_CONTENT_v1.64.md`、`docs/UPGRADE_NOTES_v1.64.md`、`reports/v1.18/RELEASE_REPORT_v1.64.0.md`
- 测试：`tests/test_v64.py`（新）

## 4. 兼容性与升级提示

- Python 包版本升为 `1.64.0`；公共 API 无需改动，`lookup_word` / `batch_grade` 返回值结构保持兼容；
- 学习包与数据契约路径为 `dist_data/cijie-1.64.0/`；若下游缓存了旧路径或旧行数，请改为读取 manifest 动态计数；
- `topic_tags` 与 `usage_notes` 数量增加，属于向后兼容的扩充；若下游对每词固定条数做假定，请调整；
- 算法 CGF-1.4 / GAI-1.2 与 11 档学段预设未变，历史 CJI 分数、学段排序与有效性统计保持稳定。

## 5. 诚实边界（必须阅读）

- 全部新增与既有内容均为**本项目 AI 辅助原创**，逐条台账 `synthetic=true / human_review=false`；**不是真人审校**；
- 中文译文为原创撰写而非外部机翻接口接入，但仍可能存在语气、搭配或文化细节问题，正式出版前需真人教师终审；
- 当前**没有真实学生数据**、没有真人教师双评、没有外部独立复现；AI 模拟教师/学生仅作预演；
- 话题覆盖 52.99% 仍非全量，规则式线索可能有个别误标（例如多义/专名），已保留“功能词不补标、括号注释先剥离、单字线索整项匹配”的保守策略；
- IPA 按用户决定暂不考虑完全自有版权；律师复核、软件著作权、商标与 DOI 尚未办理；
- 不宣称绝对零法律风险；11 档预设是原创可配置累计档，不是官方课标词表；
- 详细复盘见 `reports/v1.18/RELEASE_REPORT_v1.64.0.md`。