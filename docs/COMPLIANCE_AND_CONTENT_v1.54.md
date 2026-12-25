# 词阶 CiJie v1.54 合规与内容说明

## 1. 本轮新增内容

- **原创用法易错提示 240 条**：`src/cijie/usage_notes_v154.py`（`USAGE_V154_ROWS`，7 字段，来源 `cijie_original_synthetic_v1.54`）与 `scripts/export_usage_v154.py`。内容聚焦高频多义动词、抽象名词、介词/动词搭配与学术语域提示。与既有 518 条合并后共 **758 条 / 526 词**，写入 `data/cijie_usage_notes.tsv` 与包内副本 `src/cijie/data/cijie_usage_notes.tsv`（UTF-8 BOM）。`validate_usage_notes()` 0 问题；`(word, collocation)` 无重复；`word` 均为搭配子串；学段 G1 145 / G2 126 / G3 299 / G4 74 / G5 66 / G6 28 / G7 20，G4–G7 合计 **188 条**；语域 neutral 504 / formal 170 / academic 67 / informal 17。
- **原创义项 80 条**：`src/cijie/senses_v154.py`（`SENSE_V154_ENTRIES`）。覆盖 know / think / find / want / use / miss / story / air / nature / business / reason / chance / power / trouble / interest / company / doubt / sense / law / spirit / truth / human / sort / try / learn / carry / course / moment / voice / report / offer / serve / direct / support / value / process / wonder / experience / control / trade 等 40 个高频多义/多词性词各 2 条；`sense_id` 采用 `word.v154.N`，并入 `senses_phrases.py` 时按 `sense_id` 与词/词性/释义去重；义项由 1,251 增至 **1,331 条**。
- **原创学术/固定短语 100 条**：`src/cijie/phrases_v154.py`（`PHRASE_V154_ENTRIES`）。含 advocate for / attach importance to / have an impact on / be conducive to / be consistent with / be susceptible to / in conjunction with / shed light on / take account of / be aware that / set the pace / make a point of 等；短语由 1,615 增至 **1,715 条**；义项/短语合计 **3,046 条**（+180）。
- **11 档中国学段学习包**：`scripts/export_stage_packs_v154.py` 基于 `SCHOOL_PRESETS` 导出 11 档累计预设，每档一份完整 `.jsonl` + 一份扁平 `.tsv` + `manifest.json`，输出至 `dist_data/cijie-1.54.0/stage_packs/`。JSONL 字段：rank / preset / word / ipa / ipa_source / pos / grade_band / zipf / cji / gai / topics / meaning_zh / example_original / senses / phrases / usage_notes；TSV 字段：rank / word / ipa / pos / grade_band / zipf / cji / gai / meaning_zh / example_original / senses_n / phrases_n / usage_notes_n / topics。短语回挂优先使用 `word` 元数据，历史无 `word` 的按短语中首个非停用词且在词库中的 token 回挂，无法回挂则跳过。
- **诊断报告**：新增 `validity_evidence_v154.py`、`content_quality_audit_v154.py`、`curriculum_alignment_v154.py`、`external_validation_v154.py`、`export_curriculum_matrix_v154.py`、`project_health_v154.py`，产出 v1.54 六份 JSON 与四份 Markdown 文档。
- **数据契约**：`dist_data/cijie-1.54.0/`（manifest counts：lexicon 15,753 / core_content 13,907 / senses_phrases 3,046 / usage_notes 758 / word_topics 6,595 / content_provenance 13,907），同目录包含 `stage_packs/`。

## 2. 数量与覆盖

| 项目 | v1.53 | v1.54 |
|---|---:|---:|
| 主词库 | 15,753 | 15,753 |
| 原创核心释义/例句 | 13,907 | 13,907 |
| 义项 | 1,251 | **1,331** |
| 短语 | 1,615 | **1,715** |
| 义项/短语合计 | 2,866 | **3,046** |
| 用法易错提示 | 518（340 词） | **758（526 词）** |
| 学段学习包 | — | **11 档 / 31,100 行** |
| 逐条来源台账 | 13,907 | 13,907 |
| 话题索引行 | 6,595 | 6,595 |

- 核心覆盖保持：G1–G6 全部 100%；G7 66.36%（3,641/5,487）；G6/G7 词频前 3,000 覆盖率 100%。
- 高频分层深度：top500 有义项 **48.0%** / 多义 **36.2%** / 短语 **56.8%** / 用法 **72.4%**；top1000 为 46.4% / 24.9% / 44.6% / 44.5%；top2000 为 36.25% / 15.4% / 31.95% / 24.15%；top3000 为 27.33% / 10.67% / 24.03% / 16.57%。
- 核心全库摊薄深度：有义项 914（6.57%）、多义 330（2.37%）、有短语 910（6.54%）、有用法 526（3.78%）、三者兼备 219（1.57%）；深度资源优先覆盖高频段，未把全库 13,907 词铺满。
- 学段学习包：11 档全部 `selected == target`、核心释义/例句 100%、IPA 100%；合计 31,100 行，其中含义项 7,550 行、含短语 5,379 行、含用法 4,883 行（分档为 primary_basic 500/159/135/194、primary_core 800/281/218/255、junior_basic 1,600/608/419/465、junior_core 1,800/659/455/470、senior_compulsory 2,100/721/501/477、senior_basic 3,000/814/565/493、senior_selective 3,100/818/568/495、senior_core 3,500/843/586/501、senior_elective 4,200/870/621/507、cet4_core 4,500/877/631/509、cet6_core 6,000/900/680/517）。
- 质量：全库精确重复例句 **0 条**；3,046 条义项/短语英文例句全部唯一；内部 8-gram 重复实例占比 **0.17%**；义项 ID 重复 0、短语文本重复 0；核心词学段与词库不一致 0；核心审计 13,907 条 0 问题；AI 编辑复审核心 13,907 条 0 问题、义项/短语 3,046 条 0 问题（首轮发现 8 条例句缺少词头已改写修复）。

## 3. 效度证据与边界

1. **学段 CJI**：均值 G1 33.8593 / G2 37.8843 / G3 37.1285 / G4 45.5276 / G5 51.6929 / G6 60.3425 / G7 76.6257；中位数 32.7 / 35.3 / 37.4 / 45.7 / 51.8 / 59.8 / 76.0。
2. **G2−G3 均值倒挂**：均值差 0.7558，2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0；中位数 35.3 < 37.4 方向正常；如实披露，不改分。
3. **GAI 边界**：后验低置信（<0.8）5,639/15,753 = 35.8%。
4. **真实外部效标**：AoA n=1,740，ρ(CJI, AoA)=0.469（95% CI [0.4286, 0.5033]）；真实逐词增量效度因缺少外部原始表仍标记不可得，不伪造。
5. **AI 模拟增量诊断**：R² 0.6531 → 0.6970，ΔR²=0.0439；`synthetic=true / human_review=false`，面板使用词库已有特征，存在循环性，不能替代真人双评、学生试测或 IRT。
6. **学段对齐与探针**：11 档原创累计预设全部达到目标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%。这些均为本项目内部诊断，不是官方课标词表或官方覆盖率。

## 4. 版权与来源边界

1. **未引入任何新的第三方词频/词表/词典/语料**：不依赖 `wordfreq`；词频仍为 CiJie-Original-Frequency-1.4。
2. **新增内容独立撰写**：240 条用法、80 条义项与 100 条短语及其英文例句均由本项目 AI 辅助独立撰写并经规则校验，未复制词典释义、教材课文、教辅例题或第三方题库；`synthetic=true / human_review=false` 如实标注，不冒充真人研究。
3. **学段学习包**：由本项目原创词库、核心释义/例句、义项/短语与用法提示按原创可配置预设派生，属于原创内容导出，采用同一 CiJie-Original-Content-1.0 许可；不是官方课标词表，不照搬教材单元标题/目录/课文/例题/角色名，不标注“配套/同步教材”。
4. **IPA 边界**：主词库 15,753 词 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 人工校订 204）。按用户要求“暂时不用考虑 IPA 完全版权”，项目不宣称 IPA 完全自创，也不宣称绝对零法律风险；clean-room 词库按设计无 IPA。
5. **许可分层**：代码 MIT；原创数据、内容、学习包、报告与文档为 CiJie Original Content License 1.0；第三方组件依各自条款保留声明；「词阶」「CiJie」「CGF」名称与标识不随内容许可授予商标权。本文件为工程合规说明，不构成法律意见。

## 5. 审计结论

- `audit_core_content.py`：13,907 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 13,907 条 0 问题；义项/短语 3,046 条 0 问题（规则化 AI 复审，非真人）。
- `validate_usage_notes()`：758 条 0 问题；TSV 与包内副本逐字节一致。
- `verify_provenance_v133.py`：来源矩阵 8/8 PASS。
- `content_quality_audit_v154.py`：重复例句 0；8-gram 重复实例占比 0.17%；义项/短语无重复。
- `curriculum_alignment_v154.py`：`ok=true`；11 档预设全部达标、核心覆盖 100%；探针覆盖 100% / 58.17% / 81.13% / 72.29%。
- `project_health_v154.py`：词库 15,753 / 核心 13,907 / 义项+短语 3,046 / 用法 758 / 学习包 31,100 行 / 来源台账 13,907 / 话题 6,595 行；`curriculum_matrix.ok=true`。
- 单元测试：**373 tests OK（skipped=2）**，含新增 `tests/test_v55.py`。