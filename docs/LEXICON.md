# 分级词库（v1.38 双版本）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲或商业词库复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.4**（公版文本聚合计数 + 65 篇原创语料；现代独有词采用经验贝叶斯收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9991**、平均绝对差 **0.69 分**、阶段一致率 **94.38%**、学段一致率 **96.95%**（v1.38 重算；详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.4，zipf 标度）及来源 `own_profile / own_modern_supplement`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium)`；v1.35 起 `morphological_backoff=0`、`missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（123 词全部至少 2 条义项）。v1.37 修正 14 个、v1.38 再修正 15 个明显词性误判。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 学段校准（v1.38）

- **G1/G2 儿童池**：800（tier 0 246 / tier 1 273 / tier 2 281），由 `child_language.py` 的儿童适龄硬过滤 + 107 个原创 3–4 年级扩展词组成；修复星期/月份大小写匹配，`adv` 纳入儿童可接受词性，`market` 保持成人排除。
- **补充词证据地板**：`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6（大学基础）**；不再把 `quasar / zygote / gluon / alkene` 等 42 词放入初中、124 词放入高中；唯一儿童池豁免词为 `sunroom`（G2）。这是保守默认，不表示其真实难度已被实测。
- **默认库学段**：**G1 400 / G2 400 / G3 1,689 / G4 1,712 / G5 2,359 / G6 3,699 / G7 5,494**；累计 400 / 800 / 2,489 / 4,201 / 6,560 / 10,259 / 15,753。
- **clean-room 学段**：G1 400 / G2 400 / G3 1,623 / G4 1,667 / G5 2,344 / G6 3,718 / G7 5,601；CJI 均值 59.97。
- **迁移**（v1.37→v1.38，`grade_migration_v137_to_v138.json`）：15,753 词中 **6 词**变化（climate/frigate/intimate G5→G4，heal/oral G4→G5，dual G4→G6）；净变化 G4 0、G5 −1、G6 +1。

## 4. 词频 1.4 模型与当前分布

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，257,867,523 token；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：65 篇原创语料（12 短文 + 53 现代说明文）；现代语料 53 篇、9,295 token；总 token 257,876,818。对现代独有词采用经验贝叶斯收缩：`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`w=N/(N+10000)`，`z=2.0+w·(zipf_modern−2.0)`。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v135.json`）：`own_profile 14,743 / own_modern_supplement 1,010`，zipf 范围 **3.46–3.75**；`morphological_backoff 0`、`missing 0`、`fallback_1 0`。
- 阶段（默认库）：S1 205 / S2 2,094 / S3 4,799 / S4 2,350 / S5 2,496 / S6 3,809；CJI 均值 **59.4**，GAI 均值 **60.02**。
- 回退敏感性（`fallback_sensitivity_v132.json`）：`own_modern_supplement` n=1,010，相对 zipf=1.0 阶段变化 487（48.22%）；该敏感度说明 1,010 个补充词绝大多数是短文本单次出现 + 强收缩，属于**中等证据**，不是大池实测。
- GAI 边界（`gai_boundary_v132.json`）：±1 内 **3,054 词（19.39%）**、±2 内 **6,143 词（39.00%）**、±3 内 **8,969 词（56.94%）**；按学段 ±1：G1 105 / G2 129 / G3 524 / G4 541 / G5 623 / G6 739 / G7 393。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率；AI 编辑预审显示低确定（max p<0.8）词 **5,754（36.53%）**，平均熵 0.3527。

## 5. 学段/课标量级适配（8 档原创可配置预设）

`reports/v1.18/curriculum_alignment_v138.json` 给出 8 个累计预设的实际选词、画像与核心内容覆盖。**目标是产品配置，不是官方课标原文，也不复制任何官方词表/教材目录。**

| 预设 | 累计目标 | 实际选词 | 学段来源 | 核心内容覆盖 | 内容标记 |
|---|---:|---:|---|---:|---|
| `primary_basic` 小学基础 | 500 | 500 | G1 400 + G2 100 | 500 / 500 = **100%** | 全部 none |
| `primary_core` 小学核心 | 800 | 800 | G1 400 + G2 400 | 800 / 800 = **100%** | 全部 none |
| `junior_basic` 初中基础 | 1,600 | 1,600 | G1 400 + G2 400 + G3 800 | 1,600 / 1,600 = **100%** | 全部 none |
| `junior_core` 初中核心 | 1,800 | 1,800 | G1 400 + G2 400 + G3 1,000 | 1,800 / 1,800 = **100%** | 全部 none |
| `senior_basic` 高中基础 | 3,000 | 3,000 | G1–G3 + G4 511 | 3,000 / 3,000 = **100%** | 全部 none |
| `senior_core` 高中核心 | 3,500 | 3,500 | G1–G3 + G4 1,011 | 3,500 / 3,500 = **100%** | 全部 none |
| `cet4_core` CET4 核心 | 4,500 | 4,500 | G1–G4 非敏感 + G5 326 | 4,500 / 4,500 = **100%** | 全部 none |
| `cet6_core` CET6 核心 | 6,000 | 6,000 | G1–G4 非敏感 + G5 1,826 | 6,000 / 6,000 = **100%** | 全部 none |

预设按学段顺序截取累计前 N 词，**8 档全部排除 `high` 与 `medium` 内容敏感词**。同一学段内 v1.38 起按「非敏感优先 → level → GAI 从易到难」排序（`grade_rank=1` 为该带内最应先学的词），因此 `senior_core` 的 G4 增量优先取 explain / laughter / damage / outfit 等低 GAI 词，而不是 hovel 等生僻词。**已知边界**：G1→G2→G3 的均值梯度非严格递增（G3 吸收 the/of/man 等高频功能词，均值 36.53 低于 G2 39.52）；G3→G7 严格递增（36.53 → 45.47 → 51.73 → 60.40 → 76.63）。

## 6. 原创内容与语料

- 核心释义+例句：**9,511 条**（v1.38 新增 219 条 G5），总覆盖 **60.38%**；分学段覆盖 **G1 100% / G2 100% / G3 100% / G4 100% / G5 100%** / G6 45.01% / G7 23.41%。
- 义项 **280 条** + 短语 **369 条**，合计 **649 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 9,511 条核心内容形式检查 0 问题（规则化 AI 预审，非真人；649 条义项/短语有 41 条启发式提示，多为不规则屈折/短语词头未逐字出现）。
- 原创语料：12 篇原创短文 + 53 篇现代说明文（**65 篇，10,700 词**，`manifest.tsv` 全部 `ORIGINAL`，`corpus_manifest_audit.py` eligible=true，n_docs=65）。

## 7. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.38.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`。

## 8. 诚实边界

1. **107 个扩展词 + 19 个大小写修复词是 AI 辅助整理 + AI 模拟教师预审的原创代理清单**，不是真人教师评定，也不是官方课标词表；学校正式使用前建议本地教师复核。
2. **1,010 个现代补充词是短文本实测 + 强收缩（medium）**，多为单次出现；v1.37 将它们保守抬至 G6 及以上，避免进入学校学段，但这不等于真实难度已被实测。
3. 现代原创语料共 53 篇、9,295 token，规模仍小；公版时代语料仍占词频主体（257,867,523 token），现代用法与新词的估计仍有系统误差。
4. 核心内容未全量覆盖：G6 缺 2,034、G7 缺 4,208；义项/短语只覆盖少量常用词。G1–G5 与 8 档预设已 100%，但 G6/G7 未追求全量硬铺。
5. GAI 边界密集：约 39.00% 词在切点 ±2 内；软概率只表达不确定性，不提升标签绝对精度。
6. 学段均值梯度 G1→G2→G3 非严格递增（G3 吸收高频功能词）；G3→G7 严格递增。
7. clean-room 版无第三方音标，但 P 维精度下降、约 5.62% 词阶段改变、约 3.05% 词学段改变；它不是“与 CMU 同等精度”的替代。
8. 高级词占比内控线 95%，v1.37 为 94.96%（below_min 6 个），属边界噪声级，已如实记录。
9. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
10. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.38.md`）。默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（clean 版无 IPA）。