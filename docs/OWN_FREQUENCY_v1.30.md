# 完全自有词频落地（v1.30.0）：默认词库切换为 CiJie-Original-Frequency-1.0

> 一句话：**从 v1.30.0 起，`cijie_lexicon.tsv` 的 `zipf` 全部由本项目自建词频画像计算（Project Gutenberg 公版文本 + 本项目原创语料），默认构建、默认评测与诊断路径都不再导入或回退到 `wordfreq`。** 代价是外部 L2 AoA 效标由 0.4678 降到 0.4382、学段边界有漂移——这些差异在下文完整披露。

---

## 1. 为什么切换

- 用户的明确目标是「词库与后续单词表、学习资料**完全的、自己的、完全的版权**」，不接受引入任何新的第三方词频数据（MIT FrequencyWords 也已于 v1.28.1 撤回）。
- v1.29.0 已把干净路线跑通（覆盖率 93.59%、外部 L2 AoA 0.4382），但当时因效标略低而**只作为候选、未切换默认**。v1.30.0 按「版权优先」正式切换。

## 2. 词频画像是什么（CiJie-Original-Frequency-1.0）

| 项目 | 内容 |
| --- | --- |
| 语料 | Project Gutenberg 公版英文文本 **977 本**（通用/文学 561 + 儿童/校园 416）；原文**不入库** |
| 原始规模 | 通用文本 32,600,713 词次；儿童文本 20,414,063 词次（原始）；儿童题材权重 ×12 |
| 加权规模 | 257,867,523 加权词次；218,891 个词形 |
| 自有语料 | 本项目原创核心例句/短文构成的 `data/own_corpus/own_corpus_freq.tsv`（68,920 词次，权重 1） |
| 词频换算 | `zipf = log10(count / total × 1e6) + 3`，词形计数，未覆盖词保守回退 `1.0` |
| 产物 | `data/own_corpus/own_frequency_profile.tsv`（规范词频表）、`data/own_corpus/own_pd_zipf_v129.tsv`（同内容历史名）、`data/own_corpus/own_pd_sources_v129.tsv`（977 本来源 id/字节数/SHA-256） |
| 许可 | **CiJie-Original-Content-1.0**（作者保留版权，允许含商业用途使用并署名）；不包含任何第三方频率表 |

> 公版文本仅指**在美国版权已到期**的 Project Gutenberg 文本；本项目未再分发原文，只保留聚合计数与来源哈希清单。

## 3. 默认词库发生了什么变化

| 指标 | v1.29 旧默认（wordfreq 派生） | v1.30 新默认（自有词频） |
| --- | --- | --- |
| `zipf` 来源 | wordfreq 3.1.1（数据含 CC BY-SA 4.0 来源） | **CiJie-Original-Frequency-1.0**（自有） |
| 词数 | 15,753 | 15,753（词表不变） |
| 词频覆盖 | 15,753 / 15,753 | **14,743 / 15,753 = 93.59%**；1,010 个词回退 zipf=1.0 |
| 学段分布 | G1 400 / G2 292 / G3 1,864 / G4 1,864 / G5 2,773 / G6 3,431 / G7 5,129 | G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,370 / G6 3,370 / G7 5,829 |
| 外部 L2 AoA（n=1,743） | 0.4678 | **0.4382**（95% CI 0.3971–0.4765） |
| 高阶检查集（119 词） | 达标 99.2%、S5/S6 94.96% | 达标 **95.8%**（5 词落回 S4：florid/pariah/reprobate/stalwart/surfeit）、S5/S6 84.87% |
| 核心原创内容 | 8,313 条；G1–G5 100% | **8,315 条**（新增 fireside、overcoat 两条 G2 内容）；按新学段覆盖 G1 100%、G2 100%、G3 99.83%、G4 97.22%、G5 79.79%、G6 40.77%、G7 15.73%（总 52.78%） |

- 新旧 CJI 的 Spearman 相关 **0.9271**，平均绝对差 4.63 分，最大 32.8 分；约 **5,176 词**学段发生变化。
- 根仓库 `data/cijie_lexicon.tsv` 与随包 `src/cijie/data/cijie_lexicon.tsv` 内容一致（SHA-256 `ACB34A95E27E71BBB1CBC5FDBE62D164BF11B78E77A958EBD0D6D8BCFF83FD94`）。
- v1.29 的候选 `data/cijie_lexicon_pd.tsv` 与新默认完全相同，保留用于历史审计。

## 4. 工程上如何彻底摆脱 wordfreq

1. **构建入口**：`scripts/build_lexicon.py` 默认 `--zipf-map data/own_corpus/own_frequency_profile.tsv`；映射为空时直接报错，**已删除 wordfreq 回退分支**。
   ```powershell
   $env:PYTHONPATH='F:\词汇分级\src'; $env:PYTHONUTF8='1'
   python scripts\build_lexicon.py --src-dir data\lexicon_src --out data\cijie_lexicon.tsv --summary reports\lexicon_v1\summary.json --samples 300
   ```
2. **库内默认词频**：新增 `src/cijie/frequency.py`（自有词频访问层）。`benchmark` / `autolabel-eval` / `validate --nested` / `diagnostics` / `calibrate-reliability` / `probability_calibration_from_lexicon` 的**默认**词频来源全部改为随包词库自有 `zipf`，不再因为环境装了 wordfreq 就自动启用；只有显式 `use_wordfreq=True`（或 `diagnostics --use-wordfreq`）才走可选兼容路径。
3. **打包依赖**：`pyproject.toml` 移除 `freq = ["wordfreq==3.1.1"]`；`lexicon` 可选依赖只剩 `eng-to-ipa`、`misaki`（用于构建期 IPA，与词频无关）。
4. **来源台账**：`provenance.py` 的 `SOURCE_LEDGER` 用 `own_frequency_profile` 取代 `wordfreq_zipf`；`THIRD_PARTY_NOTICES` 不再列 wordfreq。
5. **审计表**：`scripts/audit_own_default_v130.py` → `reports/v1.18/own_default_v130.json`（决策 `adopted_as_default`、覆盖、分布、核心覆盖、与旧基线差异、局限全部落盘）。

## 5. 仍需诚实保留的边界

- **不是「零法律风险」的绝对承诺**：词频已完全自有，但**音标**仍主要来自 CMUdict（BSD 风格声明）与 Misaki（Apache-2.0）的转换结果，商用发行请保留 `THIRD_PARTY_NOTICES` 中的声明；外部效标数据（Wang & Chen 2020，CC BY 4.0）只在验证报告中以聚合统计出现，不随包再分发。
- **效标下降**：自有词频画像的外部 L2 AoA 为 0.4382，比旧 wordfreq 基线低 0.0296；公版语料偏 19 世纪书面英语，对现代生活词（website/podcast/pizza/soccer/smartphone 等 1,010 词）无覆盖，对这些词使用保守回退 zipf=1.0。
- **学段漂移**：5,176 词学段改变；核心原创内容在新学段下 G5 覆盖率 79.79%、G6 40.77%、G7 15.73%，不再是 v1.29 时的 G1–G5 全 100%。
- **高阶罕见词偏差**：公版文学语料使 florid/pariah/reprobate/stalwart/surfeit 等 5 个罕见书面词频率偏高，高阶检查集达标率 95.8%。
- **义项/短语仍稀疏**：56 词、112 条义项、180 条短语（词覆盖 0.36%）。
- **验证仍是 AI 模拟**：没有真人教师/学生数据；未做律师复核、软著或商标登记。
- **Git 历史**：v1.29.0 及更早的提交历史中仍包含 wordfreq 派生数值的旧版词库文件（当前 HEAD 已全部替换）。如需对历史也做「彻底清除」，需要重写 Git 历史并强推；对外发布与商用请以 **v1.30.0 及之后的 tag / Release 资产**为准。

## 6. 复现与校验

```powershell
$env:PYTHONPATH='F:\词汇分级\src'; $env:PYTHONUTF8='1'
python -m unittest discover -s tests -q          # 全量测试
python scripts\audit_own_default_v130.py         # 重新生成本报告 JSON
python -m cijie check-graded-lexicon data\cijie_lexicon.tsv --json
python -m cijie license-audit data\cijie_lexicon.tsv --json
```

相关文件：`reports/v1.18/own_default_v130.json`、`reports/v1.18/own_pd_profile_v129.json`（v1.29 对照基线）、`reports/v1.18/own_pd_frequency_v129.json`、`reports/v1.18/RELEASE_REPORT_v1.30.0.md`、`docs/WORDFREQ_EXIT_PLAN_v1.27.md`、`docs/IP_AND_LICENSING_v1.22.md`。

---

> **状态（v1.31.0）**：默认词频仍为 CiJie-Original-Frequency-1.0；v1.31 已补逐词 zipf_source、NOTICE、公版语料复现脚本，并清理 Git 历史旧 blob。最新说明见 docs/COMPLIANCE_AND_CONTENT_v1.31.md。
