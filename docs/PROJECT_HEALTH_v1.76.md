# 词阶 CiJie 项目健康总览（v1.76）

本文件由 `scripts/project_health_v176.py` 生成。

## 1. 词库与内容

- 主词库：**15,753**；IPA 覆盖 **100.00%**
- 核心原创内容：**15,753**（G1–G7 覆盖 100%，中文译文 100%）
- 义项/短语：**4,535**（{'sense': 1921, 'phrase': 2614}）
- 用法易错层：**3,145 条 / 2,852 词**；分学段 {'G1': 251, 'G2': 414, 'G3': 1057, 'G4': 415, 'G5': 481, 'G6': 390, 'G7': 137}；top500/1000/2000/3000/5000 覆盖 100.00% / 100.00% / 95.95% / 83.47% / 55.08%
- 分级短文：**91 篇**（每学段 13）；审计 passed=True，可识别率 0.9958；预教清单 263 行
- 话题索引：**9,314 行 / 8,848 词（56.17%）**（v1.68 为 9,166 行 / 8,744 词 / 55.51%）
- 学段学习包：{'presets': 11, 'rows': 31100, 'with_core': 31100, 'with_sense': 11082, 'with_phrase': 12794, 'with_usage': 23128}

## 2. 内容质量与复核

- 质量审计：passed=True；核心 15753 条 / 缺译文 0 / 重复例句 0；用法 3145 条 / 缺译文 0 / 重复例句 0；senses/phrases 4535 条，checks_failed=0
- AI 模拟台账：23524 条（synthetic=true / human_review=false）；800 条扩展规则审校均分 4.9916，pass≥4 1.0，below4 0
- 复核优先队列：flagged=1136，导出 300 条（high 0 / medium 403 / low 733）
- 独立留出：junior_core 0.65（52/80）——短板未变

## 3. 测评与学习增益（全部为模拟）

- CAT 模拟：600 名受测者 × 120 模拟题项；平均 18.185 题，RMSE 0.3457（固定 20 题 0.4067），平均 SE 0.3392，95% CI 覆盖 0.9467，最大单题曝光 0.25
- 学习增益模拟：240 名模拟学生；组间增益差 4.2978 分，Cohen's d 0.8104，保持增益差 2.7716 分；`synthetic=True / human_data=False / real_evidence=False`
- 校准护栏：CAT `eligible=False`；学习增益 `eligible=False`
- 历史压力测试（v1.68）：1,000×120 收敛=True，α=0.94，边际信度=0.9607

- 学段深度画像：`reports/v1.18/grade_depth_profile_v176.json` 覆盖 11 档预设 + 7 个原始学段带；junior_core 教学有效实词 1568 个，教学用法/义项/短语覆盖 100.0%/60.52%/64.22%；教学有效目标缺口队列 812 词（三层完整 756 / 48.21%；缺用法 0 / 缺义项 619 / 缺短语 561；已排除非教学目标 232 词）
- 全层来源台账：23,524 行（核心 15753 + 用法 3145 + 义项短语 4535 + 短文 91）；未归因核心 0 / 用法 0

## 4. 资产与治理

- IP 清单：1347 个文件，combined_sha256=57019563bc8354a8b6f5114615e34560907b41b7f8c82415e61ca16e694f9b3f
- 登记统计：源码 247 文件 / 49874 行；脚本 412 个；测试 75 个；均未提交
- 教师包打印讲义：`print_pack.html` 7 文件 + ZIP；自动检查 True，AI 模拟教师评分 4.583/5（synthetic=true / human_review=false；非真人课堂试用）
- AI 模拟专家评审团：综合 4.0/5，阶段 `research_prototype_pre_pilot`（synthetic=true / human_review=false）

## 5. 诚实边界

- 证据分级：evidence_level=synthetic_ai_assisted（AI 辅助原创 + 规则校验 + AI 模拟审校）；human_reviewed=False / real_student_data=False / calibrated=False；本版本仍是 AI 模拟审校，不可对外宣称真人验证。主词库 15,753 词；算法冻结 CGF-1.4，学段框架 GAI-1.2，本轮不改分级模型与词库。
- 真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著、商标、时间戳/公证、Zenodo DOI 均未完成。
- CAT（600 名模拟受测者 × 120 模拟题项）与学习增益（240 名模拟学生）均为合成验证：synthetic=true / human_data=false / real_evidence=false，不是真实效度或提分证据。
- 800 条分层 AI 模拟审校、23524 条规则台账、1,000×120 压力测试均为 AI 模拟/规则代理（synthetic=true / human_review=false），不是真人证据；模拟数据被 calibration_gate 拒绝进入正式校准。
- 证据分级：当前 evidence_level=synthetic_ai_assisted（AI 辅助原创 + 规则校验 + AI 模拟审校）；human_reviewed=False / real_student_data=False / calibrated=False。
- 用法层 3,145 条 / 2,852 词，但 G4–G7 仍薄于 G3（G4 415 / G5 481 / G6 390 / G7 137 条）；junior_core 1,800 词中仍有 812 词至少缺一层（缺用法 0 / 缺义项 619 / 缺短语 561）。
- 教师产品包中的教学法建议、AI 模拟教研意见与家长报告模板均为规则/AI 生成（synthetic=true / human_review=false），不是真人教师课堂实践或经真实学生验证。
- 独立留出探针 junior_core 覆盖 65.0%（52/80）短板未变；11 档预设是启发式预设，不是官方课标。
- G1/G2 短文超学段词占比 18.19%/11.83%，已导出 263 行预教清单缓解，但仍需教师判断。
- IPA 来源为 CMUdict / 拼写变体 / Misaki / 手工校订，按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。
