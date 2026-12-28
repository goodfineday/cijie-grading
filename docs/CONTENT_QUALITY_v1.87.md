# v1.87 内容质量复核与 AI 模拟评审校准

- 课程卡扫描：3200 张（含深度字段 2648 张）；问题卡 0 张；阻断项 0；通过 True。
- 问题码：`{}`。
- v1.86 面板 33 条 revise_hint 校准：`{"likely_false_positive": 26, "needs_human_spotcheck": 7}`；flag 分布 `{"word_repeated": 9, "translation_ratio": 20, "example_punctuation": 4}`。
- 所有校准行 `human_review=false`，保留原提示，仅标注 likely_false_positive / needs_human_spotcheck；不冒充人工复核。
- 规则扫描发现的问题与校准结果仅作抽检线索，不修改冻结主内容库；真实人工复核与真实学生证据仍为 0。
