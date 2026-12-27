# 词阶 CiJie v1.74.0 升级说明

发布日期：2026-12-27  
上一正式版本：v1.73.0（2026-12-27）  
算法与主词库：CGF-1.4 / GAI-1.2、15,753 词、IPA 100% 均冻结不变。  
本版主题：**把内容深度建设从初中核心推进到高中核心，并把“下一个缺什么”变成覆盖 11 档学段预设的可执行队列。**

> 诚实声明：本版全部新增义项、短语、英文例句与中文译文均为本项目原创、AI 辅助撰写并经确定性规则校验，统一标注 `synthetic=true / human_review=false`；不是真人审校，不能替代真人教师双评或真实学生试测。11 档预设是项目原创量级锚点，不是官方课标或考试范围。

## 1. 为什么要做这一版

v1.70–v1.73 连续四轮围绕 `junior_core` 扩义项与短语，初中核心的义项/短语覆盖已从 38.11%/34.94% 提升到 52.00%/59.44%。但 `grade_depth_profile_v173.json` 同时暴露出两个结构性问题：

1. **高中学段深度明显偏浅**：`senior_basic` 义项/短语覆盖只有 36.53%/40.37%，`senior_core` 只有 32.17%/35.60%，而高中阶段恰恰是学术阅读、抽象词义与固定搭配需求最强的阶段。
2. **缺口队列只覆盖 `junior_core` 一档**：其它学段“下一个该补哪些词”没有同口径、可排序、可复查的清单，容易凭感觉选词。

v1.74 同时回应这两个问题：新增 40 个 G6 高中核心实词的义项与搭配短语，并把缺口队列扩展到全部 11 档预设。

## 2. 内容扩容：4,284 条义项与短语

- 新增模块：`src/cijie/senses_phrases_v174.py`（聚合与校验）、`senses_phrases_v174_a.py`（20 词 / 26 义项 / 40 短语）、`senses_phrases_v174_b.py`（20 词 / 25 义项 / 40 短语）。
- 新增规模：**51 条义项 + 80 条短语 = 131 条**，覆盖 **40 个 G6 高中核心学术与多义实词**。
- 累计规模：义项/短语由 4,153 条（1,761 + 2,392）增至 **4,284 条（1,812 义项 + 2,472 短语）**。
- 选词依据：`senior_core` 缺口队列中 `grade_band in (G6,G7)`、词长≥4、缺失义项与短语、按 zipf 排序的高频学术/多义实词；**不使用 holdout 探针选词**。
- 代表性词条：especially、particularly、development、frequently、gradually、nevertheless、collection、explanation、impression、successful、understanding、remarkable、intelligence、instruction、friendship、assistance、connection、examination、employment、expedition、description、protection、possibility、observation、individual、mysterious、punishment、unexpected。
- 写法取向：义项释义给常用核心义并做区分（如 `development` 区分“发展；进展”与“新建/开发项目”，`intelligence` 区分“智力；智能”与“情报；信息”）；短语优先高频学术搭配与日常搭配（如 `environmental protection`、`careful observation`、`scientific expedition`、`lasting impression`、`mutual understanding`，只收录能自然用于高中读写场景的表达）。
- 质量规则：每条义项必须含唯一 `sense_id`、词性、中文释义、包含词头的原创英文例句、原创中文译文；每条短语必须含短语、中文释义、包含该短语的原创英文例句、原创中文译文；全部新增英文例句与中文译文精确唯一，且不与既有核心/用法/义项短语层重复；中文译文不接外部机翻、不含英文残留。
- origin：`cijie_original_ai_assisted_v1.74`；许可：`CiJie-Original-Content-1.0`。

## 3. 学段深度变化

| 预设 | 词数 | 用法覆盖 | 义项覆盖（v1.73→v1.74） | 短语覆盖（v1.73→v1.74） |
| --- | ---: | ---: | ---: | ---: |
| `junior_core` | 1,800 | 100.0% | 51.22% → **52.00%** | 58.28% → **59.44%** |
| `junior_basic` | 1,600 | 100.0% | 54.75% → **55.19%** | 62.00% → **62.81%** |
| `senior_basic` | 3,000 | 85.33% | 36.53% → **37.87%** | 40.37% → **42.13%** |
| `senior_selective` | 3,100 | 84.10% | 35.41% → **36.81%** | 39.26% → **41.00%** |
| `senior_core` | 3,500 | 77.37% | 32.17% → **33.31%** | 35.60% → **37.17%** |
| `cet6_core` | 6,000 | 46.43% | 19.95% → **20.62%** | 23.10% → **24.08%** |

`junior_gap_queue_v174.json`：`junior_core` 1,800 词中缺口降至 **1,084 词**，三层完整 **716 词（39.78%）**，缺用法 0 / 缺义项 864 / 缺短语 730；选词不使用 holdout（`selection_basis` 明确含 `"not used"`）。

## 4. 跨预设多学段缺口队列

新增 `scripts/preset_gap_queue_v174.py`，为全部 11 档预设分别生成逐词队列：

- 数据：`reports/v1.18/preset_gap_queues_v174.tsv`（逐词，含 `preset/rank/word/grade_band/zipf/cji/gai/missing_layers/missing_count/usage_n/sense_n/phrase_n/topic_n`）与 `preset_gap_queues_v174.json`（每档汇总、每档前 40 个优先词）。
- 可读版：`docs/GRADE_GAP_QUEUES_v1.74.md`。
- 排序规则：缺失层数多者优先 → zipf 高者优先 → 字母序；不引入新权重，不使用 holdout。
- 关键缺口：`junior_core` 1,084、`senior_basic` 2,210、`senior_core` 2,705、`cet6_core` 5,197；`primary_basic` 300、`primary_core` 471。
- 怎么用：下一轮内容建设先读队列前 40 词，再按“缺义项/缺短语/缺用法”分层补齐；真人教师复核可在此基础上裁剪，而不是把队列当考试范围。


> 口径沿用：用法层 **3,085 条 / 2,822 词**，词频前 2,000 / 3,000 / 5,000 词覆盖 **95.90% / 82.90% / 54.56%**；话题索引 9,314 行 / 8,848 词；原创分级短文 91 篇、预教清单 263 行。

## 5. 全内容层台账、审计与模拟证据（同步重建）

- 全层来源台账：`full_content_provenance_v174.tsv/.json` **23,213 行** = 核心释义/例句 15,753 + 用法 3,085 + 义项短语 4,284 + 短文 91，未归因 0；全部 `CiJie-Original-Content-1.0`，`human_review=true` 为 0。
- 质量审计：`quality_audit_v174.json` `passed=true`；核心 15,753、用法 3,085、义项短语 4,284 的 `example_zh` 覆盖率均为 100%，重复英文例句 0、重复中文译文 0、校验失败 0。
- 逐条审校留痕：`content_review_ledger_v174.tsv` 与 `content_review_summary_v174.json` **23,213 条**全部 `pass_rubric`，reviewer 为 AI 模拟教师（`synthetic=true / human_review=false`），不是真人教师审校。
- 500 条分层模拟双评：`ai_human_sim_review_v174.json` 均分 **4.984**、below4=0、精确一致率 0.9885、PABAK 1.0、加权 kappa 1.0；样本按层分层（core 147 / usage 140 / sense 61 / phrase 61 / passage 91），仍只是模拟。
- 复核优先队列：`content_remediation_queue_v174.json` 标记 1,136 行、导出 300 条，high 0 / medium 403 / low 733。
- 独立留出评估：`holdout_eval_v174.json` 保持 `used_for_selection=false`；`junior_core` 仍为 **65.0%（52/80）**，`senior_core` 98.06%（101/103），`primary_core` / `cet4_core` / `cet6_core` 100%；本版不拿留出集选词，也不粉饰 `junior_core` 短板。
- 教师产品包：`teacher-pack` 导出 7 个文件（含自包含 A4 可打印 `print_pack.html`）与 ZIP；`teacher_pack_review_v174.json` 自动检查 11/11 通过、AI 模拟教师可用性评分 4.5/5、`real_classroom_trial=false`。
- CAT 原型与学习增益模拟：沿用 v1.73 的模拟研究（CAT 600×120，平均 18.185 题，RMSE 0.3457；学习增益模拟 240 人，增益差 4.2978、d=0.8104、保持差 2.7716），全部 `synthetic=true / real_evidence=false`，`calibration_gate.eligible=false`。
- 5 位 AI 模拟专家面板：`ai_expert_panel_v174.json` 综合 4.0/5，readiness=`research_prototype_pre_pilot`；这是模拟评审，不能替代真人专家。
- 学段学习包与数据契约：`dist_data/cijie-1.74.0/` 重建，11 档共 31,100 行，含核心 31,100、含义项 10,599、含短语 12,128、含用法 22,973；数据契约 `senses_phrases=4,284`、`usage_notes=3,085`。
- 登记草稿统计：`registration_stats_v174.json` 更新源码/脚本/测试/文档行数与资产计数；`submitted=false`，仍只是草稿。

## 6. 兼容性与接口

- 包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一为 **1.74.0**。
- 算法常量 CGF-1.4 / GAI-1.2、11 档预设成员、主词库 15,753 词与 IPA 列保持冻结；既有 API/SDK/CLI 接口不删除字段、不改语义。
- 新增数据字段：义项/短语新增条目 origin 为 `cijie_original_ai_assisted_v1.74`；`data/cijie_senses_phrases.tsv` 导出元数据 `version=1.74.0`、origin 同步为 v1.74；`src/cijie/data/cijie_senses_phrases_zh.tsv` 与 `reports/v1.18/sense_translations_v167.json` 同步导出。
- 新增脚本：`scripts/preset_gap_queue_v174.py`；`rebuild_v174.py` 共 27 步（核心 22 + 数据契约/阶段包 2 + 报告 3），全量重建 `ALL STEPS PASSED`。
- 数据契约与阶段包输出目录：`dist_data/cijie-1.74.0/`（运行时生成，不纳入 git 跟踪）。

## 7. 复现

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "F:\词汇分级\src"
Set-Location "F:\词汇分级"
python scripts\rebuild_v174.py
python -m unittest discover -s tests -p "test_*.py"
```

快速检查可先跑 `python scripts\rebuild_v174.py --skip-dist`；该模式仍执行 `doc_consistency_v174.py` 之外的全部核心与报告步骤，因此数据契约相关检查应在完整重建后运行。

## 8. 诚实边界与未完成事项

- **没有真实学生数据**：所有 CAT、学习增益、审校、双评、专家面板均为 AI 模拟或合成数据，`synthetic=true / human_review=false`（或 `synthetic_parameters=true / real_evidence=false`）。
- **没有真人教师双评**：500 条分层双评是 AI 模拟评分员；真人审校工作表 `human_review_worksheet_v174.tsv` 仍为 500 行空白，尚无任何真人填写数据。
- **伦理与未成年人保护**：未有伦理批准、学校审批、监护人同意、学生 assent 或 DPIA 实施记录；相关文件只是待实施模板。
- **法律确权未完成**：软件著作权、作品登记、商标、时间戳/公证、律师意见、Zenodo DOI 均未办理或出具；本版不构成法律意见，不宣称绝对零法律风险。
- **IPA**：按用户决定暂不将 IPA 完全自有版权作为阻塞项，但来源仍如实披露（CMUdict 14,609 / spelling variant 37 / Misaki 1,055 / manual 52）。
- **预设性质**：11 档预设与缺口队列只是项目原创教学量级锚点与优先级工具，不是官方课标、教材词表或考试范围。
- **AI 的边界**：AI 模拟审校、模拟教研和模拟专家只能用于工程自检与材料完善，不能替代真人；成为“伟大项目”所需的真实效度证据，必须在合规前提下开展真实小规模研究。
