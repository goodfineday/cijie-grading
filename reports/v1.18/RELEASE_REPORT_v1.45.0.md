# 词阶 CiJie v1.45.0 发布报告

- 发布日：2026-12-25
- 算法：CGF-1.4（冻结）
- 学段框架：GAI-1.2（冻结）
- 词频：CiJie-Original-Frequency-1.4（未使用 wordfreq，未新增第三方数据）
- 主词库：15,753 词；标准 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）
- 学段分布：G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487

## 本轮交付

1. **G6/G7 词频第 1251–1500 名核心补齐 405 条**（`core_content_v145_g6.py` 203 + `core_content_v145_g7.py` 202，聚合 `core_content_v145.py`）。核心释义/例句由 10,597 增至 **11,002 条**；G6 覆盖 **65.98%**（2,496/3,783），G7 **36.87%**（2,023/5,487），G1–G5 保持 100%；**G1–G7 词频前 1,500 覆盖率均 100%**，四套原创探针核心缺失 **0**。
2. **义项/短语扩至 1,400 条**：新增 200 条高频短语/搭配/习语（`senses_phrases_v145.py`），构成义项 446 / 短语 954。
3. **v1.45 诊断与健康看板**：新增 `curriculum_alignment_v145.py`、`external_validation_v145.py`、`export_curriculum_matrix_v145.py`、`project_health_v145.py`；健康看板新增词频前 1,500 覆盖率。
4. **文档与契约**：README、CHANGELOG、NOTICE（根与 `src/cijie/NOTICE` 同步）、CITATION、pyproject、`docs/PROJECT_HEALTH_v1.45.md`、`docs/CURRICULUM_MATRIX_v1.45.md`、`docs/COMPLIANCE_AND_CONTENT_v1.45.md`、`data/` 两张内容表与 `dist_data/cijie-1.45.0/` 全部同步。

## 验证

- 全量测试：**314 tests OK（skipped=2）**。
- 核心内容审计：11,002 条，0 问题。
- AI 编辑复审：核心 11,002 条 0 问题；义项/短语 1,400 条 0 问题（synthetic，非真人）。
- 学段对齐：`ok=True`；11 档预设核心覆盖 100%；四套原创探针：小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。
- 来源矩阵：8/8 PASS；无 wordfreq 运行时导入。
- wheel 冒烟：版本 1.45.0，CORE 11,002，SENSE 446，PHRASE 954，`analyze('knowledge')` 正常。

## 构建资产

| 资产 | 字节 |
|---|---:|
| `dist/cijie_grading-1.45.0-py3-none-any.whl` | 3,002,143 |
| `dist/cijie_grading-1.45.0.tar.gz` | 2,949,065 |
| `dist/cijie-1.45.0-data-contract.zip` | 5,145,929 |

## 诚实边界

- G6/G7 整体核心覆盖仍为 65.98%/36.87%，未追求低频/高阶词全量覆盖；本轮重点是“高频先有”，而非“全量堆满”。
- 义项/短语 1,400 条仍可继续扩充；话题索引沿用 v1.43 的 6,595 行，本轮未新增话题。
- 四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；`synthetic=true / human_review=false` 保留。
- 主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订；用户本轮明确“暂时不用考虑 IPA 完全版权”，项目仍不宣称 IPA 完全从零原创或绝对零法律风险。
- 全部新增释义、例句与短语独立撰写，未使用 wordfreq，未引入新的第三方词频/词表/词典。
- clean-room 词库按设计无 IPA，仅作敏感性对照，不作为学习词库。
- 课标数字仅作量级参考，不宣称与官方课标完全一致。
