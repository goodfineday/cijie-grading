# 自有语料词频（zipf）管线说明（v1.25）

> 目标：为 `zipf` 列提供一条**不依赖 wordfreq 数值**的自有语料替代路径；同时诚实记录当前语料规模不足，不能立刻替换主词库。

## 1. 已实现的管线

```
自有英文文本
   │
   ├─ src/cijie/core_content*.py 的原创例句
   ├─ src/cijie/passages.py 的原创短文/对话/听力脚本
   └─ README / docs/*.md 的英文说明
   │
   ▼
cijie.corpus.build_frequency_table
   │  zipf = log10(count / total * 1e9)
   ▼
data/own_corpus/own_corpus_freq.tsv
data/own_corpus/own_corpus_zipf_map.tsv   （word, own_count, own_zipf）
   │
   ▼
python scripts/build_lexicon.py --zipf-map data/own_corpus/own_corpus_zipf_map.tsv ...
```

对应脚本：`scripts/build_own_corpus_zipf.py`。

## 2. 当前基线结果（v1.26）

| 指标 | v1.25 | v1.26 |
|---|---:|---:|
| 总词次 | 66,796 | **68,920** |
| 不同词形 | 10,444 | **10,526** |
| 词库被覆盖 | 8,381 | **8,391** |
| 词库覆盖率 | 53.20% | **53.27%** |
| 清单纳入原创短文 | 0 篇 | **12 篇（1,405 词）** |

分学段覆盖率见 `reports/v1.18/own_corpus_zipf_report.json`。

## 3. 为什么现在不能直接替换 wordfreq

1. **规模不足**：6.89 万词次远低于通用语料（通常千万级以上）；低频学术词大量未出现。
2. **领域偏差**：语料以教学例句、短文和项目文档为主，功能词与教学高频词被高估，专业词被低估。
3. **zipf 绝对值不可比**：自有语料的 `count / total` 与通用语料分布不同，直接替换会改变 F 维度与全库 CJI。
4. **覆盖率不足**：仅 53.20%，未覆盖词没有可信的自有频次。

因此 v1.25 **没有**用自有语料重建主词库；`zipf` 列仍沿用原来的构建来源，并在 `docs/PROVENANCE.md` 中继续披露 wordfreq 数据许可的待复核状态。

## 4. 达到可替换门槛的建议

| 门槛 | 建议值 | 说明 |
|---|---|---|
| 语料规模 | ≥ 1,000 万词次 | 覆盖 G1–G7 与学术/日常/叙事多文体 |
| 词库覆盖率 | ≥ 95% | 未覆盖词需有明确回退策略 |
| 文体平衡 | 至少 4 类 | 日常叙事、说明/学术、对话、儿童阅读 |
| 来源合规 | 100% 自有或公有领域 | 每篇保留作者、日期、许可、哈希 |
| 分布复核 | 与旧 zipf Spearman ≥ 0.90 | 防止 F 维度剧烈漂移 |

达到上述门槛后，再跑 `--zipf-map` 重建、全量诊断与外部效标复核；在复核通过前，不替换主词库、不宣传“完全脱离外部数据”。

## 5. 复现

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\build_own_corpus_zipf.py `
  --lexicon data\cijie_lexicon.tsv `
  --out-dir data\own_corpus `
  --report reports\v1.18\own_corpus_zipf_report.json
```
## 6. 发布门槛脚本（v1.25）

`scripts/own_corpus_gate.py` 将第 4 节门槛固化为机器检查：

```powershell
python scripts\own_corpus_gate.py --report reports\v1.18\own_corpus_zipf_report.json --out reports\v1.18\own_corpus_gate.json
```

当前输出：`passed=false`、`minimum_usable_met=false`，决策为“继续保留外部频率并标注来源；自有语料仅作研究/对照，不得宣称完全脱离外部数据”。只有 `passed=true` 才允许把主词库的频率来源切换为自有语料。

## 7. 语料扩展包清单（v1.25 → v1.26 落地）

外部/授权文本或原创文本进入语料前先登记 `data/own_corpus/manifest.tsv`，再用 `scripts/corpus_manifest_audit.py` 审核许可白名单、来源类型、SHA-256、词数与重复项。详见 `docs/CORPUS_PACK_PROTOCOL.md`。

**v1.26 状态**：`data/own_corpus/texts/` 已落地 12 篇独立原创英文短文（1,405 词），`manifest.tsv` 12 条 `ORIGINAL` 记录；审计 `n_docs=12 / n_eligible=12 / issues=[] / eligible=true`。`build_own_corpus_zipf.py` 已支持 `--manifest` 与 `--text-root`，报告记录 `manifest_docs_included=12`。清单合规只说明这 12 篇可用，不等于达到替换门槛；`own_corpus_gate.py` 仍 `passed=false`，主词库 `zipf` 仍未替换。

复现命令：`python scripts\build_original_corpus_pack_v126.py` → `python scripts\corpus_manifest_audit.py --out reports\v1.18\corpus_manifest_audit.json` → `python scripts\build_own_corpus_zipf.py --include-docs --report reports\v1.18\own_corpus_zipf_report.json` → `python scripts\own_corpus_gate.py --out reports\v1.18\own_corpus_gate.json`。
