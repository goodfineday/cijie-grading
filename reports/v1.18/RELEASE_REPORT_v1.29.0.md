# 词阶 CiJie v1.29.0 发布报告

**发布日期**：2026-12-23  
**版本**：v1.29.0（算法继续冻结 **CGF-1.4**，框架 **CiJie-2.2**）  
**一句话**：用版权到期的公版英文文本（Project Gutenberg，977 本）+ 原创语料自行统计词频，走通“零第三方许可风险”的词频路线；因外部效标低于默认（0.4382 vs 0.4678）按门槛暂不切换默认，候选入库并补齐分布审计、内容缺口盘点与资料生成端到端样例。

## 1. 本轮做了什么（对应上一轮差距清单）

| 差距项 | 本轮交付 | 状态 |
|---|---|---|
| P0 默认词库含 wordfreq 派生值 | 产出零第三方许可风险的公版词频 profile：`data/own_corpus/own_pd_zipf_v129.tsv`（218,891 词形）+ `data/cijie_lexicon_pd.tsv`（干净候选词库）；重建脚本不再导入/调用 wordfreq，未覆盖词回退 1.0 | ✅ 干净 profile 已跑通；默认**未切换**（效标 −0.0296，诚实保留） |
| P0 自建语料规模不足（原 68,920 词次 / 53.27%） | 公版文本 **977 本**（通用 561 + 儿童/校园 416），原始 3,260 万词次；儿童题材 ×12 加权后 **2.58 亿加权词次**；覆盖词库 **93.59%**（14,743/15,753） | ✅ 达到“最低可用”，未达自设 95% 优选门槛 |
| P0 IPA 第三方来源 | 本轮未改（仍为 CMUdict/Misaki 转换结果 + 自研规则），声明与台账保留 | ⏳ 如实保留 |
| P0 法务动作（软著/商标/律师复核） | 未提交，超出 AI 可代办范围；建议律师复核 NOTICE 与来源台账 | ⏳ 如实保留 |
| P1 核心原创内容 G6/G7 稀疏 | 未新增条目（保留 8,313 条）；审计确认 G1–G5 100%、G6 16.32%、G7 10.92% | ⏳ 如实保留 |
| P1 词库分布与口径 | 新增 `scripts/audit_lexicon_distribution_v129.py` → `reports/v1.18/lexicon_distribution_audit_v129.json`（G1–G7 分布、CJI 分位、词性、词族、儿童池） | ✅ |
| P1 义项/短语偏薄 | 审计量化：`cijie_senses_phrases.tsv` 共 292 条（112 义项 / 56 词，180 短语），义项词覆盖仅 0.36%；多词性词 100 个，多数缺义项——缺口明确，列为下轮扩充项 | ⚠️ 已量化，未扩充 |
| P2 验证全是 AI 模拟 | 本轮未新增真人数据；外部效标仍只有 L2 AoA 一个 | ⏳ 如实保留 |
| P2 生成层端到端样例 | 生成 G2、G6 两个 10 词样例包（`reports/v1.18/materials_sample_v129_g2/`、`..._g6/`），CLI 质检通过（word_list / word_cards / worksheet / answer_key） | ✅ |

## 2. 新发现（数据说话）

- **干净路线大幅前进但仍差一口气**：v1.27 自有语料 68,920 词次 / 覆盖 69.95% / 外部 AoA 0.3532 → v1.29 公版 3,260 万词次 + 儿童题材加权 / 覆盖 93.59% / **外部 AoA 0.4382**。
- **儿童题材加权有效**：同一语料下 AoA 随儿童题材权重上升（W=1→0.4169，W=12→0.4372），证明“学龄语言”需要单独的题材权重，而非直接全量堆书。
- **剩余差距是结构性而非规模性**：公版语料缺现代生活词（website / podcast / pizza / mom / soccer / smartphone 等），继续堆 19 世纪文本无法补齐；需要现代公有领域/原创语料。
- **学段会漂移**：换词频后 5,176 词学段变化（G5 2773→2370、G7 5129→5829），核心内容重标后 G5 覆盖 79.79%、G6 40.77%、G7 15.73% —— 这是不切换默认的直接工程原因。

## 3. 决策与后续

- **默认词库保持不变**：`data/cijie_lexicon.tsv` 与打包内置 `src/cijie/data/cijie_lexicon.tsv` 不动；现有学段、CJI、内容覆盖声明不变。
- **干净备选 profile 入库**：`data/cijie_lexicon_pd.tsv`（覆盖 93.59%、CJI 与默认 Spearman 0.9271）；需要零第三方许可风险的商用发行可显式采用（命令见 `docs/OWN_PD_FREQUENCY_v1.29.md`）。
- **建议下一步**：① 扩充独立原创现代分级短文（非目标词例句，避免循环）以补现代词；② 扩充义项/短语原创内容（当前仅 56 词有义项）；③ G6/G7 核心内容按主题包继续补；④ 律师复核默认词库 wordfreq 来源与 NOTICE。

## 4. 诚实保留的局限

1. 默认词库仍含 wordfreq 派生 `zipf` 值——本轮新增了干净备选，但**没有切换默认**，原许可复核问题仍存在。
2. 外部 L2 AoA 0.4382 低于默认 0.4678（Δ −0.0296，95% CI 0.3971–0.4765），不能宣称等效。
3. 自有词频覆盖 93.59%，未达 95% 优选门槛；未覆盖 1,010 词为 G6/G7 专业词，使用 fallback=1.0 保守值。
4. 自建语料主体为 19 世纪公版文本，存在时代偏差；儿童题材权重（×12）为依据效标选定的调参，不是自然语料频率。
5. 全部验证仍为 AI 模拟与单一外部效标（L2 AoA）；无真人样本、无第二外部效标、无律师意见、未申请软著/商标。

## 5. 交付物清单

- 新脚本：`scripts/build_pd_corpus_frequency_v129.py`、`scripts/evaluate_pd_profile_v129.py`、`scripts/audit_lexicon_distribution_v129.py`
- 修改脚本：`scripts/build_lexicon.py`（`--zipf-fallback` / `--zipf-source-label`，提供 `--zipf-map` 时不导入 wordfreq）
- 数据：`data/own_corpus/own_pd_zipf_v129.tsv`、`data/own_corpus/own_pd_sources_v129.tsv`、`data/cijie_lexicon_pd.tsv`
- 报告：`reports/v1.18/own_pd_frequency_v129.json`、`own_pd_profile_v129.json`、`lexicon_pd_summary.json`、`lexicon_distribution_audit_v129.json`
- 文档：`docs/OWN_PD_FREQUENCY_v1.29.md`
- 样例：`reports/v1.18/materials_sample_v129_g2/`、`reports/v1.18/materials_sample_v129_g6/`
- 测试：新增 `tests/test_v32.py`；全量 **222 项测试通过**
