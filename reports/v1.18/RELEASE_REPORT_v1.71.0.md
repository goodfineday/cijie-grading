# 词阶 CiJie v1.71.0 发布报告

发布日期：2026-12-27
版本：v1.71.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.71.0 在不改分级算法、主词库与“完全自有/可控来源”红线的前提下，把 **junior_core 1,800 词用法缺口清零**（用法层 **3,085 条 / 2,822 词**，top2000 覆盖 **95.90%**），把义项/短语扩至 **3,498 条（1,518 + 1,980）**，给教师包新增 **自包含 A4 打印讲义 `print_pack.html`**，把全内容层来源与 AI 模拟审校台账扩至 **22,427 条**，并修复大写短语查找、学段包短语挂载口径与一致性脚本三处真实问题。**真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/时间戳与 DOI 仍全部未完成；所有模拟结果如实标注 `synthetic=true / human_review=false`，不宣称绝对零法律风险；IPA 完全版权按用户决定暂不作为阻塞项。**

## 2. 核心数据对比

| 指标 | v1.70.0 | v1.71.0 |
|---|---:|---:|
| 核心词库 / 核心释义·例句·译文 | 15,753（100%） | 15,753（100%，冻结） |
| 用法易错层 | 2,805 条 / 2,561 词 | **3,085 条 / 2,822 词**（源批次 284 条，幂等去重后净增 280 条） |
| top2000 / 3000 / 5000 用法覆盖 | 95.00% / 80.50% / 50.76% | **95.90% / 82.90% / 54.56%**（内容词 95.66% / 81.82% / 52.58%） |
| 用法学段分布 G1–G7 | 215/289/1033/393/447/321/107 | **251/414/1057/402/465/362/134**（分档受既有条目更新影响，合计净增 280） |
| 义项 / 短语 / 合计 | 1,452 / 1,843 / 3,295 | **1,518 / 1,980 / 3,498**（新增 66 义项 + 129 净增短语） |
| 话题索引 / 分级短文 | 9,314 行 / 8,848 词；91 篇 | 9,314 行 / 8,848 词（56.17%）；91 篇（保持） |
| junior_core 用法覆盖 | 87.56%（缺用法 224） | **100.0%（缺用法 0）** |
| junior_core 义项 / 短语 / 话题覆盖 | 38.11% / 34.94% / 54.56% | **39.78% / 42.61% / 54.56%** |
| junior_core 缺口队列 | 1,411/1,800 有缺口（389 完整，21.61%） | **1,354/1,800 有缺口（446 完整，24.78%）**；缺义项 1,084 / 缺短语 1,033 / 缺用法 0 |
| 教师产品包 | 6 文件 + manifest + ZIP | **7 文件 + manifest + ZIP**（新增 `print_pack.html`，A4 自包含离线打印） |
| 全层来源台账 | 21,944 行 | **22,427 行**（core 15,753 + usage 3,085 + senses_phrases 3,498 + passages 91；未归因 0） |
| AI 模拟审校留痕 | 21,944 条 | **22,427 条**（全部 pass_rubric；synthetic=true / human_review=false） |
| 500 条分层模拟审校 | 均分 4.9865 | **均分 4.9855**（below4=0，all5=0.952，精确一致率 0.99，PABAK=0.996） |
| 学段学习包 | 11 档 / 31,100 行（with_sense 7,993 / with_phrase 5,828 / with_usage 20,572） | **11 档 / 31,100 行（with_sense 8,308 / with_phrase 8,901 / with_usage 22,973）** |
| 独立留出 junior_core / senior_core | 65.0% / 98.06% | 65.0%（52/80）/ 98.06%（101/103，未变、如实披露） |
| 教师包可用性（AI 模拟） | — | **4.5/5**（11 项自动检查全 PASS；不是真人课堂试用） |

## 3. 新增与修复

- **用法深耕**：新增 `sources/v1.71/usage_new_01..05.txt`（56/56/56/53/63 行，8 字段，共 284 条原创用法），补齐 `junior_core` 全部缺用法词并扩展 G6/G7；全部带唯一原创英文例句与中文译文。
- **义项与短语扩容**：新增 `src/cijie/senses_phrases_v171.py`（66 义项 + 143 短语源条目，14 条同文本幂等跳过，净增 129 条短语）；全量 3,498 条均有唯一中文译文，origin 为 `cijie_original_ai_assisted_v1.71`。
- **教师包打印讲义**：`teacher_pack.py` 新增 `print_pack.html`（内联 CSS、`@page` A4、`@media print`、无外链/脚本/图片、`html.escape` 转义）；含预教词表、最多 6 条用法聚焦卡、首篇短文+译文+理解题答案、课堂输出任务与书写横线，以及 synthetic 声明。新增 `scripts/teacher_pack_review_v171.py` 做 11 项自动检查并输出 AI 模拟教师可用性评分。
- **真实修复**：
  1. `senses_phrases.py` 的 `PHRASE_BY_TEXT` 原按原大小写建键、`phrase_for_text()` 按小写查询，含大写字母的短语（如 `on Saturday morning`）查不到；已统一小写键并加回归测试。
  2. `export_stage_packs_v154.py` 原只把短语挂到首个实词，与 SDK `_phrase_index()` 不一致；已改用 SDK 同一索引，阶段包 with_sense/with_phrase 与画像对齐。
  3. `project_health_v171.py` 修正 f-string 双花括号导致的字面 `{...}`、旧版写死数字，并补教师包评审摘要。
- **审计、留痕与专家评审**：`quality_audit_v171.json`（version 1.71.0、passed=true；core 15,753 + usage 3,085 + senses_phrases 3,498 译文 100%、0 重复例句/译文）；`content_review_ledger_v171.tsv` 22,427 条；`full_content_provenance_v171.tsv` 22,427 行；`ai_human_sim_review_v171.json` 500 条分层模拟；`ai_expert_panel_v171.json` 5 位 AI 模拟专家综合 4.0/5；`grade_depth_profile_v171` 与 `junior_gap_queue_v171` 刷新。
- **文档/元数据**：新增或重写 12 份 v1.71 文档、9 份 `docs/legal/*_v1.71.md`；同步 README、CHANGELOG、NOTICE（根目录/包内/数据契约三处字节一致）、Data Card、Model Card、SDK、LEXICON、GRADE_ALIGNMENT、ROADMAP；版本号 1.71.0 同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`。

## 4. 审计与测试

- `quality_audit_v171.json`：`passed=true`；core 15,753 / usage 3,085 / senses+phrases 3,498 中文译文全覆盖；缺译文 0、重复例句 0、重复译文 0；译文长度比均值 core 1.7068 / usage 1.468。
- `passage_quality_v171.json`：91 篇，`passed=true`，可识别率 0.9958；`passage_preteach_v171.tsv/.json` 91 篇 / 263 行。
- `content_review_summary_v171.json` / `content_review_ledger_v171.tsv`：22,427 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v171.json`：500 条分层模拟（core 147 / usage 140 / sense 61 / phrase 61 / passage 91），均分 4.9855、pass_rate_ge4 1.0、below4=0、all5=0.952、精确一致率 0.99、PABAK=0.996；全部 `synthetic=true / human_review=false`。加权 kappa 因评分高度集中不具解释力，已在文档披露。
- `teacher_pack_review_v171.json`：11 项自动检查 `checks_ok=true`；demo 为 `junior_core` 40 词、7 文件、`print_pack.html` 11,968 bytes、ZIP 确定性；AI 模拟教师评分 4.5/5；`human_review=false / real_classroom_trial=false`。
- `cat_eval_v171.json` / `efficacy_trial_sim_v171.json`：全部 `synthetic=true / human_data=false / real_evidence=false`，`calibration_gate_demo.eligible=false`；CAT 平均 18.185 题、RMSE 0.3457、经验信度 0.8789；增益差 4.2978（d=0.8104）、保持差 2.7716。
- `holdout_eval_v171.json`：`used_for_selection=false`；`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103），未用于选词。
- `grade_depth_profile_v171.json`：`junior_core` 用法/义项/短语/话题 = 100.0% / 39.78% / 42.61% / 54.56%；`junior_gap_queue_v171.tsv/.json`：1,800 词 / 1,354 有缺口 / 446 完整（24.78%）。
- `full_content_provenance_v171.tsv/.json`：22,427 行，未归因 0，全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`。
- `registration_stats_v171.json`：src 226 文件 / 47,770 行 / 估算 956 页；scripts 297；tests 70；docs 248 篇；`submitted=false`。
- `ip_asset_manifest_v171.tsv/.json`：**1,067 个文件 / 74,717,928 字节 / combined_sha256 `accf7e65e9c9fcadecec994a2c999608ba9f0926e3212ba9864ef91019e7251c`**；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v171.py`：`ok=true`、`issues=[]`（含 README、文档 token、NOTICE 三处同步、数据契约、学段包、来源批次、教师包评审等全部检查）。
- 全量测试：`python -m unittest discover -s tests` → **587 tests OK（skipped=2）**；新增 `tests/test_v71.py`（14 项），同步旧测试的活数据口径，历史冻结报告断言保持原值。

## 5. 未完成事项与下一步

- **P0（真实使用前必须完成）**：真实试点伦理/学校审批、监护人同意与 DPIA；用真实匿名数据完成 ≥300 人校准后再启用 CAT 或“精准”表述；提交软著/作品登记/商标/时间戳，并取得执业律师对 AI 辅助与许可的书面意见。
- **P1（未来迭代）**：按 `junior_gap_queue_v171.tsv` 优先补 `junior_core` 义项（缺 1,084 词）与短语（缺 1,033 词）；补齐其余学段的三层深度；对教师包 demo 做真人教师试用与反馈；完成 500 条真人教师盲评并公开一致性与分歧处理结果；用真实匿名作答日志产出效度报告。

## 6. 构建产物

- `dist/cijie_grading-1.71.0-py3-none-any.whl`
- `dist/cijie_grading-1.71.0.tar.gz`
- `dist/cijie-1.71.0-data-contract.zip`
- `dist/cijie-1.71.0-stage-packs.zip`
- `dist/cijie-1.71.0-evidence-pack.zip`
- `dist/SHA256SUMS_v1.71.0.txt`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.71.0`（资产与哈希以发布页为准）