# 词阶 CiJie v1.65.0 发布报告

- 发布日期：2026-12-26
- 版本：1.65.0（算法 CGF-1.4 / GAI-1.2 冻结；学段预设沿用 v1.62 锚点优先）
- 仓库：https://github.com/goodfineday/cijie-grading
- 数据契约：`dist_data/cijie-1.65.0/`（7 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`）
- 许可：代码 MIT；原创内容 `CiJie-Original-Content-1.0`

## 1. 一句话结论

v1.65 将项目从“不可从干净克隆复现”推进到**一键可重建**，把高学段学习深度（G6/G7 用法、义项、短语、短文）补到可教学使用的水准，并首次提供**独立留出验证、话题/语义 AI 模拟金标准与成体系的法律权属草稿材料**；同时如实保留 `junior_core` 留出 65.0% 的短板、AI 模拟边界与所有未完成的真人/法律事项。

## 2. 交付指标

| 维度 | v1.64 | v1.65 | 变化 |
|---|---:|---:|---:|
| 主词库 | 15,753 | 15,753 | 不变（IPA 100%） |
| 核心释义/例句/译文 | 15,753 | 15,753 | 不变（G1–G7 100%） |
| 用法易错 | 1,875 条 / 1,643 词 | **2,135 条 / 1,903 词** | +260 条 / +260 词 |
| 用法学段 G6 / G7 | 95 / 28 | **283 / 86** | +188 / +58 |
| 义项 | 1,331 | **1,371** | +41 |
| 短语 | 1,715 | **1,775** | +60 |
| 义项/短语合计 | 3,046 | **3,146** | +100 |
| 义项/短语 G6 / G7 | 514 / 67 | **573 / 100** | +59 / +33 |
| 用法 top2000 覆盖 | 80.0% | **82.0%** | +2.0pp |
| 用法 top500/1000/3000 | 100% / 99.8% / 35.0% | **100% / 100% / 59.43%** | 提升 |
| 话题索引 | 8,767 行 / 8,347 词（52.99%） | **8,829 行 / 8,412 词（53.40%）** | +62 行 / +65 词 |
| 分级短文 | 35 篇（每学段 5） | **49 篇（每学段 7）** | +14 篇 |
| 全量译文审计 | 20,674 条 | **21,034 条** | +360 条，0 失败 |
| 逐条审校留痕 | 20,709 条 | **21,083 条** | +374 条，全部 pass_rubric |

## 3. 可复现性

- `sources/v1.64/`：41 个源批次文件（含 `usage_base_1311.tsv` 1,311 行基线）。
- `sources/v1.65/`：`usage_new_01..04.txt`（260 条）+ `semantic_sample.json`（42 条分层抽样）。
- `scripts/export_usage_v165.py`：`base=1311 new_batches=824 merged=2135 words=1903`，0 issue / 0 problem。
- `scripts/export_senses_phrases_v165.py`：3,146 条（1,371 + 1,775），全部含唯一译文，0 错误。
- `scripts/rebuild_v165.py`：用法/义项导出 → 话题索引 → 6 个审计 → 数据契约 → 11 档学习包 → 健康报告 → 资产清单 → 文档一致性；本次全链路通过。

## 4. 独立验证（诚实结果）

三套留出探针由 AI 辅助独立挑选，未参与选词（`used_for_selection=false`），与原四套探针重叠 0、缺词 0：

| 留出探针 | 相关预设覆盖 |
|---|---|
| primary_holdout (60) | primary_basic 45.00% / primary_core **100%** |
| junior_holdout (80) | junior_basic 58.75% / junior_core **65.0%（52/80）** |
| academic_holdout (103) | senior_basic 61.17% / senior_selective 72.82% / senior_core **98.06%（101/103）** / cet4_core 100% / cet6_core 100% |

- **真实短板**：`junior_core` 仅 65.0%，`senior_basic` 61.17% 也偏低；v1.65 未为数字调整预设或破坏 CJI 单调性，建议在下一轮用真人教师复核初中预设的选词范围。
- **语义质量金标准**：42 条（core 12 / usage 12 / sense-phrase 12 / passage 6），均分 **4.982**，通过率 100%；3 条非满分：`ostler`、`cistern`（适龄性）、`excellently`（搭配自然度 4 分）。
- **话题精度金标准**：98 条（72 主话题 / 12 负例 / 14 纠错），样本内三项 100%；不是全库精确率估计，也不是真人双人标注。

## 5. 质量审计

- `quality_audit_v165.json`：`passed=true`；核心 15,753 + 用法 2,135 + 义项短语 3,146 全量检查 0 失败、0 重复。
- `ai_simulated_review_v165.json`：21,034 条规则审校 0 失败（不含 49 篇短文，短文单列在 `passage_quality_v165.json`）。
- `content_review_ledger_v165.tsv`：**21,083 条**全部 `pass_rubric`；`synthetic=true / human_review=false`，`reviewer_type=ai_simulated_teacher`。
- `content_quality_v165.json`：内部 8-gram 重复占比 0.15%，核心覆盖 G1–G7 100%；`passage_quality_v165.json`：49 篇、词表可识别率 97.04%。
- 数据契约计数：lexicon 15,753、core_content 15,753、senses_phrases 3,146、usage_notes 2,135、word_topics 8,829 / words_tagged 8,412、content_provenance 15,753。
- 学习包：11 档 / 31,100 行；with_core 31,100、with_sense 7,818、with_phrase 5,678、with_usage 16,308。

## 6. 法律权属材料包（草稿，未提交）

- `reports/v1.18/ip_asset_manifest_v165.tsv` / `.json`：核心资产 SHA-256 清单；本次构建值见文件（提交后需重新生成）。
- `docs/legal/`：总览、律师尽调清单、软著草稿、商标备忘、隐私/未成年人模板、家长同意书、AI 作者贡献记录。
- **未完成**：软著登记、作品自愿登记、商标检索/注册、可信时间戳/公证、律师正式意见、真实学生试测伦理审查。

## 7. 诚实边界（必须随发布保留）

- 全部 AI 辅助内容与 AI 模拟审校标注 `synthetic=true / human_review=false`；**不是真人审校**。
- **没有真实学生数据**；真人教师双评、真实学生试测、外部独立复现、IRT 未完成。
- 独立留出探针、话题/语义金标准均为 AI 辅助构造，不是官方课标、第三方基准或真人双人标注；`junior_core` 65.0% 是真实短板，不得宣传为“初中覆盖 100%”。
- 11 档预设是原创可配置累计档，**不是官方课标词表**；不得使用“配套教材/同步教材”表述。
- IPA 按用户决定暂不把完全自有版权作为阻塞项；不宣称 IPA 从零原创，不宣称绝对零法律风险。
- 律师意见、软著、商标、时间戳/公证、DOI 均未完成；`docs/legal/` 不构成法律意见。

## 8. 发布资产

- `dist/cijie_grading-1.65.0-py3-none-any.whl`
- `dist/cijie_grading-1.65.0.tar.gz`
- `dist/cijie-1.65.0-data-contract.zip`
- `dist/cijie-1.65.0-stage-packs.zip`
- 测试：`tests/test_v65.py` + 全量 `unittest discover`；详细数量见本次发布运行记录。