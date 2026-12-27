# 教师/学生端到端走查（v1.75，AI 模拟）

生成日期：2026-12-27。性质：**AI 模拟走查，不是真人教师访谈、课堂观察或真实学生测试**；`synthetic=true / human_review=false / real_classroom_trial=false`。

## 1. 双学段教师包

| 预设 | 词数 | 用法词 | 义项词 | 短语词 | 预教词行 | 打印讲义 | ZIP |
|---|---:|---:|---:|---:|---:|---|---|
| `junior_core` | 40 | 40 | 18 | 25 | 40 | PASS | PASS |
| `senior_core` | 40 | 40 | 40 | 40 | 40 | PASS | PASS |

## 2. SDK 检索与 CAT 流程

- v1.75 新增义项/短语涉及的 **40** 个词头，`lookup_word` 成功 **40/40**。

| 模拟学生 | 步数 | 完成 | 作答题数 | theta | SE | 停止原因 | 参数性质 |
|---|---:|---|---:|---:|---:|---|---|
| `junior_sim_student_high_accuracy` | 18 | True | 18 | -0.0665 | 0.3296 | `max_items` | synthetic_parameters=true / real_evidence=false |
| `senior_sim_student_mixed_accuracy` | 18 | True | 18 | -2.2216 | 0.4163 | `max_items` | synthetic_parameters=true / real_evidence=false |

## 3. 自动检查

| 检查 | 结果 |
|---|---|
| `both_packs_ready` | PASS |
| `senior_pack_has_senses` | PASS |
| `senior_pack_has_phrases` | PASS |
| `all_v175_words_lookup` | PASS |
| `cat_flows_completed` | PASS |

## 4. AI 模拟反馈（非真人）

- **AI 模拟初中英语教师（8 年教龄设定）**：预教词表与用法聚焦可直接打印；浅色 A4 讲义适合课前预习，建议真人教师按班级水平删减短文题量。（模拟评分 4.5/5）
- **AI 模拟高中英语教师（12 年教龄设定）**：高中 40 词包已覆盖用法、义项与短语三类卡片，学术搭配与易错提示适合高三词汇复习；短文与输出任务可用于课后巩固。（模拟评分 4.5/5）
- **AI 模拟初中学生（走查 CAT 与教师包）**：CAT 题干为中文选义项，作答反馈清楚；教师包预教词表便于课前扫读。（模拟评分 4.5/5）
- **AI 模拟高中学生（走查 CAT 与教师包）**：高中词包中短语与易错用法对写作有帮助；CAT 结束后的 theta/SE 仅作模拟估计，需要真实数据标定。（模拟评分 4.5/5）

## 5. 边界与下一步

- 以上走查者均为 AI 模拟 persona，评分与反馈是规则化生成，**不能作为真实用户证据**。
- 下一步仍需 2–3 位真人教师分别试读初中/高中讲义并填写结构化反馈，同时开展真实学生匿名 CAT 校准试点（先伦理审批与监护人同意）。
