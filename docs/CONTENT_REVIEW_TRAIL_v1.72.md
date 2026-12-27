# v1.72 内容审校与留痕报告

生成日期：2026-12-27  
性质：**AI 模拟教师按确定性规则逐条留痕，不是真人教师审校**；`synthetic=true / human_review=false`。

## 1. 逐条审校台账

- 文件：`reports/v1.18/content_review_ledger_v172.tsv`（汇总 `content_review_summary_v172.json`）。
- 规模：**22,813 条** = 核心 15,753 + 用法 3,085 + 义项短语 3,884 + 短文 91。
- 审校者：`ai_sim_teacher_v172`（`reviewer_type=ai_simulated_teacher`），日期 2026-12-27。
- 结论：22,813 条全部 `pass_rubric`；这是规则门槛通过，不代表语义零错误。
- 每条均标记 `synthetic=true / human_review=false`；无任何真人填写记录。

## 2. 500 条分层 AI 模拟审校

- 文件：`reports/v1.18/ai_human_sim_review_v172.json`；样本：core 147 / usage 140 / sense 61 / phrase 61 / passage 91。
- 总均分 **4.983**，pass≥4 = 1.0，below4 = 0，全 5 分率 0.952；精确一致率 0.988（2000 个评分格），PABAK 0.996（加权 kappa 因评分高度集中为 0.0，不具解释力，如实披露）。
- 低 5 分维度：age_fit 19 格、translation 4 格、accuracy 1 格；规则代理只覆盖可机检维度，不能替代真人语义/适龄性审校。
- 原始样本与双评：`sources/v1.72/review_sample.json`、`review_rater_a.json`、`review_rater_b.json`。

## 3. 真人复核工具（尚未填写）

- `scripts/make_human_review_kit_v172.py` 生成 500 行空白盲评表 `reports/v1.18/human_review_worksheet_v172.tsv` 与 `human_review_kit_v172.json`。
- `scripts/analyze_human_review_v172.py` 仅接受带 `human_rater_id` 的真人填写结果；传入模拟 rater 会报“缺少 human_rater_id”，这是刻意防误用。
- **尚无任何真人填写数据**；不得把本报告写成真人双评或全库错误率证据。

## 4. 复核优先队列

- `content_remediation_queue_v172.tsv/.json`：flagged 1,136 / exported 300；high 0 / medium 403 / low 733。
- 阈值调整（译文长度比 0.60–3.8）已消除 5 条健康译文误报；剩余以 `template_opening` 规则为主，红旗不等于确认错误。

## 5. 边界

- AI 模拟审校、500 条规则代理与 22,813 条台账只能作为工程自检与真人复核排序依据。
- 真实双评需 2 位独立真人教师、盲评与分歧仲裁；现有空白表已备，但尚未实施。
