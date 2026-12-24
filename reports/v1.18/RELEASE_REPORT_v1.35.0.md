# CiJie v1.35.0 发布报告

## 1. 交付内容

| 项目 | 结果 |
|---|---|
| 词条 / 词族 / 列 | 15,753 / 13,482 / 60 |
| 词频框架 | CiJie-Original-Frequency-1.4 |
| 词频覆盖 | 15,753 / 15,753 = **100%** |
| 证据分层 | corpus_measured 14,743 / supplemental_corpus 1,010 / morphological_backoff 0 / missing 0 |
| 词频置信 | high 14,743 / medium 1,010 / low 0 / none 0 |
| 原创语料 | 65 篇、10,700 词（12 短文 + 53 现代说明文），全部 ORIGINAL，审计 65/65 eligible=true |
| 默认库 CJI 均值 | 59.4（16.7–92.8） |
| 默认库学段 | G1 400 / G2 274 / G3 1,783 / G4 1,770 / G5 2,493 / G6 3,533 / G7 5,500 |
| 默认库阶段 | S1 205 / S2 2,094 / S3 4,797 / S4 2,352 / S5 2,496 / S6 3,809 |
| clean-room 版 | CJI 均值 59.97；r=0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.81%；IPA 全空 |
| 核心原创内容 | 9,236 条（+263），总覆盖 58.62%；G6 47.10%、G7 23.40%；审计 0 问题 |
| 义项 / 短语 | 280 条（+44）/ 369 条（+60），合计 649 条 |
| 来源自检 | 8/8 PASS |
| 测试 | 263 项通过（skipped 2） |
| 数据契约 | `dist_data/cijie-1.35.0/`，schema `cijie-data-contract-1.1` |

## 2. 词频 1.4 模型

- 基础池：Project Gutenberg 公版文本 977 本 + 儿童/校园加权，257,867,523 token；14,743 词直接实测，`high` 置信。
- 现代补充：新增 21 篇原创说明文后，现代语料 53 篇、9,295 token；现代独有词用经验贝叶斯收缩：

  `w = N_modern / (N_modern + 10000)`，`z = 2.0 + w · (zipf_modern − 2.0)`

  结果 1,010 词，zipf 3.46–3.75，`medium` 置信；相对 zipf=1.0 阶段变化 48.22%（中位 |ΔCJI| 12.2、最大 18.2）。
- 迁移：旧 484 个形态回退词全部转实测补充，`morphological_backoff=0`；全库阶段变化 **221（1.40%）**，主要 G7→G6 87、G6→G5 39、G5→G4 31；CJI 平均绝对变化 0.231。

## 3. 新词库分布与边界

- 默认库与 clean-room 均用词频 1.4 全链路重建；clean-room 无第三方音标，CJI 相关 0.9991，但 P 维精度略低，不是“同等精度”替代。
- GAI 边界：±1 内 3,061、±2 内 6,150、±3 内 8,972；AI 编辑预审低确定（max p<0.8）5,763（36.58%）。
- 高级词内控线：94.96%，`below_min` 6 个，略低于 95%，属边界噪声级，已如实记录。
- 现代语料仅 53 篇/9,295 token，公版时代语料仍占主体；1,010 个补充词多为单次出现 + 强收缩；G6/G7 原创内容覆盖 47.10%/23.40% 仍低；义项/短语仅 649 条；外部效标仅 1 个；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## 4. 产物

- `dist/cijie_grading-1.35.0-py3-none-any.whl`
- `dist/cijie_grading-1.35.0.tar.gz`
- `dist/cijie-1.35.0-data-contract.zip`
- 报告：`own_frequency_v135.json`、`frequency_migration_v135.json`、`fallback_sensitivity_v132.json`、`gai_boundary_v132.json`、`clean_room_sensitivity_v133.json`、`provenance_v133.json`、`ai_editorial_review_v133.json`、`core_content_audit.json`、`study_plan_v133.json`、`review_queue_v132.tsv`。