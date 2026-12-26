# v1.69 学习增益实验模拟报告（synthetic）

- 性质：**合成演示**，`synthetic=true`、`human_data=false`、`real_evidence=false`。
- 样本：处理组 120，对照组 120；延时后测可用 230 人（缺失率 0.0417）。
- 处理组前测/后测均值：55.893 → 62.447；对照组：54.609 → 56.865。

| 指标 | 结果 |
|---|---:|
| 组间增益差（处理−对照） | 4.2978 分 |
| 增益差 bootstrap 95% CI | [2.9301, 5.5047] |
| 增益 Cohen's d | 0.8104 |
| 调整后组间后测差（以 pre 为协变量近似） | 4.4084 分 |
| 延时保持增益差（delayed−post） | 2.7716 分 |

- 校准护栏：`eligible=False`，原因 `['data_origin_not_real', 'n_participants_lt_300', 'n_items_lt_40', 'ethics_not_approved', 'guardian_consent_missing', 'human_review_missing', 'analysis_not_pre_registered']`。
- 真实数据护栏自检：`ok=False`，`real data requires --attest-real confirmation`。

> 结论：数值只能说明分析管线可运行、合成设计下处理组相对对照组提升更多；**不能**当作真实教学效果、产品宣传或论文证据。真实试点必须使用已获伦理审批、监护人同意与预注册的真实匿名数据。
