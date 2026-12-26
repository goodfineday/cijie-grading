# 词阶 CiJie 来源台账与商业合规说明（v1.66）

> 结论先行：**算法、选词、标注、学段配额、原创释义/例句/短文/对话/听力脚本、义项/短语、用法提示与学段学习包归作者所有，采用可商用的 CiJie Original Content License 1.0；代码为 MIT。商业小程序可以使用。** 但本文件不构成法律意见：CMUdict、Misaki、Wang & Chen (2020) 等第三方成分仍受各自许可约束，未人工复核的自动标注仍是“预标注”，律师复核、软著与商标尚未办理。

## 1. 来源矩阵（v1.66 当前状态）

| 内容 | 位置/字段 | 来源 | 许可/状态 | 商业使用提示 |
|---|---|---|---|---|
| 六维算法、GAI、G2P 规则、评分与诊断代码 | `src/cijie/**`、`docs/**` | 本项目原创 | 代码 MIT；文档/内容是 `CiJie-Original-Content-1.0` | 可商用；保留版权与署名 |
| 选词与词库编排 | `data/lexicon_src/**`、`data/cijie_lexicon.tsv` | 本项目原创候选与整理 | `CiJie-Original-Content-1.0` | 可商用；不复制教材/词典/考纲词表 |
| 锚点/留出集 | `data/anchor_lexicon.tsv`、`data/holdout_lexicon.tsv` | 本项目原创 | `CiJie-Original-Content-1.0` | 可商用 |
| 学段配额 G1–G7 与 11 档学段预设 | `grade_alignment.py` | 本项目原创可配置预设 | `CiJie-Original-Content-1.0` | 是“建议配额/累计预设”，不是官方课标 |
| 原创核心内容 | `core_content*.py`、`data/cijie_core_content.tsv` | 本项目独立撰写（AI 辅助 + 规则审计） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 15,753 条；G1–G7 全部 100%（v1.60 新增 1,846 条 G7，批次 1.60） |
| 原创义项/短语 | `senses_*.py`、`phrases_*.py`、`senses_phrases_v166.py`、`senses_phrases.py`、`data/cijie_senses_phrases.tsv` | 本项目独立撰写 | `CiJie-Original-Content-1.0` | 1,412 义项 + 1,804 短语 = 3,216 条（全部含唯一中文译文；v1.66 新增 41 义项 + 净增 29 短语） |
| 原创用法易错提示 | `usage_notes*.py`、`data/cijie_usage_notes.tsv`、`sources/v1.65/usage_new_01..04.txt` | 本项目独立撰写（AI 辅助 + 规则审计；v1.62 全量规范化与源头修正；v1.65 新增 260 条、v1.66 新增 200 条 G6/G7 学术与高阶用法） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 2,335 条 / 2,103 词；高频前 2,000/3,000/5,000 词覆盖 82.0%/66.1%/41.62%；受控词性、词头校验、学段带 ≥ 词头 |
| 原创例句中文译文 | `src/cijie/data/cijie_example_zh.tsv`、`usage_notes[].example_zh`、`senses_phrases[].example_zh` | 本项目 AI 原创撰写（未接外部机翻接口；规则审计 + 定点修订） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 核心 15,753 + 用法 2,135 + 义项短语 3,146；`quality_audit_v165.json` 0 失败 |
| 学段学习包 | `dist_data/cijie-1.66.0/stage_packs/` | 由上述原创数据按预设派生 | `CiJie-Original-Content-1.0` | 11 档 / 31,100 行；非官方课标词表 |
| 原创分级短文/对话/听力脚本、词卡/练习纸模板 | `passages.py`、`passages_v164.py`、`passages_v166.py`、`materials.py`、`reports/v1.17/passages/**` | 本项目独立创作 | `CiJie-Original-Content-1.0` | 63 篇（G1–G7 每学段 9 篇，全部含中文译文与理解题）；不对应任何教材单元/课文 |
| 话题索引与规则 | `curriculum_topics.py`、`curriculum_topics_v164.py`、`curriculum_topics_v165.py`、`themes.py`、`data/cijie_word_topics.tsv` | 本项目原创规则与人工整理 | `CiJie-Original-Content-1.0` | 8,830 行 / 8,413 词（53.41%）；规则为启发式，v1.65 精度覆盖；98 条 AI 模拟金标准仅为样本审计 |
| 词频画像 | `zipf`、`data/own_corpus/**`、`data/cijie_lexicon.tsv` | `CiJie-Original-Frequency-1.4`：Project Gutenberg 版权到期文本（977 本，文本未分发）+ 65 篇项目原创语料 | `CiJie-Original-Content-1.0`（聚合统计值）；不引入第三方频率表 | 无 wordfreq；公版文本存在时代偏差 |
| CMUdict IPA | `ipa_source=cmudict_ipa`（14,609 词）+ `cmudict_spelling_variant`（37 词） | CMU Pronouncing Dictionary（构建时经 `eng-to-ipa` / 拼写变体规则） | CMUdict 通知条款；仓库不分发原始词典 | 保留 Carnegie Mellon University 致谢并复核当期条款 |
| Misaki IPA 参考 | `ipa_source=misaki_lexicon_ipa`（1,055 词） | Misaki 英语 gold/silver 发音词典（Apache-2.0，仅构建时读取） | Apache-2.0；仓库不分发原始词典，仅保存音素串 | 保留上游 NOTICE；按 Apache-2.0 条款复核 |
| 人工校订 IPA | `ipa_source=cijie_manual_ipa`（52 词，`manual_ipa.py`） | 本项目人工校订标准美式 IPA | `CiJie-Original-Content-1.0` | 可商用；建议产品上线前继续抽审 |
| 外部效标常模 | `reports/v1.17/external_aoa_validation.json` | Wang & Chen (2020), Frontiers in Psychology 11:554785, DOI 10.3389/fpsyg.2020.554785 | CC BY 4.0；仓库不分发原始补充数据，只保留聚合统计与署名 | 可商用；保留完整引用与许可证声明 |
| 用户输入词表 | `batch/grade-map/make-materials` 输入 | 用户提供 | 由用户自行确保权利 | 算法只计算，不改变输入权属 |

## 2. 音标（IPA）许可边界

- 当前主词库 15,753 词 IPA 覆盖 100%：`cmudict_ipa` 14,609 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 52 / `cmudict_spelling_variant` 37。
- 早期版本使用过的 eSpeak NG 音标已从数据层完全移除（当前 `espeak_ng_ipa` 为 0）。
- `data/cijie_lexicon_clean.tsv` 为不含任何第三方 IPA 字符串的 clean-room 对照词库（`ipa` 为空，P 维改用本项目拼写估计），按设计仅作敏感性对照，不能替代带 IPA 的学习词库。
- 按项目当前决策，**暂不追求 IPA 完全自有版权**；项目不宣称 IPA 从零原创，也不宣称绝对零法律风险。

## 3. 为什么“可商用”不等于“可以不再复核”

- **许可层面**：原创内容采用可商用许可，作者自用不受限制；第三方成分各自保留许可。
- **事实层面**：当前 15,753 词中 `auto_assisted_unreviewed` 15,441 词、`curated_overrides_unreviewed` 312 词；`pos` 覆盖 100%，但全部为规则自动生成、未经真人复核（`human_review=false`）；IPA 为词典参考 + 人工校订 + 规则生成。
- **内容层面**：核心 15,753 条（G1–G7 全覆盖，含 15,753 条原创中文译文）；义项/短语 3,146 条、用法 2,135 条 / 1,903 词（含译文）、分级短文 49 篇（含译文），全库摊薄深度仍低；新增内容多为 AI 辅助撰写并经规则审计，`human_review=false`。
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
$env:PYTHONPATH = "src"
python -m cijie license-audit data/cijie_lexicon.tsv
python -m cijie license-audit data/cijie_lexicon.tsv --json
python scripts/verify_provenance_v133.py
python scripts/doc_consistency_v161.py
```

输出会列出 `ipa_source`、`review_status`、`grade_counts`、警告和第三方声明。它是工程自查，不构成法律意见。

## 7. 历史声明存档（v1.16–v1.27，已被后续版本取代，仅供审计追溯）

- **真实人类外部效标**：仅使用 Wang & Chen (2020) 的聚合统计，验证 CJI/GAI 与二语 AoA 的方向一致性；不是中国课程标准效度，也不是真人试测。原始 `Table_1.xlsx` 仅本地留档，不随仓库分发。
- **AI 模拟预验证**：`reports/v1.15/ai_*.csv` 等仍为合成数据（`synthetic_ai_validation`、`external_validity=false`），不得宣传为真实教师/学生验证。
- **G1–G4 定向复核队列**：`reports/v1.17/review_queue_g1_g4.tsv` 为人工抽审入口，不代表已完成人工复核。
## 8. v1.17 新增声明

- **补词来源**：`data/lexicon_src/part37.txt` 的 339 个基础/现代常用词与 `part38.txt` 的 94 个星期、月份、国籍/语言、国家/城市、节日、称谓、感叹词，由本项目按通用英语学习需求独立整理；其中日期、国籍、国家/城市与节日名称属于公有领域词汇或事实性名称，不来自任何教材词表或词典编排。
- **原创内容扩充**：`core_content_g1_plus.py` 新增的 18 个 G1 释义/例句条目由本项目独立撰写，未复制任何词典释义或教材例句；原创核心内容合计 678 条（G1 400/400 全覆盖）。
- **人工核定层**：`pos_core_g1.py`（G1 全量词性复核）与 `pos_supplement.py`（补词/低置信词显式词性）是本项目独立整理的语言事实层，不来自任何商业词表。
- **音标人工例外**：`cod`（/kɑd/）与 `tv`（/ˌtiˈvi/）是构建期对 CMU 异常读法的手工校正，属于通用发音事实；其余 IPA 来源与许可不变。
- **许可链事实**：本仓库未使用 GPL/AGPL/NC/SA 等 copyleft 或非商业限制的代码/数据；第三方原始词典与 `Table_1.xlsx` 均不再分发；第三方署名保留。该事实不构成“绝对零法律风险”的法律保证，正式商发前仍需按本文件清单做许可复核。

## 9. v1.22 新增声明

- **词条/词族口径**：15,753 是词条（entry）数，不是词族数；`entry_type`（base/derived/inflected/proper_name/abbreviation）、`word_family_id`、`family_method`、`family_size` 已写入词库。当前保守词族归并得到 13,482 个词族（平均 1.168 条/族），未识别派生词各自成族，因此该数是**上限估计**（真实词族数可能更少），不是官方词根统计。
- **G4 原创内容 100%**：G4 1,864/1,864 全覆盖；G5 补到 1,004/2,773（36.2%，含 Zipf 高频前 800 条缺口）；核心原创释义/例句合计 5,424 条，`audit_core_content.py` 0 问题。G6/G7 仍无原创释义/例句，不能说“全库原创释义完成”。
- **元数据估计**：新增 `register_est`（100%）、`opacity_est`（100%）、`themes` 多标签（非 general 28.38%，top 5,000 39.0%）；这些是**规则估计值**，不进入 CGF-1.4 校准，不冒充人工标注。
- **wordfreq 许可修正**：实测 wordfreq 3.1.1 代码为 Apache-2.0，但其 METADATA 明确说明数据文件可含 CC BY-SA 4.0 来源（Wikipedia、Leeds Internet Corpus、ParaCrawl、OpenSubtitles、SUBTLEX 等）。因此本项目此前“wordfreq 仅 Apache-2.0”的表述不够完整。当前 `zipf` 是构建期派生数值；商发前应完成许可复核，或使用 `python -m cijie corpus` + `scripts/build_lexicon.py --zipf-map <word,zipf表>` 以自有语料重算。仓库仍不分发 wordfreq 源码或语料。
- **CEFR/CSE**：新增 `docs/CEFR_CSE_CROSSWALK.md`，仅为原创描述性参考，不是官方对标，不得使用“官方同步/专套教材/专八全覆盖/零法律风险”等话术。
- **AI 内容证据链**：新增 `docs/CONTENT_PROVENANCE_LOG.md`；AI 辅助起草 + 作者筛选 + 自动审计，不宣称全人工撰写。
- **算法诊断**：新增 `docs/ALGORITHM_DIAGNOSTICS_v1.22.md` 与 `scripts/validity_v122.py`；披露 P–O 0.849、C–X 0.822 共线、M 维度消融无增量、原始概率 ECE 0.180→校准 0.074、L2 AoA G4/G5 轻微倒挂 0.12 年。

## 10. v1.23 新增声明

- **原创内容 6,435 条**：新增 G5 661 条（G5 1,665/2,773，60.04%）、G6 200 条（G6 200/3,431，5.83% 试点）、G7 150 条（G7 150/5,129，2.92% 试点）；`audit_core_content.py` 6,435 条 0 问题。G6/G7 仍是试点，未宣称覆盖完成。
- **CGF-1.5 影子模型未采用**：`src/cijie/scoring_v15.py` 仅为研究工具；全库与 CGF-1.4 Spearman 0.9840，但外部 L2 AoA 效标由 0.4680 降至 0.4224，因此正式算法继续冻结为 CGF-1.4。
- **自有语料词频基线**：`data/own_corpus/` 来自项目原创例句、短文与文档，共 53,522 词次、覆盖词库 42.29%；规模不足，未替换主词库 `zipf`，wordfreq 数据许可仍需复核或替换。
- **AI 模拟真人验证**：`reports/v1.18/ai_human_sim_v123.json` 的教师盲评、4 周重测、2PL、MH-DIF 全部为合成数据（`synthetic=true`），不是真人研究，不得用于对外宣称真人验证。
- **IP 材料包**：`docs/IP_FILING_PACK_v1.23.md` 仅准备软著/商标/律师复核清单，**未提交、未注册、未审核**。


## 11. v1.24 新增声明

- **原创内容 7,240 条**：新增 G5 555 条（G5 2,220/2,773，80.06%）、G6 100 条（G6 300/3,431，8.74%）、G7 150 条（G7 300/5,129，5.85%）；`audit_core_content.py` 7,240 条 0 问题。G6/G7 仍为稀疏覆盖（各 300 条），未宣称覆盖完成。
- **AI 模拟真人研究 v2**：`reports/v1.18/ai_human_study_v124.json` 的六维盲评与班级重测全部为合成数据（`synthetic=true`），不是真人研究；报告同时给出真人复现协议。
- **自有语料更新**：用 7,240 条原创内容重建为 59,771 词次、9,357 词形、覆盖词库 47.38%；`scripts/own_corpus_gate.py` 检查 `passed=false`，主词库 `zipf` 仍沿用原来源，wordfreq 数据许可待复核。
- **算法冻结**：CGF-1.4 继续为正式算法；CGF-1.5 仍为影子研究工具，未切换。
- **IP 状态**：软著、商标、律师复核均未提交；`docs/IP_FILING_PACK_v1.23.md` 可沿用并更新版本号，不构成法律意见。

## 12. v1.25 新增声明

- **原创内容 8,193 条**：新增 G5 553 条（G5 2,773/2,773，100%）、G6 200 条（G6 500/3,431，14.57%）、G7 200 条（G7 500/5,129，9.75%）；G1–G5 全部 100%，总覆盖率 52.01%；`audit_core_content.py` 8,193 条 0 问题。G6/G7 仍为稀疏覆盖，不宣称全覆盖。
- **语料清单审计**：`scripts/corpus_manifest_audit.py` 仅放行 ORIGINAL/PUBLIC-DOMAIN/CC0-1.0/CC-BY-4.0，拒绝教材/词典/试题/不明抓取；当前 `data/own_corpus/manifest.tsv` 0 篇，`eligible=false`。
- **自有语料更新**：66,796 词次、10,444 词形、覆盖 8,381/15,753（53.20%）；`own_corpus_gate.py` 仍 `passed=false`，主词库 `zipf` 未替换。
- **多种子模拟**：`reports/v1.18/ai_human_study_v125.json` 全部 `synthetic=true`，不是真人研究；真人研究工具箱仅提供采集模板与分析脚本。
- **许可与 IP**：`docs/LICENSE_REVIEW_v1.25.md` 为问题单，不构成法律意见；wordfreq 许可未清零；软著、商标、律师复核仍未提交。

## v1.26.0（2026-12-23）

- **原创内容 8,233 条**：新增 G6/G7 学科主题迷你包各 20 条（G6 520/3,431=15.16%、G7 520/5,129=10.14%），总覆盖率 52.26%；`audit_core_content.py` 8,233 条 0 问题。G6/G7 仍为稀疏覆盖。
- **原创语料包 12 篇**：`data/own_corpus/texts/orig_001–012.txt`（1,405 词，`ORIGINAL`）写入 `manifest.tsv`；清单审计 12/12 通过（SHA-256、词数、许可、来源类型），`eligible=true`。
- **自有语料更新**：68,920 词次、10,526 词形、覆盖 8,391/15,753（53.27%）；`own_corpus_gate.py` 仍 `passed=false`，主词库 `zipf` 未替换。
- **真人研究工具箱演练**：AI 模拟填写（非真人），输出 `synthetic_pilot=true / is_real_data=false`；真实研究仍未实施。

## v1.27.0（2026-12-23）

- **核心内容 8,313 条**：新增 G6/G7 主题包各 40 条（G6 560/3,431=16.32%、G7 560/5,129=10.92%），总覆盖 52.77%；审计 0 问题。
- **wordfreq 退出实验**：自有语料 + 本地 6 本公有领域小说（文本未入库）替换 `zipf`，覆盖 69.95%，外部 L2 AoA 0.4678 → 0.3532，判定 `not_adopted`；主词库 `zipf` 未替换。详见 `docs/WORDFREQ_EXIT_PLAN_v1.27.md`。
- **真人研究分析器**：支持 ≥2 评分者与 Bootstrap 95% CI；3 评分者 × 300 条、45 人 × 200 词模拟演练（非真人）。


## v1.64 更新（来源与审校）

- 新增内容均为本项目 AI 辅助原创：用法 564 条（1,875 总）、义项/短语译文 3,046 条、分级短文 17 篇（35 总）及其余中文译文；未接外部机翻接口，未引入新第三方数据源；全部 `synthetic=true / human_review=false`。
- 审校留痕：`reports/v1.18/content_review_ledger_v164.tsv` 20,709 条，AI 模拟教师按规则逐条判定；不是真人审校。
- 合规自检：来源矩阵、原创红线、IPA 说明、审校/证据边界与商业化前动作见 `docs/COMPLIANCE_AND_CONTENT_v1.64.md`；真人试测流程见 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md`。
- 未完成且不得宣称：真人教师双评、真实学生数据、外部独立复现、律师意见、软著、商标、DOI；不宣称绝对零法律风险。

## v1.65 更新（来源、可复现与材料包）

- 新增内容均为本项目 AI 辅助原创：用法 260 条（2,135 总）、义项 41 条 + 短语 60 条（3,146 总）、分级短文 14 篇（49 总）、话题索引精度修正（8,830 行 / 8,413 词）；未接外部机翻接口，未引入新第三方数据源；全部 `synthetic=true / human_review=false`。
- 可复现性：`sources/v1.64/`（41 个源批次文件）与 `sources/v1.65/`（4 个用法批次）纳入版本控制；`scripts/export_usage_v165.py` 从基线 + 两批重建并校验，`scripts/rebuild_v165.py` 一键重建。
- 审校留痕：`reports/v1.18/content_review_ledger_v165.tsv` **21,083 条**，AI 模拟教师按规则逐条判定；不是真人审校。`data/cijie_topic_gold_v165.tsv`（98 条）与 `data/cijie_semantic_gold_v165.tsv`（42 条）同样为 AI 模拟标注。
- 权属材料：`reports/v1.18/ip_asset_manifest_v165.tsv`（核心资产 SHA-256 清单）与 `docs/legal/` 七份材料；软著、商标、时间戳/公证、律师意见均**未提交、未生效**，材料包不构成法律意见。
- 独立留出验证：三套探针由 AI 辅助独立挑选、未参与选词（`used_for_selection=false`）；如实披露 `junior_core` 留出覆盖仅 **65.0%**（52/80）、`senior_basic` 61.17%，未为数字调整预设，也不是官方课标或真人外部效度证据。
- 合规自检：`docs/COMPLIANCE_AND_CONTENT_v1.65.md`；真人试测流程沿用 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md` 与 `docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md`。
- 未完成且不得宣称：真人教师双评、真实学生数据、外部独立复现、律师意见、软著、商标、DOI；不宣称“已完全确权”或绝对零法律风险。
