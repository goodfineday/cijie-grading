# 词阶 CiJie v1.55.0 发布报告

- 发布日期：2026-12-25
- 版本：1.55.0（算法 CGF-1.4 / GAI-1.2 / 词频 CiJie-Original-Frequency-1.4，均沿用冻结版本）
- 主题：**可信度收口**——文档真实性清洗、Model Card / Data Card、真实效度分析工具、路线图与归档元数据
- 定位：本轮不增加词条或内容数量，把“项目声称”与“项目证据”对齐，为真实学生数据与产品化补齐可信基础设施。

## 1. 核心变化（v1.54.0 → v1.55.0）

| 项目 | v1.54.0 | v1.55.0 |
|---|---|---|
| 主词库 / IPA | 15,753 / 100% | 15,753 / 100%（不变） |
| 原创核心释义/例句 | 13,907（G1–G6 100%，G7 66.36%） | 13,907（不变） |
| 义项 / 短语 / 合计 | 1,331 / 1,715 / 3,046 | 不变 |
| 用法提示 | 758（526 词） | 不变 |
| 话题索引 | 6,595 行 / 6,333 词 / 40.20% | 不变 |
| 数据契约 | `dist_data/cijie-1.54.0/` | **`dist_data/cijie-1.55.0/`**（11 档 31,100 行不变） |
| 可信度文档 | 分散、部分过期 | **Model Card / Data Card / 真实验证 Playbook / ROADMAP + 一致性检查** |
| 真实效度工具 | 仅 `feedback.py` 数据回路 | **新增 `scripts/real_efficacy_v155.py`** |
| 测试 | 373 OK（skipped=2） | **379 OK（skipped=2）** |

## 2. 新增与修改资产

### 文档与元数据
- `README.md`：新增 v1.55 当前版本区块，重写“实测表现 / 快速开始 / 批量打分 / 词库 / 学段学习包 / 真实效度 / 仓库结构 / 版权与诚实边界 / 引用”章节，清除 v1.15 时代旧计数与口径。
- `LICENSE-DOCS.md`：修正第三方范围，移除已废止的 `wordfreq` / `eSpeak NG` 表述，明确 CMUdict、Misaki、Wang & Chen (2020)。
- `docs/PROVENANCE.md`：前 6 节重写为 v1.55 当前来源矩阵、IPA 边界、复核边界、第三方署名、发布检查清单与审计命令；原 v1.16–v1.27 声明保留为历史存档。
- `docs/MODEL_CARD.md`：模型信息、用途/不适用、因素与公平性、评估指标、伦理隐私、局限与维护；明确“不是官方课标”“高利害”“35.8% GAI 低置信”“synthetic=true / human_review=false”。
- `docs/DATA_CARD.md`：数据规模、来源、标注、质量验证、敏感隐私、使用限制、许可与引用。
- `docs/REAL_VALIDATION_PLAYBOOK.md`：真实作答 CSV/TSV 格式、隐私要求、采集设计、运行命令、指标解读与结论写法；DIF 需单独运行 `python -m cijie dif`。
- `docs/ROADMAP.md`：v1.55 可信度收口 → v1.56 真实效度 → v1.60 产品化 → v1.70 知识结构 → v2.0 标准版；明确当前未完成事项。
- `.zenodo.json`：1.55.0 归档元数据（`other-open`、关键词、related identifier、DOI 尚未生成说明）。
- `CITATION.cff`：版本 1.55.0，摘要重写为当前真实数据（15,753 / 13,907 / 3,046 / 758 / 31,100 / 100% IPA / 外部 AoA 聚合统计 / 无真实学生数据）。
- `docs/COMPLIANCE_AND_CONTENT_v1.55.md` 与 `CHANGELOG.md` 同步记录。
- `NOTICE` 双份（根目录与 `src/cijie/NOTICE`）保持逐字节一致。

### 真实效度分析工具 `scripts/real_efficacy_v155.py`
- 输入：`participant_id,item_id,correct`（CSV/TSV，可选 `group/grade`）；不复制原始日志，只输出聚合报告与词项校准表。
- 流程：`validate_response_log` → `build_response_matrices` → `fit_rasch` → 词项难度、标准误、infit/outfit、分离信度 → Spearman(Rasch, CJI/GAI/zipf) + 2,000 次 bootstrap 95% CI。
- 样本充分性：`pilot` ≥50 人 / ≥100 词 / ≥1,000 次作答；`formal` ≥100 人 / ≥300 词 / ≥10,000 次作答。
- 防误标：
  - `--cohort real` 必须同时带 `--attest-real`，否则返回 `ok=false`、退出码 2；
  - `--cohort synthetic_demo` 强制 `synthetic=true`、`real_evidence=false`；
  - 即使声明真实，样本不足或 Rasch 不收敛时 `real_evidence` 仍为 `false`。
- 合成演示自检（60 人 × 30 词，非真实验证）：Rasch 收敛、题项分离信度 0.9435、ρ(Rasch, CJI)=0.8242（95% CI [0.6222, 0.9156]）、ρ(Rasch, GAI)=0.8003、ρ(Rasch, zipf)=-0.6369、`sample_adequacy=insufficient`、`real_evidence=false`。
- 单测覆盖：阈值边界、未确认真实队列拒绝、合成演示端到端、声明真实但样本不足不误标 `real_evidence=true`。

### 一致性检查 `scripts/doc_consistency_v155.py`
- 校验：README 当前计数（15,753 / 13,907 / 3,046 / 758 / 31,100 / 1,331 / 1,715）、过期计数与旧 `wordfreq` 表述、相对链接存在性、`LICENSE-DOCS.md` 旧第三方表述、`PROVENANCE.md` 当前矩阵旧词、`CITATION.cff` 版本与摘要、`.zenodo.json` 版本匹配、NOTICE 双份一致、四份新文档存在、Model Card 边界；已生成 JSON 报告，`issues=[]`、`ok=true`。

### 构建与数据契约
- 包版本升至 `1.55.0`；数据契约与学习包导出脚本改为读取包版本，避免未来版本漂移。
- `dist_data/cijie-1.55.0/`：8 个 JSONL（lexicon 15,753 / lexicon_clean 15,753 / core_content 13,907 / senses_phrases 3,046 / word_topics 6,595 / usage_notes 758 / content_provenance 13,907 / 及 schema）+ manifest + NOTICE + `stage_packs/`（11 档、23 文件、31,100 行）；manifest `lexicon_version=1.55.0`，stage manifest `version=1.55.0`。

## 3. 审计与测试结果

- 全量单元测试：**379 tests OK（skipped=2）**，含新增 `tests/test_v56.py`。
- `doc_consistency_v155.py`：`ok=true`，`issues=[]`。
- 数据契约复算：主词库 15,753 / 核心 13,907 / 义项+短语 3,046 / 用法 758 / 学习包 31,100 行；manifest sha256 与文件一致。
- 干净虚拟环境装 wheel 冒烟：`cijie 1.55.0 (CGF-1.4)`；Python 校验输出 `1.55.0 1331 1715 758 11`（版本 / 义项 / 短语 / 用法 / 11 档预设）。
- 既有审计脚本（`audit_own_default_v132.py`、`audit_core_content.py`、`verify_provenance_v133.py`、`ai_editorial_review_v133.py`、`license-audit`）继续作为 CI 必过项；本轮不改数据，历史通过结论保持。

## 4. 发布资产

| 资产 | 字节数 | SHA256 |
|---|---:|---|
| `cijie_grading-1.55.0-py3-none-any.whl` | 3,325,902 | `c29ca06246b951335d413ba2ca20c0ccc1b2cf4d74794453d1c1e432ce6c10d1` |
| `cijie_grading-1.55.0.tar.gz` | 3,247,516 | `b7b98ba1f710d4854308a18077aebda9f29b61917f7823231274a6b945405685` |
| `cijie-1.55.0-data-contract.zip` | 9,956,866 | `4a835ea9e0e85ae62bab554dc704d8ce890290226874effe3d09ad850b117a94` |
| `cijie-1.55.0-stage-packs.zip` | 4,525,613 | `f29d909ec623f673524c0f81c151c8225a19248f1961d1901c73ffc46be99229` |

## 5. 诚实边界

- 仓库当前**没有真实学生作答数据**；`real_efficacy_v155.py` 的合成演示只证明工具可运行，不构成真实验证；任何 AI 模拟/辅助内容继续标注 `synthetic=true / human_review=false`。
- 真实逐词增量效度仍**不可得**（缺外部 AoA 逐词原始表）；现有外部效标仅为 Wang & Chen (2020) AoA 聚合相关（n=1,740，ρ(CJI, AoA)=0.469）。
- IPA 覆盖率 100%，但来源为 CMUdict / Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权；不宣称绝对零法律风险。
- 11 档学习包为原创可配置学段预设，**不是官方课标词表**；G7 仍余 1,846 词未覆盖核心。
- 尚未完成：真实学生试测、真人教师双评、律师复核、软著登记、商标检索与注册、Zenodo DOI。