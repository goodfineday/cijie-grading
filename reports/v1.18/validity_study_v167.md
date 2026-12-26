# 词阶 CiJie v1.67 效度管线自检报告（AI 模拟学生作答）

> **重要声明**：本报告使用 `synthetic_demo`（AI 模拟学生作答），`synthetic=true / human_data=false / real_evidence=false`。仅用于验证 Rasch、2PL、信度与 DIF 工具链可运行，**不是**真人试点或真实效度证据，不得用于对外宣称真人验证。

- 模拟设计：`junior_core` 预设抽 100 词 × 300 名模拟学生 = 30000 条作答；随机种子 20261227；两组各 150 人。
- 生成机制：θ~N(0,1)，b=clip(1.8·z(CJI), ±2.2)，a=exp(N(0,0.25²)) 截断 [0.6, 2.0]；题项 frost, hope, labor 对 B 组注入 +1.0 logit 的 DIF 用于检验管线灵敏度。

## 1. Rasch 1PL 与效标相关（已有管线）
- 样本充分性：`pilot`（模拟数据为 pilot 级工具自检）。
- Rasch 收敛：True；有效题项 100；有效被试 300。
- 题项分离信度：0.9894；被试分离信度：0.9385。
- Spearman ρ(Rasch, CJI) = 0.9752，95% CI [0.9546, 0.9832]（仅模拟机制下）。
- Spearman ρ(Rasch, GAI) = 0.9664；ρ(Rasch, Zipf) = -0.4706。

## 2. 信度（完整作答矩阵）
- Cronbach α = 0.9384；分半信度：{'odd_even_spearman': 0.8889, 'spearman_brown': 0.9412}；完整作答人数 300。

## 3. 2PL MML-EM（v1.67 新增）
- 收敛：True（迭代 23 次，求积节点 9）。
- 区分度 a：均值 1.317，范围 [0.5083, 2.636]。
- 恢复模拟真值：难度 ρ=0.9771, r=0.9814, RMSE=0.3358；区分度 ρ=0.7828, r=0.7555, RMSE=0.4109。
- 说明：恢复度仅针对模拟真值，检验估计器实现正确；不代表真人在家标定的参数精度。逐题结果见 `validity_study_v167_2pl.tsv`。

## 4. Mantel-Haenszel DIF 筛查（v1.67 新增）
- 注入 DIF 题项：frost, hope, labor；检出 B/C 级题项 4 个：frost, hope, labor, marriage。
- 注入题项命中 3/3；非注入误报 1 个。
- 说明：此处的“命中”仅是已知注入效应的管线灵敏度测试，不是真人群体公平性证据；逐题结果见 `validity_study_v167_dif.tsv`。

## 5. 真实效度下一步
- 使用 `cijie pilot init --preset junior_core --participants 50 --items 100` 生成空白采集包；
- 取得监护人/学校知情同意后收集匿名真人作答；
- 运行 `cijie pilot analyze --input responses.csv --out reports/pilot --cohort real --attest-real`，届时才会生成 `data_origin=real`、`real_evidence=true` 的报告。
