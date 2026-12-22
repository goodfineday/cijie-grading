# 词阶 CiJie · 六维六阶词汇难度分级算法

**CiJie Grading Framework（CGF-1.1）** 是一套独立原创的英文词汇难度分级算法：输入单词（可选附带音标、词频、词性、语域、具象度），输出 0–100 的**词阶指数 CJI**、六阶认知阶段（S1–S6）以及可逐项审计的六维分解。

它的目标很明确：**让词库/单词表分级不再依赖任何教材目录、词典释义或商业词表**——算法、规范、锚点词表与示例文本全部原创，版权清晰；处理你自己的合法词表时，只做数学计算，不复制不分发输入数据。

> **v1.1 升级要点**：证据可靠性折减、边界与权重再校准、自动标注器（低可靠性折减）、接收/产出学习画像、分层交叉验证与 Bootstrap 置信区间、纯 Python 岭回归与 Rasch 1PL 工具、60 词盲测留出集。

## 为什么是「六维六阶」

- **不是单看词频**：*happy* 很常见，但对初学者并不比 *rabbit* 更容易拼读和理解；*environment* 与 *ambiguous* 长度相近，难度却不在一个层面。
- **六维证据**：频率与接触度、语音负荷、正字法负荷、形态负荷、语义抽象度、句法-语用负荷。
- **证据可插拔，可靠性有折扣**：有 IPA/标注/词频就用；没有 IPA 时拼写估计的语音负荷、没有标注时的自动标注，都按较低可靠性折减有效权重，并在可用维度上重新归一化。输出「证据充分度」与「置信度」，不假装确定。
- **瓶颈修正**：最吃力的那个维度会通过「木桶项」抬高整体难度，避免被其他容易维度稀释。
- **可验证**：150 词原创锚点用于开发校准，另设 60 词留出集只评一次；提供 5 折交叉验证、Bootstrap 置信区间、岭回归权重对照与 Rasch 1PL 心理测量工具。

## 六阶体系（默认 balanced 画像）

| 词阶 | 名称 | CJI 区间 | 认知特征 | 参考学段（非官方对应） |
|---|---|---|---|---|
| S1 | 萌发阶 Emergent | 0 – 29.6 | 高频、具象、口语直指 | 启蒙与小学低段 |
| S2 | 具象阶 Concrete | 29.6 – 42.2 | 生活场景、具体名词与常用形容词 | 小学中段 |
| S3 | 情境阶 Situational | 42.2 – 56.0 | 校园与日常情境、多音节词增多 | 小学高段至初一 |
| S4 | 结构阶 Structural | 56.0 – 64.8 | 派生词干活跃、需要句法结构意识 | 初中至高一 |
| S5 | 概念阶 Conceptual | 64.8 – 72.7 | 抽象概念、学术语域、低频 | 高中至大学四级 |
| S6 | 学术阶 Academic | 72.7 – 100 | 高形态负荷、高度抽象、学术书面 | 大学进阶与学术阅读 |

## 六维模型、权重与可靠性

| 维度 | 名称 | 依赖输入 | 默认权重 \(w_k\) | 测量方式 | 可靠性 \(q_k\) | 说明 |
|---|---|---|---|---|---|---|
| F | 频率与接触度 | `zipf` | 0.30 | 词频 | 1.00 | 词频越低分越高 |
| P | 语音负荷 | `ipa`（缺失时拼写估计） | 0.08 | IPA / 拼写估计 | 1.00 / 0.40 | 音节数、辅音丛、标记音素、重音后移 |
| O | 正字法负荷 | 单词拼写 | 0.10 | 拼写 | 1.00 | 长度、稀有字母、叠字母、不发音模式、标点 |
| M | 形态负荷 | 单词拼写 | 0.06 | 词缀启发式 | 0.40 | 后缀优先切分 + 词干词首合法性校验 + 不透明词保护 |
| C | 语义抽象度 | `concreteness` | 0.15 | 人工 / 自动标注 | 1.00 / 0.35 | 具象度 1–5 反向换算 |
| X | 句法-语用负荷 | `pos` / `register` / `opacity` | 0.31 | 人工 / 自动标注 | 1.00 / 0.45 | 词性、语域、语义不透明性 |

在可用维度集合 \(\mathcal{A}\) 上，**有效权重**为 \(w_k q_k\)：

\[
A=\frac{\sum_{k\in\mathcal{A}} w_k q_k d_k}{\sum_{k\in\mathcal{A}} w_k q_k},\qquad
B=\max_{k\in\mathcal{A}} d_k,\qquad
\text{CJI}=100\cdot\left[(1-\lambda)A+\lambda B\right],\quad \lambda=0.25
\]

证据充分度 \(=\sum_{k\in\mathcal{A}} w_k q_k / \sum_k w_k\)：≥0.85 为高、≥0.55 为中、否则为低。

### 学习画像（专家先验，尚未经真实任务验证）

| 画像 | F | P | O | M | C | X | 冻结边界 | 适用场景 |
|---|---|---|---|---|---|---|---|---|
| balanced | 0.30 | 0.08 | 0.10 | 0.06 | 0.15 | 0.31 | 29.6 / 42.2 / 56.0 / 64.8 / 72.7 | 默认均衡 |
| receptive | 0.34 | 0.07 | 0.08 | 0.05 | 0.16 | 0.30 | 30.4 / 42.7 / 56.2 / 65.2 / 73.0 | 听读理解 |
| productive | 0.24 | 0.10 | 0.14 | 0.09 | 0.13 | 0.30 | 28.5 / 41.6 / 55.7 / 63.9 / 71.6 | 说写输出 |

不同画像的 CJI 与边界不可直接混比；画像权重是教学经验假设，用于同一画像内的排序与相对分层。

完整公式、规则边界与设计论证见 [`docs/ALGORITHM.md`](docs/ALGORITHM.md)。

## 实测表现（全部可由 `python -m cijie` 复现）

### 开发集：150 词原创锚点（权重与边界在此确定）

| 证据配置 | 可用维度 | Spearman ρ | 精确命中 | 相邻阶以内 | 平均证据充分度 |
|---|---|---|---|---|---|
| 六维完整（IPA + 人工标注 + wordfreq） | F P O M C X | **0.967** | **78.7%** | **99.3%** | 0.964（全为高置信） |
| 五维无词频（IPA + 人工标注） | P O M C X | 0.960 | 66.7% | 100% | 0.664（中） |
| 自动标注 + wordfreq（无 IPA、无人工标注） | F P O M C X，C/X 折减 | 0.805 | 32.0% | 85.3% | 0.638（中） |
| 仅词频（无 IPA、无标注） | F P O | 0.810 | 30.0% | 82.7% | 0.456（低） |
| 零标注（仅拼写出分） | P O M | 0.751 | 49.3% | 73.3% | 0.156（低） |

- 5 折分层交叉验证（每折只用训练折重拟合边界）：精确命中 **78.0% ± 3.8%**，相邻阶以内 **99.3% ± 1.5%**。
- Bootstrap 95% CI（1000 次）：ρ **[0.954, 0.974]**，精确命中 **[72.0%, 85.3%]**，相邻阶 **[98.0%, 100.0%]**。
- 自动标注器（含 wordfreq 辅助，150 词）：词性覆盖 80.0%、覆盖内准确率 70.0%；语域覆盖 100%、准确率 40.0%；具象度 MAE 1.03、ρ 0.64——因此只作低可靠性预标注，聚合时按 0.35/0.45 折减。
- 岭回归对照（150 锚点，分项→人工阶别，ridge=0.1）：原始系数 F 3.23、P 0.80、O 0.82、M −0.23、C 1.42、X 3.24；留一 ρ=0.963、R²=0.934。负的 M 系数说明在控制其他维度后，锚点上的形态启发式几乎没有独立增量，这也是把 M 可靠性降到 0.40 的依据之一。

### 留出集：60 词原创盲测（参数冻结后仅评一次）

| 证据配置 | Spearman ρ | 精确命中 | 相邻阶以内 | 各阶均值严格递增 |
|---|---|---|---|---|
| 六维完整 + wordfreq | **0.953** | **63.3%** | **100%** | 是 |
| 五维无词频 | 0.957 | 53.3% | 98.3% | 是 |
| 自动标注 + wordfreq（无 IPA、无人工标注） | 0.845 | 40.0% | 83.3% | 是 |

> 留出集由同一作者独立编写，属于「同一标注体系的伪留出集」，只能说明排序与相邻阶在大方向上的可复现性；精确命中的主要误差集中在具体名词靠 S2/S3 边界、学术词靠 S5/S6 边界的位置，单维规则难以复刻人工对「认知阶段」的整体判断。详细分布、混淆矩阵与误差词表见 [`docs/CALIBRATION.md`](docs/CALIBRATION.md)。

## 快速开始

要求 Python 3.9+，**核心功能零第三方依赖**（仅标准库）。`wordfreq` 为可选的词频适配器。

```powershell
# 在仓库根目录直接运行（无需安装）
$env:PYTHONPATH = "src"

# 1) 单词语法解释（零标注基线）
python -m cijie score cat

# 2) 带完整证据打分（含画像切换与自动标注）
python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1 --zipf 3.57
python -m cijie score ambiguous --auto-annotate --zipf 3.57 --profile productive

# 3) 锚点基准、自动模式与自动标注器评估
python -m cijie benchmark
python -m cijie benchmark --auto
python -m cijie autolabel-eval

# 4) 交叉验证 + Bootstrap
python -m cijie validate
python -m cijie validate --data data/holdout_lexicon.tsv

# 5) 演示与全部 75 项单元测试
python -m cijie demo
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

# 有词频但没有任何标注：自动标注器补齐（低可靠性）+ wordfreq
python -m cijie batch words.txt --out scored.csv --use-wordfreq --auto-annotate
```

输出在原始列后追加：

`cji, stage_code, stage_name_zh, profile, evidence_ratio, confidence, auto_annotated, score_F, score_P, score_O, score_M, score_C, score_X, error`

**没有标注数据怎么办？**

1. 词频：`pip install wordfreq` 后加 `--use-wordfreq`；或用自有合法语料 `python -m cijie corpus my_texts/*.txt --out freq.tsv` 生成自己的 `zipf` 列再合并进词表。
2. 语义/语域：可批量补充 `pos / register / concreteness` 三列，或使用 `--auto-annotate`；也可只补充部分词、其余自动降级。
3. IPA：有最好；没有则由拼写规则估计，输出中 `score_P` 仍可用但可靠性折减为 0.40。

## 校准、验证与心理测量工具

```powershell
# 用自有标签重算边界（锚点应复现 [29.6, 42.2, 56.0, 64.8, 72.7]）
python -m cijie calibrate data/anchor_lexicon.tsv --use-wordfreq

# 分层 K 折交叉验证 + Bootstrap
python -m cijie validate --folds 5 --bootstrap 1000 --out validation.json

# 岭回归学习维度权重（研究/对照）
python -m cijie fit-weights data/anchor_lexicon.tsv --use-wordfreq --ridge 0.1

# 对 0/1 作答矩阵拟合 Rasch 1PL（表头为词项，每行一名学习者）
python -m cijie rasch responses.csv --json
```

Python 库还提供：`cijie.calibration.fit_bradley_terry`、`cijie.psychometrics.fit_rasch`、`cijie.psychometrics.learn_dimension_weights`、`cijie.validation.cross_validate_boundaries` 等，详见 [`docs/ALGORITHM.md`](docs/ALGORITHM.md) 与 [`docs/CALIBRATION.md`](docs/CALIBRATION.md)。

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
print(res["cji"], res["stage"]["name_zh"])          # 74.6 学术阶
print(res["dimensions"]["C"]["score"])              # 1.0
print(res["evidence_ratio"], res["confidence"])     # 0.964 高
print(res["aggregation"]["bottleneck_dimension"])   # C
```

## 仓库结构

```text
cijie-grading/
├── README.md                    本文件
├── LICENSE                      MIT（代码）
├── LICENSE-DOCS.md              CC BY-NC-SA 4.0（文档/锚点数据）
├── CHANGELOG.md                 版本记录
├── pyproject.toml               打包与 cijie 命令行入口
├── src/cijie/
│   ├── orthography.py           维度 O：正字法负荷
│   ├── phonology.py             维度 P：语音负荷（IPA / 拼写估计）
│   ├── morphology.py            维度 M：形态负荷（不透明词保护 + 词首合法性校验）
│   ├── autolabel.py             低可靠性自动标注启发式
│   ├── scoring.py               六维、可靠性折减、F/C/X 合成与聚合
│   ├── stages.py                六阶与冻结边界
│   ├── profiles.py              学习画像（balanced / receptive / productive）
│   ├── lexicon.py               词表加载
│   ├── corpus.py                自有语料词频（zipf）估计
│   ├── calibration.py           Spearman / 阈值校准 / Bradley–Terry
│   ├── validation.py            分层 K 折交叉验证 / Bootstrap 置信区间
│   ├── psychometrics.py         纯 Python 岭回归权重学习 / Rasch 1PL
│   ├── benchmark.py             锚点基准与自动标注器评估
│   └── cli.py                   命令行工具
├── data/
│   ├── anchor_lexicon.tsv       150 词原创锚点词表（开发/校准用）
│   └── holdout_lexicon.tsv      60 词原创留出集（冻结后盲测）
├── docs/
│   ├── ALGORITHM.md             算法规范与公式（CGF-1.1）
│   ├── CALIBRATION.md           校准、验证结果与误差分析
│   └── COPYRIGHT.md             版权与合规白皮书
├── examples/                    原创示例文本、示例词表
├── tests/                       75 项单元测试（纯标准库）
└── .github/workflows/ci.yml     GitHub Actions（Python 3.9 / 3.11 / 3.13）
```

## 版权与合规

- **算法、代码、规范、锚点词表、留出词表、例句与示例文本均为原创**；仓库不含任何教材词表/目录/课文/角色名、词典释义或考纲原文。
- 代码：MIT；文档与锚点/留出数据：CC BY-NC-SA 4.0；**商业授权请联系作者**。
- 你输入词表的权利状态不因使用本算法而改变；请自行确保其来源合法。详见 [`docs/COPYRIGHT.md`](docs/COPYRIGHT.md)。

## 局限与诚实的边界

- 一维分数无法穷尽多义词、词形变化、短语与习语；形态切分与拼写语音估计是启发式代理，可靠性已折减而非「精确测量」。
- **自动标注模式只适合预标注与粗排**：锚点上精确命中 32.0%、留出集 40.0%，明显弱于人工标注模式；不应把它当成答案。
- 词频随语料领域变化；`wordfreq` 为第三方开源数据源（Apache-2.0），不随本仓库分发。
- 开发锚点（150 词）与留出集（60 词）均由同一作者编写，标签带主观性，仍是「作者体系内」验证；尚缺少独立标注者一致性（IRR）与真实学习者常模。
- 学习画像权重、Rasch 与岭回归工具已就绪，但尚未接入真实学生作答数据；留出集误差分析显示 S2/S3、S5/S6 边界处最容易出现相邻阶偏移。
- 六阶的「参考学段」只是阅读体感参考，不是任何教材或课标的官方对应。

## 引用

```bibtex
@software{cijie2026,
  title  = {词阶 CiJie: 六维六阶词汇难度分级算法 (CGF-1.1)},
  author = {goodfineday},
  year   = {2026},
  url    = {https://github.com/goodfineday/cijie-grading}
}
```

## 联系与商业授权

GitHub：[@goodfineday](https://github.com/goodfineday) · 商业使用或合作请通过 GitHub Issue / 主页联系方式取得书面授权。