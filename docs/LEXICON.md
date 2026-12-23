# 分级词库（v1.34 双版本）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。候选词由本项目按通用主题、学术层级与基础学习需求自拟，**未从教材单元词表、词典、考试大纲或商业词库复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.3**（公版文本聚合计数 + 44 篇原创语料；现代独有词经验贝叶斯收缩，形态回退词 50% 收缩），构建、评测、诊断与默认路径均**不调用 wordfreq**（v1.33 已删除 wordfreq 兼容代码）。

词库是**自动辅助预标注基础词库**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 覆盖并标 `curated_overrides_unreviewed`；**无全库真人复核**，不是官方大纲或人工词典。

## 1. 两个词库版本

| 版本 | 文件 | IPA | 适用场景 |
|---|---|---|---|
| 默认版 | `data/cijie_lexicon.tsv` | CMUdict + Misaki + 本项目规则，100% 覆盖（NOTICE 已声明） | 精度优先的词卡/小程序/教学材料 |
| **clean-room 版** | `data/cijie_lexicon_clean.tsv` | **空**（`ipa_source=clean_room_none`，不含任何第三方 IPA 字符串） | 希望发行链完全不涉第三方音标数据的场景 |

clean-room 版与默认版共享同一词表、词频、标注与 CGF-1.4 代码；P 维改用拼写估计器算分。两者的 CJI 相关 **r=0.9992**、平均绝对差 **0.693 分**、阶段一致率 **94.64%**、学段一致率 **96.96%**（详见 `reports/v1.18/clean_room_sensitivity_v133.json`）。clean 版是“零第三方音标依赖”的保守替代，精度略低于默认版。

## 2. 字段（60 列）

- `word` / `ipa` / `ipa_source`：词条与音标来源（默认版：CMUdict 14,609、拼写变体 37、Misaki 1,055、本项目形态 43、手写规则 9；clean 版全空）。
- `zipf` / `zipf_source`：自有词频（1.3，zipf 标度）及来源 `own_profile / own_modern_supplement / own_morph_backoff`。
- `frequency_evidence` / `zipf_confidence`：`corpus_measured(high) / supplemental_corpus(medium) / morphological_backoff(low)`；v1.34 起 `missing=0`。
- `pos` / `pos_secondary` / `register` / `concreteness` / `opacity`：自动标注候选及第二词性（105 词）。
- `stage_code` / `cji` / `cji_low` / `cji_high` / `confidence` / `evidence_ratio`：CGF-1.4 六阶结果与 Monte Carlo 区间。
- `gai` / `gai_ease` / `gai_missing` / `gai_margin` / `grade_band` / `level`：GAI-1.2 学段适配、切点距离、G1–G7 与 L1–L7。
- `l2_zh_load` / `theme` / `content_flag` / 词族与 lemma 字段 / 可审计元数据 / `review_status` 等。

## 3. 词频 1.3 模型与当前分布（v1.34）

- **基础池**：Project Gutenberg 公版文本 + 儿童/校园加权，总 token 257,874,053；14,743 词由聚合计数直接实测（`own_profile` / `corpus_measured` / `high`）。
- **现代补充通道**：新增 9 篇原创现代说明文（`mod_024`–`mod_032`）覆盖旧版全部 262 个 missing 词；现代语料 32 篇、6,530 token（不含基础池）；对现代独有词采用经验贝叶斯收缩：`MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000`，`w=N/(N+10000)`，`z=2.0+w·(zipf_modern−2.0)`。526 个 `own_modern_supplement` / `supplemental_corpus` / `medium`，zipf 范围 **3.26–3.50**。
- **形态回退**：484 个 `own_morph_backoff` / `morphological_backoff` / `low`，保持 50% 向 zipf=1.0 收缩；`missing=0`、`fallback_1` 已不存在。
- 覆盖：**15,753 / 15,753 = 100%**（`reports/v1.18/own_frequency_v134.json`）。
- 阶段（默认库）：S1 205 / S2 2,094 / S3 4,730 / S4 2,363 / S5 2,439 / S6 3,922；CJI 均值 **59.63**（16.7–92.8）。
- 学段（默认库）：**G1 400 / G2 273 / G3 1,783 / G4 1,736 / G5 2,485 / G6 3,488 / G7 5,588**；累计 400 / 673 / 2,456 / 4,192 / 6,677 / 10,165 / 15,753。
- clean-room 版：CJI 均值 **60.2**；阶段 S1 165 / S2 1,994 / S3 4,640 / S4 2,468 / S5 2,385 / S6 4,101；学段 G1 400 / G2 273 / G3 1,716 / G4 1,688 / G5 2,471 / G6 3,517 / G7 5,688。
- 迁移（v1.33→v1.34，`frequency_migration_v134.json`）：旧 262 missing 全部变为实测补充词；旧 526 morph 中 42 个转为实测补充、484 个仍 low；全库阶段变化 **319 / 15,753 = 2.03%**，主要迁移 G7→G6 128、G6→G5 77、G7→G5 30；CJI 平均绝对变化 0.463。
- 回退敏感性（`fallback_sensitivity_v132.json`）：`own_modern_supplement` n=526，相对 zipf=1.0 阶段变化 290（55.13%），中位 |ΔCJI| 11.95、最大 17.2；`own_morph_backoff` n=484，阶段变化 142（29.34%），中位 6.85、最大 15.4。前者是“占位→实测”的正常重估，说明 3.26–3.50 是带不确定性的中等证据，不等同于大池实测。
- GAI 边界（`gai_boundary_v132.json`）：±1 内 **2,964 词（18.8%）**、±2 内 **5,990 词（38.0%）**、±3 内 **8,815 词（56.0%）**；按学段 ±1：G1 106 / G2 89 / G3 558 / G4 555 / G5 648 / G6 629 / G7 379。运行时可用 `gai_level_posterior(gai, sigma=2.0)` 获取 L1–L7 软概率；AI 编辑预审显示 max p<0.8 的“低确定”词 **5,610（35.61%）**，平均熵 0.3463。

## 4. 原创内容与语料

- 核心释义+例句：**8,973 条**，总覆盖 **56.96%**；分学段覆盖 G1 400/400 / G2 273/273 / G3 1,780/1,783（99.83%）/ G4 1,680/1,736（96.77%）/ G5 2,151/2,485（86.56%）/ G6 1,525/3,488（43.72%）/ G7 1,164/5,588（20.83%）。
- 义项 **236 条（118 词）** + 短语 **309 条**；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` 对 8,973 条核心内容形式检查 0 问题（规则化 AI 预审，非真人；义项/短语 545 条有 33 条启发式提示，多为不规则屈折）。
- 原创语料：12 篇原创短文 + 32 篇现代说明文（**44 篇，7,935 词**，`manifest.tsv` 全部 `ORIGINAL`，`corpus_manifest_audit.py` eligible=true）。基础池快照仍为 35 篇，新增 9 篇走现代补充通道。

## 5. 数据契约与复现

- 稳定数据契约：`dist_data/cijie-1.34.0/`（`lexicon.jsonl`、`lexicon_clean.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.1`。
- 学习计划：`cijie.build_study_plan(rows, band=..., days=..., daily_new=...)` 输出原创 1/3/7/14/30 天间隔排程。
- 来源自检：`scripts/verify_provenance_v133.py`（8 项 PASS）与 `data/provenance_matrix.json`。

## 6. 诚实边界

1. 484 个形态回退词仍是弱先验（相对 zipf=1.0 阶段变化 29.34%）；526 个现代补充词是短文本实测 + 收缩估计（相对 zipf=1.0 阶段变化 55.13%），不是大池实测。
2. 现代原创语料共 32 篇、约 6,530 词（其中 9 篇新增用于补洞），公版时代语料仍占词频主体；现代词频估计的系统性不确定仍在。
3. 核心内容覆盖未满：G3 缺 3、G4 缺 56、G5 缺 334、G6 缺 1,963、G7 缺 4,424；义项/短语只覆盖少量常用词。
4. GAI 边界密集：约 38.0% 词在切点 ±2 内；软概率只是不确定性表达，不提升标签绝对精度。
5. clean-room 版通过“无 IPA + 拼写估计”去除第三方音标依赖，但 P 维精度下降、约 5.36% 词阶段改变、3.04% 词学段改变；它不是“与 CMU 同等精度”的替代。
6. 高级词占比内控线约 95%（v1.34 为 94.96%，below_min 6 个），属边界噪声范围，已如实记录。
7. 外部效标仍仅 Wang & Chen (2020) 一个；AI 模拟与规则预审不是真人验证；未做律师法律意见、软件著作权登记或商标注册。
8. 公共内容/词库可用于商业小程序，但“完全零法律风险”不是任何技术或文档能绝对保证的；上线前建议做一次正式法务核对与软著登记（材料清单见 `docs/IP_REGISTRATION_PACK_v1.34.md`）。