# 分级词库 v1（轻量自动标注版）

**状态：v1 基础词库已生成，可复现、可校验；v1.2 起扩充到 **6,021 词**（3,036 基础词 + 2,985 增补词，含日常主题词与进阶学术/科学词汇），并加入常见词词性白名单与人工复核队列。词库整体仍是自动辅助版，尚未经过逐词人工复核或外部独立评分者验证。**

## 1. 当前规模与文件

| 文件 | 内容 |
|---|---|
| `data/lexicon_src/part1.txt` … `part16.txt` | 原创候选词源（按主题/字母自拟，每行一个纯字母词） |
| `data/cijie_lexicon.tsv` | 生成的分级词库：**6,021 词**（去重后；基础上 3,036 + 增补 2,985） |
| `src/cijie/data/cijie_lexicon.tsv` | 随包分发的副本（与根 `data/` 同步） |
| `reports/lexicon_v1/summary.json` | 覆盖率、阶段分布、置信度分布、许可说明等汇总 |
| `reports/lexicon_v1/review_queue.tsv` | 600 条优先人工复核队列（按风险优先级排序，附原因） |
| `scripts/build_lexicon.py` | 可复现构建脚本 |
| `scripts/make_lexicon_review_queue.py` | 从词库生成人工复核队列 |
| `src/cijie/pos_lexicon.py` | 原创编排的常见词词性白名单（修正形态规则误判） |
| `reports/v1.4/diagnostics.json` | 算法诊断（词库评分使用 CGF-1.4 默认参数） |

> 选词说明：6,021 个词由本项目按通用英语主题与学术层级自拟（`original_curated_v1`；part1–5 为基础 3,036 词，part6–16 为 2,985 个增补词），**没有从任何教材单元词表、词典、考试大纲或商业词库复制**。`wordfreq==3.1.1` 只提供每词的数值词频（zipf）特征，不参与选词。增补词包含日常主题词（动植物、食物、衣物、家居、场所）与进阶学术/科学词汇，以改善 S4–S6 覆盖。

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

## 3. 覆盖率与分布（v1.2，300 次抽样 MC；构建报告）

- 词数：**6,021**（基础 3,036 + 增补 2,985；跨文件重复候选 2,997 条已由脚本去除，重复候选不计入词库）
- IPA 覆盖：**98.0%**（CMUdict 命中 5,903 词；118 个增补词无收录，保留弃权）
- 词性覆盖：**88.9%**（原创常见词白名单 + 形态规则；无法可靠判断时弃权）
- 自动语域覆盖：**51.5%**（保守弃权；增补词更偏中低频/专业，弃权比例上升）
- 具象度覆盖：**88.5%**
- 阶段分布：S1 309、S2 1,564、S3 2,238、S4 876、S5 673、S6 361
- 置信度：中 5,558、低 463（这是「证据覆盖率」而非准确率；低置信度主要来自缺 IPA/词性弃权）
- 平均 CJI 49.91（范围 16.8–85.2），平均 evidence_ratio 0.7639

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

# 生成 600 条优先复核队列
python scripts/make_lexicon_review_queue.py `
  --input data/cijie_lexicon.tsv `
  --out reports/lexicon_v1/review_queue.tsv `
  --limit 600

# 结构、重复、取值、阶段校验
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json

# 重新给任意合法输入词表打分（示例）
python -m cijie batch data/cijie_lexicon.tsv --auto-annotate --use-wordfreq --out scored.csv
```

## 5. 已知局限（必须诚实披露）

1. **自动标注不是词典释义**：`pos` 现由「原创常见词词性白名单 + 形态规则」给出，基础 3,036 词覆盖 100%，扩充后整体 88.9%；每个词只保留一个首要词性，多词性词仍可能不符合具体语境；`register` 仍是保守启发式（覆盖 51.5%），`concreteness` 是粗估（1–5）。锚点自动词性准确率 100% 是开发集拟合结果（白名单包含锚点常见词），**不能当作独立验证准确率**；留出集自动精确命中 41.7%、相邻 86.7%。当前 `review_status` 全部为 `auto_assisted_unreviewed`。
2. **增补词带来新的覆盖缺口**：2,985 个增补词中很多没有进入词性白名单，且 118 个词在 CMUdict 中无 IPA；因此整体置信度下降为 5,558 中 / 463 低。`evidence_ratio` 只衡量字段覆盖与来源可靠性，不衡量标签正确率。
3. **阶段分布仍偏基础与中级**：S1–S3 仍占 68.3%，S6 361 词（6.0%），比 v1.1 的 8 词明显改善，但仍不等于覆盖全部学术词汇。
4. **词库不是教材同步词表**：不包含任何教材版本、单元顺序或课标对应；`stage` 是 CGF 算法输出，不是官方学段。
5. **尚未外部验证**：独立评分者与真实学习者 Rasch 数据仍缺；本词库只能作为「可复现的自动预标注基础词库」。
6. **复核队列只排优先级**：`review_queue.tsv` 按「置信度、词频、字段弃权、短词、易误判词尾、边界距离」排序，不表示排名靠后的词已经正确。

## 6. 版权与许可

- **选词框架与词表数据**：本项目原创整理，按 `CC-BY-NC-SA-4.0` 发布；商业使用需书面授权。
- **IPA 标注**：由 CMU Pronouncing Dictionary（Carnegie Mellon University，BSD-style / 非商业限制宽松许可）生成的发音事实转写；在此致谢 CMU。`eng-to-ipa` 仅作为构建工具，不随本仓库分发。
- **词频**：`wordfreq==3.1.1`（Apache-2.0）仅用于数值特征 `zipf`，不随仓库分发原始数据。
- **不含任何教材词表、词典释义、考试大纲或商业词库内容**；例句字段不在本轻量词库内，避免引入额外文本版权风险。

## 7. 下一步建议

1. **先做人工复核**：`reports/lexicon_v1/review_queue.tsv` 已按风险排出 600 条优先队列；从第 1 名开始逐词核对 `pos / register / concreteness / stage_code`，复核后将词条标记为 `manual_reviewed`（不要整表直接改成已复核）。
2. **继续补高级词与补标注**：优先为 118 个缺 IPA 词和 463 个低置信度词做人工音标/词性核对，再按主题补齐学术词；不要用教材词表补。
3. 用 `scripts/make_rating_sheets.py` 抽取 300 词做独立评分者盲评，检查自动阶段与人类判断的一致性；在此之前不宣称词库已达到产品级效度。