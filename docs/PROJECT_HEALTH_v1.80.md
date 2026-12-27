# 词阶 CiJie 项目健康总览（v1.80）

> 版本 1.80.0；算法冻结 CGF-1.4 / CiJie-2.2；主词库 15,753 词；证据级别 `synthetic_ai_assisted`，`human_reviewed=False`，`calibrated=False`，`real_student_data=False`。

| 维度 | 状态 |
|---|---|
| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（主库未修改） |
| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；义项 + 短语双层完整 **300/300（100%）**（含 58 条学习端补充层：28 条义项 + 30 条短语） |
| 输出反馈（v1.80 重点） | 拼写错因诊断 8 类（少字母/多字母/相邻写反/元音混淆/字母替换/多处差异/正确/未作答）；中译英自动预检 6 种判定（exact/likely_ok/too_short/missing_target/partial/empty）；错因统计 + 错词本（周报打印 + Markdown 导出）；规则只做学习提示，不是自动评分或教师评分 |
| 离线学习应用 | `dist/cijie-learning-loop-v1.80.html`，702,902 字节；SHA-256 `c13ebdc4e0787563ed4480c0479cd79e0a047c1acc1653937ab518efdf21dbd5`；无网络、无第三方资源、0 内嵌音频；状态格式 `cijie-learning-app-state-1.2`，兼容 1.1（v1.79）与 1.0（v1.78）迁移 |
| 学习应用审计 | passed=True，30 项检查，issues=[]；JS 语法通过=True；Node 桩 DOM 冒烟 ok=True |
| 内容 lint 2.0 | passed=True；blockers=0；1,670 条例句/译文；同词跨层例句复用 **0 组**（v1.79 为 8 组，改写 8 条用法例句后清零）；跨词共享短语 23 组；警告 1 类（24 条跨词相同中文译文）；适龄敏感词命中 0；英文平均 8.09 词/最长 13 词 |
| 错词本工具 | `dist/cijie-v1.80-mistake-book.html`（5,664 字节）与 `docs/MISTAKE_BOOK_v1.80.md`；AI 构造示例 4 词，`synthetic=true / real_human_data=false` |
| 试点伦理与教师工具包 | 试点方案 + 伦理同意/学生 assent/DPIA + 教师抽检工具（60 词分层空白表）+ 可用性问卷（`awaiting_human_data`）+ AI 规则预审（60 词，`synthetic=true / human_review=false`，均分 {'meaning_accuracy': 5.0, 'example_naturalness': 4.82, 'translation_naturalness': 4.82, 'age_appropriateness': 5.0, 'level_fit': 5.0}，11 词优先复核） |
| 分级阅读 | 6 篇 G3/G4 短文，own-band 可解码性 ≥95%；G1/G2 的 31 篇低可解码修复队列仍未改写 |
| 原创音频 | 300 行录音脚本 / 0 个随包音频；本地朗读仅调用系统 speechSynthesis |
| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 真实可用性答卷 0 / 伦理审批未办；合成 6 周走查 13,328 次模拟交互（识别 63.1% / 输出 48.3% / 错词加练 2,810 次）仅为软件压力测试，不是学习效果证据；`calibration_gate.eligible=false`；11 档预设与 6 周营主题不是官方课标；AI 预审不冒充真人；不宣称绝对零法律风险 |
| 仍待完成 | 真人教师抽检执行与内容返修；真实学生匿名试点；G1/G2 31 篇短文可解码性改写；G4–G7 与 Top 2,000/3,000 深度；原创音频；律师意见/软著/商标/DOI |

全部 AI 辅助内容与模拟预审仍为 `synthetic=true / human_review=false`；空白试点表、AI 预审与合成示例均不冒充真人数据；本版本不宣称绝对零法律风险。
