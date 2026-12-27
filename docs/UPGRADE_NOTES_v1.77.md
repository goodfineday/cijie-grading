# 词阶 CiJie v1.77.0 升级说明（三层教学目标 · 词性覆盖层 · 深度画像 · 内容质量 · 真人证据工具包）

> 发布日期：2026-12-27。定位：**不继续盲目扩条目，而是把“教什么、缺什么、质量如何、证据到哪一步”做成可审计、可复核、可交界的工程体系**；主词库 15,753 词与 CGF-1.4 / GAI-1.2 保持冻结，内容总量保持核心 15,753、用法 3,145、义项短语 4,535、短文 91。所有 AI 辅助内容仍标注 `synthetic=true / human_review=false`，**没有真实学生数据、没有真人教师评分**；11 档预设与 G1–G7 学段带是项目原创量级锚点，**不是官方课标**；不宣称绝对零法律风险。

## 1. 为什么做 v1.77

v1.76 已把核心、用法、义项短语、短文四层内容与 23,524 行台账补齐，并暴露出真实短板：G4/G5 深度低、AI 模拟评分偏高、真人证据缺失。v1.77 不再扩大条目数，而是集中解决五个结构性问题：

1. **教学口径不够细**：并非每个词都需要义项和短语——名词/动词/形容词需要深度，功能词需要用法，屈折/专名/缩写只需识别。
2. **词性元数据存在少量噪声**：beside/indeed/spoke 等会影响“深度目标”的判断，需要可审计、可回滚的覆盖层，而不是直接改冻结主词库。
3. **缺口优先级不清晰**：33,938 条 depth 缺口与 1,180 条 usage 缺口需要按期望深度、学段权重和词频综合排序，而不是凭感觉选词。
4. **质量检查维度单一**：需要同时检查空译文、重复例句/译文、无中文、译文长度异常、模板化开头、跨层复用与短语逐字覆盖。
5. **真实学段可解码性与真人证据缺位**：91 篇短文需要知道哪些篇目超出本学段可解码阈值；真人教师证据需要可执行的评分表、重叠锚题与成对比较，而不是继续用 AI 评分冒充。

## 2. 三层教学目标（`src/cijie/teaching_tiers_v177.py`）

| 层级 | 适用范围 | 目标 |
|---|---|---|
| `depth` | 名词、动词、形容词（实词） | 需要义项 + 短语，期望深度随词频与学段变化（1–4） |
| `usage` | 副词、介词、代词、限定词、连词、助动词、情态动词、冠词、数词、感叹词 | 需要用法提示；不强制义项/短语 |
| `recognition` | 屈折词形、专名、缩写 | 只需识别；不计入深度缺口 |

- 内置调用 `effective_row()`，自动应用词性覆盖层；`classify_teaching_tier()`、`depth_demand()`、`depth_adequacy()`、`priority_score()` 均为**原创启发式**，不是官方课标或经效度验证的心理测量模型。
- 11 档与 G1–G7 深度画像结果：`reports/v1.18/grade_depth_profile_v177.json`、`docs/GRADE_DEPTH_PROFILE_v1.77.md`。

### 关键读数（`junior_core`，n=1,800）

| 指标 | 数值 |
|---|---:|
| depth 目标 / usage 目标 / recognition 目标 | 1,454 / 314 / 32 |
| depth 义项覆盖 | 62.86% |
| depth 短语覆盖 | 64.86% |
| depth 两层都覆盖 | 49.66% |
| 充分度 ≥ 1 的 depth 词占比 | 40.37% |
| 平均充分度 | 0.6087 |
| usage 目标覆盖 | 100.0% |

### G1–G7 真实学段带读数

| 学段 | depth 目标 | usage 目标 | 义项覆盖 | 短语覆盖 | 充分度≥1 | 平均充分度 |
|---|---:|---:|---:|---:|---:|---:|
| G1 | 256 | 128 | 65.62% | 76.95% | 42.58% | 0.6673 |
| G2 | 352 | 33 | 59.66% | 64.20% | 36.65% | 0.5874 |
| G3 | 1,448 | 87 | 36.12% | 33.43% | 18.85% | 0.3344 |
| G4 | 1,514 | 81 | 7.93% | 8.52% | 4.16% | 0.0811 |
| G5 | 2,378 | 94 | 4.79% | 8.07% | 3.32% | 0.0643 |
| G6 | 3,536 | 236 | 2.80% | 4.02% | 2.26% | 0.0341 |
| G7 | 4,932 | 519 | 0.45% | 1.14% | 0.39% | 0.0079 |

结论：小学段 usage 目标覆盖已满，深度尚可；**G4–G7 的深度不足是真实且巨大的**，v1.77 只做画像和队列，不虚构“已补齐”。

## 3. 可审计词性覆盖层（`src/cijie/lexical_overrides.py`）

- 版本 `OVERRIDE_VERSION = "1.77"`，6 条覆盖：
  `beside→prep`、`indeed→adv`、`spoke→verb/inflected`、`frank→adj`、`yes→interj`、`dear→adj`（保留 adj）。
- 每条覆盖附 `reason / audit_note`；`effective_row()` 返回浅拷贝并标 `lexical_override`，**不写回冻结主词库**；`override_profile()` 明确 `applied_to_core_lexicon=false`、`synthetic=true / human_review=false`。
- 审计脚本 `scripts/lexical_metadata_audit_v177.py`：审计 16 个可疑词头，6 条覆盖、**5 词实际改变**、**3 词移出 depth 层**；输出 `reports/v1.18/lexical_metadata_audit_v177.json` 与 `lexical_overrides_v177.tsv`。

## 4. 优先缺口队列（`scripts/priority_gap_queue_v177.py`）

- 输出 `reports/v1.18/priority_depth_gap_queue_v177.tsv`（33,938 行）、`priority_usage_gap_queue_v177.tsv`（1,180 行）、汇总 `priority_gap_queues_v177.json` 与 `docs/PRIORITY_GAP_QUEUE_v1.77.md`。
- 排序依据：期望深度缺口 × 学段权重 × 词频权重；初/高中学段带对 medium/high 内容敏感词降权排除，不使用 holdout 探针选词。
- 11 档 depth/usage 缺口词数：primary_basic 216/0，primary_core 370/0，junior_basic 714/0，junior_core 867/0，senior_compulsory 1,103/4，senior_basic 1,877/22，senior_selective 1,966/25，senior_core 2,324/41，senior_elective 2,973/67，cet4_core 3,251/89，cet6_core 4,647/191。
- G1–G7 depth/usage 缺口：G1 147/0，G2 223/0，G3 1,189/4，G4 1,429/9，G5 2,270/57，G6 3,460/175，G7 4,912/496。
- **已知不足**：队列头部仍混有文学/书面语料噪声（如 junior_core 的 thought/sir/fellow/lord，G4 的 sergeant/chimney/railroad），只能作为候选优先级，不能直接自动扩写；后续应按学校话题相关性与现代语料权重再调排序。

## 5. 多维内容 lint（`scripts/content_lint_v177.py`）

- 结果：`passed=true`，**blockers=0，advisories=3**（输出 `reports/v1.18/content_lint_v177.json`、`docs/CONTENT_LINT_v1.77.md`）。
- 层统计：core 15,753 / usage 3,145 / sense 1,921 / phrase 2,614；四层 `empty_zh=0`、`duplicate_example=0`、`duplicate_zh_strict=0`、`zh_no_cjk=0`、`zh_length_suspect=0`；core `zh_latin_heavy=2`（提示）。
- 模板开头 Top10 占比 0.086；跨层共享例句 88 条（同词复现 + 词族相关 77，无关跨词仅 11）。
- 短语逐字缺失 522 条均为历史短语允许屈折形态，v1.76+ 新增短语缺失 0（仅作 advisory）。
- 已知技术债：脚本的 `recent_bad` 依赖 `origin` 字段，而 `senses_phrases.tsv` 当前无该列，因此 v1.76+ 短语逐字保障目前仅靠来源模块与规则校验，后续应改为读取 provenance 来源列。

## 6. 分级短文可解码性审计（`scripts/decodability_audit_v177.py`）

- 91 篇（G1–G7 各 13 篇），按主词库原始学段与候选词形还原计算本学段可解码覆盖率，专名单独排除；阈值 95%/98% 仅为内部参考，不是官方分级或学生实测。
- 结果：G1 篇均 own-band 覆盖率 81.81%（最低 62.07%，≥95% 仅 7.69%，≥98% 为 0%）；G2 88.17%（最低 81.03%，≥95% 仅 7.69%）；G3 96.44%（≥95% 69.23%）；G4 96.12%（≥95% 76.92%）；G5 98.63%（≥95% 100%）；G6 99.07%（≥95% 100%）；G7 100%（≥95% 100%）。平均句长 5.42 → 17.24 词。
- **修复队列**：`reports/v1.18/decodability_remediation_v177.tsv` 导出 **31 篇**低于 95% 的篇目（G1 12 / G2 12 / G3 4 / G4 3），含未知词与句长信息，供下一轮改写或预教；本轮**未改写短文正文**，避免未经审校改动既有 91 篇。

## 7. 真人教师证据工具包（`scripts/human_evidence_kit_v177.py`、`analyze_teacher_review_v177.py`）

- 从 v1.76 的 800 行复核表确定性抽样 **240 条主评 + 24 条重叠锚题（10%）**，分派 T1/T2/T3 三位教师；实际 264 条：core 93 / usage 66 / sense 35 / phrase 35 / passage 35；学段 G1 40 / G2 40 / G3 26 / G4 44 / G5 33 / G6 53 / G7 28。
- 另设 **40 对词目难度成对比较**（G2 vs G3 30 对、G1 vs G2 10 对）。
- 评分表含准确度/自然度/适龄度/译文四维 1–5 分、错误标签与评语；所有作答列空白。分析脚本在未填写时如实返回 `status=awaiting_human_data`、`teacher_review_completed=0`、`pairwise_completed=0`，明确 `real_human_data=false`。
- **边界**：这是待实施的空白工具包，不是真人证据；不涉及学生个人数据，不冒充真人评分。

## 8. 逐条复核状态与 SDK

- `scripts/build_review_status_v177.py` 把 v1.76 的 23,524 行 AI 规则审校台账下钻为逐条索引：`data/cijie_review_status_v177.tsv` 与包内 `src/cijie/data/cijie_review_status_v177.tsv`；layer 分布 core 15,753 / usage 3,145 / senses_phrases 4,535 / passage 91；全部 `review_status=ai_simulated_pass_pending_human`、`human_reviewed=false`、`evidence_level=synthetic_ai_assisted`。
- `src/cijie/review_status.py` 提供 `item_review_status(layer, item_id)` 与 `review_status_summary()`；`sdk.lookup_word()` 新增 `content_review_status` 与 `content_human_reviewed` 两个字段；`__init__.py` 同步导出三层分类与状态查询函数。
- 全部条目仍是“AI 模拟通过、待真人复核”，**不能解读为真人认可**。

## 9. 工程收敛与历史修复

- 新增 `scripts/rebuild_v177.py` 作为唯一重建入口（核心导出 + v1.77 专项 + 数据契约 + 项目健康 + 文档一致性）；历史脚本保留但不再作为主入口。
- 修复历史文档损坏：`docs/MODEL_CARD.md`、`docs/DATA_CARD.md` 的 v1.75 历史段落曾被批量替换成 v1.76 数字（4,535/3,145/23,524 等），现恢复为 v1.75 实测（义项短语 4,419=1,873+2,546、用法 3,115/2,852、台账 23,378），并新增 `scripts/history_guard_v177.py` 守卫。
- 发布流程：`out/v173/make_assets_v177.py` 生成五个资产与 SHA-256；`push_api_v177.py` 走 GitHub API 提交；`release_github_v177.py` 上传并校验 digest。

## 10. 诚实边界（未完成事项）

- 没有真实学生数据、没有真人教师评分、没有伦理批准/监护人同意、没有预注册、没有真实 IRT 标定；`calibration_gate.eligible` 保持 `false`。
- 没有律师意见、软件著作权登记、商标、可信时间戳、DOI；不宣称“完全零法律风险”或“已完全确权”。
- IPA 按用户决定暂不作为完全自有版权阻塞项；主词库与内容仍为 AI 辅助原创 + 规则校验（`synthetic=true / human_review=false`）。
- G4–G7 深度缺口、G1/G2 短文可解码性、队列头部噪声与 lint 技术债已在 v1.77 显式记录，**尚未在内容层修复**，列为后续真实迭代任务。

## 11. 验收与产物

- 数据契约 `dist_data/cijie-1.77.0/`（manifest `lexicon_version=1.77.0`，证据画像 `synthetic_ai_assisted`）；学习包 31,100 行（含核心 31,100 / 义项 11,082 / 短语 12,794 / 用法 23,128）。
- 新增报告与文档见 `reports/v1.18/*_v177.json`、`docs/*_v1.77.md`；测试见 `tests/test_v77.py`。
- 全部自动化测试、重建与发布校验结果以 `reports/v1.18/RELEASE_REPORT_v1.77.0.md` 为准。