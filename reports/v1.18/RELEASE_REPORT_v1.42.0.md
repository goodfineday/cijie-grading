# 词阶 CiJie v1.42.0 发布报告

日期：2026-12-25

## 1. 本版目标

1. 系统化修正词性误标，使词性成为可靠的学段对齐与内容生成基础；
2. 补齐小学阶段基础数词/序数词，让 `primary_core` 800 词覆盖小学原创探针 100%；
3. 继续扩充 G6/G7 原创核心释义与例句，减少高阶词缺口；
4. 修复 AI 编辑预审的屈折/短语动词误报，使核心与义项/短语审校归零；
5. 用项目健康看板把所有关键指标与诚实边界汇总到一个可审计入口；
6. 完成 v1.42 数据契约、测试与发布文档闭环。

## 2. 词性审计与基础词补全

- 新增 `src/cijie/pos_review_v142.py`：`POS_FIXES_V142` 约 **1,155 个词**。
- `autolabel.py` 优先级：既有 `POS_OVERRIDES` / v121 / v120 / v118 / G1 核心词性优先，v142 仅在其后生效，避免覆盖已人工确认的词性。
- 代表修正：`agony / balcony / botany` 不再因 `-y` 被误判为形容词；`abashed / qualified / worried` 不再因 `-ed` 被一律判为动词；`acquittal / admiral / burial / funeral` 不再因 `-al` 被误判为形容词；`abase / abide / absorb / accuse / admire` 不再因短词默认名词被误判。
- `FOUNDATIONAL_SETS` 从 9 词扩至 **25 词**：新增 `sixth / seventh / eighth / ninth / tenth / eleven / twelve / thirteen / fourteen / fifteen / sixteen / seventeen / eighteen / nineteen / twentieth / thirtieth`；`pork` 纳入儿童扩展池。
- `child_language.py` 对基础集词保留 `foundational_set` 原因标记，便于逐词审计。

## 3. 学段对齐与话题索引

- `grade_alignment.py`：`CURRICULUM_PRIORITY_ALPHA` 从 0.012 改为 **0.0**；G3–G5 池内按词频优先，GAI 仅作同频排序。
- 11 档学段预设全部达到目标词数、核心内容覆盖 **100%**、内容标记全部 `none`。
- 四套原创方向性探针（非官方词表）：
  - 小学：**100.00%**（225/225，进入 `primary_core` 800）
  - 初中：**57.52%**（88/153，进入 `junior_core` 1,800）
  - 高中：**77.83%**（165/212，进入 `senior_core` 3,500）
  - 高中进阶：**54.98%**（127/231，进入 `cet6_core` 6,000）
- `curriculum_topics.py` 支持一跳词族回溯；话题索引重建为 **4,738 条 word-topic / 4,476 词 / 28.41%**。

## 4. 默认词库与标准 IPA

| 指标 | 结果 |
|---|---:|
| 词条数 | 15,753 |
| G1 / G2 | 400 / 400 |
| G3 / G4 / G5 | 1,579 / 1,608 / 2,496 |
| G6 / G7 | 3,783 / 5,487 |
| IPA 覆盖率 | **100%** |
| `cmudict_ipa` | 14,494 |
| `misaki_lexicon_ipa` | 1,055 |
| `cijie_manual_ipa` | 204 |
| 缺失 IPA / 多主重音 / 非法字符 | 0 / 0 / 0 |

- `ipa_standard_v142.json`：`ok=true`。
- clean-room 对照：`r=0.9991`、`MAD=0.69`、阶段一致 `94.40%`、学段一致 `96.79%`；clean-room 按设计不含 IPA，仅作敏感性分析，不是学习词库。
- **诚实边界**：主词库 IPA 来自 CMUdict / Misaki 开放许可 + 204 词人工校订，不是“完全从零原创 IPA”，也不能宣称绝对零法律风险。

## 5. 原创核心内容与义项/短语

- 核心释义/例句：**9,871 条**（v1.41 为 9,625）。
  - G1–G5：**100%**
  - G6：**1,946 / 3,783 = 51.44%**
  - G7：**1,442 / 5,487 = 26.28%**
- 新增模块：`src/cijie/core_content_v142.py`、`src/cijie/core_content_v142_g67.py`（后者补充 G6 60 词 + G7 40 词）。
- 义项/短语：**649 条**（义项 280 / 短语 369），本版未新增，仍为下一阶段重点。
- `audit_core_content.py`：9,871 条，0 问题。
- `ai_editorial_review_v133.py`：核心 9,871 条 0 问题；义项/短语 649 条 0 问题（修复屈折、短语动词、辅音双写造成的 44 个误报；`synthetic`，非真人）。

## 6. 项目健康看板与数据契约

- 新增 `scripts/project_health_v142.py`：
  - JSON：`reports/v1.18/project_health_v142.json`
  - Markdown：`docs/PROJECT_HEALTH_v1.42.md`
- 数据契约：`dist_data/cijie-1.42.0/`
  - lexicon 15,753 / lexicon_clean 15,753 / core_content 9,871 / senses_phrases 649 / word_topics 4,738 / words_tagged 4,476。
- 刷新报告：`ipa_standard_v142.json`、`curriculum_alignment_v140.json`、`external_validation_v142.json`、`curriculum_matrix_v142.json`、`gai_boundary_v132.json`、`study_plan_v133.json`、`deep_audit_v142.json`、`ai_pre_review_v132.json`、`provenance_v133.json`。

## 7. 测试与版本

- 版本：`1.42.0`；算法 `CGF-1.4`；框架 `CiJie-2.2`。
- 测试：**298 项通过（skipped 2）**。
- 来源与许可自检：8/8 PASS；无 wordfreq 运行时导入。
- 代码/数据状态：本地提交后打 `v1.42.0` 标签；GitHub push / Release 是否完成以仓库实际状态为准。

## 8. 诚实边界

- G6/G7 原创核心仍未 100%；义项/短语仍仅 649 条。
- 话题索引覆盖约 28%，功能词与通用词多无话题。
- 四套探针与 500 词 AI 模拟面板均为原创方向性自检/模拟，不是官方课标词表或真人研究。
- 主词库 IPA 来源为开放许可 + 人工校订，不宣称完全从零原创或绝对零法律风险。
- 11 档预设是原创可配置产品档，课标数字仅作量级参考，不是官方词表。
- AI 模拟审校全部标记 `synthetic=true`、`human_review=false`。