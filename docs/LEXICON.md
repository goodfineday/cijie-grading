# 分级词库 v1（轻量自动标注版，v1.25）

**状态：15,753 词条 / 13,482 个保守词族**（历史基础 3,036 + 多轮增补；v1.18 补入基础词并重建儿童适龄学段；v1.19 补齐词性空值、扩展高/中敏感词；v1.20 修复形态误标并扩写原创释义；v1.21 追加 122 词性修正、`pos_secondary` 100、原创释义/例句 3,300、义项 112、短语 180、屈折词族层；v1.22 新增 `entry_type/word_family_id/family_*` 词族结构、`register_est/themes/opacity_est` 元数据，G4 原创内容补至 100%；v1.23 G5 补至 60.04%，新增 G6/G7 试点；v1.24 G5 补至 80.06%，G6/G7 各扩至 300 条；v1.25 G5 补至 100%，G6/G7 各扩至 500 条，核心原创释义/例句达 8,193 条），覆盖日常主题、学术、科学、医学、法律、艺术、职业、地理、技术、进阶动词/形容词/名词等；内置 G1 全量词性复核层、v1.18–v1.21 纠错层、GAI-1.2 学段对齐（G1–G7 + L1–L7 绝对层 + 儿童池 + 学段预设）、中文母语迁移负荷、41 个主题标签与 **8,193 条原创释义/例句（G1–G5 全覆盖，G6/G7 各 500 条）**。词库仍是**自动辅助预标注版**，尚未逐词人工复核；请把它当作「可复现、可审计、版权清晰的预标注基础词库」，不是人工词典或官方大纲词表。

## 0. 目标规模：为什么是 1.5 万

结论：**以「英语学习基石词库」为目标，15,000 词条是当前最合理的规模；18,000–20,000 词条更适合作为下一阶段的「近母语/专业阅读扩展包」。** 本项目按此扩到 **15,753 词**（基石规模；18,000–20,000 仍作为后续扩展包）。

| 参照 | 大致门槛 | 对本词库的含义 |
|---|---|---|
| 高频词族覆盖 | 2,000–3,000 词族覆盖大部分日常口语与基础阅读 | 约 4,000–6,000 个高频词条，已由 S1–S3 覆盖 |
| 学术/书面阅读 95% 覆盖 | 约 4,000–5,000 词族 | 约 8,000–10,000 词条 |
| 书面英语 98% 覆盖（Nation 2006 经典估计） | 约 8,000–9,000 词族 | 按每词族 1.8–2.2 词条折算，约 15,000–18,000 词条 |
| CEFR 词汇量常见估计 | C1 约 8,000–10,000；C2 约 15,000–20,000 | 15,000 词条可视为 C1–C2/学术阅读基石线 |
| 边际收益 | 15,000 之后新增词多为低频专业词、派生词或近义细分 | 18,000–20,000 更接近词典式广度，但复核成本显著上升 |

词条数不等于学习者的「已掌握词数」；本词库是分级候选池，不是要求背完 1.5 万条的硬性指标。专八级高阶人文/学术词已做内部样本覆盖（不是官方专八词表，也不代表专八能力已验证）。

## 1. 当前规模与文件

| 文件 | 内容 |
|---|---|
| `data/lexicon_src/part1.txt` … `part38.txt` | 原创候选词源（按主题/字母自拟；part35–36 为高阶人文/学术词；part37 补基础/现代常用词；part38 补星期月份、国籍/语言、国家/城市、节日、称谓与感叹词） |
| `data/cijie_lexicon.tsv` | 生成的分级词库：**15,753 词**（去重后） |
| `src/cijie/data/cijie_lexicon.tsv` | 随包分发的副本（与根 `data/` 同步） |
| `reports/lexicon_v1/summary.json` | 覆盖率、阶段/学段/主题分布、原创内容统计等汇总 |
| `reports/lexicon_v1/review_queue.tsv` | 800 条优先人工复核队列 |
| `reports/v1.17/review_queue_g1_g4.tsv` | G1–G4 定向人工复核队列（600 条） |
| `reports/v1.18/deep_audit.json` | 最新深度审计（v1.19 重建后重跑）：词性空值 0、G1 核心覆盖/词性一致、lemma_id、不规则词形、高频还原覆盖率、多主重音披露 |
| `src/cijie/core_content*.py` | 8,233 条原创中文释义与原创例句（G1 400、G2 292、G3 1,864、G4 1,864、G5 2,773、G6 520、G7 520）；G1–G5 全覆盖，G6/G7 为稀疏覆盖 |
| `src/cijie/entry_structure.py`、`metadata_v122.py` | 词条/词族结构层（`entry_type`、`word_family_id`、`lemma`）与可审计元数据估计（`register_est`、`themes`、`opacity_est`） |
| `src/cijie/senses_v121.py`、`phrases_v121.py`、`word_family.py` | 义项扩至 112 条、短语扩至 180 条；屈折词族规则 + 例外表（名词复数、动词三单/分词/过去式、形容词比较级/最高级） |
| `src/cijie/passages.py` | 18 篇 G1–G6 原创短文、对话与听力脚本 |
| `src/cijie/g2p.py` | 构建期 G2P 桥：Misaki 参考 + 本项目形态/拼写变体/例外规则 |
| `src/cijie/pos_core_g1.py`、`pos_supplement.py` | G1 全量词性复核与 132 个补词/低置信词显式词性核定 |
| `src/cijie/external_validation.py` | Wang & Chen (2020) 真实人类 L2 AoA 外部效标验证 |

> 选词说明：15,745 个词条由本项目按通用英语主题、学术层级与基础学习需求自拟/派生并人工筛选（`original_curated_v1`）；v1.17 补入的星期/月份/国籍/国家/城市/节日等为公有领域词汇与事实性名称。**没有从任何教材单元词表、词典、考试大纲或商业词库复制**。`wordfreq==3.1.1` 只提供数值词频（zipf），不参与选词。

## 2. 字段

| 列 | 说明 |
|---|---|
| `word` | 单词（小写纯字母） |
| `ipa` | IPA 标注；CMUdict 直接命中 14,601 词 + 英式拼写变体复用 CMU 37 词 + Misaki 参考 1,055 词 + 本项目规则 52 词；无空值 |
| `ipa_source` | `cmudict_ipa`、`cmudict_spelling_variant`、`misaki_lexicon_ipa`、`cijie_morph_ipa`、`cijie_rule_ipa`；已无 `espeak_ng_ipa` |
| `pos` | 自动词性候选；原创白名单/补充表优先，无法判断时留空（弃权） |
| `register` | 自动语域候选（保守规则）；证据不足时留空 |
| `concreteness` | 自动具象度候选（1–5）；无法判断时留空 |
| `opacity` | 语义不透明性；仅 312 个高阶词由 `semantics_extra.py` 提供，其余弃权 |
| `zipf` | wordfreq 3.1.1 词频（zipf 标度） |
| `stage_code` / `stage_name_zh` / `stage_name_en` | CGF-1.4 balanced 画像输出阶段 S1–S6 |
| `cji` | 词阶指数 0–100 |
| `cji_low` / `cji_high` | Monte Carlo 敏感性区间（300 次抽样，seed=42，输入测量误差） |
| `stage_probability` | 校准后各阶概率（温度 2.0 + 均匀混合 0.15） |
| `probability_model` | `temperature_uniform_calibrated` |
| `confidence` / `evidence_ratio` | 证据充分度与置信度 |
| `auto_annotated` / `profile` / `source` | 自动补齐维度 / `balanced` / `original_curated_v1` |
| `review_status` | `auto_assisted_unreviewed`（15,433 词）或 `curated_overrides_unreviewed`（312 个高阶词） |
| `gai` / `gai_ease` / `gai_missing` | GAI-1.1 学段适配指数、可教性代理值、缺失输入字段 |
| `grade_band` / `grade_band_zh` / `grade_band_en` / `grade_span` / `grade_rank` | 原创默认配额 G1–G7 学段建议与排名 |
| `l2_zh_load` | 中文母语者发音/拼写迁移负荷（0–100，辅助列，不进入 CJI） |
| `theme` | 原创主题标签（41 个主题种子 + 屈折/派生/复合启发式 + v1.17 事实性名称精确覆盖）；未命中为 `general` |
| `content_flag` | `none` / `medium` / `high` 内容敏感性标记；medium/high 默认后置，不删除 |
| `lemma_id` | 词条自身的标识（v1.17 起等于 `word`，不再盲目词干化；文本分析用 `lemmatize` 做候选还原） |
| `syllable_count` / `phoneme_count` | v1.17 新增：由 IPA 计算的音节数与音素数 |
| `entry_type` | v1.22 新增：`base` / `derived` / `inflected` / `proper_name` / `abbreviation` |
| `word_family_id` / `family_method` / `family_size` | v1.22 新增：保守词族 ID（通常为词根/基础词）、归并方法、同族词条数 |
| `lemma` | v1.22 扩展：高置信 lemma 映射（160 词），与 `lemma_id` 区分 |
| `register_est` / `register_method` / `register_conf` | v1.22 新增：语域估计值、方法、置信度；原 `register` 仍为保守/curated 证据 |
| `themes` / `theme_method` | v1.22 新增：多标签主题（分号分隔，含词族根主题）与来源方法；原 `theme` 保留为主标签 |
| `opacity_est` / `opacity_method` | v1.22 新增：形态启发式不透明性估计（0–1）与方法；原 `opacity` 仍仅 312 个 curated 高阶词 |

## 3. 覆盖率与分布（v1.25）

- 词条：**15,753**；保守词族：**13,482**（平均 1.168 条/族；base 13,200 / derived 2,324 / inflected 139 / proper_name 85 / abbreviation 5）。阶段分布：S1 180 / S2 2,179 / S3 5,132 / S4 2,494 / S5 2,255 / S6 3,513；平均 CJI 58.42（范围 17.0–90.1）。
- 学段分布（GAI-1.2）：G1 400、G2 292、G3 1,864、G4 1,864、G5 2,773、G6 3,431、G7 5,129；绝对层 L1 456 / L2 939 / L3 1,043 / L4 1,981 / L5 2,763 / L6 3,439 / L7 5,132。
- 内容敏感性：none 15,660、medium 50、high 43。
- IPA 覆盖：**100.00%**，来源分布：CMU 14,646（14,609 + 37）、Misaki 1,055、本项目规则 52（43 形态 + 9 手写例外）；eSpeak 0。
- 词性覆盖 **100.00%**（空值 0）；`pos_secondary` 100 词；语域 curated 覆盖 49.71%，`register_est` 100%；具象度覆盖 99.71%；不透明性 curated 覆盖 1.98%，`opacity_est` 100%。
- 主题：主标签 general 11,425 + 41 个主题共 4,328 词（27.47%）；多标签 `themes` 非 general 28.38%，top 5,000 为 39.0%。
- 原创核心内容：**8,233 条**原创中文释义与例句；G1 400/400、G2 292/292、G3 1,864/1,864、**G4 1,864/1,864（100%）**、**G5 2,773/2,773（100%）**、G6 520/3,431（15.16%）、G7 520/5,129（10.14%）；另有 **112 条多义项与 180 条短语**。v1.26 新增 G6/G7 学科主题迷你包各 20 条。
- 屈折词族：`word_family.py` 提供规则 + 例外表的词形生成；v1.22 的 `word_family_id` 只做保守屈折/可确认派生，**未识别派生词各自成族**，因此 13,482 是偏保守的上限口径。
- 原创短文/对话/听力脚本：18 篇 G1–G6 文本，另附词数、词库覆盖率、平均 CJI 与理解题；见 `reports/v1.17/passages/`。
- 复核状态：15,441 `auto_assisted_unreviewed` + 312 `curated_overrides_unreviewed`，尚无全库 `manual_reviewed`；G1–G4 原创释义全覆盖，G7 773 词及 v1.20–v1.21 修正词为单一主词性模拟核校。
- 深度审计（`reports/v1.18/deep_audit.json`）：词性空值 0、无重复词、无非法字符、不规则词形探针 0 失败、无 IPA/音节/音素数空值；115 个词存在 CMU 多主重音标注（已披露，未强行改写）。
- 许可提示：`zipf` 由 wordfreq 3.1.1 计算；其代码 Apache-2.0，但数据文件可含 CC BY-SA 4.0 来源。商发前请按 `docs/IP_AND_LICENSING_v1.22.md` 复核，或用 `--zipf-map` 以自有语料重算。

## 4. 构建与校验

```powershell
# 构建依赖（只用于生成词库；misaki 仅构建期参考）
pip install "wordfreq==3.1.1" eng-to-ipa "misaki==0.7.4"

$env:PYTHONPATH = "src"
python scripts/build_lexicon.py `
  --src-dir data/lexicon_src `
  --out data/cijie_lexicon.tsv `
  --summary reports/lexicon_v1/summary.json `
  --samples 300 --seed 42

# 优先复核队列与 G1–G4 定向复核队列
python scripts/make_lexicon_review_queue.py `
  --input data/cijie_lexicon.tsv --out reports/lexicon_v1/review_queue.tsv --limit 800
python scripts/make_lexicon_review_queue.py `
  --input data/cijie_lexicon.tsv --out reports/v1.17/review_queue_g1_g4.tsv `
  --grade-bands G1,G2,G3,G4 --limit 600
python scripts/audit_lexicon_deep.py --lexicon data/cijie_lexicon.tsv --out reports/v1.17/deep_audit.json

# 结构、重复、取值、阶段校验
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json
```

## 5. 已知局限（必须诚实披露）

1. **自动标注不是词典释义**：`pos/register/concreteness` 仍是启发式或部分归类；每个词只给一个首要词性，多词性词可能不符合具体语境。15,433 词为 `auto_assisted_unreviewed`，312 个高阶词为 `curated_overrides_unreviewed`；G1 400 词已做专项词性/释义/例句核定。
2. **音标去 eSpeak 不等于词典级精校**：1,055 个 Misaki 参考词与 52 个规则词未逐词由母语者人工听审；773 个词词性仍弃权；115 个词有 CMU 多主重音标注。`evidence_ratio` 衡量字段覆盖与来源可靠性，不衡量标签正确率。
3. **词库不是全量词典**：15,745 词覆盖基石词与大量中高级学术/专业词，但不是词典式全量收录；未收录专名（人名/大量地名）、缩写、俚语脏话与 `gonna/wanna/gotta` 类口语缩合；词条数也不等于词族数（大致 7,000–9,000 词族）。
4. **主题覆盖 27.44%**：41 个主题仍是种子启发式，部分词会归入错误主题或 `general`；不能当作完整语义分类。
5. **原创内容不是全库释义**：678 条原创释义/例句覆盖 G1 全部 400 词与部分高频词；G2–G7 其余词不编造释义，需教师按合法来源补充。18 篇短文是样库，不是无限生成器。
6. **外部效标是方向验证**：Wang & Chen (2020) L2 AoA 只验证 CJI/GAI 与真实人类习得年龄的方向一致性，不是课程效度或直接难度评分；仍缺独立教师盲评、真实学生常模与中国课程标准效度。
7. **复核队列只排优先级**：`review_queue.tsv` 与 `review_queue_g1_g4.tsv` 不表示其余词已正确，也不表示已完成人工复核。
8. **高频文本覆盖仍有边界**：高频 5,000 词经词形还原覆盖 90.42%，缺口主要是人名/地名等专名、缩写、脏话与口语缩合；这是有原则的排除，不是“词库声称覆盖所有英文文本”。

## 6. 版权与许可

- **选词框架与词表数据**：本项目原创整理，按 `CiJie-Original-Content-1.0` 发布（作者保留版权，允许含商业用途的使用并须署名；作者本人用于自己的小程序与商业产品不受限制）。
- **IPA 标注**：CMU Pronouncing Dictionary（Carnegie Mellon University）转写；构建期参考 Misaki 英语发音词典（Apache-2.0）；其余由本项目原创规则补齐；仓库不分发第三方原始词典或代码。
- **词频**：`wordfreq==3.1.1`（Apache-2.0）仅用于数值特征 `zipf`。
- **外部效标**：仅保留 Wang & Chen (2020) 聚合统计与 CC BY 4.0 署名，不再分发原始 `Table_1.xlsx`。
- **不含任何教材词表、词典释义、考试大纲或商业词库内容**；主词库不内嵌释义/例句，原创释义与短文单独存放。

## 7. 下一步建议

1. **人工复核**：从 G1–G4 定向队列和前 800 条总队列开始，逐词核对 `pos / register / concreteness / stage_code / ipa_source`，复核后逐条标记 `manual_reviewed`。
2. **优先审音标与低龄词**：重点抽审 52 个本项目规则音标词、37 个拼写变体词、115 个多主重音词与 G1–G2 儿童词；不要用教材词表补。
3. **扩大原创内容按需推进**：先把 G1 资料做成产品试读；若需要 G2–G3 全量释义/例句，继续按 `core_content_g1.py` 的原创 TSV 格式扩充并保留审校记录。
4. **真人验证**：用 `scripts/make_rating_sheets.py` 抽取 300 词做独立教师盲评；有合规匿名作答数据后接 `feedback-report` 做 Rasch 校准；在此之前不宣称课程级效度。


