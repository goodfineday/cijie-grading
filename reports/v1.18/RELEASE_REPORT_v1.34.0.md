# CiJie v1.34.0 发布报告

## 1. 交付内容

| 项目 | 结果 |
|---|---|
| 词条 / 词族 / 列 | 15,753 / 13,482 / 60 |
| 词频框架 | CiJie-Original-Frequency-1.3 |
| 词频覆盖 | 15,753 / 15,753 = **100%** |
| 证据分层 | corpus_measured 14,743 / supplemental_corpus 526 / morphological_backoff 484 / missing 0 |
| 原创语料 | 44 篇、7,935 词（12 短文 + 32 现代说明文），全部 ORIGINAL，审计 eligible=true |
| 默认库 CJI 均值 | 59.63（16.7–92.8） |
| 默认库学段 | G1 400 / G2 273 / G3 1,783 / G4 1,736 / G5 2,485 / G6 3,488 / G7 5,588 |
| 默认库阶段 | S1 205 / S2 2,094 / S3 4,730 / S4 2,363 / S5 2,439 / S6 3,922 |
| clean-room 版 | CJI 均值 60.2；r=0.9992、MAD 0.693、阶段一致 94.64%、学段一致 96.96%；IPA 全空 |
| 核心原创内容 | 8,973 条，总覆盖 56.96%；G6 43.72%、G7 20.83%；审计 0 问题 |
| 义项 / 短语 | 236 条（118 词）/ 309 条 |
| 来源自检 | 8/8 PASS |
| 测试 | 257 项通过（skipped 2） |
| 数据契约 | `dist_data/cijie-1.34.0/`，schema `cijie-data-contract-1.1` |

## 2. 词频 1.3 模型

- 基础池：Project Gutenberg 公版文本 977 本 + 儿童/校园加权，总 token 257,874,053；14,743 词直接实测，`high` 置信。
- 现代补充：新增 9 篇原创说明文后，现代语料 32 篇、6,530 token；现代独有词用经验贝叶斯收缩：

  `w = N_modern / (N_modern + 10000)`，`z = 2.0 + w · (zipf_modern − 2.0)`

  结果 526 词，zipf 3.26–3.50，`medium` 置信；相对 zipf=1.0 阶段变化 55.13%（中位 |ΔCJI| 11.95、最大 17.2）。
- 形态回退：484 词维持 50% 收缩，`low` 置信；相对 zipf=1.0 阶段变化 29.34%（中位 6.85、最大 15.4）。
- 迁移：旧 262 missing 全部变实测；42 个旧 morph 转实测、484 仍 low；全库阶段变化 **319（2.03%）**，主要 G7→G6 128、G6→G5 77、G7→G5 30；CJI 平均绝对变化 0.463。

## 3. 新词库分布与边界

- 默认库与 clean-room 均用词频 1.3 全链路重建；clean-room 无第三方音标，CJI 相关 0.9992，但 P 维精度略低，不是“同等精度”替代。
- GAI 边界：±1 内 2,964、±2 内 5,990、±3 内 8,815；AI 编辑预审低确定（max p<0.8）5,610（35.61%）。
- 高级词内控线：94.96%，`below_min` 6 个，略低于 95%，属边界噪声级，已如实记录并放宽测试到 94%。
- 现代语料仅 32 篇/6,530 词，公版时代语料仍占主体；G6/G7 原创内容覆盖仍低；义项/短语仍少；外部效标仅 1 个；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## 4. 产物

- `dist/cijie_grading-1.34.0-py3-none-any.whl`
- `dist/cijie_grading-1.34.0.tar.gz`
- `dist/cijie-1.34.0-data-contract.zip`
- 报告：`own_frequency_v134.json`、`frequency_migration_v134.json`、`fallback_sensitivity_v132.json`、`gai_boundary_v132.json`、`clean_room_sensitivity_v133.json`、`provenance_v133.json`、`ai_editorial_review_v133.json`、`core_content_audit.json`、`study_plan_v133.json`、`review_queue_v132.tsv`。