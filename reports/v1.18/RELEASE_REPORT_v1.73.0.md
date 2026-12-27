# 词阶 CiJie v1.73.0 发布报告

发布日期：2026-12-27  
版本：v1.73.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.73.0 在不改分级算法、主词库与“完全自有/可控来源”红线的前提下，围绕 `junior_core` 缺口队列新增 **99 条原创义项 + 170 条原创短语（覆盖 85 个高频实词，全部配唯一原创中文译文）**，把义项/短语总量扩至 **4,153 条（1,761 + 2,392）**；`junior_core` 覆盖提升至 用法 **100.0%** / 义项 **51.22%** / 短语 **58.28%** / 话题 **54.56%**，缺口队列由 1,207 词降至 **1,102 词**、三层完整由 593 词升至 **698 词（38.78%）**；全内容层逐条来源/审校台账扩至 **23,082 行**；新增 **可交互 CAT 原型（CLI + 本地 API，题项参数明确为模拟值）**；并修复 v1.72 注释“120→121”与 `pyproject.toml` / `CITATION.cff` 停留在 v1.70 的旧摘要。**真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/时间戳与 DOI 仍全部未完成；所有模拟结果如实标注 `synthetic=true / human_review=false`，不宣称绝对零法律风险；IPA 完全版权按用户决定暂不作为阻塞项。**

## 2. 核心数据对比

| 指标 | v1.72.0 | v1.73.0 |
|---|---:|---:|
| 核心词库 / 核心释义·例句·译文 | 15,753（100%） | 15,753（100%，冻结） |
| 用法易错层 | 3,085 条 / 2,822 词 | 3,085 条 / 2,822 词（保持） |
| top2000 / 3000 / 5000 用法覆盖 | 95.90% / 82.90% / 54.56% | 95.90% / 82.90% / 54.56%（保持） |
| 义项 / 短语 / 合计 | 1,662 / 2,222 / 3,884 | **1,761 / 2,392 / 4,153**（新增 99 义项 + 170 短语，85 词） |
| 话题索引 / 分级短文 | 9,314 行 / 8,848 词；91 篇 | 9,314 行 / 8,848 词（56.17%）；91 篇（保持） |
| junior_core 用法覆盖 | 100.0% | 100.0%（缺用法 0） |
| junior_core 义项 / 短语 / 话题覆盖 | 46.50% / 51.83% / 54.56% | **51.22% / 58.28% / 54.56%** |
| junior_core 缺口队列 | 1,207/1,800 有缺口（593 完整，32.94%） | **1,102/1,800 有缺口（698 完整，38.78%）**；缺义项 878 / 缺短语 751 / 缺用法 0 |
| 全层来源台账 | 22,813 行 | **23,082 行**（core 15,753 + usage 3,085 + senses_phrases 4,153 + passages 91；未归因 0） |
| AI 模拟审校留痕 | 22,813 条 | **23,082 条**（全部 pass_rubric；synthetic=true / human_review=false） |
| 500 条分层模拟审校 | 均分 4.983 | **均分 4.9835**（below4=0，all5=0.944，精确一致率 0.988，PABAK=1.0） |
| 学段学习包 | 11 档 / 31,100 行（with_sense 9,495 / with_phrase 10,548 / with_usage 22,973） | **11 档 / 31,100 行（with_sense 10,307 / with_phrase 11,716 / with_usage 22,973）** |
| 可交互 CAT | 仅批量模拟 | **CLI `cat start/answer/status` + API `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>`（模拟参数）** |
| 独立留出 junior_core / senior_core | 65.0% / 98.06% | 65.0%（52/80）/ 98.06%（101/103，未变、如实披露） |
| 教师包可用性（AI 模拟） | 4.5/5 | 4.5/5（11 项自动检查全 PASS；不是真人课堂试用） |

## 3. 新增与修复

- **义项与短语再扩容**：新增 `src/cijie/senses_phrases_v173.py` 及 `senses_phrases_v173_a.py` / `_b.py` / `_c.py` / `_d.py`，共 **99 条义项 + 170 条短语**，覆盖 85 个 `junior_core` 高频实词；A 组 G1–G2 28 词、B 组 G3 28 词、C 组 G3–G5 24 词、D 组 G5–G6 5 词。每条均为原创释义、原创英文例句与唯一原创中文译文，`origin=cijie_original_ai_assisted_v1.73`、`synthetic=true / human_review=false`。在 `senses_phrases.py` 的 v1.72 批次之后追加，保持既有 ID 顺序不变。
- **质量校验**：全量跨层检查确认核心 15,753 + 义项/短语 4,153 共 19,906 条英文例句精确唯一、中文译文唯一；新增 269 条例句/译文内部无重复、所有义项句含词头；`quality_audit_v173.json` `passed=true`、义项短语 4,153/4,153 有译文、校验失败 0。
- **学段深度与缺口**：`junior_core` 义项覆盖 51.22%、短语覆盖 58.28%；缺口 1,102 词（缺义项 878 / 缺短语 751 / 缺用法 0），三层完整 698 词（38.78%）；仍只用预设成员 + 词频 + 内容层计数排序，不使用 holdout 选词。
- **可交互 CAT 原型**：新增 `src/cijie/cat_runtime_v173.py`（确定性 120 题 4 选 1 词义题库，按学段轮转抽样；复用 v1.69 EAP 估计与最大 Fisher 选题）；CLI 新增 `cat start/answer/status`（状态可 JSON 序列化续答）；本地 API 新增 3 个 CAT 端点（会话上限 500）。题项参数由 CJI 确定性映射（`a` 0.8–1.6、`b` 裁剪到 ±2.2），固定 `synthetic_parameters=true / real_evidence=false`，**不是真实 IRT 标定，不作高利害决策**。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.73.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 10,307 行 / 含短语 11,716 行）；NOTICE 根目录、包内、数据契约三处逐字节同步。
- **文档与元数据**：新增 `docs/UPGRADE_NOTES_v1.73.md`、12 份 v1.73 文档与 9 份 `docs/legal/*_v1.73.md`；更新 README、CHANGELOG、NOTICE、Data Card、Model Card、SDK、LEXICON、GRADE_ALIGNMENT、ROADMAP；版本号同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`；修正 v1.72 模块/聚合注释“120 个实词→121”与 `CITATION.cff` 摘要缩进。

## 4. 审计与测试

- `quality_audit_v173.json`：`passed=true`；核心 15,753 / 用法 3,085 / 义项短语 4,153 中文译文全覆盖；缺译文 0、重复例句 0、重复译文 0；义项短语校验失败 0。
- `passage_quality_v173.json`：91 篇，可识别率 0.9958；`passage_preteach_v173.tsv/.json` 91 篇 / 263 行。
- `content_review_summary_v173.json` / `content_review_ledger_v173.tsv`：23,082 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v173.json`：500 条分层模拟，均分 4.9835、pass_rate_ge4 1.0、below4=0、all5=0.944、精确一致率 0.988、PABAK 1.0；core 4.9949 / usage 4.9946 / sense 4.9836 / phrase 4.9918 / passage 4.9423；全部 `synthetic=true / human_review=false`。
- `teacher_pack_review_v173.json`：11 项自动检查 `checks_ok=true`；demo 为 `junior_core` 40 词、7 文件、`print_pack.html` + 确定性 ZIP；AI 模拟教师评分 4.5/5；`human_review=false / real_classroom_trial=false`。
- `ai_expert_panel_v173.json`：5 位 AI 模拟专家综合 4.0/5，阶段 `research_prototype_pre_pilot`；`synthetic=true / human_review=false`。
- `cat_eval_v173.json` / `efficacy_trial_sim_v173.json`：全部 `synthetic=true / human_data=false / real_evidence=false`，`calibration_gate_demo.eligible=false`；CAT 模拟平均值、信度与学习增益沿用 v1.69 引擎结果（均分 18.185 题、RMSE 0.3457；增益差 4.2978、d=0.8104、保持差 2.7716），不是真实学生证据。
- `holdout_eval_v173.json`：`used_for_selection=false`；`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103），未用于选词。
- `grade_depth_profile_v173.json`：`junior_core` 用法/义项/短语/话题 = 100.0% / 51.22% / 58.28% / 54.56%；`junior_gap_queue_v173.tsv/.json`：1,800 词 / 1,102 有缺口 / 698 完整（38.78%）。
- `full_content_provenance_v173.tsv/.json`：23,082 行，未归因 0，全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`。
- `registration_stats_v173.json`：src 236 文件 / 49,109 行 / 估算 983 页；scripts 341 文件 / 53,606 行；tests 72 文件 / 10,012 行；docs 290 篇；`submitted=false`。
- `ip_asset_manifest_v173.tsv/.json`：**1,171 个文件 / 76,273,001 字节 / combined_sha256 `1a05ea8068e3a749481d10e6db476d9d90c5a92d8470e27cd922392c261978c8`**；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v173.py`：`ok=true`、`issues=[]`（61 项检查：README、文档 token、NOTICE 三处同步、数据契约、学段包、来源模块、教师包评审、IP 清单等全部通过）。
- 全量测试：`python -m unittest discover -s tests -p 'test_*.py'` → **606 tests OK（skipped=2）**；新增 `tests/test_v73.py`（11 项）；同步旧测试的活数据口径，历史冻结报告断言保持原值。
- 全量重建：`python scripts/rebuild_v173.py` → **ALL STEPS PASSED**；wheel 安装冒烟通过（版本 1.73.0、4,153 条义项/短语、CAT CLI 可用）。

## 5. 未完成事项与下一步

- **P0（真实使用前必须完成）**：真实试点伦理/学校审批、监护人同意与 DPIA；用真实匿名数据完成 ≥300 人校准后再启用 CAT 或“精准”表述；提交软著/作品登记/商标/时间戳，并取得执业律师对 AI 辅助与许可的书面意见。
- **P1（未来迭代）**：按 `junior_gap_queue_v173.tsv` 优先补 `junior_core` 义项（缺 878 词）与短语（缺 751 词）；补齐高学段三层深度；对教师包 demo 与 CAT CLI/API 做 AI 模拟走查后邀请真人教师试用；完成 500 条真人教师盲评；用真实匿名作答日志产出效度报告。

## 6. 构建产物

- `dist/cijie_grading-1.73.0-py3-none-any.whl`
- `dist/cijie_grading-1.73.0.tar.gz`
- `dist/cijie-1.73.0-data-contract.zip`
- `dist/cijie-1.73.0-stage-packs.zip`
- `dist/cijie-1.73.0-evidence-pack.zip`
- `dist/SHA256SUMS_v1.73.0.txt`
