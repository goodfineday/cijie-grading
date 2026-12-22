# 词阶 CiJie v1.17.0 发布报告：词库深审与质量收口

- 发布日期：2026-12-22
- 包版本：`1.17.0`
- 核心算法：`CGF-1.4`（六维公式冻结）｜学段对齐：`GAI-1.1`｜资料模板：`CGM-1.1`
- 词库规模：**15,745 词**（`data/cijie_lexicon.tsv`，并与 `src/cijie/data/cijie_lexicon.tsv` 同步）
- 原创核心内容：**678 条**（G1 400/400 全覆盖）
- 自动测试：**170 项全部通过**

## 1. 本轮解决的问题

| 问题（审计发现） | 处理 | 结果 |
|---|---|---|
| G1 大量词被启发式误标为名词（`ago/ahead/far/clean/cut/go` 等） | 新增 `pos_core_g1.py`，按原创释义/例句逐词核定 G1 400 词首要词性；修正 106 个抽象名词具象度 | 深度审计 `pos_mismatch=[]`、`pos_unmapped=[]` |
| `lemma_id` 盲目词干化，1,018 条错误（`always→alway`、`abacus→abacu`） | `lemma_id = word`，不再把表面词形当词元 | `lemma_id_equals_word_ratio=1.0` |
| 不规则动词/过去分词、`lying/laid` 遗漏；比较级/最高级未还原 | 扩充 `IRREGULAR_LEMMAS`；新增 `-er/-est/-ier/-iest` 规则候选（`higher/longer/earlier/bigger`） | 不规则词形探针 0 失败；高频 5k 覆盖 90.42%（原 88.15%） |
| 缺基础词与常用事实性名称（数字 10–90、序数、星期、月份、国籍/语言、国家/城市、节日、称谓、`thanks/oh` 等） | `part37.txt` 补 339 词、`part38.txt` 补 94 词；新建 `pos_supplement.py` 对 94 个补词与 38 个原低置信词显式核定词性 | 词库 15,745 词；G1 词性/释义/例句重新闭合 |
| G1 边界重排后部分新词无原创释义/例句 | 新增 `core_content_g1_plus.py` 原创条目，合并去重 | 原创核心 678 条，G1 `missing_core_content=[]` |
| `cod` 音标 `ˈsiˈoʊˈdi`、`tv` 被读成 television | 构建脚本新增 `MANUAL_IPA_OVERRIDES`：`cod → kɑd`、`tv → ˌtiˈvi` | IPA 100%，`cijie_rule_ipa=9` |
| 缺音节数/音素数 | 构建脚本追加 `syllable_count`、`phoneme_count` 两列 | 两列无空值 |
| `europe` 因后缀 `rope` 被错分到 `tools` | `themes.py` 新增 94 个事实性名称精确覆盖 | 主题覆盖 4,321/15,745（27.44%） |

## 2. 词库最终统计

- 词数：15,745；去重后无重复、无非法字符。
- 阶段：S1 181 / S2 2,183 / S3 5,089 / S4 2,459 / S5 1,922 / S6 3,911。
- 学段配额：G1 400 / G2 800 / G3 1,100 / G4 1,800 / G5 2,400 / G6 3,500 / G7 5,745。
- CJI 均值 58.77（17.0–92.1）；GAI 均值 59.36（17.2–89.2）；中文迁移负荷均值 26.42。
- IPA 覆盖 100%：CMU 14,601 + CMU 拼写变体 37 + Misaki 1,055 + 本项目形态规则 43 + 本项目手写例外 9；eSpeak 0。
- 覆盖率：词性 95.09%、语域 49.72%、具象度 94.82%、不透明性 1.98%（312 个高阶词）。
- 置信度：中 15,433 / 高 312；复核状态：`auto_assisted_unreviewed` 15,433 / `curated_overrides_unreviewed` 312（G1 400 词另做专项词性/释义/例句核定，但尚未整体改为 `manual_reviewed`）。
- 主题：general 11,424 + 41 个主题共 4,321（27.44%）。
- 内容敏感性：none 15,693 / medium 18 / high 34。
- 原创核心内容：678 条（G1 400/400 全覆盖）；多义项 32 条、短语 30 条。
- 原创文本：18 篇 G1–G6（短文/对话/听力脚本），见 `reports/v1.17/passages/`。
- G1–G4 定向复核队列：600 条，见 `reports/v1.17/review_queue_g1_g4.tsv`。

## 3. 深度审计结果（`reports/v1.17/deep_audit.json`）

- G1（400 词）：`missing_core_content=[]`、`pos_mismatch=[]`、`pos_unmapped=[]`。
- `lemma_id == word` 比例：1.0（0 条不一致）。
- 不规则词形探针：0 失败（覆盖 `forgot/shown/stuck/beaten/dealt/lit/hung/torn/fled/shook/struck/swept/burnt/dug/bred/proven/lying/laid` 等与规则比较级/最高级）。
- 元数据空值：`pos` 773、`register` 7,916、`concreteness` 816、`opacity` 15,433、`theme` 0、`ipa` 0、`syllable_count` 0、`phoneme_count` 0。
- 多主重音：115 词（CMU 复合词双主重音等，保留原始标注并在审计中披露，未强行改写）。
- 高频还原覆盖：
  - Top 5,000（alpha 4,885）：覆盖 4,417（90.42%），缺 468；
  - Top 10,000（alpha 9,816）：覆盖 8,325（84.81%），缺 1,491。
  - 缺口样本以人名/地名等专名、缩写、脏话、`gonna/wanna/gotta` 类口语缩合为主，属于有原则排除；不代表“覆盖所有英文文本”。

## 4. 验收与复跑

- `python -m unittest discover -s tests`：**170 项全部通过**。
- `python scripts/check_baseline.py`：全部基线检查通过。
- `python scripts/audit_ipa.py`：IPA 覆盖 1.0，`missing_ipa=0`，`bad_source_words=[]`，`bad_char_words=[]`，`no_vowel_words=[]`。
- `python scripts/validate_advanced.py`：高阶检查集/熟词僻义集回归通过。
- `python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json`：`errors=[]`；仅保留“各阶样本数不均衡”提示性警告。
- `python -m cijie license-audit data/cijie_lexicon.tsv --json`：`errors=[]`；提示 15,745 词为未复核状态。
- `python -m cijie external-validation ... --out reports/v1.17`：匹配 1,740/1,835（94.8%）；CJI vs L2 AoA Spearman **0.4690**（95% CI 0.4286–0.5033），GAI **0.4758**（95% CI 0.4355–0.5096），方向自检 −0.8242；阶段均值 `stage_means_strictly_increasing=False`（S6 14.45 略低于 S5 14.48），学段均值 `grade_means_strictly_increasing=True`。

## 5. 仍需诚实保留的边界

1. **仍是预标注词库，不是人工词典**：词性 95.09%、语域 49.72%、具象度 94.82%，G2–G7 未全量人工复核；每个词仅给一个首要词性，多词性词可能不符合具体语境。
2. **原创释义/例句不是全库释义**：678 条覆盖 G1 全部 400 词与部分高频词；G2–G7 其余词不编造释义，需教师按合法来源补充。
3. **主题标签是种子启发式**：覆盖 27.44%，仍可能错分；41 个主题不等于完整语义分类器。
4. **音标/词形仍是机器或规则预标注**：115 个多主重音词保留原始标注；52 个自研规则音标词未逐词母语者听审；词形还原不能替代完整形态句法分析。
5. **外部效标只是方向性相关**：与 L2 AoA 相关 0.4690 属中等正相关，不是课程效度、不是教师盲评、不是真实学生试测；S6 均值小幅回落已如实披露。
6. **高频文本覆盖有口径边界**：Top 5k 还原覆盖 90.42%，未覆盖的主要是专名/缩写/脏话/口语缩合，不应宣传为 100% 文本覆盖。
7. **法律风险不能由工程审计“绝对担保”**：本项目已做到许可链清晰——代码 MIT、原创内容 `CiJie-Original-Content-1.0`（可商用、需署名，作者自用不受限）、无 GPL/AGPL/NC/SA、未分发第三方原始词典或 `Table_1.xlsx`、保留 CMU/Misaki/wordfreq/Wang & Chen 署名。但“零法律风险”不是工程可保证的事实；正式商业发布前请按 `docs/PROVENANCE.md` 清单由律师复核第三方许可原文与署名位置。

## 6. 主要交付物

- 词库：`data/cijie_lexicon.tsv`（15,745 词，含 `syllable_count`/`phoneme_count`）、`src/cijie/data/cijie_lexicon.tsv`
- 原创核心内容：`data/cijie_core_content.tsv`（678 条）、`src/cijie/core_content_g1_plus.py`
- 审计与验证：`reports/v1.17/deep_audit.json`、`reports/v1.17/external_aoa_validation.json`、`reports/v1.17/review_queue_g1_g4.tsv`
- 原创文本：`reports/v1.17/passages/`（18 篇）
- 文档：`README.md`、`CHANGELOG.md`、`CITATION.cff`、`docs/LEXICON.md`、`docs/COPYRIGHT.md`、`docs/PROVENANCE.md`、`docs/ALGORITHM.md`、`docs/GRADE_ALIGNMENT.md`、`docs/MATERIALS.md`、`docs/EXTERNAL_VALIDATION.md`
