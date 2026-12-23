# 分级词库（v1.33 双版本）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲或商业词库复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.2**（公版文本聚合计数 + 原创语料；形态回退先验收缩 50%），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9992**、平均绝对差 **0.70 分**、阶段一致率 **94.64%**、学段一致率 **96.96%**（详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.2，zipf 标度）及来源 `own_profile / own_modern_supplement / own_morph_backoff / fallback_1`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium) / morphological_backoff(low) / missing(none)`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（105 词）。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 当前分布（v1.33 默认库）

- 阶段：S1 205 / S2 2,094 / S3 4,604 / S4 2,292 / S5 2,444 / S6 4,114；CJI 均值 **60.09**（16.7–92.8）。
- 学段：**G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,378 / G6 3,445 / G7 5,746**；累计 400 / 673 / 2,456 / 4,184 / 6,562 / 10,007 / 15,753。
- 词频证据：corpus_measured 14,743 / supplemental_corpus 222 / morphological_backoff 526 / missing 262（`zipf=1.0` 占位，G6 60 / G7 202）。
- 词频收缩敏感性：526 个形态回退词相对“回退 1.0”的阶段变化由 v1.32 的 50.95% 降至 **29.28%**（154/526），中位 |ΔCJI| 由 11.55 降至 **6.80**，最大 15.4。
- GAI 边界：到最近切点的距离中位 2.6、P25 1.2；±2 内 **5,950 词（37.8%）**，±1 内 2,967 词（18.8%）。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率（见数据契约 `gai_level_posterior` 字段）。

## 4. 原创内容

- 核心释义+例句：**8,973 条**，总覆盖 **56.96%**；分学段覆盖 G1 100% / G2 100% / G3 99.83% / G4 97.22% / G5 90.46% / G6 44.24% / G7 20.27%。
- 义项 **236 条（118 词）** + 短语 **309 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 8,973 条核心内容形式检查 0 问题（规则化 AI 预审，非真人）。
- 原创语料：12 篇原创短文 + 23 篇现代说明文（35 篇，约 4,240 词）。

## 5. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.33.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`。

## 6. 诚实边界

1. 526 个形态回退词仍是弱先验、262 个 missing 仍是占位；shrinkage 降低了误高估但未消灭不确定性。
2. 现代原创语料仅 23 篇/2,835 词元，公版时代语料仍占词频主体。
3. 核心内容覆盖未满：G3 缺 3、G4 缺 48、G5 缺 227、G6 缺 1,921、G7 缺 4,581；义项/短语只覆盖少量常用词。
4. GAI 边界密集：约 37.8% 词在切点 ±2 内；软概率只是不确定性表达，不提升标签绝对精度。
5. clean-room 版通过“无 IPA + 拼写估计”去除第三方音标依赖，但 P 维精度下降、约 5.36% 词阶段改变、3.04% 词学段改变；它不是“与 CMU 同等精度”的替代。
6. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
7. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.33.md`）。