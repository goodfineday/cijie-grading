# 真人教师证据工具包 v1.77.0（第一阶段）

> 状态：`awaiting_human_data`，0 条真人评分。本工具包不涉及学生个人数据，先把“真人教师是否认可”这一层证据做起来，再考虑学生匿名试点。

## 1. 分层内容复核

- 工作表：`reports/v1.18/teacher_review_worksheet_v177.tsv`，共 264 条分派 = 240 条主评 + 24 条重叠锚题（10%）。
- 分派：T1/T2/T3 三位教师，每人约 80–88 条；重叠锚题交叉分派用于一致性估计。
- 维度（1–5）：准确性、自然度、年龄适宜性、译文质量；错误标签可选 `meaning/grammar/naturalness/translation/age/sensitive/other`。

## 2. 词目难度成对比较

- 工作表：`reports/v1.18/teacher_pairwise_difficulty_v177.tsv`，共 40 对（G2 vs G3 30 对，G1 vs G2 10 对）。
- 用途：在不采集学生数据的前提下，先检验“学段越高词越难”的先验是否得到教师判断支持，为 G2/G3 均值倒挂审计提供外部参照。

## 3. 回收与分析

```bash
python scripts/analyze_teacher_review_v177.py
```

分析脚本会先检查真填写数量；未填写时如实输出 `awaiting_human_data`，填写后才计算均分、通过率、重叠一致率与成对比较一致率。
