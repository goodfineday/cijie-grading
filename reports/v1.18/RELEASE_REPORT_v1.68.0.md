# 词阶 CiJie v1.68.0 发布报告

发布日期：2026-12-26
版本：v1.68.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.68.0 在保持算法与主词库冻结、完全自有/可控来源与“不冒充真人”红线的前提下，把用法易错层扩至 **2,581 条 / 2,337 词**（top2000 覆盖 **93.55%**）、分级短文扩至 **91 篇（每学段 13 篇）**，补齐 500 条分层 AI 模拟规则审校、1,000×120 效度压力测试、真人试点协议/伦理同意模板与校准准入护栏。**真实学生数据、真人教师双评、伦理批准、律师意见与登记仍全部未完成；所有模拟内容如实标注 `synthetic=true / human_review=false`。**

## 2. 核心数据对比

| 指标 | v1.67.0 | v1.68.0 |
|---|---:|---:|
| 核心词库 | 15,753 | 15,753 |
| 核心释义/例句/中文译文 | 15,753（100%） | 15,753（100%，保持冻结） |
| 用法易错层 | 2,535 条 / 2,303 词 | **2,581 条 / 2,337 词**（净增 46 条 / 34 词） |
| top2000/3000/5000 用法覆盖 | 92.00% / 72.77% / 45.62% | **93.55% / 73.87% / 46.28%** |
| 义项 / 短语 / 合计 | 1,452 / 1,843 / 3,295 | 1,452 / 1,843 / 3,295（不硬凑） |
| 分级短文 | 77（每学段 11 篇） | **91（每学段 13 篇）** |
| 短文可识别率 | 99.59% | **99.58%**（0 warning/problem） |
| 话题索引 | 9,166 行 / 8,744 词（55.51%） | 9,166 行 / 8,744 词（保持） |
| AI 模拟审校留痕 | 21,660 | **21,720**（核心+用法+义项短语+短文） |
| 扩展分层模拟审校 | 80 条增量双评 | **500 条规则代理分层审校**（均分 4.9825） |
| 效度自检 | 300×100 = 30,000 作答 | **1,000×120 = 120,000 规划作答**（1,946 缺失、31 粗心、56 部分作答） |
| 学段学习包 | 11 档 / 31,100 行 | 11 档 / 31,100 行（含用法 **19,302** / 义项 7,993 / 短语 5,828） |
| 独立留出 `junior_core` | 65.0%（52/80） | 65.0%（52/80，原样披露） |

## 3. 新增与修复

- **用法层**：新增 `sources/v1.68/usage_new_01.txt`（54 源条目），`scripts/export_usage_v168.py` 去重校验后净增 46 条 / 34 词；学段分布 G1 215 / G2 289 / G3 1,033 / G4 306 / G5 346 / G6 302 / G7 90；全部含原创中文译文且全库 0 重复。
- **短文**：新增 `src/cijie/passages_v168.py`（14 篇，G1–G7 每学段 +2），接入 `passages.py`；91 篇全部含中文译文与 ≥2 道带答案题；`passage_quality_v168.json` 通过，7,843 词，lemma_known_ratio 0.9958，proper_name_tokens 164，above_grade_ratio_of_known 0.0417，5/8-gram 重复 11，0 warning/problem。
- **扩展模拟审校**：`scripts/ai_human_sim_review_v168.py` 生成 500 条分层样本（core 147 / usage 140 / sense 61 / phrase 61 / passage 91），两位规则代理独立评分 + 保守共识：overall_mean **4.9825**，pass_rate_ge4 **1.0**，below_4 0，all_5_rate **0.94**，评分单元精确一致率 **0.988**，accuracy PABAK **1.0**；共识非满分维度：age_fit 24、translation 6（accuracy/naturalness 0）。**是规则代理审校，不是真人语义评审。**
- **效度压力测试**：修复 `src/cijie/psychometrics_v168.py` 从 `fit_2pl_mml` 的 `person_abilities` 正确提取 `theta_eap` / `posterior_sd`；`scripts/validity_stress_v168.py` 跑通 1,000 模拟学生 × 120 题：complete-case α **0.94**（944 人），分半 Spearman-Brown 0.9412；2PL 30 次迭代收敛、mean item outfit 0.9593、misfit 0；恢复模拟真值难度 Pearson **0.9925**、区分度 **0.9081**、CJI 难度 vs 估计难度 Spearman 0.9889；边际信度 **0.9607**；粗心作答者 outfit 2.6328（正常 0.9049）；DIF 注入 4 题检出 4/4、误报 0，零假设每题目误报率 0.0213。全部 `synthetic_demo / synthetic=true / human_data=false / real_evidence=false`。
- **校准护栏**：`calibration_gate` 要求 `data_origin ∈ real/human/field`、≥300 人、≥40 题、伦理批准、监护人同意、真人审校、预注册七项全满足；对本次模拟数据返回 `eligible=false`，理由 `data_origin_not_real / ethics_not_approved / guardian_consent_missing / human_review_missing / analysis_not_pre_registered`。
- **治理材料**：新增 `docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/REGISTRATION_MATERIALS_v1.68.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.68.md`、`IP_COMPLIANCE_PACK_v1.68.md`、`LAWYER_REVIEW_BRIEF_v1.68.md`；真人工作表 500 行保持空白。
- **脚本**：新增 `export_usage_v168.py`、`quality_audit_v168.py`、`content_quality_audit_v168.py`、`review_trail_v168.py`、`holdout_eval_v168.py`、`ai_human_sim_review_v168.py`、`validity_stress_v168.py`、`passages_audit_v168.py`、`registration_stats_v168.py`、`make_human_review_kit_v168.py`、`analyze_human_review_v168.py`、`project_health_v168.py`、`build_ip_manifest_v168.py`、`doc_consistency_v168.py`、`rebuild_v168.py`。
- **文档/元数据**：补齐 `UPGRADE_NOTES_v1.68.md`、`CONTENT_REVIEW_TRAIL_v1.68.md`、`CONTENT_QUALITY_v1.68.md`、`PROVENANCE_v1.68.md`、`COMPLIANCE_AND_CONTENT_v1.68.md`、`PROJECT_HEALTH_v1.68.md`；同步 README/CHANGELOG/NOTICE/Data Card/Model Card/SDK/LEXICON/GRADE_ALIGNMENT/ROADMAP；版本号 1.68.0 同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`。

## 4. 审计与测试

- `quality_audit_v168.json`：`passed=true`；核心 15,753、用法 2,581、义项短语 3,295 中文译文全覆盖；0 失败、0 重复例句、0 重复译文。
- `content_quality_v168.json`：核心句长均值 7.68 词、用法 8.26、义项短语 8.8；模板开头占比 6.1% / 1.9% / 2.03%；用法覆盖 top2000/3000/5000 = 93.55% / 73.87% / 46.28%。
- `content_review_summary_v168.json`：21,720 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v168.json`：500 条规则代理分层审校，全部如实标注 `synthetic=true / human_review=false`。
- `validity_stress_v168.json`：全部 `synthetic_demo`、`human_data=false`、`real_evidence=false`；数值见上。
- `holdout_eval_v168.json`：`used_for_selection=false`；`primary_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）、`cet4_core/cet6_core` 100%。
- `registration_stats_v168.json`：src 220 文件 / 45,700 行 / 估算 914 页；scripts 233；tests 67；docs 188 篇；`submitted=false`。
- `ip_asset_manifest_v168.tsv/.json`：917 文件，combined_sha256 `5d0aacc7070e4cbd2f76bb2a794fa941209e2a5d175d3d307463752c5839c5dd`；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v168.py`：`ok=true`、`issues=[]`。
- 全量测试：`python -m unittest discover -s tests` → **545 tests OK（skipped=2）**；新增 `tests/test_v68.py`，同步 v64–v67 旧测试的活数据口径，v1.64–v1.67 历史报告快照断言保持原值。

## 5. 构建产物

- `dist/cijie_grading-1.68.0-py3-none-any.whl`
- `dist/cijie_grading-1.68.0.tar.gz`
- `dist/cijie-1.68.0-data-contract.zip`
- `dist/cijie-1.68.0-stage-packs.zip`
- `dist/cijie-1.68.0-evidence-pack.zip`
- `dist/SHA256SUMS_v1.68.0.txt`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.68.0`（资产与哈希以发布页为准）

## 6. 诚实边界

- **没有真实学生数据**；真人教师双评、学生试读、真实 IRT/DIF、伦理批准尚未实施；500 条扩展审校与 1,000×120 压力测试均为 AI/规则模拟，不是真人研究或真实效度证据。
- `junior_core` 65.0% 仍是真实短板，未为数字调整学段预设。
- 话题索引 55.51% 与留出探针均由 AI 辅助构造，不是官方课标或第三方基准。
- 软著、作品登记、商标、时间戳/公证、律师法律意见均未提交或生效；不宣称绝对零法律风险。
- IPA 按用户决定暂不作为完全自有版权阻塞项，逐词来源保留（CMUdict / Misaki / 手工校订 / 拼写变体）。
- 11 档预设不是官方课标词表，不标注“配套/同步教材”。

## 7. 复现

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/rebuild_v168.py
python -m unittest discover -s tests
python scripts/doc_consistency_v168.py
```
