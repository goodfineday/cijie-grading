# 词阶 CiJie v1.68 效度压力测试报告（AI 模拟学生）

> **声明**：本报告全部为 `synthetic_demo`，`synthetic=true / human_data=false / real_evidence=false`。仅用于验证工具链在更大规模、含缺失/随意作答/DIF 条件下的行为，**不是**真人效度证据。

- 设计：1000 名模拟学生 × 120 题 = 120,000 条计划作答；缺失单元 1946；随意作答者 31 人（3%）；部分缺失者 56 人（5%，缺失 30% 题项）。
- 生成机制：theta~N(0,1); b=clip(1.6*z(CJI)+N(0,0.15^2),±2.4); a=exp(N(-0.05,0.28^2)) clipped [0.55,2.2]; 2PL + 4 DIF items + 3% careless + 5% partial missing

## 1. 2PL MML-EM 恢复与拟合
- 收敛：True；迭代 30 次。
- 难度恢复：ρ=0.9929, r=0.9925, RMSE=0.2365。
- 区分度恢复：ρ=0.8957, r=0.9081, RMSE=0.1628。
- CJI 与估计难度 ρ=0.9889（模拟生成机制下）。
- 题项拟合：平均 outfit=0.9593，平均 infit=0.9897；outfit/infit>1.5 的题项 0 个。
- 边际信度：0.9607；完整作答者 α=0.94；分半 Spearman-Brown=0.9412。
- 人拟合：正常模拟学生平均 outfit=0.9049；随机作答者平均 outfit=2.6328。

## 2. MH-DIF 压力测试
- 注入 4 个 DIF 题项（对 B 组 +1.0 logit）：annual, photonic, construe, depressed。
- 检出 B/C 级 4 个：annual, construe, depressed, photonic；注入命中 4/4；非注入误报 0 个。
- 零 DIF 重复模拟（20 次 × 300 人 × 40 题）每题目平均误报率：0.0213。

## 3. 校准准入护栏演示
- 对本次模拟数据请求 `calibration_gate`：eligible=False；拒绝原因：data_origin_not_real, ethics_not_approved, guardian_consent_missing, human_review_missing, analysis_not_pre_registered。
- 规则：只有真实数据、≥300 人、≥40 题、伦理批准、监护人同意、真人复核、预注册分析全部满足，才允许进入正式阈值校准。

## 4. 诚实边界
- 以上所有数字都是模拟条件下的管线自检；不得对外表述为“真实学生效度”“真人 DIF”或“教学增益”。
- 真实效度仍需按 `docs/PILOT_PROTOCOL_v1.68.md` 完成伦理审查、知情同意、匿名采集与真人分析。
