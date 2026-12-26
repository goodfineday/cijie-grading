# 词阶 CiJie v1.67.0 发布报告

发布日期：2026-12-26
版本：v1.67.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.67.0 在保持“完全自有/可控来源”红线与算法冻结的前提下，完成高频用法层 +200 条（top2000 覆盖升至 **92.00%**）、义项/短语净增 79 条至 **3,295 条**、分级短文扩至 **77 篇（每学段 11 篇）**、话题索引第三轮高精度补标至 **9,166 行 / 8,744 词（55.51%）**，新增 80 条 AI 模拟双评语义样本（共识均分 **4.994**）、2PL/α/分半/MH-DIF 效度管线与 30,000 条 AI 模拟学生自检（`synthetic_demo`），并交付登记材料准备包与真人审校空白工具包。**仍没有真实学生数据、没有真人教师双评；所有模拟数据如实标注，不冒充真人。**

## 2. 核心数据对比

| 指标 | v1.66.0 | v1.67.0 |
|---|---:|---:|
| 核心词库 | 15,753 | 15,753 |
| 核心释义/例句/中文译文 | 15,753（100%） | 15,753（100%，保持冻结） |
| 用法易错层 | 2,335 条 / 2,103 词 | **2,535 条 / 2,303 词** |
| top2000/3000/5000 用法覆盖 | 82.0% / 66.1% / 41.62% | **92.00% / 72.77% / 45.62%** |
| 义项 / 短语 / 合计 | 1,412 / 1,804 / 3,216 | **1,452 / 1,843 / 3,295** |
| 分级短文 | 63（每学段 9 篇） | **77（每学段 11 篇）** |
| 短文专名排除后可识别率 | 99.57% | **99.59%**（0 warning/problem） |
| 话题索引 | 8,830 行 / 8,413 词（53.41%） | **9,166 行 / 8,744 词（55.51%）** |
| 话题金标准 | 98 条 AI 模拟 | **119 条 AI 模拟**（三项 100%） |
| 增量语义金标准 | 120 条（完整样本） | **+80 条增量双评**（共识 4.994；v1.66 的 120 条保留） |
| AI 模拟审校留痕 | 21,367 | **21,660**（核心+用法+义项短语+短文） |
| 学段学习包 | 11 档 / 31,100 行 | 11 档 / 31,100 行（含义项 7,993 / 短语 5,828 / 用法 19,071） |
| 独立留出 `junior_core` | 65.0%（52/80） | 65.0%（52/80，原样披露） |

## 3. 新增与修复

- 新增 `sources/v1.67/usage_new_01..04.txt`（各 50 条，共 200 条 top2000 缺口用法），`scripts/export_usage_v167.py` 合并校验；修正 `pen` 1 条例句与既有 `with` 例句重复（改写为 `She signed the card with a blue pen.`）。
- 新增 `src/cijie/senses_phrases_v167.py`（40 义项 + 40 短语源，净增 40 + 39），`scripts/export_senses_phrases_v167.py` 导出并校验唯一中文译文。
- 新增 `src/cijie/passages_v167.py`（14 篇，G1–G7 每学段 +2）并接入 `passages.py`；`scripts/passages_audit_v167.py` 通过。
- 新增 `src/cijie/curriculum_topics_v167.py`（331 词高精度补标）并接入 `build_topic_index_v140.py`；`scripts/topic_precision_audit_v167.py` 119 条回归样本三项 100%（AI 模拟，不是全库精确率）。
- 新增 `scripts/semantic_audit_v167.py` 生成 `sources/v1.67/semantic_sample.json`、`rater_a.json`、`rater_b.json`、`data/cijie_semantic_gold_v167.tsv`、`reports/v1.18/semantic_audit_v167.json`；80 条 = usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6；两位 AI 模拟评分员独立双评，保守共识均分 4.994，2 条 G7 篇幅适龄性 4 分如实保留；精确一致率 99.38%、PABAK 0.9875（普通 kappa≈0 已解释病程率悖论）。
- 新增 `src/cijie/psychometrics_v167.py`（2PL MML-EM、Cronbach α、分半信度、MH-DIF）与 `scripts/validity_sim_v167.py`：300 名 AI 模拟学生 × 100 词 = 30,000 条作答；`data_origin=synthetic_demo / synthetic=true / human_data=false / real_evidence=false`；Rasch 收敛，ρ(Rasch,CJI)=0.9752；α=0.9384；奇偶分半 Spearman-Brown 0.9412；2PL 23 次迭代收敛，恢复模拟真值难度 ρ=0.9771、区分度 ρ=0.7828；MH-DIF 注入 3 题检出 3/3，非注入误报 1 个（`marriage`）。**仅验证管线，不是真实学生证据。**
- 新增 `scripts/export_usage_v167.py`、`export_senses_phrases_v167.py`、`quality_audit_v167.py`、`content_quality_audit_v167.py`、`review_trail_v167.py`、`holdout_eval_v167.py`、`registration_stats_v167.py`、`make_human_review_kit_v167.py`、`analyze_human_review_v167.py`、`project_health_v167.py`、`build_ip_manifest_v167.py`、`doc_consistency_v167.py`、`rebuild_v167.py`。
- 新增 `docs/legal/REGISTRATION_MATERIALS_v1.67.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md`、`IP_COMPLIANCE_PACK_v1.67.md`、`LAWYER_REVIEW_BRIEF_v1.67.md`；`registration_stats_v167.json` 统计与 `ip_asset_manifest_v167.tsv/.json` 哈希清单（最终文件数与摘要见 JSON）。
- 文档：新增/更新 `docs/UPGRADE_NOTES_v1.67.md`、`PROVENANCE_v1.67.md`、`CONTENT_REVIEW_TRAIL_v1.67.md`、`COMPLIANCE_AND_CONTENT_v1.67.md`、`HUMAN_REVIEW_KIT_v1.67.md`、`CONTENT_QUALITY_v1.67.md`、`PROJECT_HEALTH_v1.67.md`、`RELEASE_REPORT_v1.67.0.md`；同步 `README.md`、`CHANGELOG.md`、`NOTICE`、Data/Model Card、SDK/LEXICON/GRADE_ALIGNMENT/ROADMAP、`CITATION.cff`、`.zenodo.json`、`pyproject.toml` 至 1.67.0（并修复 CITATION 的 `cff-version: 1.2.0` 与 `version: 1.67.0`）。

## 4. 审计与测试

- `quality_audit_v167.json`：`passed=true`；核心 15,753 / 用法 2,535 / 义项短语 3,295 中文译文全覆盖，0 失败、0 重复例句/重复译文。
- `content_quality_v167.json`：核心 15,753、义项短语 3,295、用法 2,535 / 2,303、话题 9,166 / 8,744、短文 77；全库精确重复例句 0；8-gram 重复占比 0.17%；top2000/3000/5000 用法覆盖 92.00% / 72.77% / 45.62%。
- `content_review_summary_v167.json`：21,660 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `topic_precision_v167.json`：119 条 AI 模拟回归样本三项 100%（AI 模拟，不是真人双标注或全库精确率）。
- `passage_quality_v167.json`：77 篇通过，无 warning/problem；专名 144 token 单列后可识别率 99.59%。
- `holdout_eval_v167.json`：`used_for_selection=false`；`primary_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）、`cet4_core/cet6_core` 100%。
- `validity_study_v167.json`：全部 `synthetic_demo`、`human_data=false`、`real_evidence=false`；2PL/α/分半/MH-DIF 数值见上。
- `registration_stats_v167.json` 与 `ip_asset_manifest_v167` 已生成；软著/作品登记/商标/时间戳/律师意见均未提交、未生效。
- `project_health_v167.json` 与 `docs/PROJECT_HEALTH_v1.67.md` 已刷新；`doc_consistency_v167.py` 通过。
- 全量测试：`python -m unittest discover -s tests` → **529 tests OK（skipped=2）**；新增 `tests/test_v67.py`，同步旧测试的活数据断言（历史报告快照断言保持原值）。

## 5. 构建产物

- `dist/cijie_grading-1.67.0-py3-none-any.whl`
- `dist/cijie_grading-1.67.0.tar.gz`
- `dist/cijie-1.67.0-data-contract.zip`
- `dist/cijie-1.67.0-stage-packs.zip`
- `dist/cijie-1.67.0-evidence-pack.zip`
- 各资产 SHA-256 记录在发布日志与 GitHub Release 资产中（GitHub Release 见 `https://github.com/goodfineday/cijie-grading/releases/tag/v1.67.0`）。

## 6. 诚实边界

- **没有真实学生数据**；真人教师双评、学生试测、真实 IRT/DIF 尚未实施；80 条增量语义双评与 30,000 条模拟作答均为 AI 模拟（`synthetic_demo`），不是真人研究证据。
- `junior_core` 65.0% 仍是真实短板；未为数字调整学段预设。
- 话题索引 55.51%，119 条 AI 模拟金标准为回归样本，不是全库精确率。
- 软著、作品登记、商标、时间戳/公证、律师法律意见均未提交或生效；不宣称绝对零法律风险。
- IPA 按用户决定暂不作为完全自有版权阻塞项，逐词来源保留（CMUdict / Misaki / 手工校订 / 拼写变体）。
- 11 档预设与探针不是官方课标词表，不标注“配套/同步教材”。

## 7. 复现

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/rebuild_v167.py
python -m unittest discover -s tests
python scripts/doc_consistency_v167.py
```