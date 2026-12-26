# 词阶 CiJie 路线图（v1.67 → v2.0）

> v1.67 当前版本：用法层 2,535 条 / 2,303 词（top2000/3000/5000 覆盖 92.00%/72.77%/45.62%），义项/短语 3,295 条（1,452 + 1,843，全部含唯一中文译文），分级短文 77 篇（每学段 11 篇），话题索引 9,166 行 / 8,744 词（55.51%），80 条增量语义双评（均分 4.994，不是真人双评），AI 模拟审校留痕 21,660 条（synthetic=true / human_review=false），2PL/信度/MH-DIF 模拟效度自检（synthetic_demo，不是真实学生数据）；所有 AI 辅助内容 `human_review=false`、例句中文译文 `example_zh` 全覆盖；没有真实学生数据。


> 原则：**不再以“词条更多”作为主要目标**。下一阶段的重点是真实学习效度、可信度收口、产品化接口与生态建设。状态标注：`已完成` / `进行中` / `待真实数据` / `待外部资源`。

## v1.55 — 可信度收口版（历史版本）

- **文档真实性清洗** `已完成`：重写 README 当前状态章节；修正 `LICENSE-DOCS.md` 与 `docs/PROVENANCE.md` 中已废弃的 `wordfreq`/`eSpeak` 表述；新增自动一致性检查 `scripts/doc_consistency_v155.py`。
- **可信度资产** `已完成`：发布 `docs/MODEL_CARD.md`、`docs/DATA_CARD.md`、`docs/REAL_VALIDATION_PLAYBOOK.md` 与本路线图；准备 `.zenodo.json` 归档元数据。
- **真实效度工具** `已完成`：`scripts/real_efficacy_v155.py`，把匿名作答日志转为 Rasch 难度、CJI 相关、bootstrap 置信区间与样本充分性报告；严格区分真实数据与合成演示。
- **CI 加固** `已完成`：CI 增加文档一致性检查、全量内容审计、来源核验与真实效度工具自检。

## v1.65 — 可复现性、高学段深度、独立验证与法律材料包（当前版本）

- **可复现性修复** `已完成`：`sources/v1.64/`（41 个文件）与 `sources/v1.65/` 入库；`scripts/export_usage_v165.py`、`export_senses_phrases_v165.py`、`rebuild_v165.py` 支持干净克隆重建；数据契约与学习包重建至 `dist_data/cijie-1.65.0/`。
- **高学段学习深度** `已完成`：用法层 **2,135 条 / 1,903 词**（G6 283 / G7 86，+260 条学术用法）；义项/短语 **3,146 条（1,371 + 1,775）**，全部含唯一中文译文（G6 573 / G7 100）。
- **分级短文与话题精度** `已完成`：短文 **49 篇**（每学段 7 篇，全部含译文与理解题）；话题索引 **8,829 行 / 8,412 词（53.40%）**，修复明确误标；新增 98 条 AI 模拟教师话题金标准（样本内三项 100%，非全库精确率）。
- **独立验证与金标准** `已完成`：三套独立留出探针（primary 60 / junior 80 / academic 103，`used_for_selection=false`）；`primary_core` 100%、`junior_core` **65.0%**、`senior_core` **98.06%**、cet4_core/cet6_core 100%；42 条语义金标准均分 4.982（3 条非满分已披露）；均为 AI 模拟，不是真人。
- **全量审计与留痕** `已完成`：`quality_audit_v165.json` `passed=true`；`content_review_ledger_v165.tsv` **21,083 条**全部 `pass_rubric`（synthetic）；`passage_quality_v165.json`、`content_quality_v165.json`、`project_health_v165.json`、`doc_consistency_v165.py`。
- **法律权属材料包** `已完成（草稿）`：资产 SHA-256 清单与 `docs/legal/` 七份材料；**未提交、未生效**。
- **仍待真实数据/外部资源** `待真实数据`：真人教师双评（尤其 `junior_core` 65.0% 短板与 3 条语义非满分项）；真实学生试测；外部独立复现/第三方效度；律师正式意见、软著登记、商标注册、可信时间戳/公证、Zenodo DOI；产品化与未成年人合规落地；音标完全自有化（按用户决定暂缓，不作为阻塞项）。

## v1.64 — 内容深度、全量译文与逐条审校留痕版（历史版本）

- **用法层扩容** `已完成`：新增 564 条原创用法提示，1,875 → **1,875 条 / 1,643 词**；高频前 2,000 覆盖 51.8% → **80.0%**。
- **义项/短语译文全覆盖** `已完成`：3,046 条全部含 `example_zh`，唯一译文 3,046、0 重复。
- **话题索引扩容** `已完成`：8,767 行 / 8,347 词（**52.99%**）；规则式线索，功能词不补标。
- **分级短文** `已完成`：**35 篇**（G1–G7 每学段 5 篇），全部含中文译文与理解题。
- **审校留痕** `已完成`：20,709 条逐条台账，全部 `pass_rubric`，`synthetic=true / human_review=false`（不是真人审校）。
- **工程与文档** `已完成`：`tests/test_v64.py`、健康总览与文档一致性脚本、合规与真人试测协议。
- **待真实数据**：真人教师双评、真实学生试测、外部独立复现；律师复核、软著、商标、DOI；话题线索精确化与全量覆盖；音标完全自有化（暂缓）。

## v1.64 — 原创例句中文译文全覆盖与例句质量优化版（历史）

- **核心译文全覆盖** `已完成`：新增 `src/cijie/data/cijie_example_zh.tsv`（15,753 条），`core_content.py` 合并、`data/cijie_core_content.tsv` 重建为 15,753 行 / 0 空译文；全部为本项目 AI 原创撰写，未接外部机翻接口（`synthetic=true / human_review=false`）。
- **用法译文全覆盖** `已完成`：`data/cijie_usage_notes.tsv` 与包内副本新增第 9 列 `example_zh`（1,875 行 / 0 空）；`usage_notes.py` 列定义、来源 `cijie_original_synthetic_v1.52-v1.64` 与校验同步。
- **例句质量定点优化** `已完成`：新增 `src/cijie/content_overrides_v163.py`（buff/dislike/maroon/cubit/clatter）；修正 `hard/mother/serious` 三条用法例句及译文；`quality_audit_v163.json` `passed=true`（17,064 条 0 失败）。
- **全链路与报告** `已完成`：SDK / XLSX / Anki / Quizlet / HTML / 小程序 / 数据契约 / 11 档学习包同步 `example_zh`；刷新 `content_quality_v163.json`、`project_health_v163.json`、`ai_simulated_review_v163.json`；重建 `dist_data/cijie-1.63.0/` 与学习包 31,100 行。
- **仍待真实数据/外部资源** `待真实数据`：真实学生试点、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险；G2/G3 均值轻微倒挂继续披露；义项/短语例句尚未配中文译文（下一版本候选）。

## v1.62 — 学段预设锚点优先与用法层规范化版（历史版本）

- **学段预设重构** `已完成`：`select_school_preset(..., policy="v1.62")` 改为锚点优先——锁定 G1/G2 → 纳入受 CJI 上限约束的学段锚点 → 剩余席位按 `zipf + 0.10(base)/0.02(derived)/−0.50(inflected/proper/abbreviation) + 0.03(academic)` 排序；移除 22 话题统一 +0.65 与种子 +10。11 档全部 `selected == target`、核心 100%；探针 小学 100% / 初中 99.35% / 高中 100% / 高中阶梯 100%。旧 `policy="v1.59"` 保留兼容。
- **用法易错层修复与规范化** `已完成`：修正 `hard/hardly ever`、`spend time doing`、`Mother's Day`、`serious + noun`；1,875 条全量统一受控词性、严格词头校验（非子串）、学段带重算；`quality_audit_v162.json` 0 问题；top500/top1000/top2000/top3000 用法覆盖 100%/99.8%/51.8%/35.0%。
- **证据刷新** `已完成`：`curriculum_alignment_v162.json`、`content_quality_v162.json`、`validity_evidence_v162.json`、`external_validation_v162.json`、`curriculum_matrix_v162.json`、`project_health_v162.json`、`ai_simulated_review_v162.json`（全量 1,875 条 AI 模拟审校通过，非真人）。
- **对外口径与数据契约** `已完成`：`CITATION.cff`（许可改 `other-open` 并分层说明）、`.zenodo.json`、`NOTICE`、Data Card、Model Card、SDK、README 同步 1.62.0；重建 `dist_data/cijie-1.62.0/` 与 11 档学习包（31,100 行，含用法 10,123 行）。
- **仍待真实数据/外部资源** `待真实数据`：例句中文译文 0 条；真实学生试点、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险；G2/G3 均值轻微倒挂继续披露。

## v1.61 — 高频用法深度 SLA 版（历史版本）

- **用法易错层扩容** `已完成`：面向 top1000 全部 553 个用法缺口词新增 553 条原创提示（`usage_notes_v161_a…e.py`），用法层 758→**1,875 条**、覆盖 526→**1,079 词**；每条含搭配、中文 L1 负迁移提示、语域与原创例句。
- **高频 SLA** `已完成`：top500 **100%**、top1000 **99.8%**、top2000 **51.8%**、top3000 **35.0%**，全部达到或超过 v1.70 深度 SLA（90%/70%/50%/35%）。
- **质量与审计** `已完成`：`validate_usage_notes` 0 问题；1,875 条例句精确重复 0；`quality_audit_v161.json` `passed=true`；AI 模拟审校抽样 240 条 0 失败（`synthetic=true / human_review=false`）。
- **数据与测试** `已完成`：重建 `dist_data/cijie-1.61.0/` 与 11 档学习包（31,100 行，含用法 10,172 行）；新增 `tests/test_v61.py`，全量 446 项通过（skipped=2）。
- **仍待真实数据/外部资源** `待真实数据`：例句中文译文 0 条；真实学生试点、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。

## v1.60 — G7 核心内容全量补齐版（历史版本）

- **G7 缺口清零** `已完成`：新增 1,846 条 G7 原创中文释义与英文例句（`core_content_v160_g7a…g7j.py`），核心内容 15,753/15,753，G1–G7 覆盖率全部 100%。
- **质量与台账** `已完成`：全库例句精确重复 0、每条含词头；来源台账 15,753 条，新 1,846 条为批次 1.60、`synthetic=true / human_review=false`；`quality_audit_v160.json` `passed=true`。
- **AI 模拟审校** `已完成`：确定性抽样 384 条规则审校 0 失败（`ai_simulated_review_v160.json`），明确标注不是真人审校。
- **报告、数据契约与测试** `已完成`：刷新内容质量、学段对齐、效度与健康报告；重建 `dist_data/cijie-1.60.0/`（31,100 行学习包）；新增 `tests/test_v60.py`，全量 439 项通过（skipped=2）。
- **仍待真实数据/外部资源** `待真实数据`：例句中文译文 0 条；真实学生试点、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。

## v1.59 — 正确性总收口版（历史版本）

- **标准 IPA 重建** `已完成`：15,753 词 IPA 100%，来源分布与审计见 `reports/v1.18/ipa_audit_v159.json`。
- **复习闭环、学段梯度、词元/SDK、原子导出** `已完成`：答错统一次日复习、`attempt_id` 幂等；小学/初中排除敏感标记，高中/CET 按学段保留；屈折形归并基础词元；短语挂全部实词中心词；学习包 staging + 回滚。
- **数据与测试** `已完成`：`dist_data/cijie-1.59.0/`；`tests/test_v59.py`；全量 432 项通过（skipped=2）。

## v1.58 — 正确性修复、现代主题学段覆盖与同形词原创内容（历史版本）

- **复习闭环正确性修复** `已完成`：乱序作答稳定排序不回滚；重复导入幂等、冲突报错；拒绝早于创建日期/上次复习日期的记录；状态校验覆盖结构/阶段/计数/正确率/严格日期；`attempts` 封顶同步封顶 `correct`；薄弱词上限不再被诊断截断为 0；初高中及以上新词优先 G3+。
- **导出确定性** `已完成`：JSON/HTML/计划/清单统一 LF 与原子写入；XLSX 固定时间戳与排序条目，重复导出字节一致；小程序 7 天计划均分余数（15 词 3/2/2/2/2/2/2）；导出前清理旧生成产物、保留用户自定义文件。
- **学段预设现代主题覆盖** `已完成`：初高中及以上 9 档改为固定学段配额 + 原创现代种子/主题加权 + 核心内容覆盖过滤；`technology / data / software / climate / pollution / volunteer / stress / sustainable / innovation / globalization / assessment / algorithm / digital` 全部进入 `junior_basic`、`junior_core` 及高中各档、CET4、CET6；`senior_core` 不再被旧词频尾部词挤占；总量与既有学段口径保持，仍为原创可配置预设，不是官方课标。
- **同形词元数据与原创内容** `已完成`：修正 `found / may / march / august / polish / china / saw / lay / rose / shot / spoke / thought / bit / felt / drunk / had / was` 共 17 个词条的 `entry_type / lemma / word_family_id / pos` 与原创核心释义/例句；来源台账标记 `content_overrides_v158`。
- **验证与文档** `已完成`：新增 `scripts/quality_audit_v158.py`、`reports/v1.18/upgrade_audit_v158.json`、`docs/UPGRADE_NOTES_v1.58.md` 与 `reports/v1.18/RELEASE_REPORT_v1.58.0.md`；扩展 `tests/test_v58.py` 覆盖 v1.58 回归；重建 `dist_data/cijie-1.58.0/` 数据契约与 11 档学习包。
- **仍待真实数据** `待真实数据`：真实学生匿名试点、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；G7 核心覆盖仍为 66.36%（3,641/5,487）；不宣称绝对零法律风险。

## v1.57 — 多端学习导出与复习闭环版（历史版本）

- **多端导出层** `已完成`：`cijie export` 支持 Anki TSV、Quizlet TSV、Excel XLSX、自包含 A4 打印 HTML、JSON、CSV 与小程序离线包（`manifest.json` + `words.jsonl` + 7 天 `plan.json`），并打包确定性 ZIP 与 SHA-256 清单；支持 11 档预设或自定义词表，单次最多 6,000 词。
- **间隔复习与错词诊断** `已完成`：`cijie review init/update/plan/diagnose` 以本地匿名 JSON 状态记录作答，使用项目原创透明阶段表 1/3/7/14/30/60 天排程；输出错因分布、薄弱词风险分与建议动作、到期复习 + 薄弱词 + 新词每日计划及 Markdown/JSON 报告。
- **验证与文档** `已完成`：新增 `tests/test_v58.py`、`scripts/doc_consistency_v157.py` 与 `docs/EXPORTERS_AND_REVIEW_v1.57.md`；全量测试与文档一致性检查通过。
- **真实数据与外部验证** `待真实数据`：仍没有真实学生试测、真人教师双评、律师意见、软著、商标与 Zenodo DOI；所有 AI 辅助内容与导出内容保持 `synthetic=true / human_review=false`。

## v1.56 — 产品化接口与真实数据采集启动版（历史版本）

- **高层 SDK 与 CLI** `已完成`：`cijie.sdk` 提供单词查询、批量分级、11 档词表画像、7 天学习路径、文本画像与 Markdown 报告；CLI 新增 `lookup`、`analyze`、`serve`、`pilot init/analyze`。
- **本地 HTTP API** `已完成`：仅标准库、默认 `127.0.0.1`；查询/分级/画像端点与匿名作答端点；字段白名单、PII 拒绝、去重、限额与聚合摘要；无鉴权，不面向公网。
- **Pilot Kit 与真实效度入口** `已完成`：`pilot init` 生成 50 人 × 100 词空白模板、协议、预注册模板与分层 manifest；`efficacy.py` 承接 Rasch/CJI 分析；`--cohort real` 必须 `--attest-real`，样本不足不标记真实证据。
- **规则预检审校队列** `已完成`：词频前 3,000 词，高优先 33 / 中优先 371 / 低优先 2,596；`human_review=false / reviewed_count=0`，不修改内容与 `review_status`。
- **真实数据采集** `待真实数据`：目标 pilot ≥50 人 / ≥100 词 / ≥1,000 作答，formal ≥100 人 / ≥300 词 / ≥10,000 作答；覆盖小学高段至高中，须知情同意与预注册。
- **产出** `待真实数据`：`reports/real/` 第一份真实学习效度报告；在此之前所有 AI 模拟、规则预检与合成演示继续标注 `synthetic=true / human_review=false`，不得用合成数据替代或伪造样本量。

## v1.62 — 产品化深化版（计划）

- 发布 Python SDK / REST API：单词查询、批量分级、文本难度画像、学段学习包读取。
- 导出格式：Anki、Quizlet、Excel、PDF 默写本、小程序离线包。
- 接入自适应间隔复习与错词诊断，让分级结果直接驱动“今天学什么、怎么复习”。
- `部分提前完成`：SDK 与本机 HTTP API 已在 v1.56 落地；Anki/Quizlet/Excel/PDF 导出、小程序离线包、基础间隔复习与错词诊断已在 v1.57 落地；自适应参数校准、微信小程序端接入与 PDF 默写本模板仍待后续实现。

## v1.70 — 知识结构版

- 词族/派生链、易混词对、高频搭配、语义关系图谱。
- 深度 SLA：top500 用法覆盖 ≥90%、top1000 ≥70%、top2000 ≥50%、top3000 ≥35%；停止无差别扩充低频义项。`已完成（用法 SLA）`：v1.61–v1.62 将 top500/top1000/top2000/top3000 用法覆盖做到 100%/99.8%/51.8%/35.0%，SLA 全部达标；词族/派生链、易混词对与语义关系图谱仍待后续。
- 视真实效度证据决定是否补 G7 剩余词；不以覆盖率数字驱动。`已完成（口径调整）`：v1.60 已补齐 G7 最后 1,846 词，核心释义/例句达到 15,753/15,753；G7 深度（义项/短语/用法）仍按高频优先，不做无差别扩充。

## v2.0 — 标准版

- 用真实学生作答与教师评定校准 CGF/GAI 新版，发布实证校准报告。
- 完成律师意见、软著登记、商标检索（`待外部资源`）；Zenodo DOI 正式归档。
- 发布学术论文或技术报告，争取第三方复核、教师试用与行业采用。
- 建立公开路线图、Issue 模板、贡献指南与版本兼容承诺。

## v1.67 — 高频用法 92%、短文 77 篇、话题补标、效度管线与登记准备包（当前版本，2026-12-26）

- 已完成：用法 2,535 条 / 2,303 词（top2000 覆盖 92.00%）；义项短语 3,295 条；短文 77 篇（每学段 11 篇）；话题索引 9,166 行 / 8,744 词（55.51%）+ 331 词高精度补标；80 条增量语义双评；21,660 条 AI 模拟审校留痕；2PL/α/分半/MH-DIF 管线与 30,000 条 AI 模拟学生自检；登记材料准备包与 874 文件哈希清单。
- 待真实数据：真人教师双评（`docs/HUMAN_REVIEW_KIT_v1.67.md`，尚未采集）、真实学生试测与真实 IRT/DIF、律师意见、软著/作品登记/商标/时间戳。
- 下一步候选：真实学生试点（`cijie pilot`）与真人双评回收、G1/G2 超纲词预教包、长尾多义/短语继续扩容、小程序学习闭环接入。

## 诚实边界

- 真正不可复制的是“闪念单词”带来的真实学习数据与反馈闭环，而不是更多 AI 生成词条。
- “伟大”不由自己宣布：只有当外部教师愿意用、开发者愿意接、研究者愿意引、律师与审计敢签字时，目标才成立。
- 当前未完成：真实学生试测、真人教师双评、律师复核、软著、商标、Zenodo DOI。

## v1.66 — 中高频用法、G5–G7 深度、短文与 AI 模拟双评（2026-12-26）

- 已完成：用法 2,335 条 / 2,103 词；义项短语 3,216 条；短文 63 篇（每学段 9 篇）；8 条核心内容 + 1 条用法定点修复；120 条 AI 模拟双评语义金标准；21,367 条 AI 审校留痕；真人审校空白工具包与 v1.66 法律存证包；`junior_core` 65.0% 与话题 53.41% 原样披露。
- 待真实数据：真人教师双评（工具包已就绪，尚未采集）、学生试测、IRT/DIF、软著/商标/时间戳/律师意见。
- 下一步候选：真人双评 120 条回收与仲裁、话题金标准扩样与第二评分员、长尾多义词/短语与 G1/G2 超纲词预教包、真实学习产品闭环。
