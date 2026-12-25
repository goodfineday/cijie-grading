# 词阶 CiJie v1.61.0 升级说明

**主题：用法易错层深度补齐——553 条新增提示，用法 1,311 条 / 1,079 词，高频覆盖 SLA 全部达标**

版本：`1.61.0`（算法仍为 CGF-1.4 / GAI-1.2；评分公式、切点、词库 15,753 词与 IPA 均不改动）；发布日期：2026-12-25。

## 1. 本轮解决的核心问题

v1.60 已让 15,753 词全部拥有原创核心释义与英文例句，但用法易错层只有 758 条 / 526 词，词频前 1,000 名中仍有大量高频功能词（介词、代词、助动词、连词、限定词）缺少搭配与中文母语负迁移提示。v1.61 直接补齐这一层：

- 新增 `src/cijie/usage_notes_v161_a.py` … `usage_notes_v161_e.py` 五个原创模块，按缺口词表顺序分为 112 / 110 / 110 / 110 / 111 = **553 条**；
- 新增聚合模块 `src/cijie/usage_notes_v161.py`，导出 `USAGE_V161_ROWS`（553 条）与来源元数据；
- `usage_notes.py` 将 v1.61 条目并入既有 758 条，`USAGE_NOTES` 达 **1,311 条**、`USAGE_BY_WORD` 达 **1,079 词**；
- 每条结构为 7 字段：`word | pos | collocation | collocation_zh | l1_pitfall_zh | register | example_original`，全部为独立原创撰写，未接入词典、教材、题库或机器翻译。

## 2. 高频覆盖 SLA

| 分层 | 覆盖词数 | 覆盖率 | v1.70 目标 | 结论 |
|---|---:|---:|---:|---|
| 词频 top500 | 500 / 500 | **100.0%** | ≥90% | 达标 |
| 词频 top1000 | 998 / 1,000 | **99.8%** | ≥70% | 达标 |
| 词频 top2000 | 1,036 / 2,000 | **51.8%** | ≥50% | 达标 |
| 词频 top3000 | 1,050 / 3,000 | **35.0%** | ≥35% | 达标 |

- top1000 未覆盖的 2 个词为 `cottage`、`deck`，不影响 SLA；后续如继续扩充应优先覆盖。
- top5000 用法覆盖约 **21.4%**；全库 1,079 / 15,753 = **6.85%** 的词有用法提示。
- 学段分布：G1 201 / G2 212 / G3 503 / G4 129 / G5 178 / G6 57 / G7 31。
- 语域分布：academic 93 / formal 183 / informal 17 / neutral 1,018。

## 3. 内容质量与修订

| 检查 | 结果 |
|---|---|
| 用法条数 | 1,311（v1.60 为 758，+553） |
| 覆盖词数 | 1,079（v1.60 为 526，+553） |
| 新增条数 / 新增词数 | 553 / 553，词头互不重复 |
| 7 字段完整性 | 0 缺失 |
| `validate_usage_notes` | 0 问题 |
| 全库用法例句精确重复 | **0**（最长 13 词，最短 4 词） |
| 新词不在主词库 | 0 |
| 新键在 TSV 缺失 | 0 |

编写过程中同步修正的历史与新增问题：

- 修正 v1.61 C 批 `lake` 行多出一列（8 字段）的录入错误；
- `enemy` 原搭配 `make enemies` 不含词头，改为 `a former enemy` 并重写提示与例句；
- 改写 `sun`、`tree` 与旧条目重复的例句；
- 发现并修正 v1.54 `early` 与 v1.53 `off` 例句重复：`early` 词性改为 adverb、例句改为 `She always wakes up early in the morning.`，并同步 TSV；
- 修正 `lower` 中文重复、`twice` 提示语病、`square` 搭配改为 `a square of paper`。
- 将 `german` 搭配由 `German + noun` 改为 `learn German`，避免把元词 `noun` 当作搭配词导致学段被抬高到 G5；学段按 `german` 本身纠正为 G3（最终 G3 503 / G5 178）。

## 4. 审计与 AI 模拟审校

- `scripts/export_usage_v161.py`：幂等导出，先剔除 v1.61 键并断言基础 758 条，再追加 553 条并校验，将 BOM UTF-8 TSV 同步写入 `data/` 与 `src/cijie/data/`，两份字节一致。
- `scripts/quality_audit_v161.py` → `reports/v1.18/quality_audit_v161.json`：`passed=true`，覆盖条数、字段、词表内、例句重复、SLA 与来源台账。
- `reports/v1.18/ai_simulated_review_v161.json`：按 SHA-256 确定性抽取 240 / 553 条，执行 7 项规则审校（搭配含词头、中文含汉字、例句首字母与句末标点、4–20 词、无占位符/网址、语域合法），**0 失败**；文件明确 `kind=ai_simulated_teacher_review`、`synthetic=true`、`human_review=false`，**不是真人教师评审**。

## 5. 数据契约与学习包

- `dist_data/cijie-1.61.0/`：数据契约重建，`usage_notes=1311`、`core_content=15753`、`senses_phrases=3046`、`content_provenance=15753`、`word_topics=6595`；
- 11 档原创学段学习包重建：**31,100 行**，核心 100%、含义项 7,556、含短语 5,319、含用法 **10,172**（v1.60 为 4,935）；
- 打包后的 `dist/cijie-1.61.0-data-contract.zip` 与 `dist/cijie-1.61.0-stage-packs.zip` 随 wheel/sdist 发布。

## 6. 测试

- 新增 `tests/test_v61.py`（7 项）：版本、五批条数、用法总数与来源诚实、例句唯一、高频 SLA、审计与 AI 模拟审校、TSV 同步与数据契约；
- 批量更新旧测试中的版本、计数与学段分布硬编码；v1.55 来源断言改为 `v1.52-v1.61`；
- 全量：`python -m unittest discover -s tests -p "test_*.py"` → **446 项通过，skipped=2**（约 111 秒，日志 `reports/v1.18/tests_v161.log`）。

## 7. 诚实边界与未完成事项

- 所有新增用法提示均为 AI 辅助原创并经规则校验（`synthetic=true / human_review=false`）；AI 模拟审校不是真人审校，正式用于出版或课堂前建议真人教师抽检。
- 15,753 条核心例句与 1,311 条用法例句的中文译文仍为 **0 条**（`pending_original_translation_no_external_mt`），未接入外部机翻。
- 当前**没有真实学生数据**；真人教师双评、律师复核、软件著作权、商标与 Zenodo DOI 均未完成；不宣称绝对零法律风险。
- IPA 按用户要求暂不追求完全自有版权；主词库 IPA 仍为 CMUdict / Misaki 开放许可 + 少量项目校订，来源如实披露。
- 11 档是原创可配置学段预设，不是官方课标词表，不标“配套/同步教材”；全库用法摊薄深度仍低（6.85%），深度资源优先覆盖高频段。
