# 词阶 CiJie Data Card（v1.99）

> **v1.95 历史版本（v1.95.0，2026-12-29）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v195.json`、`curriculum_volume_v195.json`、`learning_app_build_v195.json`、`learning_app_audit_v195.json`、`pwa_e2e_v195.json`、`project_health_v195.json`、`doc_consistency_v195.json`、`history_guard_v195.json`、`reports/v1.18/SYNTHETIC_TEACHER_PANEL_v1.95.md` 与 `dist/cijie-learning-loop-v1.95.html`、`dist/cijie-pwa-v1.95/`；四层口径 5,600 内容词目 / 5,083 词族 / 5,858 内容词目等效 / 5,341 词族等效；功能词 258 与补充短语 441 按周挂到 `function_words` / `phrase_supplement` 可学，短语必学配额 1,000（词卡 1,034 + 自有补充 441 = 1,475 可用）；拼写变体 30 组（池内移除 26 个）；CET-4/CET-6 补强包（12/13 新词 + 111/77 词族复习）；三年级起点补强包 150 词；35 个跨学段前瞻词族逐项 `anchor_preview`；完整学习日负荷场景如实披露超封顶；主题规则初筛 60.4% 仍为 `synthetic=true / human_review=false`，不写回冻结词库；所有新字段保持数据契约与 `synthetic=true / human_review=false / real_student_data=false`。



> **v1.99 当前版本（v1.99.0，2026-12-30）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v197.json`、`curriculum_volume_v197.json`、`learning_app_build_v197.json`、`learning_app_audit_v197.json`、`pwa_e2e_v197.json`、`project_health_v197.json`、`doc_consistency_v197.json`、`history_guard_v197.json`、`reports/v1.18/SYNTHETIC_TEACHER_PANEL_v1.99.md` 与 `dist/cijie-learning-loop-v1.99.html`、`dist/cijie-pwa-v1.99/`；四层口径 5,600 内容词目 / 5,083 词族 / 5,858 内容词目等效 / 5,341 词族等效；新增 learning_role_v197、learning_role_summary、stage_band_purity_pct、pacing_modes_v197（630/466/267 周）、junior_exit_dual_track_v197.standard_exit、CET 衔接复习包 9/8 新词（4,044/5,348，缺口 103/70）、选修提高 50 周与 benchmark_interpretation、主题 child_eligible/academic_or_formal/audit_flags；所有新字段保持数据契约与 synthetic=true / human_review=false / real_student_data=false，不写回冻结词库。
> **v1.99 新增**：`stage_structure_report_v197` 四本账（带位新增 2,428 / 43.4%、补漏 1,526、复习 1,646，初中/高中/CET-4/CET-6 低于 KPI 并列缺口）、`calendar_normalization_v197`（630 周 = 17.5 学年、超真实学制 108 周）、`primary_high_cleanup_v197`（小学高适龄 87.2%、32 词清单、至少替换 20 词）、`topic_multilabel_v197`（初中多标签 5.2%、general 58.2%，目标 ≤ 50%，待真人复核）；均为规则/AI 派生数据，`synthetic=true / human_review=false`，不写回冻结主数据。

> **v1.93 历史版本（v1.93.0，2026-12-29）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v193.json`、`curriculum_volume_v193.json`、`learning_app_build_v193.json`、`learning_app_audit_v193.json`、`pwa_e2e_v193.json`、`project_health_v193.json`、`doc_consistency_v193.json`、`history_guard_v193.json`、`reports/v1.18/SYNTHETIC_TEACHER_PANEL_v1.93.md` 与 `dist/cijie-learning-loop-v1.93.html`、`dist/cijie-pwa-v1.93/`；词族归并复用主词库自有 `word_family_id / family_method / lemma / family_size` 字段，不新增第三方词族表；功能词螺旋、短语配额、双目标、负荷门控、年龄门控、主题矩阵与 AI 模拟教研面板均为派生规划数据（synthetic=true / human_review=false）；不改写冻结主数据；真实学生数据 0、人工复核 0。
> **v1.92 历史版本（v1.92.0，2026-12-29）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v192.json`、`curriculum_volume_v192.json`、`learning_app_build_v192.json`、`learning_app_audit_v192.json`、`pwa_e2e_v192.json`、`project_health_v192.json`、`doc_consistency_v192.json`、`history_guard_v192.json` 与 `dist/cijie-pwa-v1.92/`；八学段内容词仍为 5,600 个 / 267 个加速自学周，新增等效总词目（累计 320→560→810→1,019→2,054→3,455→4,355→5,858；功能词累计 258 个）、稳定掌握目标（内容词×0.85）、三线定位、学制/起点路径、短语 1,031 条、词性配额与每周词性交错、语境可解码性启发式；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.87 历史版本（v1.87.0，2026-12-28）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v187.json` 与 `src/cijie/data/anchor_stories_v187.json`（12 篇原创连续叙事锚定故事，六学段各 2 篇）、四维间隔掌握策略、学习强度策略、6,540 行音频清单与分层生产计划；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.88 历史版本（v1.88.0，2026-12-28）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v188.json`、`learning_app_audit_v188.json`、`review_calibration_v188.json`、`pwa_e2e_v188.json` 与 `dist/cijie-pwa-v1.88/`（PWA 离线包）；状态 schema 增加 `rev` 与 `updated_at`，本机可选自动快照（最多 5 份）；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.91 历史版本（v1.91.0，2026-12-29）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v191.json`、`curriculum_volume_v191.json`、`learning_app_build_v191.json`、`learning_app_audit_v191.json`、`pwa_e2e_v191.json`、`project_health_v191.json`、`doc_consistency_v191.json`、`history_guard_v191.json` 与 `dist/cijie-pwa-v1.91/`；八学段课程词量仍为 5,600 个可入课内容词 / 267 个加速自学周；新增基础段/提升段口径、仅基础段累计、高中里程碑与 665 词可选分支、学校同步周折算、11 档预设口径换算与四六级官方词表口径；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.90 历史版本（v1.90.0，2026-12-28）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v190.json`、`curriculum_volume_v190.json`、`learning_app_build_v190.json`、`learning_app_audit_v190.json`、`pwa_e2e_v190.json` 与 `dist/cijie-pwa-v1.90/`；八学段课程词量 5,600 词 / 267 周（新增 CET-4 900 词、CET-6 1,500 词），累计 5,600；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.89 历史版本（v1.89.0，2026-12-28）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v189.json`、`curriculum_volume_v189.json`、`learning_app_build_v189.json`、`learning_app_audit_v189.json`、`pwa_e2e_v189.json` 与 `dist/cijie-pwa-v1.89/`（PWA 离线包）；六学段课程词量 150/240/250/140/1,020/1,400 = 3,200 词 / 181 周，累计 640/1,800/3,200；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0、人工复核 0。

> **v1.86 历史版本（v1.86.0，2026-12-28）**：主词库 15,753 词与冻结主数据保持不变；新增学习端派生产物 `learning_pack_v186.json`（128 篇词境读本、128 篇拓展故事引用、四维掌握度策略、24 个语法板块、学段限时计划、写作/口语量表、6,528 行音频清单）；不新增或改写冻结主数据；真实学生数据 0、真人教师评分 0。

> **v1.85 历史版本（v1.85.0，2026-12-28）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行保持不变；新增学习端派生产物 `learning_pack_v185.json` 与独立课程补充层 `course_depth_supplement_v185.tsv`（210 行，不修改冻结主数据）：六学段核心 1,800 词 + 进阶 1,400 词 = 3,200 词、128 周课程与课程地图；128 行阅读可解码性画像（平均目标词覆盖 0.016，低覆盖 126 行）；3,200 卡规则预审 0 标记；AI 模拟评审团（非真人）与 375 行工作台分流，人工已复核 0 行；6,400 行音频清单 0 个随包音频；全部 AI 辅助/模拟数据 `synthetic=true / human_review=false`，真实学生数据 0。

> **v1.84 历史版本（v1.84.0，2026-12-28）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行保持不变；新增学习端派生产物 `learning_pack_v184.json`（六学段 × 300 词课程包、72 周课程、42 题定级、每日计划、能力图谱、音频清单摘要，不修改冻结主数据）；1,800 课程卡规则预审 0 标记、420 探针校准、375 行工作台 `pending_human_review`、3,600 行音频清单 0 个随包音频；全部 AI 辅助/模拟数据 `synthetic=true / human_review=false`，真实学生数据 0。

> **v1.83 历史版本（v1.83.0，2026-12-28）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行保持不变；新增学习端派生产物 `learning_pack_v183.json`（六学段能力图谱、四条入口、28 题定级、复习策略、语义评分表、音频清单摘要，不修改冻结主数据）；语义预审 300 卡标记 0，420 探针校准，375 行工作台 `pending_human_review`，600 行音频清单 0 个随包音频；全部 AI 辅助/模拟数据 `synthetic=true / human_review=false`，真实学生数据 0。

> **v1.82 历史版本（v1.82.0，2026-12-28）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行保持不变；新增学段路径派生产物 `stage_pack_v182.json`（6 条路径 / 72 周主题 / 300 组 × 3 模式听力数据 / 7 类拼读 / 4 级写作，不修改冻结主数据）；全库 lint 23,433 条例句/译文 + 91 篇短文 0 blockers，375 行复核队列 `pending_human_review`，真实试点台账 0 行 `awaiting_human_data`；全部 AI 辅助/模拟数据 `synthetic=true / human_review=false`，不冒充真人。

> **v1.81 历史版本（v1.81.0，2026-12-27）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行保持不变；学习端派生产物更新为 `launch_pack_v181.json`（同 300 词与 58 条补充层，`app_schema=cijie-learning-app-state-1.3`，兼容 1.2/1.1/1.0，新增 6 个周输出任务、报告/备份 schema 与 24 组独立语境返还，不改变冻结主数据）；全库 lint 基线 23,433 条例句/译文 + 91 篇短文 0 blockers，修复 sock 译文多余空格 1 条（data 与 src TSV 同步）；真实教师与真实学生数据仍为 0，全部 AI 辅助/模拟数据 `synthetic=true / human_review=false`。

> **v1.78 历史版本（v1.78.0，2026-12-27）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行均保持不变；新增学习端派生产物（不增删主数据）：`launch_pack_v178.json`（小升初衔接 300 词，名词 140 / 动词 90 / 形容词 70，核心+译文+用法+检索 300/300，义项与短语双层 242/300）、12 题启发式定级、28 天计划、6 篇 ≥95% 可解码 G3/G4 短文、300 行原创录音脚本（0 随包音频）、离线单文件 HTML 与空白真人试点工具包（A/B 各 20 题、单词零重叠）。全部仍为 AI 辅助原创、`synthetic=true / human_review=false`，无真实学生数据，不冒充真人；不是官方课标，不宣称绝对零法律风险。

> **v1.77 历史版本（v1.77.0，2026-12-27）**：主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变；新增三层教学目标（depth/usage/recognition）、6 词可审计词性覆盖层、期望深度/充分度、优先缺口队列、多维内容 lint、分级短文可解码性审计、逐条复核状态索引与真人教师证据工具包（240 主评 + 24 重叠锚题 + 40 对难度比较，0 条真人数据）。内容总量保持：核心 15,753、用法 3,145、义项短语 4,535、短文 91；证据级别仍 `synthetic_ai_assisted`，无真实学生数据，不宣称绝对零法律风险。

> **v1.76 历史版本（冻结存档，v1.76.0）**：真实 G4/G5 40 个教学实词，新增 49 义项 + 68 短语 + 30 用法；义项/短语 **4,535 条（1,921 + 2,614）**、用法 **3,145 条 / 2,852 词**、台账 **23,524 行**；新增教学有效目标口径、G1–G7 学段带画像、证据分级 `evidence_level`、800 条 AI 模拟审校（均分 4.9916，159 条双评）与六份外部效度设计文档；无真实学生数据。

> **v1.75 历史版本（冻结存档，v1.75.0）**：义项/短语 **4,419 条（1,873 义项 + 2,546 短语）**，面向 `senior_core` 缺口新增 40 个 G6/G7 高中核心实词的 61 条义项 + 74 条短语，并为 30 个高中 G6/G7 词新增用法提示，用法层 **3,115 条 / 2,852 词**；`junior_core` 覆盖用法 100.0% / 义项 **52.44%** / 短语 **60.28%** / 话题 54.56%，缺口降至 **1,070 词**（三层完整 730 词 / 40.56%）；`senior_basic` 用法/义项/短语 85.83% / 38.90% / 43.53%，`senior_core` 78.23% / 34.40% / 38.60%；全内容层来源台账 **23,378 行**；仍为 AI 辅助原创与模拟审校（`synthetic=true / human_review=false`）。

> **v1.80 历史版本（v1.80.0，2026-12-27）**：主词库 15,753 词、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行均保持不变；学习端派生产物更新为 `launch_pack_v180.json`（同 300 词与 58 条补充层，包内 `app_schema=cijie-learning-app-state-1.2`，`feedback_policy=cijie-output-feedback-1.0`）；改写 8 条用法层例句使同词跨层复用 0 组；新增空白试点记录模板、60 词教师抽检表、空可用性问卷（awaiting_human_data）与 AI 规则预审（synthetic=true，不冒充真人）；内容 lint 0 blockers（1 类警告：24 条跨词相同中文译文）；真实学生数据 0。


> **v1.79 历史版本（v1.79.0，2026-12-27）**：主词库 15,753 词、冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91）与 CGF-1.4 / GAI-1.2 不变；新增58 条学习端补充义项/短语（独立 TSV）、输出题字段、6 周营打印包与 v1.79 学习端派生产物。300 词样板义项与短语双层完整由 242/300 提升至 **300/300**（58 条学习端补充条目：28 条义项 + 30 条短语）；每词新增拼写与中译英输出题（各 300/300）；6 周 42 天计划（36 学习日 + 6 周复盘日，复盘日 0 新词，1/3/7/14 天复习）；离线应用 `dist/cijie-learning-loop-v1.79.html`（无外链/无第三方资源/0 随包音频）；空白试点工具包状态 `awaiting_human_data`；12 个合成画像走查仅作软件压力测试，不是学习效果证据。证据级别仍 `synthetic_ai_assisted`（`synthetic=true / human_review=false`），无真实学生数据、无真人教师评分、无校准；不是官方课标，不宣称绝对零法律风险。


## 1. 数据集概述

| 数据文件 | 规模 | 说明 |
|---|---:|---|
| `data/cijie_lexicon.tsv` | 15,753 词 × 60 列 | 主词库：IPA、词性、语域、具象度、词频、CJI、GAI、学段、话题、复核状态 |
| `data/cijie_core_content.tsv` | 15,753 条 | 原创中文释义 + 英文例句 + 中文译文（G1–G7 全部 100%，0 空译文） |
| `data/cijie_senses_phrases.tsv` | 4,535 条 | 1,921 义项 + 2,614 短语/固定表达（全部含中文译文） |
| `data/cijie_usage_notes.tsv` | 3,145 条 / 2,852 词 | 用法易错提示、中文 L1 负迁移说明、语域、学段与例句中文译文 |
| `src/cijie/data/cijie_example_zh.tsv` | 15,753 条 | 核心例句原创中文译文（表头 `word\texample_zh`） |
| `data/cijie_word_topics.tsv` | 9,314 行 / 8,848 词 | 话题多标签索引（56.17%） |
| `data/cijie_core_provenance.tsv` | 15,753 行 | 核心内容逐条来源台账（100%，新 1,846 条批次 1.60） |
| `data/cijie_lexicon_clean.tsv` | 15,753 词 | clean-room 对照（无第三方 IPA，不用于学习产品） |
| `dist_data/cijie-1.76.0/stage_packs/` | 11 档 / 31,100 行 | 学段学习包（JSONL + TSV + manifest；含义项 11,082 行 / 短语 12,794 行 / 用法 23,128 行） |

- 词库 UTF-8 TSV，60 列；主词库同时随包分发于 `src/cijie/data/` 与 `src/cijie/` 文本模块。
- 数据契约：`dist_data/cijie-1.76.0/`（8 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`）；`content.example_zh`、`usage_notes[].example_zh` 与学习包扁平表 `example_zh` 列同步新增。

## 2. 来源与收集方式

- **选词**：由项目按通用主题、学术层级与基础学习需求自拟候选并独立整理，未复制教材单元词表、词典、考纲或商业词库。
- **词频**：`CiJie-Original-Frequency-1.4`，基于 Project Gutenberg 版权到期英文文本（977 本，文本不随库分发）与 65 篇项目原创语料（约 10,700 词）统计；`own_profile` 14,743 + `own_modern_supplement` 1,010。现代补充词采用经验贝叶斯收缩（先验 zipf=2.0、K=10,000），置信度为 medium。
- **原创内容**：15,753 条核心释义/例句、15,753 条核心例句中文译文、3,145 条用法提示及例句译文、4,535 条义项/短语及中文译文、91 篇分级短文及译文均为项目独立撰写（AI 辅助起草 + 规则校验 + 历史错误条目定点修复），未复制词典、教材、教辅或题库，未接入外部机翻接口；全部 `human_review=false` 如实标注，无真人审校。
- **IPA**：CMUdict 14,609 词 + Misaki 1,055 词（Apache-2.0，构建期参考）+ 本项目人工校订 52 词 + CMUdict 拼写变体 37 词（来源标签 `cmudict_spelling_variant`）；无 eSpeak。音标按用户要求暂不追求完全自有版权。
- **外部效标**：仅使用 Wang & Chen (2020) 聚合统计（CC BY 4.0，n=1,740），不分发原始数据。

## 3. 标注与处理

- **CGF-1.4**：六维（F/P/O/M/C/X）加权 + 证据可靠性折减 + 收缩瓶颈 + 双轴 + 不确定性；权重与边界在 150 词原创锚点上确定后冻结。
- **GAI-1.2**：`GAI = 100 × (0.60×CJI/100 + 0.40×(1−ease))`，叠加儿童适龄池、敏感词学段地板、证据地板与学段配额；输出 G1–G7 学段带、11 档累计预设与软后验。
- **词性/语域/具象度**：规则自动生成并保留规则覆盖层，尚未经真人复核；`pos` 覆盖 100%，`review_status` 为 `auto_assisted_unreviewed` 15,441 / `curated_overrides_unreviewed` 312（`human_review=false`）。
- **v1.62 选词策略**：锁 G1/G2 → 纳入学段锚点（受 CJI 上限约束）→ 剩余席位按词频 base/derived 优先、屈折/专名/缩写降权排序；彻底移除旧版 22 话题统一 +0.65 与种子 +10 的偏置。
- **话题**：18 个原创课程话题，多标签规则 + 词族回溯 + v1.65 精度覆盖（`curriculum_topics_v165.py` 修复明确误标并补充学术标签）；覆盖 56.17%。

## 4. 质量与验证

| 检查 | 结果 |
|---|---|
| 核心内容审计 | 15,753 条，0 问题（`quality_audit_v160.json` `passed=true`） |
| v1.76 例句译文全量审计 | 核心 15,753 + 用法 3,145 + 义项短语 4,535，0 失败（`quality_audit_v176.json` `passed=true`） |
| 用法层审计 | 3,145 条 / 2,852 词，0 问题，例句精确重复 0，词性全部受控，学段带全部 ≥ 词头学段（`quality_audit_v176.json`） |
| 义项/短语规则校验 | 4,535 条，0 问题，4,535 条译文全部唯一 |
| 全库精确重复例句 | 0 |
| 义项/短语 4,535 条例句唯一性 | 4,535 / 4,535 |
| 内部 8-gram 重复实例占比 | 0.15%（内部检查，非外部查重） |
| 学段核心覆盖 | G1–G7 全部 100% |
| 分级短文 | 91 篇（每学段 13 篇），全部含译文与 2+ 理解题；`passage_quality_v175.json` `passed=true` |
| 11 档学段学习包 | 全部 `selected == target`，核心与 IPA 100%，含义项 11,082 行 / 短语 12,794 行 / 用法 23,128 行 |
| 学段探针（原创方向性） | 小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100% |
| 独立留出探针（未参与选词） | primary_core 100% / junior_core 65.0% / senior_core 98.06% / cet4_core 100% / cet6_core 100% |
| 语义金标准（AI 模拟教师） | 42 条，均分 4.982，3 条非满分已记录 |
| 话题金标准（AI 模拟教师） | 98 条，样本内主话题/负例/纠错三项 100%（非全库精确率） |
| 来源核验 | 8/8 PASS |
| 单元测试 | 全量通过，skipped=2（见 `reports/v1.18/RELEASE_REPORT_v1.76.0.md`） |

## 5. 敏感内容与隐私

- 词库含 `content_flag`（none/medium/high），敏感词后置到较高学段；G1/G2 全部 `none`。
- 数据集不含任何学生个人信息；反馈闭环只采集匿名 `participant_id, item_id, correct`，拒绝姓名、手机号、邮箱、自由文本与录音。
- 例句为通用学习场景，不针对真实个人；AI 辅助内容可能仍有不自然表达，正式教材出版前需人工编审。

## 6. 使用限制

- 不是精校词典：`review_status` 显示绝大多数词仍是自动辅助未复核；词性/语域/具象度存在噪声。
- 核心释义/例句覆盖 15,753/15,753 词，但不是精校词典：全部词条仍为 `human_review=false`；例句中文译文已 100% 覆盖（15,753 核心 + 1,311 用法），但全部为 `human_review=false`，仍可能有可润色处；用法覆盖高频段（top500 100% / top1000 99.8%），但全库仍有约 93% 的词没有用法提示，深度资源优先覆盖高频段。
- 词频存在公版时代偏差与现代小语料收缩误差；不能用于社会语言学或历时结论。
- 学段预设与探针为原创工具，不是官方课标；不得宣称官方覆盖率。
- 真实学生效度尚未采集；AI 模拟结果一律 `synthetic=true / human_review=false`。

## 7. 许可与引用

- 代码 MIT；词库、原创内容、话题、学段预设与学习包：CiJie Original Content License 1.0（须署名，允许商业使用）。
- 第三方：CMUdict 通知条款、Misaki Apache-2.0、Wang & Chen (2020) CC BY 4.0；详见 `NOTICE` 与 `docs/PROVENANCE.md`。
- 引用见 `CITATION.cff`；归档 DOI 待 Zenodo 首次归档后补入。

## 8. 维护

- 数据版本随软件版本发布；数据契约 schema `cijie-data-contract-1.1`。
- 构建、审计、报告与学习包导出脚本位于 `scripts/`，发布报告位于 `reports/v1.18/`。
- 问题与修订建议请通过 GitHub Issue 提交；路线图见 `docs/ROADMAP.md`。

## v1.64 数据更新说明（2026-12-26）

- **版本**：1.64.0；`dist_data/cijie-1.64.0/`；学习包 11 档 / 31,100 行，字段随源数据保持兼容。
- **核心内容**：15,753 条核心释义/原创英文例句，`example_zh` 15,753/15,753 全覆盖（0 空、0 重复）；G1–G7 核心覆盖均 100%。
- **义项/短语**：3,046 条（义项 1,331 + 短语 1,715），`example_zh` 3,046/3,046 全覆盖、唯一译文 3,046；全部 `synthetic=true / human_review=false`。
- **用法层**：1,875 条 / 1,643 词，高频前 2,000 词覆盖 80.0%；新增 564 条均通过词头、词性、译文与重复校验。
- **话题索引**：8,767 行 / 8,347 词（52.99%），使用 `curriculum_topics_v164.py` 的自有中文释义线索；功能词不补标，仍非全量。
- **分级短文**：35 篇原创短文/对话/听力（G1–G7 每学段 5 篇），全部含中文译文与理解题，词库覆盖率 ≥0.85。
- **审校留痕**：`reports/v1.18/content_review_ledger_v164.tsv` 20,709 条，全部 `synthetic=true / human_review=false`；**没有真实学生数据、没有真人双评、没有外部效度金标准**；真人试测与律师/软著/商标/DOI 均未完成；不宣称绝对零法律风险。

## v1.65 数据更新说明（2026-12-26）

- **版本**：1.65.0；`dist_data/cijie-1.65.0/`；学习包 11 档 / 31,100 行，字段随源数据保持兼容。
- **可复现性**：`sources/v1.64/` 纳入 41 个源批次文件，`sources/v1.65/usage_new_01..04.txt` 纳入 260 条新用法；`scripts/rebuild_v165.py` 可一键重建数据、报告与学习包。
- **用法层**：2,135 条 / 1,903 词（G6 283 / G7 86），高频前 2,000 词覆盖 82.0%；2,135 条例句译文全覆盖、唯一。
- **义项/短语**：3,146 条（义项 1,371 + 短语 1,775），全部含中文译文且译文唯一；G6 573 / G7 100 条。
- **话题索引**：8,829 行 / 8,412 词（53.40%），新增 `curriculum_topics_v165.py` 精度覆盖；`data/cijie_topic_gold_v165.tsv` 98 条 AI 模拟教师金标准，样本内三项 100%。
- **分级短文**：49 篇（G1–G7 每学段 7 篇），全部含原创中文译文与 2 道以上理解题。
- **独立验证与金标准**：`holdout_eval_v165.json`（primary 60 / junior 80 / academic 103，`used_for_selection=false`；junior_core 65.0%、senior_core 98.06%）；`data/cijie_semantic_gold_v165.tsv` 42 条，均分 4.982；全部为 AI 模拟，不是真人。
- **审校留痕**：`reports/v1.18/content_review_ledger_v165.tsv` 21,083 条，全部 `pass_rubric`，`synthetic=true / human_review=false`。
- **法律权属材料**：`reports/v1.18/ip_asset_manifest_v165.tsv` 资产哈希清单 + `docs/legal/` 七份材料；均未提交/未生效，不构成法律意见。
- **诚实边界**：没有真实学生数据、没有真人双评、没有外部效度金标准；独立留出探针为 AI 辅助挑选的事后检查；软著/商标/时间戳/律师意见/DOI 均未完成；不宣称绝对零法律风险。

## v1.66 数据更新说明（2026-12-26）

- **版本**：1.66.0；数据契约与 11 档学习包重建至 `dist_data/cijie-1.66.0/`；学习包 11 档 / 31,100 行（含义项 7,881 行 / 短语 5,726 行 / 用法 17,585 行）。
- **核心内容**：15,753 条，`example_zh` 15,753/15,753 全覆盖；v1.66 对 `ostler/cistern/excellently/lapidary/cobble/federally/mocha/pueblo` 8 条定点修订。
- **用法层**：2,335 条 / 2,103 词；v1.66 新增 200 条 top3000–5000 中高频用法，修复 `sharp` 1 条搭配标签；top2000/3000/5000 覆盖 82.0%/66.1%/41.62%。
- **义项/短语**：3,216 条（1,412 义项 + 1,804 短语），全部含唯一中文译文；v1.66 净增 41 义项 + 29 短语。
- **分级短文**：63 篇（G1–G7 每学段 9 篇），全部含原创中文译文与 ≥2 道带答案题；专名排除后可识别率 99.57%，每篇附超学段词中文预教清单。
- **语义金标准**：120 条两位 AI 模拟评分员独立双评 + 保守共识，均分 4.992，4 条适龄性 4 分；精确一致率 99.17%、PABAK 0.9833；**不是真人双盲**。
- **审校留痕**：`content_review_ledger_v166.tsv` 21,367 条全部 `pass_rubric`，`synthetic=true / human_review=false`。
- **诚实边界**：没有真实学生数据、没有真人教师双评；`junior_core` 65.0% 仍是短板；软著/商标/时间戳/律师意见未提交；不宣称绝对零法律风险。

## v1.70 更新说明（2026-12-27）

- **版本**：1.70.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.70.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 20,572 行）。
- **用法层**：2,805 条 / 2,561 词（新增 160 条 G4/G5 原创用法，G4/G5 词头各 80）；分学段 G1 215 / G2 289 / G3 867 / G4 393 / G5 447 / G6 321 / G7 107；top2000/3000/5000 覆盖 95.00% / 80.50% / 50.76%（内容词 95.16% / 79.77% / 49.08%）。
- **教师产品包**：`teacher-pack` CLI/SDK 输出 6 个教学文件 + manifest + 确定性 ZIP；默认均匀抽 40 词、最多 200 词；`out/v170/teacher_demo` 为 12 词演示；教学建议为 AI 模拟教研建议（synthetic=true / human_review=false）。
- **学段深度画像与缺口**：`grade_depth_profile_v170.json` 覆盖 11 档；`junior_core` 用法/义项/短语/话题覆盖 87.56% / 38.11% / 34.94% / 54.56%；`junior_gap_queue_v170.tsv`：1,800 词中 1,411 词有缺口（389 词三层完整，21.61%；缺用法 224 / 缺义项 1,114 / 缺短语 1,171）。
- **全层来源台账**：`full_content_provenance_v170.tsv/.json` 21,944 行 = 核心 15,753 + 用法 2,805 + 义项短语 3,295 + 短文 91；全部 `cijie_original_authorship` / `CiJie-Original-Content-1.0` / `synthetic=true / human_review=false`；未归因 0。
- **质量与复核**：`quality_audit_v170.json` 通过（0 失败、0 重复）；`content_review_ledger_v170.tsv` 21,944 条全部 `pass_rubric`；800 条模拟审校均分 4.9865、below4=0、精确一致率 0.991；复核队列 flagged 1,136 / exported 300（high 0 / medium 403 / low 733）。
- **边界**：无真实学生数据、无真人双评；11 档预设不是官方课标；IPA 按用户决定暂不作为完全自有版权阻塞项；软著、商标、时间戳/公证、律师意见与 DOI 未办理；不宣称绝对零法律风险。

## v1.69 更新说明（2026-12-26）

- **版本**：1.69.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.69.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,656 行）。
- **用法层**：2,645 条 / 2,401 词（v1.69 新增 64 条原创用法，G4–G7 各 16 条）；top2000/3000/5000 覆盖 94.20% / 75.43% / 47.56%；例句与译文 100% 覆盖、0 重复；修正 `neighbourhood` 重复译文与繁体「兩万」。
- **核心定向修复**：`content_overrides_v169.py` 11 条（`batik` 人称错误 + 10 条 “The museum displays …” 模板化开头）；模板开头占比 6.10%→6.04%；核心仍 15,753 条且译文 100%。
- **话题索引**：`curriculum_topics_v169.py` 新增 104 个精选词标签 → 9,314 行 / 8,848 词（56.17%）。
- **短文与预教**：91 篇短文审计通过，专名排除后可识别率 99.58%；`passage_preteach_v169.tsv` 输出 263 行超学段词预教清单（G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0）。
- **CAT 原型**：`cat_v169.py` EAP + 最大 Fisher + SE 停时 + 25% 单题曝光上限；600 名模拟受测者 × 120 模拟题：平均 18.185 题、RMSE 0.3457（固定 20 题 0.4067）、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；`synthetic=true`，`calibration_gate.eligible=false`。
- **学习增益模拟**：`efficacy_v169.py` pre/post/delayed 分析 + 真实数据 attestation 护栏；240 名模拟学生：增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104），延时保持差 2.7716（d=0.5219）；真实队列未 attest 被拒绝（`ok=false`）；不是真实提分证据。
- **审校与队列**：`content_review_ledger_v169.tsv` 21,784 条全部 `pass_rubric`（synthetic=true / human_review=false）；800 条模拟审校均分 4.983、below4=0、精确一致率 0.9885；`content_remediation_queue_v169.tsv` 标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729）。
- **专家与治理**：`docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`（5 位 AI 模拟专家，综合 3.9/5，阶段 research_prototype_pre_pilot）；新增 4 份 AI 模拟法务/治理文档及 5 份 v1.69 登记/同意/律师简报/IP 包/AI 作者记录；均未提交、未生效。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；`junior_core` 独立留出 65.0%（52/80）短板未变；不宣称绝对零法律风险。

## v1.68 更新说明（2026-12-26）

- **版本**：1.68.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.68.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,302 行）。
- **用法层**：2,581 条 / 2,337 词（+54 源条目，净增 46 条 / 34 词）；top2000/3000/5000 覆盖 93.55% / 73.87% / 46.28%；例句与译文 100% 覆盖、0 重复。
- **短文**：91 篇（G1–G7 每学段 13 篇），7,843 词；专名 164 token 单列后可识别率 99.58%；`passage_quality_v168.json` passed=true，0 warning/problem。
- **义项/短语**：保持 3,295 条（1,452 义项 + 1,843 短语），本轮不硬凑新增。
- **审校与压力测试**：800 条分层规则审校（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）均分 4.9825、below4=0；1,000 模拟学生 × 120 题压力测试（含随意作答、缺失、DIF 注入）2PL 收敛、α=0.94、边际信度 0.9607、难度恢复 ρ=0.9929，`calibration_gate=false`；全部是 AI 模拟，不是真人证据。
- **治理材料**：新增 `docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、空白 500 行真人工作表；均未收集真人数据。
- **审计与留痕**：`quality_audit_v168.json` passed=true；`content_review_ledger_v168.tsv` 21,720 条全部 `pass_rubric`（synthetic=true / human_review=false）；独立留出 `junior_core` 仍为 65.0%（52/80）。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.67 数据更新说明（2026-12-26）

- **版本**：1.67.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.67.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,071 行）。
- **用法层**：2,535 条 / 2,303 词（+200 条 top2000 缺口用法，修正 `pen` 1 条重复）；top2000/3000/5000 覆盖 92.00% / 72.77% / 45.62%。
- **义项/短语**：3,295 条（1,452 义项 + 1,843 短语，净增 79），全部含唯一中文译文。
- **分级短文**：77 篇（G1–G7 每学段 11 篇），6,696 词；专名 144 token 单列后可识别率 99.59%；`passage_quality_v167.json` 通过、无 warning/problem；G1 超学段词占比 19.69%、G2 11.97%，附预教清单。
- **话题索引**：第三轮高精度补标 +331 词 → 9,166 行 / 8,744 词（55.51%，内容词 56.22%）；119 条 AI 模拟回归金标准三项 100%（不是全库精确率）。
- **效度自检**：300 名 AI 模拟学生 × 100 词 = 30,000 条作答，`synthetic_demo / human_data=false / real_evidence=false`；2PL MML-EM 收敛、α=0.9384、奇偶分半 Spearman-Brown 0.9412、MH-DIF 注入 3 题检出 3/3 误报 1。**不是真实学生数据**。
- **审校与登记**：`content_review_ledger_v167.tsv` 21,660 条全部 `pass_rubric`；`docs/legal/REGISTRATION_MATERIALS_v1.67.md` 等均未提交/未生效；不宣称绝对零法律风险。

## v1.74 更新说明（2026-12-27）

- **版本**：1.74.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.74.0/`（31,100 行；含义项 10,307 / 短语 11,716 / 用法 22,973 行）。
- **义项与短语**：新增 `senses_phrases_v173.py` 及 A/B/C/D 四组（99 条义项 + 170 条短语，覆盖 85 个高频实词），全部含唯一原创中文译文；合计 **4,284 条（1,812 + 2,472）**，`duplicate_zh=0`。
- **junior_core 深度**：用法 100.0% / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；缺口 **1,084 词**（三层完整 **716 词 / 39.78%**；缺用法 0 / 缺义项 878 / 缺短语 751）；不使用 holdout 选词。
- **可交互 CAT 原型**：新增 `cat start/answer/status` CLI 与 `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>` 本地 API；题项参数为 CJI 映射的模拟值（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，不作高利害决策。
- **全层台账与审校**：**23,213 条**（核心 15,753 / 用法 3,085 / 义项短语 4,284 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.9835**（不是真人）；均 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；CAT 与学习增益模拟仍 `calibration_gate.eligible=false`；不宣称绝对零法律风险。

## v1.72 更新说明（2026-12-27）
- **版本**：1.72.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **义项/短语双扩容**：新增 `src/cijie/senses_phrases_v172.py` 及 A/B/C 三组（144 条义项 + 242 条短语，覆盖 121 个 `junior_core` 高频实词），全部含原创英文例句与唯一中文译文；合计 **3,884 条（1,662 义项 + 2,222 短语）**，`duplicate_zh=0`、缺译文 0。
- **junior_core 深度**：用法 100.0% / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%；缺口队列 **1,207 词**（三层完整 **593 词 / 32.94%**，缺用法 0 / 缺义项 963 / 缺短语 867）；只用预设成员 + 词频，不使用 holdout 选词。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.72.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 9,495 行 / 含短语 10,548 行）。
- **内容证据**：全内容层逐条来源/审校台账 **22,813 条**（核心 15,753 / 用法 3,085 / 义项短语 3,884 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.983**，全部 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；AI 模拟审校、教师意见与专家评审不冒充真人。

## v1.71 更新说明（2026-12-27）

- **版本**：1.71.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **用法层**：新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条（净增 280 条），合计 **3,085 条 / 2,822 词**；`junior_core` 1,800 词用法覆盖 **100.0%**（缺用法 0）。
- **义项/短语**：新增 `src/cijie/senses_phrases_v171.py` 66 条义项 + 143 条短语源条目（净增 129 条短语），合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部含唯一中文译文。
- **教师产品包**：新增自包含 A4 打印讲义 `print_pack.html`（内联 CSS、无外链/脚本/图片、HTML 转义），教师包共 7 个文件 + `manifest.json` + 确定性 ZIP。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.71.0/`（31,100 行；含义项 8,308 / 短语 8,901 / 用法 22,973 行），阶段包短语挂载与 SDK 一致。
- **内容证据**：全内容层来源/审校台账 **22,427 条**（核心 15,753 / 用法 3,085 / 义项短语 3,498 / 短文 91），未归因 0；AI 模拟审校均分 4.9855，全部为 `synthetic=true / human_review=false`。
- **缺口与边界**：`junior_core` 缺口队列 1,354 词（三层完整 446 词 / 24.78%；缺义项 1,084 / 缺短语 1,033 / 缺用法 0）；仍无真实学生数据、真人双评与法务登记。


> v1.99 更新：诊断驱动入口方案（学校基线新学 626/830/387/515）、522 周学校同步校历（衔接 18 周不占正式校历；CET-4 36 周 + CET-6 54 周）、带位纯度数学天花板（CET-6 上限 39.2%）与描述化、小学高 218 产出核心 / 27 认读扩展 / 5 后移衔接与 register 误标 10 词覆写、文本覆盖率 65.2/80.0/90.6/91.9/96.5/97.2/97.7/98.0 与 267 周读前支撑词；审计 137/137、E2E 19/19、项目健康 39/39；单文件 SHA-256 `1ce61632fa2e30ab100ed82570bcacfac89a7b5909ac2facdbe7f1be844b18a3`；learning_loop_v198 / build_learning_pack_v198 / compute_pathway_plan_v198。


> v1.99 更新：条件化排课（zero_prior 604 周；school_baseline 522 周）、高中 90+18 复习窗口、小升初衔接四模式、读前必看封顶 5/6/8、小学高 5 个后移词 deferred_preview、CET-4 111 组 / CET-6 77 组目标线词族复习包、5,600 词内容深度审计；学习应用 6.9；审计 137/137、E2E 19/19、项目健康 39/39；单文件 SHA-256 `29953f8581cc0705508679aa2b860ced48b02ae67be560d31712abca3f633164`；learning_loop_v199 / build_learning_pack_v199 / compute_pathway_plan_v199；详见 docs/LEARNING_LOOP_v1.99.md。
