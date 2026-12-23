# 分级词库 v1（轻量自动标注版，v1.32）

**状态：15,753 词条 / 13,482 个保守词族 / 60 列**。词库由本项目按通用英语主题、学术层级与基础学习需求自拟候选并派生，**未从任何教材单元词表、词典、考试大纲或商业词库复制**；`zipf` 全部来自本项目自建词频画像 **CiJie-Original-Frequency-1.1**（公版文本 + 原创语料统计，不含 wordfreq / FrequencyWords 等第三方频率表），默认构建、评测、诊断均不依赖 wordfreq。

词库仍是**自动辅助预标注版**：15,441 词为 `auto_assisted_unreviewed`，312 个高阶词带 curated 语义/词性/语域覆盖并标为 `curated_overrides_unreviewed`；**尚无全库真人复核**。请把它当作「可复现、可审计、版权清晰的预标注基础词库」，不是人工词典或官方大纲词表。

## 0. 目标规模：为什么是 1.5 万

结论：**以「英语学习基石词库」为目标，15,000 词条是当前最合理的规模；18,000–20,000 更适合作为后续「近母语/专业阅读扩展包」。** 本版维持 **15,753 词**，不再盲目冲量，优先提升证据透明度与原创内容覆盖。

| 参照 | 大致门槛 | 对本词库的含义 |
|---|---|---|
| 高频词族覆盖 | 2,000–3,000 词族覆盖大部分日常口语与基础阅读 | 约 4,000–6,000 个高频词条，由低阶阶段覆盖 |
| 学术/书面阅读 95% 覆盖 | 约 4,000–5,000 词族 | 约 8,000–10,000 词条 |
| 书面英语 98% 覆盖（Nation 2006 经典估计） | 约 8,000–9,000 词族 | 按每词族 1.8–2.2 词条折算，约 15,000–18,000 词条 |
| CEFR 词汇量常见估计 | C1 约 8,000–10,000；C2 约 15,000–20,000 | 15,000 词条可视为 C1–C2/学术阅读基石线 |
| 边际收益 | 15,000 之后新增词多为低频专业词、派生词或近义细分 | 18,000–20,000 更接近词典式广度，但复核成本显著上升 |

词条数不等于学习者的「已掌握词数」；本词库是分级候选池，不是要求背完 1.5 万条的硬性指标。**不宣称官方同步、不宣称覆盖专八**：高阶人文/学术词只做过内部样本覆盖，专八仍需题型与词义深度验证。

## 1. 当前规模与文件

| 文件 | 内容 |
|---|---|
| `data/lexicon_src/part1.txt` … `part38.txt` | 原创候选词源（按主题/字母自拟） |
| `data/cijie_lexicon.tsv` | 生成的分级词库：**15,753 词、60 列**（与包内副本逐字段一致） |
| `src/cijie/data/cijie_lexicon.tsv` | 随包分发的副本（与根 `data/` 同步） |
| `reports/lexicon_v1/summary.json` | 覆盖率、阶段/学段/主题分布、词频证据分层统计 |
| `reports/v1.18/own_frequency_v132.json` | v1.32 自有词频画像（base + 原创现代语料 + 形态回退）报告 |
| `reports/v1.18/own_default_v132.json` | v1.32 默认词库综合审计（60 列、证据分层、覆盖、诚实边界） |
| `reports/v1.18/fallback_sensitivity_v132.json` | 原 1,010 回退词在“新证据 vs 回退 1.0”下的 CJI/阶段敏感性 |
| `reports/v1.18/gai_boundary_v132.json` | GAI 切点 ±1/±2 分边界敏感性 |
| `reports/v1.18/review_queue_v132.tsv` | 15,753 词风险分层审校队列（P0–P3） |
| `reports/v1.18/ai_pre_review_v132.json` | 规则化 AI 预审（明确 `synthetic`，不标为真人复核） |
| `dist_data/cijie-1.32.0/` | 稳定数据契约（JSONL + schema + manifest + NOTICE） |
| `src/cijie/core_content*.py` | **8,855 条**原创中文释义与原创英文例句 |
| `src/cijie/senses_phrases*.py` | **236 条**多义项 + **309 条**短语 |
| `data/own_corpus/` | 12 篇原创短文 + 23 篇原创现代说明文（manifest 35 篇合规）+ 公版词频聚合计数 |

## 2. 字段（60 列）

核心字段：

| 列 | 说明 |
|---|---|
| `word` | 单词（小写纯字母） |
| `ipa` / `ipa_source` | IPA 标注与来源：CMUdict 14,609 + 拼写变体复用 37 + Misaki 1,055 + 本项目形态规则 43 + 手写规则 9；无空值 |
| `zipf` | 自有词频（CiJie-Original-Frequency-1.1，zipf 标度） |
| `zipf_source` | `own_profile` / `own_modern_supplement` / `own_morph_backoff` / `fallback_1` |
| `frequency_evidence` | **v1.32 新增**：`corpus_measured` / `supplemental_corpus` / `morphological_backoff` / `missing` |
| `zipf_confidence` | **v1.32 新增**：`high` / `medium` / `low` / `none`，与证据层级一一对应 |
| `pos` / `pos_secondary` | 自动词性候选（覆盖 100%）与第二词性（105 词） |
| `register` / `concreteness` / `opacity` | 自动语域候选（49.87%）/ 具象度（99.71%）/ 高阶词不透明性（1.98%） |
| `stage_code` / `stage_name_*` / `cji` / `cji_low` / `cji_high` | CGF-1.4 阶段、CJI 与 Monte Carlo 区间 |
| `confidence` / `evidence_ratio` | 证据充分度与置信度 |
| `gai` / `gai_ease` / `gai_missing` | GAI-1.2 学段适配指数与缺失输入字段 |
| `gai_margin` | **v1.32 新增**：GAI 到最近 LEVEL_CUTS 切点的距离（0–），用于判断边界不确定性 |
| `grade_band` / `grade_*` / `grade_rank` / `level` | 学段带 G1–G7、绝对难度层 L1–L7 与排名 |
| `l2_zh_load` / `theme` / `content_flag` | 中文母语迁移负荷、主题、内容敏感标记 |
| `entry_type` / `word_family_id` / `family_*` / `lemma` | 词条类型、保守词族与高置信 lemma（160 词） |
| `register_est` / `themes` / `opacity_est` 及 `*_method` / `*_conf` | 可审计估计元数据（不进入 CGF-1.4 校准） |
| `syllable_count` / `phoneme_count` | 由 IPA 计算的音节数与音素数 |
| `review_status` | `auto_assisted_unreviewed` 或 `curated_overrides_unreviewed` |

## 3. 覆盖率与分布（v1.32）

- 词条 **15,753**；保守词族 **13,482**（base 13,200 / derived 2,324 / inflected 139 / proper_name 85 / abbreviation 5）。
- 阶段分布：S1 205 / S2 2,103 / S3 4,722 / S4 2,295 / S5 2,427 / S6 4,001；平均 CJI 59.82（16.7–92.8）。
- 学段分布（GAI-1.2）：**G1 400 / G2 273 / G3 1,802 / G4 1,773 / G5 2,453 / G6 3,461 / G7 5,591**；累计 G1 400 / G2 673 / G3 2,475 / G4 4,248 / G5 6,701 / G6 10,162 / G7 15,753。
- 词频证据分层：**corpus_measured 14,743（high）/ supplemental_corpus 222（medium）/ morphological_backoff 526（low）/ missing 262（none）**；262 个 missing 仍以 `zipf=1.0` 占位，集中在 G6 60 / G7 202。
- IPA 覆盖 **100%**（CMU 14,646、Misaki 1,055、本项目规则 52）；词性 100%；语域 curated 49.87%；具象度 99.71%；不透明性 curated 1.98%。
- 主题：主标签 `general` 11,425，41 个主题共 4,328 词（27.47%）；多标签非 general 28.38%。
- 原创核心内容：**8,855 条**（总覆盖 **56.21%**）：G1 400/400（100%）、G2 273/273（100%）、G3 1,780/1,802（98.78%）、G4 1,680/1,773（94.75%）、G5 2,151/2,453（87.69%）、G6 1,524/3,461（44.03%）、G7 1,047/5,591（18.73%）。未覆盖词不编造释义。
- 义项/短语：**236 条义项（118 词）+ 309 条短语**；105 个多词性词全部至少 2 条义项（100%）。
- 复核状态：15,441 `auto_assisted_unreviewed` + 312 `curated_overrides_unreviewed`；P0 风险分层队列 4,314 条（内容敏感 93 + 低阶 4,221），P1 1,001 条，P2 484 条。

## 4. 构建与校验

```powershell
# 构建依赖（仅构建期参考；默认构建不读取 wordfreq）
pip install eng-to-ipa "misaki==0.7.4"

$env:PYTHONPATH = "src"
python scripts/build_lexicon.py `
  --src-dir data/lexicon_src `
  --out data/cijie_lexicon.tsv `
  --summary reports/lexicon_v1/summary.json `
  --samples 300 --seed 42

Copy-Item data\cijie_lexicon.tsv src\cijie\data\cijie_lexicon.tsv -Force
python scripts/audit_own_default_v132.py
python scripts/audit_core_content.py
python scripts/check_baseline.py
python -m unittest discover -s tests -q
```

## 5. 已知局限（必须诚实披露）

1. **不是人工词典**：`pos/register/concreteness` 仍是启发式或部分归类；每个词只给一个首要词性；15,441 词未人工复核。
2. **音标非全自研 G2P**：IPA 仍主要来自 CMUdict / Misaki 转换（NOTICE 已声明），1,055 个 Misaki 词与 52 个规则词未逐词母语者听审；115 个词有多主重音标注。
3. **词频证据不均匀**：526 个形态回退是弱先验（`zipf_confidence=low`），不是实测；对原 1,010 回退 cohort 的敏感性显示，形态回退使 268/526（50.95%）词阶段相对 `zipf=1.0` 改变，中位 |ΔCJI| 11.55，最大 26.1；222 个现代补充仅最大 |ΔCJI| 0.5；262 个 missing 仍为占位。**不得把 low-confidence 词频当作实测频率使用**。
4. **现代原创语料仍小**：23 篇约 2,835 词元只补充现代语域证据，不构成平衡通用语料；公版语料时代偏差未完全消除。
5. **GAI 边界密集**：6,033/15,753 词（38.3%）GAI 落在切点 ±2 分内，3,002 词（19.1%）在 ±1 分内；切点 ±2 分可使 240–703 词改变绝对层，边界词必须带不确定性阅读。
6. **原创内容仍未覆盖全库**：G5 87.69%、G6 44.03%、G7 18.73%；义项仅 118 词（0.75%）、短语 309 条；未覆盖词不编造。
7. **外部效标单一**：只有 Wang & Chen (2020) 一个 L2 AoA 外部效标；AI 模拟验证不是真人研究；未做律师复核、软著或商标。