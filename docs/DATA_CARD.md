# 词阶 CiJie Data Card（v1.64）

> v1.63 在 15,753 词主词库与既有学段/用法层之上完成**原创例句中文译文全量补齐**：15,753 条核心英文例句与 1,311 条用法例句全部配有本项目 AI 原创中文译文（`example_zh`，`synthetic=true / human_review=false`，未接外部机翻接口），并定点修正 `buff/dislike/maroon/cubit/clatter` 与 `hard/mother/serious` 等例句质量问题；SDK、XLSX/Anki/Quizlet/HTML/小程序导出、数据契约与 11 档学习包全部同步 `example_zh`。所有内容仍为 AI 辅助原创并经规则校验，真实学生作答仍未采集。

## 1. 数据集概述

| 数据文件 | 规模 | 说明 |
|---|---:|---|
| `data/cijie_lexicon.tsv` | 15,753 词 × 60 列 | 主词库：IPA、词性、语域、具象度、词频、CJI、GAI、学段、话题、复核状态 |
| `data/cijie_core_content.tsv` | 15,753 条 | 原创中文释义 + 英文例句 + 中文译文（G1–G7 全部 100%，0 空译文） |
| `data/cijie_senses_phrases.tsv` | 3,046 条 | 1,331 义项 + 1,715 短语/固定表达 |
| `data/cijie_usage_notes.tsv` | 1,875 条 / 1,643 词 | 用法易错提示、中文 L1 负迁移说明、语域、学段与例句中文译文 |
| `src/cijie/data/cijie_example_zh.tsv` | 15,753 条 | 核心例句原创中文译文（表头 `word\texample_zh`） |
| `data/cijie_word_topics.tsv` | 6,595 行 / 6,333 词 | 话题多标签索引（40.20%） |
| `data/cijie_core_provenance.tsv` | 15,753 行 | 核心内容逐条来源台账（100%，新 1,846 条批次 1.60） |
| `data/cijie_lexicon_clean.tsv` | 15,753 词 | clean-room 对照（无第三方 IPA，不用于学习产品） |
| `dist_data/cijie-1.64.0/stage_packs/` | 11 档 / 31,100 行 | 学段学习包（JSONL + TSV + manifest；含用法 10,123 行） |

- 词库 UTF-8 TSV，60 列；主词库同时随包分发于 `src/cijie/data/` 与 `src/cijie/` 文本模块。
- 数据契约：`dist_data/cijie-1.64.0/`（8 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`）；`content.example_zh`、`usage_notes[].example_zh` 与学习包扁平表 `example_zh` 列同步新增。

## 2. 来源与收集方式

- **选词**：由项目按通用主题、学术层级与基础学习需求自拟候选并独立整理，未复制教材单元词表、词典、考纲或商业词库。
- **词频**：`CiJie-Original-Frequency-1.4`，基于 Project Gutenberg 版权到期英文文本（977 本，文本不随库分发）与 65 篇项目原创语料（约 10,700 词）统计；`own_profile` 14,743 + `own_modern_supplement` 1,010。现代补充词采用经验贝叶斯收缩（先验 zipf=2.0、K=10,000），置信度为 medium。
- **原创内容**：15,753 条核心释义/例句、15,753 条核心例句中文译文、1,875 条用法提示及例句译文、3,046 条义项/短语中文译文、35 篇分级短文及译文、3,046 条义项/短语均为项目独立撰写（AI 辅助起草 + 规则校验 + 历史错误条目定点修复），未复制词典、教材、教辅或题库，未接入外部机翻接口；全部 `human_review=false` 如实标注，无真人审校。
- **IPA**：CMUdict 14,609 词 + Misaki 1,055 词（Apache-2.0，构建期参考）+ 本项目人工校订 52 词 + CMUdict 拼写变体 37 词（来源标签 `cmudict_spelling_variant`）；无 eSpeak。音标按用户要求暂不追求完全自有版权。
- **外部效标**：仅使用 Wang & Chen (2020) 聚合统计（CC BY 4.0，n=1,740），不分发原始数据。

## 3. 标注与处理

- **CGF-1.4**：六维（F/P/O/M/C/X）加权 + 证据可靠性折减 + 收缩瓶颈 + 双轴 + 不确定性；权重与边界在 150 词原创锚点上确定后冻结。
- **GAI-1.2**：`GAI = 100 × (0.60×CJI/100 + 0.40×(1−ease))`，叠加儿童适龄池、敏感词学段地板、证据地板与学段配额；输出 G1–G7 学段带、11 档累计预设与软后验。
- **词性/语域/具象度**：规则自动生成并保留规则覆盖层，尚未经真人复核；`pos` 覆盖 100%，`review_status` 为 `auto_assisted_unreviewed` 15,441 / `curated_overrides_unreviewed` 312（`human_review=false`）。
- **v1.62 选词策略**：锁 G1/G2 → 纳入学段锚点（受 CJI 上限约束）→ 剩余席位按词频 base/derived 优先、屈折/专名/缩写降权排序；彻底移除旧版 22 话题统一 +0.65 与种子 +10 的偏置。
- **话题**：18 个原创课程话题，多标签规则 + 词族回溯；覆盖 40.20%。

## 4. 质量与验证

| 检查 | 结果 |
|---|---|
| 核心内容审计 | 15,753 条，0 问题（`quality_audit_v160.json` `passed=true`） |
| v1.63 例句译文审计 | 核心 15,753 + 用法 1,311 = 17,064 条，0 失败（`quality_audit_v163.json` `passed=true`） |
| 用法层审计 | 1,311 条 / 1,079 词，0 问题，例句精确重复 0，词性全部受控，学段带全部 ≥ 词头学段（`quality_audit_v162.json` `passed=true`） |
| 义项/短语与用法规则校验 | 3,046 条 + 1,311 条，0 问题 |
| 全库精确重复例句 | 0 |
| 义项/短语 3,046 条例句唯一性 | 3,046 / 3,046 |
| 内部 8-gram 重复实例占比 | 0.15%（内部检查，非外部查重） |
| 学段核心覆盖 | G1–G7 全部 100% |
| 11 档学段学习包 | 全部 `selected == target`，核心与 IPA 100%，含用法 10,123 行 |
| 学段探针（原创方向性） | 小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100% |
| 来源核验 | 8/8 PASS |
| 单元测试 | 全量通过，skipped=2（数量见 `reports/v1.18/RELEASE_REPORT_v1.63.0.md`） |

## 5. 敏感内容与隐私

- 词库含 `content_flag`（none/medium/high），敏感词后置到较高学段；G1/G2 全部 `none`。
- 数据集不含任何学生个人信息；反馈闭环只采集匿名 `participant_id, item_id, correct`，拒绝姓名、手机号、邮箱、自由文本与录音。
- 例句为通用学习场景，不针对真实个人；AI 辅助内容可能仍有不自然表达，正式教材出版前需人工编审。

## 6. 使用限制

- 不是精校词典：`review_status` 显示绝大多数词仍是自动辅助未复核；词性/语域/具象度存在噪声。
- 核心释义/例句覆盖 15,753/15,753 词，但不是精校词典：全部词条仍为 `human_review=false`；例句中文译文已 100% 覆盖（15,753 核心 + 1,311 用法），但全部为 `human_review=false`，仍可能有可润色处；用法覆盖高频段（top500 100% / top1000 99.8%），但全库仍有约 93% 的词没有用法提示，深度资源优先覆盖高频段。
- 词频存在公版时代偏差与现代小语料收缩误差；不能用于社会语言学或历时结论。
- 学段预设与探针为原创工具，不是官方课标；不得宣称官方覆盖率。
- 真实学生效度尚未采集；AI 模拟结果一律 `synthetic=true / human_review=false`。

## 7. 许可与引用

- 代码 MIT；词库、原创内容、话题、学段预设与学习包：CiJie Original Content License 1.0（须署名，允许商业使用）。
- 第三方：CMUdict 通知条款、Misaki Apache-2.0、Wang & Chen (2020) CC BY 4.0；详见 `NOTICE` 与 `docs/PROVENANCE.md`。
- 引用见 `CITATION.cff`；归档 DOI 待 Zenodo 首次归档后补入。

## 8. 维护

- 数据版本随软件版本发布；数据契约 schema `cijie-data-contract-1.1`。
- 构建、审计、报告与学习包导出脚本位于 `scripts/`，发布报告位于 `reports/v1.18/`。
- 问题与修订建议请通过 GitHub Issue 提交；路线图见 `docs/ROADMAP.md`。

## v1.64 数据更新说明（2026-12-26）

- **版本**：1.64.0；`dist_data/cijie-1.64.0/`；学习包 11 档 / 31,100 行，字段随源数据保持兼容。
- **核心内容**：15,753 条核心释义/原创英文例句，`example_zh` 15,753/15,753 全覆盖（0 空、0 重复）；G1–G7 核心覆盖均 100%。
- **义项/短语**：3,046 条（义项 1,331 + 短语 1,715），`example_zh` 3,046/3,046 全覆盖、唯一译文 3,046；全部 `synthetic=true / human_review=false`。
- **用法层**：1,875 条 / 1,643 词，高频前 2,000 词覆盖 80.0%；新增 564 条均通过词头、词性、译文与重复校验。
- **话题索引**：8,767 行 / 8,347 词（52.99%），使用 `curriculum_topics_v164.py` 的自有中文释义线索；功能词不补标，仍非全量。
- **分级短文**：35 篇原创短文/对话/听力（G1–G7 每学段 5 篇），全部含中文译文与理解题，词库覆盖率 ≥0.85。
- **审校留痕**：`reports/v1.18/content_review_ledger_v164.tsv` 20,709 条，全部 `synthetic=true / human_review=false`；**没有真实学生数据、没有真人双评、没有外部效度金标准**；真人试测与律师/软著/商标/DOI 均未完成；不宣称绝对零法律风险。
