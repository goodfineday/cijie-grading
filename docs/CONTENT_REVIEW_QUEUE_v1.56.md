# 内容审校工作台（v1.56）

- 队列范围：按自有词频 zipf 降序的高频前 **3000** 词；实际入队 3000 词。
- 性质：**规则预检队列**（`synthetic_rule_precheck`），不是真人审校，不修改词库/内容/`review_status`。
- 高优先（风险分 ≥5）：33；中优先（3–4）：371；低优先（<3）：2596。
- 已真人审校：**0**（`human_review=false`）。

## 风险标记分布

| 标记 | 词数 | 含义 |
|---|---:|---|
| `gai_boundary_margin_small` | 2859 | GAI 距学段边界 <5，学段归属不稳定 |
| `no_usage_note` | 2234 | G1–G5 高频词暂无用法提示（建设项，不是错误） |
| `gai_low_confidence` | 1830 | GAI 后验最大概率 <0.8（低置信） |
| `meaning_long_or_multi` | 1406 | 中文释义较长或含多义分隔符，需确认是否应拆义项 |
| `cji_interval_wide` | 624 | CJI 95% 区间宽度 ≥25，难度不确定性较大 |
| `polysemy_ge3` | 84 | 义项 ≥3，需检查义项排序与覆盖 |
| `content_flag_high` | 24 | 内容敏感标记 high；需人工判断是否保留 |
| `content_flag_medium` | 20 | 内容敏感标记 medium；需人工判断是否保留 |
| `example_short` | 11 | 例句 <20 字符，语境可能不足 |
| `example_multiple_sentences` | 3 | 例句含多个句末标点，需确认是否过长/多句 |

## 优先审校样例（前 30）

| 优先级 | 风险分 | 单词 | 学段 | 标记 | 释义 | 例句 |
|---:|---:|---|---|---|---|---|
| 1 | 8 | dead | G5 | `meaning_long_or_multi;cji_interval_wide;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 死的；不动的 | The plant looked dead after the frost. |
| 2 | 8 | die | G5 | `meaning_long_or_multi;cji_interval_wide;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 死亡；枯萎 | Plants die without water. |
| 3 | 7 | shot | G5 | `meaning_long_or_multi;gai_boundary_margin_small;content_flag_high` | 镜头；射击；注射 | The nurse gave him a flu shot. |
| 4 | 7 | breast | G5 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 乳房；胸部 | The mother held the baby to her breast. |
| 5 | 7 | shoot | G5 | `meaning_long_or_multi;gai_boundary_margin_small;no_usage_note;content_flag_high` | 射击；拍摄 | The students shoot arrows at the target. |
| 6 | 7 | hell | G5 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 地狱；痛苦 | The old tale speaks of heaven and hell. |
| 7 | 7 | naked | G5 | `meaning_long_or_multi;gai_boundary_margin_small;no_usage_note;content_flag_high` | 赤裸的；光秃的 | The naked branch looked sharp against the sky. |
| 8 | 6 | fight | G4 | `meaning_long_or_multi;cji_interval_wide;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 打斗；比赛 | The two teams fight for the ball. |
| 9 | 6 | prisoner | G5 | `cji_interval_wide;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 囚犯 | The prisoner read in his cell. |
| 10 | 5 | god | G5 | `no_usage_note;content_flag_high` | 神 | The old story speaks of a kind god. |
| 11 | 5 | death | G5 | `no_usage_note;content_flag_high` | 死亡 | The old story tells of a king's death. |
| 12 | 5 | battle | G4 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 战斗；斗争 | The story tells of a long battle against the storm. |
| 13 | 5 | kill | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 杀死 | Do not kill the spider; take it outside. |
| 14 | 5 | attack | G4 | `meaning_long_or_multi;gai_boundary_margin_small;no_usage_note;content_flag_medium` | 攻击；进攻 | The team practiced a simple attack during practice. |
| 15 | 5 | mad | G4 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 生气；疯狂的 | Do not be mad at your brother. |
| 16 | 5 | gang | G4 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 一伙；团伙 | The story tells of a small gang. |
| 17 | 5 | rifle | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 步枪 | The museum shows an old rifle. |
| 18 | 5 | prison | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 监狱 | The old prison is now a museum. |
| 19 | 5 | slave | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 奴隶 | The story follows a slave who gains freedom. |
| 20 | 5 | gay | G4 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 同性恋的；快乐的 | We should treat gay people with kindness. |
| 21 | 5 | wine | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 葡萄酒 | The shop sells grape wine. |
| 22 | 5 | wound | G4 | `meaning_long_or_multi;gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_medium` | 伤口；伤 | The small wound is healing. |
| 23 | 5 | sex | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 性别 | The form asks for age and sex. |
| 24 | 5 | slavery | G5 | `gai_boundary_margin_small;no_usage_note;content_flag_high` | 奴隶制 | The book explains the history of slavery. |
| 25 | 5 | weapon | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 武器 | The old weapon hung on the wall. |
| 26 | 5 | drunk | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 醉的 | The drunk man slept on the bench. |
| 27 | 5 | deadly | G5 | `gai_boundary_margin_small;no_usage_note;content_flag_high` | 致命的 | The snake's bite can be deadly. |
| 28 | 5 | murder | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 谋杀 | The novel begins with a murder. |
| 29 | 5 | tobacco | G5 | `gai_boundary_margin_small;gai_low_confidence;no_usage_note;content_flag_high` | 烟草 | The farm stopped growing tobacco. |
| 30 | 5 | violence | G5 | `gai_boundary_margin_small;no_usage_note;content_flag_high` | 暴力 | The story speaks against violence. |

## 审校闭环

1. 打开 `reports/v1.18/content_review_queue_v156.tsv`，按 `priority_rank` 从小到大处理。
2. 真人审校后填写 `human_decision`（`pass` / `fix` / `remove`）、`corrected_meaning_zh`、`corrected_example_original`、`reviewer_notes`、`reviewed_by`、`reviewed_at`。
3. 只有填写了 `reviewed_by` 与 `reviewed_at` 的条目才算人工复核；AI 模拟或规则预检不得计入人审率。
4. 修订内容必须进入测试与版本发布记录，不得直接覆盖历史版本而无审计痕迹。

> 说明：本队列是“把有限的人审时间用在最可能出错/最影响学生的位置”的工作台；未完成真人审校前，对外只能表述为“规则预检完成，真人复核尚未完成”。
