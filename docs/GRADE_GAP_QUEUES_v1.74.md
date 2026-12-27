# 跨预设学段内容缺口队列 v1.74.0

> 11 档预设是项目原创量级锚点，不是官方课标或考试范围；holdout 探针不参与选词。
> 内容层均为 AI 辅助原创（synthetic=true / human_review=false），本队列只用于下一轮建设与真人复核排序。

| 预设 | 词数 | 缺口词 | 三层完整 | 完整率 | 缺核心 | 缺用法 | 缺义项 | 缺短语 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary_basic` | 500 | 300 | 200 | 40.0% | 0 | 0 | 264 | 165 |
| `primary_core` | 800 | 471 | 329 | 41.12% | 0 | 0 | 403 | 278 |
| `junior_basic` | 1600 | 914 | 686 | 42.88% | 0 | 0 | 717 | 595 |
| `junior_core` | 1800 | 1084 | 716 | 39.78% | 0 | 0 | 864 | 730 |
| `senior_compulsory` | 2100 | 1336 | 764 | 36.38% | 0 | 39 | 1061 | 951 |
| `senior_basic` | 3000 | 2210 | 790 | 26.33% | 0 | 440 | 1864 | 1736 |
| `senior_selective` | 3100 | 2308 | 792 | 25.55% | 0 | 493 | 1959 | 1829 |
| `senior_core` | 3500 | 2705 | 795 | 22.71% | 0 | 792 | 2334 | 2199 |
| `senior_elective` | 4200 | 3398 | 802 | 19.1% | 0 | 1425 | 2989 | 2826 |
| `cet4_core` | 4500 | 3698 | 802 | 17.82% | 0 | 1724 | 3283 | 3108 |
| `cet6_core` | 6000 | 5197 | 803 | 13.38% | 0 | 3214 | 4763 | 4555 |

## 下一轮建议优先词（按缺失层数→词频排序，前 15 个）

- `junior_core`：a、he、was、his、had、is、they、him、she、were、we、or、which、are、when
- `senior_basic`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue
- `senior_core`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue
- `cet6_core`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue

> 完整逐词队列见 `reports/v1.18/preset_gap_queues_v174.tsv`；单列初中队列见 `reports/v1.18/junior_gap_queue_v174.tsv`。
