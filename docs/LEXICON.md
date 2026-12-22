# 分级词库 v1（轻量自动标注版）

**状态：v1.14 总规模 15,312 词**（基础 3,036 词 + 增补 12,276 词，覆盖日常主题、学术、科学、医学、法律、艺术、职业、地理、技术、进阶动词/形容词/名词等），并加入常见词词性白名单、形态规则扩充、GAI 学段对齐（G1–G7）、中文母语迁移负荷与主题标签。词库整体仍是**自动辅助版**，尚未经过逐词人工复核或外部独立评分者验证；请把它当作「可复现、可审计、版权清晰的预标注基础词库」，而不是人工词典。

## 0. 目标规模评估：为什么选 1.5 万，而不是 1.8 万或 2 万

先说结论：**以「英语学习基石词库」为目标，15,000 词条是当前最合理的规模；18,000–20,000 词条更适合作为下一阶段的「近母语/专业阅读扩展包」，而不是第一版基石。** 本项目按此评估扩充到 **15,312 词**。

评估依据（按「词条/headword」而非「词族 word family」计算，因为本词库每条是一个独立词条）：

| 参照 | 大致门槛 | 对本词库的含义 |
|---|---|---|
| 高频词族覆盖 | 2,000–3,000 词族覆盖大部分日常口语与基础阅读 | 约相当于 4,000–6,000 个高频词条，已由 S1–S3 覆盖 |
| 学术/书面阅读 95% 覆盖 | 约 4,000–5,000 词族 | 约相当于 8,000–10,000 个词条；v1.8 的 8,276 词已接近但略紧 |
| 书面英语 98% 覆盖（Nation 2006 经典估计） | 约 8,000–9,000 词族 | 按平均每词族 1.8–2.2 个词条折算，约需 15,000–18,000 词条 |
| CEFR 词汇量常见估计 | C1 约 8,000–10,000；C2 约 15,000–20,000 | 15,000 词条可视为 C1–C2/学术阅读的基石线 |
| 边际收益 | 15,000 之后新增词多为低频专业词、派生词或近义细分 | 18,000–20,000 更接近词典式广度，但对通用学习者的边际收益递减，复核成本显著上升 |

因此本轮把目标定为 **15,000 词条**：它足以把「常用 + 中高级学术核心」补成一条相对完整的基石线，同时避免为了凑 2 万而大量收入低频专名、生僻派生词或专业术语，导致词库噪声与人工复核负担失控。实际构建结果为 **15,001 词**（v1.9）；v1.10 高阶人文补漏后达到 15,276 词；v1.11 增补 36 个高阶学术/文学词并修复质量缺口后达到 **15,312 词**（仍属 1.5 万级基石）。需要强调：**词条数不等于学习者的「已掌握词数」**；本词库是分级候选池，不是要求学习者背完 1.5 万条的硬性指标。

> **v1.13 诚实局限再收口说明**：修复 `normalize_espeak_ipa()` 的成音节辅音/喉塞音缺陷（*glutton* → `glˈətən`、*button* → `bˈətən`、*capybara* → `kˌæpɪbˈɑrə`），1,104 个 eSpeak 音标全部重新生成；新增 `semantics_extra.py` 为 312 个高阶词提供具象度与语义不透明性标注，curated 字段按 annotation 证据计并用 `review_status=curated_overrides_unreviewed` 透明标注；`compute_X()` 改为对已提供分项归一化，不再把缺失 opacity 当作 0。高阶检查集达标率 **99.16%**（118/119，仅 *pariah* 仍在 S4），S5/S6 占比 **94.96%**，平均 CJI 71.4；新增 `reports/v1.13/` 与 `tests/test_v18.py`。

> **v1.12 历史（剩余局限收口说明）**：IPA 覆盖达到 **100%**：CMUdict 直接命中 14,171 词；英式拼写归一化复用 CMU 37 词（`cmudict_spelling_variant`）；其余 1,104 词由 `piper-tts` 内置 eSpeak NG 音素化器生成（`espeak_ng_ipa`）。原词缀近似回退计数归零。复查并修正 `part35/36` 75 个高阶词的词性误判，新增 `register_extra.py` 为 312 个高阶词提供 formal/academic 语域；新增 `scripts/audit_ipa.py` 与 `reports/v1.12/ipa_audit.json`。高阶检查集达标率升至 88.24%，S5/S6 占比 68.07%。

> **v1.11 质量收口说明**：新增 `src/cijie/pos_extra.py` 为 1,481 个低置信度词补原创首要词性，低置信度词降至 **0**；对 CMUdict 未收录词使用 22 条保守词缀规则合成近似音标，并显式标记 `ipa_source=affix_composed_approx`（177 词，绝不冒充 CMU 发音）；新增 `part36.txt` 36 个高阶学术/文学词。新增独立检查集 `data/validation/advanced_check.tsv`（119 词）与 `polysemy_collocation.tsv`（50 词），由 `scripts/validate_advanced.py` 输出 `reports/v1.11/advanced_check.json`，并写入 `tests/test_v17.py` 回归验收。

> **v1.10 高阶人文补漏说明**：在 15,001 词基础上新增 `data/lexicon_src/part35.txt` 的 276 个高阶人文/学术抽象词（如 arbiter、bellicose、brevity、ebullient、fastidious、inexorable、perspicacious、proclivity、sagacious、serendipity、surreptitious、verisimilitude 等），使内部 509 个专八/GRE 级高阶人文词抽样命中率从 46% 提升到 100%。这批词只按英语词汇事实与学习价值筛选，**不是官方专八词表**，也不表示专八考试能力已被验证；它补的是高阶文学/抽象词的词条覆盖缺口。

## 1. 当前规模与文件

| 文件 | 内容 |
|---|---|
| `data/lexicon_src/part1.txt` … `part36.txt` | 原创候选词源（按主题/字母自拟，每行一个纯字母词；part22 为形态派生候选，part23–35 为分领域人工增补，part35–36 为高阶人文/学术词） |
| `data/cijie_lexicon.tsv` | 生成的分级词库：**15,312 词**（去重后；基础 3,036 + 增补 12,276） |
| `src/cijie/data/cijie_lexicon.tsv` | 随包分发的副本（与根 `data/` 同步） |
| `reports/lexicon_v1/summary.json` | 覆盖率、阶段分布、置信度分布、许可说明等汇总 |
| `reports/lexicon_v1/review_queue.tsv` | 800 条优先人工复核队列（按风险优先级排序，附原因） |
| `scripts/build_lexicon.py` | 可复现构建脚本 |
| `scripts/make_lexicon_review_queue.py` | 从词库生成人工复核队列 |
| `scripts/validate_advanced.py` | 运行高阶学术/文学词与熟词僻义/搭配检查集 |
| `scripts/audit_ipa.py` | 审计音标覆盖率、来源与结构 |
| `data/validation/advanced_check.tsv` | 119 个独立原创高阶检查词（学术 59 + 文学 60） |
| `data/validation/polysemy_collocation.tsv` | 50 个熟词僻义/高频搭配检查词 |
| `src/cijie/pos_lexicon.py` | 原创编排的常见词词性白名单（修正形态规则误判） |
| `src/cijie/pos_extra.py` | 原创补充首要词性表（覆盖低置信度词，并修正高阶词误判） |
| `src/cijie/register_extra.py` | 高阶词 formal/academic 语域人工归类（312 词） |
| `src/cijie/semantics_extra.py` | 高阶词具象度与语义不透明性标注层（312 词，AI 辅助审阅） |
| `reports/v1.13/` | v1.13 音标审计与高阶检查报告（历史） |
| `reports/v1.14/` | v1.14 GAI 学段摘要、许可审计、音标/高阶检查与 G1 示例资料 |
| `reports/v1.4/diagnostics.json` | 算法诊断（词库评分使用 CGF-1.4 默认参数） |

> 选词说明：15,312 个词条由本项目按通用英语主题与学术层级自拟/派生并人工筛选（`original_curated_v1`；part1–5 为基础 3,036 词，part6–16 为日常与学术增补，part17–21 为职业、地理、科学、医学、法律、艺术、体育、军事与高阶学术词，part22–36 为形态派生候选、分领域补充与高阶学术/文学词，专名/品牌/非规范派生词已剔除）。**没有从任何教材单元词表、词典、考试大纲或商业词库复制**。`wordfreq==3.1.1` 只提供每词的数值词频（zipf）特征，不参与选词。

## 2. 字段

| 列 | 说明 |
|---|---|
| `word` | 单词（小写纯字母） |
| `ipa` | IPA 标注；优先 CMUdict/`eng-to-ipa`，英式变体复用 CMU，其余用 eSpeak NG 生成；当前无空值 |
| `ipa_source` | IPA 来源：`cmudict_ipa`、`cmudict_spelling_variant` 或 `espeak_ng_ipa`（eSpeak 为机器 G2P，非 CMU，未逐词人工听审）；`affix_composed_approx` 仅作回退 |
| `pos` | 自动词性候选；原创白名单/补充表优先，无法判断时留空（弃权） |
| `register` | 自动语域候选（保守规则）；证据不足时留空 |
| `concreteness` | 自动具象度候选（1–5）；无法判断时留空 |
| `opacity` | 语义不透明性；仅 312 个高阶词由 `semantics_extra.py` 提供，其余词留空弃权 |
| `zipf` | wordfreq 3.1.1 词频（zipf 标度） |
| `stage_code` / `stage_name_zh` / `stage_name_en` | CGF-1.4 balanced 画像输出阶段 S1–S6 |
| `cji` | 词阶指数 0–100 |
| `cji_low` / `cji_high` | Monte Carlo 敏感性区间（300 次抽样，seed=42，输入测量误差） |
| `stage_probability` | 校准后各阶概率（温度 2.0 + 均匀混合 0.15，默认锚点参数） |
| `probability_model` | `temperature_uniform_calibrated` |
| `confidence` / `evidence_ratio` | 证据充分度与置信度 |
| `auto_annotated` | 实际由自动标注补齐的维度 |
| `profile` | `balanced` |
| `source` | `original_curated_v1` |
| `review_status` | `auto_assisted_unreviewed`（15,000 词）或 `curated_overrides_unreviewed`（312 个高阶词，AI 辅助整理但未人工复核） |
| `gai` / `gai_ease` / `gai_missing` | GAI-1.1 学段适配指数（0–100）、可教性代理值、缺失输入字段 |
| `grade_band` / `grade_band_zh` / `grade_band_en` / `grade_span` | 原创默认配额 G1–G7 学段建议（不是官方课标对应） |
| `grade_rank` | 按「内容敏感性后置 → GAI 升序 → zipf 降序 → 单词升序」得到的全库排名 |
| `l2_zh_load` | 中文母语者英语发音/拼写迁移负荷（0–100，辅助列，不进入 CJI） |
| `theme` | 原创主题标签（22 个主题种子 + 屈折/复合启发式）；未命中为 `general` |
| `content_flag` | `none` / `medium` / `high` 内容敏感性标记；medium/high 默认后置，不删除 |
| `lemma_id` | 轻量词形还原后的词元（如 `children→child`、`running→run`） |

## 3. 覆盖率与分布（v1.15，300 次抽样 MC；构建报告）

- 词数：**15,312**（基础 3,036 + 增补 12,276；跨文件重复候选 10,817 条已由脚本去除，重复候选不计入词库）
- 学段分布（GAI-1.1 默认配额）：G1 400、G2 800、G3 1,100、G4 1,800、G5 2,400、G6 3,500、G7 5,312
- GAI 范围：17.2–89.2（均值 59.51）；中文母语迁移负荷均值 26.49
- 内容敏感性：none 15,262、medium 18、high 32（默认后置到较高学段，不删除）
- 主题标签：general 13,118 + 22 个原创主题种子/启发式共 2,194 词（14.3%，非完整分类）
- 原创内容种子：157 个核心词中文释义/例句、32 条多义项、30 条短语；独立存放于 `data/cijie_core_content.tsv` 与 `data/cijie_senses_phrases.tsv`，不改变主词库的自动标注状态。
- IPA 覆盖：**100.00%**（CMUdict 直接 14,171 词 + 英式拼写归一化复用 CMU 37 词 + eSpeak NG 1,104 词；词缀近似回退 0 词）
- 词性覆盖：**95.13%**（原创常见词白名单 + 补充/修正词性表 + 形态规则；746 个词仍弃权）
- 自动语域覆盖：**49.83%**（保守弃权 + 312 个高阶词归类 formal/academic）
- 具象度覆盖：**95.01%**
- 不透明性覆盖：**2.04%**（312 个高阶词）
- 阶段分布：S1 288、S2 1,941、S3 4,903、S4 2,438、S5 1,871、S6 3,871
- 置信度：高 312、中 15,000、低 0（这是「证据覆盖率」而非准确率；高置信度为 312 个 curated 高阶词，均标注 `curated_overrides_unreviewed`）
- 平均 CJI 58.92（范围 17.0–92.1），平均 evidence_ratio 0.7890

> 与 v1.12 对比：修复 eSpeak 音标归一化后 IPA 仍为 100%；新增 312 个高阶词语义标注与 opacity 列；X 维度缺失分项归一化使阶段分布上移（S6 2,723 → 3,871）。eSpeak 音标仍是机器 G2P，不宜直接当词典级音标；curated 字段是 AI 辅助整理，未逐词人工复核。

## 4. 构建与校验

```powershell
# 构建依赖（只用于生成词库）
pip install "wordfreq==3.1.1" eng-to-ipa

$env:PYTHONPATH = "src"
python scripts/build_lexicon.py `
  --src-dir data/lexicon_src `
  --out data/cijie_lexicon.tsv `
  --summary reports/lexicon_v1/summary.json `
  --samples 300 --seed 42

# 生成 800 条优先复核队列
python scripts/make_lexicon_review_queue.py `
  --input data/cijie_lexicon.tsv `
  --out reports/lexicon_v1/review_queue.tsv `
  --limit 800

# 结构、重复、取值、阶段校验
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json

# 重新给任意合法输入词表打分（示例）
python -m cijie batch data/cijie_lexicon.tsv --auto-annotate --use-wordfreq --out scored.csv
```

## 5. 已知局限（必须诚实披露）

1. **自动标注不是词典释义**：`pos` 由「原创常见词词性白名单 + 补充/修正词性表 + 形态规则」给出，v1.13 覆盖 95.13%；每个词只保留一个首要词性，多词性词仍可能不符合具体语境；`register` 以保守启发式 + 312 个高阶词归类为主（覆盖 49.83%），`concreteness` 是粗估（1–5）。锚点自动词性准确率 100% 是开发集拟合结果，**不能当作独立验证准确率**；留出集自动精确命中 53.3%、相邻 88.3%。当前 15,000 词为 `auto_assisted_unreviewed`，312 个高阶词为 `curated_overrides_unreviewed`。
2. **音标全覆不等于全部人工核准**：1,104 个 `espeak_ng_ipa` 音标由 G2P 生成、未逐词人工听审，元音/重音记法可能与 CMU 有差异；v1.13 修复了成音节辅音与喉塞音归一化 bug，但不宣称词典级精校；746 个词词性仍弃权。`evidence_ratio` 只衡量字段覆盖与来源可靠性，不衡量标签正确率，低置信度清零不等于全部标签已人工确认。
3. **阶段分布向 S3–S6 扩展，但仍非全量词典**：15,312 词覆盖了基石词与大量中高级学术/专业词，但英语全部词条远不止此；本词库定位是「常用 + 中高级学术核心 + 入门专业词」，不是《牛津英语词典》式全量收录。
4. **词条数不等于词族数**：本词库以 headword/词条计数，而词汇覆盖率研究常以 word family 计数；15,312 词条大致对应 7,000–9,000 个词族，因此对外引用时不能把它直接等同于「1.5 万个词族」。
5. **词库不是教材同步词表**：不包含任何教材版本、单元顺序或课标对应；`stage` 是 CGF 算法输出，不是官方学段。
6. **尚未外部验证**：独立评分者与真实学习者 Rasch 数据仍缺；本词库只能作为「可复现的自动预标注基础词库」。
7. **复核队列只排优先级**：`review_queue.tsv` 按「置信度、词频、字段弃权、短词、易误判词尾、边界距离」排序，不表示排名靠后的词已经正确。

## 6. 版权与许可

- **选词框架与词表数据**：本项目原创整理，按 `CiJie-Original-Content-1.0` 发布（作者保留版权，允许含商业用途的使用并须署名；作者本人用于自己的小程序与商业产品不受限制）。
- **IPA 标注**：由 CMU Pronouncing Dictionary（Carnegie Mellon University，BSD-style 许可）生成的发音事实转写；在此致谢 CMU。1,104 个 CMU 未收录词由 build-time eSpeak NG 音素化生成，标注 `ipa_source=espeak_ng_ipa`；具体第三方提示见 `docs/PROVENANCE.md`。`eng-to-ipa`、`piper-tts` 仅作为构建工具，不随本仓库分发。
- **词频**：`wordfreq==3.1.1`（Apache-2.0）仅用于数值特征 `zipf`，不随仓库分发原始数据。
- **不含任何教材词表、词典释义、考试大纲或商业词库内容**；例句字段不在本轻量词库内，避免引入额外文本版权风险。

## 7. 下一步建议

1. **先做人工复核**：`reports/lexicon_v1/review_queue.tsv` 已按风险排出 800 条优先队列；从第 1 名开始逐词核对 `pos / register / concreteness / stage_code`，复核后将词条标记为 `manual_reviewed`（不要整表直接改成已复核）。
2. **人工复核剩余缺口**：优先按 `review_queue.tsv` 核对 1,104 个 eSpeak 音标词、37 个拼写变体音标词、746 个词性弃权词，以及高阶检查集中低于预期阶段的 1 个词（*pariah*）；不要用教材词表补。
3. **若继续向 1.8 万–2 万扩展**：建议作为独立的「扩展包」而非改动基石词库，优先收入真实学习/学术语料中高频出现但当前缺失的词条，并同步扩充词性白名单与复核队列。
4. 用 `scripts/make_rating_sheets.py` 抽取 300 词做独立评分者盲评，检查自动阶段与人类判断的一致性；在此之前不宣称词库已达到产品级效度。