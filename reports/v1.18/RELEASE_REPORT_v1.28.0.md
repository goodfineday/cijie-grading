# 词阶 CiJie v1.28.0 发布报告

**发布日**：2026-12-23  
**版本**：v1.28.0（算法继续冻结 **CGF-1.4**，框架 **CiJie-2.2**）  
**主线**：为摆脱 wordfreq 许可寻找新路径——引入 **MIT 许可的 FrequencyWords 干净词频 profile**，并完成全库重建与效标评估。

---

## 1. 本版关键发现

用 MIT FrequencyWords（`en_full.txt`，166 万词形、7.35 亿词次）替换 wordfreq 派生 `zipf`，按原 `build_lexicon.py --zipf-map` 完整重建词库：

| 指标 | 默认（wordfreq） | MIT profile | 结论 |
|---|---:|---:|---|
| 词频覆盖 | 15,753/15,753 | **15,733/15,753 = 99.87%** | 仅 20 个极专业词回退 2.0 |
| 与原 CJI Spearman | — | **0.9783** | 排序高度一致 |
| 平均绝对 CJI 变化 | — | 2.84 分（最大 18.7） | 小幅 |
| **外部 L2 AoA 效标** | **0.4678** | **0.5214**（95% CI 0.4835–0.5589） | **提升 +0.0536** |
| G1–G4 核心覆盖（按新学段） | 100% | **100%** | 不变 |
| G5 核心覆盖（按新学段） | 100% | 95.04% | 130 词待补 |
| G6/G7 核心覆盖（按新学段） | 15.16%/9.75% | 34.14%/15.06% | 因词上移而提高 |

**意义**：这不是“为了许可牺牲效度”，而是**换干净数据后效标反而更好**。FrequencyWords 偏口语/字幕，更接近 L2 学习者的接触频率，因此与 L2 AoA 相关性更高。该结果为事后观察，已在文档中披露。

## 2. 交付物

- `data/external/frequencywords_en_zipf.tsv`：15,753 行 `word,count,zipf` 映射（MIT 仓库派生；原 20MB 文本未入库）。
- `data/cijie_lexicon_mit.tsv`：完整重建的 15,753 条、56 列 MIT profile 词库。
- `reports/v1.18/lexicon_mit_summary.json`、`reports/v1.18/mit_frequency_profile_v128.json`。
- `scripts/build_mit_frequency_map_v128.py`、`scripts/evaluate_mit_profile_v128.py`。
- `docs/MIT_FREQUENCY_PROFILE_v1.28.md`：许可、方法、评估、迁移路径、复现命令。
- `tests/test_v31.py`；全量 **216 项测试通过**。

## 3. 为什么本版不直接切换默认词库

3,549 个词的 `grade_band` 发生变化（G3 1,864→1,483、G4 1,864→1,622、G5 2,773→2,620、G7 5,129→6,030），核心内容模块的 `grade_band` 标签与 G5 的 130 条缺口需要同步迁移；直接切换会造成“词条在 G5、释义模块标 G6”的错位。因此：

- `data/cijie_lexicon.tsv` 默认保持不变；
- MIT profile 以候选文件入库，随时可评估/切换；
- **v1.29 目标**：核心内容学段重标 + G5 补 130 条 + 测试/文档迁移，然后默认切换到 MIT profile，真正去掉 wordfreq。

## 4. 仍诚实保留的边界

- MIT 是 FrequencyWords 仓库声明许可；OpenSubtitles 上游数据的最终法律意见仍建议律师确认（但比 CC BY-SA 的 wordfreq 清晰）。
- 默认词库 `zipf` 目前仍是 wordfreq 派生值，许可未清零。
- 真人研究未实施（仅有模板与 AI 模拟）；软著/商标/律师复核未提交。
- G6/G7 仍稀疏；词库仍自动预标注。

## 5. 下一步（v1.29）

1. 按 MIT profile 重标 8,313 条核心内容的 `grade_band`，补 G5 缺口 130 条。
2. 更新测试硬断言与文档统计，切换 `data/cijie_lexicon.tsv` 为 MIT profile。
3. 切换后重跑外部 AoA、AI 模拟研究、材料包，发布 v1.29.0，并在 README 写明“默认词库不再使用 wordfreq”。