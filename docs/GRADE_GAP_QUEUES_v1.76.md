# 跨预设学段内容缺口队列 v1.76.0

> 11 档预设是项目原创量级锚点，不是官方课标或考试范围；holdout 探针不参与选词。
> 内容层均为 AI 辅助原创（synthetic=true / human_review=false），本队列只用于下一轮建设与真人复核排序。

| 预设 | 词数 | 教学实词 | 缺口词 | 三层完整 | 完整率 | 缺核心 | 缺用法 | 缺义项 | 缺短语 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary_basic` | 500 | 379 | 187 | 192 | 50.66% | 0 | 0 | 153 | 112 |
| `primary_core` | 800 | 634 | 315 | 319 | 50.32% | 0 | 0 | 251 | 192 |
| `junior_basic` | 1600 | 1370 | 647 | 723 | 52.77% | 0 | 0 | 476 | 433 |
| `junior_core` | 1800 | 1568 | 812 | 756 | 48.21% | 0 | 0 | 619 | 561 |
| `senior_compulsory` | 2100 | 1863 | 1057 | 806 | 43.26% | 0 | 35 | 810 | 773 |
| `senior_basic` | 3000 | 2753 | 1897 | 856 | 31.09% | 0 | 418 | 1581 | 1523 |
| `senior_selective` | 3100 | 2853 | 1991 | 862 | 30.21% | 0 | 466 | 1672 | 1612 |
| `senior_core` | 3500 | 3253 | 2385 | 868 | 26.68% | 0 | 755 | 2044 | 1978 |
| `senior_elective` | 4200 | 3952 | 3076 | 876 | 22.17% | 0 | 1387 | 2698 | 2599 |
| `cet4_core` | 4500 | 4252 | 3376 | 876 | 20.6% | 0 | 1686 | 2992 | 2880 |
| `cet6_core` | 6000 | 5749 | 4872 | 877 | 15.25% | 0 | 3173 | 4469 | 4322 |

## 下一轮建议优先词（按缺失层数→词频排序，前 15 个）

- `junior_core`：very、too、always、yes、perhaps、however、sir、often、dear、really、indeed、sometimes、thus、fellow、already
- `senior_basic`：stout、doubtless、appointed、devil、forever、sex、sin、china、remaining、compelled、sergeant、sue、widow、brass、developed
- `senior_core`：stout、doubtless、appointed、devil、forever、sex、sin、china、remaining、compelled、sergeant、sue、widow、brass、developed
- `cet6_core`：stout、doubtless、appointed、devil、forever、sex、sin、china、remaining、compelled、sergeant、sue、widow、brass、developed

> 完整逐词队列见 `reports/v1.18/preset_gap_queues_v176.tsv`；单列初中队列见 `reports/v1.18/junior_gap_queue_v176.tsv`。
