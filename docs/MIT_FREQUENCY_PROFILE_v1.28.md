# MIT 干净词频 Profile（v1.28）
---

> **状态更新（v1.28.1）**：本 profile **不采用**。项目方决策：不引入任何新增第三方数据许可风险，默认词库不切换，MIT 派生数据文件已从仓库移出；本文档仅作为评估与审计记录保留。见 `docs/DECISION_v1.28.1_MIT_PROFILE_NOT_ADOPTED.md`。

---


> 结论：**找到了一条比“继续扩自有语料”更快、而且效标更好的路线**：用 MIT 许可的 FrequencyWords 英文词频表替换 wordfreq，构建 CGF-1.4 的干净 profile。  
> 本版先作为**候选 profile**入库，默认词库暂不切换；迁移核心内容学段标签后即可默认切换，彻底去掉 wordfreq 派生值。

## 1. 数据来源与许可

| 项目 | 内容 |
|---|---|
| 数据集 | FrequencyWords（Hermit Dave） |
| 仓库 | `https://github.com/hermitdave/FrequencyWords` |
| 文件 | `content/2018/en/en_full.txt`（约 166 万词形，7.35 亿词次） |
| 仓库许可 | **MIT**（GitHub 许可证识别为 MIT） |
| 本项目生成物 | `data/external/frequencywords_en_zipf.tsv`（仅 `word,count,zipf` 三列）与 `data/cijie_lexicon_mit.tsv` |
| 备注 | 原 20MB 文本未入仓库；仅保留派生映射与署名。正式商发前建议律师确认 MIT 覆盖范围（OpenSubtitles 来源） |

## 2. 构建方法

1. 读取 `en_full.txt`，统计 `total = Σcount`。
2. 对词库每个词：`zipf = log10(count / total × 1,000,000) + 3`；未收录的 20 个词回退 `2.0`。
3. 生成 `data/external/frequencywords_en_zipf.tsv`（15,753 行）。
4. 用现有 `scripts/build_lexicon.py --zipf-map data/external/frequencywords_en_zipf.tsv` 完整重建：
   - 词库 15,753 条、56 列不变；
   - CGF-1.4 权重、公式、切点**不变**；
   - `auto_annotate` 会随新 `zipf` 重新估计 register/concreteness；
   - GAI/学段、主题、词族等全部重算。

## 3. 评估结果

来源：`reports/v1.18/mit_frequency_profile_v128.json`

| 指标 | 默认（wordfreq） | MIT profile | 判断 |
|---|---:|---:|---|
| 词频覆盖 | 15,753 / 15,753 | **15,733 / 15,753 = 99.87%** | 仅 20 个极专业词回退 |
| 与原 CJI Spearman | — | **0.9783** | 排序高度一致 |
| 平均绝对 CJI 变化 | — | 2.84 分（最大 18.7） | 小幅可控 |
| **外部 L2 AoA 效标** | **0.4678** | **0.5214**（95% CI 0.4835–0.5589） | **提升 +0.0536** |
| G1–G4 核心内容覆盖（按新学段） | 100% | **100%** | 不变 |
| G5 核心内容覆盖（按新学段） | 100% | 95.04% | 130 个词需补 |
| G6/G7 核心内容覆盖（按新学段） | 15.16% / 9.75% | 34.14% / 15.06% | 因词上移而提高 |
| 学段标签变化词数 | — | 3,549 | 迁移工作量所在 |

**为什么外部效标反而更好**：FrequencyWords 基于对白/口语字幕，比 wordfreq 混合语料更接近“中国英语学习者首次接触英语单词的暴露顺序”，因此 L2 AoA 相关性更高。这是一次“换干净数据 + 效标更好”的双赢，但需要在文档里说明这是**事后观察**，不是预注册假设。

## 4. 为什么还不直接把默认词库切过去

- 3,549 个词的 `grade_band` 变化：G3 1,864→1,483、G4 1,864→1,622、G5 2,773→2,620、G7 5,129→6,030。
- 核心内容模块的 `grade_band` 标签是按旧学段写的；若直接切换，会出现“词条在 G5 但释义模块标 G6”的错位，且 G5 覆盖从 100% 掉到 95.04%。
- 现有 213 项测试中多处硬断言旧学段数量（G2 292 / G3 1864 / G4 1864 / G5 2773 / G6 560 / G7 560）。

因此本版：
- `data/cijie_lexicon.tsv` **保持 v1.27 默认不变**；
- 新增 `data/cijie_lexicon_mit.tsv` 作为候选 profile；
- 目标是 v1.29 完成“核心内容学段重标 + G5 补 130 条 + 测试/文档切换”，然后默认切换，真正去掉 wordfreq。

## 5. 复现

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
# 1) 生成 MIT 词频映射（需本地 en_full.txt）
python scripts\build_mit_frequency_map_v128.py --en-full <en_full.txt> --out data\external\frequencywords_en_zipf.tsv
# 2) 重建 profile（约 5 分钟）
python scripts\build_lexicon.py --src-dir data\lexicon_src `
  --out data\cijie_lexicon_mit.tsv `
  --summary reports\v1.18\lexicon_mit_summary.json `
  --zipf-map data\external\frequencywords_en_zipf.tsv --samples 300
# 3) 评估
python scripts\evaluate_mit_profile_v128.py
```

## 6. 风险与红线

- MIT 是仓库声明的许可，不等于律师对“OpenSubtitles 上游数据”的最终意见；商发前仍应让律师扫一眼，但这比 CC BY-SA 的 wordfreq 清晰得多。
- 不修改 CGF-1.4 算法版本，仅替换 F 维输入数据源；所有差异通过 profile 报告披露。
- 不对外宣称“零风险/完全自有数据”；可说“词频改用 MIT 许可的 FrequencyWords profile，算法不变、效标已复核”。

---

> **状态（v1.31.0）**：本方案从未采用；v1.31 已把 MIT 派生词库 blob 从 Git 历史清除，旧 Release 资产已下架。
