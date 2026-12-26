# 词阶 CiJie v1.66.0 发布报告

发布日期：2026-12-26
版本：v1.66.0（算法 CGF-1.4 / GAI-1.2 冻结；核心词库 15,753 词不变）

## 1. 一句话结论

v1.66.0 在保持“完全自有/可控来源”红线与算法冻结的前提下，完成中高频用法扩容（+200 条）、G5–G7 义项短语扩容（+41 义项、净增 +29 短语）、分级短文扩至 63 篇（每学段 9 篇）、8 条核心内容与 1 条用法定点修复，并把语义金标准扩至 120 条、引入两位 AI 模拟评分员独立双评与一致性统计，同时交付空白真人审校工具包与更新版法律存证材料。**仍未取得真人教师双评与真实学生数据，不冒充真人研究。**

## 2. 核心数据

| 指标 | v1.65.0 | v1.66.0 |
|---|---:|---:|
| 核心词库 | 15,753 | 15,753 |
| 核心释义/例句/中文译文 | 15,753（100%） | 15,753（100%，8 条修订） |
| 用法易错层 | 2,135 条 / 1,903 词 | **2,335 条 / 2,103 词** |
| top2000 / 3000 / 5000 用法覆盖 | 82.0% / 59.4% / 37.6% | **82.0% / 66.1% / 41.62%** |
| 义项 / 短语 / 合计 | 1,371 / 1,775 / 3,146 | **1,412 / 1,804 / 3,216** |
| 分级短文 | 49（每学段 7） | **63（每学段 9）** |
| 短文专名排除后可识别率 | — | **99.57%** |
| 语义金标准 | 42（单评，4.982） | **120（双评，共识 4.992）** |
| AI 模拟审校留痕 | 21,083 | **21,367** |
| 话题索引 | 8,830 行 / 8,413 词（53.41%） | 不变 |
| 话题金标准 | 98 条 AI 模拟 | 不变 |

## 3. 新增与修复

- 新增 `sources/v1.66/usage_new_01..04.txt`（各 50 条，共 200 条 top3000–5000 中高频用法）。
- 新增 `scripts/export_usage_v166.py`、`scripts/export_senses_phrases_v166.py`、`scripts/export_core_content.py` 串入一键重建。
- 新增 `src/cijie/senses_phrases_v166.py`（41 义项 + 40 短语源，净增 41 + 29）。
- 新增 `src/cijie/content_overrides_v166.py`（8 条定点修复：`ostler/cistern/excellently/lapidary/cobble/federally/mocha/pueblo`）。
- 新增 `src/cijie/passages_v166.py`（14 篇，G1–G7 每学段 +2）。
- 新增 `scripts/passages_audit_v166.py`：专名单列 + 每篇 above-grade 预教清单；`passed=true`，无 warning/problem。
- 新增 `data/cijie_semantic_gold_v166.tsv`、`sources/v1.66/rater_a.json`、`rater_b.json`、`scripts/make_semantic_sample_v166.py`、`build_semantic_gold_v166.py`、`semantic_audit_v166.py`。
- 新增 `scripts/make_human_review_kit_v166.py`、`analyze_human_review_v166.py`、空白工作表 `human_review_worksheet_v166.tsv`（120 行）。
- 新增 `scripts/rebuild_v166.py`、`quality_audit_v166.py`、`content_quality_audit_v166.py`、`review_trail_v166.py`、`project_health_v166.py`、`build_ip_manifest_v166.py`、`doc_consistency_v166.py`、`holdout_eval_v166.py`、`topic_precision_audit_v166.py`。
- 修复 `sharp` 用法搭配标签（`sharp + noun` → `sharp enough to`），由 `export_usage_v166.py` 可追溯地应用。
- 修复 v1.65 新增短文 `g2_bus_stop_sign` 与 v1.64 短文 ID 冲突（重命名为 `g2_new_bus_stop`），并新增单元测试断言 63 篇短文 ID 全局唯一。

## 4. 审计与测试

- `quality_audit_v166.json`：`passed=true`；核心 15,753 / 用法 2,335 / 义项短语 3,216 中文译文全覆盖，0 失败、0 重复例句。
- `content_review_summary_v166.json`：21,367 条全部 `pass_rubric`，`synthetic=true / human_review=false`。
- `semantic_audit_v166.json`：120 条，共识均分 4.992，4 条非满分（适龄性 4 分）；双评 480 单元精确一致率 99.17%、PABAK 0.9833、普通 kappa≈0（已解释病程率悖论）。
- `content_quality_v166.json`：G1–G7 核心覆盖 100%；8-gram 重复占比 0.15%；top3000 66.10%、top5000 41.62%。
- `holdout_eval_v166.json`：`primary_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）、`cet4_core/cet6_core` 100%。
- `project_health_v166.json` 与 `docs/PROJECT_HEALTH_v1.66.md` 已生成；`doc_consistency_v166.py` 通过。
- 全量测试：`python -m unittest discover -s tests -p "test_*.py"` → **509 tests OK（skipped=2）**；新增 `tests/test_v66.py`，并同步旧测试到 v1.66 活数据口径（历史快照断言保持原值）。

## 5. 构建产物

- `dist/cijie_grading-1.66.0-py3-none-any.whl`
- `dist/cijie_grading-1.66.0.tar.gz`
- `dist/cijie-1.66.0-data-contract.zip`
- `dist/cijie-1.66.0-stage-packs.zip`
- `dist/cijie-1.66.0-evidence-pack.zip`（v1.66 新增存证归档包）
- 各资产 SHA-256 记录在发布日志与 GitHub Release 资产中。

## 6. 诚实边界

- **没有真实学生数据**；真人教师双评、学生试测、IRT/DIF 尚未实施；空白工作表不构成真人数据。
- AI 模拟双评不是真人双盲信度；120 条样本不构成全库准确率估计。
- `junior_core` 65.0% 仍是真实短板；未为数字调整学段预设。
- 话题索引 53.41% 与 98 条 AI 模拟话题金标准不变，仍不是全库精确率。
- 软著、作品登记、商标、时间戳/公证、律师法律意见均未提交或生效；不宣称绝对零法律风险。
- IPA 按用户决定暂不作为完全自有版权阻塞项，来源逐词记录。
- 11 档预设与探针不是官方课标词表，不标注“配套/同步教材”。

## 7. 复现

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/rebuild_v166.py
python -m unittest discover -s tests
python scripts/doc_consistency_v166.py
```