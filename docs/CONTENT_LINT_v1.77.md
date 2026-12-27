# 多维内容质量 lint v1.77.0

> 结论：`passed=True`（阻断项 0，提示项 3）。启发式 lint 不替代真人审校。

## 分层审计

| 层 | 条数 | 缺译文 | 重复例句 | 严格重复译文 | 无中文译文 | 译文长度可疑 | 拉丁占比偏高 |
|---|---:|---:|---:|---:|---:|---:|---:|
| core | 15753 | 0 | 0 | 0 | 0 | 0 | 2 |
| usage | 3145 | 0 | 0 | 0 | 0 | 0 | 0 |
| sense | 1921 | 0 | 0 | 0 | 0 | 0 | 0 |
| phrase | 2614 | 0 | 0 | 0 | 0 | 0 | 0 |

- 短语逐字缺失：522（其中 v1.76+ 新增阻断项 0；历史允许屈折形态，仅作提示）
- 模板化开头 Top10 占比：0.086（提示阈值 0.25）
- 跨层共享例句：88（同词 44、词族相关 33、无关跨词 11）

## 阻断项

- 无

## 提示项

- {"layer": "core", "zh_length_or_latin_suspect": 0, "zh_latin_heavy": 2}
- {"layer": "phrase", "legacy_non_verbatim_or_inflected": 522, "policy": "historical_advisory_only"}
- {"layer": "cross_layer", "cross_headword_unrelated": 11, "policy": "advisory_not_blocker"}
