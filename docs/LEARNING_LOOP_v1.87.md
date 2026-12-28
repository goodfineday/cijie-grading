# 词阶 CiJie v1.87 学习闭环 3.1 指南（离线打印版）

> 本指南为项目原创学习路径与工具说明，**不是官方课标、不是教材目录**，不声称官方覆盖率；全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评分 0、真实学生数据 0，仍待真人教师复核与真实试点。

- 版本：1.87.0；主词库 15,753 词；六学段核心包 1,800 词 + 进阶包 1,400 词 = 3,200 词，共 128 周（核心 72 周 + 进阶 56 周）。
- 三层阅读：128 周各配独立「词境读本」（25 个目标词原创语境句）；另配 12 篇原创「连续叙事锚定故事」（六学段各 2 篇，平均 123.8 词，已知词覆盖均值 0.995，共挂载 22 个周次）；原分级故事保留为「拓展故事阅读」。
- 四维间隔掌握度：认读 / 听辨 / 拼写 / 运用；4 级要求至少 4 次练习、正确率 ≥90%、连续答对 ≥3 次，并在至少 3 个不同日期成功；四维均 ≥3 为「稳定」，四维均为 4 为「掌握」；按维度计算下次到期日（1/3/7/14 天）。
- 学习强度：支持（选做最多 2 项）/ 标准（最多 3 项）/ 挑战（加 5 分钟并增加连续叙事锚定故事拓展）。
- 学段限时每日计划：小学低年级约 10 分钟，小学中年级 12 分钟，小学高年级 15 分钟，小初衔接 18 分钟，初中 20 分钟，高中 25 分钟；核心与选做分开。
- 句型/语法主线：六学段 × 4 个板块共 24 个语法—功能板块，每周附句型任务。
- 产出反馈：写作反馈 2.0（词数、句子、目标词、连接词 + 句末标点、小写 i、句首变化、重复实词、修订清单；不是评分）+ 写作四维量表；口语四维量表（不是发音测评）。
- 音频：清单 6,540 行（单词 3,200 + 例句 3,200 + 读本 128 + 锚定故事 12），随包音频 0 个；分层生产计划估算约 553.7 分钟；应用仅调用设备本地 speechSynthesis。

## 一、课程地图（核心 + 进阶 + 锚定故事）

| 学段 | 年级带 | 学段词库 | 核心 | 进阶 | 课程覆盖 | 剩余拓展 | 核心/进阶周数 | 锚定故事 |
|---|---|---:|---:|---:|---:|---:|---|---:|
| 小学低年级 | G1 | 400 | 300 | 100 | 400（100.0%） | 0 | 12 / 4 | 2 |
| 小学中年级 | G2 | 400 | 300 | 100 | 400（100.0%） | 0 | 12 / 4 | 2 |
| 小学高年级 | G3 | 1579 | 300 | 300 | 600（38.0%） | 979 | 12 / 12 | 2 |
| 小初衔接 | G4 | 1608 | 300 | 300 | 600（37.3%） | 1008 | 12 / 12 | 2 |
| 初中 | G5/G6 | 6279 | 300 | 300 | 600（9.6%） | 5679 | 12 / 12 | 2 |
| 高中 | G7 | 5487 | 300 | 300 | 600（10.9%） | 4887 | 12 / 12 | 2 |

> 课程地图是项目原创课程连续性设计，不是官方课标或教材目录；12 篇锚定故事只覆盖六学段各 2 篇，不等同 128 周连续故事全覆盖。

## 二、连续叙事锚定故事（12 篇，首批）

| 学段 | 故事 ID | 标题 | 体裁 | 词数 | 已知词覆盖 | 目标词命中 | 题数 |
|---|---|---|---|---:|---:|---:|---:|
| primary_low | as187_primary_low_01 | The Red Kite | narrative | 83 | 1.000 | 44 | 4 |
| primary_low | as187_primary_low_02 | Breakfast for Grandma | narrative | 81 | 1.000 | 46 | 4 |
| primary_mid | as187_primary_mid_01 | The Rainy Camp | narrative | 107 | 1.000 | 23 | 4 |
| primary_mid | as187_primary_mid_02 | The Library Helper | narrative | 103 | 0.971 | 22 | 4 |
| primary_high | as187_primary_high_01 | The Bridge Project | narrative | 116 | 1.000 | 18 | 4 |
| primary_high | as187_primary_high_02 | The School Garden | narrative | 121 | 1.000 | 14 | 4 |
| bridge | as187_bridge_01 | The Mountain Path | narrative | 144 | 0.986 | 5 | 4 |
| bridge | as187_bridge_02 | The Class Debate | narrative | 138 | 0.993 | 3 | 4 |
| junior | as187_junior_01 | The Rooftop Garden | narrative | 142 | 1.000 | 7 | 4 |
| junior | as187_junior_02 | The Robot Club | narrative | 140 | 1.000 | 11 | 4 |
| senior | as187_senior_01 | Rethinking the Old Market | narrative | 162 | 0.994 | 9 | 4 |
| senior | as187_senior_02 | The Student Research Team | narrative | 149 | 1.000 | 7 | 4 |

- 审计：12 篇，唯一 ID 12，标记问题 0，通过 True；全部 synthetic=true / human_review=false，AI 辅助原创，非真人教师复核。

## 三、每日计划、学习强度与四维间隔复习

| 学段 | 建议时长 | 核心任务 |
|---|---:|---|
| primary_low | 10 分钟 | review_due、new_words、reading、speaking_shadow |
| primary_mid | 12 分钟 | review_due、warmup、new_words、reading、speaking_shadow |
| primary_high | 15 分钟 | review_due、new_words、dictation、reading、sentence_cloze |
| bridge | 18 分钟 | review_due、weak_words、new_words、reading、sentence_cloze、language_focus |
| junior | 20 分钟 | review_due、weak_words、new_words、reading、reading_questions、sentence_cloze、output |
| senior | 25 分钟 | review_due、weak_words、new_words、reading_questions、sentence_cloze、language_focus、output |

| 强度 | 时长调整 | 选做上限 | 挑战拓展 |
|---|---:|---:|---|
| 支持 | +0 分钟 | 2 项 | — |
| 标准 | +0 分钟 | 3 项 | — |
| 挑战 | +5 分钟 | 5 项 | 连续叙事锚定故事 |

四维等级规则（均为本机规则统计，不是测评）：

- 4 级：至少 4 次练习、正确率 >= 90%、连续答对 >= 3 次，且在至少 3 个不同日期成功（间隔成功）
- 3 级：至少 3 次练习、正确率 >= 75%、连续答对 >= 2 次，且在至少 2 个不同日期成功
- 2 级：至少 2 次练习、正确率 >= 50%
- 稳定词：四个维度均达到 3 级；掌握词：四个维度均达到 4 级（含跨日期间隔成功）。

## 四、写作反馈 2.0

- 保留词数、句子数、目标词使用数、连接词与最长句统计；
- 新增句末标点检查、小写 i 检查、句首变化统计、重复实词（排除停用词，≥3 次）与最多 3 条可执行修订建议/修订清单；
- 规则反馈不是自动评分，不能替代教师或同伴评价。

## 五、音频生产计划与边界

- 清单 6,540 行：单词 3,200、例句 3,200、读本 128、锚定故事 12；随包音频 0 个。
- 分层：Tier1 940 行（读本/锚定故事 + 小学低中单词）、Tier2 3200 行、Tier3 2400 行；共估算 553.7 分钟。
- 本机双存储：localStorage 为主，IndexedDB 镜像自动回退；不上传云端；仍建议定期导出 JSON 备份。
- 全部内容为项目原创或 AI 辅助原创；AI 模拟不冒充真人；不宣称提分、不宣称绝对零法律风险；真实效度证据仍为 0。
