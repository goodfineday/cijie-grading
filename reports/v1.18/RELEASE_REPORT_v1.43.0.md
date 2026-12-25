# 词阶 CiJie v1.43.0 发布报告

- 发布日：2026-12-25
- 算法：CGF-1.4（冻结）
- 学段框架：GAI-1.2（冻结）
- 词库版本：CiJie-Original-Frequency-1.4
- 主词库：15,753 词；标准 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）
- 学段分布：G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487

## 本轮交付

1. **G6/G7 高频核心补齐 263 条**（`core_content_v143.py`：G6 95 + G7 168）。核心释义/例句由 9,871 增至 **10,134 条**；G6 覆盖 53.95%（2,041/3,783），G7 29.34%（1,610/5,487），**G6/G7 词频前 1,000 覆盖率均 100%**。
2. **义项/短语扩至 1,000 条**：新增义项 166 条（`senses_v143.py`）与短语 185 条（`senses_phrases_v143.py`），构成义项 446 / 短语 554。
3. **新增第 18 个原创话题“学术探究”**（`academic_inquiry`）：`curriculum_topics.py` + `build_topic_index_v140.py` 保守形态规则，仅补充 G6/G7 尚无话题且符合高置信后缀的词；话题索引 **6,595 行 / 6,333 词 / 40.20%**。
4. **v1.43 诊断与健康看板**：新增 `curriculum_alignment_v143.py`、`external_validation_v143.py`、`export_curriculum_matrix_v143.py`、`project_health_v143.py`；健康看板新增 G1–G7 词频前 1,000 覆盖率。
5. **文档与契约**：README、CHANGELOG、NOTICE（根与 `src/cijie/NOTICE` 同步）、CITATION、pyproject、`docs/PROJECT_HEALTH_v1.43.md`、`docs/CURRICULUM_MATRIX_v1.43.md`、`docs/COMPLIANCE_AND_CONTENT_v1.43.md`、`data/` 四张表与 `dist_data/cijie-1.43.0/` 全部同步。

## 验证

- 全量测试：**304 tests OK（skipped=2）**。
- 核心内容审计：10,134 条，0 问题。
- AI 编辑复审：核心 10,134 条 0 问题；义项/短语 1,000 条 0 问题（synthetic，非真人）。
- 学段对齐：`ok=True`；11 档预设核心覆盖 100%；四套原创探针：小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。
- 来源矩阵：8/8 PASS；无 wordfreq 运行时导入。
- wheel 冒烟：版本 1.43.0，CORE 10,134，SENSE 446，PHRASE 554，`analyze('knowledge')` 正常。

## 构建资产

| 资产 | 字节 |
|---|---:|
| `dist/cijie_grading-1.43.0-py3-none-any.whl` | 2,942,576 |
| `dist/cijie_grading-1.43.0.tar.gz` | 2,895,343 |
| `dist/cijie-1.43.0-data-contract.zip` | 5,005,816 |

## 诚实边界

- G6/G7 整体核心覆盖仍为 53.95%/29.34%，未追求低频/高阶词全量覆盖；本轮重点是“高频先有”，而非“全量堆满”。
- 义项/短语 1,000 条仍可继续扩充；学术探究话题是形态规则兜底，不等同完整语义分类器。
- 四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；`synthetic=true / human_review=false` 保留。
- 主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订；用户本轮明确“暂时不用考虑 IPA 完全版权”，项目仍不宣称 IPA 完全从零原创或绝对零法律风险。
- clean-room 词库按设计无 IPA，仅作敏感性对照，不作为学习词库。
- 课标数字仅作量级参考，不宣称与官方课标完全一致。