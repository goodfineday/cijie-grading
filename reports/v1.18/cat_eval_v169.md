# v1.69 CAT 自适应测评模拟评价（synthetic）

- 性质：**模拟验证**，`synthetic=true`、`human_data=false`、`real_evidence=false`。
- 题库：120 个模拟 2PL 题项（a 0.8–1.8，b -2.2–2.2）；受测者 600 名，θ ~ N(0,1)。
- 设计：CAT 最多 20 题、最少 6 题、SE 目标 0.32、曝光上限 0.25；固定卷 20 题。

| 指标 | CAT | 固定 20 题 |
|---|---:|---:|
| RMSE | 0.3457 | 0.4067 |
| MAE | 0.2738 | 0.3212 |
| 偏差 | 0.0248 | 0.003 |
| 平均后验 SE | 0.3392 | 0.4188 |
| 经验信度 | 0.8789 | 0.8324 |
| 95% CI 覆盖率 | 0.9467 | 0.96 |
| 平均题数 | 18.185 | 20 |

- CAT 停时分布：`{"max_items": 281, "se_target_reached": 319}`。
- CAT 最大单题曝光占比：0.25；使用题项数：103/120。
- 校准护栏：`eligible=False`，原因 `['data_origin_not_real', 'ethics_not_approved', 'guardian_consent_missing', 'human_review_missing', 'analysis_not_pre_registered']`。

> 结论：该模拟表明 CAT 原型可运行且能在部分受测者上提前达到 SE 目标；但模拟参数不代表真实词项，不能据此宣称真实测评效度。
