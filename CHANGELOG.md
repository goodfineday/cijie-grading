# 更新日志

本项目遵循语义化版本；算法规范版本独立标注为 `CGF-x.y`。

## [1.2.0] — 2026-12-22

### 新增

- **每词不确定性区间**：`scoring.estimate_uncertainty(result, n_samples=2000, seed=42)` 与 `analyze_with_uncertainty(...)`；按 \(\sigma_k=0.5\sqrt{1-q_k}\) 做截断正态 Monte Carlo 误差传播，输出 `mean / low / high / stage_probability / median_stage`；CLI `score --interval --samples`、`batch --interval`。
- **嵌套交叉验证与配对 Bootstrap**：`validation.nested_cross_validate`（外层测试折只评一次，训练折内重学权重、选 λ、拟合边界；对照固定先验权重）与 `paired_bootstrap_comparison`；CLI `validate --nested`（需 wordfreq）。
- **双轴与粒度**：`scoring.analyze` 输出 `axes.form / axes.meaning / axes.gap_meaning_minus_form`；新增可选 `lemma`、`sense` 参数与 CLI `--lemma/--sense`、批量列 `lemma/sense`。
- **评分者一致性** `irr.py`：Krippendorff's α（nominal/ordinal/interval，支持缺失）、Cohen's κ（nominal/linear/quadratic）、ICC(2,1)（complete-case 并报告剔除行数）；CLI `irr`。
- **Rasch 扩展**：`fit_rasch` 增加词项/被试标准误、Infit/Outfit MNSQ、被试与词项分离信度。
- **DIF**：`psychometrics.mantel_haenszel_dif`（按总分分层、0.5 校正、ETS A/B/C）；CLI `dif`。
- **Bradley–Terry 置信区间**：`calibration.bradley_terry_bootstrap_ci`（Bootstrap 95% CI 与标准误）。
- **词表数据校验**：`lexicon.validate_lexicon_file` 检查列完整性、重复词、阶段（S1–S6）、具象度（1–5）、不透明度（0–1）、语域与空字段；`load_anchor_lexicon` 拒绝重复词条；CLI `check-lexicon`。
- **工程化**：`wordfreq` 可选依赖固定为 `==3.1.1`；新增 `scripts/check_baseline.py` 冻结指标回归断言；CI 增加编译检查、基线校验、嵌套 CV 冒烟、打包与 `cijie --version` 验证；新增 `reports/v1.2/` 全量 JSON 报告。
- **外部验证协议** `docs/VALIDATION_PROTOCOL.md`：独立评分者、学习者 Rasch 效标、DIF 公平性、预注册、验收阈值、伦理与数据治理。
- 测试由 75 项扩充至 **97 项**（新增 IRR、词表校验、DIF、Rasch 扩展、嵌套 CV/配对 Bootstrap、不确定性、CLI 覆盖）。

### 修复/变更

- **瓶颈可靠性漏洞**：瓶颈项由原始最大维度 \(B=\max_k d_k\) 改为收缩瓶颈 \(B=\max_k[0.5+q_k(d_k-0.5)]\)。v1.1 自动模式下 44/150 锚点、8/60 留出词的瓶颈来自低可靠性维度；修复后完整人工模式结果与冻结边界不变（`[29.6, 42.2, 56.0, 64.8, 72.7]`），自动模式锚点精确 32.0%→32.7%、相邻 85.3%→82.7%，留出集自动模式精确 40.0%→38.3%。
- 聚合方法标识改为 `reliability_weighted_mean_with_shrunk_bottleneck`，新增 `bottleneck_raw_score`、`bottleneck_formula`；版本字符串更新为 `CGF-1.2` / 包 `1.2.0`。
- 全套文档更新为 CGF-1.2。

### 基准（v1.2，开发锚点 150 词，样本内）

- 六维完整：ρ=0.967，精确 78.7%，相邻 99.3%；分层 5 折 CV 精确 78.0%±3.8%、相邻 99.3%±1.5%；Bootstrap 95% CI ρ [0.954, 0.974]、精确 [72.0%, 85.3%]。
- 嵌套 5 折（重学权重+选 λ+拟合边界）：精确 76.0%±6.0%、相邻 99.3%±1.5%；固定先验对照 78.0%，Δ=−2.0 个百分点（保留先验权重）。
- 无词频五维：ρ=0.960，精确 66.7%，相邻 100%。
- 自动标注 + 词频：ρ=0.805，精确 32.7%，相邻 82.7%。
- 零标注：ρ=0.751，精确 49.3%，相邻 73.3%。

### 留出集复评（60 词；v1.1 首次评估，v1.2 复评而非预注册盲测）

- 六维完整 + 词频：ρ=0.953，精确 63.3%，相邻 100%；5 折 CV 精确 56.7%±14.9%；Bootstrap 95% CI ρ [0.920, 0.968]、精确 [50.0%, 75.0%]。
- 无词频五维：ρ=0.956，精确 53.3%，相邻 98.3%。
- 自动标注 + 词频：ρ=0.846，精确 38.3%，相邻 83.3%。

### 已知局限

- 自动标注模式仍只适合预标注/粗排。
- 不确定性区间只传播输入测量误差，不含词频领域偏差、标签体系或模型结构偏差。
- 独立评分者、真实学习者作答与外部常模数据尚未收集；IRR/Rasch/DIF 工具已就绪并经合成数据测试，但不等同于外部效度已验证。
- 当前 150 词规模下数据驱动权重的嵌套精确率不优于先验权重，默认权重保持不变。

## [1.1.0] — 2026-12-22

### 新增

- **证据可靠性折减**：`RELIABILITY` 系数（P 拼写估计 0.40、M 0.40、C 自动 0.35、X 自动 0.45；其余直接测量 1.00），有效权重 \(w_k q_k\)，输出每个维度的 `weight / reliability / effective_weight`；`evidence_ratio` 改为有效权重占比。
- **权重与边界再校准**：默认 `balanced` 权重调整为 `F .30 / P .08 / O .10 / M .06 / C .15 / X .31`；锚点冻结边界更新为 `[29.6, 42.2, 56.0, 64.8, 72.7]`。
- **形态模块重写**：后缀优先、最多 2 轮剥离；新增词首辅音丛合法性校验（`VALID_ONSET2/3`、`plausible_stem`）、`MORPH_OPAQUE` 不透明词保护与 `opaque` 输出字段。
- **自动标注器** `autolabel.py`：`auto_annotate(word, zipf)` 输出词性/语域/具象度候选；`analyze(..., auto_annotate=True)` 接入并按低可靠性折减；`python -m cijie autolabel-eval` 公开覆盖率与准确率。
- **学习画像** `profiles.py`：`balanced / receptive / productive` 三套权重与各自冻结边界；`analyze(..., profile=...)` 与 CLI `--profile`。
- **验证工具** `validation.py`：按阶分层 K 折交叉验证（每折重拟合边界）、分类指标与混淆矩阵、Bootstrap 置信区间；CLI `validate`。
- **心理测量工具** `psychometrics.py`：纯 Python 高斯消元、岭回归闭式解、六维权重学习（含留一 CV）、Rasch 1PL（交替 Newton，极端被试/题项剔除）；CLI `fit-weights`、`rasch`。
- **留出集** `data/holdout_lexicon.tsv`：60 个原创词（每阶 10 个，含原创音标、标注与例句），参数冻结后盲测。
- 新 CLI 参数：`benchmark --auto`、`score/batch --auto-annotate`、`--profile`；批量输出新增 `profile` 与 `auto_annotated` 列。
- 测试由 45 项扩充至 **75 项**（新增自动标注、验证、心理测量与 CLI 覆盖）。
- 文档全面更新为 CGF-1.1。

### 变更

- 默认证据充分度与置信度阈值沿用 0.85 / 0.55，但因可靠性折减：完整人工六维为 0.964（高），无词频五维为 0.664（中），仅拼写零标注为 0.156（低），自动标注 + 词频为 0.638（中）。
- `stage_for(cji, boundaries=None)` 支持按画像传入边界；`analyze` 输出新增 `profile` 与 `auto_annotated`。
- `docs/ALGORITHM.md`、`docs/CALIBRATION.md`、`docs/COPYRIGHT.md`、`README.md` 同步 CGF-1.1 数据与说明。

### 基准（开发锚点 150 词，样本内）

- 六维完整证据：ρ = 0.967，精确 78.7%，相邻阶 99.3%；5 折交叉验证精确 78.0% ± 3.8%、相邻 99.3% ± 1.5%；Bootstrap 95% CI ρ [0.954, 0.974]。
- 无词频五维：ρ = 0.960，精确 66.7%，相邻 100%。
- 自动标注 + 词频（无 IPA/无人工标注）：ρ = 0.805，精确 32.0%，相邻 85.3%（仅适合预标注/粗排）。
- 零标注：ρ = 0.751，精确 49.3%，相邻 73.3%。

### 留出集盲测（60 词，冻结后仅评一次）

- 六维完整 + 词频：ρ = 0.953，精确 63.3%，相邻 100%。
- 无词频五维：ρ = 0.957，精确 53.3%，相邻 98.3%。
- 自动标注 + 词频：ρ = 0.845，精确 40.0%，相邻 83.3%。

### 已知局限

- 自动标注模式精度明显低于人工模式，不应作为正式分级依据。
- 锚点与留出集作者相同、缺少独立评分者与真实学习者数据；留出集精确命中说明存在泛化衰减，误差集中在相邻阶边界。
- 画像权重为专家先验，Rasch 工具尚未接入真实学生作答数据。

## [1.0.0] — 2026-12-22

### 新增

- 六维六阶词汇难度分级算法 **CGF-1.0**（词阶 CiJie）：F 频率与接触度、P 语音负荷、O 正字法负荷、M 形态负荷、C 语义抽象度、X 句法-语用负荷。
- 证据可插拔与权重重新归一化；加权均值 + 瓶颈项聚合（λ = 0.25）；证据充分度与置信度输出。
- 六阶体系 S1 萌发阶 – S6 学术阶，冻结边界 `[26.7, 41.4, 56.0, 63.0, 70.8]`。
- 原创锚点词表 `data/anchor_lexicon.tsv`（150 词，每阶 25 词，含音标、标注与原创例句）。
- 命令行：`score` / `batch` / `corpus` / `benchmark` / `calibrate` / `demo`。
- 校准工具：Spearman、相邻阶中位数中点边界、Bradley–Terry（MM 迭代）。
- 文档：算法规范、校准报告、版权与合规白皮书。
- 45 项标准库单元测试与 GitHub Actions CI。

### 基准（样本内）

- 六维完整证据：Spearman ρ = 0.9420，精确命中 72.0%，相邻阶以内 97.3%。
- 无词频五维：Spearman ρ = 0.9277，精确命中 62.0%，相邻阶以内 94.0%。

### 已知局限

- 权重与边界为锚点内拟合，需独立数据外部验证。
- 形态切分与拼写语音估计为启发式代理。