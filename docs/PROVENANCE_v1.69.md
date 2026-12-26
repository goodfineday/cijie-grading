# 词阶 CiJie 内容来源与权属台账（v1.69）

更新日期：2026-12-26  
对应版本：v1.69.0  
性质：项目自述与内部台账，**不构成法律意见**；AI 辅助的整理与模拟评审均如实标注，不冒充真人或律师。

## 1. 版权原则

- 项目目标是**完全自有版权**：主词库的释义、英文例句、例句中文译文、义项、短语、用法提示、分级短文、理解题、话题标签与学段锚点清单，均由本项目独立撰写、独立生成后规则校验，或基于版权到期文本统计所得。
- **不复制**任何教材的单元标题、目录编排、课文原文、例题、阅读理解材料、教材专属角色名，也不使用「配套教材 / 同步教材」等表述。
- 基础通用词汇与日常交际句型属于公有领域语言材料，不主张对其本身享有排他权；项目版权主张覆盖的是自有选择、编排、分级、释义、例句、译文与文档表达。
- 所有内容型数据均带 `synthetic=true / human_review=false`（AI 辅助生成与规则校验）标记，直至未来真人审校后另行更新；不把 AI 模拟写成真人审校。

## 2. v1.69 内容资产清单

| 资产 | 数量 | 产生方式 | 证据文件 |
|---|---:|---|---|
| 主词库 | 15,753 词 | CGF-1.4 排序 + GAI-1.2 学段锚点 | `data/cijie_lexicon.tsv` |
| 核心释义/例句/译文 | 15,753 条 | 原创 + AI 辅助 + 规则校验；v1.69 修复 11 条 | `data/cijie_core_content.tsv`、`src/cijie/content_overrides_v169.py`、`data/cijie_core_provenance.tsv` |
| 义项 / 短语 | 3,295 条（1,452 / 1,843） | 原创 + AI 辅助 + 译文补齐 | `data/cijie_senses_phrases.tsv` |
| 用法易错层 | 2,645 条 / 2,401 词 | 原创；v1.69 新增 64 条 | `sources/v1.69/usage_new_01.txt`、`data/cijie_usage_notes.tsv` |
| 分级短文 | 91 篇（G1–G7 各 13） | 原创；含译文与理解题 | `src/cijie/passages.py` |
| 话题索引 | 9,314 行 / 8,848 词 | 原创规则 + 人工/AI 精选标签（v1.69 新增 104 词） | `src/cijie/curriculum_topics_v169.py`、`data/cijie_word_topics.tsv` |
| 短文预教清单 | 263 行 | 由自有学段标签计算 | `reports/v1.18/passage_preteach_v169.tsv` |
| 复核优先队列 | 标记 1,181 / 导出 300 | 确定性规则 | `reports/v1.18/content_remediation_queue_v169.tsv` |
| 成语/短文/审校台账 | 21,784 条审校记录 | AI 模拟教师按规则逐条留痕（非真人） | `reports/v1.18/content_review_ledger_v169.tsv` |
| CAT 模拟报告 | 600 名模拟受测者 × 120 模拟题 | 合成数据 | `reports/v1.18/cat_eval_v169.json` |
| 学习增益模拟报告 | 240 名模拟学生 | 合成数据 | `reports/v1.18/efficacy_trial_sim_v169.json` |
| AI 模拟专家评审 | 5 位模拟专家 | 合成评审 | `reports/v1.18/ai_expert_panel_v169.json` |

## 3. 词频与语料

- 词频画像：CiJie-Original-Frequency-1.4，由本项目脚本统计版权到期英文文本（Project Gutenberg，977 本，原件不随包分发）与 65 篇原创现代语料得到；现代语料独有词采用经验贝叶斯收缩。
- 未使用 wordfreq 或任何第三方频率表。
- 原创语料位于 `data/own_corpus/texts/`，版权归项目作者所有。

## 4. 音标（IPA）

按用户 2026-12-25 的决定，**暂时不将 IPA 完全自有版权作为阻塞项**；但项目仍如实披露来源，不宣称 IPA 全部原创：

- `cmudict_ipa`：14,609 词（CMUdict，BSD 风格许可）
- `cmudict_spelling_variant`：37 词
- `misaki_lexicon_ipa`：1,055 词（Misaki English pronunciation lexicon，Apache-2.0，仅转换后的 IPA 字符串入包）
- `cijie_manual_ipa`：52 词（本项目人工校订）

clean-room 对照库 `data/cijie_lexicon_clean.tsv` 不含第三方音标字符串，仅作敏感性对照。

## 5. 验证用外部效标

- Wang & Chen (2020) 年龄习得常模（CC BY 4.0）：只在报告中引用聚合统计，不随包分发原始逐词表。
- 当前**没有真实学生数据、没有真人教师双评**；AI 模拟审校、模拟专家、CAT 模拟、学习增益模拟全部标注 `synthetic=true / human_data=false / real_evidence=false`，不构成真实效度或提分证据。

## 6. 尚未完成的权属动作

- 软件著作权登记、商标注册查询/申请、时间戳/公证、Zenodo DOI：均**未提交/未完成**。
- 律师审阅：尚未发生；`docs/legal/` 下材料均为 AI 辅助整理的准备材料，**不是律师意见**。
- 不宣称「完全确权」或「绝对零法律风险」；正式商用前应做人工法律审阅与登记。