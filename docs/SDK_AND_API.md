# v2.3 更新（2026-12-31）

- 版本 2.3.0；当前学习端入口 `learning_loop_v230`、`build_learning_pack_v230`、`build_v230_governance`；保留 `spelling_variants`、`compute_pathway_plan_v230` 等接口；新增 `diagnostic_compact_policy_v230`、`volume_card_v230`、`extension_display_v230` 与 `DEPTH_SUPPLEMENT_V230`。

> **v2.2 更新（2026-12-31）**：版本 `2.2.0`；新增 `learning_loop_v220` 与 `governance_v220`；顶层导出 `build_learning_pack_v220`、`compute_pathway_plan_v220`、`spelling_variants_for_word_v220`、`cet_bridge_packs_v220` 及 v220 常量；`curriculum_volume_v220` 新增 `ability_tiers_v220`、`exam_extension_v220`、`evidence_status_v220`、`review_checklists_v220`、`volume_communication_v220` 等治理字段；全部 synthetic=true / human_review=false。

> **v2.0 历史更新（2026-12-31）**：版本 `2.0.0`；新增 `learning_loop_v200` 与 `governance_v200`；顶层导出 `build_learning_pack_v200`、`compute_pathway_plan_v200`、`spelling_variants_for_word_v200`、`cet_bridge_packs_v200` 及 v200 常量。`curriculum_volume_v200` 新增六个治理键：`three_line_targets_v200`、`continuous_diagnostic_v200`、`grade_term_load_matrix_v200`、`depth_priority_queue_v200`、`reader_rewrite_queue_v200`、`adult_path_v200`；应用内置六项治理面板；状态 schema `cijie-learning-state-v200-1.0`，存储键前缀 `cijie_learning_loop_v200_state_` 并兼容迁移 v1.99 及更早记录。
<!-- v2.0-current -->

> **v1.99 API 增补**：`STAGE_STRUCTURE_POLICY_v197`、`CALENDAR_POLICY_v197`、`TOPIC_MULTILABEL_POLICY_v197`；`build_learning_pack_v197()` 返回的 `curriculum_volume_v197` 新增 `stage_structure_report_v197`、`calendar_normalization_v197`、`primary_high_cleanup_v197`、`topic_multilabel_v197`，学段行新增 `stage_structure_v197`，主题矩阵 `theme_matrix_v197.by_stage.*` 新增 `non_child_eligible_words` / `child_eligible_target_pct` / `minimum_replacements_for_95pct`；状态 schema `cijie-learning-state-v197-1.0`。
> **v1.99 更新（2026-12-30）**：版本 `1.99.0`；顶层新增 `learning_loop_v197` 以及 `LEARNING_ROLE_POLICY_v197`、`STAGE_SCHOOL_WEEKS_v197`、`STORAGE_POLICY_v197`、`PWA_POLICY_v197` 等常量与 `build_learning_pack_v197` / `learning_pack_v197_public` / `build_course_packs_v197` / `build_advanced_packs_v197` / `build_course_map_v197` / `preset_words_v197` / `eligible_preset_words_v197` / `new_learning_state_v197` / `normalize_state_v197` / `record_practice_v197` / `build_learning_insights_v197` / `load_anchor_stories_v197` / `audit_anchor_stories_v197` / `build_placement_test_v197` / `optional_branches_v197` / `compute_pathway_plan_v197` / `spelling_variants_for_word_v197` / `cet_bridge_packs_v197`。学习应用 6.9 新增学习角色与带位纯度（`learning_role_summary_v197`、`stage_band_purity_pct`）、三档可持续节奏（`compute_pathway_plan_v197` 支持 `school_sync` / `standard_sustainable` / `accelerated`，`pacing_modes_v197` 630/466/267 周）、初中双轨标准/拔高出口、CET 衔接复习包 9/8 新词（4,044/5,348，缺口 103/70）、选修提高 50 周与 `benchmark_interpretation`、主题/适龄审计字段与 `audit_flags`；`build_learning_pack_v197()` 返回卷含 `curriculum_volume_v197`；状态 schema `cijie-learning-state-v197-1.0`。

> **v1.93 历史更新（2026-12-29）**：版本 `1.93.0`；顶层新增 `learning_loop_v193` 及 `WORD_FAMILY_POLICY_V193` / `REFERENCE_TARGETS_V193` / `REFERENCE_ATTAINMENT_POLICY_V193` / `DUAL_TARGET_POLICY_V193` / `FUNCTION_WORD_SPIRAL_V193` / `PHRASE_QUOTA_POLICY_V193` / `LEARNING_LOAD_CAP_V193` / `AGE_GATE_POLICY_V193` / `THEME_AND_CULTURE_POLICY_V193` / `CUMULATIVE_WORD_FAMILY_TARGETS_V193` / `CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_V193`；新增 `build_learning_pack_v193` / `learning_pack_v193_public` / `build_course_packs_v193` / `build_advanced_packs_v193` / `build_course_map_v193` / `preset_words_v193` / `eligible_preset_words_v193` / `new_learning_state_v193` / `normalize_state_v193` / `record_practice_v193` / `build_learning_insights_v193` / `compute_pathway_plan_v193` / `load_anchor_stories_v193` / `audit_anchor_stories_v193` / `build_placement_test_v193` / `optional_branches_v193`；`curriculum_volume_v193` 新增 `word_family_accounting`、`reference_attainment_v193`、`dual_target_policy`、`function_word_spiral`、`phrase_quota_policy`、`learning_load_policy`、`age_gate_policy`、`theme_matrix_v193`、`pathway_planner`、`synthetic_teacher_panel`；学习洞察新增 `dual_targets` / `attainment_reference` / `dynamic_pathway`。

> **v1.95 更新（2026-12-29）**：版本 `1.95.0`；顶层新增 `learning_loop_v195` 以及 `SPELLING_VARIANT_POLICY_V195` / `SPELLING_VARIANT_GROUPS_V195` / `JUNIOR_EXIT_DUAL_TRACK_V195` / `THEME_KEYWORD_RULES_V195` 等常量与 `build_learning_pack_v195` / `learning_pack_v195_public` / `build_course_packs_v195` / `build_advanced_packs_v195` / `build_course_map_v195` / `preset_words_v195` / `eligible_preset_words_v195` / `new_learning_state_v195` / `normalize_state_v195` / `record_practice_v195` / `build_learning_insights_v195` / `load_anchor_stories_v195` / `audit_anchor_stories_v195` / `build_placement_test_v195` / `optional_branches_v195` / `compute_pathway_plan_v195` / `spelling_variants_for_word_v195` / `cet_bridge_packs_v195`。学习应用 6.5 新增：258 个功能词与 441 条补充短语按周挂载（`weeks[].function_words` / `weeks[].phrase_supplement`，课程包同步 `function_word_pack` / `phrase_supplement_pack`）、拼写变体 30 组（池内移除 26 个）、`cet_bridge_packs_v195`（CET-4 12 新词 + 111 词族复习、CET-6 13 新词 + 77 词族复习）、`primary_start_bridge_pack_v195` 150 词、`family_ordering_v195` 35 个跨学段前瞻词族逐项 `anchor_preview`、`ordering_policy.diagnostics` 排序诊断、`load_simulation_v195` 完整学习日 `full_learning` 场景；`build_learning_pack_v195()` 返回卷含 `curriculum_volume_v195` 与上述字段；状态 schema `cijie-learning-state-v195-1.0`。

> **v1.94 更新（2026-12-29）**：版本 `1.94.0`；顶层新增 `learning_loop_v194` 以及 `SPELLING_VARIANT_POLICY_V194` / `SPELLING_VARIANT_GROUPS_V194` / `JUNIOR_EXIT_DUAL_TRACK_V194` / `THEME_KEYWORD_RULES_V194` 等常量与 `build_learning_pack_v194` / `learning_pack_v194_public` / `build_course_packs_v194` / `build_advanced_packs_v194` / `build_course_map_v194` / `preset_words_v194` / `eligible_preset_words_v194` / `new_learning_state_v194` / `normalize_state_v194` / `record_practice_v194` / `build_learning_insights_v194` / `load_anchor_stories_v194` / `audit_anchor_stories_v194` / `build_placement_test_v194` / `optional_branches_v194` / `compute_pathway_plan_v194` / `spelling_variants_for_word_v194`。学习应用 6.4 新增：拼写变体归并（23 组，`spelling_variants` 词卡字段）、同段词族基础词先于派生词校正、短语自有补充包（1,000 必学配额、1,475 可用）、主题关键词初筛（general 68.1%→60.4%）、确定性间隔重复负荷模拟、初中双轨出口、三年级起点 40 词补强包、选修提高四层口径、`stage_paths.grade_bands` 一致性；`build_learning_pack_v194()` 返回卷含 `curriculum_volume_v194`，其中含 `family_ordering_v194` / `spelling_variant_accounting_v194` / `load_simulation_v194` / `phrase_supplement_v194` / `junior_exit_dual_track_v194` / `primary_start_bridge_pack_v194`；新增 `dynamic_pathway` 延续由 `compute_pathway_plan_v194()` 计算。


> **v1.92 更新（2026-12-29）**：版本 `1.92.0`；顶层新增 `learning_loop_v192` 及 `COUNTING_NOTE_V192` / `SCHOOL_SYSTEM_POLICIES_V192` / `GRADE_PATHWAYS_V192` / `ATTAINMENT_POSITION_POLICY_V192` / `MASTERY_POLICY_V192` / `POS_BALANCE_POLICY_V192` / `WEEKLY_LOAD_POLICY_V192` / `STAGE_SPECS_V192` / `STAGE_MILESTONES_V192` / `CURRICULUM_BENCHMARKS_V192` / `CUMULATIVE_TARGETS_V192` / `CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V192` / `build_learning_pack_v192` / `learning_pack_v192_public` / `build_course_packs_v192` / `build_advanced_packs_v192` / `build_course_map_v192` / `new_learning_state_v192` / `normalize_state_v192` / `record_practice_v192` / `build_learning_insights_v192` / `load_anchor_stories_v192` / `build_placement_test_v192` / `optional_branches_v192`；schema `cijie-learning-pack-v192-1.0` / `cijie-learning-app-v192-1.0` / `cijie-curriculum-volume-v192-1.0` / `cijie-learning-state-v192-1.0` / `cijie-learning-insights-v192-1.0`；`build_learning_insights_v192` 新增 `mastery_adjusted`；保留 v1.91 API。

> **v1.91 历史更新（2026-12-29）**：版本 `1.91.0`；顶层新增 `learning_loop_v191` 及 `STAGE_ORDER_V191` / `STAGE_SPECS_V191` / `CUMULATIVE_TARGETS_V191` / `TRACK_LABELS_V191` / `STAGE_COMPLETION_NOTE_V191` / `STAGE_SCHOOL_WEEKS_V191` / `STAGE_MILESTONES_V191` / `PLACEMENT_POLICY_V191` / `CET_OFFICIAL_NOTE_V191` / `optional_branches_v191` / `preset_words_v191` / `eligible_preset_words_v191` / `build_course_packs_v191` / `build_advanced_packs_v191` / `build_course_map_v191` / `build_learning_pack_v191` / `learning_pack_v191_public` / `new_learning_state_v191` / `normalize_state_v191` / `record_practice_v191` / `build_learning_insights_v191` / `load_anchor_stories_v191` / `audit_anchor_stories_v191` / `build_placement_test_v191`；schema `cijie-learning-pack-v191-1.0` / `cijie-learning-app-v191-1.0`；词量口径 schema `cijie-curriculum-volume-v191-1.0`；状态 schema `cijie-learning-state-v191-1.0`；洞察 schema `cijie-learning-insights-v191-1.0`；保留 v1.90 API。

# 词阶 CiJie SDK 与本地 API（v1.75）

> **v1.87 历史更新（2026-12-28）**：版本 `1.87.0`；顶层新增 `load_anchor_stories_v187` / `audit_anchor_stories_v187` / `build_course_packs_v187` / `build_advanced_packs_v187` / `build_stage_course_pack_v187` / `build_course_map_v187` / `new_learning_state_v187` / `set_load_level_v187` / `record_practice_v187` / `build_skill_review_queue_v187` / `build_mastery_profile_v187` / `summarize_learning_state_v187` / `build_daily_plan_v187` / `build_next_steps_v187` / `build_parent_summary_v187` / `build_teacher_class_report_v187` / `render_teacher_class_report_markdown_v187` / `evaluate_writing_v187` / `build_weekly_check_v187` / `build_audio_manifest_v187` / `build_audio_production_plan_v187` / `build_learning_pack_v187` / `learning_pack_v187_public`；schema 为 `cijie-learning-pack-v187-1.0` / `cijie-learning-app-v187-1.0` / `cijie-anchor-story-v187-1.0` / `cijie-mastery-profile-v187-1.0` / `cijie-audio-manifest-v187-1.0`。音频清单 6,540 行、0 随包音频；主内容 15,753 / 3,145 / 4,535 / 91 不变；SDK 既有 `example_zh` 与 `policy="v1.59"` 契约保持不变。

> **v1.88 历史更新（2026-12-28）**：版本 `1.88.0`；顶层新增 `learning_loop_v188` 及 `STORAGE_POLICY_V188` / `PWA_POLICY_V188` / `new_learning_state_v188` / `normalize_state_v188` / `record_practice_v188` / `is_newer_state_v188` / `build_learning_insights_v188` / `classify_review_hint_v188` / `build_learning_pack_v188` / `learning_pack_v188_public`；schema `cijie-learning-pack-v188-1.0` / `cijie-learning-app-v188-1.0`；状态 schema `cijie-learning-state-v188-1.0`；PWA 契约 `cijie-pwa-contract-v188-1.0`；洞察 schema `cijie-learning-insights-v188-1.0`；保留 v1.87 API 与 `policy="v1.59"`。

> **v1.90 更新（2026-12-28）**：版本 `1.90.0`；顶层新增 `learning_loop_v190` 及 `STAGE_ORDER_V190` / `STAGE_SPECS_V190` / `CUMULATIVE_TARGETS_V190` / `CURRICULUM_BENCHMARKS_V190` / `STORAGE_POLICY_V190` / `PWA_POLICY_V190` / `preset_words_v190` / `eligible_preset_words_v190` / `build_course_packs_v190` / `build_advanced_packs_v190` / `build_course_map_v190` / `build_learning_pack_v190` / `learning_pack_v190_public` / `new_learning_state_v190` / `normalize_state_v190` / `record_practice_v190` / `build_learning_insights_v190` / `load_anchor_stories_v190` / `audit_anchor_stories_v190` / `build_placement_test_v190`；schema `cijie-learning-pack-v190-1.0` / `cijie-learning-app-v190-1.0`；词量口径 schema `cijie-curriculum-volume-v190-1.0`；状态 schema `cijie-learning-state-v190-1.0`；洞察 schema `cijie-learning-insights-v190-1.0`；保留 v1.89 API。

> **v1.89 历史更新（2026-12-28）**：版本 `1.89.0`；顶层新增 `learning_loop_v189` 及 `STAGE_SPECS_V189` / `CUMULATIVE_TARGETS_V189` / `CURRICULUM_BENCHMARKS_V189` / `STORAGE_POLICY_V189` / `PWA_POLICY_V189` / `preset_words_v189` / `eligible_preset_words_v189` / `build_course_packs_v189` / `build_advanced_packs_v189` / `build_course_map_v189` / `build_learning_pack_v189` / `learning_pack_v189_public` / `new_learning_state_v189` / `normalize_state_v189` / `record_practice_v189` / `build_learning_insights_v189`；schema `cijie-learning-pack-v189-1.0` / `cijie-learning-app-v189-1.0`；词量口径 schema `cijie-curriculum-volume-v189-1.0`；状态 schema `cijie-learning-state-v189-1.0`；洞察 schema `cijie-learning-insights-v189-1.0`；保留 v1.88 API。

> **v1.86 历史更新（2026-12-28）**：版本 `1.86.0`；顶层新增 `build_course_packs_v186` / `build_stage_course_pack_v186` / `build_advanced_packs_v186` / `build_course_map_v186` / `build_learning_pack_v186` / `new_learning_state_v186` / `record_practice_v186` / `build_mastery_profile_v186` / `summarize_learning_state_v186` / `build_daily_plan_v186` / `build_parent_summary_v186` / `build_teacher_class_report_v186` / `audit_readability_v186` / `precheck_weekly_readers_v186` / `build_audio_manifest_v186` / `build_grammar_scope_v186` / `evaluate_writing_v186` / `build_writing_rubric_v186` / `build_speaking_rubric_v186` / `build_weekly_check_v186`；schema 为 `cijie-learning-pack-v186-1.0`、`cijie-learning-app-v186-1.0`、`cijie-learning-state-v186-1.0`；128 篇词境读本、目标词覆盖 1.000、已知词覆盖 0.996、6,528 行音频清单（0 随包音频）；`synthetic=true / human_review=false`。

> **v1.85 历史更新（2026-12-28）**：版本 `1.85.0`；顶层新增课程连续性与学习闭环 2.0 API：`build_course_packs_v185` / `build_stage_course_pack_v185` / `build_advanced_packs_v185` / `build_course_map_v185` / `build_learning_pack_v185` / `build_placement_test_v185` / `score_placement_v185` / `new_learning_state_v185` / `record_practice_v185` / `record_self_assessment_v185` / `due_cards_v185` / `summarize_learning_state_v185` / `build_daily_plan_v185` / `build_parent_summary_v185` / `build_teacher_class_report_v185` / `render_teacher_class_report_markdown_v185` / `load_course_depth_supplement_v185` / `depth_supplement_stats_v185`；离线应用 schema `cijie-learning-app-v185-1.0`，课程包 schema `cijie-course-pack-v185-1.0`，定级 schema `cijie-placement-v185-1.0`；核心 1,800 词 + 进阶 1,400 词 = 3,200 词 / 128 周，音频权属清单 6,400 行；用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；策略保持 `policy="v1.59"`。仍为 `synthetic=true / human_review=false`、真实学生数据 0；不是官方课标，不宣称绝对零法律风险；完整说明见 `docs/UPGRADE_NOTES_v1.85.md`。

> **v1.84 历史更新（2026-12-28）**：版本 `1.84.0`；顶层新增学段课程 API：`build_course_packs_v184` / `build_stage_course_pack_v184` / `build_learning_pack_v184` / `build_placement_test_v184` / `score_placement_v184` / `new_learning_state_v184` / `record_practice_v184` / `due_cards_v184` / `summarize_learning_state_v184` / `build_daily_plan_v184` / `build_parent_summary_v184` / `build_teacher_class_report_v184` / `precheck_course_semantics_v184` / `build_audio_manifest_v184`；离线应用 schema `cijie-learning-app-v184-1.0`，课程包 schema `cijie-stage-course-v184-1.0`，定级 schema `cijie-placement-v184-1.0`。

> **v1.83 历史更新（2026-12-28）**：版本 `1.83.0`；顶层新增学习闭环 API：`build_placement_test` / `score_placement` / `new_learning_state` / `record_practice` / `due_cards` / `summarize_learning_state` / `build_daily_plan_v183` / `build_parent_summary` / `build_teacher_class_report` / `precheck_pack_semantic` / `build_semantic_regression_v183` / `build_review_workbench_rows` / `build_audio_manifest` / `build_learning_pack_v183`；离线应用 schema `cijie-learning-app-v183-1.0`；`build_daily_plan` 以 `build_daily_plan_v183` 别名导出以避免覆盖既有复习 API。

> **v1.82 更新（2026-12-28）**：版本 `1.82.0`；顶层新增学段路径与听说训练 API：`STAGE_PATHS` / `PHONICS_SUPPORT` / `WRITING_PROGRESSION` / `stage_path` / `stage_paths` / `placement_to_stage` / `build_stage_plan` / `build_listening_lab` / `summarize_stage_progress` / `build_stage_pack_v182`；离线应用阶段进度 schema `cijie-stage-progress-1.0`。
>
> **v1.81 历史更新（2026-12-27）**：版本 `1.81.0`；顶层新增 v1.81 课程与报告 API（`build_launch_pack_v181` / `pack_stats_v181` / `weekly_output_tasks` / `week_output_task` / `summarize_state` / `summarize_week` / `build_parent_report` / `build_teacher_report` / `build_graduation_report` / `build_learning_report` / `render_*_markdown` / `build_backup_envelope` / `validate_backup_envelope`），状态 schema `cijie-learning-app-state-1.3` 兼容 1.2/1.1/1.0；详见 `docs/UPGRADE_NOTES_v1.81.md`。

> **v1.80 历史版本**：版本 `1.80.0`；顶层新增输出反馈与错词本 API（`build_launch_pack_v180` / `pack_stats_v180` / `diagnose_spelling` / `check_translation_answer` / `spelling_error_stats` / `build_mistake_book` / `render_mistake_book_markdown` / `summarize_usability` 等），学习应用状态 schema 升至 `cijie-learning-app-state-1.2`（兼容 1.1 / 1.0）；当前用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；兼容策略保持 `policy="v1.59"`；完整说明见 `docs/UPGRADE_NOTES_v1.80.md`。

> **v1.79 历史版本**：版本 `1.79.0`；顶层新增 v1.79 命名 API（`build_launch_pack_v179` / `pack_stats_v179` / `build_depth_a_rows_v179` / `update_mastery` / `select_extra_review` / `build_camp_plan` / `build_camp_summary` / `supplement_stats` 等），顶层 v1.78 API 保持原语义；当前用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；兼容策略保持 `policy="v1.59"`；完整说明见 `docs/UPGRADE_NOTES_v1.79.md`。


> **v1.78 更新（2026-12-27）**：版本 `1.78.0`；顶层 API 新增学习闭环模块 `learning_loop_v178`（`select_launch_words` / `build_launch_cards` / `build_diagnostic_items` / `score_diagnostic` / `build_launch_plan` / `build_launch_pack` / `build_learner_summary` 等）；当前用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；兼容策略保持 `policy="v1.59"`；完整说明见 `docs/UPGRADE_NOTES_v1.78.md`。

> **v1.77 更新（2026-12-27）**：版本 `1.77.0`；`lookup_word` 新增 `content_review_status` 与 `content_human_reviewed` 字段；当前用法 3,145 条、义项短语 4,535 条，全部含 `example_zh` 原创译文；兼容策略保持 `policy="v1.59"`；完整说明见 `docs/UPGRADE_NOTES_v1.77.md`。


> **v1.76 更新（2026-12-27）**：`lookup_word` 新增 `evidence_level / human_reviewed / calibrated` 字段；当前内容层用法 3,145 条、义项短语 4,535 条，全部 `example_zh` 为原创译文；数据契约 manifest 含 `evidence_profile`；兼容策略保持 `policy="v1.59"`；详细说明见 `docs/UPGRADE_NOTES_v1.76.md`。

> **v1.75 历史版本**：义项/短语 **4,535 条（1,921 义项 + 2,614 短语）**，面向 `senior_core` 缺口新增 **40 个 G6/G7 高中核心实词的 61 条义项 + 74 条短语**，并为 30 个高中 G6/G7 词新增用法提示，用法层 **3,145 条 / 2,852 词**；`junior_core` 覆盖用法 100.0% / 义项 **53.94%** / 短语 **62.06%** / 话题 54.56%，缺口降至 **812 词**（三层完整 756 词 / 48.21%）；`senior_basic` 用法/义项/短语 85.83% / 38.90% / 43.53%，`senior_core` 78.23% / 34.40% / 38.60%；升级初中/高中双学段 40 词教师包与 AI 模拟端到端走查；全内容层来源台账 **23,524 行**；仍为 AI 辅助原创与模拟审校（`synthetic=true / human_review=false`），没有真实学生数据，不宣称绝对零法律风险。


> 版本：`1.90.0`；算法：CGF-1.4 / GAI-1.2；词频：CiJie-Original-Frequency-1.4。
> 这是面向老师、家长与开发者的**最小可用接入层**：把 15,753 词的原创分级词库、11 档学段预设、4,535 条义项/短语、3,145 条用法提示（含例句译文）、4,535 条义项/短语译文、91 篇分级短文、教师产品包与匿名作答采集，收敛成少量函数与端点。
>
> **边界先行**：CJI 是相对难度排序指标，不是精确测量；11 档预设是原创可配置累计预设，**不是官方课标词表或考试范围**；释义、例句、义项、短语与用法为 AI 辅助原创内容（`synthetic=true / human_review=false`）；v1.63 起 `lookup_word` / `batch_grade` 返回 `example_zh`，XLSX（“例句译文”列）、Anki 背面、Quizlet 释义、打印 HTML 与小程序离线包均附带译文。真实学生效度数据尚未采集。IPA 来自 CMUdict 14,609 词 + 拼写变体 37 词 + Misaki 1,055 词 + 本项目校订 52 词（共 15,753 词、100% 覆盖）；按项目当前决策暂不追求 IPA 完全自有版权，本项目不宣称绝对零法律风险。

---

## 1. 安装与导入

```powershell
cd F:\词汇分级
python -m pip install -e .
$env:PYTHONUTF8 = "1"
python -m cijie --version
```

在源码目录直接开发时，确保 `PYTHONPATH` 指向 `F:\词汇分级\src`，避免导入 site-packages 中的旧版本：

```powershell
$env:PYTHONPATH = "F:\词汇分级\src"
python -m cijie lookup environment
```

Python 导入：

```python
from cijie import lookup_word, batch_grade, list_presets, analyze_wordlist, analyze_text
```

`cijie.__all__` 同时导出 `analyze_real_efficacy`（真实效度文件分析入口）、`sample_pilot_items`、`write_pilot_kit` 与 `analyze_pilot`。

---

## 2. Python SDK

### 2.1 单词查询 `lookup_word(word, include_content=True)`

```python
from cijie import lookup_word

rec = lookup_word("environments")   # 常见屈折会自动还原
print(rec["matched_form"], rec["word"], rec["ipa"], rec["cji"], rec["grade_band"])
print(rec["meaning_zh"], rec["example_original"])
print(rec["difficulty_notes"])
print(rec["usage_notes"][0]["collocation"])
```

已实测（`python -m cijie lookup environment` 同源）：

| 字段 | 示例值 |
|---|---|
| `matched_form` | `environment`（查询 `environments` 时） |
| `ipa` | `/ɪnˈvaɪrənmənt/` |
| `cji` / `cji_interval` | `63.7` / `[55.0, 75.4]` |
| `gai` / `gai_level` | `63.2` / `L6` |
| `grade_band` / `grade_band_zh` | `G6` / `大学基础` |
| `meaning_zh` / `example_original` / `example_zh` | `环境` / 原创例句 / 原创例句中文译文 |
| `senses` / `phrases` / `usage_notes` | 义项、短语、易错搭配（`include_content=True` 时）；`usage_notes[].example_zh` 为用法例句中文译文 |
| `review_status` | `auto_assisted_unreviewed` |
| `synthetic` / `human_review` | `true` / `false` |

未收录返回 `None`。`include_content=False` 时只返回词库字段，不加载释义/例句/义项/短语/用法。

> 说明：`lookup_word` 使用词库中已经预计算好的 CJI（带自建词频证据）；不要用零标注 `analyze("environment")` 代替，后者会得到偏高的 77.4 且缺少词频证据。

### 2.2 批量分级 `batch_grade(words, include_content=False, target_preset=None)`

```python
out = batch_grade(["apple", "zzzznotaword", "banana"], target_preset="junior_core")
print(out["summary"])
print(out["unknown"])
print(out["results"][0]["in_target_preset"])
```

- 返回 `results`（已匹配记录，含 `in_target_preset`）、`unknown`（未收录词）与 `summary`（去重后的 `n_input_unique`、`n_matched`、`n_unknown`、CJI/GAI 统计、学段/阶段分布、GAI 低置信计数）。
- `words` 可为字符串（逗号/换行/分号/空格等分隔）或字符串列表；同一词形（还原后）只保留一次。
- 非法 `target_preset` 抛出 `ValueError`。
- `include_content=True` 时返回完整内容层，适合小批量；2,000 词以上请改用本地 API 的批量端点并分批。

### 2.3 11 档原创学段预设 `list_presets()`

| 预设 | 说明 | 目标量 |
|---|---|---:|
| `primary_basic` | 小学基础 | 500 |
| `primary_core` | 小学核心 | 800 |
| `junior_basic` | 初中基础 | 1,600 |
| `junior_core` | 初中核心 | 1,800 |
| `senior_compulsory` | 高中必修 | 2,100 |
| `senior_basic` | 高中基础 | 3,000 |
| `senior_selective` | 高中选择性必修 | 3,100 |
| `senior_core` | 高中核心 | 3,500 |
| `senior_elective` | 高中选修提高 | 4,200 |
| `cet4_core` | CET4 核心 | 4,500 |
| `cet6_core` | CET6 核心 | 6,000 |

每项返回 `name / label / target / selected / max_band / selection_mode / reference / core_coverage / is_official_curriculum / note`。当前 11 档均 `selected == target`、`core_coverage == 1.0`、`is_official_curriculum == False`。课标数字只作量级参考，**不逐词照搬任何官方词表**。

v1.62 默认预设策略为 `select_school_preset(rows, preset, policy="v1.62")`：先锁定 G1/G2，再纳入受 CJI 上限约束的学段锚点，剩余席位按词频与词类排序（移除旧版 22 话题统一 +0.65 与种子 +10 偏置）；旧行为可用 `policy="v1.59"` 复现。小学 500/800 档沿用既有儿童池策略。

### 2.4 学段词表画像 `analyze_wordlist(...)`

```python
report = analyze_wordlist(
    "apple, library, friend, environment, protect, tradition",
    target_preset="junior_core",
    days=7,
    include_markdown=True,
)
print(report["recommended_preset"])
print(report["target_preset_coverage"], report["target_preset_need_learning"])
print(report["learning_plan"]["schedule"][0])
```

参数：

- `target_preset`：目标学段预设；不传时使用“推荐预设”（首个覆盖率达到 90% 的预设），若均未达到 90% 则回退 `cet6_core`。
- `days`：学习路径天数，合法范围 1–30。
- `include_content`：是否附带释义/例句/义项/短语/用法（默认 `True`）。
- `include_markdown`：是否生成 `report["markdown"]`。
- `max_records`：输入词表上限，超过会抛出 `ValueError`（默认 2,000）。

主要返回字段：

- `recommended_preset`：首个覆盖 ≥90% 的预设；词表跨度过大时为 `None`。
- `target_preset` / `target_preset_label` / `target_preset_covered` / `target_preset_coverage` / `target_preset_need_learning`。
- `preset_coverage`：11 档逐档覆盖数与覆盖率。
- `records`：按输入顺序的记录，含 `in_target_preset` 与内容层。
- `learning_plan`：仅针对目标预设外需补学词；排序为 GAI 由易到难 → 同 GAI 按 zipf 降序 → 字母序；复习间隔 1/3/7 天（短计划）。
- `unknown_words`、`summary`、`grade_counts`、`stage_counts`、`boundaries`、`synthetic=true`、`human_review=false`。

演示样例见 [`docs/DEMO_WORDLIST_REPORT_v1.56.md`](DEMO_WORDLIST_REPORT_v1.56.md) 与 `reports/v1.18/demo_wordlist_v156.json`：30 词，推荐 `senior_basic`，目标 `junior_core` 覆盖 23/30（76.9%），需补学 7 词。

### 2.5 文本画像 `analyze_text(text, known_preset=None, days=7)`

```python
rep = analyze_text(
    "Our teacher asked us to protect the environment. We decided to explain the problem to younger children.",
    known_preset="primary_core",
)
print(rep["profile"]["n_tokens"], rep["profile"]["new_word_token_ratio"])
print(rep["difficult_words"][:3])
```

- 先对文本 tokenize、词形还原，再匹配词库；返回 `profile`（token 数、已知词覆盖率、CJI/GAI 均值、学段分布、新词比例等）、`preset_coverage`、`recommended_preset`、`difficult_words`（按 GAI 降序取前 10）与 `learning_plan`。
- **不处理**语义消歧、短语级难度、句法复杂度或篇章推断；只适合作为“文本难度初筛”。

---

## 3. 命令行入口

```powershell
# 单词查询
python -m cijie lookup environment
python -m cijie lookup environments --no-content
python -m cijie lookup environment --json > environment.json

# 词表/文本画像
python -m cijie analyze --words "apple, library, environment" --preset junior_core --days 7 --out report.md --json-out report.json
python -m cijie analyze --input words.txt --preset senior_core --quiet

# 启动本地 API
python -m cijie serve --host 127.0.0.1 --port 8787 --data-dir var/pilot

# 真实数据采集包
python -m cijie pilot init --out var/pilot_kit --preset junior_core --participants 50 --items 100 --seed 42
python -m cijie pilot analyze --input responses.csv --out reports/pilot --cohort real --attest-real
```

- `--words` 与 `--input` 二选一；`--out` 写入 Markdown，`--json-out` 写入 JSON；`--quiet` 只输出一行摘要。
- `cijie pilot analyze --cohort real` 未同时提供 `--attest-real` 时返回码为 2，并写出 `ok=false / real_evidence=false` 的报告，不接受“默认真实”。
- 完整 Pilot 流程见 [`docs/PILOT_KIT_v1.56.md`](PILOT_KIT_v1.56.md)。

---

## 4. 本地 HTTP API

启动：

```powershell
$env:PYTHONUTF8 = "1"
python -m cijie serve --port 8787 --data-dir var/pilot
```

默认绑定 `127.0.0.1`，**没有鉴权**，仅用于本机或受控内网；如需跨设备/公网访问，必须自行加反向代理、HTTPS、鉴权与限流。

### 4.1 端点总览

| 方法 | 路径 | 用途 | 主要入参 |
|---|---|---|---|
| GET | `/health` | 健康检查与版本 | — |
| GET | `/v1/presets` | 11 档预设元数据 | — |
| GET | `/v1/word/<word>` | 单词查询 | `?content=0` 可关闭内容层 |
| POST | `/v1/grade` | 批量分级 | `words`（列表或字符串）、`target_preset`、`include_content` |
| POST | `/v1/analyze` | 学段词表画像 | `words`、`target_preset`、`days`、`markdown`、`include_content` |
| POST | `/v1/profile-text` | 文本画像 | `text`、`known_preset`、`days` |
| POST | `/v1/responses` | 追加匿名作答 | 单条对象或 `{"records": [...]}` |
| GET | `/v1/responses/summary` | 作答聚合摘要 | — |

`/v1/grade` 返回 `{"ok": true, "results": [...], "unknown": [...], "summary": {...}}`；`/v1/analyze` 与 `/v1/profile-text` 返回 `{"ok": true, "report": {...}}`；`/v1/word/environments` 返回 `{"ok": true, "word": {...}}`。所有响应带 `Cache-Control: no-store` 与 `X-Content-Type-Options: nosniff`。

### 4.2 curl / PowerShell 示例

```powershell
# 健康检查
curl.exe http://127.0.0.1:8787/health

# 单词查询
curl.exe http://127.0.0.1:8787/v1/word/environment

# 词表画像
curl.exe -X POST http://127.0.0.1:8787/v1/analyze ^
  -H "Content-Type: application/json" ^
  -d "{\"words\":[\"apple\",\"environment\",\"tradition\"],\"target_preset\":\"junior_core\",\"days\":7}"

# 提交一条匿名作答
curl.exe -X POST http://127.0.0.1:8787/v1/responses ^
  -H "Content-Type: application/json" ^
  -d "{\"participant_id\":\"p001\",\"item_id\":\"apple\",\"correct\":1,\"group\":\"classA\",\"grade\":\"5\"}"

# 查看聚合摘要
curl.exe http://127.0.0.1:8787/v1/responses/summary
```

### 4.3 作答采集隐私与校验规则

- **字段白名单**：只接受 `participant_id, item_id, correct, group, grade`；出现任何额外字段（如 `name`）整条拒绝。
- **匿名 ID**：`participant_id` 必须匹配 `^[A-Za-z0-9_-]{3,64}$`，且拒绝邮箱与 11 位以上纯数字/带 `+` 的号码；建议使用 `p001` 这类占位 ID，姓名映射表只留本地。
- **题项校验**：`item_id` 转小写后必须是词库内单词/短语（`response store` 使用 `lookup_word` 校验）。
- **正确值**：`correct` 接受 `0/1`、`true/false`、`"0"/"1"`、`"yes"/"no"`；其余拒绝。
- **去重**：按 `(participant_id, item_id)` 只保留首次写入；重复计入 `duplicates`，不计入 `accepted`。
- **限额**：请求体 ≤2 MB；每请求单词 ≤2,000、记录 ≤2,000。
- **日志**：默认不输出访问日志（仅当存在 `CIJIE_API_LOG` 环境变量时开启）；原始记录只写入 `--data-dir` 指定目录下的 `responses.csv`，不写入上游任何服务器。
- **CORS**：默认关闭；仅在 `--cors-origin` 显式指定时返回 `Access-Control-Allow-Origin`。不要在公网使用 `--cors-origin "*"`。

### 4.4 错误约定

- 400：JSON 格式错误、缺字段、类型错误、非法/未知预设、超出限额、`words` 非法等。
- 404：未知端点或词库未收录单词。
- 500：未预期内部错误，仅返回错误类型，不泄露堆栈。

---

## 5. 接入建议（以“闪念单词”类学习工具为例）

1. **默认本地或离线**：小程序/客户端优先调用随包 SDK；服务端场景用本地 API + 反向代理。
2. **不采集 PII**：只传匿名 `participant_id`；不要传姓名、手机号、学号、身份证号、自由文本、录音、IP 或设备指纹。
3. **先展示不确定性**：界面同时展示 CJI 95% 区间、GAI 置信度与“学段边界余量较小”等提示，避免把 63.7 当成精确测量。
4. **预设不是考纲**：对家长/学生说明 11 档为原创可配置预设，不是官方课标、教材同步或考试范围。
5. **真实数据需另行同意**：开始采集前使用 Pilot Kit 的协议与预注册模板，取得监护人/学校同意；未达样本门槛不得宣称“经真实学生验证”。

---

## 6. 已知限制与版本

- 词形还原是规则 + 词库候选，不保证覆盖所有专有名词、缩略语与罕见派生词；未收录词直接计入 `unknown`。
- 内容层全部是 AI 辅助原创并经规则校验（`synthetic=true / human_review=false`）；`review_status` 仍为 `auto_assisted_unreviewed`。
- 规则预检审校队列见 [`docs/CONTENT_REVIEW_QUEUE_v1.56.md`](CONTENT_REVIEW_QUEUE_v1.56.md)，它不修改核心内容，也不等于真人审校。
- 报告 schema：`cijie-wordlist-report-1.0`、`cijie-text-report-1.0`、`cijie-pilot-kit-1.0`；SDK 字段在 1.x 内保持向后兼容，新增字段只追加不删除。
- 数据与许可边界见 [`LICENSE-CONTENT.md`](../LICENSE-CONTENT.md)、[`NOTICE`](../NOTICE)、[`docs/DATA_CARD.md`](DATA_CARD.md)、[`docs/MODEL_CARD.md`](MODEL_CARD.md)。

## v1.64 接口同步说明

- 版本 `1.64.0`；`lookup_word` / `batch_grade` 返回字段保持向后兼容，`example_zh` 覆盖核心 15,753 条、用法 1,875 条、义项/短语 3,046 条；`topic_tags` 来自扩容后的 8,767 行话题索引（8,347 词，52.99%）；`passages` 提供 35 篇 G1–G7 分级短文与中文译文。
- 学段预设策略保持 `policy="v1.59"` / `v1.62` 锚点优先；CGF-1.4 / GAI-1.2 未改。
- 数据契约路径更新为 `dist_data/cijie-1.64.0/`；下游请读取 manifest 动态计数，不硬编码 1,311 / 6,333 等旧数字。
- 全部内容 `synthetic=true / human_review=false`，不是真人审校；无真实学生数据。

## v1.65 接口同步说明

- 版本 `1.65.0`；`lookup_word` / `batch_grade` 返回字段保持向后兼容，`example_zh` 覆盖核心 15,753 条、用法 2,135 条、义项/短语 3,146 条；`topic_tags` 来自重建后的 8,829 行话题索引（8,412 词，53.40%）；`passages` 提供 49 篇 G1–G7 分级短文（每学段 7 篇）与中文译文。
- 学段预设策略保持 `policy="v1.59"` / `v1.62` 锚点优先；CGF-1.4 / GAI-1.2 未改。
- 数据契约路径更新为 `dist_data/cijie-1.65.0/`；下游请读取 manifest 动态计数，不硬编码 1,311 / 6,333 等旧数字。
- 新增独立留出探针、话题/语义金标准与法律材料均属于审计文档，不改变 SDK 运行时字段；`docs/legal/` 为待提交草稿，不构成法律意见。
- 全部内容 `synthetic=true / human_review=false`，不是真人审校；无真实学生数据。

## v1.66 更新说明（2026-12-26）

- 版本 1.66.0；SDK/API 接口保持兼容，`example_zh` 字段继续全量返回。
- 当前数据：用法 2,335 条 / 2,103 词、义项短语 3,216 条、短文 63 篇、核心内容 15,753 条；数据契约见 `dist_data/cijie-1.66.0/`。
- `policy="v1.59"` 等既有参数保持兼容；所有 AI 辅助内容 `synthetic=true / human_review=false`，无真实学生数据。

## v1.70 更新说明（2026-12-27）

- **版本**：1.70.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.70.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 20,572 行）。
- **用法层**：2,805 条 / 2,561 词（新增 160 条 G4/G5 原创用法，G4/G5 词头各 80）；分学段 G1 215 / G2 289 / G3 867 / G4 393 / G5 447 / G6 321 / G7 107；top2000/3000/5000 覆盖 95.00% / 80.50% / 50.76%（内容词 95.16% / 79.77% / 49.08%）。
- **教师产品包**：`teacher-pack` CLI/SDK 输出 6 个教学文件 + manifest + 确定性 ZIP；默认均匀抽 40 词、最多 200 词；`out/v170/teacher_demo` 为 12 词演示；教学建议为 AI 模拟教研建议（synthetic=true / human_review=false）。
- **学段深度画像与缺口**：`grade_depth_profile_v170.json` 覆盖 11 档；`junior_core` 用法/义项/短语/话题覆盖 87.56% / 38.11% / 34.94% / 54.56%；`junior_gap_queue_v170.tsv`：1,800 词中 1,411 词有缺口（389 词三层完整，21.61%；缺用法 224 / 缺义项 1,114 / 缺短语 1,171）。
- **全层来源台账**：`full_content_provenance_v170.tsv/.json` 21,944 行 = 核心 15,753 + 用法 2,805 + 义项短语 3,295 + 短文 91；全部 `cijie_original_authorship` / `CiJie-Original-Content-1.0` / `synthetic=true / human_review=false`；未归因 0。
- **质量与复核**：`quality_audit_v170.json` 通过（0 失败、0 重复）；`content_review_ledger_v170.tsv` 21,944 条全部 `pass_rubric`；800 条模拟审校均分 4.9865、below4=0、精确一致率 0.991；复核队列 flagged 1,136 / exported 300（high 0 / medium 403 / low 733）。
- **边界**：无真实学生数据、无真人双评；11 档预设不是官方课标；IPA 按用户决定暂不作为完全自有版权阻塞项；软著、商标、时间戳/公证、律师意见与 DOI 未办理；不宣称绝对零法律风险。

## v1.69 更新说明（2026-12-26）

- **版本**：1.69.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.69.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,656 行）。
- **用法层**：2,645 条 / 2,401 词（v1.69 新增 64 条原创用法，G4–G7 各 16 条）；top2000/3000/5000 覆盖 94.20% / 75.43% / 47.56%；例句与译文 100% 覆盖、0 重复；修正 `neighbourhood` 重复译文与繁体「兩万」。
- **核心定向修复**：`content_overrides_v169.py` 11 条（`batik` 人称错误 + 10 条 “The museum displays …” 模板化开头）；模板开头占比 6.10%→6.04%；核心仍 15,753 条且译文 100%。
- **话题索引**：`curriculum_topics_v169.py` 新增 104 个精选词标签 → 9,314 行 / 8,848 词（56.17%）。
- **短文与预教**：91 篇短文审计通过，专名排除后可识别率 99.58%；`passage_preteach_v169.tsv` 输出 263 行超学段词预教清单（G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0）。
- **CAT 原型**：`cat_v169.py` EAP + 最大 Fisher + SE 停时 + 25% 单题曝光上限；600 名模拟受测者 × 120 模拟题：平均 18.185 题、RMSE 0.3457（固定 20 题 0.4067）、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；`synthetic=true`，`calibration_gate.eligible=false`。
- **学习增益模拟**：`efficacy_v169.py` pre/post/delayed 分析 + 真实数据 attestation 护栏；240 名模拟学生：增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104），延时保持差 2.7716（d=0.5219）；真实队列未 attest 被拒绝（`ok=false`）；不是真实提分证据。
- **审校与队列**：`content_review_ledger_v169.tsv` 21,784 条全部 `pass_rubric`（synthetic=true / human_review=false）；800 条模拟审校均分 4.983、below4=0、精确一致率 0.9885；`content_remediation_queue_v169.tsv` 标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729）。
- **专家与治理**：`docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`（5 位 AI 模拟专家，综合 3.9/5，阶段 research_prototype_pre_pilot）；新增 4 份 AI 模拟法务/治理文档及 5 份 v1.69 登记/同意/律师简报/IP 包/AI 作者记录；均未提交、未生效。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；`junior_core` 独立留出 65.0%（52/80）短板未变；不宣称绝对零法律风险。

## v1.68 更新说明（2026-12-26）

- **版本**：1.68.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.68.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,302 行）。
- **用法层**：2,581 条 / 2,337 词（+54 源条目，净增 46 条 / 34 词）；top2000/3000/5000 覆盖 93.55% / 73.87% / 46.28%；例句与译文 100% 覆盖、0 重复。
- **短文**：91 篇（G1–G7 每学段 13 篇），7,843 词；专名 164 token 单列后可识别率 99.58%；`passage_quality_v168.json` passed=true，0 warning/problem。
- **义项/短语**：保持 3,295 条（1,452 义项 + 1,843 短语），本轮不硬凑新增。
- **审校与压力测试**：800 条分层规则审校（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）均分 4.9825、below4=0；1,000 模拟学生 × 120 题压力测试（含随意作答、缺失、DIF 注入）2PL 收敛、α=0.94、边际信度 0.9607、难度恢复 ρ=0.9929，`calibration_gate=false`；全部是 AI 模拟，不是真人证据。
- **治理材料**：新增 `docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、空白 500 行真人工作表；均未收集真人数据。
- **审计与留痕**：`quality_audit_v168.json` passed=true；`content_review_ledger_v168.tsv` 21,720 条全部 `pass_rubric`（synthetic=true / human_review=false）；独立留出 `junior_core` 仍为 65.0%（52/80）。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.67 更新说明（2026-12-26）

- 版本 1.67.0；SDK/API 接口保持兼容，`example_zh` 字段继续全量返回。
- 当前数据：用法 2,535 条 / 2,303 词、义项短语 3,295 条、短文 77 篇、话题 9,166 行 / 8,744 词、核心内容 15,753 条；数据契约见 `dist_data/cijie-1.67.0/`。
- `policy="v1.59"` / `v1.62` 既有参数保持兼容；新增 `cijie.psychometrics_v167` 与 `validity_sim_v167.py` 仅用于研究与模拟自检（`synthetic_demo`），不改变运行时返回字段；所有 AI 辅助内容 `synthetic=true / human_review=false`，无真实学生数据。

## v1.74 更新说明（2026-12-27）

- **版本**：1.74.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.74.0/`（31,100 行；含义项 10,307 / 短语 11,716 / 用法 22,973 行）。
- **义项与短语**：新增 `senses_phrases_v173.py` 及 A/B/C/D 四组（99 条义项 + 170 条短语，覆盖 85 个高频实词），全部含唯一原创中文译文；合计 **4,284 条（1,812 + 2,472）**，`duplicate_zh=0`。
- **junior_core 深度**：用法 100.0% / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；缺口 **1,084 词**（三层完整 **716 词 / 39.78%**；缺用法 0 / 缺义项 878 / 缺短语 751）；不使用 holdout 选词。
- **可交互 CAT 原型**：新增 `cat start/answer/status` CLI 与 `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>` 本地 API；题项参数为 CJI 映射的模拟值（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，不作高利害决策。
- **全层台账与审校**：**23,213 条**（核心 15,753 / 用法 3,085 / 义项短语 4,284 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.9835**（不是真人）；均 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；CAT 与学习增益模拟仍 `calibration_gate.eligible=false`；不宣称绝对零法律风险。

## v1.72 更新说明（2026-12-27）
- **版本**：1.72.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **义项/短语双扩容**：新增 `src/cijie/senses_phrases_v172.py` 及 A/B/C 三组（144 条义项 + 242 条短语，覆盖 121 个 `junior_core` 高频实词），全部含原创英文例句与唯一中文译文；合计 **3,884 条（1,662 义项 + 2,222 短语）**，`duplicate_zh=0`、缺译文 0。
- **junior_core 深度**：用法 100.0% / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%；缺口队列 **1,207 词**（三层完整 **593 词 / 32.94%**，缺用法 0 / 缺义项 963 / 缺短语 867）；只用预设成员 + 词频，不使用 holdout 选词。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.72.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 9,495 行 / 含短语 10,548 行）。
- **内容证据**：全内容层逐条来源/审校台账 **22,813 条**（核心 15,753 / 用法 3,085 / 义项短语 3,884 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.983**，全部 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；AI 模拟审校、教师意见与专家评审不冒充真人。

## v1.71 更新说明（2026-12-27）

- **版本**：1.71.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **用法层**：新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条（净增 280 条），合计 **3,085 条 / 2,822 词**；`junior_core` 1,800 词用法覆盖 **100.0%**（缺用法 0）。
- **义项/短语**：新增 `src/cijie/senses_phrases_v171.py` 66 条义项 + 143 条短语源条目（净增 129 条短语），合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部含唯一中文译文。
- **教师产品包**：新增自包含 A4 打印讲义 `print_pack.html`（内联 CSS、无外链/脚本/图片、HTML 转义），教师包共 7 个文件 + `manifest.json` + 确定性 ZIP。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.71.0/`（31,100 行；含义项 8,308 / 短语 8,901 / 用法 22,973 行），阶段包短语挂载与 SDK 一致。
- **内容证据**：全内容层来源/审校台账 **22,427 条**（核心 15,753 / 用法 3,085 / 义项短语 3,498 / 短文 91），未归因 0；AI 模拟审校均分 4.9855，全部为 `synthetic=true / human_review=false`。
- **缺口与边界**：`junior_core` 缺口队列 1,354 词（三层完整 446 词 / 24.78%；缺义项 1,084 / 缺短语 1,033 / 缺用法 0）；仍无真实学生数据、真人双评与法务登记。

- **v1.79**：新增 `build_launch_pack_v179`、`pack_stats_v179`、`build_depth_a_rows_v179`、`update_mastery`、`select_extra_review`、`build_camp_plan`、`build_camp_summary`、`supplement_stats` 等导出；顶层 v1.78 API 保持原语义。


> v1.99 更新：诊断驱动入口方案（学校基线新学 626/830/387/515）、522 周学校同步校历（衔接 18 周不占正式校历；CET-4 36 周 + CET-6 54 周）、带位纯度数学天花板（CET-6 上限 39.2%）与描述化、小学高 218 产出核心 / 27 认读扩展 / 5 后移衔接与 register 误标 10 词覆写、文本覆盖率 65.2/80.0/90.6/91.9/96.5/97.2/97.7/98.0 与 267 周读前支撑词；审计 137/137、E2E 19/19、项目健康 39/39；单文件 SHA-256 `1ce61632fa2e30ab100ed82570bcacfac89a7b5909ac2facdbe7f1be844b18a3`；learning_loop_v198 / build_learning_pack_v198 / compute_pathway_plan_v198。


> v1.99 更新：条件化排课（zero_prior 604 周；school_baseline 522 周）、高中 90+18 复习窗口、小升初衔接四模式、读前必看封顶 5/6/8、小学高 5 个后移词 deferred_preview、CET-4 111 组 / CET-6 77 组目标线词族复习包、5,600 词内容深度审计；学习应用 6.9；审计 137/137、E2E 19/19、项目健康 39/39；单文件 SHA-256 `29953f8581cc0705508679aa2b860ced48b02ae67be560d31712abca3f633164`；learning_loop_v199 / build_learning_pack_v199 / compute_pathway_plan_v199；详见 docs/LEARNING_LOOP_v1.99.md。
