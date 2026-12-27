# 词阶 CiJie v1.72.0 发布报告

发布日期：2026-12-27  
版本：v1.72.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.72.0 在不改分级算法、主词库与“完全自有/可控来源”红线的前提下，围绕 `junior_core` 缺口队列新增 **144 条原创义项 + 242 条原创短语（覆盖 121 个高频实词，全部配唯一原创中文译文）**，把义项/短语总量扩至 **3,884 条（1,662 + 2,222）**；`junior_core` 覆盖提升至 用法 **100.0%** / 义项 **46.50%** / 短语 **51.83%** / 话题 **54.56%**，缺口队列由 1,354 词降至 **1,207 词**、三层完整由 446 词升至 **593 词（32.94%）**；全内容层逐条来源/审校台账扩至 **22,813 行**，并修复 1 条跨层重复例句。**真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/时间戳与 DOI 仍全部未完成；所有模拟结果如实标注 `synthetic=true / human_review=false`，不宣称绝对零法律风险；IPA 完全版权按用户决定暂不作为阻塞项。**

## 2. 核心数据对比

| 指标 | v1.71.0 | v1.72.0 |
|---|---:|---:|
| 核心词库 / 核心释义·例句·译文 | 15,753（100%） | 15,753（100%，冻结） |
| 用法易错层 | 3,085 条 / 2,822 词 | 3,085 条 / 2,822 词（保持） |
| top2000 / 3000 / 5000 用法覆盖 | 95.90% / 82.90% / 54.56% | 95.90% / 82.90% / 54.56%（内容词 95.66% / 81.82% / 52.58%） |
| 义项 / 短语 / 合计 | 1,518 / 1,980 / 3,498 | **1,662 / 2,222 / 3,884**（新增 144 义项 + 242 短语，121 词） |
| 话题索引 / 分级短文 | 9,314 行 / 8,848 词；91 篇 | 9,314 行 / 8,848 词（56.17%）；91 篇（保持） |
| junior_core 用法覆盖 | 100.0% | 100.0%（缺用法 0） |
| junior_core 义项 / 短语 / 话题覆盖 | 39.78% / 42.61% / 54.56% | **46.50% / 51.83% / 54.56%** |
| junior_core 缺口队列 | 1,354/1,800 有缺口（446 完整，24.78%） | **1,207/1,800 有缺口（593 完整，32.94%）**；缺义项 963 / 缺短语 867 / 缺用法 0 |
| 教师产品包 | 7 文件 + manifest + ZIP | 7 文件（含 A4 `print_pack.html`）+ manifest + ZIP（保持） |
| 全层来源台账 | 22,427 行 | **22,813 行**（core 15,753 + usage 3,085 + senses_phrases 3,884 + passages 91；未归因 0） |
| AI 模拟审校留痕 | 22,427 条 | **22,813 条**（全部 pass_rubric；synthetic=true / human_review=false） |
| 500 条分层模拟审校 | 均分 4.9855 | **均分 4.983**（below4=0，all5=0.942，精确一致率 0.988，PABAK=1.0） |
| 学段学习包 | 11 档 / 31,100 行（with_sense 8,308 / with_phrase 8,901 / with_usage 22,973） | **11 档 / 31,100 行（with_sense 9,495 / with_phrase 10,548 / with_usage 22,973）** |
| 独立留出 junior_core / senior_core | 65.0% / 98.06% | 65.0%（52/80）/ 98.06%（101/103，未变、如实披露） |
| 教师包可用性（AI 模拟） | 4.5/5 | 4.5/5（11 项自动检查全 PASS；不是真人课堂试用） |

## 3. 新增与修复

- **义项与短语双扩容**：新增 `src/cijie/senses_phrases_v172.py` 及 `senses_phrases_v172_a.py` / `_b.py` / `_c.py`，共 **144 条义项 + 242 条短语**，覆盖 121 个 `junior_core` 高频实词；每条均为原创释义、原创英文例句与唯一原创中文译文，`origin=cijie_original_ai_assisted_v1.72`、`synthetic=true / human_review=false`。在 `senses_phrases.py` 的 v171 批次之后追加，保持既有 ID 顺序不变。
- **真实质量修复**：全量跨层例句去重检查发现新增 `cloth` 义项例句与核心例句重复，已改写为原创新句并配新译文；修复后核心 15,753 + 义项/短语 3,884 共 19,637 条英文例句全库精确唯一，核心译文与义项短语译文亦均唯一。
- **学段深度与缺口**：`junior_core` 义项覆盖 46.50%、短语覆盖 51.83%；缺口 1,207 词（缺义项 963 / 缺短语 867 / 缺用法 0），三层完整 593 词（32.94%）；仍只用预设成员 + 词频排序，不使用 holdout 选词。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.72.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 9,495 行 / 含短语 10,548 行）；NOTICE 根目录、包内、数据契约三处逐字节同步。
- **文档与元数据**：新增 `docs/UPGRADE_NOTES_v1.72.md`、11 份 v1.72 核心文档与 9 份 `docs/legal/*_v1.72.md`；更新 README、CHANGELOG、NOTICE、Data Card、Model Card、SDK、LEXICON、GRADE_ALIGNMENT、ROADMAP；版本号同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`。

## 4. 审计与测试

- `quality_audit_v172.json`：`passed=true`；核心 15,753 / 用法 3,085 / 义项短语 3,884 中文译文全覆盖；缺译文 0、重复例句 0、重复译文 0；义项短语校验失败 0。
- `passage_quality_v172.json`：91 篇，`passed=true`，可识别率 0.9958；`passage_preteach_v172.tsv/.json` 91 篇 / 263 行。
- `content_review_summary_v172.json` / `content_review_ledger_v172.tsv`：22,813 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v172.json`：500 条分层模拟（core 147 / usage 140 / sense 61 / phrase 61 / passage 91），均分 4.983、pass_rate_ge4 1.0、below4=0、all5=0.942、精确一致率 0.988、PABAK 1.0；全部 `synthetic=true / human_review=false`。
- `teacher_pack_review_v172.json`：11 项自动检查 `checks_ok=true`；demo 为 `junior_core` 40 词、7 文件、`print_pack.html` 11,968 bytes、ZIP 确定性；AI 模拟教师评分 4.5/5；`human_review=false / real_classroom_trial=false`。
- `ai_expert_panel_v172.json`：5 位 AI 模拟专家综合 4.0/5，阶段 `research_prototype_pre_pilot`；`synthetic=true / human_review=false`。
- `cat_eval_v172.json` / `efficacy_trial_sim_v172.json`：全部 `synthetic=true / human_data=false / real_evidence=false`，`calibration_gate_demo.eligible=false`；CAT 平均 18.185 题、RMSE 0.3457、经验信度 0.8789；增益差 4.2978（d=0.8104）、保持差 2.7716。
- `holdout_eval_v172.json`：`used_for_selection=false`；`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103），未用于选词。
- `grade_depth_profile_v172.json`：`junior_core` 用法/义项/短语/话题 = 100.0% / 46.50% / 51.83% / 54.56%；`junior_gap_queue_v172.tsv/.json`：1,800 词 / 1,207 有缺口 / 593 完整（32.94%）。
- `full_content_provenance_v172.tsv/.json`：22,813 行，未归因 0，全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`。
- `registration_stats_v172.json`：src 230 文件 / 48,248 行 / 估算 965 页；scripts 319；tests 70；docs 269 篇；`submitted=false`。
- `ip_asset_manifest_v172.tsv/.json`：**1,118 个文件 / 75,504,037 字节 / combined_sha256 `d4faa16e3d438f426cd3d4ed51c8841669464ff8ca295d4852eeec334ee1d28a`**；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v172.py`：`ok=true`、`issues=[]`（README、文档 token、NOTICE 三处同步、数据契约、学段包、来源模块、教师包评审、IP 清单等全部通过）。
- 全量测试：`python -m unittest discover -s tests -p 'test_*.py'` → **595 tests OK（skipped=2）**；新增 `tests/test_v72.py`（8 项）；同步旧测试的活数据口径，历史冻结报告断言保持原值。

## 5. 未完成事项与下一步

- **P0（真实使用前必须完成）**：真实试点伦理/学校审批、监护人同意与 DPIA；用真实匿名数据完成 ≥300 人校准后再启用 CAT 或“精准”表述；提交软著/作品登记/商标/时间戳，并取得执业律师对 AI 辅助与许可的书面意见。
- **P1（未来迭代）**：按 `junior_gap_queue_v172.tsv` 优先补 `junior_core` 义项（缺 963 词）与短语（缺 867 词）；补齐其余学段的三层深度；对教师包 demo 做真人教师试用与反馈；完成 500 条真人教师盲评并公开一致性与分歧处理结果；用真实匿名作答日志产出效度报告。

## 6. 构建产物

- `dist/cijie_grading-1.72.0-py3-none-any.whl`
- `dist/cijie_grading-1.72.0.tar.gz`
- `dist/cijie-1.72.0-data-contract.zip`
- `dist/cijie-1.72.0-stage-packs.zip`
- `dist/cijie-1.72.0-evidence-pack.zip`