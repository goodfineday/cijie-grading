# v1.4 报告说明

本目录保存 CGF-1.4 的可复现评估输出（数据仍为 150 词原创锚点 + 60 词留出集，未引入任何第三方教材/词典数据）。

| 文件 | 内容 | 复现命令 |
|---|---|---|
| `diagnostics.json` | 维度相关/VIF、消融、影子结构实验、分组公平性、阶段概率校准 | `python -m cijie diagnostics --prob-samples 600 --bootstrap 300 --seed 42 --out reports/v1.4/diagnostics.json` |
| `benchmark_manual.json` | 150 锚点、人工标注+wordfreq | `python -m cijie benchmark --out reports/v1.4/benchmark_manual.json` |
| `benchmark_no_wordfreq.json` | 150 锚点、无词频（含 IPA） | `python -m cijie benchmark --no-wordfreq --out reports/v1.4/benchmark_no_wordfreq.json` |
| `benchmark_auto.json` | 150 锚点、自动标注 | `python -m cijie benchmark --auto --out reports/v1.4/benchmark_auto.json` |
| `holdout_benchmark_manual.json` | 60 留出集、人工标注 | `python -m cijie benchmark --data data/holdout_lexicon.tsv --out reports/v1.4/holdout_benchmark_manual.json` |
| `holdout_benchmark_auto.json` | 60 留出集、自动标注 | `python -m cijie benchmark --data data/holdout_lexicon.tsv --auto --out reports/v1.4/holdout_benchmark_auto.json` |
| `reliability_calibration.json` | 经验可靠性校准 | `python -m cijie calibrate-reliability --out reports/v1.4/reliability_calibration.json` |
| `simulation.json` | Rasch/DIF/BT/IRR 合成数据自证 | `python -m cijie simulate --reps 20 --persons 80 --items 12 --seed 42 --out reports/v1.4/simulation.json` |
| `uncertainty_attribution.json` | 6 个代表词的输入/权重λ 方差分解 | `PYTHONPATH=src python scripts/uncertainty_attribution_report.py --out reports/v1.4/uncertainty_attribution.json` |
| `external_kit/` | 150 词 × 3 评分者匿名评分表示例（含协调者 `blind_key.csv`） | `python scripts/make_rating_sheets.py --input data/anchor_lexicon.tsv --out reports/v1.4/external_kit --raters 3 --seed 42` |

> 注意：`simulation.json` 只验证统计实现与区间行为，不代表真实效度；`external_kit/` 是工具示例，不是已完成的外部评分数据。真实独立评分者与学习者数据仍按 `docs/VALIDATION_PROTOCOL.md` 收集。