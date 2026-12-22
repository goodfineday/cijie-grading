# 真实人类外部效标验证：中国英语学习者 L2 习得年龄（EXT-AOA-1.0）

> **一句话边界**：这是用真实中国英语学习者的 L2 习得年龄（AoA）常模做的**方向性外部效标验证**（1,740 词匹配，CJI 与 AoA Spearman 0.4690）。它不是中国课程标准效度，不是独立教师盲评，也不是真实学生试测。

## 1. 数据来源与许可

- Wang, J., & Chen, B. (2020). *A Database of Chinese-English Bilingual Speakers: Ratings of the Age of Acquisition and Familiarity*. Frontiers in Psychology, 11, 554785. DOI [10.3389/fpsyg.2020.554785](https://doi.org/10.3389/fpsyg.2020.554785)，PMCID PMC7530938。
- 许可：**CC BY 4.0**。原始补充材料 `Table_1.xlsx` 仅本地留存用于计算，`.gitignore` 排除，**不在仓库/发布包中再分发**；仓库只保留聚合报告与完整署名。
- 报告：[`reports/v1.17/external_aoa_validation.json`](../reports/v1.17/external_aoa_validation.json)。复跑：

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python -m cijie external-validation `
  --aoa-xlsx reports\v1.16\external_data\Table_1.xlsx `
  --lexicon data\cijie_lexicon.tsv --out reports\v1.17 --bootstrap 2000
```

## 2. 结果

| 指标 | 结果 |
|---|---:|
| 常模词数 / 词库词数 / 匹配词数 | 1,835 / 15,745 / **1,740**（匹配率 94.8%） |
| L2 AoA vs CJI Spearman | **0.4690**；95% Bootstrap CI [0.4286, 0.5033] |
| L2 AoA vs GAI Spearman | **0.4758**；95% Bootstrap CI [0.4355, 0.5096] |
| 方向自检：AoA vs 熟悉度 | **−0.8242**（负相关，符合“越晚习得越不熟悉”） |
| AoA vs 词长 | 0.3685 |
| AoA 四分位对应平均 CJI | 36.88 → 41.25 → 45.66 → 50.21 |
| 阶段 AoA 均值（S1→S6） | 12.03 → 13.23 → 14.00 → 14.31 → 14.48 → **14.45** |
| 学段 AoA 均值（G1→G7） | 12.37 → 13.17 → 13.43 → 13.94 → 14.11 → 14.35 → **14.36** |

- 分阶段均值在 S1–S5 递增，但 **S6 比 S5 低 0.03 岁**；G1–G7 递增（G7 比 G6 高 0.01 岁）。报告如实记录 `stage_means_strictly_increasing=false`、`grade_means_strictly_increasing=true`，不强行修饰。
- 按真实人类习得年龄从早到晚分四组，CJI 均值单调上升（36.88 → 41.25 → 45.66 → 50.21），说明算法排序与真实二语习得顺序方向一致。

## 3. 怎么解释

**可以说**：
- CJI/GAI 与真实中国英语学习者的 L2 习得年龄存在中等正相关，且方向正确；
- 这是独立于作者锚点/留出集和 AI 合成数据的**真实人类外部数据**；
- 算法含有词频、词长等与 AoA 相关的信息，但不是 AoA 的复制：相关 0.49 表明仍有大量独立方差。

**不能说**：
- 不能说“已通过中国课标/教材效度验证”；
- 不能说“1,740 词经过真实学生试测”或“教师盲评通过”；
- 不能把 0.47 当作高精度预测；AoA 评分集中在约 9.6–17.0 岁，存在范围限制，会压低相关；
- S6 的小幅回落可能来自词数较少、AoA 常模中高阶词稀疏与抽样波动，不做过度因果解释。

## 4. 仍然保留的边界

1. 这不是直接难度评分，而是 L2 习得年龄与熟悉度常模；课程难度还受教材编排、任务与语法影响。
2. 常模只 1,835 词，高阶学术/文学词样本有限；G7 匹配 129 词，S6 匹配 57 词。
3. 仍未完成独立教师盲评、真实学生作答与预注册外部效度；AI 模拟结果（`docs/AI_VALIDATION.md`）只作内部预验证。
4. 下一步仍按 `docs/VALIDATION_PROTOCOL.md` 做真人验证；小程序匿名作答可走 `feedback-report` 数据闭环。