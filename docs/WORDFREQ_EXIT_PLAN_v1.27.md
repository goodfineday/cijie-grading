# wordfreq 许可退出评估与路线（v1.27）

> 结论先说：**本版尝试了替换，但在现有语料规模下不能科学地替换。**  
> 主词库 `zipf` 继续沿用 wordfreq 派生值并保留许可待复核声明；新增一个可复现的干净词频实验，等语料达标后再切换。

## 1. 为什么要退出

`wordfreq 3.1.1` 代码是 Apache-2.0，但其数据文件含 CC BY-SA 4.0 来源（Wikipedia、Leeds Internet Corpus、ParaCrawl、OpenSubtitles、SUBTLEX 等，见其 METADATA）。`zipf` 若被视为数据库派生内容，商用时可能触发署名与 ShareAlike 义务。`docs/LICENSE_REVIEW_v1.25.md` 的 6 个律师问题仍未答复。

## 2. v1.27 已做的实验

新增 `scripts/clean_frequency_experiment_v127.py`：

- 语料：项目自有语料 68,920 词次 + 本地临时下载的 6 本公有领域英文小说（Project Gutenberg，共 713,096 词次；**未提交到仓库**，仓库只保留聚合报告）。
- 词频：`zipf = log10(count / total × 1,000,000) + 3`；未覆盖词回退 `zipf = 2.0`。
- 不修改 `data/cijie_lexicon.tsv`，只输出 `reports/v1.18/clean_frequency_experiment_v127.json`。

| 指标 | 结果 |
|---|---:|
| 总词次 | 782,016 |
| 词形数 | 27,791 |
| 词库覆盖 | 11,020 / 15,753 = **69.95%** |
| 干净 CJI vs 原 CJI Spearman | 0.9367 |
| 平均绝对变化 | 4.58 分（最大 22.6） |
| **外部 L2 AoA 效标 Spearman** | **0.3532**（原 0.4678，下降 0.1146） |
| 15,753 条中未覆盖 | 4,733 条（30.05%） |

**判定：不采用（`decision=not_adopted`）。** 用不足 100 万词次、覆盖 70% 的语料替换，外部效标从 0.468 跌到 0.353，构念效度明显受损；为“许可干净”牺牲测量效度，不符合本项目“科学、谨慎”的底线。

## 3. 什么时候才允许切换

沿用并细化 `own_corpus_gate.py` 门槛：

| 条件 | 门槛 | 说明 |
|---|---:|---|
| 语料规模 | ≥ 1,000 万词次 | 至少覆盖叙事、说明/学术、对话、儿童阅读四类 |
| 词形数 | ≥ 100,000 | 降低未覆盖词比例 |
| 词库覆盖率 | ≥ 95% | 未覆盖词必须有可辩护的回退 |
| 来源许可 | 100% 自有/公有领域/CC0/CC-BY 4.0 | 每篇 manifest + SHA-256 + 词数 |
| 外部 L2 AoA | ≥ 0.44（基线 0.4678 的 0.02 内） | 防止 F 维度失真 |
| 与原 CJI Spearman | ≥ 0.97 | 防止全库阶别大漂移 |

只有全部满足，才用 `--zipf-map` 重建主词库；否则保持现状并披露。

## 4. 现实的三条路线

1. **路线 A（当前）**：继续使用 wordfreq 派生 `zipf`，同时向律师确认“单列派生数值”是否受 CC BY-SA 约束；对外不宣称“完全自有数据”。
2. **路线 B（推荐中期）**：批量建设自有原创分级读物 + 核验过的公有领域文本，先到 100–200 万词次，观察外部效标是否回到 0.44+；逐步逼近 ≥ 1,000 万词次后再切换。
3. **路线 C（最稳但最慢）**：完全重写 F 维度为不依赖外部语料的“自有语料暴露度”，并重新校准权重/CGF 版本；需要新的效标样本，不能偷偷改。

## 5. 复现

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\clean_frequency_experiment_v127.py `
  --public-domain-dir <公有领域txt目录> `
  --out reports\v1.18\clean_frequency_experiment_v127.json
```

不提供 `--public-domain-dir` 时只用自有语料，覆盖与效标会更低——这本身就是“语料不足”的证据。
## 6. v1.28 更新：找到更优路径（MIT FrequencyWords）

用 MIT 许可的 FrequencyWords `en_full.txt` 替换 `zipf` 并完整重建词库，结果显著优于自有语料方案：

- 覆盖 15,733/15,753 = **99.87%**；与原 CJI Spearman **0.9783**；平均绝对变化 2.84 分。
- **外部 L2 AoA 效标 0.5214（95% CI 0.4835–0.5589），高于 wordfreq 基线 0.4678**。
- 已产出候选词库 `data/cijie_lexicon_mit.tsv` 与报告 `reports/v1.18/mit_frequency_profile_v128.json`，详见 `docs/MIT_FREQUENCY_PROFILE_v1.28.md`。
- 暂未切换默认：3,549 词学段变化，核心内容 `grade_band` 与 G5 的 130 条缺口需在 v1.29 迁移；迁移后即可默认去掉 wordfreq。


## 7. v1.29 更新：公用领域自建词频（零第三方词频表）

- 通过 Project Gutenberg（977 本，含儿童/校园 416 本，儿童题材 ×12 加权）自行统计词频：2.58 亿加权词次、218,891 词形，覆盖词库 93.59%。
- 外部 L2 AoA 0.4382（95% CI 0.3971–0.4765），默认 0.4678，Δ −0.0296；与默认 CJI Spearman 0.9271。
- 因效标低于默认、且 5,176 词学段变动会降低核心内容学段覆盖，判定 `not_adopted`：默认词库不切换，干净候选 `data/cijie_lexicon_pd.tsv` 入库，可显式采用。详见 `docs/OWN_PD_FREQUENCY_v1.29.md`。

## 8. v1.30 更新：退出完成（默认词库已切换为自有词频）

- v1.30.0 起默认词库 `data/cijie_lexicon.tsv` 的 `zipf` 全部来自 CiJie-Original-Frequency-1.0，默认构建、benchmark、validate、diagnostics、calibrate-reliability 均不再导入或自动启用 wordfreq；`pyproject.toml` 移除 wordfreq 可选依赖。
- 代价如实保留：外部 L2 AoA 0.4382（旧基线 0.4678）、5,176 词学段变化、1,010 词回退 zipf=1.0、5 个罕见书面高阶词落回 S4。
- 剩余边界：IPA 仍基于 CMUdict（BSD 风格声明）与 Misaki（Apache-2.0）转换结果；Git 历史旧提交仍保留含 wordfreq 派生数值的历史词库，对外发布请以 v1.30.0+ tag/Release 为准。详见 `docs/OWN_FREQUENCY_v1.30.md`。

---

> **状态（v1.31.0）**：v1.30 已从默认构建/评测路径彻底移除 wordfreq；v1.31 已清理 Git 历史中的旧词库/MIT 派生 blob 并下架旧 Release 资产（docs/HISTORY_PURGE_v1.31.md）。
