# 词阶 CiJie 来源台账与商业合规说明（v1.67）

> 结论先行：**算法、选词、标注、学段配额、原创释义/例句/短文/对话/听力脚本、义项/短语、用法提示、话题规则与学段学习包归作者所有，采用可商用的 CiJie Original Content License 1.0；代码为 MIT。商业小程序可以使用。** 本文件不构成法律意见：CMUdict、Misaki、Wang & Chen (2020) 等第三方成分仍受各自许可约束，未人工复核的自动标注仍是“预标注”，律师复核、软著与商标尚未办理。

## 1. 来源矩阵（v1.67 当前状态）

| 内容 | 位置/字段 | 来源 | 许可/状态 | 商业使用提示 |
|---|---|---|---|---|
| 六维算法、GAI、G2P 规则、评分与诊断代码 | `src/cijie/**`、`docs/**` | 本项目原创 | 代码 MIT；文档/内容是 `CiJie-Original-Content-1.0` | 可商用；保留版权与署名 |
| 选词与词库编排 | `data/lexicon_src/**`、`data/cijie_lexicon.tsv` | 本项目原创候选与整理 | `CiJie-Original-Content-1.0` | 可商用；不复制教材/词典/考纲词表 |
| 锚点/留出集 | `data/anchor_lexicon.tsv`、`data/holdout_lexicon.tsv` | 本项目原创 | `CiJie-Original-Content-1.0` | 可商用 |
| 学段配额 G1–G7 与 11 档学段预设 | `grade_alignment.py` | 本项目原创可配置预设 | `CiJie-Original-Content-1.0` | 是“建议配额/累计预设”，不是官方课标 |
| 原创核心内容 | `core_content*.py`、`data/cijie_core_content.tsv` | 本项目独立撰写（AI 辅助 + 规则审计） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 15,753 条；G1–G7 全部 100%，v1.67 保持冻结 |
| 原创义项/短语 | `senses_*.py`、`phrases_*.py`、`senses_phrases_v166.py`、`senses_phrases_v167.py`、`data/cijie_senses_phrases.tsv` | 本项目独立撰写 | `CiJie-Original-Content-1.0` | 1,452 义项 + 1,843 短语 = 3,295 条；v1.67 新增 40 义项 + 40 短语（净增 39 短语），全部含唯一中文译文 |
| 原创用法易错提示 | `data/cijie_usage_notes.tsv`、`sources/v1.64–v1.67/usage_new_*.txt`、`scripts/export_usage_v167.py` | 本项目独立撰写（AI 辅助 + 规则审计；v1.65 新增 260、v1.66 新增 200、v1.67 新增 200） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 2,535 条 / 2,303 词；高频前 2,000/3,000/5,000 词覆盖 92.00%/72.77%/45.62% |
| 原创例句中文译文 | `src/cijie/data/cijie_example_zh.tsv`、用法/义项/短文的 `example_zh` / `zh` 字段 | 本项目 AI 原创撰写（未接外部机翻接口；规则审计 + 定点修订） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 核心 15,753 + 用法 2,535 + 义项短语 3,295 + 短文 77 全部覆盖；v1.67 新增部分自动检查 errors=0 |
| 学段学习包 | `dist_data/cijie-1.67.0/stage_packs/` | 由上述原创数据按预设派生 | `CiJie-Original-Content-1.0` | 11 档 / 31,100 行；非官方课标词表 |
| 原创分级短文/对话/听力脚本、词卡/练习纸模板 | `passages.py`、`passages_v164.py`、`passages_v166.py`、`passages_v167.py`、`materials.py` | 本项目独立创作 | `CiJie-Original-Content-1.0` | 77 篇（G1–G7 每学段 11 篇，全部含中文译文与理解题）；不对应任何教材单元/课文 |
| 话题索引与规则 | `curriculum_topics.py`、`curriculum_topics_v164/v165/v167.py`、`themes.py`、`data/cijie_word_topics.tsv` | 本项目原创规则与人工整理 | `CiJie-Original-Content-1.0` | 9,166 行 / 8,744 词（55.51%）；规则为启发式，v1.67 第三轮高精度补标 331 词；119 条 AI 模拟金标准仅为回归样本 |
| 词频画像 | `zipf`、`data/own_corpus/**`、`data/cijie_lexicon.tsv` | `CiJie-Original-Frequency-1.4`：Project Gutenberg 版权到期文本（977 本，文本未分发）+ 65 篇项目原创语料 | `CiJie-Original-Content-1.0`（聚合统计值）；不引入第三方频率表 | 无 wordfreq；公版文本存在时代偏差 |
| CMUdict IPA | `ipa_source=cmudict_ipa`（14,609 词）+ `cmudict_spelling_variant`（37 词） | CMU Pronouncing Dictionary（构建时经 `eng-to-ipa` / 拼写变体规则） | CMUdict 通知条款；仓库不分发原始词典 | 保留 Carnegie Mellon University 致谢并复核当期条款 |
| Misaki IPA 参考 | `ipa_source=misaki_lexicon_ipa`（1,055 词） | Misaki 英语 gold/silver 发音词典（Apache-2.0，仅构建时读取） | Apache-2.0；仓库不分发原始词典，仅保存音素串 | 保留上游 NOTICE；按 Apache-2.0 条款复核 |
| 人工校订 IPA | `ipa_source=cijie_manual_ipa`（52 词，`manual_ipa.py`） | 本项目人工校订标准美式 IPA | `CiJie-Original-Content-1.0` | 可商用；建议产品上线前继续抽审 |
| 外部效标常模 | `reports/v1.17/external_aoa_validation.json` | Wang & Chen (2020), Frontiers in Psychology 11:554785, DOI 10.3389/fpsyg.2020.554785 | CC BY 4.0；仓库不分发原始补充数据，只保留聚合统计与署名 | 可商用；保留完整引用与许可证声明 |
| 效度模拟数据 | `reports/v1.18/validity_study_v167.*`、`reports/v1.18/semantic_audit_v167.json` | 项目内 AI 模拟学生作答 / AI 模拟评分员；**非真人** | `CiJie-Original-Content-1.0`；`synthetic=true / human_data=false / human_review=false` | 仅用于验证管线与回归，不得宣传为真人试测或真人双评 |
| 用户输入词表 | `batch/grade-map/make-materials` 输入 | 用户提供 | 由用户自行确保权利 | 算法只计算，不改变输入权属 |

## 2. 音标（IPA）许可边界

- 当前主词库 15,753 词 IPA 覆盖 100%：`cmudict_ipa` 14,609 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 52 / `cmudict_spelling_variant` 37。
- 早期版本使用过的 eSpeak NG 音标已从数据层完全移除（当前 `espeak_ng_ipa` 为 0）。
- `data/cijie_lexicon_clean.tsv` 为不含任何第三方 IPA 字符串的 clean-room 对照词库（`ipa` 为空，P 维改用本项目拼写估计），按设计仅作敏感性对照，不能替代带 IPA 的学习词库。
- 按项目当前决策，**暂不追求 IPA 完全自有版权**；项目不宣称 IPA 从零原创，也不宣称绝对零法律风险。

## 3. 为什么“可商用”不等于“可以不再复核”

- **许可层面**：原创内容采用可商用许可，作者自用不受限制；第三方成分各自保留许可。
- **事实层面**：核心 15,753 词中仍存在自动辅助标注（`auto_assisted_unreviewed` 15,441 / `curated_overrides_unreviewed` 312）；`pos` 为规则生成、未经真人复核（`human_review=false`）；IPA 为词典参考 + 人工校订 + 规则生成。
- **内容层面**：内容深度已从 v1.66 的用法 2,335 / 义项短语 3,216 / 短文 63 提升到 2,535 / 3,295 / 77，但摊薄到 15,753 词仍不算词典级覆盖；新增内容多为 AI 辅助撰写并经规则审计，`human_review=false`。
- **效度层面**：v1.67 新增的 2PL、α、分半、DIF 与 80 条语义双评全部基于 AI 模拟数据，只能证明“工具链能跑通、能恢复模拟真值”，不能证明真实学生/教师中的心理测量属性。
- **发布层面**：面向用户时保留 `review_status`、`ipa_source` 与“自动辅助/参考分级”说明；儿童内容优先抽审；高 stakes 分班前对低置信 GAI 词复核。

## 4. 第三方署名文本（可直接放入 About / 版权页）

```text
Pronunciation data includes conversions from the CMU Pronouncing Dictionary
(Carnegie Mellon University), build-time reference to the Misaki English
pronunciation lexicon (Apache-2.0), and original CiJie manual/rule
transcriptions. Frequency values are computed by CiJie's own profile from
public-domain Project Gutenberg texts (977 books, not redistributed) and 65
original CiJie corpus texts; no third-party frequency table is used. External
L2 age-of-acquisition norms are from Wang & Chen (2020), Frontiers in
Psychology, 11, 554785 (CC BY 4.0); only aggregate statistics are reported.
Third-party components remain under their own licenses; no third-party source
code or raw dictionary is bundled.
```

中文版：

```text
本产品的音标部分包含由 CMU Pronouncing Dictionary（卡内基梅隆大学）转写的结果，
构建时参考了 Misaki 英语发音词典（Apache-2.0），并使用词阶 CiJie 人工校订与规则转写。
词频由词阶 CiJie 自建画像计算（Project Gutenberg 版权到期文本 977 本，文本未随库分发；
以及 65 篇本项目原创语料），未使用第三方频率表。外部二语习得年龄常模来自
Wang & Chen (2020), Frontiers in Psychology, 11, 554785（CC BY 4.0），仅报告聚合统计。
第三方组件仍受其各自许可约束，本产品不分发其源代码或原始词典/原始数据。
```

## 5. 商业发布前检查清单

- [ ] 保留版权声明与署名「词阶 CiJie · goodfineday」；
- [ ] 在应用“关于/许可”页放置第 4 节第三方声明与 Wang & Chen (2020) 引用；
- [ ] 确认未把教材单元标题、目录、课文、例句、角色名或词典释义放进产品；
- [ ] 核心词表完成人工抽审，或明确标注“自动辅助/参考分级”；
- [ ] 上线前让律师核对 CMUdict、Misaki、CC BY 4.0 当期许可原文与 `NOTICE`；
- [ ] 如使用用户自有词表，保留其来源与授权记录；
- [ ] 另行办理软著、商标检索与律师意见（当前均未完成）。

## 6. 工程审计命令

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python -m cijie license-audit data/cijie_lexicon.tsv
python -m cijie license-audit data/cijie_lexicon.tsv --json
python scripts/doc_consistency_v167.py
```

输出会列出 `ipa_source`、`review_status`、`grade_counts`、警告和第三方声明。它是工程自查，不构成法律意见。

## 7. v1.67 新增声明

- **内容新增均为 AI 辅助原创**：用法 200 条（并修正 `pen` 例句与既有例句重复）、义项 40 条与短语 40 条（合并去重净增 39 条）、分级短文 14 篇、话题索引第三轮补标 331 词；未接外部机翻接口，未引入新第三方数据源；全部 `synthetic=true / human_review=false`。
- **审校留痕**：`reports/v1.18/content_review_ledger_v167.tsv` 21,660 条（核心 15,753 + 用法 2,535 + 义项短语 3,295 + 短文 77），是确定性规则 + AI 模拟教师逐条判定，不是真人审校。
- **语义双评**：`reports/v1.18/semantic_audit_v167.json` 80 条增量样本，两位 AI 模拟评分员独立评分；不是真人双盲，不能用于宣称真人信度。
- **效度管线自检**：`reports/v1.18/validity_study_v167.json` 的 Rasch/2PL/α/分半/MH-DIF 全部来自 `synthetic_demo` 模拟学生作答（300 人 × 100 词 = 30,000 条），`human_data=false`、`real_evidence=false`；不是真人试测或真实 DIF 证据。
- **登记与存证**：`docs/legal/REGISTRATION_MATERIALS_v1.67.md` 等仅准备草稿与清单；软著、作品登记、商标、时间戳/公证、律师意见均未提交或生效；不宣称绝对零法律风险。
- **历史声明存档**：v1.16–v1.66 的阶段性来源、许可与边界声明继续有效，详见 `docs/PROVENANCE_v1.66.md` 及更早版本文档；若与本文件冲突，以本文件及最新 `reports/v1.18/*.json` 为准。