# 分级词库（v1.75）

> **v1.81 更新（2026-12-27）**：当前版本 `v1.81.0`；主词库 15,753 词冻结，用法 3,145 条、义项短语 4,535 条，全部保留 `example_zh` 原创译文；v1.81 新增 6 周旗舰课程与全库 23,433 条例句/译文 + 91 篇短文 lint 基线，修复 sock 译文 1 条并同步 data/src TSV，返修学习端 24 组共享语境且不改写冻结词库与既有总量。

> **v1.80 历史版本**：当前版本 `v1.80.0`；新增拼写错因诊断、中译英预检、错词本与离线应用打印支持，不改写冻结词库。

> **v1.78 历史版本**：当前版本 `v1.78.0`（1.78.0）；主词库 15,753 词冻结，用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；新增小升初衔接 300 词学习包（派生，不改写冻结词库）与离线学习应用。

> **v1.77 更新（2026-12-27）**：当前版本 `v1.77.0`（1.77.0）；主词库 15,753 词冻结，用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；新增三层教学目标与可审计词性覆盖层，不改写冻结词库。


> **v1.76 更新（2026-12-27）**：主词库 15,753 词与 CGF-1.4 / GAI-1.2 算法冻结；用法层 3,145 条 / 2,852 词；新增真实 G4/G5 40 个教学实词的 49 条义项与 68 条短语，义项短语 4,535 条，全部 `example_zh` 完整；新增教学有效目标口径与 G1–G7 学段带画像。

> **v1.75 历史版本**：义项/短语 **4,535 条（1,921 义项 + 2,614 短语）**，面向 `senior_core` 缺口新增 **40 个 G6/G7 高中核心实词的 61 条义项 + 74 条短语**，并为 30 个高中 G6/G7 词新增用法提示，用法层 **3,145 条 / 2,852 词**；`junior_core` 覆盖用法 100.0% / 义项 **53.94%** / 短语 **62.06%** / 话题 54.56%，缺口降至 **812 词**（三层完整 756 词 / 48.21%）；`senior_basic` 用法/义项/短语 85.83% / 38.90% / 43.53%，`senior_core` 78.23% / 34.40% / 38.60%；升级初中/高中双学段 40 词教师包与 AI 模拟端到端走查；全内容层来源台账 **23,524 行**；仍为 AI 辅助原创与模拟审校（`synthetic=true / human_review=false`），没有真实学生数据，不宣称绝对零法律风险。


**状态：15,753 词条 / 13,320 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲、商业词库或任何官方课标词表复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.4**（公版文本聚合计数 + 65 篇原创语料；现代独有词采用经验贝叶斯收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict / 拼写变体 / Misaki / 本项目规则，100% 覆盖 | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者 CJI 相关 r=0.9991、平均绝对差 0.69 分（p95=1.7，max=3.7）、阶段一致率 94.39%、学段一致率 96.92%（v1.40 重算；`reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：`cmudict_ipa` 14,609、`cmudict_spelling_variant` 37、`misaki_lexicon_ipa` 1,055、`cijie_manual_ipa` 52；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.4，zipf 标度）及来源 `own_profile` 14,743 / `own_modern_supplement` 1,010。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high)` 14,743 / `supplemental_corpus(medium)` 1,010；`morphological_backoff=0`、`missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `themes` / `content_flag` / `entry_type` / `word_family_id` / `lemma` / `pos_secondary` / `review_status` 等可审计元数据。

## 3. 学段校准与当前分布

- **G1/G2 儿童池**：800 词（G1 400 + G2 400）。tier -1 为 `EARLY_FUNCTION_WORDS` 高频功能词 122 词；tier 0/1 为原创儿童核心词；tier 2 为原创小学中段主题扩展词与 25 个基础语义词（含 `zero / first / second / colour / color / number`）；自动主题猜测降为 tier 3（`child_theme_diagnostic_only`），只用于诊断，不参与 G1/G2 选词。
- **低龄与高频词性修正**：v1.37 修正 14 个、v1.38 修正 15 个、v1.39 修正 37 个、v1.40 再修正 53 个明显词性误判；后续 v1.58/v1.59 又修复同形词与屈折词元数据。
- **补充词证据地板**：`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6**；`content_flag` 为 `none` 15,660 / `medium` 50 / `high` 43。
- **默认库学段**：**G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487**；累计 400 / 800 / 2,379 / 3,987 / 6,478 / 10,266 / 15,753。
- **六阶分布**：S1 192 / S2 2,041 / S3 4,822 / S4 2,393 / S5 2,498 / S6 3,807。
- **学段 CJI**：均值 G1 33.86 / G2 37.90 / G3 37.14 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63；中位数 G1 32.7 / G2 35.35 / G3 37.4 / G4 45.7 / G5 51.8 / G6 59.8 / G7 76.0。G2 均值略高于 G3（差约 0.76，bootstrap 95% CI 跨 0），中位数严格递增；该限制在 `VALIDITY_EVIDENCE_v1.62.md` 中如实披露。

## 4. 词频 1.4 模型

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，257,867,523 token；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：65 篇原创语料（12 短文 + 53 现代说明文）；现代语料约 9,295 token；对现代独有词采用经验贝叶斯收缩（`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`z=2.0+w·(zipf_modern−2.0)`）。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v135.json`）；补充词 zipf 范围 3.46–3.75，属中等证据，不是大池实测。
- 原始语料清单与审计见 `data/own_corpus/texts/`、`data/own_corpus/manifest.tsv` 与 `scripts/corpus_manifest_audit.py`。

## 5. 学段预设（v1.62 锚点优先）

`reports/v1.18/curriculum_alignment_v162.json` 给出 11 个累计预设的实际选词、画像与核心内容覆盖。**目标是产品配置，不是官方课标原文，也不复制任何官方词表/教材目录**。

**v1.62 选词方式**：
- `primary_basic` / `primary_core`（`selection_mode=child_first`）：按 G1→G2 `grade_rank` 截取 500 / 800（不变）。
- 初中及以上 9 档（`selection_mode=curriculum_priority`）：
  1. 锁定全部非敏感 G1+G2（800 词）；
  2. 先纳入该档的**原创学段锚点**（由项目原创探针词与现代主题词构成，按每档 CJI 上限过滤；锚点池中 G1/G2 词已锁定，不重复计数）；
  3. 剩余席位按 `priority = zipf + 0.10(base)/0.02(derived)/−0.50(inflected等) + 0.03(academic)` 从高到低补齐；移除旧版 22 话题统一 +0.65、base +0.20、种子 +10 与逐带固定配额；
  4. 输出顺序：G1→G2 在前，其余按 `priority` 降序、CJI 升序、词形排序。
- 每档锚点 CJI 上限：`junior_basic 55 / junior_core 80 / senior_compulsory 55 / senior_basic 65 / senior_selective 70 / senior_core 80 / senior_elective 60 / cet4_core 65 / cet6_core 85`。上限与锚点池均为本项目原创参数，用于把“绝对难度带”与“中国学段学习顺序”解耦。
- 旧策略可通过 `select_school_preset(rows, preset, policy="v1.59")` 复现，仅用于历史对照与兼容测试，不再是默认。

| 预设 | 累计目标 | 实际选词 | 学段来源 | 核心覆盖 | 锚点入选/池 | CJI 均值/中位 | 话题覆盖 |
|---|---:|---:|---|---:|---:|---:|---:|
| `primary_basic` 小学基础 | 500 | 500 | G1 400 + G2 100 | 100% | 0/0 | 34.59 / 32.9 | 49.40% |
| `primary_core` 小学核心 | 800 | 800 | G1 400 + G2 400 | 100% | 0/0 | 35.88 / 33.55 | 50.12% |
| `junior_basic` 初中基础 | 1,600 | 1,600 | G1–G2 + G3 581 + G4 99 + G5 97 + G6 23 | 100% | 142/160 | 38.19 / 36.5 | 43.13% |
| `junior_core` 初中核心 | 1,800 | 1,800 | G1–G2 + G3 699 + G4 125 + G5 125 + G6 44 + G7 7 | 100% | 159/160 | 38.80 / 36.7 | 42.56% |
| `senior_compulsory` 高中必修 | 2,100 | 2,100 | G1–G2 + G3 862 + G4 189 + G5 190 + G6 59 | 100% | 220/257 | 39.07 / 37.2 | 41.62% |
| `senior_basic` 高中基础 | 3,000 | 3,000 | G1–G2 + G3 1272 + G4 346 + G5 350 + G6 225 + G7 7 | 100% | 238/257 | 41.07 / 38.4 | 39.63% |
| `senior_selective` 高中选择性必修 | 3,100 | 3,100 | G1–G2 + G3 1299 + G4 360 + G5 367 + G6 258 + G7 16 | 100% | 244/257 | 41.46 / 38.7 | 39.81% |
| `senior_core` 高中核心 | 3,500 | 3,500 | G1–G2 + G3 1377 + G4 477 + G5 467 + G6 317 + G7 62 | 100% | 255/257 | 42.64 / 40.0 | 39.11% |
| `senior_elective` 高中选修提高 | 4,200 | 4,200 | G1–G2 + G3 1489 + G4 624 + G5 665 + G6 453 + G7 169 | 100% | 462/462 | 44.55 / 41.95 | 38.21% |
| `cet4_core` CET4 核心 | 4,500 | 4,500 | G1–G2 + G3 1512 + G4 717 + G5 756 + G6 496 + G7 219 | 100% | 462/462 | 45.16 / 42.7 | 37.84% |
| `cet6_core` CET6 核心 | 6,000 | 6,000 | G1–G2 + G3 1536 + G4 1156 + G5 1108 + G6 812 + G7 588 | 100% | 462/462 | 48.13 / 46.0 | 37.07% |

- 11 档 CJI 均值与中位数均严格递增（均值与中位数在 11 档累计预设上严格递增；学段带 G2/G3 均值倒挂另在 GRADE_ALIGNMENT 披露）；全部核心内容覆盖 100%；`primary/junior` 四档排除 high/medium 内容标记，`junior_basic` G7 为 0、`junior_core` G7 仅 7。
- 与旧版相比，初中核心进入 `ability / prepare / decide / useful / popular` 等高通用词，`niece` 等低频主题词不再挤占；`senior_core` 进入 `affect / argue / borrow / communicate / contribute / focus` 等。
- 探针（`primary` 225 / `junior` 153 / `senior` 212 / `senior_advanced` 231）在 v1.62 同时作为锚点来源与回归检查：`primary_core` 225/225=100%、`junior_core` 152/153=99.35%（唯一缺 `fear`，因 `content_flag=medium` 在小学/初中预设被过滤）、`senior_core` 212/212=100%、`cet6_core` 231/231=100%。**探针不是官方课标词表，也不是独立外部效度证据。**

## 6. 原创课程话题索引

`src/cijie/curriculum_topics.py` 将细主题归并为 18 个原创课程话题（17 个原有 + 学术探究）；`scripts/build_topic_index_v140.py` 生成 `data/cijie_word_topics.tsv`（列：`word / topic / topic_zh / topic_en`）。话题名与归并规则均为本项目自拟，不来自任何教材单元、课标附录或第三方词表。

- 规模：**9,314 条 word-topic，8,848 个词有至少 1 个话题（56.17%）**；多标签词可同时出现在多个话题。
- 诚实边界：话题索引只覆盖有主题线索的词；功能词、通用动词/形容词与高阶学术词可以没有话题标签；不是完整语义分类器。v1.65 新增精度覆盖（`curriculum_topics_v165.py`）修复 `badminton/cellist/costal/bonnet` 等明确误标并补充 `academic_inquiry`；98 条 AI 模拟教师金标准样本内三项 100%，不代表全库精确率。

## 7. 原创内容与语料

- 核心释义 + 英文例句 + 中文译文：**15,753 条**，覆盖 **100%**；G1–G7 各学段均 100%。v1.63 为每条英文例句补齐原创中文译文 `example_zh`（15,753/15,753，0 空），逐条来源台账 15,753 行，全部 `human_review=false`、`synthetic=true`。
- 义项 **1,921 条** + 短语 **2,614 条**，合计 **4,535 条**（全部含唯一中文译文）；用法易错层 **3,145 条 / 2,852 词**（v1.52–v1.75；`junior_core` 用法覆盖 **100.0%**，top2000 / top3000 / top5000 覆盖 **95.95% / 83.47% / 55.08%**，例句中文译文 `example_zh` 3,145/3,145）。
- 原创语料：12 篇原创短文 + 53 篇现代说明文（**65 篇，约 10,700 词**，`manifest.tsv` 全部 `ORIGINAL`）；原创分级短文 **91 篇**（G1–G7 每学段 13 篇，全部含中文译文与 2 道以上理解题）。
- 深度边界：义项与短语覆盖仍以高频段和初高中核心词为主（用法 3,145 条 / 2,852 词）；低频段与 CET 高阶段义项/短语仍偏薄，全库摊薄深度仍低。
- v1.75 AI 模拟教师全量审校：**23,524 条**（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91）逐条留痕，全部 `pass_rubric`（`synthetic=true / human_review=false`）；这不是真人审校或外部效度。

## 8. 数据契约与复现

- 主词库：`data/cijie_lexicon.tsv`；clean 版：`data/cijie_lexicon_clean.tsv`；包内副本：`src/cijie/data/`。
- 数据契约：`dist_data/cijie-1.76.0/`（8 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`）；学习包 11 档 / 31,100 行。
- 重建与导出：`scripts/rebuild_v175.py`（一键）、`scripts/export_usage_v171.py`、`scripts/export_senses_phrases_v167.py`、`scripts/build_topic_index_v140.py`、`scripts/export_data_contract_v140.py`、`scripts/export_stage_packs_v154.py`；报告见 `reports/v1.18/*_v175.json`（历史报告保留）。
- 许可与来源见根目录 `NOTICE`、`LICENSE`、`LICENSE-DOCS.md`、`docs/PROVENANCE.md`。

## v1.66 更新说明（2026-12-26）

- 版本 1.66.0；主词库 15,753 词不变；核心内容 `example_zh` 15,753 条全覆盖。
- 用法层 2,335 条 / 2,103 词（+200 条 top3000–5000），义项/短语 3,216 条（1,412 + 1,804），短文 63 篇，话题 8,830 行 / 8,413 词。
- AI 模拟审校 21,367 条，`synthetic=true / human_review=false`；词库 IPA 逐词来源保留，暂不作为完全自有版权阻塞项。

## v1.70 更新说明（2026-12-27）

- 版本 1.70.0；CGF-1.4 / GAI-1.2 与 15,753 词主词库冻结。
- 用法层 2,805 条 / 2,561 词（G4 393 / G5 447）；top2000/3000/5000 覆盖 95.00%/80.50%/50.76%。
- `teacher-pack` 教师产品包；11 档深度画像（junior_core 用法/义项/短语/话题 87.56%/38.11%/34.94%/54.56%）；junior_core 缺口队列 1,411/1,800 词（389 完整，21.61%）。
- 21,944 行全层来源台账；复核队列 high 0 / medium 403 / low 733；800 条模拟审校均分 4.9865。
- 没有真实学生数据、真人双评、伦理批准、律师意见或登记；IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.69 更新说明（2026-12-26）

- **版本**：1.69.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.69.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,656 行）。
- **用法层**：2,645 条 / 2,401 词（v1.69 新增 64 条原创用法，G4–G7 各 16 条）；top2000/3000/5000 覆盖 94.20% / 75.43% / 47.56%；例句与译文 100% 覆盖、0 重复；修正 `neighbourhood` 重复译文与繁体「兩万」。
- **核心定向修复**：`content_overrides_v169.py` 11 条（`batik` 人称错误 + 10 条 “The museum displays …” 模板化开头）；模板开头占比 6.10%→6.04%；核心仍 15,753 条且译文 100%。
- **话题索引**：`curriculum_topics_v169.py` 新增 104 个精选词标签 → 9,314 行 / 8,848 词（56.17%）。
- **短文与预教**：91 篇短文审计通过，专名排除后可识别率 99.58%；`passage_preteach_v169.tsv` 输出 263 行超学段词预教清单（G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0）。
- **CAT 原型**：`cat_v169.py` EAP + 最大 Fisher + SE 停时 + 25% 单题曝光上限；600 名模拟受测者 × 120 模拟题：平均 18.185 题、RMSE 0.3457（固定 20 题 0.4067）、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；`synthetic=true`，`calibration_gate.eligible=false`。
- **学习增益模拟**：`efficacy_v169.py` pre/post/delayed 分析 + 真实数据 attestation 护栏；240 名模拟学生：增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104），延时保持差 2.7716（d=0.5219）；真实队列未 attest 被拒绝（`ok=false`）；不是真实提分证据。
- **审校与队列**：`content_review_ledger_v169.tsv` 21,784 条全部 `pass_rubric`（synthetic=true / human_review=false）；800 条模拟审校均分 4.983、below4=0、精确一致率 0.9885；`content_remediation_queue_v169.tsv` 标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729）。
- **专家与治理**：`docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`（5 位 AI 模拟专家，综合 3.9/5，阶段 research_prototype_pre_pilot）；新增 4 份 AI 模拟法务/治理文档及 5 份 v1.69 登记/同意/律师简报/IP 包/AI 作者记录；均未提交、未生效。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；`junior_core` 独立留出 65.0%（52/80）短板未变；不宣称绝对零法律风险。

## v1.68 更新说明（2026-12-26）

- **版本**：1.68.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.68.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,302 行）。
- **用法层**：2,581 条 / 2,337 词（+54 源条目，净增 46 条 / 34 词）；top2000/3000/5000 覆盖 93.55% / 73.87% / 46.28%；例句与译文 100% 覆盖、0 重复。
- **短文**：91 篇（G1–G7 每学段 13 篇），7,843 词；专名 164 token 单列后可识别率 99.58%；`passage_quality_v168.json` passed=true，0 warning/problem。
- **义项/短语**：保持 3,295 条（1,452 义项 + 1,843 短语），本轮不硬凑新增。
- **审校与压力测试**：800 条分层规则审校（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）均分 4.9825、below4=0；1,000 模拟学生 × 120 题压力测试（含随意作答、缺失、DIF 注入）2PL 收敛、α=0.94、边际信度 0.9607、难度恢复 ρ=0.9929，`calibration_gate=false`；全部是 AI 模拟，不是真人证据。
- **治理材料**：新增 `docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、空白 500 行真人工作表；均未收集真人数据。
- **审计与留痕**：`quality_audit_v168.json` passed=true；`content_review_ledger_v168.tsv` 21,720 条全部 `pass_rubric`（synthetic=true / human_review=false）；独立留出 `junior_core` 仍为 65.0%（52/80）。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.67 更新说明（2026-12-26）

- 版本 1.67.0；主词库 15,753 词、学段分布与 IPA 来源不变；核心内容 15,753 条 `example_zh` 保持全覆盖。
- 用法层 2,535 条 / 2,303 词（+200 条 top2000 缺口）；义项/短语 3,295 条（1,452 + 1,843）；短文 77 篇；话题索引 9,166 行 / 8,744 词（55.51%）。
- AI 模拟审校 21,660 条，`synthetic=true / human_review=false`；新增效度自检为 `synthetic_demo`（30,000 条模拟作答），不是真人数据；词库 IPA 逐词来源保留，暂不作为完全自有版权阻塞项。

## v1.74 更新说明（2026-12-27）

- **版本**：1.74.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.74.0/`（31,100 行；含义项 10,307 / 短语 11,716 / 用法 22,973 行）。
- **义项与短语**：新增 `senses_phrases_v173.py` 及 A/B/C/D 四组（99 条义项 + 170 条短语，覆盖 85 个高频实词），全部含唯一原创中文译文；合计 **4,284 条（1,812 + 2,472）**，`duplicate_zh=0`。
- **junior_core 深度**：用法 100.0% / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；缺口 **1,084 词**（三层完整 **716 词 / 39.78%**；缺用法 0 / 缺义项 878 / 缺短语 751）；不使用 holdout 选词。
- **可交互 CAT 原型**：新增 `cat start/answer/status` CLI 与 `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>` 本地 API；题项参数为 CJI 映射的模拟值（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，不作高利害决策。
- **全层台账与审校**：**23,213 条**（核心 15,753 / 用法 3,085 / 义项短语 4,284 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.9835**（不是真人）；均 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；CAT 与学习增益模拟仍 `calibration_gate.eligible=false`；不宣称绝对零法律风险。

## v1.72 更新说明（2026-12-27）
- **版本**：1.72.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **义项/短语双扩容**：新增 `src/cijie/senses_phrases_v172.py` 及 A/B/C 三组（144 条义项 + 242 条短语，覆盖 121 个 `junior_core` 高频实词），全部含原创英文例句与唯一中文译文；合计 **3,884 条（1,662 义项 + 2,222 短语）**，`duplicate_zh=0`、缺译文 0。
- **junior_core 深度**：用法 100.0% / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%；缺口队列 **1,207 词**（三层完整 **593 词 / 32.94%**，缺用法 0 / 缺义项 963 / 缺短语 867）；只用预设成员 + 词频，不使用 holdout 选词。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.72.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 9,495 行 / 含短语 10,548 行）。
- **内容证据**：全内容层逐条来源/审校台账 **22,813 条**（核心 15,753 / 用法 3,085 / 义项短语 3,884 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.983**，全部 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；AI 模拟审校、教师意见与专家评审不冒充真人。

## v1.71 更新说明（2026-12-27）

- **版本**：1.71.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **用法层**：新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条（净增 280 条），合计 **3,085 条 / 2,822 词**；`junior_core` 1,800 词用法覆盖 **100.0%**（缺用法 0）。
- **义项/短语**：新增 `src/cijie/senses_phrases_v171.py` 66 条义项 + 143 条短语源条目（净增 129 条短语），合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部含唯一中文译文。
- **教师产品包**：新增自包含 A4 打印讲义 `print_pack.html`（内联 CSS、无外链/脚本/图片、HTML 转义），教师包共 7 个文件 + `manifest.json` + 确定性 ZIP。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.71.0/`（31,100 行；含义项 8,308 / 短语 8,901 / 用法 22,973 行），阶段包短语挂载与 SDK 一致。
- **内容证据**：全内容层来源/审校台账 **22,427 条**（核心 15,753 / 用法 3,085 / 义项短语 3,498 / 短文 91），未归因 0；AI 模拟审校均分 4.9855，全部为 `synthetic=true / human_review=false`。
- **缺口与边界**：`junior_core` 缺口队列 1,354 词（三层完整 446 词 / 24.78%；缺义项 1,084 / 缺短语 1,033 / 缺用法 0）；仍无真实学生数据、真人双评与法务登记。

- **v1.79**：主词库与冻结内容库不变；学习端新增 58 条独立补充义项/短语（`launch_depth_supplement_v179.tsv`），300 词样板义项与短语双层完整 300/300。
