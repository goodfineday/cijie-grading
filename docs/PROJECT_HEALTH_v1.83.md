# 词阶 CiJie 项目健康总览（v1.83）

> 版本 1.83.0；算法冻结 CGF-1.4 / CiJie-2.2；主词库 15,753 词；证据级别 `synthetic_ai_assisted`，`human_reviewed=False`，`calibrated=False`，`real_student_data=False`。

| 维度 | 状态 |
|---|---|
| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（v1.83 未改写冻结主内容库） |
| 学习引擎 2.0 | 6 学段 × 7 维能力图谱；4 条多入口路径；28 题定级；每日 10–20 分钟计划；[1, 3, 7, 14] 天间隔复习；5 级掌握度；家长摘要；教师离线班级报告 |
| 离线应用 | `dist/cijie-learning-loop-v1.83.html`，343,858 字节；SHA-256 `ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7`；无网络、无第三方资源、0 随包音频；审计 20 项 passed=True |
| 语义预审 | 300 卡检查，标记 0 卡；代码计数 {} |
| 回归校准 | 420 探针；规则可检出召回 100.0%；干净误报 0.0%；语义错配复制检测 100.0%；真实语义错配规则检出 0.0%（盲区，需真人/语义模型） |
| 人工复核工作台 | `reports/v1.18/review_workbench_v183.csv` 共 375 行，全部 `pending_human_review`，已复核 0 行；AI 仅给处置提示 |
| 音频权属清单 | 600 行（单词 300 + 例句 300）；随包音频 0 个（0 个随包音频）；状态 `pending_own_recording_or_buyout_license` |
| 教师班级报告样例 | SYN-S01 / SYN-S02 合成状态，`synthetic=true / human_review=false / real_student_data=false`；真实学生数据 0 |
| 内容 lint 基线 | v1.82 全库 0 blockers / 5 warnings；375 行待人工复核 |
| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 伦理审批未办；试点状态 `awaiting_human_data`；`synthetic=true / human_review=false`；AI 模拟不冒充真人；不宣称提分或绝对零法律风险 |
| 仍待完成 | 375 行人工复核回填；真实教师评审与真实课堂试点；真实语义错配检测；原创音频或买断 TTS；律师意见 / 软著 / 商标 / DOI |

全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；本版本不宣称绝对零法律风险。
