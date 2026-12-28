# 词阶 CiJie v1.85.0 项目健康总览

- 版本：1.85.0；健康检查 22/22 通过。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行）未改写。

## 一、v1.85 交付摘要

- 课程连续性：六学段核心包 1,800 词 / 72 周 + 进阶包 1,400 词 / 56 周 = 3,200 词 / 128 周；G1、G2 进阶 100 词 × 4 周，G3–G7 进阶 300 词 × 12 周。
- G7 深度补强：独立补充层 210 行（206 个缺综合深度词 + 4 个缺用法词），高中核心包综合深度 300/300、用法 300/300、短语 225/300、义项 15/300（义项缺口如实披露，不改写冻结主库）。
- 学习闭环 2.0：每周 5 题句内填空、2–4 题阅读问答；每日计划 11 类；新增看中文写英文、写作工作台、跟读自评与本地录音回放、复习自评（轻松/一般/吃力）、错因诊断、导入恢复、多档案与打印；定级增加粗略置信提示。
- 离线应用：`dist/cijie-learning-loop-v1.85.html`，2,726,763 字节，SHA-256 `00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f`；审计 66/66 通过；无网络、无第三方资源、0 个随包音频。

## 二、质量画像与诚实披露

- 3,200 卡规则预审 0 标记（只覆盖表面/跨卡规则，不等于人工语义复核）。
- 128 行阅读可解码性：平均目标词覆盖 0.016，平均词表内 token 比例 0.834，目标词覆盖低于 20% 共 126 行；阅读与本周目标词重合偏低是已知核心缺口，本版只做画像披露与句内填空补强，不宣称已解决。
- AI 模拟评审团（规则多视角，非真人）：3,200 卡中 3,167 `accept_ai_simulated`、33 `revise_hint`；375 行工作台分流 228 `hold_low_priority` / 126 `recommend_rewrite_before_human_review` / 21 `recommend_human_review`，人工已复核 0 行。
- 音频：6,400 行清单（3,200 词 + 3,200 例句），0 个随包音频，全部 `pending_own_recording_or_buyout_license`。
- 证据边界：`synthetic=true / human_review=false / calibrated=false`；真实学生数据 0、真人教师评分 0、真实效度证据 0；AI 模拟不冒充真人；不是官方课标、不是标准化测评；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。

## 三、检查明细

| 检查 | 结果 | 详情 |
|---|---|---|
| version_1_85_0 | 通过 | 1.85.0 |
| app_audit_66 | 通过 | 66/66 |
| core_1800_adv_1400 | 通过 |  |
| weeks_128 | 通过 |  |
| course_map | 通过 |  |
| senior_depth_300 | 通过 | {'words': 300, 'bands': ['G7'], 'with_senses': 15, 'with_phrases': 225, 'with_usage': 300, 'with_depth': 300, 'weeks': 1 |
| depth_supplement_210 | 通过 | 210 |
| semantic_precheck_0 | 通过 | (3200, 0) |
| readability_disclosed | 通过 | 0.016 |
| ai_panel_counts | 通过 | {'accept_ai_simulated': 3167, 'revise_hint': 33} |
| workbench_375 | 通过 | 375 |
| audio_6400_zero | 通过 | 6400 |
| no_real_data_claims | 通过 |  |
| doc:LEARNING_LOOP_v1.85.md | 通过 | 6203 |
| doc:SEMANTIC_QA_v1.85.md | 通过 | 3057 |
| doc:REVIEW_WORKBENCH_v1.85.md | 通过 | 42056 |
| doc:READABILITY_v1.85.md | 通过 | 1227 |
| doc:AUDIO_MANIFEST_v1.85.md | 通过 | 544 |
| doc:TEACHER_CLASS_REPORT_v1.85.md | 通过 | 951 |
| doc:UPGRADE_NOTES_v1.85.md | 通过 | 8703 |
| dist_app_exists | 通过 |  |
| dist_guide_exists | 通过 |  |

## 四、仍未解决

1. 阅读与周目标词对齐（平均覆盖 0.016）是本阶段最大课程质量缺口，需后续重写阅读或按周目标词重新编排。
2. G7 核心包义项仅 15/300；进阶包深度覆盖不均衡（尤其 senior 进阶 6/300、bridge 15/300、junior 17/300）如实保留。
3. 真人复核 0、真实试点 0、真实效度 0；AI 模拟评审与规则预审不能替代真人。
4. 随包音频 0；发音/听说仍依赖设备本地 speechSynthesis，跟读自评不是发音测评。
5. 规则语义错配检出能力有限（v1.84 校准为 0.0%），人工工作台仍需回填。
