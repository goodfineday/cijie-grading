# 词阶 CiJie v1.87.0 项目健康总览

- 版本：1.87.0；健康检查 39/39 通过。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库未改写；v1.86 / v1.85 / v1.84 / v1.83 产物与报告保持冻结。

## 一、v1.87 交付摘要

- 四维间隔掌握：认读 / 听辨 / 拼写 / 运用各自记录跨日期成功、下次到期与稳定/掌握判定；4 级需至少 3 个不同日期成功。
- 学习强度：支持 / 标准 / 挑战；支持选做最多 2 项、标准 3 项、挑战加 5 分钟并增加锚定故事拓展。
- 连续叙事锚定故事：12 篇（六学段各 2 篇），平均 123.8 词，已知词覆盖均值 0.995（最低 0.971），审计 0 标记；挂载到 22 个周次。
- 写作反馈 2.0：标点、小写 i、句首变化、重复实词与修订清单；仍不是自动评分。
- 音频：清单 6,540 行（含 12 篇锚定故事），分层计划约 553.7 分钟，随包音频 0 个。
- 内容质量：3,200 卡规则扫描阻断项 0；33 条 AI 面板 revise_hint 校准为 26 条疑似误报 + 7 条待人工抽检。
- 离线应用：`dist/cijie-learning-loop-v1.87.html`，3,591,254 字节，SHA-256 `fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94`；审计 110/110 通过；localStorage + IndexedDB 双存储、无网络、无第三方资源。

## 二、诚实披露

- 锚定故事只是首批 12 篇，不等同 128 周连续故事全覆盖；阅读指标是文本工程指标，不是真实学生可解码性测量。
- 音频清单 6,540 行、分层生产计划与 QC 模板不是已制作音频；随包音频 0 个；应用仅调用设备本地 speechSynthesis。
- 四维间隔掌握度、写作反馈、口语量表与学习强度均为规则工具，不是标准化测评或自动评分。
- 真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟不冒充真人；不是官方课标；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。

## 三、检查明细

| 检查 | 结果 | 详情 |
|---|---|---|
| version_1_87_0 | 通过 | 1.87.0 |
| app_audit_all | 通过 | 110/110 |
| core_1800_adv_1400 | 通过 |  |
| weeks_128 | 通过 |  |
| course_map | 通过 |  |
| weekly_readers_128 | 通过 | (128, 128) |
| target_coverage_100 | 通过 | 1.0 |
| known_coverage_high | 通过 | 0.996 |
| reader_precheck_0 | 通过 | 0 |
| anchor_stories_12 | 通过 | 12 |
| anchor_audit_passed | 通过 | 0.995 |
| anchor_assignments_22 | 通过 | 22 |
| anchor_flags | 通过 |  |
| audio_6540_zero | 通过 | 6540 |
| audio_production_plan | 通过 | 553.7 |
| content_quality_0_blockers | 通过 | (3200, 0) |
| review_calibration | 通过 | {'likely_false_positive': 26, 'needs_human_spotcheck': 7} |
| semantic_precheck_0 | 通过 | (3200, 0) |
| mastery_4d_spaced | 通过 |  |
| load_levels | 通过 |  |
| writing_v187 | 通过 |  |
| no_real_data_claims | 通过 |  |
| boundary_v187 | 通过 |  |
| doc:LEARNING_LOOP_v1.87.md | 通过 | 6624 |
| doc:SEMANTIC_QA_v1.87.md | 通过 | 1950 |
| doc:READABILITY_v1.87.md | 通过 | 560 |
| doc:AUDIO_MANIFEST_v1.87.md | 通过 | 576 |
| doc:AUDIO_PRODUCTION_v1.87.md | 通过 | 553 |
| doc:ANCHOR_STORIES_v1.87.md | 通过 | 460 |
| doc:GRAMMAR_SCOPE_v1.87.md | 通过 | 2767 |
| doc:MASTERY_v1.87.md | 通过 | 974 |
| doc:LOAD_LEVEL_v1.87.md | 通过 | 607 |
| doc:WRITING_FEEDBACK_v1.87.md | 通过 | 466 |
| doc:CONTENT_QUALITY_v1.87.md | 通过 | 665 |
| doc:TEACHER_CLASS_REPORT_v1.87.md | 通过 | 947 |
| doc:UPGRADE_NOTES_v1.87.md | 通过 | 4587 |
| dist_app_exists | 通过 |  |
| dist_guide_exists | 通过 |  |
| dist_storybook_exists | 通过 |  |

## 四、仍未解决

1. 12 篇锚定故事只是首批，尚未形成 128 周连续故事线；真实学生可解码性测试仍为 0。
2. 随包音频仍为 0；发音/听说依赖设备本地语音，跟读不是发音测评。
3. 真人复核 0、真实试点 0、真实效度 0；PWA 与独立音频包尚未落地。
4. G7 核心包义项 15/300，进阶包深度不均衡，仍如实保留。
5. 写作/口语为规则反馈与自评量表，不能替代教师评价。
