# 词阶 CiJie v1.76.0 升级说明

发布日期：2026-12-27  
上一正式版本：v1.74.0（2026-12-27）  
算法与主词库：CGF-1.4 / GAI-1.2、15,753 词、IPA 100% 均冻结不变。  
本版主题：**高中学段深度再补 + 高中 G6/G7 用法补强 + 初中/高中双学段教师包与 AI 模拟端到端走查。**

> 诚实声明：本版全部新增义项、短语、英文例句、中文译文与用法提示均为本项目原创、AI 辅助撰写并经确定性规则校验，统一标注 `synthetic=true / human_review=false`；不是真人审校，不能替代真人教师双评或真实学生试测。11 档预设是项目原创量级锚点，不是官方课标或考试范围。

## 1. 为什么要做这一版

v1.74 把高中 G6 缺口词的义项/短语和跨 11 档预设缺口队列建立起来，但 `grade_depth_profile_v174.json` 仍显示：`senior_basic` 义项/短语覆盖 37.87%/42.13%、`senior_core` 33.31%/37.17%，且 G6/G7 用法层只有 362/134 条；同时教师产品包 demo 只覆盖初中 `junior_core`，高中教师缺少同口径的 40 词样包与走查记录。

v1.76 按 v1.74 专家面板 P1 建议继续推进：

1. 从 `senior_core` 缺口队列再精选 **40 个 G6/G7 高中核心学术与多义实词**，补齐义项与短语；
2. 为 **30 个 `usage_n=0` 的高中 G6/G7 词**新增用法易错提示，补强高学段搭配深度；
3. 把教师包评审升级为 **初中 `junior_core` + 高中 `senior_core` 双学段 40 词演示包**，并新增 AI 模拟教师/学生端到端走查（教师包、SDK 检索、CAT CLI）。

## 2. 内容扩容：4,535 条义项与短语 + 3,145 条用法

- 新增模块：
  - `src/cijie/senses_phrases_v176.py`（聚合与元数据）；
  - `senses_phrases_v176_a.py`（20 个 G6 词 / **27 义项 + 34 短语**）；
  - `senses_phrases_v176_b.py`（8 个 G6 + 12 个 G7 词 / **34 义项 + 40 短语**）。
- 新增规模：**61 条义项 + 74 条短语 = 135 条**，覆盖 **40 个 G6/G7 高中核心实词**（28 个 G6 + 12 个 G7）。
- 累计规模：义项/短语由 4,284 条（1,812 + 2,472）增至 **4,535 条（1,921 义项 + 2,614 短语）**，G6 861 条 / G7 197 条。
- 目标词：experience、conversation、influence、difference、importance、comfortable、permission、everywhere、thoroughly、delightful、acquaintance、disappointment、department、distribution、experienced、accordingly、educational、additional、intellectual、settlement、association、extraordinary、intelligent、invitation、neighborhood、community、reasonable、attractive、consequently、unfortunately、considerably、deliberately、industrial、institution、previously、significance、commercial、inspiration、applicable、significant。
- 用法新增：`sources/v1.76/usage_new_a.txt` **30 条**原创用法（27 个 G6 + 3 个 G7），字段为“词头｜词性｜搭配｜搭配中文义｜中国学生易错点｜语域｜原创例句｜中文译文”；用法层由 3,085 条 / 2,822 词增至 **3,145 条 / 2,852 词**，学段分布 G6 389 / G7 137，top2000/top3000/top5000 覆盖 **95.95% / 83.47% / 55.08%**。
- 写法取向：义项给常用核心义并区分（如 `comfortable` 区分“舒适的”与“自在的”，`department` 区分“部门”与“大学的系”，`significance` 区分“重要性”与“文化含义”）；短语优先高频学术与日常搭配（如 `gain experience`、`positive influence`、`of great importance`、`educational institution`、`draw inspiration from`、`significant progress`）。
- 质量规则：每条义项含唯一 `sense_id`、词性、中文释义、包含词头的原创英文例句与原创中文译文；每条短语含短语、中文释义、逐字包含该短语的原创英文例句与原创中文译文；全部新增英文例句与中文译文精确唯一，且不与既有核心/用法/义项短语层重复；中文译文不接外部机翻、不含英文残留。
- origin：`cijie_original_ai_assisted_v1.76`；许可：`CiJie-Original-Content-1.0`。

## 3. 学段深度变化

| 预设 | 词数 | 用法覆盖 | 义项覆盖（v1.74→v1.76） | 短语覆盖（v1.74→v1.76） |
| --- | ---: | ---: | ---: | ---: |
| `junior_core` | 1,800 | 100.0% | 52.00% → **53.94%** | 59.44% → **62.06%** |
| `junior_basic` | 1,600 | 100.0% | 55.19% → 55.50% | 62.81% → 63.50% |
| `senior_basic` | 3,000 | 85.33% → **85.83%** | 37.87% → **38.90%** | 42.13% → **43.53%** |
| `senior_selective` | 3,100 | 84.10% → **84.74%** | 36.81% → **37.94%** | 41.00% → **42.48%** |
| `senior_core` | 3,500 | 77.37% → **78.23%** | 33.31% → **34.40%** | 37.17% → **38.60%** |
| `cet6_core` | 6,000 | 46.43% → **46.93%** | 20.62% → **21.25%** | 24.08% → **25.00%** |

`junior_gap_queue_v176.json`：`junior_core` 1,800 词中缺口降至 **812 词**，三层完整 **756 词（48.21%）**，缺用法 0 / 缺义项 619 / 缺短语 561；选词不使用 holdout（`selection_basis` 明确含 `"not used"`）。

## 4. 双学段教师产品包与端到端走查

- `teacher_pack_review_v176.py` 生成并评审两个 40 词演示包：
  - `out/v176/teacher_demo_junior/`（`junior_core` 预设 40 词；用法 40 / 义项 18 / 短语 25 词）；
  - `out/v176/teacher_demo_senior/`（直接选用 v1.76 新增 40 个 G6/G7 词；用法 40 / 义项 40 / 短语 40 词，验证三层完整性）。
- 每个演示包输出 7 个文件（含自包含 A4 可打印 `print_pack.html`）+ `manifest.json` + 同名确定性 ZIP；`teacher_pack_review_v176.json` 共 **22/22** 项自动检查通过，AI 模拟教师可用性综合 **4.583/5**，`real_classroom_trial=false`。
- 新增 `scripts/teacher_workflow_walkthrough_v176.py` → `reports/v1.18/teacher_workflow_walkthrough_v176.json` 与 `docs/TEACHER_WORKFLOW_WALKTHROUGH_v1.76.md`：4 个 AI 模拟 persona（初中教师、高中教师、初中学生、高中学生）走查双学段教师包、40 个 v1.76 词头的 SDK `lookup_word` 检索（40/40）与 CAT CLI `start→answer→status` 流程（2 条流程均完成，18 题）；全部标注 `synthetic=true / human_review=false`，不冒充真人。
- `teacher-pack` CLI/SDK 接口、既有文件格式与确定性 ZIP 行为保持不变；高中演示包使用 `words=` 自定义词表入口，不改变预设成员。

## 5. 全内容层台账、审计与模拟证据（同步重建）

- 全层来源台账：`full_content_provenance_v176.tsv/.json` **23,524 行** = 核心释义/例句 15,753 + 用法 3,145 + 义项短语 4,535 + 短文 91，未归因 0；全部 `CiJie-Original-Content-1.0`，`human_review=true` 为 0。
- 质量审计：`quality_audit_v176.json` `passed=true`；核心 15,753、用法 3,145、义项短语 4,535 的 `example_zh` 覆盖率均为 100%，重复英文例句 0、重复中文译文 0、校验失败 0。
- 逐条审校留痕：`content_review_ledger_v176.tsv` 与 `content_review_summary_v176.json` **23,524 条**全部 `pass_rubric`，reviewer 为 AI 模拟教师（`synthetic=true / human_review=false`），不是真人教师审校。
- 800 条分层模拟双评：`ai_human_sim_review_v176.json` 均分 **4.9916**、below4=0、精确一致率 0.988、PABAK 1.0、加权 kappa 1.0；样本按层分层（core 147 / usage 140 / sense 61 / phrase 61 / passage 91），仍只是模拟。
- 复核优先队列：`content_remediation_queue_v176.json` 标记 1,136 行、导出 300 条，high 0 / medium 403 / low 733。
- 独立留出评估：`holdout_eval_v176.json` 保持 `used_for_selection=false`；`junior_core` 仍为 **65.0%（52/80）**，`senior_core` 98.06%（101/103），`primary_core` / `cet4_core` / `cet6_core` 100%；本版不拿留出集选词，也不粉饰 `junior_core` 短板。
- CAT 原型与学习增益模拟：CAT 600×120，平均 18.185 题，RMSE 0.3457（固定 20 题 0.4067）；学习增益模拟 240 人，增益差 4.2978、d=0.8104、保持差 2.7716；全部 `synthetic=true / real_evidence=false`，`calibration_gate.eligible=false`。
- 5 位 AI 模拟专家面板：`ai_expert_panel_v176.json` 综合 4.0/5，readiness=`research_prototype_pre_pilot`；这是模拟评审，不能替代真人专家。
- 学段学习包与数据契约：`dist_data/cijie-1.76.0/` 重建，11 档共 31,100 行，含核心 31,100、含义项 11,082、含短语 12,794、含用法 23,128；数据契约 `senses_phrases=4,535`、`usage_notes=3,145`。
- 登记草稿统计：`registration_stats_v176.json` 更新源码/脚本/测试/文档行数与资产计数；`submitted=false`，仍只是草稿。
- 话题索引 9,314 行 / 8,848 词（覆盖 56.17%）；原创分级短文 91 篇、预教清单 263 行；`junior_core` 话题覆盖 54.56%。

## 6. 兼容性与接口

- 包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一为 **1.76.0**。
- 算法常量 CGF-1.4 / GAI-1.2、11 档预设成员、主词库 15,753 词与 IPA 列保持冻结；既有 API/SDK/CLI 接口不删除字段、不改语义。
- 新增义项/短语 origin 为 `cijie_original_ai_assisted_v1.76`；`data/cijie_senses_phrases.tsv` 导出元数据 `version=1.76.0`、origin 同步为 v1.76；`src/cijie/data/cijie_senses_phrases_zh.tsv` 与 `reports/v1.18/sense_translations_v167.json` 同步导出；`data/cijie_usage_notes.tsv` 与包内副本同步。
- `scripts/export_usage_v171.py` 的批次目录新增 `sources/v1.76`；`scripts/rebuild_v176.py` 共 28 步（核心 23 + 数据契约/阶段包 2 + 报告 3），全量重建 `ALL STEPS PASSED`。
- 数据契约与阶段包输出目录：`dist_data/cijie-1.76.0/`（运行时生成，不纳入 git 跟踪）。

## 7. 复现

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "F:\词汇分级\src"
Set-Location "F:\词汇分级"
python scripts\rebuild_v176.py
python -m unittest discover -s tests -p "test_*.py"
```

快速检查可先跑 `python scripts\rebuild_v176.py --skip-dist`；该模式仍执行 `doc_consistency_v176.py` 之外的全部核心与报告步骤，因此数据契约相关检查应在完整重建后运行。

## 8. 诚实边界与未完成事项

- **没有真实学生数据**：所有 CAT、学习增益、审校、双评、专家面板均为 AI 模拟或合成数据，`synthetic=true / human_review=false`（或 `synthetic_parameters=true / real_evidence=false`）。
- **没有真人教师双评**：800 条分层双评是 AI 模拟评分员；真人审校工作表 `human_review_worksheet_v176.tsv` 仍为 800 行空白，尚无任何真人填写数据。
- **伦理与未成年人保护**：未有伦理批准、学校审批、监护人同意、学生 assent 或 DPIA 实施记录；相关文件只是待实施模板。
- **法律确权未完成**：软件著作权、作品登记、商标、时间戳/公证、律师意见、Zenodo DOI 均未办理或出具；本版不构成法律意见，不宣称绝对零法律风险。
- **IPA**：按用户决定暂不将 IPA 完全自有版权作为阻塞项，但来源仍如实披露（CMUdict 14,609 / spelling variant 37 / Misaki 1,055 / manual 52）。
- **预设性质**：11 档预设与缺口队列只是项目原创教学量级锚点与优先级工具，不是官方课标、教材词表或考试范围。
- **AI 的边界**：AI 模拟审校、模拟教研、模拟走查和模拟专家只能用于工程自检与材料完善，不能替代真人；成为“伟大项目”所需的真实效度证据，必须在合规前提下开展真实小规模研究。

## v1.76 口径与证据分级补充

- **教学有效目标**：v1.76 新增 `teaching_targets.py`，排除功能词、数词、感叹词、屈折/专名/缩写，教学覆盖与缺口队列均按教学有效目标口径重算。
- **evidence_level**：v1.76 新增 `evidence.py`，当前 `evidence_level=synthetic_ai_assisted`、`human_reviewed=false`、`calibrated=false`；SDK/数据契约/阶段包/健康报告统一透传。
- 800 条 AI 模拟审校中 159 条（19.88%）为双评，均分 4.9916，精确一致率 0.9969；仍不是真人审校。

