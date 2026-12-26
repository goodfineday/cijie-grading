# 词阶 CiJie v1.65 升级说明

> 版本：**1.65.0**（2026-12-26）。算法规范 CGF-1.4 / GAI-1.2 冻结未改；学段预设沿用 v1.62 锚点优先；词频为自建 `CiJie-Original-Frequency-1.4`。

## 1. 为什么有 v1.65

v1.64 解决了译文全覆盖与用法层扩容，但仍留下五类问题：

1. **不可复现**：v1.64 的用法/义项导出依赖被 `.gitignore` 忽略的 `out/v164` 批次，干净克隆后无法复算；
2. **高学段深度不足**：G6/G7 用法仅 95 / 28 条，G7 义项/短语仅 67 条；
3. **话题索引存在明显误标**：如 `badminton` 被标为 `animals_plants`，缺少精度审计；
4. **验证偏内部**：探针同时用于选词与检查，缺少独立留出探针、语义金标准与话题金标准；
5. **法律权属与未成年人合规只是口头建议**：没有资产哈希清单、软著/商标草稿、隐私与监护人同意模板、律师尽调清单。

v1.65 逐项修复，并继续保持 `synthetic=true / human_review=false` 的诚实标注。

## 2. 可复现性修复

- `sources/v1.64/` 纳入 41 个源批次文件：`usage_new_01..08.txt`、`usage_targets_564.txt`、`sense_batches/`、`sense_responses/`、`usage_base_1311.tsv`（从 v1.64 数据扣除新增键得到的 1,311 行基线）。
- `sources/v1.65/usage_new_01..04.txt`：260 条 G6/G7 学术与高阶用法源条目（8 列）。
- `scripts/export_usage_v164.py` / `export_senses_zh_v164.py` 改为读 `sources/v1.64/`，不再依赖 `out/`。
- 新增 `scripts/export_usage_v165.py`：基线 + v1.64 批次 + v1.65 批次合并，按 `word||collocation` 判断重复，输出 `data/cijie_usage_notes.tsv` 与包内副本；本次运行 `base=1311 new_batches=824 merged=2135 words=1903`，校验 0 issue / 0 problem。
- 新增 `scripts/export_senses_phrases_v165.py`：从源码模块重建 3,146 条（义项 1,371 / 短语 1,775），全部含 `example_zh`，3,146 条译文唯一，0 错误。
- 新增 `scripts/rebuild_v165.py`：一键执行用法/义项导出、话题索引、全部审计、数据契约、11 档学习包、项目健康与资产清单。
- `sources/v1.65/semantic_sample.json`：保存语义金标准分层抽样清单，便于事后核对抽样来源。

## 3. 高学段学习深度扩容

| 层 | v1.64 | v1.65 | 增量 |
|---|---:|---:|---:|
| 用法易错 | 1,875 条 / 1,643 词 | **2,135 条 / 1,903 词** | +260 条 / +260 词 |
| 义项 | 1,331 条 | **1,371 条** | +41 |
| 短语 | 1,715 条 | **1,775 条** | +60 |
| 用法学段 G6 / G7 | 95 / 28 | **283 / 86** | +188 / +58 |
| 义项/短语学段 G6 / G7 | 514 / 67 | **573 / 100** | +59 / +33 |

- 新增内容聚焦学术与高阶表达：`throughout / assistance / intelligence / consideration / employment / possibility / consequence / community / responsibility / department / organization / application / characteristic / proportion / experiment / evidence / analysis` 等；以及 `furthermore / whereas / hence / analyze / evaluate / demonstrate / illustrate / establish / identify / emphasize / enhance / foster / sustain / adapt / transform` 等学术动词与逻辑副词。
- 新增学术多义义项（`consequence / consideration / constitution / factor / novel / complex / critical / resource / transport / valid / capacity / claim / concrete / conflict / contrast / decline / distinct / domestic / elaborate / grant / initial` 等）与学术搭配/逻辑短语（`take into consideration / in conflict with / distinct from / elaborate on / be associated with / in the light of / under no circumstances / regardless of whether` 等）。
- 修正 `phrase.0203`（`bring in new bikes`）译文“新车”→“新自行车”。
- 2,135 条用法译文与 3,146 条义项/短语译文均通过全量审计（0 失败、0 重复）；高频前 2,000 词用法覆盖 **82.0%**（1,640/2,000），top500/top1000 均 100%，top3000 为 59.43%。

## 4. 分级短文与话题索引精度

- 新增 `src/cijie/passages_v165.py`（14 篇原创短文）：G1–G7 每学段新增 2 篇，总数 **49 篇（每学段 7 篇）**；全部含原创中文译文与 2 道以上理解题。`scripts/passages_audit_v165.py` 检查通过：49 篇、译文齐全、题目齐全、词表可识别率 97.04%，内部 5/8-gram 重复 0。
- 新增 `src/cijie/curriculum_topics_v165.py`：
  - 修复 `badminton→body_sports`、`cellist→art_music`、`costal→body_sports`、`bonnet→clothing_shopping`、`basket/chair/authority/accountant/anxiety/arthritis/assonance/atlas/archive/museum/patient` 等明确误标；
  - `tree/flower/grass/leaf/plant` 改为 `animals_plants+nature_weather`，`forest` 增加 `animals_plants` 与 `geography_places`；
  - `research/theory/evidence/analyze` 等补充 `academic_inquiry`，`usually` 强制为空；
  - 约 70 个高学段学术词补充 `academic_inquiry`。
- `data/cijie_word_topics.tsv` 重建为 **8,829 行 / 8,412 词 / 53.40%**（内容词口径 8,388/15,511 = 54.08%）。
- 新增 `data/cijie_topic_gold_v165.tsv`（98 行：72 主话题正例 + 12 负例 + 14 纠错覆盖例，`label_origin=ai_simulated_teacher`、`synthetic=true`）；`reports/v1.18/topic_precision_v165.json` 显示样本内主话题命中率 100%（72/72）、负例特异度 100%（12/12）、纠错精确匹配 100%（14/14）。**这不是全库精确率估计，也不是真人双人标注。**

## 5. 独立验证与语义质量金标准

### 5.1 独立留出探针

`src/cijie/holdout_probes_v165.py`：primary 60 词、junior 80 词、academic 103 词；与原四套探针重叠 0，全部在主词库中，`used_for_selection=false`。由 AI 辅助独立挑选，`synthetic=true / human_review=false`。

| 探针 | 相关预设 | 覆盖 |
|---|---|---:|
| primary_holdout (60) | primary_basic / primary_core | 45.00% / **100%** |
| junior_holdout (80) | junior_basic / junior_core | 58.75% / **65.0%（52/80）** |
| academic_holdout (103) | senior_basic / senior_selective / senior_core | 61.17% / 72.82% / **98.06%（101/103）** |
| academic_holdout (103) | cet4_core / cet6_core | 100% / 100% |

**诚实结论**：`junior_core` 仅 65.0% 是真实短板信号；`senior_basic` 61.17% 也偏低。v1.65 没有为了数字调整预设或破坏 11 档 CJI 单调性；该结果已写入 `reports/v1.18/holdout_eval_v165.json` 与项目健康报告。

### 5.2 语义质量金标准

- 抽样：`out/v165/semantic_sample.json`（已归档到 `sources/v1.65/semantic_sample.json`），按类型分层 42 条：12 core、12 usage、12 sense/phrase、6 passage。
- 评分：`data/cijie_semantic_gold_v165.tsv`，accuracy / naturalness / age_fit / translation 四项 1–5 分，`reviewer_type=ai_simulated_teacher`、`synthetic=true`、`human_review=false`。
- 结果：均分 **4.982**，整体通过率 100%；3 条非满分：
  - `sg165-002 ostler`：古旧词，适龄性一般；
  - `sg165-007 cistern`：低频具体名词，适龄性一般；
  - `sg165-010 excellently`：`handled the soup excellently` 搭配略显生硬，建议后续改为 `prepared/made the soup well` 类表达。

## 6. 全量审计与逐条留痕

- `quality_audit_v165.json`：`passed=true`；核心 15,753 + 用法 2,135 + 义项短语 3,146，译文/形状/数字/占位符/重复检查 0 失败。
- `ai_simulated_review_v165.json`：全量 21,034 条规则审校 0 失败（不含 49 篇短文；短文单列）。
- `content_review_ledger_v165.tsv`：**21,083 条**（15,753 + 2,135 + 3,146 + 49）逐条 `pass_rubric`，`synthetic=true / human_review=false`。
- `content_quality_v165.json`：核心覆盖 G1–G7 100%；内部 8-gram 重复占比 0.15%；用法前 2000 覆盖 82.0%；话题 8,829 行 / 8,412 词；短文 49 篇。
- `passage_quality_v165.json`：`passed=true`；G1 平均词表可识别率 92.79%，G7 99.56%，总体 97.04%。
- `project_health_v165.json` 与 `docs/PROJECT_HEALTH_v1.65.md`：汇总全部指标与诚实边界。

## 7. 法律权属与合规材料包（草稿，未提交）

- `reports/v1.18/ip_asset_manifest_v165.tsv` / `.json`：核心数据、源码数据副本、文档与顶层许可/元数据文件的 SHA-256 清单（最终以提交时重新生成结果为准）。
- `docs/legal/IP_COMPLIANCE_PACK_v1.65.md`：总览、权属结构、未完成事项与建议顺序。
- `docs/legal/LAWYER_REVIEW_BRIEF_v1.65.md`：给律师的 10 个核心问题。
- `docs/legal/SOFTWARE_COPYRIGHT_DRAFT_v1.65.md`：软著登记信息草稿。
- `docs/legal/TRADEMARK_AND_BRAND_NOTES_v1.65.md`：商标类别建议与检索清单。
- `docs/legal/PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md`：面向未成年人的隐私合规框架模板。
- `docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md`：真人试测家长/监护人知情同意书模板。
- `docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.65.md`：AI 辅助创作与作者贡献记录。

**未完成且不得宣称**：软著登记、作品自愿登记、商标检索/注册、可信时间戳/公证、律师正式意见、真实学生试测的伦理审查与监护人同意。资产清单本身不产生法定登记效力。

## 8. 版本与兼容性

- 包版本 `1.65.0`；`pyproject.toml` description 已更新为 v1.65 口径；`CITATION.cff`、`.zenodo.json`、`NOTICE`（含包内副本）同步 1.65.0。
- 数据字段向后兼容：`data/cijie_senses_phrases.tsv`、`data/cijie_usage_notes.tsv`、`data/cijie_word_topics.tsv` 列结构未变；数据契约与学习包重建至 `dist_data/cijie-1.65.0/`（7 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`；学习包 11 档 / 31,100 行）。
- 下游请读取 manifest 动态计数，不要硬编码 1,875 / 3,046 / 8,767 / 35 等旧数字。

## 9. 诚实边界

- 全部 AI 辅助内容与 AI 模拟审校标注 `synthetic=true / human_review=false`；**不是真人审校**。
- **没有真实学生数据**；真人教师双评、真实学生试测、外部独立复现、IRT 均未完成。
- 独立留出探针、话题/语义金标准均由 AI 辅助构造，不是官方课标、第三方基准或真人双人标注。
- `junior_core` 65.0% 的短板已如实披露，不建议在对外材料中宣传“初中覆盖 100%”。
- 11 档预设是原创可配置累计档，**不是官方课标词表**；不得使用“配套教材/同步教材”等表述。
- IPA 按用户决定暂不把完全自有版权作为阻塞项；本项目不宣称 IPA 从零原创，也不宣称绝对零法律风险。
- 律师意见、软著、商标、时间戳/公证、DOI 均未完成；`docs/legal/` 为申请与尽调准备材料，不构成法律意见。