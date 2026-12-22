# 词阶 CiJie 来源台账与商业合规说明（v1.17）

> 结论先行：**算法、选词、标注、学段配额、原创释义/例句/短文/对话/听力脚本归作者所有，采用可商用的 CiJie Original Content License 1.0；代码为 MIT。商业小程序可以使用。** 但这不构成法律意见：第三方词典/词频/外部常模仍受各自许可约束，未人工复核的自动标注也仍是“预标注”。

## 1. 来源矩阵

| 内容 | 位置/字段 | 来源 | 许可/状态 | 商业使用提示 |
|---|---|---|---|---|
| 六维算法、GAI、CGM、G2P 规则 | `src/cijie/**`、`docs/**` | 本项目原创 | 代码 MIT；文档/内容是 `CiJie-Original-Content-1.0` | 可商用；保留版权与署名 |
| 选词与词库编排 | `data/lexicon_src/**`、`data/cijie_lexicon.tsv` | 本项目原创候选与整理 | `CiJie-Original-Content-1.0` | 可商用；不复制教材/词典/考纲词表 |
| 锚点/留出集 | `data/anchor_lexicon.tsv`、`data/holdout_lexicon.tsv` | 本项目原创 | `CiJie-Original-Content-1.0` | 可商用 |
| 学段配额 G1–G7 | `grade_alignment.py` | 本项目原创默认配额 | `CiJie-Original-Content-1.0` | 是“建议配额”，不是官方大纲 |
| 原创核心内容 | `core_content.py`、`core_content_g1.py`、`core_content_g1_plus.py`、`senses_phrases.py`、`data/cijie_core_content.tsv` | 本项目独立撰写 | `CiJie-Original-Content-1.0` | 678 条原创中文释义+例句；G1 400/400 全覆盖 |
| 原创分级短文/对话/听力脚本 | `passages.py`、`reports/v1.17/passages/**` | 本项目独立创作 | `CiJie-Original-Content-1.0` | 18 篇 G1–G6 文本；不对应任何教材单元/课文 |
| 补词与显式词性核定 | `pos_core_g1.py`、`pos_supplement.py`、`data/lexicon_src/part37.txt`、`part38.txt` | 本项目独立整理；其中星期/月份/国籍/国家/城市/节日等为公有领域词汇与事实性名称 | `CiJie-Original-Content-1.0` | 可商用；不复制教材/词典/考纲编排 |
| CMUdict IPA | `ipa_source=cmudict_ipa` / `cmudict_spelling_variant` | CMU Pronouncing Dictionary（构建时经 `eng-to-ipa`） | CMUdict 通知条款；仓库不分发原始词典 | 保留 Carnegie Mellon University 致谢并复核当期条款 |
| Misaki IPA 参考 | `ipa_source=misaki_lexicon_ipa`（1,055 词） | Misaki 英语 gold/silver 发音词典（Apache-2.0，仅构建时读取） | Apache-2.0；仓库不分发原始词典，仅保存音素串 | 保留上游 NOTICE；按 Apache-2.0 条款复核 |
| 自研规则 IPA | `ipa_source=cijie_morph_ipa` / `cijie_rule_ipa` | 本项目拼写变体、词缀组合、复合词与手写标准 IPA 规则 | `CiJie-Original-Content-1.0` | 可商用；仍建议对低资源词人工抽审 |
| wordfreq zipf | `zipf` 字段 | `wordfreq==3.1.1`（仅构建时读取数值） | Apache-2.0 上游条款；仓库不分发包与语料 | 保留通知并按上游条款复核 |
| 外部效标常模 | `reports/v1.17/external_aoa_validation.json` | Wang & Chen (2020), Frontiers in Psychology 11:554785, DOI 10.3389/fpsyg.2020.554785 | CC BY 4.0；仓库不分发原始补充数据，只保留聚合统计与署名 | 可商用；保留完整引用与许可证声明 |
| 用户输入词表 | `batch/grade-map/make-materials` 输入 | 用户提供 | 由用户自行确保权利 | 算法只计算，不改变输入权属 |

## 2. eSpeak 许可边界已从数据层移除

v1.16 不再使用 `piper-tts`/eSpeak NG。原 1,104 个 `espeak_ng_ipa` 词已按以下顺序重建：

1. Misaki gold/silver 词典命中 1,055 词（`misaki_lexicon_ipa`）；
2. 英式拼写变体、派生前缀/后缀、复合词由本项目 `cijie.g2p` 规则组合 43 词（`cijie_morph_ipa`）；
3. 少量极端拼写/词典异常读法用手写标准 IPA 例外表 9 词（`cijie_rule_ipa`，含 `cod`、`tv`）。

当前 `ipa_source` 中 eSpeak 为 0；IPA 覆盖仍为 100%。这些音标仍是**机器/规则预标注**，未逐词由母语者人工听审，不能宣称达到纸质词典精校等级。

## 3. 为什么“可商用”不等于“可以不再复核”

- **许可层面**：原创内容采用可商用许可，作者自用不受限制；第三方成分各自保留许可。
- **事实层面**：15,745 词仍为 `auto_assisted_unreviewed`，312 个高阶词为 `curated_overrides_unreviewed`；音标为词典参考或规则生成。许可是“授权”，不是“内容准确率保证”。
- **发布层面**：面向用户时保留 `review_status`、`ipa_source` 与“自动辅助/参考分级”说明；按 `review_queue.tsv` 与 G1–G4 定向队列做人工抽审，儿童内容优先。

## 4. 第三方署名文本（可直接放入 About / 版权页）

```text
Pronunciation data includes conversions from the CMU Pronouncing Dictionary
(Carnegie Mellon University), build-time reference to the Misaki English
pronunciation lexicon (Apache-2.0), and original CiJie morphological/rule
transcriptions. Frequency features were computed at build time with
wordfreq 3.1.1. External L2 age-of-acquisition norms are from Wang & Chen
(2020), Frontiers in Psychology, 11, 554785 (CC BY 4.0). Third-party components
remain under their own licenses; no third-party source code or raw dictionary
is bundled.
```

中文版：

```text
本产品的音标部分包含由 CMU Pronouncing Dictionary（卡内基梅隆大学）转写的结果，
构建时参考了 Misaki 英语发音词典（Apache-2.0），并使用词阶 CiJie 自研形态/规则转写。
词频特征在构建时使用 wordfreq 3.1.1 计算。外部二语习得年龄常模来自
Wang & Chen (2020), Frontiers in Psychology, 11, 554785（CC BY 4.0）。
第三方组件仍受其各自许可约束，本产品不分发其源代码或原始词典/原始数据。
```

## 5. 商业发布前检查清单

- [ ] 保留版权声明与署名「词阶 CiJie · goodfineday」；
- [ ] 在应用“关于/许可”页放置第 4 节第三方声明与 Wang & Chen (2020) 引用；
- [ ] 确认未把教材单元标题、目录、课文、例句、角色名或词典释义放进产品；
- [ ] 核心词表完成人工抽审，或明确标注“自动辅助/参考分级”；
- [ ] 上线前让律师核对 CMUdict、Misaki、wordfreq、CC BY 4.0 当期许可原文；
- [ ] 如使用用户自有词表，保留其来源与授权记录。

## 6. 工程审计命令

```powershell
$env:PYTHONPATH = "src"
python -m cijie license-audit data/cijie_lexicon.tsv
python -m cijie license-audit data/cijie_lexicon.tsv --json
```

输出会列出 `ipa_source`、`review_status`、`grade_counts`、警告和第三方声明。它是工程自查，不构成法律意见。

## 7. v1.16 新增声明

- **真实人类外部效标**：仅使用 Wang & Chen (2020) 的聚合统计，验证 CJI/GAI 与二语 AoA 的方向一致性；不是中国课程标准效度，也不是真人试测。原始 `Table_1.xlsx` 仅本地留档，不随仓库分发。
- **AI 模拟预验证**：`reports/v1.15/ai_*.csv` 等仍为合成数据（`synthetic_ai_validation`、`external_validity=false`），不得宣传为真实教师/学生验证。
- **G1–G4 定向复核队列**：`reports/v1.17/review_queue_g1_g4.tsv` 为人工抽审入口，不代表已完成人工复核。
## 8. v1.17 新增声明

- **补词来源**：`data/lexicon_src/part37.txt` 的 339 个基础/现代常用词与 `part38.txt` 的 94 个星期、月份、国籍/语言、国家/城市、节日、称谓、感叹词，由本项目按通用英语学习需求独立整理；其中日期、国籍、国家/城市与节日名称属于公有领域词汇或事实性名称，不来自任何教材词表或词典编排。
- **原创内容扩充**：`core_content_g1_plus.py` 新增的 18 个 G1 释义/例句条目由本项目独立撰写，未复制任何词典释义或教材例句；原创核心内容合计 678 条（G1 400/400 全覆盖）。
- **人工核定层**：`pos_core_g1.py`（G1 全量词性复核）与 `pos_supplement.py`（补词/低置信词显式词性）是本项目独立整理的语言事实层，不来自任何商业词表。
- **音标人工例外**：`cod`（/kɑd/）与 `tv`（/ˌtiˈvi/）是构建期对 CMU 异常读法的手工校正，属于通用发音事实；其余 IPA 来源与许可不变。
- **许可链事实**：本仓库未使用 GPL/AGPL/NC/SA 等 copyleft 或非商业限制的代码/数据；第三方原始词典与 `Table_1.xlsx` 均不再分发；第三方署名保留。该事实不构成“绝对零法律风险”的法律保证，正式商发前仍需按本文件清单做许可复核。
