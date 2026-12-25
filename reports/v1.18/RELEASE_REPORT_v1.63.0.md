# v1.63.0 发布报告：原创例句中文译文全覆盖与例句质量优化

- 版本：`1.63.0`（2026-12-26）
- 算法：CGF-1.4 / GAI-1.2（冻结）；词频：CiJie-Original-Frequency-1.4
- 数据契约：`cijie-data-contract-1.1`（新增向后兼容字段 `example_zh`）
- 仓库：https://github.com/goodfineday/cijie-grading

## 1. 交付摘要

| 项目 | 结果 |
|---|---:|
| 主词库 | 15,753 词（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487） |
| 核心释义 / 英文例句 / 中文译文 | 15,753 / 15,753 / **15,753（100%）** |
| 核心译文空值 | 0 |
| 用法易错层 / 覆盖词 | 1,311 条 / 1,079 词 |
| 用法例句中文译文 | **1,311 / 1,311（100%）** |
| 义项 + 短语 | 3,046 条（义项 1,331 / 短语 1,715） |
| 学段学习包 | 11 档 / 31,100 行（每行均带 `example_zh`） |
| 全库英文例句精确重复 | 0 |
| 核心译文唯一数 | 15,720 / 15,753（33 条长句同译为同义/拼写变体条目共用句意） |
| v1.63 译文全量审计 | 17,064 条（15,753 核心 + 1,311 用法），**0 失败** |
| AI 模拟审校 | 17,064 / 17,064 通过（`synthetic=true / human_review=false`，非真人） |
| 单元测试 | 全量 462 项通过（skipped=2） |

## 2. 变更内容

### 2.1 数据与内容

- 新增 `src/cijie/data/cijie_example_zh.tsv`（15,753 行，表头 `word\texample_zh`），核心例句译文全部为本项目 AI 原创撰写，未接外部机翻接口。
- `core_content.py` 新增 `_load_example_zh()`，在 v1.58 覆盖与 v1.63 定点覆盖之后把译文合并进 `CORE_BY_WORD`；`data/cijie_core_content.tsv` 重建为 `word, meaning_zh, example_original, example_zh, grade_band`。
- `data/cijie_usage_notes.tsv` 与 `src/cijie/data/cijie_usage_notes.tsv` 新增第 9 列 `example_zh`（1,311 行 / 0 空），两份文件字节一致。
- 新增 `src/cijie/content_overrides_v163.py`（5 条定点质量修正）：
  - `buff`：释义改为“擦亮；爱好者”；
  - `dislike`：例句改为 `The child showed a clear dislike of cold rain.` / “这个孩子明显不喜欢冷雨。”；
  - `maroon`：例句改为 `The team wore maroon shirts for the final.` / “这支球队在决赛中穿了栗色球衣。”；
  - `cubit`：例句改为 `One cubit was the length from the elbow to the fingertip.` / “一腕尺是从手肘到指尖的长度。”；
  - `clatter`：例句改为 `The wooden blocks clattered onto the floor.` / “木块哗啦啦地掉到了地板上。”。
- 历史用法修正译文：`hard`（“这个问题很难回答。”）、`mother`（“我们为母亲节做了一张卡片。”）、`serious`（“这对整个团队来说是个严重的问题。”）。

### 2.2 SDK 与导出

- `sdk.py`：`lookup_word` / `batch_grade` 返回 `example_zh`；`usage_notes[].example_zh` 同步返回；`missing_content` 增补 `example_zh`。
- `exporters.py`：
  - XLSX 在“原创例句”后新增“例句译文”列；
  - Anki 背面在英文例句下方显示中文译文；
  - Quizlet 释义追加译文；
  - 打印 HTML 例句单元格下方显示译文；
  - 小程序 `words.jsonl` 增 `example_zh`。

### 2.3 数据契约与学习包

- `dist_data/cijie-1.63.0/`：`lexicon.jsonl` / `lexicon_clean.jsonl` 的 `content.example_zh`、`core_content.jsonl`、`usage_notes.jsonl`、`schema.json` 同步新增；`NOTICE` 与根目录一致。
- `stage_packs/`：11 档 JSONL 与扁平 TSV 均新增 `example_zh` 列，31,100 行全部携带，`manifest.json` 记录总量不变。

### 2.4 审计与报告

- `reports/v1.18/quality_audit_v163.json`：`passed=true`；核心 15,753 条与用法 1,311 条全量规则审计 0 失败；覆盖检查、占位符、替换字符、数字一致性、长度比等检查项全部通过。
- `reports/v1.18/ai_simulated_review_v163.json`：17,064 条 AI 模拟教师规则审校全部通过，`synthetic=true / human_review=false`，不是真人审校。
- `reports/v1.18/content_quality_v163.json` 与 `docs/CONTENT_QUALITY_v1.63.md`：G1–G7 核心覆盖 100%，核心例句 15,753 条含译文，内部 8-gram 重复实例占比 0.15%。
- `reports/v1.18/project_health_v163.json` 与 `docs/PROJECT_HEALTH_v1.63.md`：新增 `example_translations` 健康指标，审计通过。

### 2.5 文档与元数据

- `pyproject.toml`、`src/cijie/__init__.py`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一为 `1.63.0`（日期 2026-12-26）。
- 更新 `README.md` 当前版本块、`CHANGELOG.md`、`docs/DATA_CARD.md`、`docs/MODEL_CARD.md`、`docs/SDK_AND_API.md`、`docs/LEXICON.md`、`docs/GRADE_ALIGNMENT.md`、`docs/PROVENANCE.md`、`docs/ROADMAP.md`；新增 `docs/UPGRADE_NOTES_v1.63.md`。
- 新增 `scripts/quality_audit_v163.py`、`scripts/content_quality_audit_v163.py`、`scripts/project_health_v163.py`、`scripts/doc_consistency_v163.py` 与 `tests/test_v63.py`。

## 3. 验证记录

- `python scripts\quality_audit_v163.py` → `passed=true`（17,064 条 0 失败）。
- `python -m unittest discover -s tests` → 全量 462 项通过（skipped=2）。
- 构建 `cijie_grading-1.63.0-py3-none-any.whl` / `cijie_grading-1.63.0.tar.gz` 并在隔离目录冒烟导入 `lookup_word("environment")["example_zh"]` 与 `export_learning_pack`。
- 打包 `cijie-1.63.0-data-contract.zip` 与 `cijie-1.63.0-stage-packs.zip` 并发布 GitHub Release `v1.63.0`。

## 4. 诚实边界

- 译文、英文例句与释义均为本项目 AI 原创合成内容（`synthetic=true / human_review=false`）；未接入外部机翻接口；AI 模拟审校不能替代真人教师逐条审读。
- 33 条核心长句同译均为同义/拼写变体条目共用同一句意，属自然语言同义现象，已在 `quality_audit_v163.json` 与 `content_quality_v163.json` 披露；英文例句本身精确重复 0。
- 没有真实学生数据；真人教师双评、律师复核、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。
- 11 档学段预设是原创可配置预设，不是官方课标词表；义项/短语例句的中文译文尚未覆盖，列为下一版本候选。