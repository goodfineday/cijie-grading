# 词阶 CiJie v1.31.0 发布报告（2026-12-23）

## 一句话

在**不改算法（CGF-1.4）与默认词频（CiJie-Original-Frequency-1.0）**的前提下，完成完全自有版权路线的合规收口：NOTICE 入包、逐词 `zipf_source`、学段迁移表、原创内容扩至 8,435 条 + 义项 132 + 短语 200、语料复现脚本、重跑验证与预设、清理 Git 历史旧 blob 与旧 Release 资产。

## 交付物清单

| 类别 | 文件/结果 |
|---|---|
| 许可合规 | `NOTICE`、`src/cijie/NOTICE`（入 wheel/sdist）；`provenance.audit_lexicon` 增 `notice_present`/`zipf_sources`；`license_audit_v131.json` |
| 词库 | `data/cijie_lexicon.tsv` = 包内副本，15,753 词 / 57 列（新增 `zipf_source`）；`own_profile` 14,743、`fallback_1` 1,010 |
| 学段迁移 | `reports/v1.18/grade_migration_v129_to_v130.tsv`（5,176 行）/ `.json`；脚本 `scripts/grade_migration_v130.py` |
| 原创内容 | 核心释义/例句 8,435 条（+120：G5 60 / G6 30 / G7 30）；义项 132 条（+20，66 词）；短语 200 条（+20）；`core_content_v131.py`、`senses_phrases_v131.py`；`audit_core_content` 0 问题 |
| 覆盖率 | G1 100% / G2 100% / G3 99.83% / G4 97.22% / G5 82.32% / G6 41.66% / G7 16.25% / 总 53.55% |
| 复现输入 | `data/own_corpus/own_pd_kids_ids_v129.txt`（419 个儿童池编号）；`scripts/download_pd_corpus_v131.py` |
| 验证（自有词频） | `benchmark_anchor_v131.json`：ρ 0.9653、exact 0.7467、adjacent 0.9933；`validation_nested_v131.json`：嵌套 exact 0.8000、adjacent 0.9933；`ai_human_study_v131_refresh.json`（合成数据）：教师 α 0.9378 / ICC 0.9383、重测 ICC 0.9678、SEM 6.46 |
| 学段预设 | `reports/v1.18/school_presets_v131/` 5 套（800 / 1,800 / 3,500 / 4,500 / 6,000） |
| 资料样例 | `reports/v1.18/materials_sample_v131_g5/`、`..._g7/`（各 10 词，五件套质检 `ok=true`） |
| 审计 | `own_default_v131.json`、`core_content_audit.json`、`license_audit_v131.json` |
| 测试 | **235 项全部通过**（新增 `tests/test_v34.py` 7 项，旧测试同步版本/规模断言） |
| 发行包 | `dist/cijie_grading-1.31.0-py3-none-any.whl`（1,671,092 B）、`dist/cijie_grading-1.31.0.tar.gz`（1,653,396 B） |
| GitHub | `main` 最终 tip `c1f696c131b13cd1e1228ea38a4d4452dea1449a`（42 个代码/数据提交重建 tip `a5c7736890…` + 文档收尾提交）；29 个原 tag + v1.31.0 已重建指向重写后提交；旧 Release（<v1.30）40 个资产已下架；v1.31.0 Release ID `494709835`，2 个资产已上传 |

## 历史清理（详见 `docs/HISTORY_PURGE_v1.31.md`）

- 从全部 42 个提交移除旧词库 / MIT 派生词库 / MIT 原始频率表 blob；本地对象库只剩当前 1 个干净词库 blob（`.git` 29.6 MB → 5.5 MB）。
- **诚实边界**：GitHub 仍可按旧 SHA 访问旧提交（实测 `e03c2fa…` API 可读），不能在用户侧物理清除；绝对清零需联系 GitHub Support 或新建空白仓库只推干净历史。

## 仍诚实保留的边界

1. 1,010 个专业/现代词（G6 98 / G7 912）自有公版语料未覆盖，仍是 `fallback_1`（zipf=1.0）。
2. 公版文学语料时代偏差：florid / pariah / reprobate / stalwart / surfeit 仍落 S4；未用“围绕目标词写例句”伪造频率。
3. IPA 仍来自 CMUdict（14,609 + 变体 37）与 Misaki（1,055）转换 + 自研规则 52；已补 NOTICE，但非自研全量 G2P。
4. 外部真人效标仅 Wang & Chen (2020) 一个（自有画像 ρ 0.4382）；未新增第二效标。
5. 全部“教师盲评/学生试测”均为 **AI 模拟（synthetic）**，不是真人研究。
6. 15,441 个词条仍为 `auto_assisted_unreviewed`（仅 312 curated）；本轮未完成逐词审校。
7. 义项/短语仍为种子层（66 词 / 0.42%）；未扩听写/词根/搭配/错词重测等模板形态。
8. 词表 15,753 词未扩；不宣称“覆盖专八”或“与任何教材同步”。
9. 未做律师复核、软著登记、商标申请；商业发布前请保留 NOTICE 与两份 LICENSE 并咨询律师。
10. GitHub 旧对象缓存与本地备份 bundle 的残留需账号层/手动处理（见 HISTORY_PURGE）。

## 复现

```powershell
$env:PYTHONPATH='F:\词汇分级\src'; $env:PYTHONUTF8='1'
python scripts\audit_own_default_v131.py
python scripts\audit_core_content.py
python -m unittest discover -s tests -q
```