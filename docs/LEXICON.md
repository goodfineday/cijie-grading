# 分级词库（v1.40 双版本）

**状态：15,753 词条 / 13,413 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲、商业词库或任何官方课标词表复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.4**（公版文本聚合计数 + 65 篇原创语料；现代独有词采用经验贝叶斯收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9991**、平均绝对差 **0.69 分**（p95 = 1.7，max = 3.7）、阶段一致率 **94.39%**、学段一致率 **96.92%**（v1.40 重算；详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.4，zipf 标度）及来源 `own_profile / own_modern_supplement`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium)`；v1.35 起 `morphological_backoff=0`、`missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（123 词全部至少 2 条义项）。v1.37 修正 14 个、v1.38 修正 15 个、v1.39 修正 37 个、v1.40 再修正 53 个明显词性误判。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 学段校准（v1.40）

- **G1/G2 儿童池**：800（tier -1 功能词 122 / tier 0 240 / tier 1 272 / tier 2 含原创扩展与基础语义集）。tier -1 为 `EARLY_FUNCTION_WORDS` 高频功能词；tier 0/1 为原有儿童核心词；tier 2 为原创小学中段主题扩展词（v1.36 的 107 词 + v1.39 的 229 词）与 v1.40 新增 **9 个基础语义词**（`zero / first / second / third / fourth / fifth / colour / color / number`，`child_reasons` 含 `foundational_set`）；自动主题猜测降为 tier 3（`child_theme_diagnostic_only`），只用于诊断，不参与 G1/G2 选词。
- **低龄与高频词性修正**：v1.40 在 `pos_extra.py` `POS_OVERRIDES` 追加 **53 个**：39 个高频动词（`admit / advise / afford / assure / attend / beg / behold / belong / bless / bury / chase / depend / donate / earn / elect / excite / greet / inform / injure / insist / invite / invent / manage / mention / reduce / refuse / relax / remind / remove / repair / repeat / reveal / revise / select / solve / steal / suffer / warn / wrap`）与 14 个高频形容词（`calm / dead / exact / honest / loose / mad / narrow / rapid / rude / shy / solid / stupid / tight / wise`）。
- **补充词证据地板**：`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6（大学基础）**；唯一儿童池豁免词为 `sunroom`（G2）。这是保守默认，不表示其真实难度已被实测。
- **默认库学段**：**G1 400 / G2 400 / G3 1,624 / G4 1,750 / G5 2,377 / G6 3,702 / G7 5,500**；累计 400 / 800 / 2,424 / 4,174 / 6,551 / 10,253 / 15,753。
- **clean-room 学段**：G1 400 / G2 400 / G3 1,560 / G4 1,700 / G5 2,365 / G6 3,721 / G7 5,607；CJI 均值 60.00。
- **v1.40 变化**：G2 因 9 个基础语义词进入而挤出 9 个原 G2 词，且 53 个词性修正使少量词在 G3–G7 间重新归带；学段净变化为 G3 −6、G4 −8、G5 +12、G6 +1、G7 +1（相对 v1.39 的 1,630/1,758/2,365/3,701/5,499）。

## 4. 词频 1.4 模型与当前分布

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，257,867,523 token；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：65 篇原创语料（12 短文 + 53 现代说明文）；现代语料 53 篇、9,295 token；总 token 257,876,818。对现代独有词采用经验贝叶斯收缩：`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`w=N/(N+10000)`，`z=2.0+w·(zipf_modern−2.0)`。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v135.json`）：`own_profile 14,743 / own_modern_supplement 1,010`，zipf 范围 **3.46–3.75**；`morphological_backoff 0`、`missing 0`、`fallback_1 0`。
- 阶段（默认库）：S1 195 / S2 2,099 / S3 4,802 / S4 2,353 / S5 2,495 / S6 3,809；CJI 均值 **59.43**，GAI 均值 **60.05**。
- 回退敏感性（`fallback_sensitivity_v132.json`）：`own_modern_supplement` n=1,010，相对 zipf=1.0 阶段变化 48.22%；该敏感度说明 1,010 个补充词绝大多数是短文本单次出现 + 强收缩，属于**中等证据**，不是大池实测。
- GAI 边界（`gai_boundary_v132.json`）：±1 内 **3,053 词（19.38%）**、±2 内 **6,132 词（38.92%）**、±3 内 **8,973 词（56.96%）**；按学段 ±1：G1 89 / G2 104 / G3 541 / G4 558 / G5 627 / G6 741 / G7 393。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率；AI 编辑预审显示低确定（max p<0.8）词 **5,749（36.49%）**。

## 5. 学段/课标量级适配（11 档原创可配置预设）

`reports/v1.18/curriculum_alignment_v140.json` 给出 11 个累计预设的实际选词、画像与核心内容覆盖。**目标是产品配置，不是官方课标原文，也不复制任何官方词表/教材目录**；`reference` 字段只记录已核实的课标量级区间供参考。

**v1.40 选词方式**：
- `primary_basic` / `primary_core`（`selection_mode=child_first`）：按 G1→G2 `grade_rank` 截取 500 / 800。
- 初中及以上 8 档（`selection_mode=curriculum_priority`）：先锁定**全部非敏感 G1+G2（800）**，再从 G3–G5 非敏感词中按 `priority = zipf − 0.012×GAI` 从高到低补足，同分按 GAI 升序、zipf 降序、词形排序。`0.012` 使 GAI 相差 50 分约等价于 zipf 相差 0.6，避免只按频率选入生僻专业词，也避免只按难度选入低频词。

| 预设 | 累计目标 | 实际选词 | 学段来源 | 核心内容覆盖 | 内容标记 |
|---|---:|---:|---|---:|---|
| `primary_basic` 小学基础 | 500 | 500 | G1 400 + G2 100 | 500 / 500 = **100%** | 全部 none |
| `primary_core` 小学核心 | 800 | 800 | G1 400 + G2 400 | 800 / 800 = **100%** | 全部 none |
| `junior_basic` 初中基础 | 1,600 | 1,600 | G1–G2 + G3 678 + G4 75 + G5 47 | 1,600 / 1,600 = **100%** | 全部 none |
| `junior_core` 初中核心 | 1,800 | 1,800 | G1–G2 + G3 825 + G4 105 + G5 70 | 1,800 / 1,800 = **100%** | 全部 none |
| `senior_compulsory` 高中必修 | 2,100 | 2,100 | G1–G2 + G3 1,028 + G4 165 + G5 107 | 2,100 / 2,100 = **100%** | 全部 none |
| `senior_basic` 高中基础 | 3,000 | 3,000 | G1–G2 + G3 1,457 + G4 418 + G5 325 | 3,000 / 3,000 = **100%** | 全部 none |
| `senior_selective` 高中选择性必修 | 3,100 | 3,100 | G1–G2 + G3 1,496 + G4 452 + G5 352 | 3,100 / 3,100 = **100%** | 全部 none |
| `senior_core` 高中核心 | 3,500 | 3,500 | G1–G2 + G3 1,591 + G4 627 + G5 482 | 3,500 / 3,500 = **100%** | 全部 none |
| `senior_elective` 高中选修提高 | 4,200 | 4,200 | G1–G2 + G3 1,624 + G4 1,020 + G5 756 | 4,200 / 4,200 = **100%** | 全部 none |
| `cet4_core` CET4 核心 | 4,500 | 4,500 | G1–G2 + G3 1,624 + G4 1,215 + G5 861 | 4,500 / 4,500 = **100%** | 全部 none |
| `cet6_core` CET6 核心 | 6,000 | 6,000 | G1–G2 + G3 1,624 + G4 1,723 + G5 1,853 | 6,000 / 6,000 = **100%** | 全部 none |

**难度画像（CJI 均值 / 中位，GAI 均值 / 中位，zipf 均值，话题覆盖率）**：

| 预设 | CJI 均值 | CJI 中位 | GAI 均值 | GAI 中位 | zipf 均值 | 话题覆盖 |
|---|---:|---:|---:|---:|---:|---:|
| `primary_basic` 500 | 34.56 | 32.8 | 33.98 | 32.5 | 5.19 | 49.60% |
| `primary_core` 800 | 35.58 | 33.4 | 35.33 | 33.1 | 4.99 | 50.38% |
| `junior_basic` 1,600 | 36.69 | 35.1 | 36.47 | 34.95 | 5.00 | 42.50% |
| `junior_core` 1,800 | 37.03 | 35.5 | 36.87 | 35.3 | 4.95 | 41.83% |
| `senior_compulsory` 2,100 | 37.49 | 36.0 | 37.40 | 35.8 | 4.89 | 40.29% |
| `senior_basic` 3,000 | 39.29 | 38.0 | 39.45 | 38.2 | 4.70 | 37.70% |
| `senior_selective` 3,100 | 39.46 | 38.2 | 39.66 | 38.6 | 4.68 | 37.32% |
| `senior_core` 3,500 | 40.22 | 39.6 | 40.55 | 40.4 | 4.61 | 35.63% |
| `senior_elective` 4,200 | 41.42 | 41.5 | 41.96 | 42.4 | 4.48 | 32.62% |
| `cet4_core` 4,500 | 41.86 | 42.1 | 42.47 | 43.3 | 4.43 | 31.64% |
| `cet6_core` 6,000 | 43.81 | 44.9 | 44.66 | 45.9 | 4.15 | 27.53% |

**相邻档增量**（新增词 CJI 均值 / GAI 均值 / 核心覆盖）：`primary_basic→primary_core` +300（37.28 / 37.57 / 100%）；`→junior_basic` +800（37.80 / 37.62 / 100%）；`→junior_core` +200（39.76 / 40.02 / 100%）；`→senior_compulsory` +300（40.23 / 40.62 / 100%）；`→senior_basic` +900（43.48 / 44.21 / 100%）；`→senior_selective` +100（44.65 / 46.06 / 100%）；`→senior_core` +400（46.09 / 47.46 / 100%）；`→senior_elective` +700（47.46 / 49.01 / 100%）；`→cet4_core` +300（48.00 / 49.54 / 100%）；`→cet6_core` +1,500（49.65 / 51.23 / 100%）。

**v1.40 已消除预设层非单调**：11 档 CJI 均值与中位数全部严格递增；v1.39 的 `junior_basic 34.75 < primary_core 35.63` 问题已通过课程优先选词修正。

## 6. 学段难度画像与 G1/G2 细节

- 学段 CJI 均值：G1 33.86 / G2 37.31 / G3 37.02 / G4 45.47 / G5 51.72 / G6 60.40 / G7 76.63；中位数：G1 32.7 / G2 34.5 / G3 37.2 / G4 45.6 / G5 51.8 / G6 59.9 / G7 76.0。
- G1/G2 仍以儿童适龄为优先：G2 均值略高于 G3（37.31 vs 37.02），但中位数严格递增（34.5 < 37.2），G3→G7 均值与中位数均严格递增。这是“低龄词表先保适龄、后保均值”的设计取舍，已如实保留。
- 内容标记：全库 `none` 15,660 / `medium` 50 / `high` 43；11 档预设全部只含 `none`。

## 7. 原创课程话题索引（v1.40 新增，多标签）

`src/cijie/curriculum_topics.py` 把现有 40 个细主题归并为 **17 个原创课程话题**；`scripts/build_topic_index_v140.py` 生成 `data/cijie_word_topics.tsv`（列：`word / topic / topic_zh / topic_en`）。话题名与归并规则均为本项目自拟，不来自任何教材单元、课标附录或第三方词表。

- 规模：**4,589 条 word-topic，4,328 个词有至少 1 个话题（27.47%）**；多标签词可同时出现在多个话题（如 `water → food_health + nature_weather`，`teacher → school_learning + society_business`）。
- 话题计数（Top）：`society_business` 902、`science_math_tech` 522、`culture_history` 360、`food_health` 346、`body_sports` 302、`home_living` 274、`art_music` 257、`nature_weather` 248、`language_media` 229、`school_learning` 214、`travel_transport` 199、`emotion_character` 167、`animals_plants` 147、`geography_places` 125、`clothing_shopping` 123、`time_calendar` 96、`self_family` 78。
- 诚实边界：话题索引只覆盖有主题线索的词；功能词、通用动词/形容词与高阶学术词可以没有话题标签；不是完整语义分类器，只用于资料按话题选词与覆盖度诊断。

## 8. 原创 K12 覆盖探针（v1.40 新增，非官方词表）

`src/cijie/curriculum_probes.py` 内置 4 套**本项目独立挑选的常见基础词探针**，只作方向性自检，**不是官方课标词表，不能宣称“官方覆盖率”**。

| 探针 | 词数 | 在词库 | 在 G1–G5 | 对应预设 | 对应预设覆盖 |
|---|---:|---:|---:|---|---:|
| `primary` | 225 | 225 | 225（100%） | `primary_core` 800 | 212（**94.22%**） |
| `junior` | 153 | 153 | 136（88.89%） | `junior_core` 1,800 | 82（**53.59%**） |
| `senior`（常见高中词） | 212 | 212 | 182（85.85%） | `senior_core` 3,500 | 167（**78.77%**） |
| `senior_advanced`（超高中核心进阶词） | 231 | 231 | 133（57.58%） | `cet6_core` 6,000 | 133（**57.58%**） |

- `primary_core` 未覆盖的 13 个基础词：`eighteen / eighth / fifteen / fourteen / nineteen / ninth / pork / seventeen / seventh / sixteen / sixth / tenth / thirteen`（位于 G3–G5）。
- `senior_advanced` 的 133/231 覆盖说明：大量高阶学术词位于 G6/G7，超出 6,000 内部预设的 G1–G5 选词池；这是诚实边界，不用“把难词硬塞进高中”来刷覆盖率。

## 9. 原创内容与语料

- 核心释义+例句：**9,511 条**，总覆盖 **60.38%**；分学段覆盖 **G1 100% / G2 100% / G3 100% / G4 100% / G5 100%** / G6 45.06%（1,668/3,702）/ G7 23.49%（1,292/5,500）。
- 义项 **280 条** + 短语 **369 条**，合计 **649 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 9,511 条核心内容形式检查 0 问题（规则化 AI 预审，非真人；649 条义项/短语有 41 条启发式提示，多为不规则屈折/短语词头未逐字出现）；`review_queue_v132.py` 预审 **0 标记**（v1.40 将 `second` 例句缩短为 7 词以适配 G2 长度规则）。
- 原创语料：12 篇原创短文 + 53 篇现代说明文（**65 篇，10,700 词**，`manifest.tsv` 全部 `ORIGINAL`，`corpus_manifest_audit.py` eligible=true，n_docs=65）。

## 10. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.40.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`word_topics.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`；`lexicon.jsonl` / `lexicon_clean.jsonl` 每词新增 `topics` 数组字段（向后兼容）。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程；v1.40 示例 G5 30 天/每日 20 词 → 600 新词/1,900 复习事件。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`；`scripts/check_baseline.py` 全部基线检查通过（自有词频路径，无 wordfreq）。

## 11. 诚实边界

1. **基础语义集 9 词、122 个功能词、336 个扩展词与 4 套探针是 AI 辅助整理/独立自拟的原创代理清单**，不是真人教师评定，也不是官方课标词表；学校正式使用前建议本地教师复核。
2. **1,010 个现代补充词是短文本实测 + 强收缩（medium）**，多为单次出现；v1.37 起保守抬至 G6 及以上，避免进入学校学段，但这不等于真实难度已被实测。
3. 现代原创语料共 53 篇、9,295 token，规模仍小；公版时代语料仍占词频主体（257,867,523 token），现代用法与新词的估计仍有系统误差。
4. 核心内容未全量覆盖：G6 缺 2,034、G7 缺 4,208；义项/短语只覆盖少量常用词。G1–G5 与 11 档预设已 100%，但 G6/G7 未追求全量硬铺。
5. GAI 边界密集：约 38.92% 词在切点 ±2 内；软概率只表达不确定性，不提升标签绝对精度。
6. 学段层 CJI 均值 G1 33.86 < G2 37.31 > G3 37.02 < G4 45.47（G2 略高于 G3）；中位数 G1 32.7 < G2 34.5 < G3 37.2 < G4 45.6 < G5 51.8 < G6 59.9 < G7 76.0 严格递增；G3→G7 均值严格递增。预设层 11 档均值/中位均严格递增。
7. clean-room 版无第三方音标，但 P 维精度下降、约 5.61% 词阶段改变、约 3.08% 词学段改变；它不是“与 CMU 同等精度”的替代。
8. 话题索引仅覆盖 27.47% 词条；4 套探针是方向性自检，存在抽样与覆盖边界；`junior_core` 53.59%、`senior_core` 78.77%、`cet6_core` 对 senior_advanced 57.58%，不能把探针覆盖当作官方课标达成率。
9. 高级词占比内控线 95%，v1.40 约 94.96%（below_min 6 个），属边界噪声级，已如实记录。
10. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
11. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.40.md`）。默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（clean 版无 IPA）。