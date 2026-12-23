# 真人研究工具箱与 AI 多种子复核（v1.25）

> 再次强调：`ai_human_study_v124/v125` 全部是 AI/随机模拟（`synthetic=true`），**不是真人研究**。本文件提供的是真人采集工具与复现说明。

## 1. AI 多种子稳定性复核

`scripts/ai_human_study_v125.py` 用 5 个随机种子重复“2 教师 × 300 条 × 6 维盲评”和“45 人 × 200 词 × 4 周重测”，检验统计管线是否对种子敏感：

| 指标 | 最小值 | 平均值 | 最大值 |
|---|---:|---:|---:|
| 教师总分 α | 0.9297 | 0.9391 | 0.9472 |
| 教师总分 ICC | 0.9304 | 0.9396 | 0.9476 |
| 单维最低 ICC | 0.7438 | 0.7697 | 0.7897 |
| 重测总分 ICC | 0.9600 | 0.9702 | 0.9785 |
| 题目通过率 r | 0.8778 | 0.8939 | 0.9145 |
| 重测 SEM | 5.15 | 6.39 | 7.38 |

解读：在模拟假设下管线对随机种子不敏感；这**不**说明真人信度会一样高，只说明脚本与统计公式稳定。单维最低 ICC 偶尔低于 0.75（最低 0.744），提示“版权安全/搭配自然”维度在真人培训中仍是重点。

## 2. 真人研究工具箱

运行：

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\human_study_kit.py --out-dir reports\v1.18\human_study_kit
```

生成：

| 文件 | 用途 |
|---|---|
| `teacher_rating_template.csv` | 300 条匿名条目，两位教师分别填 `R1`/`R2` 与 6 维 1–5 分 |
| `student_retest_template.csv` | 45 名学生匿名编号 × 200 词前后测 0/1 记录 |
| `CONSENT_TEMPLATE.md` | 知情同意与匿名化模板（需学校/律师调整） |
| `README.md` | 采集步骤与分析命令 |

采集完成后用 `scripts/human_study_real_analyze.py` 分析；脚本会拒绝缺值、非法分值、评分者不足 2 人、学生不足 10 人等文件，并输出 α/ICC、重测 ICC 与 SEM。

## 3. 操作红线

1. 不收集姓名、手机号、身份证号、住址；只用匿名编号。
2. 教师独立盲评，不互相商量；分歧需第三人仲裁并记录。
3. 学生可随时退出，不影响成绩。
4. 不得把 AI 模拟结果改个文件名当作真人数据提交或宣传。
5. 真人结果需报告缺失与退出情况、95% CI；本工具箱只算点估计。
## 4. v1.26 端到端演练（AI 模拟，非真人）

新增 `scripts/human_study_pilot_v126.py`，用**与真人完全相同的 CSV 字段**生成模拟填写文件：

- `reports/v1.18/human_study_kit/teacher_rating_pilot_synthetic.csv`：2 名模拟评分者 × 300 条 × 6 维。
- `reports/v1.18/human_study_kit/student_retest_pilot_synthetic.csv`：45 名模拟学生 × 100 词 × 4 周。

再调用 `human_study_real_analyze.py` 的 `analyze_teacher` / `analyze_student`（真实数据校验与统计函数），输出 `reports/v1.18/human_study_pilot_v126.json`：

| 指标 | 演练值 |
|---|---:|
| 教师 Krippendorff α(interval) | 0.9021 |
| 教师 ICC(2,1) | 0.9029 |
| 学生总分 Pearson | 0.9627 |
| 学生总分 ICC(2,1) | 0.9602 |
| SEM | 3.66 |

**这些是模拟演练值，不是真人研究结果**；输出文件已把 `is_real_data` 覆盖为 `false`、`synthetic_pilot` 设为 `true`。这次演练证明的是：模板 → 模拟填写 → 校验 → 统计 → 报告这条链路能跑通，等真实采集后把文件换成匿名真实 CSV 即可。

## 5. v1.27 多评分者与 Bootstrap CI 演练（AI 模拟，非真人）

- `human_study_real_analyze.py` 现在支持 **≥2 名评分者**（原实现硬性要求恰好 2 名），并新增 `--bootstrap N`：
  - 教师：总分 α、ICC(2,1) 的百分位 95% CI；
  - 学生：总分 Pearson、ICC(2,1)、SEM 的百分位 95% CI。
- 新增 `scripts/human_study_pilot_v127.py`：3 名模拟评分者 × 300 条、45 名模拟学生 × 200 词 × 4 周、200 次 Bootstrap。
  - 教师 ICC(2,1)=0.8928 [0.8743, 0.9058]；α=0.8915 [0.8727, 0.9049]。
  - 学生 Pearson=0.9776 [0.9582, 0.9877]；ICC=0.9763 [0.9549, 0.9867]；SEM=5.62 [4.41, 7.03]。
- 输出 `reports/v1.18/human_study_pilot_v127.json`，`synthetic_pilot=true / is_real_data=false`；**仍是模拟，不是真人研究**。
