# 词阶 CiJie v1.67.0 内容审校留痕与证据说明

更新日期：2026-12-26

## 1. 全量 AI 模拟审校留痕

- 脚本：`scripts/review_trail_v167.py`
- 台账：`reports/v1.18/content_review_ledger_v167.tsv`
- 汇总：`reports/v1.18/content_review_summary_v167.json`
- 规模：**21,660 条**
  - 核心释义/例句/译文：15,753
  - 用法易错层：2,535
  - 义项/短语：3,295
  - 分级短文：77
- 结论：全部 `pass_rubric`；审校者为 `ai_sim_teacher_v167`，`synthetic=true`、`human_review=false`。
- 边界：这是确定性规则 + AI 模拟教师逐条留痕，**不是真人审校**；不能用它宣称真人已审核。

## 2. 例句译文与重复审计

- 脚本：`scripts/quality_audit_v167.py`、`scripts/content_quality_audit_v167.py`
- 结果：`reports/v1.18/quality_audit_v167.json`、`content_quality_v167.json`，均 `passed=true`
  - 核心 15,753 / 15,753 含中文译文，0 失败，重复例句 0、重复译文 0；
  - 用法 2,535 / 2,535 含中文译文，0 失败，重复例句 0；
  - 义项/短语 3,295 条中文译文全部唯一（`reports/v1.18/sense_translations_v167.json`，duplicate_zh=0、errors=0）；
  - 全库精确重复例句 `exact_duplicate_examples_all=0`；8-gram 重复比例 0.0017（模板化措辞自检，不等同外部查重）。

## 3. 语义质量 AI 模拟双评（v1.67 新增 80 条增量样本）

- 样本：`sources/v1.67/semantic_sample.json`，**80 条**分层抽样（usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6）；固定随机种子，可复现。
- 两位 AI 模拟评分员：
  - `ai_simulated_semantic_accuracy_rater`：语义准确审校角色；
  - `ai_simulated_age_naturalness_rater`：教学适龄与自然度审校角色。
- 数据：
  - `sources/v1.67/rater_a.json`、`rater_b.json`（独立评分）；
  - `data/cijie_semantic_gold_v167.tsv`（合并字段 + 保守共识 min）；
  - `reports/v1.18/semantic_audit_v167.json`。
- 共识结果：均分 **4.994**，通过率 100%；2 条非满分（`g7_ai_tutor_debate`、`g7_weekly_gazette`，均为适龄性 4 分，原因：G7 两篇篇幅偏长），保留为教师提示，不强行拉满。
- 一致性：320 个评分单元精确一致率 **99.38%**，±1 内一致 **100%**，PABAK **0.9875**；普通二次加权 kappa 为 0.0 左右（全部来自 2 处 5/4 分歧），属于评分高度偏 5 分导致的“病程率悖论”，报告同时给出 PABAK 并说明，不单独用 kappa 误导。
- 与 v1.66 的关系：v1.66 的 120 条完整语义金标准继续保留在 `data/cijie_semantic_gold_v166.tsv` 与 `semantic_audit_v166.json`；v1.67 的 80 条是新增内容与回归样本，两者不混合计算总均分。

## 4. 短文质量审计

- 脚本：`scripts/passages_audit_v167.py`
- 结果：`reports/v1.18/passage_quality_v167.json`，`passed=true`，无 warning / problem。
- 77 篇（每学段 11 篇），共 6,696 词，全部含中文译文与 ≥2 道带答案题；
- 专有名词（144 个 token）单列后词表可识别率 **99.59%**；
- 超学段词占比均值：G1 19.69%、G2 11.97%、G3 3.86%、G4 3.75%、G5 1.62%、G6 0.93%、G7 0%；每篇输出 `above_grade_words` 及中文释义供预教；
- 内部 5/8-gram 重复 9 处仅作模板化自检，不等同外部查重。

## 5. 话题索引精度回归

- 脚本：`scripts/topic_precision_audit_v167.py`
- 结果：`reports/v1.18/topic_precision_v167.json`，119 条金标准回归样本：主话题命中 100%（72/72）、负例特异度 100%（21/21）、覆盖精确检查 100%（26/26）。
- 口径：样本由 AI 模拟教师构造，`label_origin=ai_simulated_teacher`，`synthetic=true / human_review=false`；用于规则回归与明显错误排查，不是全库精确率/召回率估计，也不是真人双盲标注。
- 索引规模：9,166 行 / 8,744 词（55.51%），内容词覆盖 56.22%，多话题词 403。

## 6. 模拟效度证据（不是真人数据）

- 脚本：`scripts/validity_sim_v167.py`；实现：`src/cijie/psychometrics_v167.py`。
- 数据性质：`data_origin=synthetic_demo`、`synthetic=true`、`human_data=false`、`real_evidence=false`；300 名模拟学生（A/B 组各 150）× 100 词 × 2 组参数 = 30,000 条模拟作答。
- 结果：Rasch 1PL 收敛；α=0.9384；奇偶分半 Spearman-Brown 0.9412；2PL MML-EM 23 次迭代收敛，难度恢复 ρ=0.9771、区分度恢复 ρ=0.7828；MH-DIF 对注入的 3 个题项检出 3/3，非注入误报 1 个（`marriage`）。
- 解释边界：仅验证“2PL/信度/DIF 管线在已知数据生成机制下能正确工作”，不能用于宣称真实学生样本上的参数精度、模型拟合或考试公平性；真实结论必须等待真人试点数据。

## 7. 真人审校工具包（待采集）

- 工作表：`reports/v1.18/human_review_worksheet_v167.tsv`（80 行，空白评分列，不预填 AI 分数，避免锚定）；
- 说明：`docs/HUMAN_REVIEW_KIT_v1.67.md`；
- 汇总：`scripts/analyze_human_review_v167.py`，只接受两位真人完整填写，输出 `human_review_summary_v167.json`；
- 当前状态：**尚未采集任何真人评分**，`human_review` 仍为 false。

## 8. 仍存在的质量短板

1. 语义金标准与语义双评均为 AI 模拟（规则分离角色、独立评分、共识合并），不是真人双盲；
2. 80 条增量样本 + v1.66 的 120 条完整样本，仍不足以代表全库 15,753 + 2,535 + 3,295 + 77 条内容；
3. 话题金标准为 119 条 AI 模拟回归样本，话题覆盖 55.51%，大量通用/低频词未标注；
4. 留出探针 `junior_core` 65.0% 是真实短板；
5. 低学段短文超学段词占比 G1 19.69%、G2 11.97%，仍需课堂预教；
6. G7 两篇新增短文篇幅偏长（136.9 词/篇均值下的较长文本），教师可按班级情况选用。