# v1.73 真人复核工具包（尚未填写）

日期：2026-12-27。当前**尚无任何真人填写数据**；本工具包仅准备材料。

## 1. 已生成材料

- `reports/v1.18/human_review_worksheet_v173.tsv`：**500 行**空白盲评表（`human_rater_id`、四项 1–5 评分与评语列均为空）。
- `reports/v1.18/human_review_kit_v173.json`：样本元数据、评分维度、使用说明。
- 样本分层：core 147 / usage 140 / sense 61 / phrase 61 / passage 91；抽样与 AI 模拟 500 条一致，便于对照但不共享评分。

## 2. 使用流程

1. 至少 2 位独立真人教师，分别用不同 `human_rater_id` 填写同一表，不互看结果。
2. 评分维度：accuracy、naturalness、age_fit、translation（1–5），并给 `human_comment`。
3. 运行 `python scripts/analyze_human_review_v173.py --input <填写后的.tsv>`（脚本要求 `human_rater_id`，缺列会报错）。
4. 计算一致率、加权 kappa 与分歧条目，进入仲裁与复核队列。

## 3. 边界

- 空白表未填前不得声称真人盲评完成；AI 模拟审校只用于工程自检。
- 真人数据涉及教师隐私与学校审批；不得公开个人评分原表，只发布聚合结果。
- 500 条是抽样复核，不是全库错误率普查。
