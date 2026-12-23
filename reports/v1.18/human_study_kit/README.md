# 真人研究工具箱（v1.25）

1. `teacher_rating_template.csv`：把 `rater_id` 分别填 `R1`、`R2`，两位教师各自独立盲评；6 个维度填 1–5 整数。
2. `student_retest_template.csv`：每行一名学生的一个词，`time1_0_1`/`time2_0_1` 填 0 或 1，匿名编号配对。
3. 采集完成后运行：

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\human_study_real_analyze.py `
  --teacher reports\v1.18\human_study_kit\teacher_rating_filled.csv `
  --student reports\v1.18\human_study_kit\student_retest_filled.csv `
  --out reports\v1.18\human_study_real_result.json
```

4. 分析脚本会拒绝含空值、非 1–5 分或没有两名评分者的文件，并输出 α/ICC、重测 ICC 与 SEM。
5. 请勿把 `ai_human_study_v124/v125` 的模拟结果当成真人结果提交。
