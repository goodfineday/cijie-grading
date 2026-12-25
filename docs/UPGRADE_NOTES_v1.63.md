# v1.63 升级说明：原创例句中文译文全覆盖与例句质量优化

版本：`1.63.0`（2026-12-26）；算法：CGF-1.4 / GAI-1.2（冻结）；词频：CiJie-Original-Frequency-1.4；数据契约：`cijie-data-contract-1.1`（仅新增向后兼容字段）。

## 1. 本版做了什么

1. **核心例句中文译文全覆盖**：新增 `src/cijie/data/cijie_example_zh.tsv`，为 15,753 条核心英文例句逐条配上原创中文译文 `example_zh`；`core_content.py` 在 v1.58/v1.63 覆盖之后合并译文，`data/cijie_core_content.tsv` 列顺序为 `word, meaning_zh, example_original, example_zh, grade_band`。
2. **用法例句中文译文全覆盖**：`data/cijie_usage_notes.tsv` 与包内副本新增第 9 列 `example_zh`，1,311 条用法例句全部有译文；`usage_notes.py` 的 `USAGE_COLUMNS`、来源 `origin=cijie_original_synthetic_v1.52-v1.63` 与 `example_zh_no_cjk` 校验同步。
3. **例句质量定点优化**：新增 `src/cijie/content_overrides_v163.py`，修正 `buff` 释义与 `dislike / maroon / cubit / clatter` 的例句与译文；同时修正 `hard / mother / serious` 三条历史用法例句及译文。
4. **全链路字段接入**：
   - SDK：`lookup_word` / `batch_grade` 返回 `example_zh`；`usage_notes[].example_zh` 同步返回；缺失核心内容时 `missing_content` 包含 `example_zh`。
   - 导出器：XLSX 新增“例句译文”列（位于“原创例句”之后）；Anki 背面、Quizlet 释义、打印 HTML、小程序 `words.jsonl` 均带 `example_zh`。
   - 数据契约：`lexicon.jsonl` / `lexicon_clean.jsonl` 的 `content.example_zh`、`core_content.jsonl`、`usage_notes.jsonl`、`schema.json` 同步；`FIELD_DOC` 增加字段说明。
   - 学段学习包：11 档 JSONL 与扁平 TSV 均新增 `example_zh` 列，31,100 行全部携带，含核心译文 31,100 行。
5. **审计与报告**：`reports/v1.18/quality_audit_v163.json`（`passed=true`）、`reports/v1.18/ai_simulated_review_v163.json`、`reports/v1.18/content_quality_v163.json`、`reports/v1.18/project_health_v163.json`、`docs/CONTENT_QUALITY_v1.63.md`、`docs/PROJECT_HEALTH_v1.63.md`。

## 2. 如何验证

```powershell
cd F:\词汇分级
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "F:\词汇分级\src"
python scripts\quality_audit_v163.py
python -m unittest discover -s tests
```

预期：`quality_audit_v163.py` 输出 `"passed": true`（核心 15,753 + 用法 1,311 = 17,064 条规则审计 0 失败）；全量单元测试通过（skipped=2）。

## 3. 兼容性说明

- 新增字段均为向后兼容的附加字段，`cijie-data-contract-1.1` 不递增破坏性版本号。
- 已有代码读取 `data/cijie_core_content.tsv` 时若按列名读取不受影响；若按列位置硬编码，请注意 `example_zh` 插入到 `example_original` 之后。
- `USAGE_PROVENANCE["origin"]` 更新为 `cijie_original_synthetic_v1.52-v1.63`。

## 4. 诚实边界

- 核心译文、用法译文与英文例句均为本项目 AI 原创撰写，未接入外部机器翻译接口；全部内容 `synthetic=true / human_review=false`，AI 模拟审校不是真人教师审校。
- 全库英文例句精确重复 0；核心译文唯一 15,720/15,753，33 条长句同译均为同义/拼写变体条目共用句意（如 favorite/favourite/colour、shout/yell、column/pillar），属自然语言同义现象，已在审计报告披露，不构成抄袭或错误。
- 真实学生数据仍未采集；真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；本项目不宣称绝对零法律风险。
- 11 档学段预设仍是原创可配置预设，不是官方课标词表；义项/短语例句的中文译文尚未覆盖，列为下一版本候选。