# 词阶 CiJie 项目健康总览（v1.81）

> 版本 1.81.0；算法冻结 CGF-1.4 / CiJie-2.2；主词库 15,753 词；证据级别 `synthetic_ai_assisted`，`human_reviewed=False`，`calibrated=False`，`real_student_data=False`。

| 维度 | 状态 |
|---|---|
| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（主库未改写；仅 sock 译文同步修复） |
| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；义项 + 短语双层完整 **300/300（100%）**（含 58 条学习端补充层：28 条义项 + 30 条短语） |
| 6 周旗舰课程（v1.81 重点） | 6 周 42 天（36 个学习日 + 6 个周复盘日）；6 个周输出任务；多学生独立档案；10 词听写专项（系统 speechSynthesis，0 随包音频）；家长一页纸 / 教师观察摘要 / 6 周结营报告 / 组合报告与 Markdown 导出；全档案备份信封 `cijie-learning-app-backup-1.0`；状态 `cijie-learning-app-state-1.3` 兼容 1.2 / 1.1 / 1.0 |
| 离线学习应用 | `dist/cijie-learning-loop-v1.81.html`，733,506 字节；SHA-256 `61b1f5a91b7584fafc5efc7b1e672713b855cca0174cfb06bd8d201b8c8fc22c`；无网络、无第三方资源、0 内嵌音频；JS 语法与 Node 桩 DOM 冒烟 ok=True |
| 学习应用审计 | passed=True，13 项检查，issues=[]；跨词重复例句 0 / 跨词重复中文译文 0 |
| 300 词内容 lint | passed=True；1,670 条例句/译文；同词跨层复用 0 组、跨词重复例句 0、跨词相同中文译文 0、敏感词 0、英文风格 0；0 blockers |
| 全库 lint 基线 | 23,433 条例句/译文 + 91 篇短文，0 blockers；警告 5 类：跨条目重复例句 80 组、重复中文译文 89 组、敏感词 None 条、短语屈折规则未命中 522 条（列入 v1.82 与教师抽检） |
| 旗舰课程包 | `dist/cijie-6week-course-kit-v1.81.md` / `dist/cijie-6week-course-kit-v1.81.html`；6 周课程地图、周输出任务、家长一页纸、教师观察摘要、结营报告模板、A4 打印 CSS；synthetic=True |
| 错词本工具 | `dist/cijie-v1.81-mistake-book.html`（5,664 字节）与 `docs/MISTAKE_BOOK_v1.81.md`；AI 构造示例 4 词，`synthetic=true / real_human_data=false` |
| AI 模拟教师预审（v1.81） | 60 词分层；flagged=0；五维均分 {'meaning_accuracy': 5.0, 'example_naturalness': 5.0, 'translation_naturalness': 5.0, 'age_appropriateness': 5.0, 'level_fit': 5.0}；`synthetic=true / human_review=false / real_teacher_data=False`；不是真人评分 |
| 模拟班级 6 周走查（v1.81） | 12 名模拟学生；完成 42 天 10 人；平均完成 39.67 天；总正确率 70.61%；拼写 68.64%；已掌握 91.25 词；阅读 2.75 篇；报告 Markdown 全部生成=True；不是学习效果证据 |
| 原创音频 | 300 行录音脚本 / 0 个随包音频；本地朗读与听写仅调用系统 speechSynthesis |
| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 真实可用性答卷 0 / 伦理审批未办；试点工具包 `awaiting_human_data`；`calibration_gate.eligible=false`；11 档预设与 6 周主题不是官方课标；AI 模拟不冒充真人；不宣称绝对零法律风险 |
| 仍待完成 | v1.82 全库 80 组重复例句 / 89 组重复中文译文分化；126 条敏感词教师抽检；真人教师 60 词盲评与合规试点；G1/G2 低可解码短文修复；G4–G7 与 Top 2,000/3,000 深度；原创音频；律师意见/软著/商标/DOI |

全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；AI 预审与模拟班级均不冒充真实数据；本版本不宣称绝对零法律风险。
