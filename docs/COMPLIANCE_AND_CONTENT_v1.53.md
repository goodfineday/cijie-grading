# 词阶 CiJie v1.53 合规与内容说明

## 1. 本轮新增内容

- **原创用法易错提示 302 条**：`src/cijie/usage_notes_v153.py`（`USAGE_V153_ROWS`）。重点覆盖冠词、介词、情态动词、代词、连词、限定词等高频功能词，以及高频内容词与 23 条学术搭配；字段为 `word,pos,collocation,collocation_zh,l1_pitfall_zh,register,grade_band,example_original`，`grade_band` 按搭配中实词在词库中的最高学段自动计算。与 v1.52 的 216 条合并后共 **518 条 / 340 词**，写入 `data/cijie_usage_notes.tsv` 与包内副本 `src/cijie/data/cijie_usage_notes.tsv`（UTF-8 BOM）。`validate_usage_notes()` 0 问题；`(word, collocation)` 无重复；`word` 均为搭配子串；语域 neutral 338 / formal 135 / academic 32 / informal 13；学段 G1 122 / G2 83 / G3 172 / G4 47 / G5 51 / G6 23 / G7 20。
- **原创义项 80 条**：`src/cijie/senses_v153.py`（`SENSE_V153_ENTRIES`）。覆盖 little / man / school / part / heart / poor / next / sure / country / second / sight / body / number / sleep / found / saw / felt / used / while / off / through / under / over / down / up / out / each / few / far / half / door / water / time / way / back / home / end / name / world / word 等 40 个高频多义词各 2 条；`sense_id` 采用 `word.v153.N`，并入 `senses_phrases.py` 时按 `sense_id` 与词/词性/释义双重去重；本轮 3 条与既有义项键重复的条目已改写为不同义项，最终义项 **1,251 条**。
- **原创短语/固定表达 106 条**：`src/cijie/phrases_v153.py`（`PHRASE_V153_ENTRIES`）。补齐 a pair of / a piece of / a bit of / a few / a little / all the time / be fond of / on the way / at the age of / fall asleep / in space / on show / out of date / out of sight / out of work / so that / how about / why not / would like to / be used to / take a look / have a headache / to sum up / as well / compared with / keep in touch with / a great deal of / a variety of / a wide range of / be committed to / be exposed to / be subject to / have access to / have no choice but to / in honour of / in memory of / in no way / in order that / keep pace with / lost track of / not to mention / on the grounds of / out of the question / under pressure / what if 等缺失固定表达；短语由 1,509 增至 **1,615 条**。并入 `senses_phrases.py` 后按短语小写去重。
- **高频义项/短语合计**：由 2,680 增至 **2,866 条**（+186）。
- **诊断报告**：新增 `validity_evidence_v153.py`、`content_quality_audit_v153.py`、`curriculum_alignment_v153.py`、`external_validation_v153.py`、`export_curriculum_matrix_v153.py`、`project_health_v153.py`，产出 v1.53 五份 JSON 与四份 Markdown 文档。
- **数据契约**：`dist_data/cijie-1.53.0/`（manifest counts：lexicon 15,753 / core_content 13,907 / senses_phrases 2,866 / usage_notes 518 / word_topics 6,595 / content_provenance 13,907）。

## 2. 数量与覆盖

| 项目 | v1.52 | v1.53 |
|---|---:|---:|
| 主词库 | 15,753 | 15,753 |
| 原创核心释义/例句 | 13,907 | 13,907 |
| 义项 | 1,171 | **1,251** |
| 短语 | 1,509 | **1,615** |
| 义项/短语合计 | 2,680 | **2,866** |
| 用法易错提示 | 216（97 词） | **518（340 词）** |
| 逐条来源台账 | 13,907 | 13,907 |
| 话题索引行 | 6,595 | 6,595 |

- 核心覆盖保持：G1–G6 全部 100%；G7 66.36%（3,641/5,487）；G6/G7 词频前 3,000 覆盖率 100%。
- 高频分层深度：top500 有义项 **48.00%** / 多义 **30.80%** / 短语 **56.60%** / 用法 **51.20%**（v1.52 为 41.80% / 23.00% / 53.80% / 8.20%）；top1000 用法 6.00%→**27.60%**；top2000 用法 3.95%→**15.15%**；top3000 用法 2.87%→**10.53%**。
- 全库摊薄深度仍低：核心词有义项 913（6.57%）、多义 290（2.09%）、有短语 862（6.20%）、有用法 340（2.44%）；本轮优先把高频段做厚，未把全库 13,907 词都铺满。
- 学段均衡：用法层 G4–G7 由 52 条增至 **141 条**（G4 47 / G5 51 / G6 23 / G7 20），G1–G3 由 164 条增至 377 条；新增内容全部来自词库既有词，未改学段分布与算法。
- 质量：全库精确重复例句 **0 条**；内部 8-gram 重复实例占比 **0.17%**；义项 ID 重复 0、短语文本重复 0；核心词学段与词库不一致 0；核心审计 13,907 条 0 问题；AI 编辑复审核心 13,907 条 0 问题、义项/短语 2,866 条 0 问题。

## 3. 效度证据与边界（数字与 v1.52 保持同一口径）

1. **学段 CJI**：均值 G1 33.86 / G2 37.88 / G3 37.13 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63；中位数 32.7 / 35.3 / 37.4 / 45.7 / 51.8 / 59.8 / 76.0。
2. **G2−G3 均值倒挂**：均值差 0.7558，2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0；中位数 35.3 < 37.4 方向正常；如实披露，不改分。
3. **GAI 边界**：后验低置信（<0.8）5,639/15,753 = 35.8%。
4. **真实外部效标**：AoA n=1,740，ρ(CJI, AoA)=0.469（95% CI [0.4286, 0.5033]）；真实逐词增量效度因缺少外部原始表仍标记不可得，不伪造。
5. **AI 模拟增量诊断**：R² 0.6531 → 0.6970，ΔR²=0.0439；`synthetic=true / human_review=false`，面板使用词库已有特征，存在循环性，不能替代真人双评、学生试测或 IRT。
6. **学段对齐与探针**：11 档原创累计预设全部达到目标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%。这些均为本项目内部诊断，不是官方课标词表或官方覆盖率。

## 4. 版权与来源边界

1. **未引入任何新的第三方词频/词表/词典/语料**：不依赖 `wordfreq`；词频仍为 CiJie-Original-Frequency-1.4。
2. **新增内容独立撰写**：302 条用法、80 条义项与 106 条短语及其英文例句均由本项目 AI 辅助独立撰写并经规则校验，未复制词典释义、教材课文、教辅例题或第三方题库；`synthetic=true / human_review=false` 如实标注，不冒充真人研究。
3. **IPA 边界**：主词库 15,753 词 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 人工校订 204）。按用户要求“暂时不用考虑 IPA 完全版权”，项目不宣称 IPA 完全自创，也不宣称绝对零法律风险；clean-room 词库按设计无 IPA。
4. **教材红线**：不照搬教材单元标题、目录编排、课文、例题、角色名；不标注“配套/同步教材”。
5. **许可分层**：代码 MIT；原创数据、内容、报告与文档为 CiJie Original Content License 1.0；第三方组件依各自条款保留声明；「词阶」「CiJie」「CGF」名称与标识不随内容许可授予商标权。本文件为工程合规说明，不构成法律意见。

## 5. 审计结论

- `audit_core_content.py`：13,907 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 13,907 条 0 问题；义项/短语 2,866 条 0 问题（规则化 AI 复审，非真人）。
- `validate_usage_notes()`：518 条 0 问题。
- `verify_provenance_v133.py`：来源矩阵 8/8 PASS。
- `content_quality_audit_v153.py`：重复例句 0；8-gram 重复实例占比 0.17%；义项/短语无重复。
- `curriculum_alignment_v153.py`：`ok=true`；11 档预设全部达标、核心覆盖 100%；探针覆盖 100% / 58.17% / 81.13% / 72.29%。
- `project_health_v153.py`：词库 15,753 / 核心 13,907 / 义项+短语 2,866 / 用法 518 / 来源台账 13,907 / 话题 6,595 行。
- 单元测试：**363 tests OK（skipped=2）**，含新增 `tests/test_v54.py`。