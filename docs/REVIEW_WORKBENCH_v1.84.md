# v1.84 人工复核工作台

- 工作台：`reports/v1.18/review_workbench_v184.csv`，共 375 行，全部 `pending_human_review`，已复核 0 行。
- 课程卡规则预审：1,800 张课程卡中规则标记 0 张；该结果只代表表面/跨卡规则通过，不代表人工语义复核完成。
- 分类：重复例句 80 / 重复译文 89 / 敏感语境 126 / 短语屈折未命中 59 / 中文含拉丁字母 21。
- AI 仅提供 `ai_precheck_action` 与 `ai_precheck_hint`，状态固定 `suggested_only_not_human_review`。
- 裁决列 `review_decision`、`reviewer_role`、`reviewed_at`、`final_text` 留空待真人填写；不伪造复核。
- 适用对象：真人教师/编辑；建议先处理 P1 敏感语境，再处理 P2 重复与短语，最后 P3 译文润色。
