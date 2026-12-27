# 证据状态（v1.81）

> 版本 `1.81.0`；证据级别 `synthetic_ai_assisted`；`human_reviewed=false`、`real_student_data=false`、`calibrated=false`、`calibration_gate.eligible=false`。真实学生数据 0、真人教师评分 0、真实可用性答卷 0。

## 1. 证据一览

| 证据 | 结果 | 性质 | 能说明什么 | 不能说明什么 |
|---|---:|---|---|---|
| AI 模拟教师预审（60 词分层） | flagged 0，五维均分 5.0 | `synthetic=true / human_review=false / real_teacher_data=false` | 内容规则自检通过、可用于真人抽检排序 | 不是真人评分，不代表语言质量已被教师认可 |
| 模拟班级 6 周走查 | 12 名模拟学生；10 人完成 42 天；平均 39.67 天；总正确率 70.61%；拼写 68.64%；已掌握 91.25 词；阅读 2.75 篇；报告 Markdown 全部生成 | `synthetic=true / human_review=false / real_student_data=false` | 42 天计划、听写、周输出任务、多档案与报告链路能跑通 | 不是学习效果证据、不是学习效果实验，不能用于宣称提分或教学成效 |
| 300 词内容 lint | 1,670 条例句/译文，0 blockers；跨词重复例句 0、跨词相同中文译文 0、同词跨层复用 0、敏感词 0 | 规则审计 | 规则与去重达标 | 不等于真人语言质量认可 |
| 全库 lint 基线 | 23,433 条例句/译文 + 91 篇短文，0 blockers；80 组重复例句、89 组重复中文译文、126 条敏感词、522 条短语屈折未命中为警告 | 规则审计 | 建立了可复现基线 | 警告仍需 v1.82 分化与教师抽检 |
| 离线应用审计与 JS 冒烟 | 13 项审计通过、issues=[]、Node 桩 DOM 冒烟 ok | 软件测试 | 离线、无外链、状态迁移、报告与备份可用 | 不是用户研究 |

## 2. 证据分级口径

- `evidence_level = synthetic_ai_assisted`：全部释义、例句、译文、义项、短语、用法、短文、课程任务与 AI 预审均为项目原创或 AI 辅助原创，未冒充实测。
- `human_reviewed = false`；`calibrated = false`；`calibration_gate.eligible = false`。
- 0 条真人教师评分；0 条真实学生数据；`awaiting_human_data`。

## 3. 可以说什么、不可以说什么

**可以说**：本项目是一个可离线运行、可复现、内容规则自检 0 blockers 的 6 周英语学习课程原型；300 词样板在词义、例句、译文、用法、义项、短语、拼写与中译英输出上完整；全部内容与模拟证据均标注 `synthetic=true / human_review=false`。

**不可以说**：不能宣称真实学生已验证、真实效度已验证、真人教师双评已完成、保证提分、完全零法律风险；AI 模拟评审不能改写为真人评分；模拟班级不能写成学习效果实验。

## 4. 下一步拿到真实证据（0 → 1）

1. 用 `docs/TEACHER_REVIEW_KIT_v1.80.md` 的 60 词分层空白表做 ≥1 轮真人教师盲评（`teacher_review_sheet_v180.csv`，`human_required`）。
2. 用 `docs/PILOT_PROTOCOL_v1.80.md`、`docs/ETHICS_CONSENT_v1.80.md` 完成监护人同意、学生 assent、DPIA 与匿名编号，开展 ≥1 个班的前后测。
3. 用 `docs/USABILITY_SURVEY_v1.80.md` 收集真实可用性问卷（当前 `awaiting_human_data`）。
4. 真实数据达到门槛后，才可运行 Rasch/2PL 校准与效度报告；在此之前保持 `calibrated=false`、`calibration_gate.eligible=false`。

## 5. 边界

报告与课程任务不排名、不预测成绩，不用于考试或高利害决策；11 档学段预设与 6 周主题是项目原创适配，不是官方课标；不宣称绝对零法律风险。
