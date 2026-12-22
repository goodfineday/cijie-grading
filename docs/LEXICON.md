# 分级词库 v1（轻量自动标注版）

**状态：v1 基础词库已生成，可复现、可校验；但仍是自动标注辅助版，尚未经过逐词人工复核或外部独立评分者验证。**

## 1. 当前规模与文件

| 文件 | 内容 |
|---|---|
| `data/lexicon_src/part1.txt` … `part5.txt` | 原创候选词源（按字母顺序自拟，每行一个词，`a–z` 纯字母） |
| `data/cijie_lexicon.tsv` | 生成的分级词库：**3,036 词**（去重后；目标 3000，实际 3036） |
| `src/cijie/data/cijie_lexicon.tsv` | 随包分发的副本（与根 `data/` 同步） |
| `reports/lexicon_v1/summary.json` | 覆盖率、阶段分布、置信度分布、许可说明等汇总 |
| `scripts/build_lexicon.py` | 可复现构建脚本 |
| `reports/v1.4/diagnostics.json` | 算法诊断（词库评分使用 CGF-1.4 默认参数） |

> 选词说明：3,036 个词由本项目按通用英语常用词自拟（`original_curated_v1`），**没有从任何教材单元词表、词典、考试大纲或商业词库复制**。`wordfreq==3.1.1` 只提供每词的数值词频（zipf）特征，不参与选词。

## 2. 字段

| 列 | 说明 |
|---|---|
| `word` | 单词（小写纯字母） |
| `ipa` | IPA 标注；由 CMUdict 经 `eng-to-ipa` 转为 IPA，未收录时留空 |
| `ipa_source` | 非空 IPA 的来源标记 `cmudict_ipa` |
| `pos` | 自动词性候选；无法判断时留空（弃权） |
| `register` | 自动语域候选（保守规则）；证据不足时留空 |
| `concreteness` | 自动具象度候选（1–5）；无法判断时留空 |
| `opacity` | 语义不透明性；当前自动标注无法可靠估计，**留空弃权** |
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
| `review_status` | `auto_assisted_unreviewed`（尚未逐词人工复核） |

## 3. 覆盖率与分布（300 词抽样 MC；构建报告）

- 词数：**3,036**
- IPA 覆盖：**100%**（CMUdict 全部命中）
- 自动词性覆盖：87.1%；自动语域覆盖：68.0%；自动具象度覆盖：87.1%
- 阶段分布：S1 491、S2 1292、S3 907、S4 233、S5 105、S6 8
- 置信度：中 2,886、低 150、高 0（没有 IPA + 人工标注时，证据充分度按公式自然落在「中/低」）
- 平均 CJI 40.76（范围 15.6–76.8）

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

# 结构、重复、取值、阶段校验
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json

# 重新给任意合法输入词表打分（示例）
python -m cijie batch data/cijie_lexicon.tsv --auto-annotate --use-wordfreq --out scored.csv
```

## 5. 已知局限（必须诚实披露）

1. **自动标注不是词典释义**：`pos / register / concreteness` 是启发式候选，锚点自动词性准确率约 70%、语域覆盖内准确率约 69.9%、具象度 MAE 约 1.03；存在明显误判（如部分短词被默认为名词、`garden` 可能被误判为动词）。当前 `review_status` 全部为 `auto_assisted_unreviewed`。
2. **证据充分度以「中」为主**：因为使用自动标注而不是人工标注，`evidence_ratio` 平均值约 0.77，没有高置信度词条；`cji_low/high` 反映的是这种测量不确定性。
3. **阶段分布偏向基础词**：常用词库天然集中在 S1–S3，S6 仅 8 词；如果要覆盖学术阅读，需要另建「进阶/学术补充词表」，不要误称本词库覆盖全学段。
4. **词库不是教材同步词表**：不包含任何教材版本、单元顺序或课标对应；`stage` 是 CGF 算法输出，不是官方学段。
5. **尚未外部验证**：独立评分者与真实学习者 Rasch 数据仍缺；本词库只能作为「可复现的自动预标注基础词库 v1」。

## 6. 版权与许可

- **选词框架与词表数据**：本项目原创整理，按 `CC-BY-NC-SA-4.0` 发布；商业使用需书面授权。
- **IPA 标注**：由 CMU Pronouncing Dictionary（Carnegie Mellon University，BSD-style / 非商业限制宽松许可）生成的发音事实转写；在此致谢 CMU。`eng-to-ipa` 仅作为构建工具，不随本仓库分发。
- **词频**：`wordfreq==3.1.1`（Apache-2.0）仅用于数值特征 `zipf`，不随仓库分发原始数据。
- **不含任何教材词表、词典释义、考试大纲或商业词库内容**；例句字段不在本轻量词库内，避免引入额外文本版权风险。

## 7. 下一步建议

1. 按当前词库生成一份「人工复核队列」：优先复核高频且自动标注可能出错的词（短词、`-en/-er/-ing` 结尾、多词性词），把复核后的词条写入 `review_status=manual_reviewed`。
2. 若要覆盖 S4–S6 学术阅读，新增一份原创进阶词源（约 500–1000 词），单独质检，不要用教材词表补。
3. 用 `scripts/make_rating_sheets.py` 抽取 300 词做独立评分者盲评，检查自动阶段与人类判断的一致性；在此之前不宣称词库已达到产品级效度。