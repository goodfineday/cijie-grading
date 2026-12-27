# 词阶 CiJie 项目健康总览（v1.77）

> 版本 1.77.0；主词库 15,753 词，核心内容 15753 条，用法 3145 条 / 2852 词，义项短语 4535 条，短文 91 篇。证据级别 `synthetic_ai_assisted`，`human_reviewed=False`，`calibrated=False`。

| 维度 | 状态 |
|---|---|
| 内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题 9314 行 |
| 质量审计 | v1.76 quality_audit passed=True |
| 三层目标（junior_core） | depth 1454 目标；义项 62.86% / 短语 64.86% / 充分度≥1 40.37% |
| G4–G7 深度 | G4 义项 7.93% / G5 4.79% / G6 2.8% / G7 0.45%（真实短板） |
| 内容 lint | passed=True，blockers=[]，advisories=[{'layer': 'core', 'zh_length_or_latin_suspect': 0, 'zh_latin_heavy': 2}, {'layer': 'phrase', 'legacy_non_verbatim_or_inflected': 522, 'policy': 'historical_advisory_only'}, {'layer': 'cross_layer', 'cross_headword_unrelated': 11, 'policy': 'advisory_not_blocker'}] |
| 短文可解码性 | G1 均值 81.81% → G7 100.0%；31 篇低于 95% 已入修复队列 |
| 优先缺口队列 | depth 33,938 行 / usage 1,180 行（候选优先级） |
| 真人教师证据 | awaiting_human_data，264 条主评/锚题 + 40 对比较，0 条真人评分 |
| 逐条复核状态 | 23,524 行，human_reviewed=0 |
| 证据边界 | `calibration_gate.eligible=false`；无真实学生数据；11 档预设不是官方课标；不宣称绝对零法律风险 |

全部 AI 辅助内容与模拟审校仍为 `synthetic=true / human_review=false`；教师工具包是空白待填表，不冒充真人证据。
