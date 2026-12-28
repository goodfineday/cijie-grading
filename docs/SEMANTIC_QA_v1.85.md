# 词阶 CiJie v1.85 语义质检与证据边界

- 版本 1.85.0；`synthetic=true / human_review=false / real_student_data=false / calibrated=false`。
- 本文件只报告规则检查与 AI 模拟评审，不代表真人复核，也不代表真实效度。

## 一、3,200 张课程卡规则预审

- 覆盖：六学段核心包 1,800 词 + 进阶包 1,400 词 = 3200 张卡。
- 结果：`flagged_cards=0`，问题码分布 `{}`。
- 规则边界：规则预审只覆盖目标词、占位符、中英混入、超长、空译文与跨卡重复；不能可靠判断新造语义错配、翻译腔与学段适切性，必须结合人工评分表。
- 与 v1.84 相同，规则对“新造语义错配”的召回能力有限（v1.84 的 420 探针校准中该项检出率为 0.0%），必须保留人工评分表与工作台。

## 二、G7 核心包深度补充层

- 独立补充层 `course_depth_supplement_v185.tsv`：210 行（206 个缺综合深度词 + 4 个缺用法词），六字段齐全=True，`synthetic=True`、`human_review=False`。
- 补充后高中核心包：{"words": 300, "bands": ["G7"], "with_senses": 15, "with_phrases": 225, "with_usage": 300, "with_depth": 300, "weeks": 12, "weeks_with_passage": 12, "weeks_with_phonics": 12, "weeks_with_language_focus": 12, "weeks_with_output_task": 12, "target_words_total": 300}；义项仍仅 15/300，为主要缺口，不冒充全覆盖。

## 三、AI 模拟评审团（规则多视角）

- 评审角色：primary_teacher, secondary_teacher, native_editor；reviewer_type=`ai_simulated_panel_rules_v185`。
- 3,200 卡处置：`{"accept_ai_simulated": 3167, "revise_hint": 33}`；问题码计数：`{"word_repeated": 9, "translation_ratio": 20, "example_punctuation": 4}`。
- 375 行工作台 AI 分流：`{"hold_low_priority": 228, "recommend_rewrite_before_human_review": 126, "recommend_human_review": 21}`；全部状态 `all suggestions only; human status unchanged; reviewed=0`，已人工复核 0 行。
- 所有 AI 建议均为 `suggested_only_not_human_review`，不改变 `human_review=false`，不得冒充真人评审。

## 四、可解码性画像

- 128 个周阅读行（核心 72 + 进阶回看 56）：平均目标词覆盖 `0.016`，平均词表内 token 比例 `0.834`，平均词数 `86.9`，目标词覆盖低于 20% 的行 `126`。
- 结论：现有阅读文本与“本周 25 个目标词”的重合度很低；v1.85 先如实画像，并在应用内提示“先预教本周词卡再读”，不能宣称已解决阅读-目标词对齐。

## 五、音频权属

- 清单 6400 行（单词 3200 + 例句 3200），随包音频 0 个，全部 `pending_own_recording_or_buyout_license`。
- 应用只调用设备本地 speechSynthesis，不下载任何音频；稳定音质仍需原创录音或合法买断 TTS。

## 六、边界

- AI 模拟评审不能替代真人教师复核；真实学生数据 0、真人教师评分 0、真实效度证据 0。
- 不宣称提分、不宣称绝对零法律风险；IPA 按用户意见暂不作完全自有版权阻塞项。
