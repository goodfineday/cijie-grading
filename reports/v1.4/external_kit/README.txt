外部盲评工具包（自动生成）
1. 把 rater_1.csv ... rater_N.csv 分别发给独立评分者；不要发送 blind_key.csv。
2. 评分者只看到 blind_id、word 与 1–6 难度分，不看到算法分、锚点阶段或他人评分。
3. 回收后按 blind_id 汇总为 ratings.csv：第一列为 blind_id，其余每列一名评分者（数值 1–6）。
4. 一致性：python -m cijie irr ratings.csv --level ordinal
5. 学习者作答导入见 docs/EXTERNAL_VALIDATION_KIT.md 的 Rasch 模板。
