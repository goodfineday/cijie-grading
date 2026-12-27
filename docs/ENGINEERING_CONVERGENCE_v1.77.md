# 词阶 CiJie v1.77 工程收敛与历史冻结说明

> 目的：把“每次版本靠临时脚本和全局替换”改为可重复、可验证、可审计的工程流程，避免再次出现历史文档数字被批量替换覆盖的事故。

## 1. 单一重建入口

`scripts/rebuild_v177.py` 是 v1.77 的唯一主入口，顺序执行：

1. 核心导出与既有审计：`export_core_content.py`、`export_senses_phrases_v167.py`、`export_usage_v171.py`、`build_topic_index_v140.py`、`grade_depth_profile_v176.py`、`junior_gap_queue_v176.py`、`preset_gap_queue_v176.py`、`build_full_provenance_v176.py`、`export_passage_preteach_v176.py`、`quality_audit_v176.py`、`content_quality_audit_v176.py`、`remediation_queue_v176.py`、`review_trail_v176.py`、`passages_audit_v176.py`、`holdout_eval_v176.py`、`cat_eval_v176.py`、`efficacy_sim_v176.py`、`ai_human_sim_review_v176.py`、`registration_stats_v176.py`、`make_human_review_kit_v176.py`、`teacher_pack_review_v176.py`、`teacher_workflow_walkthrough_v176.py`、`ai_expert_panel_v176.py`。
2. v1.77 专项：`lexical_metadata_audit_v177.py`、`grade_depth_profile_v177.py`、`priority_gap_queue_v177.py`、`content_lint_v177.py`、`decodability_audit_v177.py`、`human_evidence_kit_v177.py`、`analyze_teacher_review_v177.py`、`build_review_status_v177.py`。
3. 数据契约与学习包：`export_data_contract_v140.py`、`export_stage_packs_v154.py`。
4. 报告与守卫：`project_health_v177.py`、`doc_consistency_v177.py`、`history_guard_v177.py`。

- 支持 `--skip-dist` 快速验证；任何一步失败立即中止并打印失败脚本。
- 旧 `rebuild_v176.py` 保留用于历史复现，不再作为当前发布入口。

## 2. 历史冻结规则

- 当前版本说明只写在 `README.md` 顶部 **一个** `> **vX.Y 当前版本` 块，以及 `CHANGELOG.md` 新条目。
- `MODEL_CARD.md` / `DATA_CARD.md` 顶部的历史版本块是冻结记录，只能用“新增段落”方式追加，禁止用当前版本数字批量替换历史数字。
- 已发生并修复的事故：v1.76 末尾批量替换把 v1.75 历史块的 4,419 / 3,115 / 23,378 改成 4,535 / 3,145 / 23,524。v1.77 已恢复，并由 `scripts/history_guard_v177.py` 检查：
  - `MODEL_CARD.md` / `DATA_CARD.md` 同时存在 `v1.75 历史版本` 块与 `4,419`、`3,115`、`23,378`；
  - v1.75 历史块内不得出现 `4,535`、`3,145`、`23,524`；
  - `README.md` 只有一个 `当前版本` 块且为 v1.77。
- 旧脚本中写死 `1.76.0` 的报告（`reports/v1.18/*_v176.json`）视为 v1.76 冻结快照，v1.77 不覆盖其版本号；当前版本一致性由 `doc_consistency_v177.py` 检查。

## 3. 发布自动化

- `out/v173/make_assets_v177.py`：构建 wheel / sdist 与三个 zip（data-contract、stage-packs、evidence-pack），写 `dist/SHA256SUMS_v1.77.0.txt`。
- `out/v173/push_api_v177.py`：在 `github.com:443` 不通时使用 `api.github.com` 逐 blob 创建 tree/commit/ref（token 通过 `git credential fill` 获取，不落盘、不打印）。
- `out/v173/release_github_v177.py`：按标签获取或创建 Release，删除不匹配资产后上传 5 个资产；`verify_release177.py` 校验大小与 digest。
- 发布后必须核对：tag 指向当前提交、main 与远端一致、Release 正文与资产名均为 1.77.0、5 个资产本地/远端 digest 全部一致。

## 4. 本轮工程约束与遗留

- 本轮不新增/改写主词库与内容条目（总量 15,753 / 3,145 / 4,535 / 91 保持不变），仅增加审计、画像、队列、状态索引与证据工具。
- 未做：真实教师/学生采集、G4–G7 内容扩写、G1/G2 短文改写、队列排序去噪、lint `origin` 字段修复。这些均已在 `UPGRADE_NOTES_v1.77.md` 明确列出，不用“已解决”掩盖。