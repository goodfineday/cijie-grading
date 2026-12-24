# 分级词库（v1.36 双版本）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲或商业词库复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.4**（公版文本聚合计数 + 65 篇原创语料；现代独有词采用经验贝叶斯收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9991**、平均绝对差 **0.69 分**、阶段一致率 **94.36%**、学段一致率 **96.78%**（详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.4，zipf 标度）及来源 `own_profile / own_modern_supplement`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium)`；v1.35 起 `morphological_backoff=0`、`missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（123 词全部至少 2 条义项）。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 学段校准（v1.36）

- **G1/G2 儿童池**：`child_language.py` 修复 `Monday…Sunday`、`January…December` 大小写匹配，新增 19 个合资格词（`market` 仍在成人排除表保持排除）；`adv` 纳入儿童可接受词性，修复 `up` 等常用副词；新增 **107 个原创 3–4 年级主题扩展词**（`child_extension_v136.py`）。儿童池合计 **800**：tier 0 246 / tier 1 273 / tier 2 281。
- **均衡分配**：`_child_selection` 改为将候选池均分，G1=400、G2=400（v1.35 为 400/274）；tier 3 通用高频词仍不进入低龄带。
- **AI 模拟教师预审**：3 位模拟教师对 126 个新入池词（107 扩展 + 19 修复）投票，首轮 `cycling / skiing / subway` 仅 1/3 支持 G2，替换为 `shell / mail / lip`；复审 **126/126 通过**（3/3: 88，2/3: 38）。详见 `reports/v1.18/ai_teacher_review_v136.json`（synthetic，非真人）。
- **默认库学段**：**G1 400 / G2 400 / G3 1,689 / G4 1,757 / G5 2,481 / G6 3,532 / G7 5,494**；累计 400 / 800 / 2,489 / 4,246 / 6,727 / 10,259 / 15,753。
- **clean-room 学段**：G1 400 / G2 400 / G3 1,625 / G4 1,713 / G5 2,458 / G6 3,556 / G7 5,601。
- **迁移**（v1.35→v1.36，`grade_migration_v135_to_v136.json`）：15,753 词中 **143 词（0.91%）**变化；净变化 G2 +126、G3 −94、G4 −13、G5 −12、G6 −1、G7 −6；G1/G2 内部互换 17 词。

## 4. 词频 1.4 模型与当前分布

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，257,867,523 token；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：65 篇原创语料（12 短文 + 53 现代说明文）；现代语料 53 篇、9,295 token；总 token 257,876,818。对现代独有词采用经验贝叶斯收缩：`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`w=N/(N+10000)`，`z=2.0+w·(zipf_modern−2.0)`。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v135.json`）：`own_profile 14,743 / own_modern_supplement 1,010`，zipf 范围 **3.46–3.75**；`morphological_backoff 0`、`missing 0`、`fallback_1 0`。
- 阶段（默认库，v1.36 与 v1.35 相同）：S1 205 / S2 2,094 / S3 4,797 / S4 2,352 / S5 2,496 / S6 3,809；CJI 均值 **59.4**（16.7–92.8）。
- 回退敏感性（`fallback_sensitivity_v132.json`）：`own_modern_supplement` n=1,010，相对 zipf=1.0 阶段变化 487（48.22%），中位 |ΔCJI| 12.2、最大 18.2。该敏感度说明 1,010 个补充词绝大多数是短文本单次出现 + 强收缩，属于**中等证据**，不是大池实测。
- GAI 边界（`gai_boundary_v132.json`）：±1 内 **3,061 词（19.43%）**、±2 内 **6,150 词（39.04%）**、±3 内 **8,972 词（56.95%）**；按学段 ±1：G1 105 / G2 129 / G3 525 / G4 573 / G5 680 / G6 656 / G7 393。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率；AI 编辑预审显示低确定（max p<0.8）词 **5,763（36.58%）**，平均熵 0.3528。

## 5. 学段/课标阶段适配（原创可配置预设）

`reports/v1.18/curriculum_alignment_v136.json` 给出五个累计预设的实际选词与核心内容覆盖。**目标是产品配置，不是官方课标原文，也不复制任何官方词表/教材目录。**

| 预设 | 累计目标 | 实际选词 | 学段来源 | 核心内容覆盖 |
|---|---:|---:|---|---:|
| `primary_core` 小学核心 | 800 | 800 | G1 400 + G2 400 | 800 / 800 = **100%** |
| `junior_core` 初中核心 | 1,800 | 1,800 | G1 400 + G2 400 + G3 1,000 | 1,797 / 1,800 = **99.83%** |
| `senior_core` 高中核心 | 3,500 | 3,500 | G1 400 + G2 400 + G3 1,689 + G4 1,011 | 3,417 / 3,500 = **97.63%** |
| `cet4_core` CET4 核心 | 4,500 | 4,500 | G1–G4 + G5 254 | 4,360 / 4,500 = **96.89%** |
| `cet6_core` CET6 核心 | 6,000 | 6,000 | G1–G4 + G5 1,754 | 5,677 / 6,000 = **94.62%** |

预设按学段顺序截取累计前 N 词，并排除高/中内容敏感词（`primary_core`、`junior_core` 排除 high+medium；`senior_core` 排除 high；CET4/CET6 不排除）。

## 6. 原创内容与语料

- 核心释义+例句：**9,241 条**（v1.36 新增 5 条 G2 原创补齐：badminton / hamburger / toothbrush / toothpaste / volleyball），总覆盖 **58.66%**；分学段覆盖 G1 400/400（100%）/ G2 400/400（100%）/ G3 1,686/1,689（99.82%）/ G4 1,668/1,757（94.93%）/ G5 2,138/2,481（86.18%）/ G6 1,663/3,532（47.08%）/ G7 1,286/5,494（23.41%）。
- 义项 **280 条** + 短语 **369 条**，合计 **649 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 9,241 条核心内容形式检查 0 问题（规则化 AI 预审，非真人；649 条义项/短语有 41 条启发式提示，多为不规则屈折）。
- 原创语料：12 篇原创短文 + 53 篇现代说明文（**65 篇，10,700 词**，`manifest.tsv` 全部 `ORIGINAL`，`corpus_manifest_audit.py` eligible=true，n_docs=65）。

## 7. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.36.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`。

## 8. 诚实边界

1. **107 个扩展词 + 19 个大小写修复词是 AI 辅助整理 + AI 模拟教师预审的原创代理清单**，不是真人教师评定，也不是官方课标词表；学校正式使用前建议本地教师复核。
2. **1,010 个现代补充词是短文本实测 + 强收缩（medium）**，多为单次出现；这消除了“无实证”的状态，但不等于获得了稳定的大语料词频，单次出现的统计误差依然很大。
3. 现代原创语料共 53 篇、9,295 token，规模仍小；公版时代语料仍占词频主体（257,867,523 token），现代用法与新词的估计仍有系统误差。
4. 核心内容覆盖未满：G3 缺 3、G4 缺 89、G5 缺 343、G6 缺 1,869、G7 缺 4,208；义项/短语只覆盖少量常用词。
5. GAI 边界密集：约 39.04% 词在切点 ±2 内；软概率只表达不确定性，不提升标签绝对精度。
6. clean-room 版无第三方音标，但 P 维精度下降、约 5.64% 词阶段改变、3.22% 词学段改变；它不是“与 CMU 同等精度”的替代。
7. 高级词占比内控线 95%，v1.36 为 94.96%（below_min 6 个），属边界噪声级，已如实记录。
8. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
9. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.36.md`）。默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（clean 版无 IPA）。