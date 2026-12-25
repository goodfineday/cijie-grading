# 词阶 CiJie v1.52 合规与内容说明

## 1. 本轮新增内容

- **原创义项 100 条**：`src/cijie/senses_v152.py`（`SENSE_V152_ENTRIES`）。覆盖 21 个原本无义项词（see/come/go/put/give/need/fish/day/night/room/family/mother/father/child/life/people/sun/moon/same/young/quiet）各 2 条、25 个已有词补义项、15 个高频动词各 2 条；`sense_id` 采用 `word.v152.N`，并入 `senses_phrases.py` 后按 `sense_id`、词+词性+释义双重去重。
- **原创短语/搭配 215 条**：`src/cijie/phrases_v152.py`（`PHRASE_V152_ENTRIES`）。既有 1,294 条已基本覆盖动词短语与介词短语，本轮按缺口补充 G1–G3 日常搭配（go shopping / have breakfast / take a photo / make the bed / be afraid of 等）与 G4–G6 学术搭配（take part / take measures / make the most of / be capable of / thanks to / so that / too...to 等）；并入后按短语小写去重，并核对例句唯一性。
- **用法易错层 216 条**：`src/cijie/usage_notes.py`、`data/cijie_usage_notes.tsv` 与包内副本 `src/cijie/data/cijie_usage_notes.tsv`。字段为 `word,pos,collocation,collocation_zh,l1_pitfall_zh,register,grade_band,example_original`，覆盖 97 个高频词；语域 neutral 73 / formal 123 / informal 11 / academic 9；学段按搭配各词最高学段标注（G1 49 / G2 47 / G3 68 / G4 20 / G5 20 / G6 6 / G7 6）。`validate_usage_notes()` 返回 0 问题。
- **逐条来源台账**：`scripts/export_provenance_v152.py` 生成 `data/cijie_core_provenance.tsv`（13,907 行 / 13,907 唯一词 / 核心覆盖 100%），逐条记录来源模块、批次版本、来源类型、AI 辅助标记、人工审读状态与许可。
- **科学效度证据**：`scripts/validity_evidence_v152.py` 生成 `reports/v1.18/validity_evidence_v152.json` 与 `docs/VALIDITY_EVIDENCE_v1.52.md`，覆盖学段 CJI 分布、G2−G3 均值差 bootstrap 区间、GAI 后验低置信比例、高频分层深度、低频尾部、真实 AoA 聚合效标与 AI 模拟增量诊断边界。
- **许可分界**：新增 `LICENSE-CONTENT.md`，明确代码（MIT）与原创内容（CiJie Original Content License 1.0）分界，单列第三方 IPA 边界、商标/软著另办与非法律意见声明；更新 `LICENSE-DOCS.md` 覆盖 v1.52 新数据与源模块。

## 2. 数量与覆盖

| 项目 | v1.51 | v1.52 |
|---|---:|---:|
| 主词库 | 15,753 | 15,753 |
| 原创核心释义/例句 | 13,907 | 13,907 |
| 义项 | 1,071 | **1,171** |
| 短语 | 1,294 | **1,509** |
| 义项/短语合计 | 2,365 | **2,680** |
| 用法易错提示 | — | **216**（97 词） |
| 逐条来源台账 | — | **13,907**（100%） |
| 话题索引行 | 6,595 | 6,595 |

- 核心覆盖保持：G1–G6 全部 100%；G7 66.36%（3,641/5,487）。词频前 1,000–3,000 覆盖率保持 100%。
- 高频分层深度：top500 有义项 41.80% / 多义 23.00% / 短语 53.80% / 用法 8.20%；top1000 43.30% / 17.60% / 41.50% / 6.00%；top2000 34.65% / 11.45% / 29.40% / 3.95%；top3000 26.27% / 8.03% / 22.07% / 2.87%。
- 全库摊薄深度仍低：核心词有义项 882（6.34%）、多义 251（1.80%）、有短语 821（5.90%）、有用法 97（0.70%）；顶部频段明显更厚，但尚未达到词典级深度。
- 低频尾部：核心 zipf<2.5 有 1,282 条（9.22%），其中 G6 核心 zipf<2.5 占 24.03%；核心 zipf 中位数 3.46。
- 质量：内部 8-gram 重复实例占比 0.17%；义项 ID 与短语文本无重复；全库精确重复例句 0 条；核心词学段与词库不一致 0 条。

## 3. 效度证据与边界

1. **学段 CJI**：均值 G1 33.86 / G2 37.88 / G3 37.13 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63；中位数 32.7 / 35.3 / 37.4 / 45.7 / 51.8 / 59.8 / 76.0。
2. **G2−G3 均值倒挂**：均值差 0.7558，2,000 次 bootstrap 95% CI 为 [-0.1425, 1.7274]（跨 0）；中位数方向正常（35.3 < 37.4）。报告按抽样波动解释并保留披露，不改分。
3. **GAI 边界**：后验低置信（<0.8）5,639/15,753 = 35.8%。
4. **真实外部效标**：Wang & Chen (2020) 聚合 AoA，n=1,740，ρ(CJI, AoA)=0.469（95% CI [0.4286, 0.5033]），ρ(GAI, AoA)=0.4758。仓库只有聚合数据，**真实逐词增量效度不可得**，不伪造。
5. **AI 模拟增量诊断**：规则化 AI 模拟教师面板（synthetic=true / human_review=false，n=15,753）；基线 zipf+词长+音节 R²=0.6531，加入 CJI 后 R²=0.6970，ΔR²=0.0439。面板使用词库已有特征，存在循环性，不能替代真人双评、学生试测或 IRT，也不构成真实效度证据。
6. **AI 编辑复审**：`ai_editorial_review_v133.py` 核心 13,907 条 0 问题、义项/短语 2,680 条 0 问题，仅形式与一致性检查，非真人逐条审读。

## 4. 版权与来源边界

1. **未引入任何新的第三方词频/词表/词典**：不依赖 `wordfreq`，不新增第三方许可数据；词频仍为 CiJie-Original-Frequency-1.4。
2. **新增内容独立撰写**：义项、短语、例句、用法提示均由 AI 辅助独立撰写并经规则校验，未复制词典释义、教材课文、教辅例题或第三方题库；`synthetic=true / human_review=false` 如实标注，不冒充真人研究。
3. **IPA 边界**：主词库 15,753 词 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 人工校订 204）。按用户要求“暂时不用考虑 IPA 完全版权”，项目不宣称 IPA 完全自创，也不宣称绝对零法律风险；如需对第三方 IPA 零依赖，可使用按设计无 IPA 的 clean-room 词库作敏感性对照。
4. **教材红线**：不照搬教材单元标题、目录、课文、例题、角色名；不标注“配套/同步教材”。
5. **许可分层**：代码 MIT；原创数据、内容、报告与文档为 CiJie Original Content License 1.0；第三方组件（CMUdict、Misaki 等）依各自条款保留声明；「词阶」「CiJie」「CGF」名称与标识不随内容许可授予商标权。本文件为工程合规说明，不构成法律意见。

## 5. 审计结论

- `audit_core_content.py`：13,907 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 13,907 条 0 问题；义项/短语 2,680 条 0 问题（规则化 AI 复审，非真人）。
- `verify_provenance_v133.py`：来源矩阵 8/8 PASS。
- `content_quality_audit_v152.py`：重复例句 0；内部 8-gram 重复实例占比 0.17%；义项/短语无重复。
- `curriculum_alignment_v152.py`：`ok=true`；11 档预设全部达标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%。
- `project_health_v152.py`：核心 13,907 / 义项+短语 2,680 / 用法 216 / 来源台账 13,907 / 话题 6,595 行。
- 单元测试：**354 tests OK（skipped=2）**。