# 跨预设学段内容缺口队列 v1.75.0

> 11 档预设是项目原创量级锚点，不是官方课标或考试范围；holdout 探针不参与选词。
> 内容层均为 AI 辅助原创（synthetic=true / human_review=false），本队列只用于下一轮建设与真人复核排序。

| 预设 | 词数 | 缺口词 | 三层完整 | 完整率 | 缺核心 | 缺用法 | 缺义项 | 缺短语 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `primary_basic` | 500 | 300 | 200 | 40.0% | 0 | 0 | 264 | 164 |
| `primary_core` | 800 | 471 | 329 | 41.12% | 0 | 0 | 403 | 277 |
| `junior_basic` | 1600 | 903 | 697 | 43.56% | 0 | 0 | 712 | 584 |
| `junior_core` | 1800 | 1070 | 730 | 40.56% | 0 | 0 | 856 | 715 |
| `senior_compulsory` | 2100 | 1320 | 780 | 37.14% | 0 | 39 | 1052 | 933 |
| `senior_basic` | 3000 | 2171 | 829 | 27.63% | 0 | 425 | 1833 | 1694 |
| `senior_selective` | 3100 | 2265 | 835 | 26.94% | 0 | 473 | 1924 | 1783 |
| `senior_core` | 3500 | 2659 | 841 | 24.03% | 0 | 762 | 2296 | 2149 |
| `senior_elective` | 4200 | 3352 | 848 | 20.19% | 0 | 1395 | 2951 | 2772 |
| `cet4_core` | 4500 | 3652 | 848 | 18.84% | 0 | 1694 | 3245 | 3054 |
| `cet6_core` | 6000 | 5151 | 849 | 14.15% | 0 | 3184 | 4725 | 4500 |

## 下一轮建议优先词（按缺失层数→词频排序，前 15 个）

- `junior_core`：a、he、was、his、had、is、they、him、she、were、we、or、which、are、when
- `senior_basic`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue
- `senior_core`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue
- `cet6_core`：hers、stout、doubtless、appointed、devil、everyone、forever、ours、sex、sin、china、remaining、compelled、sergeant、sue

> 完整逐词队列见 `reports/v1.18/preset_gap_queues_v175.tsv`；单列初中队列见 `reports/v1.18/junior_gap_queue_v175.tsv`。
