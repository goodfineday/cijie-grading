# 分级词库（v1.39 双版本）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲、商业词库或任何官方课标词表复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.4**（公版文本聚合计数 + 65 篇原创语料；现代独有词采用经验贝叶斯收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9991**、平均绝对差 **0.69 分**（p95 = 1.7，max = 3.7）、阶段一致率 **94.40%**、学段一致率 **96.93%**（v1.39 重算；详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.4，zipf 标度）及来源 `own_profile / own_modern_supplement`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium)`；v1.35 起 `morphological_backoff=0`、`missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（123 词全部至少 2 条义项）。v1.37 修正 14 个、v1.38 修正 15 个、v1.39 再修正 37 个明显词性误判。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 学段校准（v1.39）

- **G1/G2 儿童池**：800（tier -1 功能词 122 / tier 0 240 / tier 1 272 / tier 2 229）。tier -1 为 `EARLY_FUNCTION_WORDS` 高频功能词，tier 0/1 为原有儿童核心词，tier 2 为原创小学中段主题扩展词（v1.36 的 107 词 + v1.39 的 229 词，共 336 词）；自动主题猜测降为 tier 3（`child_theme_diagnostic_only`），只用于诊断，不参与 G1/G2 选词。
- **低龄词性修正**：v1.39 修正 37 个词（`only / talk / watch / play / please / study / bare / brave / bright / cruel / polite / pretty / quiet / rough / sharp / dry / boil / blow / climb / dirty / loud` 等 G1/G2 高频词，以及 `alight / thence / incline` 三个边界词）；`autolabel.guess_pos()` 中 `POS_OVERRIDES` 改为最高优先，避免被 curated 规则遮蔽。
- **补充词证据地板**：`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6（大学基础）**；唯一儿童池豁免词为 `sunroom`（G2）。这是保守默认，不表示其真实难度已被实测。
- **默认库学段**：**G1 400 / G2 400 / G3 1,630 / G4 1,758 / G5 2,365 / G6 3,701 / G7 5,499**；累计 400 / 800 / 2,430 / 4,188 / 6,553 / 10,254 / 15,753。
- **clean-room 学段**：G1 400 / G2 400 / G3 1,563 / G4 1,711 / G5 2,353 / G6 3,720 / G7 5,606；CJI 均值 59.98。
- **迁移**（v1.38→v1.39，`grade_migration_v138_to_v139.json`）：15,753 词中 **436 词（2.77%）**变化；净变化 G3 −59、G4 +46、G5 +6、G6 +2、G7 +5。主因是 G1/G2 改用高频功能词 + 显式儿童清单（不再使用自动主题猜测）以及 37 个词性修正。

## 4. 词频 1.4 模型与当前分布

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，257,867,523 token；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：65 篇原创语料（12 短文 + 53 现代说明文）；现代语料 53 篇、9,295 token；总 token 257,876,818。对现代独有词采用经验贝叶斯收缩：`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`w=N/(N+10000)`，`z=2.0+w·(zipf_modern−2.0)`。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v135.json`）：`own_profile 14,743 / own_modern_supplement 1,010`，zipf 范围 **3.46–3.75**；`morphological_backoff 0`、`missing 0`、`fallback_1 0`。
- 阶段（默认库）：S1 198 / S2 2,099 / S3 4,800 / S4 2,352 / S5 2,495 / S6 3,809；CJI 均值 **59.41**，GAI 均值 **60.03**。
- 回退敏感性（`fallback_sensitivity_v132.json`）：`own_modern_supplement` n=1,010，相对 zipf=1.0 阶段变化约 48%；该敏感度说明 1,010 个补充词绝大多数是短文本单次出现 + 强收缩，属于**中等证据**，不是大池实测。
- GAI 边界（`gai_boundary_v132.json`）：±1 内 **3,053 词（19.38%）**、±2 内 **6,142 词（38.99%）**、±3 内 **8,969 词（56.94%）**；按学段 ±1：G1 89 / G2 108 / G3 540 / G4 557 / G5 625 / G6 741 / G7 393。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率；AI 编辑预审显示低确定（max p<0.8）词 **5,760（36.56%）**。

## 5. 学段/课标量级适配（11 档原创可配置预设）

`reports/v1.18/curriculum_alignment_v139.json` 给出 11 个累计预设的实际选词、画像与核心内容覆盖。**目标是产品配置，不是官方课标原文，也不复制任何官方词表/教材目录**；`reference` 字段只记录已核实的课标量级区间供参考。

| 预设 | 累计目标 | 实际选词 | 学段来源 | 核心内容覆盖 | 内容标记 |
|---|---:|---:|---|---:|---|
| `primary_basic` 小学基础 | 500 | 500 | G1 400 + G2 100 | 500 / 500 = **100%** | 全部 none |
| `primary_core` 小学核心 | 800 | 800 | G1 400 + G2 400 | 800 / 800 = **100%** | 全部 none |
| `junior_basic` 初中基础 | 1,600 | 1,600 | G1–G2 + G3 800 | 1,600 / 1,600 = **100%** | 全部 none |
| `junior_core` 初中核心 | 1,800 | 1,800 | G1–G2 + G3 1,000 | 1,800 / 1,800 = **100%** | 全部 none |
| `senior_compulsory` 高中必修 | 2,100 | 2,100 | G1–G2 + G3 1,300 | 2,100 / 2,100 = **100%** | 全部 none |
| `senior_basic` 高中基础 | 3,000 | 3,000 | G1–G3 + G4 570 | 3,000 / 3,000 = **100%** | 全部 none |
| `senior_selective` 高中选择性必修 | 3,100 | 3,100 | G1–G3 + G4 670 | 3,100 / 3,100 = **100%** | 全部 none |
| `senior_core` 高中核心 | 3,500 | 3,500 | G1–G3 + G4 1,070 | 3,500 / 3,500 = **100%** | 全部 none |
| `senior_elective` 高中选修提高 | 4,200 | 4,200 | G1–G3 + G4 1,731 + G5 39 | 4,200 / 4,200 = **100%** | 全部 none |
| `cet4_core` CET4 核心 | 4,500 | 4,500 | G1–G4 非敏感 + G5 339 | 4,500 / 4,500 = **100%** | 全部 none |
| `cet6_core` CET6 核心 | 6,000 | 6,000 | G1–G4 非敏感 + G5 1,839 | 6,000 / 6,000 = **100%** | 全部 none |

预设按学段顺序截取累计前 N 词，**11 档全部排除 `high` 与 `medium` 内容敏感词**。同一学段内按「非敏感优先 → level → GAI 从易到难」排序（`grade_rank=1` 为该带内最应先学的词）。

**难度画像（CJI 均值 / 中位，GAI 均值 / 中位）**：

| 预设 | CJI 均值 | CJI 中位 | GAI 均值 | GAI 中位 | zipf 均值 |
|---|---:|---:|---:|---:|---:|
| `primary_basic` 500 | 34.56 | 32.8 | 33.98 | 32.5 | 5.19 |
| `primary_core` 800 | 35.63 | 33.4 | 35.37 | 33.1 | 4.98 |
| `junior_basic` 1,600 | 34.75 | 34.0 | 34.57 | 33.9 | 4.86 |
| `junior_core` 1,800 | 35.09 | 34.4 | 34.94 | 34.4 | 4.84 |
| `senior_compulsory` 2,100 | 35.74 | 35.2 | 35.73 | 35.2 | 4.79 |
| `senior_basic` 3,000 | 37.84 | 37.85 | 38.14 | 38.1 | 4.59 |
| `senior_selective` 3,100 | 38.06 | 38.2 | 38.38 | 38.4 | 4.57 |
| `senior_core` 3,500 | 38.92 | 39.5 | 39.34 | 40.3 | 4.49 |
| `senior_elective` 4,200 | 40.39 | 41.4 | 40.93 | 42.4 | 4.35 |
| `cet4_core` 4,500 | 40.98 | 42.1 | 41.57 | 43.2 | 4.30 |
| `cet6_core` 6,000 | 43.66 | 44.9 | 44.49 | 45.9 | 4.10 |

**相邻档增量**（新增词 CJI 均值 / GAI 均值 / 核心覆盖）：`primary_basic→primary_core` +300（37.40 / 37.67 / 100%）；`→junior_basic` +800（33.87 / 33.77 / 100%）；`→junior_core` +200（37.77 / 37.92 / 100%）；`→senior_compulsory` +300（39.67 / 40.44 / 100%）；`→senior_basic` +900（42.74 / 43.76 / 100%）；`→senior_selective` +100（44.62 / 45.69 / 100%）；`→senior_core` +400（45.60 / 46.73 / 100%）；`→senior_elective` +700（47.72 / 48.88 / 100%）；`→cet4_core` +300（49.24 / 50.61 / 100%）；`→cet6_core` +1,500（51.69 / 53.26 / 100%）。

**已知边界**：预设累计均值并非严格单调（`junior_basic` 34.75 低于 `primary_core` 35.63，因为 G3 带吸收了高频功能词与低难度词），中位数总体递增；学段层面 G1→G2→G3 均值也非严格递增（G2 37.40 > G3 36.96，中位数 G1 32.7 / G2 34.4 / G3 37.1 严格递增，G3→G7 严格递增）。该现象由低龄段功能词优先导致的带内构成差异造成，已如实记录，不通过人为调整阈值掩盖。

## 6. 原创内容与语料

- 核心释义+例句：**9,511 条**，总覆盖 **60.38%**；分学段覆盖 **G1 100% / G2 100% / G3 100% / G4 100% / G5 100%** / G6 45.04%（1,667/3,701）/ G7 23.48%（1,291/5,499）。
- 义项 **280 条** + 短语 **369 条**，合计 **649 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 9,511 条核心内容形式检查 0 问题（规则化 AI 预审，非真人；649 条义项/短语有 41 条启发式提示，多为不规则屈折/短语词头未逐字出现）。
- 原创语料：12 篇原创短文 + 53 篇现代说明文（**65 篇，10,700 词**，`manifest.tsv` 全部 `ORIGINAL`，`corpus_manifest_audit.py` eligible=true，n_docs=65）。

## 7. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.39.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程；v1.39 示例 G5 30 天/每日 20 词 → 600 新词/1,900 复习事件。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`。

## 8. 诚实边界

1. **229 个扩展词 + 122 个功能词是 AI 辅助整理 + AI 模拟审校的原创代理清单**，不是真人教师评定，也不是官方课标词表；学校正式使用前建议本地教师复核。
2. **1,010 个现代补充词是短文本实测 + 强收缩（medium）**，多为单次出现；v1.37 起保守抬至 G6 及以上，避免进入学校学段，但这不等于真实难度已被实测。
3. 现代原创语料共 53 篇、9,295 token，规模仍小；公版时代语料仍占词频主体（257,867,523 token），现代用法与新词的估计仍有系统误差。
4. 核心内容未全量覆盖：G6 缺 2,034、G7 缺 4,208；义项/短语只覆盖少量常用词。G1–G5 与 11 档预设已 100%，但 G6/G7 未追求全量硬铺。
5. GAI 边界密集：约 38.99% 词在切点 ±2 内；软概率只表达不确定性，不提升标签绝对精度。
6. 学段均值梯度 G1→G2→G3 非严格递增（G2 37.40 > G3 36.96；中位数严格递增）；G3→G7 严格递增；11 档预设累计均值也非严格单调（见 §5）。
7. clean-room 版无第三方音标，但 P 维精度下降、约 5.60% 词阶段改变、约 3.07% 词学段改变；它不是“与 CMU 同等精度”的替代。
8. 高级词占比内控线 95%，v1.39 为 94.96%（below_min 6 个），属边界噪声级，已如实记录。
9. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
10. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.39.md`）。默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（clean 版无 IPA）。