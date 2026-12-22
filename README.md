# 词阶 CiJie · 六维六阶词汇难度分级算法

**CiJie Grading Framework（CGF-1.0）** 是一套独立原创的英文词汇难度分级算法：输入单词（可选附带音标、词频、词性、语域、具象度），输出 0–100 的**词阶指数 CJI**、六阶认知阶段（S1–S6）以及可逐项审计的六维分解。

它的目标很明确：**让词库/单词表分级不再依赖任何教材目录、词典释义或商业词表**——算法、规范、锚点词表与示例文本全部原创，版权清晰；处理你自己的合法词表时，只做数学计算，不复制不分发输入数据。

## 为什么是「六维六阶」

- **不是单看词频**：*happy* 很常见，但对初学者并不比 *rabbit* 更容易拼读和理解；*environment* 与 *ambiguous* 长度相近，难度却不在一个层面。
- **六维证据**：频率与接触度、语音负荷、正字法负荷、形态负荷、语义抽象度、句法-语用负荷。
- **证据可插拔**：有 IPA/标注/词频就用，没有就自动降级并在可用维度上重新归一化权重；输出「证据充分度」与「置信度」，不假装确定。
- **瓶颈修正**：最吃力的那个维度会通过「木桶项」抬高整体难度，避免被其他容易维度稀释。
- **可校准**：阶段边界由 150 词原创锚点按公开规则冻结；提供 CLI 与 Bradley–Terry 工具，用你自己的标注重新校准。
- **可解释**：每个分数都能追溯到特征（字母数、辅音丛、词缀、具象度……），适合教学、审核与二次开发。

## 六阶体系

| 词阶 | 名称 | CJI 区间 | 认知特征 | 参考学段（非官方对应） |
|---|---|---|---|---|
| S1 | 萌发阶 Emergent | 0 – 26.7 | 高频、具象、口语直指 | 启蒙与小学低段 |
| S2 | 具象阶 Concrete | 26.7 – 41.4 | 生活场景、具体名词与常用形容词 | 小学中段 |
| S3 | 情境阶 Situational | 41.4 – 56.0 | 校园与日常情境、多音节词增多 | 小学高段至初一 |
| S4 | 结构阶 Structural | 56.0 – 63.0 | 派生词干活跃、需要句法结构意识 | 初中至高一 |
| S5 | 概念阶 Conceptual | 63.0 – 70.8 | 抽象概念、学术语域、低频 | 高中至大学四级 |
| S6 | 学术阶 Academic | 70.8 – 100 | 高形态负荷、高度抽象、学术书面 | 大学进阶与学术阅读 |

## 六维模型与聚合

| 维度 | 名称 | 依赖输入 | 默认权重 | 说明 |
|---|---|---|---|---|
| F | 频率与接触度 | `zipf` | 0.20 | 词频越低分越高 |
| P | 语音负荷 | `ipa`（缺失时拼写估计） | 0.12 | 音节数、辅音丛、标记性音素、重音后移 |
| O | 正字法负荷 | 单词拼写 | 0.15 | 长度、稀有字母、叠字母、不发音模式、标点 |
| M | 形态负荷 | 单词拼写 | 0.13 | 屈折与派生词缀的透明可分解度 |
| C | 语义抽象度 | `concreteness` | 0.15 | 具象度 1–5 反向换算 |
| X | 句法-语用负荷 | `pos` / `register` / `opacity` | 0.25 | 词性、语域、语义不透明性 |

在可用维度集合 \(\mathcal{A}\) 上：

\[
A=\frac{\sum_{k\in\mathcal{A}} w_k d_k}{\sum_{k\in\mathcal{A}} w_k},\qquad
B=\max_{k\in\mathcal{A}} d_k,\qquad
\text{CJI}=100\cdot\left[(1-\lambda)A+\lambda B\right],\quad \lambda=0.25
\]

完整公式、规则的边界条件与设计论证见 [`docs/ALGORITHM.md`](docs/ALGORITHM.md)。

## 锚点基准表现

150 个原创锚点单词（每阶 25 个，含原创音标、标注与例句），冻结边界 `[26.7, 41.4, 56.0, 63.0, 70.8]`：

| 证据配置 | 可用维度 | Spearman ρ | 精确命中 | 相邻阶以内 |
|---|---|---|---|---|
| 六维完整（IPA + 标注 + wordfreq 词频） | F P O M C X | **0.942** | **72.0%** | **97.3%** |
| 五维（无词频，纯本地零依赖） | P O M C X | 0.928 | 62.0% | 94.0% |

> 权重与边界均在同一份锚点上确定，以上属于**样本内**结果，不代表外部泛化精度；详细分布、混淆矩阵、消融与重新校准方法见 [`docs/CALIBRATION.md`](docs/CALIBRATION.md)。

## 快速开始

要求 Python 3.9+，**核心功能零第三方依赖**（仅标准库）。`wordfreq` 为可选的词频适配器。

```powershell
# 在仓库根目录直接运行（无需安装）
$env:PYTHONPATH = "src"

# 1) 单词语法解释（零标注基线）
python -m cijie score cat

# 2) 带完整证据打分（示例）
python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1 --zipf 3.57

# 3) 查看 JSON 输出
python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1 --json

# 4) 锚点基准与演示
python -m cijie benchmark
python -m cijie demo

# 5) 运行 45 项单元测试
python -m unittest discover -s tests
```

也可安装为命令行工具（可选）：

```powershell
pip install -e .
cijie score cat
```

## 批量给你的词库打分

输入支持 `.txt`（每行一个单词）、`.csv` 与 `.tsv`。除 `word` 外，下列列均为可选且能自动识别：`ipa, zipf, pos, register, concreteness, opacity`。

```powershell
# 仅有单词的清单：零标注基线（置信度「低」，适合初筛/排序）
python -m cijie batch words.txt --out scored.csv

# 用 wordfreq 自动补词频（需 pip install wordfreq，建议用于没有标注的词库）
python -m cijie batch words.csv --out scored.csv --use-wordfreq

# 带标注列的 CSV：自动逐列使用（见 examples/sample_words.csv）
python -m cijie batch examples/sample_words.csv --out sample_scored.csv --use-wordfreq
```

输出在原始列后追加：

`cji, stage_code, stage_name_zh, evidence_ratio, confidence, score_F, score_P, score_O, score_M, score_C, score_X, error`

**没有标注数据怎么办？**

1. 词频：`pip install wordfreq` 后加 `--use-wordfreq`；或用自有合法语料 `python -m cijie corpus my_texts/*.txt --out freq.tsv` 生成自己的 `zipf` 列再合并进词表。
2. 语义/语域：可批量补充 `pos / register / concreteness` 三列，或只补充部分词、其余行自动降级计算。
3. IPA：有最好；没有则由拼写规则估计，输出中 `score_P` 仍可用但证据强度较低。

## 用自己的标准重新校准

```powershell
# 标签法：CSV/TSV 至少含 word 与 expect_stage（或 stage，取值 1-6 或 S1-S6）
python -m cijie calibrate my_labels.tsv --use-wordfreq --out my_boundaries.json

# 复算默认锚点边界（应输出 [26.7, 41.4, 56.0, 63.0, 70.8]）
python -m cijie calibrate data/anchor_lexicon.tsv --use-wordfreq
```

成对比较（哪个词更难）可用 `cijie.calibration.fit_bradley_terry` 拟合 Bradley–Terry 模型，配合 Spearman 相关检验或校准，详见 [`docs/CALIBRATION.md`](docs/CALIBRATION.md)。

## 作为 Python 库使用

```python
from cijie import analyze

res = analyze(
    "ambiguous",
    ipa="æmˈbɪɡjuəs",
    zipf=3.57,
    pos="adj",
    register="formal",
    concreteness=1,
    opacity=0.3,
)
print(res["cji"], res["stage"]["name_zh"])          # 71.9 学术阶
print(res["dimensions"]["C"]["score"])              # 1.0
print(res["aggregation"]["bottleneck_dimension"])   # C
```

## 仓库结构

```text
cijie-grading/
├── README.md                    本文件
├── LICENSE                      MIT（代码）
├── LICENSE-DOCS.md              CC BY-NC-SA 4.0（文档/锚点数据）
├── pyproject.toml               打包与 cijie 命令行入口
├── src/cijie/
│   ├── orthography.py           维度 O：正字法负荷
│   ├── phonology.py             维度 P：语音负荷（IPA / 拼写估计）
│   ├── morphology.py            维度 M：形态负荷
│   ├── scoring.py               六维、权重、F/C/X 合成与聚合
│   ├── stages.py                六阶与冻结边界
│   ├── lexicon.py               锚点词表加载
│   ├── corpus.py                自有语料词频（zipf）估计
│   ├── calibration.py           Spearman / 阈值校准 / Bradley–Terry
│   ├── benchmark.py             锚点基准评估
│   └── cli.py                   命令行工具
├── data/anchor_lexicon.tsv      150 词原创锚点词表（含原创例句）
├── docs/
│   ├── ALGORITHM.md             算法规范与公式
│   ├── CALIBRATION.md           校准方法与基准报告
│   └── COPYRIGHT.md             版权与合规白皮书
├── examples/                    原创示例文本、示例词表
├── tests/                       45 项单元测试（纯标准库）
└── .github/workflows/ci.yml     GitHub Actions（Python 3.9 / 3.11 / 3.13）
```

## 版权与合规

- **算法、代码、规范、锚点词表、例句与示例文本均为原创**；仓库不含任何教材词表/目录/课文/角色名、词典释义或考纲原文。
- 代码：MIT；文档与锚点数据：CC BY-NC-SA 4.0；**商业授权请联系作者**。
- 你输入词表的权利状态不因使用本算法而改变；请自行确保其来源合法。详见 [`docs/COPYRIGHT.md`](docs/COPYRIGHT.md)。

## 局限

一维分数无法穷尽多义词、词形变化、短语与习语；形态切分与拼写语音估计为启发式代理；词频随语料领域而变；当前锚点规模为 150 词，属于可复现的 v1.0 初版，权重与边界仍需在独立数据上外部验证。

## 引用

```bibtex
@software{cijie2026,
  title  = {词阶 CiJie: 六维六阶词汇难度分级算法 (CGF-1.0)},
  author = {goodfineday},
  year   = {2026},
  url    = {https://github.com/goodfineday/cijie-grading}
}
```

## 联系与商业授权

GitHub：[@goodfineday](https://github.com/goodfineday) · 商业使用或合作请通过 GitHub Issue / 主页联系方式取得书面授权。