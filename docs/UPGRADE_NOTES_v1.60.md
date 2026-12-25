# 词阶 CiJie v1.60.0 升级说明

**主题：G7 最后 1,846 个缺口词原创核心内容全量补齐——核心释义/英文例句 15,753/15,753，G1–G7 覆盖率全部 100%**

版本：`1.60.0`（算法仍为 CGF-1.4 / GAI-1.2，评分公式、切点、IPA 均不改动）；发布日期：2026-12-25。

## 1. 本轮解决的核心问题

v1.59 的诚实边界是：15,753 词主词库中有 **1,846 个 G7 词**没有原创核心释义与英文例句，SDK 只能返回 `content_status=missing`。v1.60 把这一内容缺口清零：

- 新增 10 个原创内容子模块 `src/cijie/core_content_v160_g7a.py` … `g7j.py`，按原缺失词表顺序分为 185×9 + 181 = **1,846 条**；
- 新增聚合模块 `src/cijie/core_content_v160.py`，导出 `CORE_V160_ENTRIES`；
- `src/cijie/core_content.py` 在 v1.51 条目之后、v1.58 覆盖之前追加以避免覆盖已有同形词内容；`CORE_ENTRIES` 与 `CORE_BY_WORD` 均达到 **15,753**；
- 全部中文释义与英文例句为**独立原创撰写**，没有接入任何外部词典、机器翻译、教材、题库或版权词表；逐条标注 `synthetic=true / human_review=false`。

## 2. 内容质量口径

| 检查 | 结果 |
|---|---|
| 核心内容条数 | 15,753（v1.59 为 13,907，+1,846） |
| 学段覆盖 | G1 400/400、G2 400/400、G3 1,579/1,579、G4 1,608/1,608、G5 2,491/2,491、G6 3,788/3,788、G7 5,487/5,487，全部 **100%** |
| 全库例句精确重复 | **0** |
| 全库例句包含词头 | 15,753/15,753（0 例外） |
| 全库例句长度 | 最短 4 词、最长 15 词（0 条 <4 或 >16） |
| 新条目例句长度 | 5–12 词 |
| 新条目中文释义 | 全部含汉字、**无拉丁字母混入**（写作时清理了 9 条英文残留：collegial / cosmopolitanism / dissociate / endemic / entitlement / landslide / reactive / relational / topical） |
| 新条目例句含词头 | 1,846/1,846（修正 `passivity` 例句） |
| 全库中文释义含汉字 | 15,753/15,753；仅旧有 10 个屈折词/同形词在括号内保留英文原形说明（are / bit / felt / had / has / is / march / rose / saw / was） |

## 3. 逐条来源台账

- `scripts/export_provenance_v152.py` 的 `AGGREGATE_MODULES` 加入 `core_content_v160`；
- `data/cijie_core_content.tsv` 重导 **15,753 条**；`data/cijie_core_provenance.tsv` 重导 **15,753 条**，覆盖 15,753/15,753；
- 新增 1,846 条的台账字段：`batch_version=1.60`、`origin=cijie_original_authorship`、`ai_assisted=true`、`human_review=false`、`license=CiJie-Original-Content-1.0`；
- 来源模块分布：`core_content_v160_g7a`…`g7i` 各 185 条，`core_content_v160_g7j` 181 条；
- 全库 `origin` 均为 `cijie_original_authorship`，没有外部词表或教材来源。

## 4. 审计与 AI 模拟审校

- 新增 `scripts/quality_audit_v160.py` → `reports/v1.18/quality_audit_v160.json`，`passed=true`；
- 新增 `reports/v1.18/ai_simulated_review_v160.json`：以词条 SHA-256 确定性排序抽取前 **384 条**新条目，执行“中文释义含汉字 / 新释义无拉丁字母 / 例句含词头 / 例句 5–12 词 / 无占位符”5 项规则审校，**0 条失败**；文件明确标注 `kind=ai_simulated_teacher_review`、`synthetic=true`、`human_review=false`，**不是真人教师评审**；
- 刷新静态质量报告：
  - `reports/v1.18/content_quality_v154.json` 与 `docs/CONTENT_QUALITY_v1.54.md`：G1–G7 核心覆盖 100%，重复例句 0，内部 8-gram 重复实例占比 0.15%；
  - `reports/v1.18/curriculum_alignment_v154.json`：修正 `all_presets_no_flagged` 口径，只在配置了 `exclude_flags` 的 4 个小学/初中预设中强制排除 `high/medium`；高中/CET 7 档按 v1.59 设计保留敏感词，并以 `unfiltered_presets_with_flagged_terms` 逐档披露数量；
  - `reports/v1.18/project_health_v154.json`、`validity_evidence_v154.json`、`external_validation_v154.json`、`ai_editorial_review_v133.json`、`ai_pre_review_v132.json` 同步刷新，均与新词库一致。

## 5. 数据契约与学习包

- `dist_data/cijie-1.60.0/`：数据契约重建，`core_content` 与 `content_provenance` 均为 15,753；
- 11 档原创学段学习包重建：**31,100 行**，每行核心内容 100%，有义项 7,556、有短语 5,319、有用法 4,935；
- 打包后的 `dist/cijie-1.60.0-data-contract.zip` 与 `dist/cijie-1.60.0-stage-packs.zip` 随 wheel/sdist 发布。

## 6. 测试

- 新增 `tests/test_v60.py`（7 项）：版本、全学段覆盖、新 G7 条目质量、全库例句唯一且含词头、来源台账完整且诚实、SDK 对 `aardvark / abbreviate / zoologist / wheelchair` 返回 `content_status=available` 且内容非空、审计报告 `passed=true`；
- 更新旧测试中对 v1.59 静态报告/旧 G7 内容数的硬编码期望（G7 核心 3,641→5,487、G6 核心 3,783→3,788、G7 覆盖率 0.6636→1.0、刷新后的学段对齐指标）；
- 全量：`python -m unittest discover -s tests -p "test_*.py"` → **439 项通过，skipped=2**（约 111 秒）。

## 7. 诚实边界与未完成事项

- 所有原创释义、例句、用法与导出内容均为 AI 辅助撰写/规则校验（`synthetic=true / human_review=false`）；本轮“AI 模拟真人审校”不是真人审校。
- 15,753 条例句的中文译文仍为 **0 条**（`pending_original_translation_no_external_mt`），本轮未接入外部机翻以免来源污染。
- 当前**没有真实学生数据**；真人教师双评、律师复核、软件著作权、商标与 Zenodo DOI 均未完成；不宣称绝对零法律风险。
- IPA 按用户要求暂不追求完全自有版权；主词库 IPA 仍为 CMUdict / Misaki 开放许可 + 少量项目校订，来源如实披露。
- 11 档是原创可配置学段预设，不是官方课标词表，不标“配套/同步教材”。
- 派生 `clean` 词库未在本轮全量重建，继续仅作 clean-room 敏感性对照，不用于正式学习。