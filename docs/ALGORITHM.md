# 词阶 CiJie 算法规范（CGF-1.4）

> CiJie Grading Framework v1.3 · 六维六阶词汇难度分级算法
> 本文档与代码实现一一对应（`src/cijie/`），所有公式均可在单元测试中复核。

## 1. 设计目标

词汇难度不是单一变量。一个词「难不难」同时受到**见得多不多（频率）**、**读起来顺不顺（语音）**、**拼写规不规则（正字法）**、**能不能拆开理解（形态）**、**指代具体还是抽象（语义）**以及**出现在什么语境（句法语用）**的影响。只按词频或字母长度打分的方案，会把 *happy* 判得比 *rabbit* 更难，或把 *environment* 与 *ambiguous* 放在同一层。

词阶算法（CiJie Grading Framework，简称 CGF）用**六个可计算的维度**刻画词汇难度，再聚合为一个 0–100 的**词阶指数 CJI（CiJie Index）**，并映射到**六个认知阶段（词阶 S1–S6）**。v1.1–v1.3 的升级要点：

1. **可靠性折减与经验校准**：同一维度因测量方式不同而打折；v1.3 用锚点经验估计更新为拼写估计语音 \(q=0.76\)、自动具象度 \(q=0.46\)、自动句法语用 \(q=0.47\)（按已提供子字段合成），有效权重 \(=w_k q_k\)。形态启发式无独立参照，保留保守先验 0.40。
2. **权重再校准**：依据锚点岭回归对照与消融结果调整为 `F .30 / P .08 / O .10 / M .06 / C .15 / X .31`，并冻结边界 `[29.6, 42.2, 56.0, 64.8, 72.7]`。
3. **形态模块重写**：后缀优先、最多 2 轮剥离；剥离后的词干须通过英语词首辅音丛合法性校验（onset plausibility），并设 `MORPH_OPAQUE` 不透明词保护集，减少误切。
4. **自动标注器**：只用单词 + 可选词频给出词性/语域/具象度候选；v1.3 语域采用**保守弃权规则**（无语频或证据不足时返回缺失），不再为了 100% 覆盖率硬猜。
5. **学习画像**：`balanced / receptive / productive` 三套权重与对应边界，区分听读与说写场景。
6. **验证与心理测量工具**：分层 K 折、嵌套/重复嵌套 CV、配对 Bootstrap、Bootstrap 边界抽样、Monte Carlo 不确定性、Rasch 1PL、MH DIF、Krippendorff α/加权 κ/ICC、Bradley–Terry CI，以及 v1.3 的维度相关/VIF/消融增量/概率校准/统计工具自证。
7. **独立留出集**：`data/holdout_lexicon.tsv`（60 词，v1.1 冻结后首次评估，v1.2/v1.3 作为复评；不用于调参）。
8. **不确定性与粒度**：每词可输出 Monte Carlo 不确定性区间与六阶概率（v1.3 可选纳入 Bootstrap 边界）；支持按 `lemma`（词元）与 `sense`（义项）维度分别打分；输出形式负荷/意义负荷双轴。

CGF 仍遵循六条原则：

1. **可解释**：每个分数都能分解到维度、来源与原始特征，拒绝黑箱。
2. **可插拔证据**：缺失维度不参与计算；代理测量的可靠性会如实折减；同时输出「证据充分度 / 置信度」。
3. **零外部依赖也能运行**：仅凭英文拼写即可给出基线分数（P 拼写估计 + O + M）；补齐 IPA、词频、词性、语域、具象度后升级为完整模式。
4. **瓶颈修正**：任何单一维度过难都会「拖住」整体难度，采用加权均值 + 可靠性收缩瓶颈项聚合。
5. **可校准、可验证**：边界由原创锚点按公开规则冻结；提供交叉验证、Bootstrap、成对比较与学习者作答模型工具。
6. **版权洁净**：不内嵌任何教材词表、词典释义、商业语料或考试大纲内容；算法、锚点、留出集、示例文本全部原创（见 `COPYRIGHT.md`）。

## 2. 输入

| 字段 | 是否必需 | 说明 |
|---|---|---|
| `word` | 必需 | 英文单词或短语（至少包含英文字母） |
| `ipa` | 可选 | 国际音标（宽式，含或不含重音符号 `ˈ` 均可） |
| `zipf` | 可选 | 词频 zipf 值，即每十亿词频次的对数，常见范围 0–8 |
| `pos` | 可选 | 词性：`noun/verb/adj/adv/prep/conj/pron/det/aux/modal/art/num/phrase/idiom` |
| `register` | 可选 | 语域：`everyday / school / formal / academic`（兼容 `daily/core`） |
| `concreteness` | 可选 | 具象度评分，1（最抽象）至 5（最具体） |
| `opacity` | 可选 | 语义不透明性，0（完全透明）至 1（完全不可推） |
| `auto_annotate` | 可选（默认关） | 为缺失的词性/语域/具象度调用自动标注器补齐，并按低可靠性折减 |
| `profile` | 可选（默认 `balanced`） | 学习画像：`balanced / receptive / productive` |
| `lemma` | 可选 | 词元标记，原样回显（用于同一词元不同词形的粒度管理） |
| `sense` | 可选 | 义项标记，原样回显（多义词建议按义项分别打分与存表） |

**可用维度必须不少于 2 个**，否则报错。只有 `word` 的最简模式（默认画像）下，P、O、M 可用，有效权重合计 \(0.08\times0.76+0.10\times1.0+0.06\times0.40=0.1848\)（证据充分度约 0.185，置信度低）。

## 3. 六个维度（子分数均归一化到 \([0,1]\)，越大越难）

记 \(\operatorname{clip}(x,0,1)=\min(1,\max(0,x))\)。

### 3.1 F · 频率与接触度（Frequency & Exposure）

依据 Zipf 定律：词频每下降一个数量级，接触到的概率大幅降低。取

\[
F=\operatorname{clip}\left(\frac{8-\text{zipf}}{7},0,1\right)
\]

- zipf = 7（极高频，如 *the*）→ \(F\approx0.14\)；zipf = 5 → \(F\approx0.43\)；zipf = 3 → \(F\approx0.71\)。
- 默认权重 \(w_F=0.30\)，可靠性 1.00。没有词频数据时该维度缺席，权重在可用维度上重新分配。词频可由自有语料（`cijie corpus`）或可选的 wordfreq 适配器提供。

### 3.2 P · 语音负荷（Phonological Load）

**IPA 模式**（推荐，可靠性 1.00）。先做音素切分：多字符符号（`tʃ dʒ eɪ aɪ ɔɪ aʊ oʊ əʊ ɪə eə ʊə iː ɑː ɔː uː ɜː` 等）优先匹配，保留重音符号 `ˈ ˌ`，`ː` 可并入前一音素。设：

- \(s\) = 元音音素（音节核）数量；
- \(c\) = 最长连续辅音串长度；
- \(m\) = 标记性音素种类数，标记集为 \(\{\text{ʒ, ð, θ, ɜː, ɔɪ, ʊə, eə, aɪə, aʊə}\}\)；
- \(\text{shift}=1\) 当且仅当 \(s>1\) 且主重音 `ˈ` 之前至少有一个音节核，否则为 0。

\[
\begin{aligned}
p_{\text{syl}}&=\operatorname{clip}\left(\frac{s-1}{4},0,1\right)\\
p_{\text{clu}}&=\operatorname{clip}\left(\frac{c-1}{3},0,1\right)\\
p_{\text{mark}}&=\min\left(1,\frac{m}{2.5}\right)\\
P&=\operatorname{clip}\left(0.45\,p_{\text{syl}}+0.25\,p_{\text{clu}}+0.20\,p_{\text{mark}}+0.10\,\text{shift},0,1\right)
\end{aligned}
\]

示例：`cat /kæt/` → \(P=0\)；`banana /bəˈnænæ/` → \(s=3\)、非首音节重音 → \(P=0.45\times0.5+0.10=0.325\)。

**拼写估计模式**（无 IPA 时自动启用，`estimated=true`，可靠性 0.76）：元音字母组（`aeiouy` 连续段）估计音节数，若词尾为「辅音 + e」且不是 `-le/-re` 则扣除一个音节（如 *cake* → 1、*apple* → 2、*table* → 2）；最长辅音字母串估计辅音丛；二合字母 `th/sh/ch/ph/gh/wh/ck/ng` 数量作为标记性代理：

\[
P_{\text{est}}=\operatorname{clip}\left(0.50\,p_{\text{syl}}+0.30\,p_{\text{clu}}+0.20\,p_{\text{mark}}\right)
\]

拼写估计无法感知重音，只作低可靠性代理量，结果中的 `notes` 与置信度会明确提示。

### 3.3 O · 正字法负荷（Orthographic Load）

记 \(L\) 为字母个数（忽略非字母字符），\(r\) 为不重复的稀有字母数（集合 `{j, q, x, z}`），\(d=1\) 若存在叠字母（如 *tt*、*ss*），\(s_p\) 为命中的不发音/不规则拼写模式数（`kn-/wr-/ps-/pn-/mn-` 开头；`-mb/-mn/-bt/-gn` 结尾；含 `gh`、`ough`、`eigh`），\(p=1\) 若含连字符、撇号或空格：

\[
\begin{aligned}
o_{\text{len}}&=\operatorname{clip}\left(\frac{L-2}{10},0,1\right)\\
o_{\text{rare}}&=\min(0.15,\;0.05\,r)\\
o_{\text{double}}&=0.04\,d\\
o_{\text{silent}}&=0.06\cdot\min(2,s_p)\\
O&=\operatorname{clip}\left(o_{\text{len}}+o_{\text{rare}}+o_{\text{double}}+o_{\text{silent}}+0.10\,p,\;0,1\right)
\end{aligned}
\]

示例：*cat* → \(O=0.1\)；*butterfly* → \(0.7+0.04=0.74\)；*quiz* → \(0.2+0.10=0.30\)。可靠性 1.00。

### 3.4 M · 形态负荷（Morphological Load，v1.1 重写）

全部为启发式（可靠性 0.40），不依赖词典。步骤：

1. **不透明词保护**：若词元在 `MORPH_OPAQUE` 集合中（如 *happy, water, family, monkey, library, hospital, restaurant, science, subject, question, answer, develop, establish, theory, strategy* 等常见「看似含词缀、实为不可分」的词），直接视为单语素，`opaque=true`，不剥离。
2. **后缀优先、最多 2 轮**：依次尝试屈折词尾与派生后缀（规则包含常见拼写还原，如 `-ies→y`、`-ied→y`、`-ing→e` 还原等）；每轮剥离后检查剩余词干是否通过 `plausible_stem()`：长度至少 3，且词首辅音丛必须属于 `VALID_ONSET2` / `VALID_ONSET3` 英语合法词首辅音丛集合（例如 `str-`、`pl-`、`br-` 合法，`tl-`、`bn-` 非法）。通过后再尝试下一轮（优先前缀或后缀，按规则表）。
3. **短前缀守卫**：`un- re- de- ex- co- up- bi-` 等要求剩余词干长度 ≥ 4，抑制 *uncle → un- + cle* 一类误切。

设剥离出的词缀总数为 \(a\)，派生词缀数为 \(D\)（屈折词尾不计入 \(D\)）：

\[
M=\operatorname{clip}\left(0.28\,a+0.12\,\max(0,D-1),0,1\right)
\]

示例：*cat* → 0；*cats* → 0.28；*unhappiness*（`un-` + `-ness`）→ \(0.28\times2+0.12=0.68\)；*happy* / *water* / *family* → 0（受保护，不误切）。输出中的 `affixes`、`stem`、`opaque` 可供人工复核。

### 3.5 C · 语义抽象度（Semantic Abstractness）

由人工标注（可靠性 1.00）或自动标注（可靠性 0.46）给出的具象度 \(c\in[1,5]\) 换算：

\[
C=\frac{5-c}{4}
\]

具体名词（*cat* = 5）→ 0；抽象概念（*ambiguous* = 1）→ 1。无标注且未启用 `auto_annotate` 时不参与计算。

### 3.6 X · 句法-语用负荷（Syntactic-Pragmatic Load）

由词性、语域与语义不透明性三项标注合成（人工：可靠性 1.00）；三项至少提供一项才启用。**缺失的分项不参与计算**：只对实际提供的分项按 0.60 / 0.25 / 0.15 的权重归一化（v1.13 起），不再把缺失的 opacity 当作 0 占位。自动模式下，可靠性按**实际已提供的子字段**权重做加权平均：单独自动词性 0.70、单独自动语域 0.69、单独自动不透明性 0.47；若自动词性与自动语域同时提供，约 (0.25×0.70+0.60×0.69)/(0.85)≈0.693。

| 语域 `register` | 分 | 词性 `pos` | 分 |
|---|---|---|---|
| everyday / daily / core | 0.00 | prep / conj / pron / det / aux / modal / art | 0.20 |
| school | 0.35 | num | 0.25 |
| formal | 0.70 | noun | 0.30 |
| academic | 1.00 | adj | 0.45 |
| | | verb | 0.50 |
| | | adv | 0.55 |
| | | phrase / idiom | 0.75 / 0.85 |

\[
X=\operatorname{clip}\left(\frac{\sum_{i\in I} w_i s_i}{\sum_{i\in I} w_i},0,1\right),\quad (w_i,s_i)\in\{(0.60,R),(0.25,P_{\text{pos}}),(0.15,U)\}
\]

其中 \(R,P_{\text{pos}},U\) 分别为语域分、词性分、不透明性（0–1），\(I\) 为实际提供的分项集合。

## 4. 证据可靠性与聚合

### 4.1 可靠性系数

| 维度 | 测量来源 | 可靠性 \(q_k\) |
|---|---|---|
| F | 词频（zipf） | 1.00 |
| P | IPA | 1.00 |
| P | 拼写估计 | 0.76 |
| O | 拼写规则 | 1.00 |
| M | 词缀启发式 | 0.40 |
| C | 人工标注 | 1.00 |
| C | 自动标注 | 0.46 |
| X | 人工标注 | 1.00 |
| X | 自动标注（按已提供子字段合成） | 0.42–0.70（默认回退 0.47） |

设计依据：可靠性来自「该测量是否是目标构念的直接证据」。词频、IPA 与人工评定接近直接测量；拼写估计、词缀切分与自动标注只是代理测量。v1.3 在 150 词锚点上用平方相关（见 `reliability.py` 与 `CALIBRATION.md` 3.6）经验校准了 P/C/X 与自动词性/语域：P 拼写对 IPA r²=0.762、C 自动对人工具象度 r²=0.457、X 自动对人工标注 r²=0.469（保守弃权后 n=139）；自动词性覆盖 80.0%/覆盖内准确率 70.0%，自动语域覆盖 62.0%/覆盖内准确率 69.9%。这些是**作者体系内的经验代理**，不是独立评分者信度；M 缺少独立参照，保留 0.40。折减有效权重而不直接删除低增量维度，保留方向性信息并避免虚假精确。

### 4.2 权重与聚合公式

设实际可用的维度集合为 \(\mathcal{A}\)，默认 `balanced` 权重如下（合计 1.0）：

| 维度 | F | P | O | M | C | X |
|---|---|---|---|---|---|---|
| 权重 \(w_k\) | 0.30 | 0.08 | 0.10 | 0.06 | 0.15 | 0.31 |

**有效权重** \(w_k' = w_k q_k\)。聚合为：

\[
A=\frac{\sum_{k\in\mathcal{A}} w_k' d_k}{\sum_{k\in\mathcal{A}} w_k'},\qquad
s(d,q)=0.5+q\,(d-0.5),\qquad
B=\max_{k\in\mathcal{A}} s(d_k,q_k),\qquad
\text{CJI}=100\cdot\left[(1-\lambda)A+\lambda B\right]
\]

默认 \(\lambda=0.25\)。\(A\) 是可靠性加权均值，\(B\) 是**收缩后的木桶瓶颈项**：先按 \(s(d,q)=0.5+q(d-0.5)\) 把每个维度分向中性点 0.5 收缩，再取最大值。设计动机有两个：

1. 原始最大维度如果来自低可靠性代理（例如自动标注的语域或形态启发式），它可能是噪声而不是真难点；收缩后低可靠性维度不再主导瓶颈。v1.1 审计发现自动模式下 150 锚点中有 44 个、60 留出词中有 8 个词的原始瓶颈来自低可靠性维度，v1.2 修复了该漏洞。
2. 收缩同时避免把低于 0.5 的低可靠性维度过度拉低或把 0.5 以上代理分原样放大；可靠度 1 的维度不受影响，因此完整人工模式下结果与 v1.1 一致（边界无需改动）。

直觉：一个词只要在某方面特别难（如 *ambiguous* 的语义抽象），整体难度不应被其余容易的维度完全稀释；\(\lambda=0.25\) 提供温和而非压倒性的瓶颈惩罚。聚合结果四舍五入到 1 位小数。

**输出元信息**：

- `dimensions[k].weight / reliability / effective_weight`：先验权重、可靠性、有效权重，三者透明可审计；
- `aggregation.contributions`：各可用维度对 \(A\) 的贡献之和等于 \(A\)；`aggregation.bottleneck_score`（收缩后）、`bottleneck_raw_score`（原始最大分）、`bottleneck_formula`；
- `axes`：形式负荷（P/O/M 有效权重平均）与意义负荷（C/X 有效权重平均）及差值 `gap_meaning_minus_form`；意义标注缺失时为 `None`；
- `lemma` / `sense`：可选回显字段，用于词元 + 词性 + 义项粒度管理（不改变公式，仅标记该分数对应哪个词元/义项）；
- `evidence_ratio` \(=\sum_{k\in\mathcal{A}} w_k q_k / \sum_k w_k\)；
- `confidence`：证据充分度 ≥ 0.85 为「高」，≥ 0.55 为「中」，否则「低」；
- `notes`：逐条说明缺失证据、估计项与自动标注；
- `auto_annotated`：标记哪些字段由自动标注补齐；
- 主评分路径不涉及随机数，相同输入必得相同输出；不确定性估计使用固定种子（默认 42），也完全可复现。

### 4.3 每词不确定性区间（Monte Carlo）

`estimate_uncertainty(result, n_samples=2000, seed=42)`（CLI：`score --interval --samples N`、`batch --interval`）对每个可用维度做一次受约束抽样：

- 将测量误差建模为截断正态：\(d_k^{*}=\operatorname{clip}\big(\mathcal{N}(d_k,\;\sigma_k^2),0,1\big)\)，其中 \(\sigma_k=0.5\sqrt{1-q_k}\)——可靠性越低，抽样方差越大，\(q=1\) 时方差为 0；
- 固定权重、\(\lambda\) 与收缩瓶颈公式，重新计算 CJI，得到样本分布；
- 输出 `mean / low / high`（默认 2.5% 与 97.5% 分位）、`stage_probability`（各阶概率）、`median_stage`、`method = "monte_carlo_reliability_sensitivity"`、`boundary_model`、`assumption`、`n_samples`、`seed`。
- v1.3 可选参数 `boundary_samples`：传入 `validation.bootstrap_boundary_samples(...)[\"samples\"]` 后，每次 MC 抽样随机取一组由锚点阶段内重抽样得到的边界，把边界估计不确定性传播到 `stage_probability`；`boundary_model` 会明确标注为 `bootstrap_samples(n=...)`。
- `diagnostics.cross_validated_probability_calibration` 提供温度缩放 + 均匀混合的折外概率校准：原始锚点概率过度自信（Brier 0.393 / ECE 0.195 / log loss 3.73），校准后为 Brier 0.356 / ECE 0.080 / log loss 0.77。
- v1.4 产品化开关：`estimate_uncertainty(..., calibrate_probabilities=True)`（CLI：`score/batch --calibrate-probabilities`）会用 `calibration.PROBABILITY_CALIBRATION`（锚点默认温度 2.0、均匀混合 0.15）转换概率，输出 `probability_model="temperature_uniform_calibrated"`、`probability_calibration` 元数据，并保留 `stage_probability_raw`。**默认 `calibrate_probabilities=False`，仍保留原始 MC 敏感性概率**；默认校准参数来自作者锚点，高 stakes 决策前应在独立数据上重新拟合。
- v1.4 `diagnostics.uncertainty_attribution(result, ...)`（CLI：`score --decompose-uncertainty`）顺序分解 CJI 方差：输入测量误差 vs 权重/λ 扰动（默认 lognormal SD 0.15、λ SD 0.15）；边界误差不影响连续 CJI，单独报告 bootstrap 边界下阶段翻转率。该分解依赖扰动先验，用于识别主导来源而非唯一因果份额。

**假设与边界**：这是「测量误差独立、正态、由可靠性系数近似」的一阶误差传播，不包含词频领域偏差、标签体系偏差或模型结构不确定性；权重/λ、边界不确定性仅在显式启用对应选项时纳入；`n_samples < 100` 会报错。它回答的是「在当前可靠性与输入不变时，分数本身的抽样波动有多大」，不是「真实认知难度的置信区间」。

## 5. 学习画像

画像只改变维度先验权重与对应边界，六维分项公式不变。权重是教学经验先验，尚未经真实学习者任务数据验证；不同画像的 CJI 不可直接比较。

| 画像 | F | P | O | M | C | X | 边界 | 设计意图 |
|---|---|---|---|---|---|---|---|---|
| balanced | 0.30 | 0.08 | 0.10 | 0.06 | 0.15 | 0.31 | 29.6 / 42.2 / 56.0 / 64.8 / 72.7 | 默认 |
| receptive | 0.34 | 0.07 | 0.08 | 0.05 | 0.16 | 0.30 | 30.4 / 42.7 / 56.2 / 65.2 / 73.0 | 听读理解更依赖频率与语义-语用 |
| productive | 0.24 | 0.10 | 0.14 | 0.09 | 0.13 | 0.30 | 28.5 / 41.6 / 55.7 / 63.9 / 71.6 | 说写输出更依赖拼写、形态与发音提取 |

## 6. 自动标注器（`autolabel.py`）

定位：**低成本的预标注器，不是词典**。全部规则为项目原创整理，仅用单词 + 可选词频：

- **词性**：封闭词类小词表（冠词、介词、连词、代词、限定词、助动词、情态动词）+ 后缀规则（如名词 `-tion/-ment/-ness/-ity/-ship`，形容词 `-ous/-ive/-able/-ful/-less`，动词 `-ize/-ify/-ate`，副词 `-ly` 带常见例外）；无法判断时保守返回 `None`。
- **语域**：拉丁词缀/词长/词频组合的启发式；v1.3 改为**保守弃权**：需要词频证据，低频长词偏 academic，特定长度/中频段偏 school，极高频短词偏 everyday，其余返回 `None`（不硬猜 school/formal）。
- **具象度**：功能词 1.5、抽象名词词缀 1.5、动词 2.5、形容词 2–3、高频具体名词 4.5 等粗略档位。

自动标注结果不直接信任：在 `analyze(..., auto_annotate=True)` 中，C 可靠性 0.46；X 可靠性按已提供子字段合成（语域 0.69、词性 0.70、不透明性 0.47，权重 0.60/0.25/0.15）。`python -m cijie autolabel-eval` 公开其覆盖率、准确率与 MAE。实测（150 锚点，含 wordfreq）：词性覆盖 80.0%、覆盖内准确率 70.0%；语域覆盖 62.0%、覆盖内准确率 69.9%；具象度覆盖 80%、MAE 1.03、ρ 0.64。因此自动模式只适合预标注与粗排，精确命中（40.0%）明显低于人工标注模式（见 `CALIBRATION.md`）。

## 7. 六阶映射

CJI 为左闭右开区间映射；边界见 `stages.py`，由 150 词开发锚点在 CGF-1.3 下按「相邻阶中位数中点」规则冻结（方法见 `CALIBRATION.md`）：

| 阶 | 代码 | 名称 | CJI 区间 | 认知特征 | 参考学段 |
|---|---|---|---|---|---|
| 1 | S1 | 萌发阶 Emergent | [0, 29.6) | 高频、具象、口语直指 | 启蒙与小学低段 |
| 2 | S2 | 具象阶 Concrete | [29.6, 42.2) | 生活场景、具体名词与常用形容词 | 小学中段 |
| 3 | S3 | 情境阶 Situational | [42.2, 56.0) | 校园与日常情境、多音节词增多 | 小学高段至初一 |
| 4 | S4 | 结构阶 Structural | [56.0, 64.8) | 派生词干活跃、需要句法结构意识 | 初中至高一 |
| 5 | S5 | 概念阶 Conceptual | [64.8, 72.7) | 抽象概念、学术语域、低频 | 高中至大学四级 |
| 6 | S6 | 学术阶 Academic | [72.7, 100] | 高形态负荷、高度抽象、学术书面 | 大学进阶与学术阅读 |

「参考学段」仅为帮助理解的粗略锚定，不是任何考试大纲或教材的官方对应。边界间距不相等（S4、S5 区间较窄），这是锚点分布的真实反映。

## 8. 权重与边界如何确定（以及验证层次）

1. **权重探索**：在 150 锚点上用岭回归（`fit-weights`，ridge=0.1）拟合「六维分项 → 人工阶别」，得到原始系数 F 3.23、P 0.80、O 0.82、M −0.23、C 1.42、X 3.24（留一 ρ=0.963）。结合消融（无词频五维与完整六维表现）与可解释性，取正则化后的先验权重 `F .30 / P .08 / O .10 / M .06 / C .15 / X .31`，而不是直接把回归系数归一化（避免把负系数清零后的不稳定估计当真理）。
2. **证据可靠性**：v1.3 用锚点经验校准 P 拼写 0.76、C 自动 0.46、X 自动 0.47，自动词性/语域准确率 0.70/0.69；M 独立增量弱且误切风险高、无独立参照 → 保留 0.40。
3. **边界冻结**：用 `midpoint_boundaries` 在六维完整证据、balanced 画像下计算相邻阶中位数中点，得 `(29.6, 42.2, 56.0, 64.8, 72.7)`；v1.2 引入收缩瓶颈后完整人工模式仅有 M 低可靠且不作为瓶颈，v1.3 更新可靠性不改变人工模式，复算边界均不变。
4. **开发集验证**：分层 5 折交叉验证（每折只用训练折重拟合边界）+ Bootstrap 置信区间 + 消融/模式对比。
5. **嵌套交叉验证与重复验证**：`python -m cijie validate --nested --repeats 5` 在每个外层训练折内重新学习维度权重、选择 \(\lambda\) 并拟合边界，冻结的测试折只评一次，并与「先验权重 + 固定 \(\lambda=0.25\)，仅重拟合边界」对照；配对 Bootstrap（1000 次）比较两条流水线：Δ精确 −5.3 pp，95% CI [−13.0, +1.3]、p=0.172；5 次重复嵌套：嵌套 76.1%±1.5% vs 对照 77.1%±0.8%。在 150 词规模上「每折重学权重」的方差增益不足以超过先验权重，保留先验权重是诚实且更稳的选择。
6. **维度诊断与概率校准（v1.3）**：`python -m cijie diagnostics` 输出六维相关矩阵、VIF、逐维删除的配对 Bootstrap 消融与阶段概率 Brier/log loss/ECE；`python -m cijie simulate` 用合成数据自检 Rasch/DIF/BT/IRR 工具行为。诊断显示 P/O/M 无显著独立增量、原始阶段概率过度自信，这些局限在文档中如实披露。
6b. **影子结构实验、公平性与不确定性归因（v1.4）**：`diagnostics` 增加 `model_variants`（去 M、P/O 合并、四维核心、去 P、去 O 与完整六维同边界对照，不修改默认模型）与 `subgroup_fairness`（按阶段/词长/词频段分组，n≥5 的组计算差距）；`score --decompose-uncertainty` 顺序分解输入误差与权重/λ 方差并单独报告边界翻转率。
7. **留出集复评**：60 词 `data/holdout_lexicon.tsv` 在 v1.1 冻结后首次评估，v1.2/v1.3 作为复评报告，不据此调参；其数字不是预注册试验。
8. **外部验证协议**：独立评分者一致性（Krippendorff α / 加权 κ / ICC(2,1)）、真实学习者 Rasch 效标、DIF 公平性方案见 [`VALIDATION_PROTOCOL.md`](VALIDATION_PROTOCOL.md)；当前尚无真实外部数据，工具与协议先行。

## 9. 心理测量与公平性工具

- **岭回归**（`psychometrics.fit_ridge_regression` / `learn_dimension_weights`）：闭式解 \(\hat\beta=(X^\top X+\alpha I)^{-1}X^\top y\)（截距中心化、不惩罚），返回原始系数、非负归一化权重、样本内 R² 与留一 CV R² / Spearman。用于检查权重方向或为特定词表拟合数据驱动权重。
- **Rasch 1PL**（`psychometrics.fit_rasch`）：\(P(X_{ji}=1)=\sigma(\theta_j-b_i)\)，交替 Newton 更新被试能力 \(\theta_j\) 与词项难度 \(b_i\)，剔除全对/全错的极端被试与题项，中心化使 \(b\) 均值为 0。v1.2 增加：词项/被试标准误、Infit/Outfit MNSQ、分离信度（separation reliability）。用于未来用真实学习者作答数据校准词项难度并检查拟合。
- **Mantel–Haenszel DIF**（`psychometrics.mantel_haenszel_dif`，CLI `cijie dif`）：按除本题外的总分分层，0.5 零格校正，输出每题参照/焦点比值比、\(\delta_{\mathrm{MH}}=-2.35\ln\alpha\) 与 ETS A/B/C 分类；\(\alpha>1\)（\(\delta<0\)）表示控制总分后参照组更易通过，即该题对焦点组更难。
- **Bradley–Terry**（`calibration.fit_bradley_terry` / `bradley_terry_bootstrap_ci`）：成对比较「哪个词更难」，MM 迭代估计相对强度；Bootstrap 给出每个词能力的 95% CI 与标准误。
- **评分者一致性**（`irr.py`）：Krippendorff's α（nominal/ordinal/interval，允许缺失）、Cohen's κ（nominal/linear/quadratic，配对删除缺失）、ICC(2,1)（双向随机绝对一致，complete-case 并报告剔除行数）。当前 `icc_2_1` 不含 p 值与 CI。
- **验证协议**：`docs/VALIDATION_PROTOCOL.md` 给出独立评分者、学习者 Rasch 与 DIF 的采样、盲评、验收阈值、伦理与预注册方案；`docs/EXTERNAL_VALIDATION_KIT.md` 与 `scripts/make_rating_sheets.py` 提供匿名评分表、导入格式与预注册模板；**在真实数据收集前，不把工具存在等同于效度已被验证**。

## 10. 与常见方案的差异

| 方案类型 | 关注点 | 词阶 CiJie 的差异 |
|---|---|---|
| 词频表 / Zipf 排名 | 只用量 | 频率仅是六分之一，且缺失时优雅降级而非报错或错分 |
| 单词长度、音节数公式 | 表面形式 | 加入形态透明度、语义抽象度、语域、可靠性折减与瓶颈修正 |
| 阅读分级体系（句级） | 文本整体可读性 | 词阶是**词级**难度，输出可解释维度与置信度 |
| 等级描述框架（如 CEFR、课标） | 能力/学段目标 | 词阶提供连续分数与六阶，可作为前置量化打分器；不声称官方对应 |
| 人工词表分级 | 经验判断 | 算法确定性可复现，支持标签重校准、成对比较与 Rasch 工具 |

## 11. 局限与边界

1. **一维分数无法穷尽词义**：多义词（*bank*）、词形变化、短语动词与习语需按具体义项/词元分别打分。
2. **形态与拼写语音估计是启发式**：仍可能出现误切或重音误判，已用不透明词保护、词首合法性校验与可靠性折减降低影响，但不等同于严格词源或词典音系。
3. **自动标注模式弱**：精确命中 40.0%、相邻 78.0%，明显低于人工标注模式；语域自动覆盖仅 62%，只能用于预标注、初筛和相对排序。
4. **词频来源敏感**：不同语料（口语/教材/学术）频率不同；小语料估计的 zipf 只适合同语料内相对比较。`wordfreq` 是第三方可选依赖（Apache-2.0），不随仓库分发。
5. **验证仍是「作者体系内」**：150 锚点与 60 留出集由同一作者编写；v1.2 已提供独立评分者一致性工具与协议，但尚无真实独立评分者数据、真实学生作答常模与外部专家效标。不确定性区间仅传播输入测量误差（可选 Bootstrap 边界），不含标签体系或模型结构偏差。
6. **画像权重尚未实证**：`receptive / productive` 是专家先验，不是学习者在真实听读/说写任务中的表现数据拟合结果。
7. **没有年龄习得顺序（AoA）等发展性数据**：本算法衡量的是词汇**认知-语言难度**，不等于「第几册会学到」。
8. **维度非正交与增量差异（v1.3 诊断）**：P–O 相关 0.849、C–X 相关 0.822；消融显示 F/C/X 有显著独立增量，P/O/M 在当前锚点上不显著（M Δ=0.0 pp, p=1.000）。六维是可解释测量模型，不是六个正交因子。
9. **阶段概率默认仍为原始 MC**：原始概率过度自信（ECE 0.195），折外温度缩放+均匀混合后 ECE 降至 0.074；v1.4 提供 `--calibrate-probabilities` 开关，但默认仍输出原始值并保留 `stage_probability_raw`，高 stakes 决策前应在独立数据上重新拟合校准器。
9b. **影子模型只提示方向，不替换默认模型（v1.4）**：去 M 五维在锚点上与完整六维同分（78.7%、ρ 0.968），P/O 合并 78.0%，但这是冻结边界下的探索性影子实验，且锚点样本小，不能据此删除维度；默认六维保持不变。
9c. **分组公平性差距需谨慎解读（v1.4）**：锚点上阶段精确命中差距 28.0 pp、词长 25.8 pp、词频段（n≥5）10.8 pp；组内样本仍小，差距用于提示潜在偏差，需要外部大样本复核。
10. **嵌套 CV 的诚实结论**：当前 150 词规模下重学权重的嵌套精确率（76.0%）不优于固定先验权重对照（78.0%）；配对 Bootstrap Δ CI [−13.0, +1.3] pp、p=0.172；默认权重保持不变，待更大外部样本再评估数据驱动权重。

## 12. 版本与复现

- 算法版本号：`CGF-1.4`；整体框架版本：`CiJie-2.1`；包版本：`1.15.0`；可选词频依赖固定为 `wordfreq==3.1.1`（Apache-2.0）。
- 复现关键结果：
  - `python -m unittest discover -s tests`（156 项测试）
  - `PYTHONPATH=src python scripts/check_baseline.py`（CI 基线校验）
  - `python -m cijie benchmark`（150 锚点手动/完整）
  - `python -m cijie benchmark --auto`（自动标注模式）
  - `python -m cijie benchmark --data data/holdout_lexicon.tsv --auto`（留出集复评）
  - `python -m cijie autolabel-eval`（自动标注器评估）
  - `python -m cijie calibrate-reliability`（经验可靠性校准，v1.3）
  - `python -m cijie diagnostics`（维度相关/VIF/消融/概率校准/影子模型/公平性）
  - `python -m cijie simulate --reps 20 --persons 80 --items 12`（统计工具自证）
  - `python scripts/make_rating_sheets.py --input data/anchor_lexicon.tsv --out reports/external_kit`（外部盲评工具包）
  - `python -m cijie validate`（分层 CV + Bootstrap）
  - `python -m cijie validate --nested --repeats 5`（嵌套 CV + 重复验证，需 wordfreq）
  - `python -m cijie fit-weights data/anchor_lexicon.tsv --use-wordfreq`（岭回归对照）
  - `python -m cijie check-lexicon data/anchor_lexicon.tsv`（词表数据校验）
  - `python -m cijie irr ratings.csv` / `python -m cijie dif responses.csv`（外部数据工具）
  - `python -m cijie score ambiguous --interval --calibrate-probabilities --decompose-uncertainty`（校准概率与不确定性分解）
- 修改权重、可靠性、阈值、特征规则或锚点数据时，须同步更新本文档、`CALIBRATION.md` 与测试；留出集不得用于调参。

## 13. CiJie-2.0 扩展层（v1.14）

CGF-1.4 六维公式与冻结边界保持不变；以下三层为产品化扩展，独立计算、独立披露：

1. **GAI-1.0 学段对齐层**（`grade_alignment.py`）：以 `GAI = 100 × (0.60×CJI/100 + 0.40×(1−ease))` 计算 0–100 学段适配指数，再按 G1–G7 原创默认配额确定性分配。它是「参考学段建议」，不是官方课标/教材对应；详见 [`GRADE_ALIGNMENT.md`](GRADE_ALIGNMENT.md)。
2. **中文母语迁移画像**（`l2_profile.py`）：输出 0–100 的 `l2_zh_load` 辅助列，不进入 CJI。覆盖齿擦音、/v/、/ʒ/、/r/、/æ/、辅音丛、词尾辅音、长词与不规则拼写；无 IPA 时用拼写估计并标记。
3. **CGM-1.0 学习资料生成层**（`materials.py`）：从已分级词库按学段/主题/指定词选词，生成词卡、练习纸、答案页与 manifest，并由 `validate_materials` 做文件与词条覆盖质检；`text_profile.py` 对配套文本做阶段覆盖与新词画像。所有模板与中文指令原创，不复制教材/词典/第三方例句；详见 [`MATERIALS.md`](MATERIALS.md)。

### 13.1 GAI 公式

\[
\text{ease}=0.45 e_{freq}+0.20 e_{conc}+0.12 e_{len}+0.13 e_{reg}+0.10 e_{pos}
\]

\[
GAI=100\left(0.60\cdot\frac{CJI}{100}+0.40(1-\text{ease})\right)
\]

其中 \(e_{freq}=\mathrm{clip}((zipf-2)/5,0,1)\)，\(e_{conc}=\mathrm{clip}((concreteness-1)/4,0,1)\)，\(e_{len}=\mathrm{clip}(1-(L-2)/10,0,1)\)，语域与词性按表映射；缺失字段用中性值并写入 `gai_missing`。

### 13.2 扩展层的效度边界

- G1–G7 配额、GAI 权重与 `l2_zh_load` 是透明专家启发式，尚未用真实教师/学生数据校准；
- 学习资料模板解决的是「版权洁净、可审计、可扩展的生成管线」，不是替代教师审校；
- 因此对外应表述为「参考学段建议 / 原创教学内容生成工具」，不得宣称官方教材同步或已获得外部效度认证。

## 14. CiJie-2.1 增量层（v1.15）

核心 CGF-1.4 六维公式与冻结边界不变；v1.15 增强「可教性、内容安全、内部预验证与数据闭环」：

1. **GAI-1.1**：在 GAI 排序前加入 `content_flag`（`maturity.py`）：medium/high 暴力、成瘾、成人、严重疾病词默认后置，不删除；教师可在自有产品覆盖。
2. **词形还原**（`lemmatize.py`）：轻量不规则表 + 规则候选（v1.17 加入规则比较级/最高级），用于文本画像与主题匹配；`lemma_id` 自 v1.17 起等于词条自身，不再盲目词干化；不是完整形态学分析器。
3. **内容种子 layer**：`core_content.py` + `core_content_g1.py` + `core_content_g1_plus.py`（v1.17 共 678 条原创中文释义+例句，G1 400/400 全覆盖）、`senses_phrases.py`（32 条多义项 + 30 条短语）；`materials.py` 自动填充并标注覆盖数，未覆盖不编造。
4. **主题层扩充**：v1.16 扩到 41 个主题 + 屈折/派生/复合词启发式；v1.17 覆盖 4,321/15,745 词（27.44%）；仍是种子式主题标签，不是完整语义分类。
5. **AI 模拟预验证**（`ai_validation.py`，AI-VALIDATION-1.0）：合成教师盲评与合成学生 Rasch；明确标注 `synthetic_ai_validation`、`external_validity=false`，只作内部回归与流程自检，详见 [`AI_VALIDATION.md`](AI_VALIDATION.md)。
6. **匿名作答数据闭环**（`feedback.py`，CJI-FEEDBACK-1.0）：最小字段 `participant_id,item_id,correct`，拒绝疑似手机号/邮箱 ID，拟合 Rasch 并输出去标识化汇总；详见 [`DATA_LOOP.md`](DATA_LOOP.md)。

## 15. v1.16 增量层：真实外部效标、自研 G2P 与原创分级文本

核心 CGF-1.4 六维公式与冻结边界不变；v1.16 收口“诚实边界”：

1. **外部效标层**（`external_validation.py`，EXT-AOA-1.0）：用 Wang & Chen (2020) 中国英语学习者 L2 AoA 常模（CC BY 4.0）计算与 CJI/GAI 的 Spearman、Bootstrap 区间与阶段均值；属于真实人类方向性效标，不是课程效度。
2. **构建期 G2P 桥**（`g2p.py`）：优先 Misaki gold/silver 词典，其次本项目拼写变体/词缀/复合规则与手写例外表；不再依赖 eSpeak，输出 `misaki_lexicon_ipa`、`cijie_morph_ipa`、`cijie_rule_ipa`。
3. **原创分级文本层**（`passages.py`，CGM-PASSAGES-1.0）：G1–G6 共 18 篇原创短文/对话/听力脚本，含理解题、词数、词库覆盖率与平均 CJI；不对应任何教材单元。
4. **原创核心内容扩展**：G1 400/400 词原创中文释义与例句全覆盖（v1.16 为 501 条，v1.17 随补词扩至 678 条）；主题扩至 41 个，覆盖 27.44%。
5. **复核队列**：新增 G1–G4 定向人工复核队列，仍不表示人工复核已完成。
## 16. v1.17 增量层：词库深审、G1 词性复核与词形还原收口

核心 CGF-1.4 六维公式、GAI-1.1 公式与 CGM-1.1 模板均未改动；v1.17 是数据质量与可审计性版本：

1. **G1 全量词性复核**（`pos_core_g1.py`）：对 G1 400 个核心词按原创例句与首要中文义项逐词核定首要词性；并修正 106 个 G1 抽象名词的具象度，避免 `ago/ahead/far/clean/cut/go` 被误判为名词。
2. **补词与低置信词显式核定**（`pos_supplement.py`）：对 v1.17 新增的 94 个事实性名称/称谓/感叹词与 38 个原低置信词显式核定词性，使"低置信且无词性"样本清零；词库词性覆盖 95.09%。
3. **词库补全**：`part37.txt` 补 339 个基础/现代常用词；`part38.txt` 补 94 个星期、月份、国籍/语言、国家/城市、节日、称谓与感叹词；按小写词形入表并加显式主题覆盖，避免 `europe→rope` 的子串误判。
4. **词形还原修复**：补全大量不规则动词/过去分词与 `lying/dying/tying/laid` 等映射，并支持规则 `-er/-est/-ier/-iest` 比较级/最高级；`lemma_id` 改为词条自身标识，不再把 `always→alway`、`abacus→abacu` 等词错误词干化。
5. **音标与音节补充**：新增 `syllable_count` / `phoneme_count`；`cod`（/kɑd/）与 `tv`（/ˌtiˈvi/）加入构建期人工校正例外；IPA 覆盖仍 100%；115 个 CMU 多主重音词保留原标注并在审计中披露，不强行改写。
6. **深度审计**（`scripts/audit_lexicon_deep.py` → `reports/v1.17/deep_audit.json`）：自动核对 G1 核心覆盖/词性一致、`lemma_id` 一致性、不规则词形探针、元数据空值、高频 5k/10k 还原覆盖率与多主重音；结果作为可复现验收的一部分。

边界：本层仍是可审计的预标注词库，不是人工词典；G2–G7 没有全量人工释义；主题标签是种子启发式；高频文本缺口主要是有原则排除的专名/缩写/脏话/口语缩合。
