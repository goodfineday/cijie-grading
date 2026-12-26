# 词阶 CiJie v1.64.0 发布报告（Release Report）

> 发布日期：2026-12-26　版本：1.64.0　算法：CGF-1.4 / GAI-1.2　仓库：https://github.com/goodfineday/cijie-grading
> 主题：内容深度、全量译文与逐条审校留痕——在科学分级基础上继续贴合中国 G1–G7 学段，坚持完全自有内容与如实标注 AI 边界。

## 1. 发布结论

v1.64.0 已完成并发布：用法层扩至 **1,875 条 / 1,643 词**（高频前 2,000 词覆盖 **80.0%**）；义项/短语 **3,046 条中文译文全覆盖**；话题索引扩至 **8,767 行 / 8,347 词（52.99%）**；分级短文扩至 **35 篇（G1–G7 每学段 5 篇）且全部含中文译文**；新增 **20,709 条逐条 AI 模拟教师审校台账**（`synthetic=true / human_review=false`）。全部内容为本项目原创或 AI 辅助原创，未接外部机翻接口，未引入新第三方数据许可。**没有真实学生数据；真人双评、律师复核、软著、商标与 DOI 尚未完成；不宣称绝对零法律风险。**

## 2. 关键指标

| 指标 | v1.63.0 | v1.64.0 | 验证 |
|---|---:|---:|---|
| 主词库 | 15,753 | 15,753 | `project_health_v164.json` |
| 核心释义/例句/译文 | 15,753 | 15,753 | 覆盖率 100%，译文唯一 15,753 |
| 义项/短语 | 3,046 | 3,046 | 译文 3,046/3,046，唯一 3,046 |
| 用法易错层 | 1,311 / 1,079 词 | **1,875 / 1,643 词** | `quality_audit_v164.json` 0 失败 |
| 用法译文 | 1,311 | **1,875（100%）** | 重复例句/译文 0 |
| 高频前 2,000 词用法覆盖 | 51.8% | **80.0%** | `content_quality_v164.json` |
| 话题索引 | 6,595 行 / 6,333 词（40.20%） | **8,767 行 / 8,347 词（52.99%）** | `word_topics_v140.json` |
| 分级短文 | 18 篇（G1–G6） | **35 篇（G1–G7 各 5 篇）** | 全部含译文与理解题 |
| 核心英文例句重复 / 译文重复 | 0 / 0 | 0 / 0 | `quality_audit_v164.json` |
| 逐条审校留痕 | 无 | **20,709 条，全 pass_rubric** | `content_review_summary_v164.json` |
| 学段学习包 | 11 档 / 31,100 行 | 11 档 / 31,100 行（用法覆盖行 15,002） | `dist_data/cijie-1.64.0/` |

## 3. 交付内容

- **数据**：`data/cijie_usage_notes.tsv`、`data/cijie_word_topics.tsv`、`data/cijie_senses_phrases.tsv`、`data/cijie_core_content.tsv`；`dist_data/cijie-1.64.0/`（8 个 JSONL + schema + manifest + NOTICE + 11 档学习包）。
- **源码**：`curriculum_topics_v164.py`、`passages_v164.py`、`content_overrides_v164.py`；`passages.py`、`usage_notes.py` 同步。
- **审计与报告**：`quality_audit_v164.json`（passed=true；核心 15,753 + 用法 1,875 + 义项短语 3,046）、`ai_simulated_review_v164.json`、`content_quality_v164.json`、`content_review_ledger_v164.tsv`、`content_review_summary_v164.json`、`project_health_v164.json`。
- **文档**：`docs/UPGRADE_NOTES_v1.64.md`、`docs/PROJECT_HEALTH_v1.64.md`、`docs/CONTENT_QUALITY_v1.64.md`、`docs/CONTENT_REVIEW_TRAIL_v1.64.md`、`docs/HUMAN_PILOT_PROTOCOL_v1.64.md`、`docs/COMPLIANCE_AND_CONTENT_v1.64.md`；README/CHANGELOG/DATA_CARD/MODEL_CARD/SDK/LEXICON/GRADE_ALIGNMENT/PROVENANCE/ROADMAP/NOTICE/CITATION/.zenodo 同步。
- **构建产物**：`cijie_grading-1.64.0-py3-none-any.whl`、`cijie_grading-1.64.0.tar.gz`、`cijie-1.64.0-data-contract.zip`、`cijie-1.64.0-stage-packs.zip`（随 GitHub Release 发布）。

## 4. 验证结果

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **473 tests, all passed（2 skipped）** |
| `python scripts/quality_audit_v164.py` | passed=true；core/usage/senses_phrases 失败 0 |
| `python scripts/review_trail_v164.py` | total_items=20,709；全部 pass_rubric |
| `python scripts/project_health_v164.py` | ok=true；lexicon 15,753 / core 15,753 / senses 3,046 / topics 8,767 |
| `python scripts/doc_consistency_v164.py` | ok=true；全部文档/数据/契约/元数据一致 |
| 数据契约与学习包 | `dist_data/cijie-1.64.0` 生成成功；11 档 × 31,100 行 |

## 5. 诚实边界

- 所有新增与既有内容均为 AI 辅助原创并如实标注 `synthetic=true / human_review=false`；**不是真人审校**；
- 中文译文为项目原创撰写（无外部机翻接口），但仍需真人教师终审；
- **没有真实学生数据**、没有真人教师双评、没有外部独立复现；AI 模拟教师/学生仅作预演；
- 话题索引 52.99% 仍非全量，规则式线索可能有个别误标（如多义词/专名），属于已知限制；
- IPA 按用户决定暂不考虑完全自有版权；律师意见、软著、商标与 DOI 尚未办理；
- 11 档预设是原创可配置累计预设，不是官方课标词表；不宣称绝对零法律风险。

## 6. 下一步（v1.65 候选）

1. 按 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md` 启动真人教师双评与真实学生试测；
2. 话题线索精确化：处理 `羽毛球` 等词形子串例外，继续提升覆盖率与准确率；
3. 将用法层深度扩展到高频前 3,000 词与学术搭配；
4. 按 `docs/COMPLIANCE_AND_CONTENT_v1.64.md` 完成版权存证、软著、商标与律师复核。