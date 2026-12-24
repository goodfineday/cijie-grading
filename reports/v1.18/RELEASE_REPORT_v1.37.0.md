# CiJie v1.37.0 发布报告

## 1. 交付内容

| 项目 | 结果 |
|---|---|
| 词条 / 词族 / 列 | 15,753 / 13,482 / 60 |
| 词频框架 | CiJie-Original-Frequency-1.4（不变） |
| 词频覆盖 | 15,753 / 15,753 = **100%**（corpus_measured 14,743 / supplemental_corpus 1,010 / morph 0 / missing 0） |
| 原创语料 | 65 篇、10,700 词（全部 ORIGINAL） |
| 默认库 CJI 均值 | 59.4（16.7–92.8） |
| 默认库学段 | **G1 400 / G2 400 / G3 1,689 / G4 1,712 / G5 2,360 / G6 3,698 / G7 5,494** |
| 默认库阶段 | S1 205 / S2 2,094 / S3 4,797 / S4 2,352 / S5 2,496 / S6 3,809 |
| clean-room 版 | CJI 均值 59.97；G1 400 / G2 400 / G3 1,623 / G4 1,668 / G5 2,342 / G6 3,719 / G7 5,601；r=0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.95%；IPA 全空 |
| 儿童池 | 800（tier 0 246 / tier 1 273 / tier 2 281） |
| 原创核心内容 | **9,292 条**（+51），总覆盖 **58.99%**；**G1/G2/G3/G4 均 100%**，G5 90.72%、G6 45.00%、G7 23.41% |
| 义项 / 短语 | 280 / 369，合计 649 条 |
| 迁移 v1.36→v1.37 | 171 词（1.09%）；G4→G6 42、G5→G6 124、G4→G5 3、G3↔G4 各 1；净变化 G4 −45、G5 −121、G6 +166 |
| 来源自检 | 8/8 PASS |
| 测试 | **275 项通过**（skipped 2） |
| 数据契约 | `dist_data/cijie-1.37.0/`，schema `cijie-data-contract-1.1` |

## 2. 本轮学段校准

- **补充词证据地板**：`evidence_band_floor()` 将 `frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词默认最低放入 G6；解决“单次观测 + 强收缩 → CJI 48 → 初中/高中”的误置。唯一儿童池豁免词 `sunroom` 留在 G2。
- **8 档原创可配置量级预设**（`SCHOOL_PRESETS`）：

| 预设 | 目标 | 学段来源 | 核心覆盖 |
|---|---:|---|---:|
| `primary_basic` | 500 | G1 400 + G2 100 | 100% |
| `primary_core` | 800 | G1 400 + G2 400 | 100% |
| `junior_basic` | 1,600 | G1+G2+G3 800 | 100% |
| `junior_core` | 1,800 | G1+G2+G3 1,000 | 100% |
| `senior_basic` | 3,000 | G1–G3+G4 511 | 100% |
| `senior_core` | 3,500 | G1–G3+G4 1,011 | 100% |
| `cet4_core` | 4,500 | G1–G4+G5 299 | 98.98% |
| `cet6_core` | 6,000 | G1–G4+G5 1,799 | 96.78% |

**注意**：目标是原创产品配置，用于近似对标中国英语学习常见阶段累计词汇量；不是官方课标原文，也不复制任何官方词表、教材目录或单元词表。

- **贡献度**：`primary_basic`/`primary_core`/`junior_basic`/`junior_core`/`senior_basic`/`senior_core` 六档核心覆盖均为 100%；`cet4_core` 4,500 词档 98.98%，`cet6_core` 6,000 词档 96.78%。

## 3. 词性更正与内容补齐

- 修正 14 个明显词性误判：`furnish→verb`、`cunning→adj`、`aglow→adj`、`bleat→verb`、`clatter→verb`、`jeer→verb`、`abrade/demote/rehire/resize/retool→verb`、`costar/prefab/mynah→noun`。
- 新增 51 条原创核心内容（`core_content_v137.py`）：G3 3 条 + G4 48 条；`audit_core_content.py` 0 问题；G1–G4 达到 100% 覆盖。
- `ai_editorial_review_v133.py`：核心 9,292 条 0 问题；义项/短语 649 条 41 条启发式提示（多为短语词头未逐字出现/不规则屈折）；低确定 5,762（36.58%）。

## 4. 诊断更新

- GAI 边界：±1 内 3,058（19.41%）、±2 内 6,150（39.04%）、±3 内 8,972（56.95%）；按学段 ±1：G1 105 / G2 129 / G3 524 / G4 542 / G5 627 / G6 738 / G7 393。
- 学段均值 CJI：G1 34.94 / G2 39.52 / G3 36.53 / G4 45.47 / G5 51.73 / G6 60.40 / G7 76.63。**G1→G2→G3 非严格递增**（G3 吸收 the/of/man 等高频功能词），**G3→G7 严格递增**；已在 `curriculum_alignment_v137.json` 如实披露。
- clean-room 敏感性：r 0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.95%；迁移 top10：G5→G6 139、G6→G7 120、G4→G5 119、G3→G4 68。
- 补充词敏感性（词频未变）：1,010 个 `own_modern_supplement`，相对 zipf=1.0 阶段变化 487（48.22%），中位 |ΔCJI| 12.2、最大 18.2。

## 5. 诚实边界

1,010 个补充词为短文本+强收缩（medium），抬至 G6 是保守默认而非实测难度；现代语料仅 53 篇/9,295 token；G5–G7 核心覆盖仍为 90.72%/45.00%/23.41%；义项/短语 649 条；G1→G2→G3 均值梯度非严格递增；GAI ±2 内 39.04%；高级词内控线 94.96%（below_min 6）；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## 6. 产物

- `dist/cijie_grading-1.37.0-py3-none-any.whl`
- `dist/cijie_grading-1.37.0.tar.gz`
- `dist/cijie-1.37.0-data-contract.zip`
- 新报告：`grade_migration_v136_to_v137.json`、`curriculum_alignment_v137.json`
- 刷新报告：`core_content_audit.json`/`clean_room_sensitivity_v133.json`/`gai_boundary_v132.json`/`ai_editorial_review_v133.json`/`provenance_v133.json`/`study_plan_v133.json`/`review_queue_v132.tsv` 等。