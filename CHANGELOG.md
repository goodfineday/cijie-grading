# 更新日志

## [2.3.0] — 2026-12-31
- 学习应用 7.3（`learning_loop_v230.py` + `governance_v230.py` + `depth_supplement_v230.py`）：主词库 15,753 词、5,600 内容词目、5,083 词族、四层口径 5,858 / 5,341、258 功能词、1,000 必学配额与 267 周不变；全部内容仍为 synthetic=true / human_review=false，真实教师 0、真实学生 0。
- 高学段深度第二批 36 词（senior/CET-4/CET-6 各 12），与首批 24 词合计 60 词；三层完整 480→516/5,600 = 9.2%；词卡短语 1,094 + 补充短语 381 = 1,475 条可用，必学配额 1,000 条。
- 新增全学段诊断后跳过/精简/强化路径 `diagnostic_compact_policy_v230`、一页式八学段词量卡 `volume_card_v230`、CET 核心+拓展候选展示结构 `extension_display_v230`（400/700 候选未产品化）。
- 旧 doc_consistency v155..v220 包装器统一委派 v2.3 且默认只读，不再写回历史报告；旧版本报告与产物保留。
- 验证：学习应用审计 **144/144**、真实浏览器 E2E **20/20**、项目健康 **39/39**、历史守卫 **187/187**；单文件 `dist/cijie-learning-loop-v2.3.html`（7,242,234 字节，SHA-256 `a86d2f2d1a58b464f837d073f69e349e4450d381b7013be55dc0c52eba8e8c98`），PWA `dist/cijie-pwa-v2.3/`（缓存 `cijie-pwa-v2.3.0`）。

## [2.2.0] — 2026-12-31
- 学习应用 7.2（增量层 `learning_loop_v220.py` + `governance_v220.py` + `depth_supplement_v220.py`）：主词库 15,753 词、5,600 内容词目、5,083 词族、四层口径 5,858 内容词目等效 / 5,341 词族等效、258 功能词、1,000 必学配额与 267 个加速自学周不变；全部内容仍为 synthetic=true / human_review=false，真实教师 0、真实学生 0。
- 覆盖双口径 `text_coverage_v220`：裸覆盖 69.9/81.6/90.6/91.9/96.5/97.2/97.7/98.0 全部达本学段目标；教学后覆盖 87.0/95.2/100/100/100/100/100/100；小学低/中/高功能词按自有读本需求前移，after/before/me/our/every 进入小学低，258 个功能词与 55/45/37/18/50/20/18/15 配额不变。
- 节奏与负荷口径校准 `pacing_guard_v220`：默认 522 周学校同步、自学默认 466 周、267 周仅显式加速；CET-6 真正新学 9.5 词/周（含复习检测 12.5）、高中 6.8（含复习检测 7.7）。
- CET 四本账 `stage_increment_accounting_v220`：CET-6 课程 1,500 = 带位新增 387 + 低带 1,113，诊断后真正新学 515；`exam_extension_v220` 清洗 35 个拼写变体与 1 个敏感词，并按自有词频实测优先排序，CET-4 400 / CET-6 700 候选仍待人工复核。
- 高学段深度样批 `depth_supplement_v220`：senior/CET-4/CET-6 各 8 词共 24 词（synthetic=true / human_review=false）；词卡短语 1,058 条 + 补充短语 417 条 = 1,475 条可用，必学配额 1,000 条；三层完整 480/5,600 = 8.6%；短语双账见 `depth_phrase_report_v220`。
- 衔接包 `bridge_pack_policy_v220`：三年级起点先做 150 词诊断，已会 ≥66 用 84 词精简包，否则用 150 词完整包；`pilot_protocol_v220` 定义 12 周真实试点方案，真实教师与学生数据仍为 0。
- 验证与产物：学习应用审计 **144/144**、真实浏览器 E2E **20/20**、项目健康 **39/39**；单文件 `dist/cijie-learning-loop-v2.2.html`（7,229,018 字节，SHA-256 `399f460e4c0235d1c586f44197a85b480120bf6e7e56366dea84d29e06b919bd`），PWA `dist/cijie-pwa-v2.2/`（缓存 `cijie-pwa-v2.2.0`）。历史守卫、文档一致性与全量 unittest 结果见 `reports/v1.18/`。

## [2.1.0] — 2026-12-31
- 学习应用 7.1（learning_loop_v210 + governance_v210）：v2.1.0（2026-12-31）学习应用 7.1：增量层 learning_loop_v210.py + governance_v210.py；主词库 15,753 词、冻结主内容库、CGF-1.4 / GAI-1.2 与 5,600 内容词目 / 5,083 词族 / 267 个加速自学周不变；四层口径 5,600 / 5,083 / 5,858 / 5,341；新增五项治理：① 五层词汇能力目标 ability_tiers_v210（认读/听读/拼读/拼写/运用；CET-6 目标 5,600/5,320/5,040/5,040/4,480，规划目标非实测）；② CET 考试拓展候选包 exam_extension_v210（CET-4 400、CET-6 700 候选，来自主词库未入核心的 S4–S6 基础词，不计入核心；成人零基础先导包复用小学累计 780 内容词 / 922 词族等效，需成人化例句改写）；③ 真实证据状态看板 evidence_status_v210（真人复核 0、真实教师 0、真实学生 0、真实手机矩阵未验证、音频合规未落地、未成年人信息合规未完成、商标版权登记未完成）；④ 适龄/衔接/深度审查清单 review_checklists_v210（小学高 32 个 child_eligible=0 词待复核、84 词精简衔接包、首批 200 词深度队列、低龄读本 321/259/77/32 token 改写）；⑤ 对外词汇量说明书 volume_communication_v210（四层口径定义、建议话术、禁用话术）；状态键 cijie_learning_loop_v210_state_，兼容迁移 v2.0 及更早；学习应用审计 144/144、真实浏览器 E2E 20/20、项目健康 39/39；单文件 dist/cijie-learning-loop-v2.1.html（7,208,041 字节，SHA-256 0cb62c3b7b3384b2d1b395a5a344c447443bbf75d63c546f25559da0ffc6e9be），PWA dist/cijie-pwa-v2.1/（缓存 cijie-pwa-v2.1.0）；全部 synthetic=true / human_review=false，真实学生数据 0。
- 主词库 15,753 词、5,600 内容词目、5,083 词族、5,858 内容词目等效、5,341 词族等效、258 功能词、1,034 词卡短语、1,000 必学配额与 267 周均不变；全部内容仍为 synthetic=true / human_review=false，真实教师 0、真实学生 0。

## [2.0.0] — 2026-12-31
- 学习应用 7.0（增量层 `learning_loop_v200.py` + `governance_v200.py`）：主词库 15,753 词、冻结主内容库与 CGF-1.4 / GAI-1.2 不变；八学段 150/240/250/140/1,020/1,400/900/1,500 = 5,600 内容词目，词族 5,083，四层口径 5,858 内容词目等效 / 5,341 词族等效，267 个加速自学周。
- 三线目标 `three_line_targets_v200`：保底/标准/拓展（词族等效，±2% 容差）；小学高 605/705/805、初中 1,600/1,800/2,000、高中 2,100/3,100/4,000、CET-4 4,000/4,100/4,300、CET-6 5,300/5,418/5,600；CET-4 4,036 与 CET-6 5,341 在标准线 ±2% 内；三年级起点 84 词精简衔接包达 705。
- 连续已会率诊断敏感性 `continuous_diagnostic_v200`：8 个画像；零起点 604 周、学校基线 522 周、40% 已会率 538 周、95% 已会率 522 周，60%/80% 不再当硬分界。
- 年级—学期负荷矩阵 `grade_term_load_matrix_v200`：29 个学期 × 18 教学周；学校基线峰值 12.72 词/周全部适配、高三下为复习学期；零起点在高中/CET 学期超限并如实列出。
- 内容深度补齐队列 `depth_priority_queue_v200`：当前三层完整 456/5,600 = 8.1%；首批 200 词（CET-4/CET-6/高中/初中各 50）后预计 656 词 / 11.7%；距 30% 差 1,224 词、距 50% 差 2,344 词；基础词优先、Zipf 排序。
- 低龄读本改写队列 `reader_rewrite_queue_v200`：小学低 65.2%/321 token、小学中 80.0%/259、小学高 90.6%/77、衔接 91.9%/32；按 token 改写，不增加总词量。
- K-12 与成人 CET 路径分离 `adult_path_v200`：K-12 全路径 604 周；成人高中基础 90 周（CET-4 36 + CET-6 54），完全零基础只考 CET 172 周。
- 验证与产物：应用面板新增六项治理表；学习应用审计 **144/144**、E2E **20/20**、项目健康 **39/39**；单文件 `dist/cijie-learning-loop-v2.0.html`（7,106,880 字节，SHA-256 `bcce1ead2e1587225e627e495bc5393422493645d01c1e9ab02ba98807234f83`），PWA `dist/cijie-pwa-v2.0/`（缓存 `cijie-pwa-v2.0.0`）。
- 版权与诚实边界：未新增词条/义项/短语/用法或 IPA 来源，未引入第三方词频/语料/词典/词表；全部规则为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0；不宣称提分或绝对零法律风险。

## [1.99.0] — 2026-12-30
- 学习应用 6.9（增量层 `learning_loop_v199.py`）：不改写 v1.98 及更早模块、主词库 15,753 词与冻结主内容库；八学段 150/240/250/140/1,020/1,400/900/1,500 = 5,600 内容词目，词族 5,083，四层口径 5,858 内容词目等效 / 5,341 词族等效，267 个加速自学周。
- 条件化排课 `conditional_schedule_v199`：school_baseline / strong_self_learner 522 周；zero_prior 604 周（CET-4 70 周、CET-6 102 周）。
- 高三复习窗口 `senior_exam_mode_v199`：高中 108 周 = 90 周新学 + 18 周复习；school_baseline 9.2 词/周、strong 7.6 词/周达标，zero_prior 15.56 超限。
- 衔接四模式 `bridge_delivery_modes_v199`：18 周 7.8 词/周（2.24×小学高，可选）；24 周 5.83（独立默认）；嵌入初中合计 7.1（学校默认）；仅补诊断缺口。
- 低龄读本支撑词分层 `early_reader_pre_teach_v199`：读前必看封顶 5/6/8，其余随文提示；裸覆盖率仍 65.2/80.0/90.6/91.9%。
- 小学高后移词落地 `primary_high_tier_application_v199`：5 词标 deferred_preview，产出核心 218 词（87.2%），不改冻结词库与 5,600。
- CET 目标线词族复习包 `cet_optional_review_packs_v199`：CET-4 111 组、CET-6 77 组，新增核心词 0，严格缺口 103/70 保留。
- 内容深度审计 `course_depth_coverage_v199`：基础八字段 100%，三层完整 8.1%（456 词）；优先补齐 CET-4/CET-6/高中/初中。
- 验证与产物：审计 **137/137**、E2E **19/19**、项目健康 **39/39**；单文件 `dist/cijie-learning-loop-v1.99.html`（7,040,449 字节，SHA-256 `29953f8581cc0705508679aa2b860ced48b02ae67be560d31712abca3f633164`），PWA `dist/cijie-pwa-v1.99/`（缓存 `cijie-pwa-v1.99.0`）。
- 版权与诚实边界：未新增词条/义项/短语/用法或 IPA 来源，未引入第三方词频/语料/词典/词表；全部规则为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0；不宣称提分或绝对零法律风险。

## [1.98.0] — 2026-12-30
- 学习应用 6.8（增量层 `learning_loop_v198.py`）：不改写 v1.97 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词 150/240/250/140/1,020/1,400/900/1,500 = 5,600，词族 5,083，四层口径 5,858 内容词目等效 / 5,341 词族等效，267 个加速自学周。
- 诊断驱动入口：`diagnostic_entry_plans_v198` 给出 zero_prior / school_baseline / strong_self_learner 三档；学校基线下初中实际新学 626（可跳过 394）、高中新学 730 / 含复习检测 830（可跳过 570）、CET-4 新学 387 / 含复习检测 458（可跳过 443）、CET-6 新学 515 / 含复习检测 674（可跳过 826）；角色展示别名 `gap_fill -> below_band_1`、`review -> below_band_2plus`，动态角色 `diagnostic_known_skip` / `remediation_learn` / `review_check`；已会比例为 synthetic 规划假设。
- 学校同步校历校准为 **522 周**：小学 216 + 初中 108 + 高中 108 + 大学 90（CET-4 36 周 + CET-6 54 周）；衔接 18 周不占正式校历（可选暑期/嵌入初中前 18 周）；`excess_weeks_vs_reference=0`、`aligned_with_real_school_calendar=true`；school_sync 周新学 2.1/3.3/3.5/7.8/5.8/6.8/10.8/9.5 均不超可持续建议；标准可持续 466 周、加速 267 周不变。
- 带位纯度降为描述指标：`band_purity_feasibility_v198` 计算 5,600 词带位分布与数学上界（总带上限 4,227 / 75.5%；初中 100.0%、高中 75.1%、CET-4 87.6%、CET-6 39.2%）；CET-6 目标带位 G7 仅 588 词，旧 50% KPI 数学不可达；`kpi_mode=descriptive_only`、`hard_kpi_active=false`。
- 小学高 250 词三层处理：`primary_high_tier_v198` 给出产出核心 218 + 认读扩展 27 + 后移衔接 5（quite/whole/perhaps/rather/however），产出适龄率 100%、认读适龄率 98.0%；10 个具体名词 register=academic 属词库误标，课程统计层覆写为 everyday/school（学术/正式有效占比 0.0%），不写回冻结词库、不机械替换 20 词。
- 文本覆盖率与读前支撑词：`text_coverage_v198` 覆盖率 小学低 65.2% / 小学中 80.0% / 小学高 90.6% / 衔接 91.9% / 初中 96.5% / 高中 97.2% / CET-4 97.7% / CET-6 98.0%，低于目标学段列入 `stages_below_target`；267 周读本各生成 `support_glossary_v198`（最多 12 个越级词中文提示，不计入 5,600 词量口径）。
- 模板与验证：新增 v1.98 面板与读前支撑词展示；学习应用审计 **137/137**，真实浏览器 E2E **19/19**，项目健康 **39/39**；状态前缀 `cijie_learning_loop_v198_state_`，兼容迁移 v1.97/v1.96/v1.95 及更早记录。
- 产物：单文件 `dist/cijie-learning-loop-v1.98.html`（6,931,470 字节，SHA-256 `1ce61632fa2e30ab100ed82570bcacfac89a7b5909ac2facdbe7f1be844b18a3`），PWA `dist/cijie-pwa-v1.98/`（缓存 `cijie-pwa-v1.98.0`）。
- **版权与诚实边界**：未新增词条、义项、短语、用法或 IPA 来源，未引入任何第三方词频、语料、词典或词表；全部规则与模拟为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；真实学生数据 0；不宣称提分或绝对零法律风险。

## [1.97.0] — 2026-12-30
- 学习应用 6.7（增量层 `learning_loop_v197.py`）：不改写 v1.96 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词 150/240/250/140/1,020/1,400/900/1,500 = 5,600，词族 5,083，四层口径 5,858 内容词目等效 / 5,341 词族等效，267 个加速自学周。
- 学段结构四本账：`stage_structure_report_v197` 将 5,600 课程覆盖词目拆为带位新增 **2,428（43.4%）**、前序补漏 **1,526**、循环复习 **1,646**；初中 364（35.7%，KPI 60%）、高中 617（44.1%，KPI 55%）、CET-4 280（31.1%，KPI 50%）、CET-6 387（25.8%，KPI 50%）列入 `stages_below_kpi`，带位新增缺口 248/153/170/363，各学段生成 `band_new_pack` / `remediation_pack` / `review_pack`（含前 24 样本词），不删词搬词伪造纯度。
- 学年口径折算与学校同步审计：`calendar_normalization_v197` 给出 36/48/52 周学年折算；学校同步 630 周 = **17.5 学年**，高于现实约 14.5 年（522 周）、多出 **108 周**，`exceeds_real_school_calendar=true`，建议名称“家庭同步复习节奏（非正式学校课时表）”；标准可持续 466 周 = 9.71 学年（48 周/年）；加速 267 周 = 5.13 学年（52 周/年）。
- 小学高适龄性清理清单：`primary_high_cleanup_v197` 披露 250 词中适龄 218 词（**87.2%**），距 95% 目标至少替换 **20** 词，输出完整 32 词 `words_for_review`（time、let、great、away、way、life、thing、miss、half、own、mind、course、part、end、last、voice、country、project、money、same、story、soon、matter、next、sure、full、quite、whole、almost、perhaps、rather、however）；本版只出清单不改冻结词库。
- 主题多标签初筛与 general 目标：`topic_multilabel_v197` 按自有规则每学段最多 3 个二级标签（初筛不写回词库）；初中多标签 5.2%、general 58.2%（bridge 53.6%、高中 61.1%、CET-4 66.4%、CET-6 68.4%），目标 general ≤ 50%，标 `needs_manual_review`。
- 模板与验证：新增四个 v1.97 面板；学习应用审计由 127 增至 **131/131**，真实浏览器 E2E **19/19**，项目健康由 31 增至 **35/35**；状态前缀升级为 `cijie_learning_loop_v197_state_`，兼容迁移 v1.96 及更早记录。
- 产物：单文件 `dist/cijie-learning-loop-v1.97.html`（6,785,411 字节，SHA-256 `42000c163499b8721f5e06888ce7b9b455f495bb94135205ff0b5a8b0cadcb3b`），PWA `dist/cijie-pwa-v1.97/`（缓存 `cijie-pwa-v1.97.0`）。
- **版权与诚实边界**：未新增词条、义项、短语、用法或 IPA 来源，未引入任何第三方词频、语料、词典或词表；全部规则与模拟为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；真实学生数据 0；不宣称提分或绝对零法律风险。

## [1.96.0] — 2026-12-30
- 学习应用 6.6（增量层 `learning_loop_v196.py`）：不改写 v1.95 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词仍为 150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500 = 5,600，词族 5,083，四层口径 5,858 内容词目等效 / 5,341 词族等效，267 个加速自学周。
- 学段学习角色与带位纯度：新增 `LEARNING_ROLE_POLICY_v196` 与 first_time / enrichment / gap_fill / review 四类角色；词卡写入 `learning_role_v196`，选词返回 `learning_role_summary_v196`，学段行披露学习角色计数/占比、`stage_band_purity_pct` 与 `below_stage_band_*`；小学低/中/高/衔接 100% 首次新学，初中/高中/CET-4/CET-6 纯度 35.7% / 44.1% / 31.1% / 25.8% 并列入 `low_purity_stages_below_50pct`。
- 三档可持续节奏：`compute_pathway_plan_v196` 与 `pacing_modes_v196` 新增 `standard_sustainable`（默认，466 周）并保留 `school_sync`（630 周；CET-4 72 周、CET-6 108 周）与 `accelerated`（267 周，可选）；学校同步每周新词均不高于完整学习日建议值，标准可持续按模型通过，加速模式在初中/CET-6 等超封顶并如实提示。
- 初中双轨出口：`junior_exit_dual_track_v196` 新增完整 `standard_exit`（内容词 1,600 / 词族 1,539 / 内容词目等效 1,805 / 词族等效 1,744）并与拔高出口 1,800 / 1,728 / 2,005 / 1,933 并列披露。
- CET 衔接复习包重定义：定位改为“CET-4 / CET-6 衔接复习包（可选，参考线附近）”，剔除 lizard、emerald、lavender、slit、calmness、darkly、fanciful、nameless 8 个边角词；CET-4 从 G4–G5 通用中频词选 9 个（creator、flavour、minimum、plateau、annoy、antique、curate、greed、risky），CET-6 从 G6 中频词选 8 个（skillful、aviation、broadly、chronic、compose、contrive、disabled、enlist）；补强后词族等效 4,044 / 5,348，剩余缺口 103 / 70，明确 `near_reference_line_not_full_coverage`。
- 高中选修与主题审计：选修提高 647 词默认 `week_words=13.0`、`weeks=50`（加速 25 词/周 × 26 周），四层口径增加 `headword_equivalent_delta_vs_4000=72`、`family_equivalent_delta_vs_4000=-209` 与 `benchmark_interpretation`；主题矩阵新增 `child_eligible_count`、`non_child_eligible_pct`、`academic_or_formal_share_pct`、`audit_flags`（小学高适龄 87.2% 低于 95% 标记；初中/高中/CET-4/CET-6 general 占比超 55% 标记）。
- 可学化与存储：258 个功能词（55/45/37/18/50/20/18/15）与 441 条补充短语继续按周挂载，词卡 1,034 条 + 补充 441 条 = 1,475 条可用，必学配额 1,000 条；状态前缀升级为 `cijie_learning_loop_v196_state_`，兼容迁移 v1.95 及更早记录。
- 产物与验证：单文件 `dist/cijie-learning-loop-v1.96.html`（6,698,812 字节，SHA-256 `29d818b278f59bff292f54775140eda959054c1574c0f710b038a73a245320c3`）；PWA `dist/cijie-pwa-v1.96/`（缓存 `cijie-pwa-v1.96.0`）；学习应用审计 **127/127**、真实浏览器 E2E **19/19**、项目健康 31/31。
- **版权与诚实边界**：本轮未新增词条、义项、短语、用法或 IPA 来源，未引入任何新的第三方词频、语料、词典或词表；全部规则与模拟为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；真实学生数据 0；不宣称提分或绝对零法律风险。

## [1.95.0] — 2026-12-29
- 学习应用 6.5（增量层 `learning_loop_v195.py`）：不改写 v1.94 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词仍为 150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500 = 5,600，267 个加速自学周。
- 数值修正：CET-4 milestone note 改为“低 111（-2.7%）”；CET-6 milestone note 与 `ATTAINMENT_POSITION_POLICY` 同步为 5,341 / 低 77 / -1.4%。
- 可学化：258 个功能词（55/45/37/18/50/20/18/15）与 441 条补充短语按周挂到 `weeks[].function_words` / `weeks[].phrase_supplement`，课程包同步 `function_word_pack` / `phrase_supplement_pack`；学习应用每周新增“本周功能词螺旋”“本周必学短语”，支持点击发音。
- 拼写变体：23 组扩到 30 组（新增 mold/mould、plow/plough、catalog/catalogue、airplane/aeroplane、tire/tyre、curb/kerb、draft/draught），课程池实际移除 26 个变体并同池顺延补位；词族 5,083（基础 5,005 + 派生 595，归并减少 517）、词族等效 5,341、CET-6 严格缺口 77。
- CET 达标补强包：自有可入课池剩余仅 25 词，不虚构新词；CET-4 新增 12 词 + 111 词族复习（补强后 4,047，剩余缺口 100）；CET-6 新增 13 词 + 77 词族复习（补强后 5,349，剩余缺口 69）；明确严格词族口径与官方词目口径差异。
- 三年级起点补强包：40 词扩到 150 词，使用后 640 内容词 / 632 词族 / 777 内容词目等效 / 769 词族等效，与一年级起点持平；同步 `GRADE_PATHWAYS`、`CURRICULUM_BENCHMARKS`、milestone、AI 面板与边界文案。
- 词族倒置与排序：35 个跨学段前瞻词族逐项增加 `anchor_preview`；段内重排 44 处；统一排序规则使八学段首周均不低于阶段均值、相邻后周更容易对子为 0（CET-4 首周 4.03 / 均值 3.96，CET-6 首周 3.85 / 均值 3.72）。
- 负荷模拟：保留简化场景（全通过），新增完整学习日 `full_learning`（听说/拼写/错词/测评分项），如实披露 `all_fit_full_daily_cap=false` 并给出 `recommended_weekly_new_words_for_full_cap`。
- 产物与验证：单文件 `dist/cijie-learning-loop-v1.95.html`（6,466,958 字节，SHA-256 `79b182ef76841d702972742e10b7d5635823d75714c10a9e88d04f56486fbe84`）；PWA `dist/cijie-pwa-v1.95/`（缓存 `cijie-pwa-v1.95.0`）；学习应用审计 121/121、真实浏览器 E2E 19/19；状态键 `cijie_learning_loop_v195_state_`，档案/当前档案键保留 v1.92 名称并迁移旧状态。
- **版权与诚实边界**：本轮未新增词条、义项、短语、用法或 IPA 来源，未引入任何新的第三方词频、语料、词典、词表或模板；全部新规则与模拟为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；当前仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；不宣称绝对零法律风险。

## [1.94.0] — 2026-12-29
- 学习应用 6.4（增量层 `learning_loop_v194.py`）：不改写 v1.93 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词仍为 150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500 = 5,600，267 个加速自学周。
- 学段词量合理性治理：功能词螺旋配额改为 55/45/37/18/50/20/18/15（累计 258），按 `grade_band` 窗口 258/258 对齐；23 组英美拼写变体归并（只保留美式主词条，词卡 `spelling_variants` 展示）；同段词族基础词先于派生词 42 处校正（35 个跨学段前瞻词族单列）；短语必学配额 1,000 条（既有 1,034 条 + 自有补充 441 条 = 1,475 条）；主题规则初筛把 general/未标注占比由 68.1% 降至 60.4%；确定性间隔重复负荷模拟（日均峰值 12.7–34.1 分钟均低于封顶）；初中双轨出口；三年级起点 40 词补强包；选修提高四层口径 4,072/3,791；`stage_paths.grade_bands` 与规格一致。
- 四层口径：内容词目 5,600、词族 5,084（基础 5,006 + 派生 594，归并减少 516）、内容词目等效 205→490→777→935→2,005→3,425→4,343→5,858、词族等效 205→487→769→922→1,933→3,204→4,036→5,342；10 条动态参考线、双目标、负荷年龄门控与 6 角色 AI 模拟教研面板延续。
- 产物与验证：单文件 `dist/cijie-learning-loop-v1.94.html`（6,057,975 字节，SHA-256 `c16b83187f8ef375f15f1c6143dba3bd1569ee9b9201d84e90a1a816764cc30f`）；PWA `dist/cijie-pwa-v1.94/`（缓存 `cijie-pwa-v1.94.0`）；审计 113/113、真实浏览器 E2E 19/19；状态键 `cijie_learning_loop_v194_state_`，档案/当前档案键保留 v1.92 名称并迁移旧状态。
- **版权与诚实边界**：本轮未新增词条、义项、短语、用法或 IPA 来源，未引入任何新的第三方词频、语料、词典、词表或模板；17 条覆盖释义/例句均为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；11 档预设仍是原创可配置预设，**不是官方课标、教材或考试范围**；当前仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；不宣称绝对零法律风险。


## [1.93.0] — 2026-12-29

- 学习应用 6.3（增量层 `learning_loop_v193.py`）：不改写 v1.92 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词仍为 150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500 = 5,600，267 个加速自学周。
- 四层词量口径：内容词目 150→390→640→780→1,800→3,200→4,100→5,600；词族 150→387→632→767→1,729→2,981→3,794→5,088（5,600 = 5,088 词族，派生词 588、基础词 5,012、归并减少 512）；内容词目等效 195→470→755→910→1,985→3,415→4,335→5,858；词族等效 195→467→747→897→1,914→3,196→4,029→5,346。
- 动态参考达标线：课程走完 ≠ 学段达标；10 条参考线按周计算首次到达周次与缺口，CET-4 4,147 四级第 29 周（词族口径六级第 4 周），CET-6 5,418 六级第 36 周（词族口径课程末差 72）；小学出口 755/747 位于义教二级 605–805 约 75%/71% 中上部，不是满配上限；初中 1,985/1,914 接近三级+满配，高中 3,415/3,196 词族口径对齐选择性必修上限。
- 功能词八学段螺旋：首次引入配额 45/35/35/15/55/30/20/23（累计 45→80→115→130→185→215→235→258），后续两学段 + 本学段出口复习；短语必学配额 535 条（30/40/50/30/150/140/50/45），既有 1,031 条其余保留为认读/拓展。
- 认读/产出双目标与负荷门控：认读 150/390/640/780/1,800/3,200/4,100/5,600，产出规划区间 [60,90]/[150,220]/[300,400]/[400,500]/[900,1,100]/[1,600,1,900]/[2,200,2,500]/[2,800,3,200]；每日封顶 15/20/25/25/30/35/35/40 分钟，每周封顶 75/100/125/125/150/175/175/200 分钟；加速模式默认不开启，低龄需监护人确认；年龄门控 5/8/10/11/12/15/16/18 岁非永久硬封锁。
- 主题适龄矩阵：课程词 general/未标注 68.1%（小学低 32.0%→六级 78.2%，全库约七成）列入后续待办；中国文化表达在既有主题中通过原创例句/读本/输出任务承载。
- 路径估算与模拟面板：`compute_pathway_plan_v193()`（初中→CET-6 抵扣 300 词、加速总周数 178）；6 角色 AI 模拟教研面板（synthetic=true / human_review=false，不代表真人教师意见）。
- 产物与验证：单文件 `dist/cijie-learning-loop-v1.93.html`（5,885,010 字节，SHA-256 `c0d309545217d154efe41e95e343b6f3ef50b5560d9b39e51453a3a31988ae2c`）；PWA `dist/cijie-pwa-v1.93/`（缓存 `cijie-pwa-v1.93.0`）；审计 107/107、真实浏览器 E2E 19/19；状态键 `cijie_learning_loop_v193_state_`，档案/当前档案键保留 v1.92 名称并迁移旧状态。
- 边界：四六级量级仅作常见备考参考；2016 大纲共 5,418 词目未复制；全部 `synthetic=true / human_review=false`，真实学生数据 0。

## [1.92.0] — 2026-12-29

- 学习应用 6.2（增量层 `learning_loop_v192.py`）：不改写 v1.91 及更早模块、主词库 15,753 词与冻结主内容库；八学段内容词仍为 150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500 = 5,600，267 个加速自学周。
- 三层口径：新增“等效总词目 = 内容词 + 功能词/封闭类基础词（累计 258 个）”，累计 320→560→810→1,019→2,054→3,455→4,355→5,858；新增“稳定掌握目标 = 累计内容词 × 0.85”（128/332/544/663/1,530/2,720/3,485/4,760，规划假设）；短语单列 1,031 条。
- 三线定位：小学高≈810 满配上限；初中≈2,054 三级+满配略超/中考拔高；高中≈3,455 选择性必修+约 8% 拔高；CET-4≈4,355 区间内；CET-6≈5,858 区间上半。
- 里程碑修正：初中新增第 29/38 周末 1,360/1,540 内容词（≈1,614/1,794 总词目）三级/三级+参考；高中删除第 12 周末 2,100 内容词=必修的误标，改为第 38/46 周末 2,750/2,950 内容词（≈3,005/3,205 总词目）作选择性必修上下限参考；保留高中选修提高 665 词 / 27 周可选分支。
- 学制与路径：新增六三制/五四制 × 一年级/三年级起点四条路径（三年级起点小学出口 490 内容词≈660 总词目）；五四制同步周 60/60/60、初中 144 周；默认学校同步节奏，267 周加速模式为可选；CET-6 提供 20–25 词/周、约 60–75 周替代路线。
- 词性与排序：小学低 28 动词/28 形容词/94 名词，小学中 42/43/155，小学高 39/33/168/10 副词；每周词性均匀交错，各学段首周词性≥3 种；CET-4/6 高价值词优先，CET-6 保留预设梯度；CET-4 首周不再出现 sheriff/dashing/vanity；加入语境可解码性启发式，读本预检 0 标记。
- 学习洞察：`build_learning_insights_v192` 新增 `mastery_adjusted`（内容词/等效总词目覆盖目标、稳定掌握目标、缺口与进度）。
- 产物与验证：单文件 `dist/cijie-learning-loop-v1.92.html`（5,763,262 字节，SHA-256 `9c6d1cf4b84c3d9eae26af208cff7a785fe883eda6f1952eb6253d2392906182`）；PWA 包 `dist/cijie-pwa-v1.92/`（缓存 `cijie-pwa-v1.92.0`）；审计 95/95、真实浏览器 E2E 18/18。
- 边界：四六级量级仅作常见备考参考；2016 大纲共 5,418 词目、六级词加星，未复制官方词表；全部 `synthetic=true / human_review=false`，真实学生数据 0。

## [1.91.0] — 2026-12-29

- 学习应用 6.1（增量层 `learning_loop_v191.py`）：保持八学段 5,600 个可入课内容词 / 267 个加速自学周不变，不改写 v1.90 及更早模块、主词库 15,753 词与冻结主内容库。
- 学段达标口径：界面「核心 / 进阶」改为「基础段 / 提升段」，明确“学段达标 = 基础段 + 提升段”；新增仅基础段累计披露（100/244/394/474/1,074/1,774/2,274/3,024），词量面板并列展示“仅基础段累计”与“完整累计”。
- 高中里程碑：第 12 周末约 2,100 词（必修参考量级）、第 56 周末 3,200 词（选择性必修参考量级）；新增 665 词 / 27 周选修提高可选分支（累计 3,865 个可入课内容词，对应约 4,200 预设），不插入八学段线性主路径，也不作为 CET-4 前置。
- CET-6 覆盖修复：CET-6 选词先从 `cet4_core` 取剩余 63 词、再从 `cet6_core` 取 1,437 词；CET-6 累计对 `cet4_core` 可入课池覆盖率由 98.8% 提升至 100.0%，对 `cet6_core` 仍为 99.1%，CET-6 仍为 1,500 新词、累计 5,600。
- 节奏与起点诊断：明确 267 周为每周 5 天的加速自学周，新增学校同步周参考（72/72/72/18/108/108/36/50 周）与同步周词量折算；「54 题诊断定级」改称「54 题起点诊断」，明确不是标准化考试、不是词汇量测量、不验证前置学段全部词汇，入口路径附前置累计与第 1 周补漏提示。
- 词量看板：新增五口径表、11 档预设总词目/可入课内容词换算（`cet4_core` 4,500→4,163，`cet6_core` 6,000→5,651）与四六级官方词表口径说明（2016 年大纲共 5,418 个词目、六级词加星，未复制官方词表，`cet4_core`/`cet6_core` 为自有累计预设）。
- 产物与验证：267 篇词境读本、16 篇锚定故事、11,483 行音频清单（0 随包音频）；单文件 `dist/cijie-learning-loop-v1.91.html`（5,704,500 字节，SHA-256 `e4d17930a47199b57223e1354efe405759052db2fff3f6fdf40651a64d9825f0`）；PWA 包 `dist/cijie-pwa-v1.91/`（缓存 `cijie-pwa-v1.91.0`）；真实浏览器 E2E 18/18、审计 86/86。
- 边界：四六级量级仅作常见备考量级对照，不是官方大纲；全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0。

## [1.90.0] — 2026-12-28

- 学习应用 6.0（增量层 `learning_loop_v190.py`）：在 v1.89 六学段基础上新增大学英语四级（CET-4）与大学英语六级（CET-6），形成八学段路径；不改写 v1.89 及更早模块、主词库 15,753 词与冻结主内容库。
- 八学段词量：小学低 150 / 小学中 240 / 小学高 250 / 小初衔接 140 / 初中 1,020 / 高中 1,400 / 大学四级 900 / 大学六级 1,500 = 5,600 词；每周新词 10 / 12 / 10 / 10 / 20 / 25 / 25 / 30；周数 15 / 20 / 25 / 14 / 51 / 56 / 36 / 50 = 267 周（核心 148 + 进阶 119）；累计 150→390→640→780→1,800→3,200→4,100→5,600。
- CET-4：900 词（核心 500 + 进阶 400），20 + 16 = 36 周，每天 25 分钟；CET-6：1,500 词（核心 750 + 进阶 750），25 + 25 = 50 周，每天 30 分钟。
- 预设对齐：CET-4 累计 4,100 词 100% 落在 `cet4_core`，覆盖其过滤后可入课内容词 4,163 的 98.5%；CET-6 累计 5,600 词 100% 落在 `cet6_core`，覆盖其过滤后可入课内容词 5,651 的 99.1%。
- 54 题诊断定级（小学至高中 42 题 + 大学四级 6 题 + 大学六级 6 题；`cet4` 阈值 44、`cet6` 阈值 50）；36 个 CET-4 主题、50 个 CET-6 主题；4 篇新增锚定故事（`as190_cet4_01/02`、`as190_cet6_01/02`），八学段共 16 篇。
- 267 篇词境读本、16 篇锚定故事、11,483 行音频清单（0 随包音频）；单文件 `dist/cijie-learning-loop-v1.90.html`（5,643,558 字节，SHA-256 `b954c9c785ee58c90399048addd527efeee26c27f8cc0f664bcf8f79db468cd4`）；PWA 包 `dist/cijie-pwa-v1.90/`（缓存 `cijie-pwa-v1.90.0`）；真实浏览器 E2E 18/18、审计 81/81。
- 边界：四六级仅作常见备考量级对照，不是官方大纲；全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0。

## [1.89.0] — 2026-12-28

- 学习应用 5.0（增量层 `learning_loop_v189.py`）：不改写 v1.88 及更早模块、主词库 15,753 词与冻结主内容库。
- 六学段词量重排：小学低 150 / 小学中 240 / 小学高 250 / 小初衔接 140 / 初中 1,020 / 高中 1,400 = 3,200 词；每周新词 10 / 12 / 10 / 10 / 20 / 25；周数 15 / 20 / 25 / 14 / 51 / 56 = 181 周（核心 103 + 进阶 78）；累计 150→390→640→780→1,800→3,200，分别对齐小学 500–800、初中 1,600–2,000、高中选择性必修 3,000–3,200 的课标量级。
- 课程包与 11 档累计预设统一选词口径：小学毕业 640 词中 608 词直接落在 `primary_core`（95.0%，覆盖其全部 608 个可入课内容词）；初中累计 1,800 词覆盖 `junior_core` 1,534 个可入课内容词 100%（直接重合 85.2%）；高中累计 3,200 词覆盖 `senior_core` 3,172 个可入课内容词 100%（直接重合 99.1%），另从 `senior_elective` 补 28 词，3,200 词 100% 落在 `senior_elective` 4,200 预设内。
- 新词配额过滤：冠词/介词/连词/代词/限定词/数词/感叹词/助动词/小品词/情态动词/缩写、`proper_name`/`abbreviation`/`inflected` 词条、常见不规则屈折形式、封闭类副词/应答词/疑问词、高/中敏感内容词不占新词配额；小学低年级在 G1 内容词内按 15 动词 / 30 形容词 / 105 名词的词频优先配额选取（平均 Zipf 4.99→5.32）。
- 学段词带分布：小学低 G1 150；小学中 G2 240；小学高 G1 108 / G2 110 / G3 32；衔接 G3 127 / G4 13；初中 G3 659 / G4 149 / G5 162 / G6 43 / G7 7；高中 G3 506 / G4 279 / G5 276 / G6 278 / G7 61。
- 181 周各 1 篇独立词境读本（ID `wr189_<stage>_<track>_wNN`，10–25 个目标词，按 5 个学习日分组，问题 2–5 题，预检 0 标记）；12 篇锚定故事（每学段第 1 周与第 9 周或最后一周挂载，24 次 assignment）；音频清单 6,593 行（3,200 词 + 3,200 句 + 181 读本 + 12 锚定故事，随包音频 0）。
- 学习应用 5.0：模板 `learning_loop_v189.html`（学段词量口径面板、动态周词数显示、状态键 v189 并兼容 v188–v185 迁移）；单文件 `dist/cijie-learning-loop-v1.89.html`（3,879,625 字节，SHA-256 `bb54686c91fa3f9c83309e7540fbd35317a75a131e4efccda4206e9a5bf4b40d`）；PWA 包 `dist/cijie-pwa-v1.89/`（缓存 `cijie-pwa-v1.89.0`）；真实浏览器 E2E 18/18。
- 新增 `scripts/build_learning_loop_v189.py`、`e2e_pwa_v189.py`、`audit_learning_loop_v189.py`（57/57）、`tests/test_v89.py`、`docs/LEARNING_LOOP_v1.89.md`；v1.88 及更早冻结 HTML 与报告不改写。
- 边界：全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0；不是官方课标或标准化测评，不宣称提分或绝对零法律风险。

## [1.88.0] — 2026-12-28

- 学习应用 4.0（增量层 `learning_loop_v188.py`）：不改写 v1.87 及更早模块、主词库 15,753 词与冻结主内容库。
- 存储韧性 3.0：状态新增 `rev` / `updated_at`；localStorage 与 IndexedDB 冲突按修订号→时间戳合并；档案列表与当前档案镜像到 IDB；最近 5 份自动快照（首次保存、切换档案、每 10 个修订号、导入/重置前）与页面“恢复最近自动备份”；坏 JSON 写入 `cijie_quarantine_*` 后尝试从 IDB 恢复；修复 v1.85 旧键前缀缺尾随下划线导致迁移失效的真实缺陷，并保留 `cijie_learning_loop_v185_state` / `v184` 精确键兜底。
- 可安装 PWA 离线包 `dist/cijie-pwa-v1.88/`：`manifest.webmanifest`（standalone、theme_color #0f5c5c）、`sw.js`（缓存 `cijie-pwa-v1.88.0`、5 项预缓存、同源缓存优先、离线回退）、192/512 原创 PNG 图标与安装说明；单文件 `dist/cijie-learning-loop-v1.88.html`（3,613,357 字节，SHA-256 `df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb`）保留。
- 14 天学习洞察：活跃天数、连续打卡、最长连续、到期/过期、易错词（练习 ≥3 次且正确率 <60%）、四维稳定/掌握与 5 类下一步建议；规则统计，不是测评。
- 质量提示校准：33 条 v1.86 AI 模拟 `revise_hint` 经确定性规则复核全部为 `likely_false_positive`（引号句末 4 / 子串或连字符 6 / 自然重复 3 / 短释义阈值 20），`human_review=false`。
- 真实浏览器 E2E `scripts/e2e_pwa_v188.py`：桌面 Microsoft Edge 无头 + 同源 iframe + 挂起资源，18/18 通过，覆盖 Service Worker 激活、5 项缓存、PWA 状态、v1.85 迁移、快照恢复、损坏恢复与离线回退；真实 Android/iOS 手机矩阵未实测。
- 新增 `scripts/audit_learning_loop_v188.py`（88/88）、`project_health_v188.py`、`history_guard_v188.py`、`doc_consistency_v188.py`、`rebuild_v188.py`、`tests/test_v88.py`；v1.87 及更早冻结 HTML 与报告不改写。

## [1.87.0] — 2026-12-28

- 四维间隔掌握度 2.0：认读/听辨/拼写/运用各自记录跨日期成功日期、spaced_success、distinct_days、next_due；4 级需至少 4 次练习、正确率 ≥90%、连续答对 ≥3 次且在至少 3 个不同日期成功；四维均 ≥3 为稳定、四维均为 4 为掌握；新增分维度到期复习队列并挂入每日计划。
- 学习强度三档：支持（选做最多 2 项）/ 标准（3 项）/ 挑战（加 5 分钟、选做最多 5 项并增加连续叙事锚定故事拓展）。
- 新增 12 篇项目原创连续叙事锚定故事（六学段各 2 篇，平均 123.8 词，已知词覆盖均值 0.995，审计 0 标记）；核心包第 1/9 周、进阶包第 1 周/12 周包第 1/9 周挂载，共 22 个周次；与 128 周词境读本、原分级拓展故事形成三层阅读；`synthetic=true / human_review=false`。
- 写作反馈 2.0：新增句末标点、小写 i、句首变化、重复实词与最多 3 条修订建议/4 项修订清单；仍不是自动评分。
- 音频清单扩至 6,540 行（单词 3,200 + 例句 3,200 + 读本 128 + 锚定故事 12），新增分层生产计划（Tier1 940 / Tier2 3,200 / Tier3 2,400，约 553.7 分钟）与 QC/权利记录模板；随包音频仍为 0。
- 新增 `src/cijie/learning_loop_v187.py`、`src/cijie/data/anchor_stories_v187.json`、`src/cijie/templates/learning_loop_v187.html`、`dist/cijie-learning-loop-v1.87.html`（3,591,254 字节，SHA-256 `fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94`），审计 110/110 通过。
- 离线应用状态键升级到 v187，兼容 v186/v185 旧键；新增 localStorage + IndexedDB 镜像、beforeunload/visibility 自动保存；不改写 v1.86 及更早冻结产物。
- 内容质量：3,200 卡规则扫描阻断项 0；v1.86 AI 模拟评审 33 条 revise_hint 校准为 26 条 likely_false_positive + 7 条 needs_human_spotcheck；仍 `human_review=false`。
- 新增 `scripts/build_learning_loop_v187.py`、`audit_learning_loop_v187.py`、`semantic_qa_v187.py`、`content_quality_v187.py`、`project_health_v187.py`、`history_guard_v187.py`、`doc_consistency_v187.py`、`rebuild_v187.py` 与 `tests/test_v87.py`；3,200 词 / 128 周课程与主词库 15,753 词不变；真实学生数据 0、真人教师评分 0。

## [1.86.0] — 2026-12-28

- 阅读对齐：128 周各生成独立「词境读本」（本周 25 个目标词原创语境句，5 个学习日 × 5 句），目标词覆盖 1.000、词形还原后已知词覆盖 0.996、平均 175.6 词、目标词 token 密度 0.151；原分级故事保留为 `extension_passage` 拓展故事阅读；读本审计 128 篇、唯一 ID 128、标记 0。
- 学习闭环 3.0：四维掌握度（认读/听辨/拼写/运用）、输出词/认读词分层、10/12/15/18/20/25 分钟学段限时每日计划（核心 + 选做）、24 个语法—功能板块与每周句型任务、写作规则反馈（不是评分）、口语四维量表、周测。
- 音频清单扩至 6,528 行（单词 3,200 + 例句 3,200 + 128 篇读本朗读脚本），仍 0 个随包音频，全部 `pending_own_recording_or_buyout_license`。
- 单文件离线应用 `dist/cijie-learning-loop-v1.86.html`（3,416,368 字节，SHA-256 `56cef176d265ccfa770f2f63d0801d22b3ad48f90da9649e29a14d574e58f0d6`），`scripts/audit_learning_loop_v186.py` 77/77 通过。
- 新增 `learning_loop_v186.py`、`learning_loop_v186.html`、`build_learning_loop_v186.py`、`audit_learning_loop_v186.py`、`semantic_qa_v186.py`、`project_health_v186.py`、`doc_consistency_v186.py`、`history_guard_v186.py`、`rebuild_v186.py`、`tests/test_v86.py` 与 v1.86 文档；v1.83/v1.84/v1.85 冻结资产与报告不改写；`synthetic=true / human_review=false`，真实学生数据 0、真人教师评分 0。

## [1.85.0] — 2026-12-28

### 课程连续性 · G7 深度补强 · 学习闭环 2.0 · 可解码性画像 · AI 模拟评审团
- 新增 `src/cijie/learning_loop_v185.py` 并导出顶层 API：六学段核心包 1,800 词 / 72 周 + 六学段进阶包 1,400 词 / 56 周 = 3,200 词 / 128 周，新增课程连续性地图；进阶阅读为核心阅读回看。
- 新增独立补充层 `src/cijie/data/course_depth_supplement_v185.tsv`（210 行：206 个缺综合深度 G7 词 + 4 个缺用法词），高中核心包综合深度 300/300、用法 300/300、短语 225/300、义项 15/300；不改写主词库与冻结主内容库。
- 学习闭环 2.0：每周 5 题句内填空、2–4 题阅读问答；每日计划 11 类；新增看中文写英文、写作工作台、跟读自评与本地录音回放、复习自评（easy/ok/hard）、错因诊断、导入恢复、多档案与打印；42 题定级增加置信提示与教师覆盖标记。
- 单文件离线应用 `dist/cijie-learning-loop-v1.85.html`（1,800 词核心 + 1,400 词进阶，0 个随包音频），`scripts/build_learning_loop_v185.py` 与 `scripts/audit_learning_loop_v185.py` 审计 66 项全部通过。
- 新增 `scripts/semantic_qa_v185.py`：3,200 卡规则预审 0 标记、128 行阅读可解码性画像（平均目标词覆盖 0.016，低覆盖 126 行，如实披露）、3 角色 AI 模拟评审团（3,167 accept / 33 revise）与 375 行工作台分流（228/126/21，人工已复核 0 行）、6,400 行音频清单（0 个随包音频）、合成教师班级报告样例（SYN-V185-01/02/03）。
- 新增 `scripts/project_health_v185.py`、`scripts/doc_consistency_v185.py`、`scripts/history_guard_v185.py`、`scripts/rebuild_v185.py`、`tests/test_v85.py` 与 v1.85 文档；v1.83/v1.84 冻结资产与报告不改写；`synthetic=true / human_review=false`，真实学生数据 0、真人教师评分 0。

## [1.84.0] — 2026-12-28

### 六学段独立课程包 · 12 周主题课程 · 42 题定级 · 学段化每日计划
- 新增 `src/cijie/learning_loop_v184.py` 并导出顶层 API：六学段各自 300 词课程包（共 1,800 词，G1 / G2 / G3 / G4 / G5–G6 / G7），每学段 12 周 × 25 词；72 周均绑定本学段分级阅读（72 篇/次）、拼读专项、语言功能与输出任务；修复 v1.83 六学段共用 300 词包的学段错位。
- 选词采用 zipf + 释义/短语/用法深度加权，功能词降权；短语只挂中心词，避免 `the` 等误挂；高中 G7 课程包综合深度 94/300 如实列为缺口。
- 42 题原创诊断定级（G1–G7 每带 6 题，3 种题型 × 2）与 6 阈值分段；每日计划按当前学段/周/日期生成 8 类任务；1/3/7/14 天复习、5 级掌握度、家长摘要与教师离线班级报告。
- 新增单文件离线应用 `dist/cijie-learning-loop-v1.84.html`（1,475,768 字节，无网络、无第三方资源、0 个随包音频），`scripts/build_learning_loop_v184.py` 与 `scripts/audit_learning_loop_v184.py` 审计 31 项通过。
- 新增 `scripts/semantic_qa_v184.py`：1,800 课程卡规则预审 0 标记、420 探针回归校准（如实披露新造语义错配规则检出 0.0%）、375 行人工复核工作台全部 `pending_human_review`、3,600 行音频权属清单（0 个随包音频）、合成教师班级报告样例（SYN-V184-01/02，非真实学生数据）。
- 新增 `scripts/project_health_v184.py`、`scripts/doc_consistency_v184.py`、`scripts/history_guard_v184.py`、`scripts/rebuild_v184.py`、`tests/test_v84.py` 与 v1.84 文档；旧 v1.82/v1.83 报告保持冻结；`synthetic=true / human_review=false`，真实学生数据 0、真人教师评分 0。

## [1.83.0] — 2026-12-28

### 学习引擎 2.0 · 语义质检与人工工作台 · 教师离线班级报告 · 音频权属清单
- 新增 `src/cijie/learning_loop_v183.py` 并导出顶层 API：六学段 × 7 维度能力图谱、四条多入口路径、28 题原创诊断定级、每日 10–20 分钟计划、1/3/7/14 天间隔复习、5 级透明掌握度、家长摘要与教师离线班级报告；`build_daily_plan` 以 `build_daily_plan_v183` 别名导出，避免覆盖既有复习模块同名函数。
- 新增单文件离线应用 `dist/cijie-learning-loop-v1.83.html`（无网络、无第三方资源、0 个随包音频，仅调用设备本地 speechSynthesis）；`scripts/build_learning_loop_v183.py` 与 `scripts/audit_learning_loop_v183.py` 审计 20 项通过。
- 新增 `scripts/semantic_qa_v183.py`：5 维语义评分表、300 卡表面+跨卡预审（标记 0 卡）、60 卡 × 7 条件 = 420 探针回归校准（规则可检出召回 100.0%、干净误报 0.0%、语义错配复制检测 100.0%，真实语义错配规则检出率 0.0% 如实披露）；375 行人工复核工作台全部 `pending_human_review`，AI 仅给处置提示；600 行音频生产权属清单（0 个随包音频）；合成教师班级报告样例（非真实学生数据）。
- 新增 `docs/LEARNING_LOOP_v1.83.md`、`docs/SEMANTIC_QA_v1.83.md`、`docs/REVIEW_WORKBENCH_v1.83.md`、`docs/AUDIO_MANIFEST_v1.83.md`、`docs/TEACHER_CLASS_REPORT_v1.83.md`、`docs/UPGRADE_NOTES_v1.83.md` 与 `tests/test_v83.py`；全部 AI 辅助与模拟数据 `synthetic=true / human_review=false`，真实学生数据 0、真人教师评分 0，不宣称提分或绝对零法律风险。

## [1.82.0] — 2026-12-28

### 全学段成长路径 · 听说训练闭环 · 内容复核队列 · 对抗校准 · 真实试点台账
- 新增 `src/cijie/learning_loop_v182.py` 并导出顶层 API：六条原创学段路径（小学低/中/高、小初衔接、初中、高中，不重叠覆盖 G1–G7 15,753 词）、每条 12 周主题计划、300 组离线听力实验室数据（听音选词/听句选义/听写）、7 类拼读支持、4 级写作阶梯与本机进度汇总；全部为原创能力梯度，不是官方课标。
- 新增单文件离线应用 `dist/cijie-stage-paths-v1.82.html`（314,321 字节；无网络/无第三方资源/0 个随包音频；仅调用设备本地 speechSynthesis；localStorage 保存并可导出 JSON）与可打印指南 `dist/cijie-stage-path-guide-v1.82.md`；`scripts/build_stage_app_v182.py` 与 `scripts/audit_stage_app_v182.py`（16 项通过）。
- 新增 `scripts/content_lint_v182.py`：300 词 1,670 条例句/译文 0 blockers；全库 23,433 条例句/译文 + 91 篇短文 0 blockers；短语词元屈折 + 宾语插入匹配使未命中由 522 降到 59 条；80 组重复例句、89 组重复译文、126 条敏感词、59 条短语未命中、21 条中文含拉丁字母列入复核。
- 新增 `scripts/build_review_queue_v182.py`：375 行 `content_review_queue_v182.csv`，全部 `pending_human_review`、已复核 0 行。
- 新增 `scripts/review_calibration_v182.py`：60 卡 × 7 条件 = 420 探针；可检出缺陷召回 99.3%、干净误报 0.0%、语义错配漏检 100%；明确规则预审盲区，全部为合成数据。
- 新增 `scripts/pilot_status_v182.py`：空白台账 `pilot_data_template_v182.csv`（0 行），状态 `awaiting_human_data`；新增 `docs/REAL_PILOT_PROTOCOL_v1.82.md`、`docs/AUTHORSHIP_AND_AI_PROVENANCE_v1.82.md`、`docs/PILOT_STATUS_v1.82.md`。
- 新增 `docs/STAGE_PATHS_v1.82.md`、`docs/LISTENING_LAB_v1.82.md`、`docs/CONTENT_QA_v1.82.md`、`docs/CONTENT_REVIEW_QUEUE_v1.82.md`、`docs/AI_REVIEW_CALIBRATION_v1.82.md`、`docs/UPGRADE_NOTES_v1.82.md` 及 v1.82 健康/一致性/历史守卫/重建/测试脚本；全部 AI 辅助与模拟数据 `synthetic=true / human_review=false`，真实学生数据 0、真人教师评分 0，不宣称提分或绝对零法律风险。

## [1.81.0] — 2026-12-27

### 6 周旗舰课程 · 多档案与听写 · 周输出任务与报告 · 全库 lint 基线
- 新增 `src/cijie/learning_loop_v181.py` 并导出顶层 API：状态格式 `cijie-learning-app-state-1.3`（兼容 1.2/1.1/1.0），6 个周输出任务、家长一页纸/教师观察摘要/6 周结营报告与 Markdown、全档案备份信封与校验、课程包构建；新手写 `scripts/build_learning_app_v181.py` 生成 `dist/cijie-learning-loop-v1.81.html`。
- 离线应用新增多学生独立档案、10 词听写专项（设备本地 speechSynthesis，不夹带音频）、首页周输出任务卡、家长/教师/结营报告与 Markdown 导出、全档案备份导出/导入；修复 `reportModel` 的 `nextSteps` 常量重赋值导致周报渲染失败。
- 内容返修：23 组共享短语中的一方改写独立英文例句/译文，kind 义项换用独立问句；300 词 1,670 条例句/译文 0 blockers、0 跨词重复例句、0 跨词相同中文译文、0 敏感词；`sock` 译文多余空格修正（同步 data 与 src TSV）。
- 新增 `scripts/content_lint_v181.py`：全库核心 15,753 + 用法 3,145 + 义项 1,921 + 短语 2,614 = 23,433 条例句/译文与 91 篇短文 0 blockers；警告：跨条目重复例句 80 组、重复中文译文 89 组、敏感词 126 条、短语屈折未命中 522 条，列入人工抽检/v1.82 分化清单。
- 新增 `scripts/build_evidence_kits_v181.py`：AI 模拟教师预审 60 词 flagged 0（五维均分 5.0）；12 名模拟学生 6 周走查（10 人完成 42 天，全部 `synthetic=true / human_review=false / real_student_data=false`），仅验证软件链路，不是学习效果证据。
- 新增 `scripts/build_course_kit_v181.py`：`dist/cijie-6week-course-kit-v1.81.md` 与可打印 `dist/cijie-6week-course-kit-v1.81.html`；新增 `docs/AUDIO_PLAN_v1.81.md`、`docs/COURSE_MAP_v1.81.md`、`docs/CONTENT_QA_v1.81.md`、`docs/AI_SIMULATED_REVIEW_v1.81.md`、`docs/SIMULATED_CLASS_TRIAL_v1.81.md`。
- 新增 v1.81 审计/JS 冒烟/健康/一致性/历史守卫/重建脚本与 `tests/test_v81.py`；旧守卫按版本委派；真实学生数据 0、真人教师评分 0，不宣称绝对零法律风险。

## [1.80.0] — 2026-12-27

- 新增 `learning_loop_v180.py`：拼写 8 类错因诊断、中译英自动预检（6 种判定）、错因统计、错词本（Markdown/打印）与空可用性问卷汇总；`build_launch_pack_v180()` 升级包契约到状态 1.2 并兼容 1.1/1.0。
- 离线学习应用升级 `dist/cijie-learning-loop-v1.80.html`：拼写错因反馈、中译英预检、周报拼写错因分布、可打印错词本与 Markdown 导出、历史状态迁移；保留 6 周 42 天计划、300 词与 58 条补充层。
- 改写 8 条用法层例句（look/hear/pay/turn/front/beautiful/evening/bright），同词跨层例句复用 0 组；新增适龄敏感词与中文自然度 lint，1,670 条例句/译文 0 blockers、1 类警告。
- 新增试点工具包：`docs/PILOT_PROTOCOL_v1.80.md`、`docs/TEACHER_REVIEW_KIT_v1.80.md`、`docs/ETHICS_CONSENT_v1.80.md`、`docs/USABILITY_SURVEY_v1.80.md`、`docs/AI_SIMULATED_REVIEW_v1.80.md`、`docs/MISTAKE_BOOK_v1.80.md`、`dist/cijie-v1.80-mistake-book.html` 与空白记录模板。
- 全部 AI 辅助内容仍为 `synthetic=true / human_review=false`，真人教师评分 0、真实学生数据 0；不宣称绝对零法律风险。

## [1.79.0] — 2026-12-27

- 新增 `learning_loop_v179.py`：300 词拼写与中译英输出题、5 级掌握度、错词加练、6 周 42 天衔接营、6 周汇总与 58 条学习端补充层合并。
- 新增 `src/cijie/data/launch_depth_supplement_v179.tsv`：28 条原创义项 + 30 条原创短语，使 300 词义项与短语双层完整达到 300/300；不修改冻结主内容库。
- 新增离线学习应用 `dist/cijie-learning-loop-v1.79.html`（6 周计划、拼写输出、可选中译英、错词加练、周复盘、5 级掌握分布）。
- 新增 6 周营打印包 `dist/cijie-v1.79-six-week-camp.html`、空白真人试点工具包 `dist/cijie-v1.79-real-pilot-kit.html`、内容质量 lint 与 12 个合成画像走查（非学习效果证据）。
- 离线产物审计 25 项通过；Node 桩 DOM 冒烟通过；全部 AI 辅助内容仍为 `synthetic=true / human_review=false`，无真实学生数据，不宣称绝对零法律风险。


本项目遵循语义化版本；算法规范版本独立标注为 `CGF-x.y`。

## [1.78.0] — 2026-12-27

### 学习闭环 MVP · 300 词深度样板 · 离线单文件应用 · 空白真人试点工具包

- **学习闭环引擎**：新增 `src/cijie/learning_loop_v178.py`（300 词学习包、12 题启发式定级、28 天透明间隔计划、词义/完形检索题、周报摘要、试点试卷生成、阅读篇目筛选）并导出到 `cijie` 顶层 API。
- **小升初衔接 300 词 A 级深度样板**：从 `junior_core` 教学 depth 实词中按 140 名词 / 90 动词 / 70 形容词配额选词，103 个仅用于选词的编辑排除项过滤疑似屈折/同形与文学旧式词（不改动词库）；300/300 具备核心释义、原创例句、中文译文、用法提示与双题型检索；300/300 至少具备义项或短语之一；242/300（80.67%）义项与短语双层都有，0 词两层都缺。
- **离线学习应用**：新增模板 `src/cijie/templates/learning_loop_v178.html` 与 `scripts/build_learning_app_v178.py`，生成 `dist/cijie-learning-loop-v1.78.html`（无外链、无第三方脚本/字体/图片/音频、无登录）；包含定级测、词卡、检索检测、28 天计划、G3/G4 可解码阅读、周报、JSON 导入导出与打印；学习记录仅存本机 localStorage。
- **可解码阅读与音频边界**：应用只选 v1.77 审计 ≥95% 的 6 篇 G3/G4 短文；新增 `reports/v1.18/audio_recording_script_v178.tsv` 300 行原创录音脚本，0 个随包音频；本地朗读仅调用设备系统语音。
- **真人证据工具包（空白）**：新增 `scripts/build_real_pilot_kit_v178.py`，生成 `docs/REAL_PILOT_KIT_v1.78.md`、`dist/cijie-v1.78-real-pilot-kit.html` 与 `reports/v1.18/real_pilot_kit_v178.json`；A/B 各 20 题且单词零重叠，含教师说明、监护人同意/学生同意、4 周记录表与评分表，状态 `awaiting_human_data`。
- **合成流程走查（非效果证据）**：新增 `scripts/ai_sim_walkthrough_v178.py`，12 个虚构画像走完定级→28 天计划→周报；起点 G1 1 / G2 7 / G3 4，8,865 次模拟交互，0 空白天；结果明确标注软件压力测试，不是学习效果证据。
- **质量审计与测试**：新增 `audit_learning_loop_v178.py`（17 项检查）、`smoke_app_logic_v178.py`（Node 桩 DOM 冒烟完成第 1–2 天学习队列）、`tests/test_v78.py`、重建入口 `scripts/rebuild_v178.py` 与 `scripts/doc_consistency_v178.py`。

## [1.77.0] — 2026-12-27

### 科学分级深化 · 三层教学目标 · 词性覆盖层 · 缺口队列 · 内容 lint · 短文可解码性 · 真人证据工具包 · 逐条复核状态

- **三层教学目标**：新增 `src/cijie/teaching_tiers_v177.py`，把词分为 depth（名词/动词/形容词，需义项+搭配）、usage（副词/介词/代词等功能词，需用法提示）与 recognition（屈折/专名/缩写，仅识别）；新增期望深度、充分度与优先级评分启发式。`junior_core` depth 目标 1,454，义项覆盖 62.86% / 短语 64.86% / 两层都覆盖 49.66% / 充分度≥1 占 40.37%，usage 目标覆盖 100%。
- **词性覆盖层**：新增 `lexical_overrides.py`（beside→prep、indeed→adv、spoke→verb/inflected、frank→adj、yes→interj、dear→adj），不写回冻结主词库，附 reason/audit_note；`lexical_metadata_audit_v177.py` 审计 16 个可疑词头，6 条覆盖、5 词实际改变、3 词移出 depth。
- **深度画像与优先队列**：`grade_depth_profile_v177.py` 输出 11 档 + G1–G7 深度画像；`priority_gap_queue_v177.py` 输出 depth 33,938 行、usage 1,180 行队列（仅候选优先级；头部仍混有语料噪声，未据此自动扩内容）。
- **内容质量**：`content_lint_v177.py` 检查核心/用法/义项/短语四层，blockers=0、advisories=3；`decodability_audit_v177.py` 审计 91 篇分级短文 own-band 可解码率（G1 81.81% → G7 100%，G1/G2 是多数学篇低于 95% 的短板）。
- **真人证据工具包**：`human_evidence_kit_v177.py` 确定性抽样 240 条主评 + 24 条重叠锚题分派 T1/T2/T3，并对 40 对词目做成对比较；`analyze_teacher_review_v177.py` 在未填写时诚实返回 `awaiting_human_data`（0 条真人评分）。
- **逐条复核状态与 SDK**：`build_review_status_v177.py` 输出 23,524 行索引（全部 `ai_simulated_pass_pending_human / human_reviewed=false`）；`sdk.lookup_word` 新增 `content_review_status` 与 `content_human_reviewed`；`__init__` 导出三层分类与状态查询。
- **文档与工程收敛**：新增 v1.77 五份专项文档、升级说明、工程收敛说明与 `tests/test_v77.py`；修复 MODEL_CARD/DATA_CARD 中 v1.75 历史段落被 v1.76 数字覆盖的问题，并新增历史数字守卫 `scripts/history_guard_v177.py`。

## [1.76.0] — 2026-12-27

### 真实学段优先 · G4/G5 40 个实词 + 49 义项/68 短语/30 用法 · 教学有效目标口径 · 证据分级 · 800 条模拟审校 · 23,524 条全层台账

- **真实学段原创扩层**：新增 `src/cijie/senses_phrases_v176_a.py`（G4 20 词）、`senses_phrases_v176_b.py`（G5 20 词）与聚合模块 `senses_phrases_v176.py`，共新增 **49 条义项 + 68 条短语**；义项/短语合计由 4,419 条（1,873 + 2,546）增至 **4,535 条（1,921 + 2,614）**，全部配唯一原创中文译文（`duplicate_zh=0`），origin 为 `cijie_original_ai_assisted_v1.76`，新增例句与译文精确唯一、跨层不重复，全部 `synthetic=true / human_review=false`。
- **G4/G5 用法补强**：新增 `sources/v1.76/usage_new_a.txt` **30 条**原创用法；用法层由 3,115 条 / 2,852 词增至 **3,145 条 / 2,852 词**，分学段 G1 251 / G2 414 / G3 1,057 / G4 415 / G5 481 / G6 390 / G7 137；高频前 2,000 / 3,000 / 5,000 覆盖 **95.95% / 83.47% / 55.08%** 保持。
- **口径升级（v1.76 核心方法论）**：新增 `src/cijie/teaching_targets.py`，定义教学有效目标（排除功能词 prep/pron/det/conj/aux/modal/art、数词/感叹词、屈折词形/专名/缩写），不再把 he/was/two 等功能词列为缺义项/缺短语；`grade_depth_profile_v176` 新增 G1–G7 原始学段带画像、教学有效目标覆盖、多义/多短语加权与平均每实词义项/短语数；`junior_gap_queue_v176` 与 `preset_gap_queue_v176` 全面改用教学有效目标口径，初/高中学段带队列排除 medium/high 内容风险词。
- **学段深度读数**：`junior_core` 1,568 教学实词：教学用法 **100.0%** / 教学义项 **60.52%** / 教学短语 **64.22%**（全词口径义项 53.94% / 短语 62.06%）；教学有效目标缺口队列 **812 词 / 三层完整 756 词（48.21%；缺用法 0 / 缺义项 619 / 缺短语 561；排除非教学目标 232 词）**。G4 真实学段带（1,578 教学实词）教学用法 19.84% / 义项 8.11% / 短语 9.0%；G5（2,454 教学实词）13.41% / 4.93% / 8.19%；G6 8.47% / 3.03% / 4.22%；G7 1.76% / 0.5% / 1.12%——真实学段深度短板被显式暴露。
- **证据分级与表述护栏**：新增 `src/cijie/evidence.py`，`CURRENT_EVIDENCE_LEVEL=synthetic_ai_assisted`，`evidence_profile()` 输出 evidence_level、human_reviewed=false、real_student_data=false、calibrated=false、calibration_gate_eligible=false、allowed/forbidden claims 与 next_required_evidence；SDK `lookup_word` 输出新增字段；数据契约 manifest 写入 `evidence_profile` 并新增 `evidence_profile.json`；阶段包 manifest 与项目健康总报告同步透传。
- **模拟审校扩展**：AI 模拟审校样本由 500 条扩展至 **800 条**（核心 280 / 用法 245 / 义项 92 / 短语 92 / 短文 91），其中 **159 条（19.88%）** 进行第二位规则代理双评；全体均分 **4.9916**、pass≥4 100%、below4 0、双评精确一致率 **0.9969**、PABAK 1.0（synthetic=true / human_review=false，不是真人审校）；人工复核工作表同步扩至 800 行。
- **全层来源与审计**：`full_content_provenance_v176` **23,524 行**（核心 15,753 + 用法 3,145 + 义项短语 4,535 + 短文 91），未归因 0；`quality_audit_v176` 通过（全部缺译文 0 / 重复英文例句 0 / 重复译文 0 / 校验失败 0）；逐条 AI 模拟审校台账 **23,524 条**。
- **效度边界**：独立留出探针 junior_core 65.0%（52/80）、senior_core 98.06%、primary_core / cet4_core / cet6_core 100% 保持，`used_for_selection=false`；CAT 模拟 600×120（平均 18.185 题、RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）保持 `calibration_gate.eligible=false`；5 位 AI 模拟专家面板综合 4.0/5（`research_prototype_pre_pilot`）；仍无真实学生数据、真人教师双评、伦理批准/监护人同意、律师意见、软著/商标/时间戳/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。
- **产品与数据同步**：学段学习包 31,100 行同步更新（含义项 11,082 行、含短语 12,794 行、含用法 23,128 行）；数据契约 `senses_phrases=4,535`、`usage_notes=3,145`；`dist_data/cijie-1.76.0/` 重建。
- **工程、文档与构建**：更新 `scripts/*_v176.py`、`docs/*_v1.76.md` 与法务材料、README、NOTICE（三处字节一致）、CITATION.cff、.zenodo.json、pyproject.toml；新增 `tests/test_v76.py`；全量重建 `ALL STEPS PASSED`。

## [1.75.0] — 2026-12-27

### 高中核心深度再补 · 4,419 条义项/短语 · G6/G7 用法 3,115 条 · 双学段教师包与模拟走查 · 23,378 条全层台账

- **高中学段原创扩层**：新增 `src/cijie/senses_phrases_v175.py`、`senses_phrases_v175_a.py`、`senses_phrases_v175_b.py`，覆盖 40 个 G6/G7 高中核心实词（28 个 G6 + 12 个 G7），新增 **61 条义项 + 74 条短语**；义项/短语合计由 4,284 条（1,812 + 2,472）增至 **4,419 条（1,873 + 2,546）**，G6 861 / G7 197，全部配唯一原创中文译文（`duplicate_zh=0`）；origin 标注 `cijie_original_ai_assisted_v1.75`，新增例句与译文精确唯一、跨层不重复，全部 `synthetic=true / human_review=false`。
- **G6/G7 用法补强**：新增 `sources/v1.75/usage_new_a.txt` **30 条**原创用法（27 个 G6 + 3 个 G7）；用法层由 3,085 条 / 2,822 词增至 **3,115 条 / 2,852 词**，分学段 G1 251 / G2 414 / G3 1,057 / G4 402 / G5 465 / G6 389 / G7 137；词频前 2,000 / 3,000 / 5,000 覆盖 **95.95% / 83.47% / 55.08%**。
- **学段深度提升**：`grade_depth_profile_v175.json` 11 档画像刷新；`junior_core` 义项 **52.44%** / 短语 **60.28%** / 用法 100.0% / 话题 54.56%，缺口队列降至 **1,070 词**、三层完整 **730 词（40.56%；缺用法 0 / 缺义项 856 / 缺短语 715）**；`senior_basic` 用法 85.83% / 义项 38.90% / 短语 43.53%，`senior_selective` 用法 84.74% / 义项 37.94% / 短语 42.48%，`senior_core` 用法 78.23% / 义项 34.40% / 短语 38.60%；`junior_basic` 义项 55.50% / 短语 63.50%；不使用 holdout 选词。
- **双学段教师包与端到端走查**：`teacher_pack_review_v175.py` 生成 `out/v175/teacher_demo_junior/`（`junior_core` 40 词）与 `out/v175/teacher_demo_senior/`（v1.75 高中 40 词）两个演示包，各 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，**22/22** 自动检查通过，AI 模拟教师可用性综合 **4.583/5**（`real_classroom_trial=false`）；新增 `teacher_workflow_walkthrough_v175.py` 以 4 个 AI 模拟 persona 走查双学段教师包、40/40 词 SDK 检索与 2 条 CAT 流程（各 18 题），全部 `synthetic=true / human_review=false`。
- **全层来源与审计**：`full_content_provenance_v175.tsv/.json` **23,378 行**（核心 15,753 + 用法 3,115 + 义项短语 4,419 + 短文 91），未归因 0；`quality_audit_v175.json` 通过（核心 15,753 / 用法 3,115 / 义项短语 4,419 全部缺译文 0、重复英文例句 0、重复译文 0、校验失败 0）；逐条 AI 模拟审校台账 **23,378 条**全部 `pass_rubric`；500 条分层 AI 模拟双评均分 **4.984**、below4=0、精确一致率 0.988、PABAK 1.0（`synthetic=true / human_review=false`，不是真人）；复核优先队列 high 0 / medium 403 / low 733（导出 300）。
- **效度边界**：独立留出 `junior_core` 仍为 **65.0%（52/80）**、`senior_core` 98.06%、`primary_core` / `cet4_core` / `cet6_core` 100%，保持 `used_for_selection=false`；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）保持 `calibration_gate.eligible=false`；5 位 AI 模拟专家面板综合 4.0/5（`research_prototype_pre_pilot`）；仍无真实学生数据、真人教师双评、伦理批准/监护人同意、律师意见、软著/商标/时间戳/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。
- **产品与数据同步**：学段学习包 31,100 行同步更新（含义项 10,839 行、含短语 12,475 行、含用法 23,128 行）；数据契约 `senses_phrases=4,419`、`usage_notes=3,115`；`dist_data/cijie-1.75.0/` 重建。
- **工程、文档与构建**：更新 `scripts/*_v175.py`、`docs/*_v1.75.md` 与法务材料、README、NOTICE（三处字节一致）、CITATION.cff、.zenodo.json、pyproject.toml；新增 `tests/test_v75.py`；全量重建 `ALL STEPS PASSED`。

## [1.74.0] — 2026-12-27

### 高中学段深度补齐 · 4,284 条义项/短语 · 跨预设多学段缺口队列 · 23,213 条全层台账 · 教师包与模拟证据同步

- **高中学段原创扩层**：新增 `src/cijie/senses_phrases_v174.py`、`senses_phrases_v174_a.py`、`senses_phrases_v174_b.py`，围绕 `senior_core` 缺口队列的 40 个 G6 高中核心学术与多义实词（especially / particularly / development / frequently / nevertheless / collection / explanation / impression / successful / understanding / remarkable / intelligence / instruction / friendship / assistance / examination / employment / expedition / description / protection / possibility / observation / individual / mysterious / punishment / unexpected 等）新增 **51 条义项 + 80 条短语**；义项/短语合计由 4,153 条（1,761 + 2,392）增至 **4,284 条（1,812 + 2,472）**，全部配唯一原创中文译文（`duplicate_zh=0`）；origin 标注 `cijie_original_ai_assisted_v1.74`，新增例句与译文精确唯一、跨层不重复，全部 `synthetic=true / human_review=false`。
- **学段深度提升**：`grade_depth_profile_v174.json` 11 档画像刷新；`junior_core` 义项覆盖 **52.00%** / 短语 **59.44%** / 用法 100.0% / 话题 54.56%，缺口队列降至 1,084 词、三层完整 716 词（39.78%；缺用法 0 / 缺义项 864 / 缺短语 730）；`senior_basic` 义项 37.87% / 短语 42.13%，`senior_core` 义项 33.31% / 短语 37.17%、用法 77.37%；`senior_selective` 义项 36.81% / 短语 41.00%；不使用 holdout 选词。
- **跨预设多学段缺口队列**：新增 `scripts/preset_gap_queue_v174.py`，输出 `preset_gap_queues_v174.tsv/json`，覆盖全部 11 档预设（`junior_core` 1,084 缺口、`senior_basic` 2,210、`senior_core` 2,705、`cet6_core` 5,197），每档给出按“缺失层数→词频”排序的 40 词优先批次，并生成 `docs/GRADE_GAP_QUEUES_v1.74.md`。
- **全层来源与审计**：`full_content_provenance_v174.tsv/.json` **23,213 行**（核心 15,753 + 用法 3,085 + 义项短语 4,284 + 短文 91），未归因 0；`quality_audit_v174.json` 通过（核心 15,753 / 用法 3,085 / 义项短语 4,284 全部缺译文 0、重复英文例句 0、重复译文 0、校验失败 0）；逐条 AI 模拟审校台账 **23,213 条**全部 `pass_rubric`；500 条分层 AI 模拟双评均分 **4.984**、below4=0、精确一致率 0.9885、PABAK 1.0（`synthetic=true / human_review=false`，不是真人）。
- **产品与评估同步**：教师包 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，自动检查 11/11 通过、AI 模拟教师可用性 4.5/5；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）保持 `calibration_gate.eligible=false`；独立留出 `junior_core` 65.0%（52/80）短板未变；学段学习包 31,100 行同步更新（含义项 10,599 行、含短语 12,128 行、含用法 22,973 行）。
- **诚实边界**：仍无真实学生数据、真人教师双评、伦理批准/监护人同意、律师意见、软著/商标/时间戳/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。
- **工程、文档与构建**：更新 `scripts/*_v174.py`（23 个脚本，含新增跨预设缺口队列）、`docs/*_v1.74.md` 与法务材料、README、NOTICE、CITATION.cff、.zenodo.json、pyproject.toml；新增 `tests/test_v74.py`；数据契约与阶段包重建至 `dist_data/cijie-1.74.0/`。

## [1.73.0] — 2026-12-27

### junior_core 义项与短语再扩容 · 4,153 条义项/短语 · 可交互 CAT 原型 · 23,082 条全层台账 · 元数据修复

- **义项与短语再扩容**：新增 `src/cijie/senses_phrases_v173.py` 与 `senses_phrases_v173_a/b/c/d.py`，围绕 `junior_core` 缺口队列的 85 个高频实词新增 **99 条义项 + 170 条短语**；合计由 3,884 条（1,662 + 2,222）增至 **4,153 条（1,761 + 2,392）**，全部含唯一原创中文译文（`duplicate_zh=0`）；来源 origin 标注 `cijie_original_ai_assisted_v1.73`；新增例句与译文精确唯一、跨层不重复。
- **学段深度提升**：`grade_depth_profile_v173.json` 11 档画像刷新；`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **51.22%** / 短语 **58.28%** / 话题 54.56%（v1.72 为 100.0% / 46.50% / 51.83%）；`junior_gap_queue_v173.tsv/.json` 中缺口词由 1,207 降至 **1,102**，三层完整由 593 升至 **698 词（38.78%）**，缺用法 0 / 缺义项 878 / 缺短语 751；不使用 holdout 选词；`primary_basic`/`primary_core`/`junior_basic` 同步提升。
- **可交互 CAT 原型（CLI/API）**：新增 `src/cijie/cat_runtime_v173.py`、`cijie cat start/answer/status` 子命令，以及本地 API `POST /v1/cat/session`、`POST /v1/cat/answer`、`GET /v1/cat/session/<id>`；从核心原创词义生成确定性 4 选 1 题，EAP 估计与最大 Fisher 选题沿用 v1.69 引擎；题项参数由 CJI 映射为**模拟参数**（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，不作高利害决策。
- **全层来源与审计**：`full_content_provenance_v173.tsv/.json` **23,082 行**（核心 15,753 + 用法 3,085 + 义项短语 4,153 + 短文 91），未归因 0；`quality_audit_v173.json` 通过（译文 100%、缺译文 0、重复英文例句 0、重复译文 0、义项短语 4,153 校验失败 0）；逐条 AI 模拟审校台账 **23,082 条**全部 `pass_rubric`；500 条分层 AI 模拟双评均分 **4.9835**、below4=0、精确一致率 0.988；均 `synthetic=true / human_review=false`。
- **复核与评审**：复核优先队列沿用 high 0 / medium 403 / low 733（导出 300）；教师包演示 7 文件 + ZIP，自动检查 11/11 通过、AI 模拟教师可用性 4.5/5（非真人课堂试用）；5 位 AI 模拟专家评审综合 **4.0/5**（`research_prototype_pre_pilot`）。
- **效度边界**：独立留出 `junior_core` **65.0%（52/80）** 短板未变、`senior_core` 98.06%、`primary_core`/`cet4_core`/`cet6_core` 100%；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）沿用并保持 `calibration_gate.eligible=false`；仍无真实学生数据、真人教师双评、伦理批准/律师意见/软著/商标/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。
- **元数据修复**：修正 v1.72 模块与聚合注释“120 个实词”应为 121；重写 `pyproject.toml`、`CITATION.cff` 中停留在 v1.70 的旧摘要，同步 `.zenodo.json` 与 `NOTICE`（三处字节一致）至 **1.73.0**。
- **工程、文档与构建**：新增/更新 `UPGRADE_NOTES_v1.73.md`、`CONTENT_QUALITY_v1.73.md`、`PROVENANCE_v1.73.md`、`COMPLIANCE_AND_CONTENT_v1.73.md`、`CONTENT_REVIEW_TRAIL_v1.73.md`、`HUMAN_REVIEW_KIT_v1.73.md`、`PILOT_PROTOCOL_v1.73.md`、`CALIBRATION_POLICY_v1.73.md`、`PROJECT_HEALTH_v1.73.md`、`AI_EXPERT_PANEL_REVIEW_v1.73.md`、`GRADE_DEPTH_PROFILE_v1.73.md`、`TEACHER_PACK_REVIEW_v1.73.md`、`RELEASE_REPORT_v1.73.0.md` 与 v1.73 法务准备材料；`tests/test_v73.py`、`scripts/rebuild_v173.py`；数据契约与阶段包重建至 `dist_data/cijie-1.73.0/`。

## [1.72.0] — 2026-12-27

### junior_core 义项与短语双扩容 · 义项/短语 3,884 条 · 22,813 条全层台账 · 缺口队列再平衡

- **义项与短语扩容**：新增 `src/cijie/senses_phrases_v172.py` 与 `senses_phrases_v172_a/b/c.py`，围绕 `junior_core` 缺口队列的 121 个高频实词新增 **144 条义项 + 242 条短语**；合计由 3,498 条（1,518 + 1,980）增至 **3,884 条（1,662 + 2,222）**，全部含唯一原创中文译文（`duplicate_zh=0`）；来源 origin 标注 `cijie_original_ai_assisted_v1.72`。
- **学段深度提升**：`grade_depth_profile_v172.json` 11 档画像刷新；`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%（v1.71 为 100.0% / 39.78% / 42.61%）；`junior_gap_queue_v172.tsv/.json` 中缺口词由 1,354 降至 **1,207**，三层完整由 446 升至 **593 词（32.94%）**，缺用法 0 / 缺义项 963 / 缺短语 867；不使用 holdout 选词。
- **全层来源与审计**：`full_content_provenance_v172.tsv/.json` **22,813 行**（核心 15,753 + 用法 3,085 + 义项短语 3,884 + 短文 91），未归因 0；`quality_audit_v172.json` 通过（译文 100%、缺译文 0、重复英文例句 0、重复译文 0、义项短语 3,884 校验失败 0）；逐条 AI 模拟审校台账 **22,813 条**全部 `pass_rubric`；500 条分层 AI 模拟双评均分 **4.9835**、below4=0、精确一致率 0.988；均 `synthetic=true / human_review=false`。
- **复核与评审**：复核优先队列沿用 high 0 / medium 403 / low 733（导出 300）；5 位 AI 模拟专家评审综合 **4.0/5**；教师包演示 7 文件 + ZIP，自动检查 11/11 通过、AI 模拟教师可用性 4.5/5（非真人课堂试用）。
- **效度边界**：独立留出 `junior_core` **65.0%（52/80）** 短板未变、`senior_core` 98.06%、`primary_core`/`cet4_core`/`cet6_core` 100%；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）沿用并保持 `calibration_gate.eligible=false`；仍无真实学生数据、真人教师双评、伦理批准/律师意见/软著/商标/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。
- **工程、文档与构建**：版本号、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`（三处字节一致）统一 **1.72.0**；新增/更新 `UPGRADE_NOTES_v1.72.md`、`CONTENT_QUALITY_v1.72.md`、`PROVENANCE_v1.72.md`、`COMPLIANCE_AND_CONTENT_v1.72.md`、`CONTENT_REVIEW_TRAIL_v1.72.md`、`HUMAN_REVIEW_KIT_v1.72.md`、`PILOT_PROTOCOL_v1.72.md`、`CALIBRATION_POLICY_v1.72.md`、`PROJECT_HEALTH_v1.72.md`、`AI_EXPERT_PANEL_REVIEW_v1.72.md`、`GRADE_DEPTH_PROFILE_v1.72.md`、`TEACHER_PACK_REVIEW_v1.72.md`、`RELEASE_REPORT_v1.72.0.md` 与 v1.72 法务准备材料；`tests/test_v72.py`、`scripts/rebuild_v172.py`；数据契约与阶段包重建至 `dist_data/cijie-1.72.0/`。

## [1.71.0] — 2026-12-27

### junior_core 用法缺口清零 · G6/G7 用法 3,085 条 · 义项短语 3,498 条 · A4 打印教师讲义 · 22,427 条全层来源/审校台账

- **用法层扩容与缺口清零**：新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条原创用法（224 条补齐 `junior_core` 全部缺用法词 + 60 条 G6/G7）；`scripts/export_usage_v171.py` 保留 v1.70 批次并全量幂等去重，合计 **3,085 条 / 2,822 词**（G1 251 / G2 414 / G3 1,057 / G4 402 / G5 465 / G6 362 / G7 134）；top500/1000/2000/3000/5000 覆盖 **100.00% / 100.00% / 95.90% / 82.90% / 54.56%**；双份 TSV 字节一致。
- **义项/短语扩容与查找修复**：新增 `src/cijie/senses_phrases_v171.py`：66 条义项 + 143 条短语源条目（14 条重复跳过，净增 129 条）；合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部含唯一中文译文；修复 `PHRASE_BY_TEXT` 未转小写导致 `phrase_for_text()` 查不到含大写字母短语的 bug；来源 origin 标注 `cijie_original_ai_assisted_v1.71`。
- **教师产品包打印讲义**：`src/cijie/teacher_pack.py` 新增自包含、离线、A4 打印友好 `print_pack.html`（预教词表、最多 6 条用法卡片、首篇原创短文与译文、理解题参考答案、造句任务、版权与合成声明），`teacher-pack` 输出增至 **7 个文件** + manifest + 确定性 ZIP；`out/v171/teacher_demo/` 冒烟通过。
- **学段深度与缺口队列**：`grade_depth_profile_v171.json` 覆盖 11 档；`junior_core` 用法/义项/短语/话题覆盖 **100.0% / 39.78% / 42.61% / 54.56%**；`junior_gap_queue_v171.tsv/.json`：1,800 词中 1,354 词至少缺一层，三层完整 446 词（24.78%），缺用法 0 / 缺义项 1,084 / 缺短语 1,033；只用预设成员+词频，不使用 holdout 选词。
- **学段学习包与 SDK 对齐**：`scripts/export_stage_packs_v154.py` 改用 `_phrase_index()`，短语与 SDK 一样挂到显式 word 与全部实词中心词；11 档阶段包 31,100 行，`with_sense=8,308 / with_phrase=8,901 / with_usage=22,973`（`junior_core` 用法 1,800 / 义项 716 / 短语 767 与画像一致）。
- **全内容层来源台账**：`full_content_provenance_v171.tsv/.json` **22,427 行** = 核心 15,753 + 用法 3,085 + 义项短语 3,498 + 短文 91；全部 `cijie_original_authorship` / `CiJie-Original-Content-1.0` / `synthetic=true / human_review=false`，未归因 0。
- **审计、模拟审校与专家评审**：`quality_audit_v171.json` 通过（缺译文 0、重复例句 0、重复译文 0）；逐条 AI 模拟台账 **22,427 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.9855**、below4=0、精确一致率 0.99；复核队列 high 0 / medium 403 / low 733；5 位 AI 模拟专家评审综合 **4.0/5**（`research_prototype_pre_pilot`），均 `synthetic=true / human_review=false`。
- **效度与边界**：独立留出 `junior_core` **65.0%（52/80）** 短板未变、`senior_core` 98.06%（101/103）、`primary_core`/`cet4_core`/`cet6_core` 100%；CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）沿用并保持 `calibration_gate.eligible=false`；仍无真实学生数据、无真人教师双评、无伦理批准/预注册/律师意见/软著/商标/DOI；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。
- **工程、文档与构建**：版本号、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`（三处字节一致）统一 **1.71.0**；新增/更新 `UPGRADE_NOTES_v1.71.md`、`CONTENT_QUALITY_v1.71.md`、`PROVENANCE_v1.71.md`、`COMPLIANCE_AND_CONTENT_v1.71.md`、`CONTENT_REVIEW_TRAIL_v1.71.md`、`HUMAN_REVIEW_KIT_v1.71.md`、`PILOT_PROTOCOL_v1.71.md`、`CALIBRATION_POLICY_v1.71.md`、`PROJECT_HEALTH_v1.71.md`、`AI_EXPERT_PANEL_REVIEW_v1.71.md`、`GRADE_DEPTH_PROFILE_v1.71.md`、`RELEASE_REPORT_v1.71.0.md` 与 v1.71 法务准备材料；`tests/test_v71.py`；数据契约与阶段包重建至 `dist_data/cijie-1.71.0/`。

## [1.70.0] — 2026-12-27

### 教师产品包 · G4/G5 用法 2,805 条 · 11 档学段深度画像 · junior_core 缺口队列 · 21,944 条全层来源台账 · 复核队列降噪

- **G4/G5 用法扩容**：新增 `sources/v1.70/usage_new_01.txt`（G4 词头 80 条）与 `usage_new_02.txt`（G5 词头 80 条）；`scripts/export_usage_v170.py` 合并后 **2,805 条 / 2,561 词**（G1 215 / G2 289 / G3 1,033 / G4 393 / G5 447 / G6 321 / G7 107）；top2000/3000/5000 覆盖 **95.00% / 80.50% / 50.76%**（内容词 95.16% / 79.77% / 49.08%）；修复 sadly/endless/permanent/librarian/spiritual/gradual 相关 3 处 L1 提示表述，双份 TSV 字节一致。
- **教师产品包**：新增 `src/cijie/teacher_pack.py`、`teacher-pack` CLI 与 SDK `export_teacher_pack`；一次输出 `teacher_guide.md`、`preteach_list.tsv`、`usage_focus.md`、`review_checklist.md`、`passage_lesson.md`、`parent_report_template.md`、`manifest.json` 与确定性 ZIP；支持 `words` 或 `preset`（默认稳定词序均匀抽 40 词，最多 200 词）；修复 preset `source.type` 被覆盖的 bug；生成 `out/v170/teacher_demo` 与 `teacher_demo.zip`（12 词演示）；教学建议均标注 `synthetic=true / human_review=false`。
- **11 档学段深度画像**：新增 `scripts/grade_depth_profile_v170.py` → `grade_depth_profile_v170.json` 与 `docs/GRADE_DEPTH_PROFILE_v1.70.md`；修复短语覆盖误用字段（改用 `cijie.sdk._phrase_index()`）；`junior_core` 用法/义项/短语/话题覆盖 **87.56% / 38.11% / 34.94% / 54.56%**。
- **junior_core 缺口队列**：新增 `scripts/junior_gap_queue_v170.py` → `junior_gap_queue_v170.tsv/.json`；1,800 词中 1,411 词有缺口，三层完整 389 词（21.61%），缺用法 224 / 缺义项 1,114 / 缺短语 1,171；只用预设成员+zipf，不使用 holdout 选词。
- **全内容层来源台账**：新增 `scripts/build_full_provenance_v170.py` → `full_content_provenance_v170.tsv/.json` **21,944 行**（核心 15,753 + 用法 2,805 + 义项短语 3,295 + 短文 91），全部 `cijie_original_authorship` / `CiJie-Original-Content-1.0` / `synthetic=true / human_review=false`；兼容 `sharp + noun` 历史别名后未归因 0。
- **复核队列降噪与审计**：`remediation_queue_v170.py` 将译文长度比阈值由 0.85–3.2 调整为 0.60–3.8，消除 5 条健康译文 high 误报；flagged 1,136 / exported 300（high 0 / medium 403 / low 733）；`quality_audit_v170.json` 通过（核心 15,753 + 用法 2,805 + 义项短语 3,295 译文全覆盖、0 重复）；逐条 AI 模拟台账 21,944 条 `pass_rubric`；500 条模拟审校均分 **4.9865**、below4=0、精确一致率 0.991；均 `synthetic=true / human_review=false`。
- **留出、短文、阶段包**：`junior_core` 65.0%（52/80）短板未变、`senior_core` 98.06%（101/103）、`primary_core`/`cet4_core`/`cet6_core` 100%；91 篇短文审计通过（可识别率 99.58%，预教清单 263 行）；数据契约与阶段包重建至 `dist_data/cijie-1.70.0/`（31,100 行，with_usage **20,572**）；CAT（600×120，RMSE 0.3457）与学习增益（240 人，d=0.8104）沿用并保持 `calibration_gate.eligible=false`。
- **工程、文档与构建**：版本号、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一 **1.70.0**；新增 `docs/UPGRADE_NOTES_v1.70.md`、`CONTENT_QUALITY_v1.70.md`、`PROVENANCE_v1.70.md`、`COMPLIANCE_AND_CONTENT_v1.70.md`、`CONTENT_REVIEW_TRAIL_v1.70.md`、`HUMAN_REVIEW_KIT_v1.70.md`、`PILOT_PROTOCOL_v1.70.md`、`CALIBRATION_POLICY_v1.70.md`、`PROJECT_HEALTH_v1.70.md`、`AI_EXPERT_PANEL_REVIEW_v1.70.md`、`RELEASE_REPORT_v1.70.0.md` 及 v1.70 法务准备材料；`scripts/rebuild_v170.py`、`tests/test_v70.py`；更新 DATA_CARD/MODEL_CARD/ROADMAP/SDK_AND_API。
- **诚实边界**：仍无真实学生数据、无真人教师双评、无伦理批准/预注册/律师意见/软著/商标/DOI；AI 模拟审校/教研建议/专家评审与 CAT/增益模拟均不得冒充真人；11 档预设与画像不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## [1.69.0] — 2026-12-26

### 用法 2,645 条 · 话题 9,314 行 · CAT 自适应原型 · 学习增益模拟 · 预教清单/复核队列 · AI 模拟专家评审 · v1.69 法律治理材料

- **用法层扩容**：新增 `sources/v1.69/usage_new_01.txt`（64 条原创用法，G4–G7 各 16 条）与 `scripts/export_usage_v169.py`；合并 v1.64–v1.69 全部批次后 **2,645 条 / 2,401 词**（G1 215 / G2 289 / G3 1,033 / G4 322 / G5 362 / G6 318 / G7 106）；top2000/3000/5000 覆盖 **94.20% / 75.43% / 47.56%**；修正 `neighbourhood` 重复中文译文与繁体「兩万」。
- **核心内容定点修复 11 条**：新增 `src/cijie/content_overrides_v169.py` 并接入 `core_content.py`，修复 `batik` 英文 She→中文「他」的人称错误；改写 10 条 “The museum displays …” 模板化开头；模板化开头占比 6.10%→6.04%，该开头 31→21 次；重新导出 15,753 条核心与 3,295 条义项/短语，译文全覆盖。
- **话题索引扩容**：新增 `src/cijie/curriculum_topics_v169.py`（104 个精选高频/学科/生活词 + 极窄 `-ics/-metry` 规则，仅补空），接入 `scripts/build_topic_index_v140.py`；结果 **9,314 行 / 8,848 词（56.17%）**（v1.68 为 9,166 / 8,744 / 55.51%）。
- **短文预教清单**：新增 `scripts/export_passage_preteach_v169.py`，为 91 篇短文输出超学段词预教清单 **263 行**；G1–G7 篇均 7.23 / 5.92 / 2.38 / 2.62 / 1.15 / 0.92 / 0；明确仅为教师课前提示，不是官方分级。
- **复核优先队列**：新增 `scripts/remediation_queue_v169.py` → `content_remediation_queue_v169.tsv/.json`；标记 1,181 行，导出前 300 条（high 5 / medium 447 / low 729），覆盖模板化开头、译文比例极端与标点巡检。
- **CAT 自适应原型**：新增 `src/cijie/cat_v169.py`（EAP、先验数值积分、最大 Fisher 选题、SE 停时、按人数比例曝光上限 25%）与 `scripts/cat_eval_v169.py`；600 名模拟受测者 × 120 道模拟 2PL 题：CAT 平均 **18.185 题**、RMSE **0.3457**、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；固定 20 题 RMSE 0.4067、信度 0.8324；单题最大曝光 25%，使用 103 题；全部 synthetic，`calibration_gate.eligible=false`。
- **学习增益与真实试点分析接口**：新增 `src/cijie/efficacy_v169.py`（pre/post/delayed、增益差、Cohen's d、bootstrap CI、分学段、保持效应、真实数据 attestation 护栏）与 `scripts/efficacy_sim_v169.py`；240 名模拟学生（120/120）：增益差 **4.2978**（95% CI 2.9301–5.5047，d=0.8104），调整后差 4.4084，延时保持差 **2.7716**（CI 1.3619–4.0864，d=0.5219）；真实队列未 attest 被拒绝（`ok=false`）；`synthetic=true / human_data=false / real_evidence=false`。
- **审计与留痕**：`quality_audit_v169.json` 通过（core 15,753 + usage 2,645 + senses/phrases 3,295；0 失败、0 重复）；`content_quality_v169.json`；`passage_quality_v169.json` 通过（91 篇，可识别率 99.58%）；`content_review_ledger_v169.tsv` **21,784 条** `pass_rubric`；500 条扩展 AI 模拟审校均分 **4.9835**、below4=0、精确一致率 0.9885（`synthetic=true / human_review=false`）；`holdout_eval_v169.json`：primary_core 100%、junior_core 65.0%（52/80）短板未变、senior_core 98.06%。
- **AI 模拟专家评审与法务治理**：新增 `scripts/ai_expert_panel_v169.py`、`docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`（5 位 AI 模拟专家，综合 3.9/5，阶段 `research_prototype_pre_pilot`，`synthetic=true / human_review=false`）；新增 `docs/legal/AI_SIMULATED_COUNSEL_MEMO_v1.69.md`、`DPIA_AND_DATA_GOVERNANCE_v1.69.md`、`CHAIN_OF_TITLE_AND_EVIDENCE_v1.69.md`、`TRADEMARK_AND_CLAIMS_SCREENING_v1.69.md` 及 v1.69 登记/同意/律师简报/IP 包/AI 作者记录。
- **工程、文档与构建**：版本号、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一 **1.69.0**；`docs/UPGRADE_NOTES_v1.69.md`、`CONTENT_QUALITY_v1.69.md`、`PROVENANCE_v1.69.md`、`COMPLIANCE_AND_CONTENT_v1.69.md`、`HUMAN_REVIEW_KIT_v1.69.md`、`PILOT_PROTOCOL_v1.69.md`、`CALIBRATION_POLICY_v1.69.md`、`CONTENT_REVIEW_TRAIL_v1.69.md`、`PROJECT_HEALTH_v1.69.md`、`RELEASE_REPORT_v1.69.0.md`；`scripts/project_health_v169.py`、`doc_consistency_v169.py`、`rebuild_v169.py`、`build_ip_manifest_v169.py`；`tests/test_v69.py`；数据契约与学习包重建至 `dist_data/cijie-1.69.0/`（31,100 行，with_usage 19,656）。
- **诚实边界**：仍无真实学生数据、无真人双评、无伦理批准/预注册/律师意见/软著/商标/DOI；CAT、增益、审校、专家评审全部为 AI 模拟/合成数据（`synthetic=true / human_review=false`），`calibration_gate=false`；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## [1.68.0] — 2026-12-26

### 用法 2,581 条 · 短文 91 篇 · 500 条扩展 AI 模拟审校 · 1,000×120 效度压力测试 · 真人试点/伦理/校准护栏 · v1.68 合规材料

- **用法层扩容**：新增 `sources/v1.68/usage_new_01.txt`（54 条）与 `scripts/export_usage_v168.py`；合并去重后 **2,581 条 / 2,337 词**（G1 215 / G2 289 / G3 1,033 / G4 306 / G5 346 / G6 302 / G7 90）；top2000/3000/5000 覆盖 **93.55% / 73.87% / 46.28%**；净增 46 条、34 词。
- **分级短文扩至 91 篇**：新增 `src/cijie/passages_v168.py`（14 篇，G1–G7 各 2 篇，每学段 13 篇）；`passage_quality_v168.json` 通过，91 篇 7,843 词，可识别率 99.58%，0 warning / 0 problem。
- **义项/短语不硬凑**：0 新增，保持 3,295 条（1,452 义项 + 1,843 短语）。
- **500 条分层 AI 模拟规则审校**：`scripts/ai_human_sim_review_v168.py`；core 147 / usage 140 / sense 61 / phrase 61 / passage 91；均分 4.9825、pass≥4 100%、below4 0、精确一致率 98.8%；`synthetic=true / human_review=false`。
- **1,000×120 效度压力测试**：新增 `src/cijie/psychometrics_v168.py`（项目/测验信息、边际信度、item/person fit、2PL 诊断、校准准入）；`scripts/validity_stress_v168.py`；2PL 收敛、α=0.94、边际信度 0.9607、难度恢复 ρ=0.9929、区分度恢复 ρ=0.8957、DIF 注入 4/4、非注入误报 0、`calibration_gate=false`；全部 `synthetic_demo`。
- **真人试点与治理材料**：`docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`；空白工作表 500 行；`scripts/make_human_review_kit_v168.py`、`scripts/analyze_human_review_v168.py`。
- **审计与留痕**：`quality_audit_v168.json` 通过（核心 15,753 + 用法 2,581 + 义项短语 3,295；0 失败、0 重复）；`content_quality_v168.json`；`content_review_ledger_v168.tsv` **21,720 条** `pass_rubric`（`synthetic=true / human_review=false`）；`holdout_eval_v168.json` 短板仍为 `junior_core` 65.0%。
- **v1.68 法律与合规材料**：`docs/COMPLIANCE_AND_CONTENT_v1.68.md`、`PROVENANCE_v1.68.md`、`docs/legal/IP_COMPLIANCE_PACK_v1.68.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.68.md`、`REGISTRATION_MATERIALS_v1.68.md`、`LAWYER_REVIEW_BRIEF_v1.68.md`、`registration_stats_v168.json`、`ip_asset_manifest_v168`；全部未提交/未生效。
- **工程与构建**：版本号、pyproject、CITATION、.zenodo 统一 1.68.0；`dist_data/cijie-1.68.0/`（31,100 行，with_usage 19,302）；`scripts/rebuild_v168.py`、`tests/test_v68.py`；wheel/sdist/资产包见发布报告。
- **诚实边界**：无真实学生数据、无真人双评、无伦理批准/律师意见/登记；模拟数据不得冒充真人，也不得进入正式校准；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## [1.67.0] — 2026-12-26

### 高频用法 92% · 义项短语 3,295 · 短文 77 篇 · 话题精度补标 · 2PL/信度/DIF 效度管线 · 登记材料准备包

- **高频用法层 +200 条**：新增 `sources/v1.67/usage_new_01..04.txt`（补齐 top2000 缺口词），`scripts/export_usage_v167.py` 合并校验后 **2,535 条 / 2,303 词**；词频前 2,000 / 3,000 / 5,000 词覆盖 **92.00% / 72.77% / 45.62%**；修正 `pen` 1 条与既有例句重复。
- **义项/短语扩容**：新增 `src/cijie/senses_phrases_v167.py`（40 义项 + 40 短语源条目），合并去重后 **3,295 条（1,452 义项 + 1,843 短语）**，全部含唯一中文译文；新增 `scripts/export_senses_phrases_v167.py`。
- **分级短文扩至 77 篇**：新增 `src/cijie/passages_v167.py`（14 篇，G1–G7 每学段 +2，每学段 11 篇），全部含原创中文译文与 2 道带答案题；`passage_quality_v167.json` 通过，6,696 词、专名 144 token 单列后可识别率 **99.59%**，无 warning/problem。
- **话题索引第三轮高精度补标**：新增 `src/cijie/curriculum_topics_v167.py`，补标 331 词；索引 **9,166 行 / 8,744 词（55.51%）**，内容词覆盖 56.22%；`topic_precision_v167.json` 119 条 AI 模拟回归样本三项 100%（非全库精确率）。
- **语义双评增量样本 80 条**：`scripts/semantic_audit_v167.py` 生成 `data/cijie_semantic_gold_v167.tsv` 与 `semantic_audit_v167.json`；usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6；两位 AI 模拟评分员独立双评，保守共识均分 **4.994**，2 条 G7 篇幅适龄性 4 分如实保留；320 单元精确一致率 **99.38%**、PABAK **0.9875**。
- **效度管线补齐与 AI 模拟自检**：新增 `src/cijie/psychometrics_v167.py`（2PL MML-EM、Cronbach α、分半信度、MH-DIF）与 `scripts/validity_sim_v167.py`；300 名 AI 模拟学生 × 100 词 = 30,000 条作答；`data_origin=synthetic_demo / synthetic=true / human_data=false / real_evidence=false`；2PL 收敛（23 次迭代），α=0.9384，奇偶分半 Spearman-Brown 0.9412，模拟真值难度恢复 ρ=0.9771，DIF 注入 3 题检出 3/3、非注入误报 1 个（`marriage`）。仅验证管线，不是真实学生证据。
- **全量审计与留痕**：`quality_audit_v167.json` 通过（核心 15,753 + 用法 2,535 + 义项短语 3,295 译文全覆盖、0 重复例句）；`content_review_ledger_v167.tsv` **21,660 条** `pass_rubric`（`synthetic=true / human_review=false`）；`holdout_eval_v167.json` 保持不变（`junior_core` 65.0% 短板未粉饰）。
- **登记与存证材料准备包**：新增 `docs/legal/REGISTRATION_MATERIALS_v1.67.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md`、`IP_COMPLIANCE_PACK_v1.67.md`、`LAWYER_REVIEW_BRIEF_v1.67.md`、`scripts/registration_stats_v167.py`、`registration_stats_v167.json`、`ip_asset_manifest_v167`（最终摘要以 JSON 为准）；软著/作品登记/商标/时间戳/律师意见均未提交、未生效。
- **文档、版本与构建**：版本号、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一 1.67.0；新增 `UPGRADE_NOTES_v1.67.md`、`PROVENANCE_v1.67.md`、`CONTENT_REVIEW_TRAIL_v1.67.md`、`COMPLIANCE_AND_CONTENT_v1.67.md`、`HUMAN_REVIEW_KIT_v1.67.md`、`CONTENT_QUALITY_v1.67.md`、`PROJECT_HEALTH_v1.67.md`、`RELEASE_REPORT_v1.67.0.md`、`tests/test_v67.py`、`rebuild_v167.py`、`doc_consistency_v167.py`；数据契约与学习包重建至 `dist_data/cijie-1.67.0/`（31,100 行）；全量测试与构建结果见发布报告。
- **诚实边界**：仍无真人教师双评、真实学生数据、真实 IRT/DIF；软著/商标/时间戳/律师意见未提交；IPA 按用户决定暂不作阻塞项；不宣称绝对零法律风险。

## [1.66.0] — 2026-12-26

- **用法层 +200 条**：新增 `sources/v1.66/usage_new_01..04.txt`（top3000–5000 中高频），`scripts/export_usage_v166.py` 合并至 **2,335 条 / 2,103 词**；词频前 2,000 / 3,000 / 5,000 词覆盖 **82.0% / 66.1% / 41.62%**；修复 `sharp` 1 条搭配标签。
- **义项/短语扩容**：`src/cijie/senses_phrases_v166.py` 新增 41 义项 + 40 短语源条目，去重后净增 41 + 29，合计 **3,216 条（1,412 + 1,804）**，全部含唯一中文译文。
- **核心内容定点修复 8 条**：`content_overrides_v166.py` 修复 `ostler/cistern/excellently/lapidary/cobble/federally/mocha/pueblo`，重导出 15,753 条核心内容。
- **分级短文扩至 63 篇**：`src/cijie/passages_v166.py` 新增 14 篇（每学段 9 篇）；`passages_audit_v166.py` 专名单列并可识别率 99.57%，每篇输出超学段词中文预教清单。
- **AI 模拟双评金标准**：120 条分层样本，两位 AI 模拟评分员独立评分后保守共识，均分 4.992，4 条适龄性 4 分；精确一致率 99.17%，PABAK 0.9833（普通 kappa 病程率悖论已说明）；新增空白真人审校工作表与 `analyze_human_review_v166.py`。
- **审计与文档**：`quality_audit_v166.json` 通过（15,753 + 2,335 + 3,216 译文全覆盖）；`content_review_ledger_v166.tsv` **21,367 条** `pass_rubric`（`synthetic=true / human_review=false`）；新增 `UPGRADE_NOTES_v1.66.md`、`COMPLIANCE_AND_CONTENT_v1.66.md`、`CONTENT_REVIEW_TRAIL_v1.66.md`、`HUMAN_REVIEW_KIT_v1.66.md`、`PROVENANCE_v1.66.md`、`docs/legal/*_v1.66.md`、`reports/v1.18/RELEASE_REPORT_v1.66.0.md`、`tests/test_v66.py` 与 `rebuild_v166.py`。
- **版本与元数据**：包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一 1.66.0；数据契约与学习包重建至 `dist_data/cijie-1.66.0/`。
- **诚实边界**：仍无真人教师双评与真实学生数据；`junior_core` 65.0% 短板未变；话题索引 8,830 行 / 8,413 词（53.41%）与 98 条 AI 模拟话题金标准不变；软著/商标/时间戳/律师意见未提交；IPA 暂不作阻塞项；不宣称绝对零法律风险。

## [1.65.0] — 2026-12-26

### 可复现性、高学段深度、独立验证与法律权属材料包

- **可复现性修复**：v1.64 用法/义项源批次复制进 `sources/v1.64/`（41 个文件，含 `usage_base_1311.tsv`）；新增 `sources/v1.65/usage_new_01..04.txt`（260 条 G6/G7 学术与高阶用法）；新增 `scripts/export_usage_v165.py`（基线 + 两批合并校验，2,135 条 / 1,903 词）、`scripts/export_senses_phrases_v165.py`（3,146 条，义项 1,371 + 短语 1,775，译文全部唯一）、`scripts/rebuild_v165.py` 一键重建。
- **高学段学习深度**：新增 `src/cijie/senses_phrases_v165.py`（41 条学术多义义项 + 60 条学术搭配/逻辑短语，自带原创英文例句与中文译文，`synthetic=true / human_review=false`）；`senses_phrases.py` 合并并保留译文；用法层 G6 283 / G7 86，义项短语 G6 573 / G7 100。修复 `phrase.0203` 译文“新车”→“新自行车”。
- **话题索引精度**：新增 `src/cijie/curriculum_topics_v165.py`，修复 `badminton/cellist/costal/bonnet/basket/chair/authority/accountant/anxiety/arthritis/assonance/atlas/archive/museum/patient` 等误标，补充 `academic_inquiry` 与 nature 复合标签；`data/cijie_word_topics.tsv` 重建为 **8,829 行 / 8,412 词（53.40%）**；新增 `data/cijie_topic_gold_v165.tsv`（98 条，72 主话题 / 12 负例 / 14 纠错，AI 模拟教师）与 `reports/v1.18/topic_precision_v165.json`（样本内三项 100%，非全库精确率）。
- **分级短文**：新增 `src/cijie/passages_v165.py`（14 篇，G1–G7 每学段 +2 篇），总数 **49 篇（每学段 7 篇）**，全部含原创中文译文与 2 道以上理解题；新增 `scripts/passages_audit_v165.py` → `reports/v1.18/passage_quality_v165.json`（`passed=true`，词表可识别率 97.04%）。
- **独立留出探针**：新增 `src/cijie/holdout_probes_v165.py`（primary 60 / junior 80 / academic 103，与原探针 0 重叠、`used_for_selection=false`）与 `scripts/holdout_eval_v165.py` → `holdout_eval_v165.json`：primary_core 100%、junior_basic 58.75%、**junior_core 65.0%（52/80）**、senior_basic 61.17%、senior_selective 72.82%、**senior_core 98.06%（101/103）**、cet4_core/cet6_core 100%；短板如实披露，未为数字调整预设。
- **语义质量金标准**：`out/v165/semantic_sample.json` 分层抽样 42 条（core 12 / usage 12 / sense-phrase 12 / passage 6），`data/cijie_semantic_gold_v165.tsv` 由 AI 模拟教师按 accuracy/naturalness/age_fit/translation 四项 1–5 分评分（`reviewer_type=ai_simulated_teacher`、`synthetic=true`、`human_review=false`）；均分 **4.982**，通过率 100%，3 条非满分（`sg165-002 ostler`、`sg165-007 cistern` 适龄性；`sg165-010 excellently` 搭配自然度 4 分）已记录。
- **全量审计与留痕**：新增 `scripts/quality_audit_v165.py`、`content_quality_audit_v165.py`、`review_trail_v165.py`、`project_health_v165.py`、`doc_consistency_v165.py`；`quality_audit_v165.json` `passed=true`（核心 15,753 + 用法 2,135 + 义项短语 3,146）；`content_review_ledger_v165.tsv` 逐条 **21,083 条**全部 `pass_rubric`（synthetic，不是真人）；`content_quality_v165.json`、`project_health_v165.json`、`docs/CONTENT_QUALITY_v1.65.md`、`docs/PROJECT_HEALTH_v1.65.md` 已生成。
- **版权与合规材料包**：新增 `scripts/build_ip_manifest_v165.py` → `reports/v1.18/ip_asset_manifest_v165.tsv`（核心资产 SHA-256 清单）；新增 `docs/legal/IP_COMPLIANCE_PACK_v1.65.md`、`LAWYER_REVIEW_BRIEF_v1.65.md`、`SOFTWARE_COPYRIGHT_DRAFT_v1.65.md`、`TRADEMARK_AND_BRAND_NOTES_v1.65.md`、`PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md`、`PARENT_GUARDIAN_CONSENT_v1.65.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.65.md`；均明确标注未提交、未生效，不构成法律意见。
- **版本与文档**：包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 统一 1.65.0；README、Data Card、Model Card、SDK/API、LEXICON、GRADE_ALIGNMENT、PROVENANCE、ROADMAP 同步当前口径；新增 `docs/UPGRADE_NOTES_v1.65.md`、`docs/CONTENT_REVIEW_TRAIL_v1.65.md`、`docs/COMPLIANCE_AND_CONTENT_v1.65.md`、`reports/v1.18/RELEASE_REPORT_v1.65.0.md` 与 `tests/test_v65.py`；数据契约与 11 档学习包重建至 `dist_data/cijie-1.65.0/`。
- **诚实边界**：全部 AI 辅助内容与 AI 模拟审校标注 `synthetic=true / human_review=false`；没有真实学生数据；软著、商标、时间戳/公证、律师意见与 DOI 尚未完成；话题/语义金标准不是真人双人标注；11 档预设是原创可配置累计档，不是官方课标词表；IPA 按用户决定暂不把完全自有版权作为阻塞项；不宣称绝对零法律风险。

## [1.64.0] — 2026-12-26

### 内容深度、全量译文与逐条审校留痕

- **用法层扩容**：新增 564 条原创用法易错提示，用法层由 1,311 条 / 1,079 词扩至 **1,875 条 / 1,643 词**；词频前 2,000 词用法覆盖率 51.8% → **80.0%**；`scripts/export_usage_v164.py` 全量校验并同步 `data/cijie_usage_notes.tsv` 与 `src/cijie/data/cijie_usage_notes.tsv`；`usage_notes.py` 补入不规则动词形式与 v1.64 来源说明。
- **义项/短语译文全覆盖**：`data/cijie_senses_phrases.tsv` 3,046 条（1,331 义项 + 1,715 短语）全部含 `example_zh`，唯一译文 3,046、0 空、0 重复。
- **话题索引扩容**：新增 `src/cijie/curriculum_topics_v164.py`，在 `scripts/build_topic_index_v140.py` 接入自有释义高精度线索补标；`data/cijie_word_topics.tsv` 重建为 **8,767 行 / 8,347 词（52.99%）**，原 6,595 行 / 6,333 词（40.20%）。
- **分级短文扩充**：新增 `src/cijie/passages_v164.py`（17 篇新原创短文 + 35 篇中文译文 + 理解题）；`passages.py` 接入后共 **35 篇，G1–G7 每学段 5 篇，全部含中文译文**。
- **核心去重与定点修订**：`content_overrides_v164.py` 调整 `center` 例句避免跨层重复；核心英文例句与中文译文重复均为 0。
- **全量审计与留痕**：新增 `scripts/quality_audit_v164.py`（`passed=true`，核心 15,753 + 用法 1,875 + 义项短语 3,046 全量译文检查）、`scripts/content_quality_audit_v164.py`、`scripts/review_trail_v164.py`；生成 `quality_audit_v164.json`、`ai_simulated_review_v164.json`、`content_quality_v164.json`、`content_review_ledger_v164.tsv`（20,709 条，全部 `pass_rubric`，`synthetic=true / human_review=false`）。
- **工程与文档**：新增 `scripts/project_health_v164.py`、`scripts/doc_consistency_v164.py`、`tests/test_v64.py`；新增 `docs/CONTENT_QUALITY_v1.64.md`、`docs/PROJECT_HEALTH_v1.64.md`、`docs/CONTENT_REVIEW_TRAIL_v1.64.md`、`docs/HUMAN_PILOT_PROTOCOL_v1.64.md`、`docs/COMPLIANCE_AND_CONTENT_v1.64.md`、`docs/UPGRADE_NOTES_v1.64.md` 与 `reports/v1.18/RELEASE_REPORT_v1.64.0.md`；README、Data Card、Model Card、SDK/API、LEXICON、GRADE_ALIGNMENT、PROVENANCE、ROADMAP、NOTICE、CITATION.cff、.zenodo.json 同步至 1.64.0。
- **诚实边界**：全部内容 `synthetic=true / human_review=false`；没有真实学生数据；真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；11 档为原创可配置预设，不是官方课标词表；不宣称绝对零法律风险。

## [1.63.0] — 2026-12-26

### 原创例句中文译文全量补齐 + 例句质量定点优化 + 多端导出同步

- **核心译文**：新增 `src/cijie/data/cijie_example_zh.tsv`（15,753 行，表头 `word\texample_zh`），全部为本项目 AI 原创撰写、未接外部机翻接口；`core_content.py` 新增 `_load_example_zh()` 合并译文到 `CORE_BY_WORD`；`scripts/export_core_content.py` 输出第 4 列 `example_zh`，`data/cijie_core_content.tsv` 重建为 15,753 行、0 空译文。
- **用法译文**：`data/cijie_usage_notes.tsv` 与包内副本新增第 9 列 `example_zh`（1,311 行、0 空）；`usage_notes.py` 的 `USAGE_COLUMNS`、`USAGE_PROVENANCE.origin`（`cijie_original_synthetic_v1.52-v1.63`）与 `example_zh_no_cjk` 校验同步；`scripts/export_usage_v162.py` 为 `hard/mother/serious` 三条历史修正补译文并重跑通过。
- **质量定点优化**：新增 `src/cijie/content_overrides_v163.py`（5 条：buff 释义、dislike/maroon/cubit/clatter 例句与译文），在 v1.58 覆盖之后、译文合并之前应用。全库英文例句精确重复 0；33 条长句同译均为同义/拼写变体条目共用句意（如 favorite/colour 拼写变体、shout/yell 同义词），已在审计报告如实披露。
- **SDK 与导出**：`sdk.py` 的 `lookup_word`/`batch_grade` 返回 `example_zh`（含 `usage_notes[].example_zh` 与 `missing_content`）；`exporters.py` 的 XLSX 新增“例句译文”列、Anki 背面与 Quizlet 释义附译文、打印 HTML 例句下方显示译文、小程序 `words.jsonl` 增 `example_zh`。
- **数据契约与学习包**：`scripts/export_data_contract_v140.py` 的 `FIELD_DOC`、`content.example_zh`、`schema.json` 增字段；`scripts/export_stage_packs_v154.py` 的 `FLAT_FIELDS`、JSONL 与扁平 TSV 增 `example_zh`；重建 `dist_data/cijie-1.63.0/`（15,753 核心、1,311 用法、31,100 学习包行）。
- **审计与报告**：新增 `scripts/quality_audit_v163.py` → `reports/v1.18/quality_audit_v163.json`（`passed=true`，核心 + 用法全量 17,064 条规则审计 0 失败）、`reports/v1.18/ai_simulated_review_v163.json`（synthetic=true / human_review=false，非真人）；新增 `scripts/content_quality_audit_v163.py`、`scripts/project_health_v163.py` 与 `scripts/doc_consistency_v163.py`；刷新 `content_quality_v163.json`、`project_health_v163.json`、`docs/CONTENT_QUALITY_v1.63.md`、`docs/PROJECT_HEALTH_v1.63.md`。
- **文档与元数据**：`pyproject.toml`、`src/cijie/__init__.py`、`CITATION.cff`、`.zenodo.json`、`NOTICE`、README 当前版本块、Data Card、Model Card、SDK 文档、LEXICON、GRADE_ALIGNMENT、PROVENANCE、ROADMAP 同步至 1.63.0；新增 `docs/UPGRADE_NOTES_v1.63.md` 与 `reports/v1.18/RELEASE_REPORT_v1.63.0.md`。
- **测试**：新增 `tests/test_v63.py`（覆盖译文覆盖与完整性、SDK/导出新字段、数据契约与学习包字段、v1.63 报告、版本与文档一致性）；全量测试见发布报告。
- **诚实边界**：全部内容 `synthetic=true / human_review=false`；没有真实学生数据；真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；11 档为原创可配置预设，不是官方课标词表；不宣称绝对零法律风险。

## [1.62.0] — 2026-12-25

### 学段预设锚点优先 + 用法易错层全量规范化 + 对外口径收口

- **学段预设重构**：`src/cijie/grade_alignment.py` 新增 `_JUNIOR_MODERN_V162`（11 词）、`_SENIOR_MODERN_V162`（13 词）、9 档 `STAGE_ANCHORS_V162` 锚点池与 CJI 上限；新增 `curriculum_priority_v162`（`zipf + 0.10 base / 0.02 derived / −0.50 inflected/proper/abbreviation + 0.03 academic`），彻底移除旧版 22 话题统一 +0.65、base +0.20、种子 +10。默认 `select_school_preset(..., policy="v1.62")`：锁 G1/G2 → 纳入受 CJI 上限约束锚点 → 剩余席位按优先级补齐；旧逻辑改名 `_select_school_preset_v159` 并通过 `policy="v1.59"` 保留。11 档全部 `selected == target`、核心 100%、中位数严格递增；探针 小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%（初中唯一缺口 `fear` 因 `content_flag=medium` 按设计排除）。
- **用法易错层修复**：`usage_notes_v153.py` 修正 `hard/hardly ever` 词性搭配与例句、`spend time doing` 例句；`usage_notes_v154.py` 修正 `Mother's Day` 大小写；`usage_notes_v161_d.py` 修正 `serious + noun` 例句。1,311 条全量重建（`scripts/export_usage_v162.py`）：词性统一为受控简写（art/aux/det/conj/prep/pron/adv/adj/interj/num 等）；`grade_band = max(词头学段, 搭配实词最高学段)`；新学段分布 G1 194 / G2 216 / G3 514 / G4 128 / G5 175 / G6 56 / G7 28。
- **严格校验与审计**：`usage_notes.py` 新增 `contains_head_word`（屈折、双写辅音、不规则动词表，不含 -ly 派生）、受控词性映射、节日所有格检查、学段带下限检查；`validate_usage_notes()` 0 问题。`scripts/quality_audit_v162.py` 全量 1,311 条 / 1,079 词 → `reports/v1.18/quality_audit_v162.json` `passed=true`；`ai_simulated_review_v162.json` 全量 1,311 条规则审校通过（`synthetic=true / human_review=false`，非真人）。
- **证据与文档**：刷新 `curriculum_alignment_v162.json`、`content_quality_v162.json`、`validity_evidence_v162.json`、`external_validation_v162.json`、`curriculum_matrix_v162.json`、`project_health_v162.json` 与 `docs/*_v1.62.md`；重写 `docs/LEXICON.md`、`docs/GRADE_ALIGNMENT.md`、`docs/DATA_CARD.md`、`docs/MODEL_CARD.md`、`docs/SDK_AND_API.md`、`README.md`、`CITATION.cff`、`.zenodo.json`、`NOTICE`；新增 `docs/UPGRADE_NOTES_v1.62.md` 与 `scripts/doc_consistency_v162.py`。
- **数据契约**：重建 `dist_data/cijie-1.62.0/`（8 JSONL + schema + manifest + NOTICE + stage_packs），11 档学习包 31,100 行，含用法 10,123 行。
- **测试**：新增 `tests/test_v62.py`，全量测试见 `reports/v1.18/RELEASE_REPORT_v1.62.0.md`。
- **诚实边界**：全部内容 `synthetic=true / human_review=false`；例句中文译文仍为 0 条；没有真实学生数据；真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；11 档为原创可配置预设，不是官方课标词表；不宣称绝对零法律风险。

## [1.61.0] — 2026-12-25

### 用法易错层深度补齐：1,311 条 / 1,079 词，高频覆盖 SLA 全部达标

- **用法易错层扩容**：面向词频前 1,000 名中全部 553 个尚无用法提示的缺口词，新增 `usage_notes_v161_a.py` … `usage_notes_v161_e.py` 五个模块（112/110/110/110/111 条）与聚合模块 `usage_notes_v161.py`；用法层由 758 条 / 526 词扩至 **1,311 条 / 1,079 词**。每条含词性、搭配、中文搭配释义、中文 L1 负迁移提示、语域与独立原创英文例句。
- **高频 SLA**：top500 **500/500 = 100%**、top1000 **998/1000 = 99.8%**、top2000 **1,036/2000 = 51.8%**、top3000 **1,050/3000 = 35.0%**，全部达到或超过路线图目标 90%/70%/50%/35%；学段分布 G1 201 / G2 212 / G3 503 / G4 129 / G5 178 / G6 57 / G7 31；语域 academic 93 / formal 183 / informal 17 / neutral 1,018。
- **质量与台账**：`validate_usage_notes` 0 问题；1,311 条例句精确重复 0、最长 13 词；同步修正 `sum`/`tree`/`early`/`off` 等历史重复例句；`origin=cijie_original_synthetic_v1.52-v1.61`、`synthetic=true / human_review=false`。
- **AI 模拟审校**：确定性 SHA-256 抽样 240/553 条规则审校，0 失败（`reports/v1.18/ai_simulated_review_v161.json`），明确标注不是真人审校。
- **数据与测试**：`scripts/export_usage_v161.py` 幂等同步 `data/cijie_usage_notes.tsv` 与包内副本；重建 `dist_data/cijie-1.61.0/` 数据契约与 11 档学习包（31,100 行，含用法 4,935→**10,172**）；新增 `scripts/quality_audit_v161.py`（`passed=true`）、`tests/test_v61.py`（7 项），全量 **446 项测试通过（skipped=2）**。
- **文档**：README 当前版本块、`docs/UPGRADE_NOTES_v1.61.md`、`reports/v1.18/RELEASE_REPORT_v1.61.0.md`、`docs/DATA_CARD.md`、`docs/MODEL_CARD.md`、`docs/PROVENANCE.md`、`docs/ROADMAP.md` 同步至 1.61.0。
- **诚实边界**：全部内容 `synthetic=true / human_review=false`；例句中文译文仍为 0 条；没有真实学生数据；真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；11 档为原创可配置预设，不是官方课标词表；不宣称绝对零法律风险。

## [1.60.0] — 2026-12-25

### G7 原创核心内容全量补齐：核心释义/例句 15,753 条，G1–G7 覆盖 100%

- **G7 最后缺口补齐**：新增 `src/cijie/core_content_v160_g7a.py` … `core_content_v160_g7j.py` 十个模块（按原缺词表顺序 185×9 + 181 = 1,846 条）与聚合模块 `core_content_v160.py`；`core_content.py` 在 v1.51 条目之后、v1.58 覆盖之前追加，全部为独立原创中文释义与英文例句，未接外部词典、机器翻译或版权词表。
- **全库内容**：核心释义/例句由 13,907 增至 **15,753/15,753**，G1–G7 每个学段覆盖率 **100%**（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487）；全库例句精确重复 **0**、每条均含词头、长度 4–15 词；新条目例句均 5–12 词、释义纯中文无拉丁字母。
- **来源台账**：`scripts/export_provenance_v152.py` 的 `AGGREGATE_MODULES` 加入 `core_content_v160`；`data/cijie_core_content.tsv` 与 `data/cijie_core_provenance.tsv` 重导 15,753 条；新 1,846 条为 `batch_version=1.60`、`origin=cijie_original_authorship`、`ai_assisted=true`、`human_review=false`、`license=CiJie-Original-Content-1.0`。
- **审计与 AI 模拟审校**：新增 `scripts/quality_audit_v160.py`，输出 `reports/v1.18/quality_audit_v160.json`（`passed=true`）与 `reports/v1.18/ai_simulated_review_v160.json`（确定性抽样 384 条，规则审校 0 失败；**AI 模拟，不是真人**）；刷新内容质量、学段对齐、外部方向性、效度证据与项目健康报告；对齐报告修正为只对配置了 `exclude_flags` 的 4 个小学/初中预设强制排除 `high/medium`，高中/CET 7 档按 v1.59 设计保留并逐档披露。
- **数据契约与测试**：重建 `dist_data/cijie-1.60.0/` 数据契约与 11 档学习包（31,100 行、核心覆盖 100%）；新增 `tests/test_v60.py`（7 项），全量 **439 项测试通过（skipped=2）**。
- **文档**：README 当前版本块、`docs/UPGRADE_NOTES_v1.60.md`、`reports/v1.18/RELEASE_REPORT_v1.60.0.md`、`docs/DATA_CARD.md`、`docs/MODEL_CARD.md`、`docs/PROVENANCE.md`、`docs/ROADMAP.md` 同步至 1.60.0。
- **诚实边界**：全部内容 `synthetic=true / human_review=false`；13,907 条旧例句与新增例句的中文译文仍为 0 条（未接外部机翻）；没有真实学生数据；真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。

## [1.59.0] — 2026-12-25

### 正确性总收口：标准 IPA、复习闭环、学段梯度、词元/短语 SDK 与原子导出

- **标准 IPA 重建**：新增 `src/cijie/ipa.py`；CMUdict 首读音批量转换标准美式 IPA，重读 `ʌ`、`ɜr/ər`、唯一主重音；修复 `phonology.normalize_espeak_ipa` 压扁 `ʌ`、重复 `r` 的问题；重建 15,753 词主词库并同步包内副本（LF）。IPA 缺失/坏字符/多主重音/多音节无主重音/重读开头 `ə` 全为 0；来源 14,609/1,055/52/37；音标按用户要求暂不追求完全自有版权。
- **复习闭环**：任一阶段答错统一次日复习；`validate_state` 校验日期顺序；`apply_responses` 支持 `attempt_id`，同日多次作答顺序应用、重复导入幂等。
- **学段预设**：小学/初中继续排除 `medium/high`；高中与 CET 7 档取消整类排除；新增 `PRESET_SEED_CJI_CEILING_V159`、`PRESET_BAND_QUOTAS_V159`、`PRESET_SEED_SHARE_CAP_V159=0.60`、`curriculum_priority_v159`；现代种子不再全局硬优先；11 档数量 100% 达标、平均 CJI 严格递增；仍是原创可配置预设，不是官方课标词表。
- **词形/SDK/短语**：13 个屈折形归并到基础词元；`pos_secondary` 回落填充 307 词；SDK 增 `lemma/entry_type/word_family_id/family_method/pos_secondary` 与屈折查询归一；短语索引挂载全部实词中心词；缺失核心内容显式 `content_status=missing`（1,846 个 G7 词）。
- **导出可靠性**：小程序计划每日新词上限 20、7 天 140 词、schema 1.1；CSV UTF-8 BOM + LF；导出统一原子写；学习包 staging+备份替换、失败回滚；XLSX 增 `content_status` 列；短语获得确定性 ID。
- **验证与边界**：新增 `tests/test_v59.py`（12 项），全量 432 项通过（skipped=2）；`quality_audit_v159.json` `passed=true`；数据契约与 11 档学习包重建至 `dist_data/cijie-1.59.0/`；例句中文译文 0 条（不接外部机翻）；全部内容 `synthetic=true / human_review=false`；无真实学生数据；未做真人双评、律师意见、软著、商标与 DOI。

## [1.58.0] — 2026-12-25

### 正确性修复、现代主题学段覆盖与同形词原创内容

- **复习闭环修复（`review.py` / `cli.py`）**：作答先按 `(date, 原始顺序)` 稳定排序，乱序 CSV 不再回滚阶段；重复 `(date, word)` 幂等跳过并计入 `skipped_duplicates`，内容冲突报错；拒绝早于创建日期或早于该词上次复习日期的记录；`attempts` 封顶时 `correct` 同步封顶，`accuracy` 保持 0–1；`validate_state` 校验 cards/history 结构、stage 0–6、计数非负、`correct <= attempts`、accuracy 与 `correct/attempts` 偏差 ≤ 0.02、严格 `YYYY-MM-DD` 日期；每日计划先取全部薄弱词再应用 `weak_limit`；初高中及以上预设的新词优先 G3+，用尽后再回退 G1/G2；状态与计划文件强制 LF、结尾换行、原子替换。
- **导出确定性（`exporters.py`）**：JSON/HTML/manifest/计划/mp manifest 统一 LF + 原子替换；XLSX 固定 1980 时间戳与排序条目，重复导出字节一致；小程序 7 天计划 `divmod` 均分余数（15 词为 `3/2/2/2/2/2/2`）；导出前清理旧生成产物、保留用户自定义文件；`preset` 大小写归一。
- **学段预设现代主题覆盖（`grade_alignment.py`）**：新增 `CURRICULUM_MODERN_SEED_TERMS`（110 词）、`MODERN_TOPIC_THEMES`、`PRESET_BAND_QUOTAS_V158` 与 `curriculum_priority_v158`；初高中及以上 9 档改为“固定学段配额 + 原创现代种子/主题优先 + 核心内容覆盖过滤”；`technology / data / software / climate / pollution / volunteer / stress / sustainable / innovation / globalization / assessment / algorithm / digital` 全部命中 `junior_basic`、`junior_core`、高中各档、CET4、CET6；`senior_core` 不再被 `goodly / wistful / approbation / hovel` 等旧词频尾部词挤占；11 档总量与既有学段配额口径保持、核心覆盖 1.0；CGF-1.4 / GAI-1.2 与 CJI/GAI 分数不变。
- **同形词元数据与原创内容（`content_overrides_v158.py`）**：修正 `found / may / march / august / polish / china / saw / lay / rose / shot / spoke / thought / bit / felt / drunk / had / was` 共 17 个词条的 `entry_type / lemma / word_family_id / family_method / pos / pos_secondary / family_size` 与核心释义/原创例句（如 found 增“建立；创办”、may 增“五月”、china 增“瓷器”、lay 修“放置；下蛋”、had/was 归入 have/be 屈折）；`entry_structure.classify_word` 与 `grade_alignment.enrich_rows` 接入覆盖表保证未来重建一致；来源台账 17 行标记 `source_module=content_overrides_v158`、`batch_version=1.58`、`human_review=false`；词条总量 15,753、核心内容 13,907 条不变。
- **验证、数据契约与文档**：`tests/test_v58.py` 扩展至 24 项（新增乱序/幂等/冲突/日期校验、状态校验与计数封顶、薄弱词上限、导出清理/LF、7 天均分、XLSX 字节确定性、同形词与现代词预设覆盖、来源台账）；新增 `scripts/quality_audit_v158.py` → `reports/v1.18/upgrade_audit_v158.json`（17/17 同形词通过、现代词覆盖 `modern_all_covered=true`、核心/全库精确重复例句 0）；新增 `docs/UPGRADE_NOTES_v1.58.md`、`reports/v1.18/RELEASE_REPORT_v1.58.0.md`、`scripts/doc_consistency_v158.py`；重建 `dist_data/cijie-1.58.0/`（7 个 JSONL + schema + manifest + NOTICE + 11 档 31,100 行学习包；shape totals：with_sense 7,531 / with_phrase 5,320 / with_usage 4,915）；包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 统一为 `1.58.0`；更新 README、MODEL_CARD、SDK_AND_API、ROADMAP、CI 与既有测试版本/路径断言。
- **版权与诚实边界**：本轮未新增词条、义项、短语、用法或 IPA 来源，未引入任何新的第三方词频、语料、词典、词表或模板；17 条覆盖释义/例句均为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；11 档预设仍是原创可配置预设，**不是官方课标、教材或考试范围**；当前仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权；G7 核心覆盖仍为 66.36%（3,641/5,487）。

## [1.57.0] — 2026-12-25

### 多端学习导出与复习闭环：Anki / Quizlet / XLSX / 打印 HTML / 小程序离线包 / 间隔复习 / 错词诊断

- **多端导出层**：新增 `src/cijie/exporters.py`，支持 `json`、`csv`（UTF-8 BOM）、`anki`（Anki 可导入 TSV：正面=单词+音标，背面=词性+释义+原创例句+易错提示，标签 `CiJie::G3` / `CiJie::preset_*`）、`quizlet`（两列 TSV）、`xlsx`（最小 OOXML 工作簿，含“词表”“说明”两页、冻结首行、筛选、表头样式、列宽与自动换行）、`html`（自包含 A4 打印页）、`miniprogram`（`manifest.json` + `words.jsonl` + 7 天 `plan.json`）与确定性 ZIP（固定时间戳/排序，附 SHA-256 清单）；全部由标准库生成，无新增依赖、无外部模板。
- **CLI**：新增 `cijie export --preset ... | --words ... | --input ... --out DIR [--format ...] [--no-zip] [--json]`。
- **复习闭环层**：新增 `src/cijie/review.py`，本地匿名 JSON 状态（`cijie-learner-state-1.0`）、作答 CSV/TSV 校验（`word,correct[,error_type,date]`）、项目原创透明阶段表（1/3/7/14/30/60 天；答对升一级，答错降两级并次日重来）、错因诊断（词义/拼写/发音/用法/听辨/词形/其他）、到期复习 + 薄弱词 + 新词每日计划与 Markdown/JSON 报告；`learner_id` 仅允许匿名编号，拒绝邮箱/手机号；`history` 仅保留 `date/word/correct/error_type`，最多 10,000 条。
- **CLI**：新增 `cijie review init/update/plan/diagnose`。
- **演示与文档**：新增 `docs/EXPORTERS_AND_REVIEW_v1.57.md`、`docs/DEMO_EXPORT_REVIEW_v1.57.md`、`reports/v1.18/RELEASE_REPORT_v1.57.0.md`、`scripts/demo_export_review_v157.py` 与 `scripts/doc_consistency_v157.py`；更新 README 当前版本块、ROADMAP、MODEL_CARD/DATA_CARD/SDK_AND_API 与 CI。
- **版本、契约与测试**：包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 统一为 `1.57.0`；重建 `dist_data/cijie-1.57.0/`（7 个 JSONL + schema + manifest + NOTICE + 11 档 31,100 行学习包）；新增 `tests/test_v58.py` 14 项（全部导出格式、XLSX/XML、确定性 ZIP、复习阶段转换、错因诊断、每日计划与 CLI），全量测试通过（skipped=2）。
- **版权与诚实边界**：本轮未新增词条、释义、例句、义项、短语、用法或 IPA 来源，主词库 15,753 词、IPA 100% 与核心 13,907 条内容保持不变；导出与复习内容为本地生成，不复制 Anki/FSRS/SM2 或任何外部模板；11 档预设仍为原创可配置预设，**不是官方课标词表**；释义/例句/用法与导出内容仍为 `synthetic=true / human_review=false`；项目仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 仍未完成，不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。

## [1.56.0] — 2026-12-25

### 产品化接口与真实数据采集启动：Python SDK、本地 API、Pilot Kit 与规则预检审校队列

- **高层 SDK**：新增 `src/cijie/sdk.py`，提供 `lookup_word`（屈折还原、IPA、CJI/95% 区间、GAI、释义/例句/义项/短语/易错提示、难度提示）、`batch_grade`、`list_presets`（11 档原创学段预设，均 `core_coverage=1.0`、`is_official_curriculum=False`）、`analyze_wordlist`（推荐预设、11 档覆盖、需补学词、1–30 天学习路径、可选 Markdown）与 `analyze_text`（文本画像与难词列表）；`cijie/__init__.py` 导出新入口；CLI 新增 `lookup`、`analyze` 子命令。
- **本地 HTTP API**：新增 `src/cijie/api_server.py` 与 CLI `serve`；纯标准库，默认只监听 `127.0.0.1:8787`；提供 `/health`、`/v1/presets`、`/v1/word/<word>`、`/v1/grade`、`/v1/analyze`、`/v1/profile-text`、`/v1/responses`、`/v1/responses/summary`；`ResponseStore` 只接受 `participant_id,item_id,correct,group,grade`，拒绝额外字段与疑似手机号/邮箱，按 `(participant_id,item_id)` 去重，摘要只返回聚合数；请求体上限 2 MB、每请求 2,000 词/2,000 条记录；CORS 默认关闭，默认不打访问日志。
- **Pilot Kit 与真实效度入口**：新增 `src/cijie/pilot.py`、`src/cijie/efficacy.py` 与 CLI `pilot init` / `pilot analyze`；`pilot init` 按 CJI 四分位分层生成默认 50 人 × 100 词 = 5,000 行空白模板、题项表、协议、预注册模板与 manifest（`contains_real_data=false`）；`pilot analyze --cohort real` 必须 `--attest-real`，未达 pilot ≥50 人/≥100 词/≥1,000 作答或 formal ≥100 人/≥300 词/≥10,000 作答门槛时 `sample_adequacy=insufficient / real_evidence=false`；`synthetic_demo` 强制 `synthetic=true / real_evidence=false`；`scripts/real_efficacy_v155.py` 保留兼容入口。
- **规则预检审校队列**：新增 `scripts/content_review_queue_v156.py`，对词频前 3,000 词生成 `reports/v1.18/content_review_queue_v156.tsv`、`content_review_summary_v156.json` 与 `docs/CONTENT_REVIEW_QUEUE_v1.56.md`；风险分高优先 33 / 中优先 371 / 低优先 2,596；24 条 `content_flag_high` 与 20 条 `content_flag_medium` 全部进入高/中优先；移除 `love` 误报后 G1/G2 例句敏感词规则命中 0；`synthetic=true / human_review=false / reviewed_count=0`，不修改词库、核心内容或 `review_status`。
- **演示与文档**：新增 `docs/DEMO_WORDLIST_REPORT_v1.56.md`（30 词，目标 `junior_core`，推荐 `senior_basic`，覆盖 23/30 = 76.7%，需补学 7 词）、`docs/SDK_AND_API.md`、`docs/PILOT_KIT_v1.56.md`、`docs/COMPLIANCE_AND_CONTENT_v1.56.md`、`reports/v1.18/RELEASE_REPORT_v1.56.0.md`、`scripts/doc_consistency_v156.py`；更新 README 当前版本块、ROADMAP、REAL_VALIDATION_PLAYBOOK 与 CI。
- **版本、契约与测试**：包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 统一为 `1.56.0`；重建 `dist_data/cijie-1.56.0/`（7 个 JSONL + schema + manifest + NOTICE + 11 档 31,100 行学习包）；新增 `tests/test_v57.py` 17 项（SDK/API/隐私/去重/Pilot/CLI/队列），全量 **396 项测试通过（skipped=2）**。
- **版权与诚实边界**：本轮未新增词条、释义、例句、义项、短语或用法，未引入任何新的第三方词频、语料、词典、词表或 IPA 来源；主词库 15,753 词、IPA 100% 与核心 13,907 条内容保持不变；项目仍**没有真实学生数据**，真实效度、真人教师双评、律师复核、软著、商标与 Zenodo DOI 仍未完成；AI 辅助内容与规则预检一律 `synthetic=true / human_review=false`；IPA 按用户要求暂不追求完全自有版权，不宣称绝对零法律风险。

## [1.55.0] — 2026-12-25

### 可信度收口：文档真实性清洗、Model Card / Data Card、真实效度分析工具与路线图

- **文档真实性清洗**：重写 `README.md` 当前状态章节，清除 v1.15 时代的旧计数与旧实验口径；修正 `LICENSE-DOCS.md` 第 3 条第三方范围（移除 `wordfreq`、`eSpeak NG`，改为 CMUdict、Misaki、Wang & Chen 2020）；重写 `docs/PROVENANCE.md` 前 6 节为 v1.55 当前来源矩阵、IPA 边界、复核边界与审计命令，原 v1.16–v1.27 声明降为历史存档。新增 `scripts/doc_consistency_v155.py`，自动校验 README 当前计数（15,753 / 13,907 / 3,046 / 758 / 31,100 / 1,331 / 1,715）、过期表述、相对链接、许可文档、PROVENANCE 当前矩阵、CITATION / Zenodo 版本、NOTICE 双份一致性与四份新文档存在性，已接入 `.github/workflows/ci.yml`。
- **可信度资产**：新增 `docs/MODEL_CARD.md`（用途/不适用、因素与公平性、评估指标、35.8% GAI 低置信、高利害边界）、`docs/DATA_CARD.md`（规模、来源、标注、质量验证、隐私、许可与引用）、`docs/REAL_VALIDATION_PLAYBOOK.md`（CSV/TSV 格式、隐私要求、正式 ≥100 人 / ≥300 词 / ≥10,000 次与初试 ≥50 人 / ≥100 词 / ≥1,000 次门槛、运行命令、指标解读与结论写法）、`docs/ROADMAP.md`（v1.55 → v2.0 及当前未完成事项）与 `.zenodo.json`（1.55.0 归档元数据；DOI 尚未生成）。
- **真实效度分析工具**：新增 `scripts/real_efficacy_v155.py`，读取匿名作答日志 `participant_id,item_id,correct`（可选 `group/grade`），调用 `validate_response_log`、`build_response_matrices` 与 `fit_rasch`，输出 `real_efficacy_report.json`、`item_calibration.tsv` 与 `real_efficacy_report.md`；包含 Rasch 分离信度、infit/outfit、Spearman(Rasch, CJI/GAI/zipf)、2,000 次 bootstrap 95% CI 与样本充分性判断。`--cohort real` 必须带 `--attest-real` 确认，否则返回 `ok=false` 并退出码 2；`--cohort synthetic_demo` 强制标记 `synthetic=true / real_evidence=false`。合成演示（60 人 × 30 词）仅用于工具自检：ρ(Rasch, CJI)=0.8242，95% CI [0.6222, 0.9156]，`sample_adequacy=insufficient`，`real_evidence=false`。
- **版本、元数据与数据契约**：`src/cijie/__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 统一升至 `1.55.0`；`CITATION.cff` 摘要重写为当前 v1.54 数据（15,753 词 / 13,907 核心 / 3,046 义项短语 / 758 用法 / 31,100 行学习包 / IPA 100% / 真实学生数据尚未采集）；`scripts/export_stage_packs_v154.py` 与 `scripts/export_data_contract_v140.py` 改为读取包版本，重建 `dist_data/cijie-1.55.0/`（7 个 JSONL + schema + manifest + 11 档 31,100 行学习包，manifest `lexicon_version=1.55.0`、stage manifest `version=1.55.0`）。
- **测试与 CI**：新增 `tests/test_v56.py`（文档一致性、Model/Data Card 边界、Zenodo/CITATION、样本充分性阈值、真实队列未确认拒绝、合成演示端到端、声明真实但样本不足时 `real_evidence=false`），更新既有测试的版本号与数据契约路径断言；CI 增加“v1.55 credibility, docs consistency and real-efficacy self-check”步骤；全量 **379 项测试通过（skipped=2）**。
- **版权与诚实边界**：本轮未新增词条、释义、例句、义项、短语或用法，未引入任何新的第三方词频、词典、词表或语料；主词库 15,753 词、IPA 100% 与核心 13,907 条内容保持不变。项目当前**没有真实学生数据**，AI 辅助内容一律 `synthetic=true / human_review=false`；IPA 为 CMUdict / Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险；11 档学习包为原创可配置预设，不是官方课标词表；真实学生试测、真人教师双评、律师复核、软著、商标与 Zenodo DOI 仍未完成。

## [1.54.0] — 2026-12-25

### 学习深度继续扩容 + 11 档中国学段学习包落地：义项/短语 3,046 条、用法 758 条、核心 13,907 条

- **用法易错层 +240 条**：新增 `src/cijie/usage_notes_v154.py`（`USAGE_V154_ROWS`，7 字段、`origin=cijie_original_synthetic_v1.54`）与 `scripts/export_usage_v154.py`；累计 **758 条 / 526 词**（v1.53 为 518 条 / 340 词）。学段分布 G1 145 / G2 126 / G3 299 / G4 74 / G5 66 / G6 28 / G7 20，G4–G7 合计 188 条；语域 neutral 504 / formal 170 / academic 67 / informal 17。`data/cijie_usage_notes.tsv` 与包内副本同步为 758 行（UTF-8 BOM）。
- **高频义项 +80 条**：新增 `src/cijie/senses_v154.py`（`SENSE_V154_ENTRIES`，40 个高频多义/多词性词各 2 条，`sense_id=word.v154.N`）；义项由 1,251 增至 **1,331 条**。
- **学术/固定短语 +100 条**：新增 `src/cijie/phrases_v154.py`（`PHRASE_V154_ENTRIES`，含 advocate for / attach importance to / have an impact on / be conducive to / be consistent with / be susceptible to / in conjunction with / shed light on / take account of / be aware that / set the pace / make a point of 等）；短语由 1,615 增至 **1,715 条**；义项/短语合计 **3,046 条**（+180）。
- **质量**：3,046 条义项/短语英文例句全部唯一；无重复 sense_id、无重复短语文本；核心 13,907 条审计 0 问题；义项/短语 3,046 条与用法 758 条规则校验 0 问题；`ai_editorial_review_v133.py` 修正 8 条例句词头缺失后核心与义项/短语均 0 问题（synthetic）；精确重复例句全库 0；8-gram 重复实例占比 0.17%。
- **高频分层深度**：top500 词有义项 48.0% / 多义 36.2% / 短语 56.8% / 用法 72.4%；top1000 46.4% / 24.9% / 44.6% / 44.5%；top2000 36.25% / 15.4% / 31.95% / 24.15%；top3000 27.33% / 10.67% / 24.03% / 16.57%。核心全库摊薄：有义项 914（6.57%）/ 多义 330（2.37%）/ 有短语 910（6.54%）/ 有用法 526（3.78%）/ 三者兼备 219（1.57%）。
- **11 档学段学习包**：新增 `scripts/export_stage_packs_v154.py`，输出 `dist_data/cijie-1.54.0/stage_packs/`，每档一份完整 `.jsonl`（字段含 rank / preset / word / ipa / ipa_source / pos / grade_band / zipf / cji / gai / topics / meaning_zh / example_original / senses / phrases / usage_notes）与一份扁平 `.tsv`，另有 `manifest.json`；共 11 档、31,100 行，核心释义/例句 100%、IPA 100%，含义项 7,550 行、含短语 5,379 行、含用法 4,883 行。`scripts/export_data_contract_v140.py` 升至 1.54.0 并生成数据契约（含 stage_packs）。
- **报告**：新增 `content_quality_audit_v154.py`、`validity_evidence_v154.py`、`curriculum_alignment_v154.py`、`external_validation_v154.py`、`export_curriculum_matrix_v154.py`、`project_health_v154.py`；产出 `reports/v1.18/*_v154.json` 与 `docs/{CONTENT_QUALITY,VALIDITY_EVIDENCE,CURRICULUM_MATRIX,PROJECT_HEALTH}_v1.54.md`。学段 CJI 均值 G1 33.8593 / G2 37.8843 / G3 37.1285 / G4 45.5276 / G5 51.6929 / G6 60.3425 / G7 76.6257；G2−G3 差 0.7558，95% bootstrap CI [-0.1425, 1.7274]；11 档预设核心 100% 且均值/中位数严格递增；四套探针 100% / 58.17% / 81.13% / 72.29%；真实逐词增量效度仍不可得，AI 模拟 ΔR²=0.0439（synthetic）。
- **测试与文档**：版本升至 `1.54.0`（`__init__.py`、`pyproject.toml`、`CITATION.cff`）；更新旧测试版本/计数断言并修复 `test_v54.py` 的 v153 模块导入与跨版本重叠断言；新增 `tests/test_v55.py`（含学习包完整性、示例唯一性、报告一致性与用法层断言），全量 **373 项测试通过（skipped=2）**；同步 README、NOTICE 双份、`LICENSE-DOCS.md`、`docs/COMPLIANCE_AND_CONTENT_v1.54.md` 与 `reports/v1.18/RELEASE_REPORT_v1.54.0.md`。
- **版权与诚实边界**：新增义项、短语、例句与用法提示均为 AI 辅助独立撰写并经规则校验（`synthetic=true / human_review=false`），未复制词典、教材、教辅或第三方题库；未使用 wordfreq，未引入任何新的第三方词频、词典、词表或语料；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权），不宣称绝对零法律风险；学习包为原创可配置预设导出，不是官方课标词表；G7 仍余 1,846 词未覆盖核心。

## [1.53.0] — 2026-12-25

### 学习效用深度扩容与学段均衡：用法 518 条、义项/短语 2,866 条、高频覆盖显著提升

- **用法易错层大扩容**：新增 `src/cijie/usage_notes_v153.py`（302 条原创用法提示，覆盖 243 个新词）与 `scripts/export_usage_v153.py`，并入 v1.52 的 216 条后达到 **518 条 / 340 词**；重点补齐冠词、介词、情态动词、代词、连词、限定词等高频功能词及高频内容词、23 条学术搭配；学段分布 G1 122 / G2 83 / G3 172 / G4 47 / G5 51 / G6 23 / G7 20，G4–G7 由 52 条增至 **141 条**；语域 neutral 338 / formal 135 / academic 32 / informal 13；`validate_usage_notes()` 0 问题，`synthetic=true / human_review=false / CiJie-Original-Content-1.0`。
- **高频义项 +80 条**：新增 `src/cijie/senses_v153.py`（40 个高频多义词各 2 条，`word.v153.N`），义项由 1,171 增至 **1,251 条**；并入 `senses_phrases.py` 时按 `sense_id` 与词/词性/释义去重，重复/同义项已改写为不同义项。
- **缺失短语/固定表达 +106 条**：新增 `src/cijie/phrases_v153.py`（a pair of / a piece of / on the way / at the age of / be used to / compared with / be committed to / be exposed to / have no choice but to / on the grounds of / out of the question 等），短语由 1,509 增至 **1,615 条**；义项/短语合计由 2,680 增至 **2,866 条**。全部新增例句通过 `ai_editorial_review_v133.py` 规则校验，且全库精确重复例句为 0。
- **高频分层深度**：top500 词用法覆盖 8.20%→**51.20%**、义项 41.80%→**48.00%**、多义 23.00%→**30.80%**、短语 53.80%→**56.60%**；top1000 用法 6.00%→**27.60%**；top2000 用法 3.95%→**15.15%**；top3000 用法 2.87%→**10.53%**。全库摊薄深度仍低（有用法 340/13,907 = 2.44%），但高频段学习效用明显增强。
- **报告与数据契约**：新增 v1.53 系列脚本 `validity_evidence_v153.py`、`content_quality_audit_v153.py`、`curriculum_alignment_v153.py`、`external_validation_v153.py`、`export_curriculum_matrix_v153.py`、`project_health_v153.py`；导出 `dist_data/cijie-1.53.0/`，manifest counts 更新为 senses_phrases 2,866 / usage_notes 518；`content_quality_v153.json` 全库重复例句 0、8-gram 重复实例占比 0.17%。
- **测试与文档**：版本升至 `1.53.0`（`__init__.py`、`pyproject.toml`、`CITATION.cff`）；更新旧测试版本/计数断言，新增 `tests/test_v54.py`，全量 **363 项测试通过（skipped=2）**；同步 README、NOTICE 双份、`docs/COMPLIANCE_AND_CONTENT_v1.53.md`、`reports/v1.18/RELEASE_REPORT_v1.53.0.md` 与 v1.53 四份诊断文档。
- **版权与诚实边界**：新增内容均为原创撰写并经规则校验（AI 辅助，未逐条真人审读）；未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权），不宣称绝对零法律风险；真实逐词增量效度仍不可得，AI 模拟不得冒充真人。

## [1.52.0] — 2026-12-25

### 科学效度证据、用法易错层与逐条来源台账：义项/短语 2,680 条、用法 216 条、核心 13,907 条

- **内容深度扩充**：新增 `senses_v152.py`（100 条原创多义义项，覆盖 see/come/go/put/give/need/fish/day/night/room/family/mother/father/child/life/people/sun/moon/same/young/quiet 等 21 个无义项词与 25 个补义项词，另含 15 个高频动词各 2 条）与 `phrases_v152.py`（215 条原创短语/搭配：G1–G3 日常搭配 + G4–G6 学术搭配）；义项由 1,071 增至 **1,171 条**，短语由 1,294 增至 **1,509 条**，合计 **2,680 条**（+315）。已并入 `senses_phrases.py`，沿用 `sense_id` + 词/词性/释义 + 短语小写三重去重，无重复例句。
- **用法易错层**：新增 `usage_notes.py`、`data/cijie_usage_notes.tsv` 与包内副本（216 条，覆盖 97 个高频词），字段 `word,pos,collocation,collocation_zh,l1_pitfall_zh,register,grade_band,example_original`；语域 neutral 73 / formal 123 / informal 11 / academic 9；`validate_usage_notes()` 0 问题；`synthetic=true / human_review=false / CiJie-Original-Content-1.0`。`cijie` 导出 `USAGE_NOTES / usage_notes_for_word / usage_note_summary / validate_usage_notes`。
- **逐条来源台账**：新增 `scripts/export_provenance_v152.py` 生成 `data/cijie_core_provenance.tsv`（13,907 行 / 13,907 唯一词 / 核心覆盖 100%，71 个来源模块；未定位内联基础词条归 `core_content_inline / initial`），字段 `word,source_module,batch_version,origin,ai_assisted,human_review,license`。
- **效度证据**：新增 `scripts/validity_evidence_v152.py` → `reports/v1.18/validity_evidence_v152.json` 与 `docs/VALIDITY_EVIDENCE_v1.52.md`。学段 CJI 均值/中位数、G2−G3 均值差 0.7558（2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0；中位数 35.3 < 37.4）、GAI 后验低置信 35.8%、高频分层深度（top500 义项 41.80% / 多义 23.00% / 短语 53.80% / 用法 8.20%）、低频尾部（核心 zipf<2.5 占 9.22%）、真实外部 AoA ρ=0.469（n=1,740）。真实逐词增量效度因缺少外部原始表标记不可得；AI 模拟教师面板基线 R²=0.6531 → 加 CJI 0.6970，ΔR²=0.0439，明确标注 `synthetic=true / human_review=false` 且存在循环性，不替代真人证据。
- **许可分界**：新增 `LICENSE-CONTENT.md`，明确代码 MIT、原创内容 CiJie Original Content License 1.0、第三方 IPA 边界、商标/软著另办与非法律意见；更新 `LICENSE-DOCS.md` 覆盖 v1.52 数据与模块。
- **报告与契约**：新增 v1.52 五个报告脚本（`content_quality_audit_v152.py`、`curriculum_alignment_v152.py`、`external_validation_v152.py`、`export_curriculum_matrix_v152.py`、`project_health_v152.py`）；质量审计重复例句 0、8-gram 重复实例占比 0.17%；数据契约 `dist_data/cijie-1.52.0/` 新增 `usage_notes.jsonl`（216）与 `content_provenance.jsonl`（13,907），manifest counts 增加 `usage_notes` 与 `content_provenance`。
- **测试与文档**：版本升至 `1.52.0`（`__init__`、`pyproject.toml`、`CITATION.cff`）；更新旧测试版本/计数断言，新增 `tests/test_v53.py`，全量 **354 项测试通过（skipped=2）**；同步 README、NOTICE 双份、合规与发布报告。
- **版权与诚实边界**：新增内容均为 AI 辅助独立撰写并经规则校验，未复制词典/教材/教辅/第三方题库；未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（按用户要求暂不追求 IPA 完全自有版权），不宣称绝对零法律风险。真实增量效度、真人教师双评与学生试测仍未实施；AI 模拟不得冒充真人。

## [1.51.0] — 2026-12-25

### G6 剩余缺口全部补齐、G7 高频缺口再补 112 条、核心 13,907 条、G1–G6 覆盖 100%

- **G6 全部补齐**：新增 `core_content_v151_g6a.py`、`g6b.py`、`g6c.py`、`g6d.py`（共 388 条 G6），覆盖 G6 词库中此前全部尚未有原创核心的缺失词，G6 覆盖率达到 **100%**（3,783/3,783）。
- **G7 高频缺口再扩充**：新增 `core_content_v151_g7a.py`、`g7b.py`（共 112 条 G7），按自有词频画像 zipf 从高到低选取尚未覆盖核心的 G7 高频词；聚合模块 `core_content_v151.py` 合计 **500 条**原创中文释义与英文例句。核心内容由 13,407 增至 **13,907 条**；G7 覆盖 **66.36%**（3,641/5,487），G1–G6 六个学段全部 **100%**。
- **高频分层覆盖**：G6/G7 词频前 1,750、2,000、2,250、2,500、2,750 与 **3,000** 覆盖率全部 **100%**；新增 `scripts/content_quality_audit_v151.py` 输出 `reports/v1.18/content_quality_v151.json` 与 `docs/CONTENT_QUALITY_v1.51.md`。
- **质量台账**：核心唯一例句 13,907/13,907，核心+义项/短语全库精确重复例句 0 条；内部 8-gram 重复实例占比降至 **0.17%**；核心词学段与词库不一致 0 条；义项 1,071 / 短语 1,294 / 合计 2,365 条保持无重复；话题索引 6,595 行 / 6,333 词 / 40.20%。
- **审计、对齐与验证**：`audit_core_content.py` 13,907 条 0 问题；`ai_editorial_review_v133.py` 核心 13,907 条 0 问题、义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）；`verify_provenance_v133.py` 8/8 PASS；11 档预设全部达标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖保持小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%；新增 `curriculum_alignment_v151.py`、`external_validation_v151.py`、`export_curriculum_matrix_v151.py`、`project_health_v151.py`。
- **数据契约与发布**：`dist_data/cijie-1.51.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 13,907 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.51.0`，新增 `tests/test_v52.py`，全量 **344 项测试通过（skipped=2）**；同步 README、CITATION、pyproject、NOTICE 双份文件、合规与发布报告。
- **版权与诚实边界**：新增 500 条中文释义与英文例句均为独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮暂不追求 IPA 完全自有版权）。G7 仍余 1,846 词未覆盖核心，剩余以中低频/高阶词为主；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究；8-gram 自检仅代表内部重复参考，不等同于外部查重。

## [1.50.0] — 2026-12-25

### G6/G7 高频缺口各补 250 条、核心 13,407 条、词频前 2,750 覆盖率 100%

- **高频缺口原创核心再扩充**：新增 `core_content_v150_g6a.py`、`g6b.py`、`g6c.py`（共 250 条 G6）与 `core_content_v150_g7a.py`、`g7b.py`、`g7c.py`（共 250 条 G7），以及聚合模块 `core_content_v150.py`；全部词条取自各自学段尚未覆盖的高频核心词（按 zipf 从高到低），共 **500 条**原创中文释义与英文例句。核心内容由 12,907 增至 **13,407 条**；G6 覆盖 **89.74%**（3,396/3,783）、G7 覆盖 **64.32%**（3,529/5,487），G1–G5 保持 100%。
- **高频分层覆盖**：G6/G7 词频前 1,750、2,000、2,250、2,500 与 **2,750** 覆盖率全部 **100%**；前 3,000 覆盖率为 G6 **95.43%**、G7 **100%**；新增 `scripts/content_quality_audit_v150.py` 输出 `reports/v1.18/content_quality_v150.json` 与 `docs/CONTENT_QUALITY_v1.50.md`。
- **质量台账**：核心唯一例句 13,407/13,407，核心+义项/短语全库精确重复例句 0 条；内部 8-gram 重复实例占比由 0.20% 降至 **0.18%**；核心词学段与词库不一致 0 条；义项 1,071 / 短语 1,294 / 合计 2,365 条保持无重复。
- **审计、对齐与验证**：`audit_core_content.py` 13,407 条 0 问题；`ai_editorial_review_v133.py` 核心 13,407 条 0 问题、义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）；`verify_provenance_v133.py` 8/8 PASS；11 档预设仍全部达标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖保持小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%；新增 `curriculum_alignment_v150.py`、`external_validation_v150.py`、`export_curriculum_matrix_v150.py`、`project_health_v150.py`。
- **数据契约与发布**：`dist_data/cijie-1.50.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 13,407 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.50.0`，新增 `tests/test_v51.py`，全量 **339 项测试通过（skipped=2）**；同步 README、CITATION、pyproject、NOTICE 双份文件、合规与发布报告。
- **版权与诚实边界**：新增 500 条中文释义与英文例句均为独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮暂不追求 IPA 完全自有版权）。G6 仍余 388 词、G7 仍余 1,958 词未覆盖核心，剩余以低频/高阶词为主；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究；8-gram 自检仅代表内部重复参考，不等同于外部查重。

## [1.49.0] — 2026-12-25

### G7 原创核心再扩充 400 条、学段预设候选池扩展为 G3–G7

- **G7 原创核心再扩充**：新增 `core_content_v149_g7a.py`、`g7b.py`、`g7c.py`、`g7d.py`（各 100 条）与聚合模块 `core_content_v149.py`，共 **400 条**原创中文释义与英文例句；全部经词库成员、既有核心与例句唯一性校验，每个例句均含词头本身。核心内容由 12,507 增至 **12,907 条**；G7 覆盖 **59.76%**（3,279/5,487），G6 保持 **83.14%**（3,145/3,783），G1–G5 保持 100%。
- **学段对齐改进**：`grade_alignment.py` 将初中及以上 9 档累计预设的候选池由 G3–G5 扩展为 **G3–G7**（`max_band` 同步调整），继续按词频优先（α=0，GAI 仅同频排序）补足；`especially / experience` 进入 `junior_core`，`environment / challenge` 等进入 `senior_core`；四套原创探针覆盖提升为 **小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%**（v1.48 为 57.52% / 77.83% / 54.98%），11 档预设仍全部达到目标、核心覆盖 100%、难度均值与中位数严格递增。
- **质量台账**：核心唯一例句 12,907/12,907，核心+义项/短语全库精确重复例句 0 条；内部 8-gram 重复实例占比由 0.21% 降至 **0.20%**；核心词学段与词库不一致 0 条；G6/G7 词频前 1,750 覆盖率 100%，前 2,000 覆盖率 99.00% / 99.75%；新增 `scripts/content_quality_audit_v149.py` 输出 `reports/v1.18/content_quality_v149.json` 与 `docs/CONTENT_QUALITY_v1.49.md`。
- **审计、对齐与验证**：`audit_core_content.py` 12,907 条 0 问题；`ai_editorial_review_v133.py` 核心 12,907 条 0 问题、义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）；`verify_provenance_v133.py` 8/8 PASS；新增 `curriculum_alignment_v149.py`、`external_validation_v149.py`、`export_curriculum_matrix_v149.py`、`project_health_v149.py`。
- **数据契约与发布**：`dist_data/cijie-1.49.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 12,907 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.49.0`，新增 `tests/test_v50.py`，全量 **335 项测试通过（skipped=2）**；同步 README、CITATION、pyproject、NOTICE 双份文件、合规与发布报告。
- **版权与诚实边界**：新增 400 条中文释义与英文例句均为独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余以低频/高阶词为主；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究；8-gram 自检仅代表内部重复参考，不等同于外部查重。

## [1.48.0] — 2026-12-25

### 重复例句清零、G6/G7 内容深度再扩充与原创性台账刷新

- **重复例句清零**：逐条定位并改写 20 条历史跨条目重复例句，涉及 `core_content.py`、`core_content_g1.py`、`core_content_g2_v118.py`、`core_content_g3_v119.py`、`core_content_g3_v120.py`、`core_content_g3_v121d.py`、`core_content_g4_v121.py`、`core_content_g4_v122c.py`、`core_content_g5_v122a.py`、`core_content_g5_v122c.py`、`senses_v143.py`、`senses_v147.py` 与 `senses_phrases.py`；核心唯一例句 12,507/12,507，核心与义项/短语全库精确重复例句 0 条。
- **G6/G7 原创核心再扩充**：新增 `core_content_v148_g6.py`（150 条）、`core_content_v148_g7.py`（300 条）与聚合模块 `core_content_v148.py`，共 **450 条**原创中文释义与英文例句；核心内容由 12,057 增至 **12,507 条**；G6 覆盖 **83.14%**（3,145/3,783）、G7 **52.47%**（2,879/5,487），G1–G5 保持 100%。
- **词频分层覆盖与内部重复度**：G6/G7 词频前 1,750 覆盖率保持 100%，前 2,000 覆盖率 99.00% / 99.70%，前 2,250 覆盖率 98.27% / 99.20%；内部 8-gram 重复实例占比由 0.41% 降至 **0.21%**。新增 `scripts/content_quality_audit_v148.py` 输出 `reports/v1.18/content_quality_v148.json` 与 `docs/CONTENT_QUALITY_v1.48.md`。
- **审计、对齐与验证**：`audit_core_content.py` 12,507 条 0 问题；`ai_editorial_review_v133.py` 核心 12,507 条 0 问题、义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）；新增 `curriculum_alignment_v148.py`、`external_validation_v148.py`、`export_curriculum_matrix_v148.py`、`project_health_v148.py`；11 档预设核心覆盖 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。
- **数据契约与发布**：`dist_data/cijie-1.48.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 12,507 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.48.0`，新增 `tests/test_v49.py` 回归测试；同步 README、CITATION、pyproject、NOTICE 双份文件、合规与发布报告。
- **版权与诚实边界**：新增中文释义与英文例句均为独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余以低频/高阶词为主；8-gram 自检只代表内部重复参考、不等同于外部查重；AI 编辑复审、外部方向性验证与学段探针均为 synthetic / 原创方向性自检，不是真人研究或官方课标词表。

## [1.47.0] — 2026-12-25

### 内容深度扩展、学段缺口台账与内部原创性自检

- **原创核心内容再扩充**：新增 `core_content_v147_g6a.py`、`core_content_v147_g6b.py`、`core_content_v147_g7a.py`、`core_content_v147_g7b.py` 与聚合模块 `core_content_v147.py`；按词库成员与既有核心双重去重，剔除 11 个不在主词库的候选词，净增 **670 条**原创中文释义与英文例句（G6 +313、G7 +357）；核心内容由 11,387 增至 **12,057 条**；G6 覆盖 **79.17%**（2,995/3,783）、G7 **47.00%**（2,579/5,487），G1–G5 保持 100%。
- **义项与短语扩充**：新增 `senses_v147.py`（625 条去重后的原创多义义项，覆盖常用名词/动词/形容词的多义与词性转换）与 `phrases_v147.py`（140 条去重后的原创高频短语/搭配/习语）；并入时按 `sense_id`、词+词性+释义、短语小写文本三重去重。义项由 446 增至 **1,071 条**，短语由 1,154 增至 **1,294 条**，合计 **2,365 条**。
- **学段缺口与原创性台账**：新增 `scripts/content_quality_audit_v147.py`，输出 `reports/v1.18/content_quality_v147.json` 与 `docs/CONTENT_QUALITY_v1.47.md`：G6/G7 词频前 2,000 分学段覆盖分别达 98.65% / 99.70%；内部 8-gram 重复实例占比 0.41%；核心词学段与词库学段不一致 0 条；并列出 G7 高频待复判、G6 低频待复判清单（仅诊断，不修改冻结的 CGF-1.4/GAI-1.2）。
- **审计与验证**：`audit_core_content.py` 12,057 条 0 问题；`ai_editorial_review_v133.py` 核心 12,057 条 0 问题、义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）；`verify_provenance_v133.py` 8/8 PASS；新增 `curriculum_alignment_v147.py`、`external_validation_v147.py`、`export_curriculum_matrix_v147.py`、`project_health_v147.py`，11 档预设核心覆盖 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。
- **数据契约与发布**：`dist_data/cijie-1.47.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 12,057 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.47.0`，新增 `tests/test_v48.py` 回归测试；同步 README、CITATION、pyproject、NOTICE 双份文件、合规与发布报告。
- **版权与诚实边界**：全部新增中文释义、英文例句与短语均为独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余以低频/高阶词为主；义项/短语已超过 2,000 条目标但高阶多义仍可继续扩充；20 条历史跨条目重复例句仍在台账中，8-gram 自检只代表内部重复参考、不等同于外部查重；AI 编辑复审与学段探针均为 synthetic / 原创方向性自检，不是真人研究或官方课标词表。

## [1.46.0] — 2026-12-25

### G6/G7 词频前 1,750 核心补齐与义项/短语 1,600 条

- **G6/G7 高频核心再补齐**：新增 `src/cijie/core_content_v146_g6.py`（186 条）、`core_content_v146_g7.py`（199 条）与聚合模块 `core_content_v146.py`，共 **385 条**原创中文释义与英文例句；核心内容由 11,002 增至 **11,387 条**；G6 覆盖 **70.90%**（2,682/3,783）、G7 **40.50%**（2,222/5,487），G1–G5 保持 100%；**G1–G7 词频前 1,750 覆盖率全部 100%**，探针核心缺失保持 0。
- **短语扩充**：新增 `src/cijie/senses_phrases_v146.py`（200 条高频短语/搭配/习语，独立撰写英文例句与中文释义，按学段标注 G5–G7）；义项/短语合计 **1,600 条**（义项 446 / 短语 1,154）。核心内容审计 11,387 条 0 问题；AI 编辑复审核心 11,387 条 0 问题、义项/短语 1,600 条 0 问题（synthetic，非真人）。
- **学段对齐与验证**：新增 `scripts/curriculum_alignment_v146.py`、`scripts/external_validation_v146.py`、`scripts/export_curriculum_matrix_v146.py` 与 `scripts/project_health_v146.py`；11 档预设核心覆盖保持 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%；健康看板新增词频前 1,750 覆盖率。
- **数据契约与发布**：`dist_data/cijie-1.46.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 11,387 / senses_phrases 1,600 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.46.0`，同步 NOTICE 双份文件、README、CITATION、pyproject 与数据契约脚本；新增 `tests/test_v47.py` 并更新既有计数断言。
- **版权与诚实边界**：全部新增内容独立撰写，未使用 wordfreq，也未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,600 条仍可继续扩充；四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考；不宣称绝对零法律风险。

## [1.45.0] — 2026-12-25

### G6/G7 词频前 1,500 核心补齐与义项/短语 1,400 条

- **G6/G7 高频核心再补齐**：新增 `src/cijie/core_content_v145_g6.py`（203 条）、`core_content_v145_g7.py`（202 条）与聚合模块 `core_content_v145.py`，共 **405 条**原创中文释义与英文例句；核心内容由 10,597 增至 **11,002 条**；G6 覆盖 **65.98%**（2,496/3,783）、G7 **36.87%**（2,023/5,487），G1–G5 保持 100%；**G1–G7 词频前 1,500 覆盖率全部 100%**，探针核心缺失保持 0。
- **短语扩充**：新增 `src/cijie/senses_phrases_v145.py`（200 条高频短语/搭配/习语，独立撰写英文例句与中文释义，按学段标注 G5–G7）；义项/短语合计 **1,400 条**（义项 446 / 短语 954）。核心内容审计 11,002 条 0 问题；AI 编辑复审核心 11,002 条 0 问题、义项/短语 1,400 条 0 问题（synthetic，非真人）。
- **学段对齐与验证**：新增 `scripts/curriculum_alignment_v145.py`、`scripts/external_validation_v145.py`、`scripts/export_curriculum_matrix_v145.py` 与 `scripts/project_health_v145.py`；11 档预设核心覆盖保持 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%；健康看板新增词频前 1,500 覆盖率。
- **数据契约与发布**：`dist_data/cijie-1.45.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 11,002 / senses_phrases 1,400 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.45.0`，同步 NOTICE 双份文件、README、CITATION、pyproject 与数据契约脚本；新增 `tests/test_v46.py` 并更新既有计数断言。
- **版权与诚实边界**：全部新增内容独立撰写，未使用 wordfreq，也未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,400 条仍可继续扩充；四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考；不宣称绝对零法律风险。

## [1.44.0] — 2026-12-25

### G6/G7 词频前 1,250 核心补齐、探针缺口清零与义项/短语 1,200 条

- **G6/G7 高频核心再补齐**：新增 `src/cijie/core_content_v144_g6.py`（247 条）、`core_content_v144_g7.py`（202 条 + 探针补缺 14 条）与聚合模块 `core_content_v144.py`，共 **463 条**原创中文释义与英文例句；核心内容由 10,134 增至 **10,597 条**；G6 覆盖 **60.61%**（2,293/3,783）、G7 **33.19%**（1,821/5,487），G1–G5 保持 100%；G1–G7 **词频前 1,250 覆盖率全部 100%**，四套原创探针核心缺失清零。
- **短语扩充**：新增 `src/cijie/senses_phrases_v144.py`（200 条高频短语/搭配/习语，独立撰写英文例句与中文释义，按学段标注 G5–G7）；义项/短语合计 **1,200 条**（义项 446 / 短语 754）。核心内容审计 10,597 条 0 问题；AI 编辑复审核心 10,597 条 0 问题、义项/短语 1,200 条 0 问题（synthetic，非真人）。
- **学段对齐与验证**：新增 `scripts/curriculum_alignment_v144.py`、`scripts/external_validation_v144.py`、`scripts/export_curriculum_matrix_v144.py` 与 `scripts/project_health_v144.py`；11 档预设核心覆盖保持 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%；健康看板新增词频前 1,250 覆盖率与探针核心缺失计数。
- **数据契约与发布**：`dist_data/cijie-1.44.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 10,597 / senses_phrases 1,200 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.44.0`，同步 NOTICE 双份文件、README、CITATION、pyproject 与数据契约脚本；新增 `tests/test_v45.py` 并更新既有计数断言。
- **版权与诚实边界**：全部新增内容独立撰写，未使用 wordfreq，也未引入任何新的第三方词频、词典或词表；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权）。G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,200 条仍可继续扩充；四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考；不宣称绝对零法律风险。

## [1.43.0] — 2026-12-25

### G6/G7 高频核心补齐、义项/短语 1,000 条与第 18 个原创话题

- **G6/G7 高频核心补齐**：新增 `src/cijie/core_content_v143.py`（G6 95 + G7 168 = 263 条原创中文释义与英文例句），核心内容从 9,871 增至 **10,134 条**；G6 覆盖 **53.95%**（2,041/3,783）、G7 **29.34%**（1,610/5,487），G1–G5 保持 100%；G6/G7 词频前 1,000 覆盖率均达到 **100%**，优先解决“高频词没有释义/例句”的学习缺口，而非盲目覆盖低频生僻词。
- **义项/短语扩容**：新增 `src/cijie/senses_v143.py`（166 条多义义项，含词性、中文释义与原创英文例句）与 `src/cijie/senses_phrases_v143.py`（185 条学术/抽象搭配短语）；义项/短语合计 **1,000 条**（义项 446 / 短语 554），核心内容审计 0 问题，AI 编辑复审核心 10,134 条 0 问题、义项/短语 1,000 条 0 问题（synthetic，非真人）。
- **第 18 个原创话题**：`curriculum_topics.py` 新增 `academic_inquiry`（学术探究），`scripts/build_topic_index_v140.py` 对 G6/G7 中尚无话题且符合 `-tion/-sion/-ment/-ity/-ness/-ism/-ist/-ology/-ography/-ical/-ive/-ous/-able/-ible` 高置信后缀的词补充标签；话题索引重建为 **6,595 行 / 6,333 词 / 40.20%**（学术探究 1,858 词），只做保守形态兜底，不宣称完整语义分类。
- **学段对齐与验证**：新增 `scripts/curriculum_alignment_v143.py`、`scripts/external_validation_v143.py`、`scripts/export_curriculum_matrix_v143.py` 与 `scripts/project_health_v143.py`；11 档预设核心仍全部 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%；新健康看板单列 G1–G7 词频前 1,000 核心覆盖率（全部 100%）。
- **数据契约与发布**：`dist_data/cijie-1.43.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 10,134 / senses_phrases 1,000 / word_topics 6,595 / words_tagged 6,333）；版本号升至 `1.43.0`，同步 NOTICE 双份文件、README、CITATION、pyproject 与数据契约脚本；新增 `tests/test_v44.py` 并更新既有计数断言。
- **诚实边界**：G6/G7 整体核心仍为 53.95%/29.34%，未追求低频词全量覆盖；义项/短语 1,000 条仍可扩充；学术探究话题是形态规则兜底，不是完整语义分类器；四套探针与 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权），不宣称绝对零法律风险；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考。

## [1.42.0] — 2026-12-25

### 系统化词性审计、基础数词补全、原创内容 9,871 条与项目健康看板

- **词性审计修正**：新增 `src/cijie/pos_review_v142.py`，对 **1,155 个词**做系统化词性复核，重点修复 `-y / -ed / -ing / -al` 与短词默认名词误标；`autolabel.py` 让既有逐词人工归类、G1 核心词性先于通用审计表，避免覆盖 `loose / narrow / please / rally / clean / face` 等已经人工确认的词性。
- **基础数词/序数词补全**：`child_language.py` 的 `FOUNDATIONAL_SETS` 由 9 词扩至 **25 词**，补入 `sixth` 至 `nineteenth`、`twentieth`、`thirtieth`；`child_extension_v139.py` 新增 `pork: food`；`child_reasons` 对基础集词保留 `foundational_set` 标记。G1/G2 保持 400/400，小学原创探针在 `primary_core` 800 中覆盖 **100%（225/225）**。
- **课程优先选词校准**：`grade_alignment.py` 的 `CURRICULUM_PRIORITY_ALPHA` 从 0.012 调整为 **0.0**，G3–G5 池内按词频优先、GAI 作同频排序；11 档预设全部达到目标、核心覆盖 **100%**。四套原创方向性探针覆盖：小学 **100%**、初中 **57.52%**、高中 **77.83%**、高中进阶 **54.98%**。
- **话题词族回溯**：`curriculum_topics.py` 支持一跳词族继承，`scripts/build_topic_index_v140.py` 传入 `word_family_id`；话题索引重建为 **4,738 条 word-topic / 4,476 词 / 28.41%**。
- **原创核心内容扩充**：新增 `core_content_v142.py` 与 `core_content_v142_g67.py`，在 v1.41 基础上将核心释义/例句扩至 **9,871 条**；G1–G5 100%，G6 **51.44%**（1,946/3,783）、G7 **26.28%**（1,442/5,487）；`audit_core_content.py` 0 问题，`ai_editorial_review_v133.py` 核心与义项/短语均 0 问题（synthetic）。
- **AI 编辑预审修复**：`ai_editorial_review_v133.py` 增加规则/不规则屈折、短语动词与辅音双写识别，修复 `get on / wake up / come across / party / barred / stepped` 等 44 个误报；义项/短语审校由 41 个误报降为 0。
- **默认词库与双词库**：15,753 词，G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487；标准 IPA 覆盖率 **100%**（`cmudict_ipa` 14,494 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 204）；clean-room 对照 `r=0.9991 / MAD 0.69 / 阶段一致 94.40% / 学段一致 96.79%`。
- **项目健康看板**：新增 `scripts/project_health_v142.py`、`reports/v1.18/project_health_v142.json` 与 `docs/PROJECT_HEALTH_v1.42.md`，把词库、原创内容、学段对齐、话题、AI 复审与诚实边界汇总为单一可审计视图。
- **数据契约与测试**：`dist_data/cijie-1.42.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 9,871 / senses_phrases 649 / word_topics 4,738 / words_tagged 4,476）；**298 项测试通过（skipped 2）**；来源自检 8/8 PASS；无 wordfreq 运行时导入。
- **诚实边界**：G6/G7 原创核心仍未 100%；义项/短语 649 条仍偏少；话题覆盖 28.41%；四套探针与 500 词 AI 面板为原创方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 为 CMUdict/Misaki 开放许可 + 204 词人工校订，不宣称“完全从零原创 IPA”或绝对零法律风险；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考。

## [1.41.0] — 2026-12-24

### 100% 标准 IPA、G6/G7 原创内容扩充、学段×话题矩阵与 AI 模拟验证

- **主词库 IPA 硬约束**：15,753 词 `ipa` 覆盖率 100%，缺失 0、多主重音 0、非法字符 0；新增 `src/cijie/manual_ipa.py`，对 204 词人工校订标准美式 IPA（89 个原兜底/变体词 + 115 个 CMU 双主重音复合词），来源统一标记 `cijie_manual_ipa`，并接入 `g2p.py` 与 `build_lexicon.py` 最高优先级。
- **原创核心内容再扩充**：新增 `src/cijie/core_content_v141.py`（120 条新词条，去重后 +114），核心释义/例句从 9,511 增至 **9,625**；G6 1,668→1,725（约 46.60%）、G7 1,292→1,349（约 24.53%）；`audit_core_content.py` 0 问题，AI 编辑预审 core 0 问题。
- **学段 × 话题覆盖矩阵**：新增 `scripts/export_curriculum_matrix_v141.py`、`docs/CURRICULUM_MATRIX_v1.41.md` 与 `reports/v1.18/curriculum_matrix_v141.json`，输出 11 档预设的选中词数、话题覆盖、CJI 均值与 G1–G5 分布；全库话题覆盖 4,328/15,753=27.47%。
- **AI 模拟教师面板（非真人）**：新增 `scripts/external_validation_v141.py` 与 `reports/v1.18/external_validation_v141.json`，500 词分层样本（种子 20261224），明确 `synthetic=true`、`human_review=false`；模拟词频/词形/学段评分者与 CJI 的 Spearman 分别为 −0.7722 / −0.8271 / +0.8736，仅用于内部一致性诊断。
- **合规与发布**：新增 `docs/IP_AND_IPA_POLICY_v1.41.md` 与 `reports/v1.18/RELEASE_REPORT_v1.41.0.md`；版本号升至 `1.41.0`；数据契约 `dist_data/cijie-1.41.0/`（lexicon 15,753 / core 9,625 / senses_phrases 649 / word_topics 4,589）；**298 项测试通过（skipped 2）**，来源自检 8 项通过。
- **诚实边界**：G6/G7 核心仍未 100%；话题覆盖 27.47%；四套探针与 500 词样本均为原创方向性样本，非官方课标词表/真人金标准；AI 模拟不是真人；主词库 IPA 为 CMUdict/Misaki 开放许可 + 204 词人工校订，不宣称绝对零法律风险；clean-room 词库按设计不含 IPA，仅作敏感性分析。

## [1.40.0] — 2026-12-24

### 基础语义集、课程优先选词、17 个原创话题索引与 K12 原创覆盖探针

- **G1/G2 新增 9 个基础语义词**（`child_language.py` `FOUNDATIONAL_SETS`）：`zero / first / second / third / fourth / fifth / colour / color / number`，以 tier 2、`foundational_set` 原因进入 G2；G1 400 / G2 400 保持不变。小学原创探针 225 词中 **212 词（94.22%）** 进入 `primary_core` 800，比 v1.39 的 204/226 提升。
- **初中及以上 8 档预设改为「课程优先」选词**（`grade_alignment.py` `select_school_preset`）：先锁定全部非敏感 G1+G2（800 词），再从 G3–G5 按 `zipf − 0.012×GAI` 从高到低补足目标；小学 500/800 仍按 G1→G2 `grade_rank` 截取。修复 v1.39 中 `junior_core` 只取 G3 前 1,000、`senior_core` 完全不含 G5 的结构性偏差；`junior_core` 现含 G3 825 / G4 105 / G5 70，`senior_core` 含 G3 1,591 / G4 627 / G5 482。
- **11 档预设难度严格递增**：CJI 均值 34.56 → 35.58 → 36.69 → 37.03 → 37.49 → 39.29 → 39.46 → 40.22 → 41.42 → 41.86 → 43.81（均值与中位数均严格递增）；11 档全部达到目标词数、核心内容覆盖 100%、内容标记全部 `none`。
- **词性再修正 53 个**（`pos_extra.py` 的 `POS_OVERRIDES`）：39 个高频动词（`admit / advise / afford / assure / attend / beg / behold / belong / bless / bury / chase / depend / donate / earn / elect / excite / greet / inform / injure / insist / invite / invent / manage / mention / reduce / refuse / relax / remind / remove / repair / repeat / reveal / revise / select / solve / steal / suffer / warn / wrap`）与 14 个高频形容词（`calm / dead / exact / honest / loose / mad / narrow / rapid / rude / shy / solid / stupid / tight / wise`）。
- **新增 17 个原创课程话题多标签索引**（`curriculum_topics.py`、`scripts/build_topic_index_v140.py`、`data/cijie_word_topics.tsv`）：把现有 40 个细主题归并为自我与家庭、学校与学习、语言与传媒、饮食与健康、身体与运动、情感与品格、动物与植物、自然与天气、家居与生活、服饰与购物、出行与交通、时间与历法、科学·数学·技术、艺术与音乐、社会与职业、文化与历史、地理与场所；共 **4,589 条 word-topic、4,328 个词有标签（27.47%）**，支持多标签（如 `water → food_health + nature_weather`）。
- **新增 4 套原创 K12 原创探针**（`curriculum_probes.py`，方向性自检，非官方词表）：primary 225（G1–G5 100%，`primary_core` 94.22%）；junior 153（G1–G5 88.89%，`junior_core` 53.59%）；senior common 212（G1–G5 85.85%，`senior_core` 78.77%）；senior advanced 231（G1–G5 57.58%，`cet6_core` 57.58%，作为超高中核心的诚实边界）。
- **学段分布与双词库**：默认 **G1 400 / G2 400 / G3 1,624 / G4 1,750 / G5 2,377 / G6 3,702 / G7 5,500**；CJI 均值 59.43、GAI 均值 60.05；clean-room G1 400 / G2 400 / G3 1,560 / G4 1,700 / G5 2,365 / G6 3,721 / G7 5,607，CJI 均值 60.00；clean-room r=0.9991、MAD 0.69、阶段一致 94.39%、学段一致 96.92%。
- **核心内容与诊断刷新**：核心释义/例句 9,511 条（G1–G5 100%，G6 45.06%、G7 23.49%）；将 `second` 例句改为 7 词，使规则化 AI 预审 0 标记；`audit_core_content.py` 0 问题；`ai_editorial_review_v133.py` core 0 问题；`verify_provenance_v133.py` 8/8 PASS；GAI 边界 ±1 3,053 / ±2 6,132 / ±3 8,973，低确定 5,749（36.49%）；学习计划 G5 30 天/每日 20 → 600 新词/1,900 复习事件。
- **数据契约与测试**：`dist_data/cijie-1.40.0/`（lexicon 15,753 / clean 15,753 / core_content 9,511 / senses_phrases 649 / word_topics 4,589；`lexicon.jsonl` 每词新增 `topics` 字段）；新增 `tests/test_v43.py` 7 项，**298 项测试通过**（skipped 2）。
- **诚实边界**：G6/G7 核心仍为 45.06%/23.49%；学段层 CJI 均值 G2 37.31 仍略高于 G3 37.02（中位数 G1 32.7 / G2 34.5 / G3 37.2 严格递增，G3→G7 严格递增）；话题索引仅覆盖 27.47% 词条，功能词与通用词无话题标签；四套探针是原创方向性自检，不能宣称官方课标覆盖率；`primary_core` 仍有 13 个基础词（teens/ordinals 与 pork）不在 800 内，处于 G3–G5；junior/senior 探针覆盖率中等，`senior_advanced` 仅 57.58% 进入 CET6 预设，高阶学术词多在 G6/G7；课标数字仅作量级参考；AI 模拟与规则预审非真人；未做律师正式意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## [1.39.0] — 2026-12-24

### 课标量级扩至 11 档、G1/G2 儿童适龄词库重排与低龄词性再修正

- **新增原创「小学中段 3–4 年级」主题扩展词 229 个**（`src/cijie/child_extension_v139.py`）：覆盖食物、动物与自然、家居、学校、运动、艺术、衣物、社区、时间、日常等原创主题，全部 `content_flag=none`，全部通过 `child_suitability` 硬过滤，纳入儿童池 tier 2。
- **新增 122 个高频功能词进入儿童池最优先层**（`child_language.py` 的 `EARLY_FUNCTION_WORDS`，tier -1）：`the / of / to / and / can / should / this / that …` 等高频功能词不再被推到 G3，而是优先进入 G1，使低龄词表更贴近真实英语启蒙与小学起始阶段的词类结构。
- **关闭自动主题猜测进入低龄带**：`child_language.py` 中的自动主题猜测改为 `child_theme_diagnostic_only`（tier 3，仅诊断不参与 G1/G2 选词）；G1/G2 只取显式儿童清单与功能词。修复 v1.38 中 `alight / ballad / breadth / boiler` 等按主题规则误入 G2 的问题。
- **学段分布（默认库）**：**G1 400 / G2 400 / G3 1,630 / G4 1,758 / G5 2,365 / G6 3,701 / G7 5,499**；CJI 均值 59.41，GAI 均值 60.03；clean-room CJI 均值 59.98，r=0.9991、MAD 0.69、阶段一致 94.40%、学段一致 96.93%。
- **学段/课标量级预设扩至 11 档**（`grade_alignment.py` `SCHOOL_PRESETS`）：新增 `senior_compulsory` 2,100、`senior_selective` 3,100、`senior_elective` 4,200，并保留 `primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_basic` 3,000、`senior_core` 3,500、`cet4_core` 4,500、`cet6_core` 6,000；全部 11 档达到目标词数、核心内容覆盖 100%、内容标记全部 `none`。`reference` 字段仅标注已核实的课标量级参考（义教 2022 二级约 500 / 三级约 1,600 / 三级+约 1,800；高中 2017/2020 必修约 2,100 / 选择性必修约 3,100 / 选修提高约 4,200），不复制任何官方词表。
- **词性再修正 37 个**（`pos_extra.py` 追加 34 个 G1/G2 高频词 + 3 个边界词 `alight / incline / thence`；`pos_core_g1.py` 末尾覆盖 `only→adv`、`talk / watch→verb`；`autolabel.py` 让 `POS_OVERRIDES` 最高优先）：修复 `only / talk / watch / play / please / study / bare / brave / bright / cruel / polite / pretty / quiet / rough / sharp / dry / boil / blow / climb / dirty / loud` 等明显误标，以及 `alight / thence / incline` 被标为 noun 的边界问题。
- **诊断刷新**：`reports/v1.18/curriculum_alignment_v139.json`（ok=true，11 档全部达目标、核心 100%、无敏感标记；122 个功能词全部在 G1；G1/G2 自动主题猜测 0）；核心审计 9,511 条 0 问题；AI 编辑预审 core 0 问题；来源自检 8/8 PASS；GAI 边界 ±1 3,053 / ±2 6,142 / ±3 8,969，低确定 5,760（36.56%）；学习计划 G5 30 天/每日 20 → 600 新词/1,900 复习事件；迁移 436 词（2.77%），净变化 G3 −59、G4 +46、G5 +6、G6 +2、G7 +5。
- **数据契约与测试**：`dist_data/cijie-1.39.0/`（lexicon 15,753 / clean 15,753 / core_content 9,511 / senses_phrases 649）；新增 `tests/test_v42.py` 8 项，**291 项测试通过**（skipped 2）。
- **诚实边界**：G6/G7 核心内容仍为 45.04%/23.48%，未追求全量 100%；G1→G2→G3 的 CJI 均值梯度仍非严格递增（G2 37.40 > G3 36.96；中位数 G1 32.7 / G2 34.4 / G3 37.1 严格递增，G3→G7 严格递增）；11 档预设为原创可配置产品档，课标数字只作量级参考，不是官方词表；122 个功能词与 229 个扩展词为 AI 辅助整理 + AI 模拟审校，不是真人教师评定；未改 CGF-1.4 / GAI-1.2 公式与切点；AI 模拟非真人；未做律师正式意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## [1.38.0] — 2026-12-24

### G5 原创核心内容 100%、8 档预设核心覆盖 100%、同带由易到难与词性再修正

- **G5 核心内容补齐 219 条**（`core_content_v138.py`）：为 219 个 G5 缺失词撰写原创中文释义与原创英文例句；核心内容合计 **9,511 条**（+219），**G1–G5 全部 100%**，总覆盖 60.38%；`audit_core_content.py` 0 问题，AI 编辑预审 9,511 条 0 问题。
- **8 档预设全部实现核心内容 100%**：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_basic` 3,000、`senior_core` 3,500、`cet4_core` 4,500、`cet6_core` 6,000 全部达到目标词数，且每档 100% 有原创释义/例句。
- **预设排序修正**：`assign_grade_bands()` 同带内改为「非敏感优先 → level → GAI 从易到难」，`grade_rank=1` 表示该带内最应先学的词；修复此前同带内按 GAI 从难到易截取的问题。`senior_core` 新增 G4 词由高 GAI 改为低 GAI（如 explain、laughter、damage、outfit），不再优先选 hovel 等生僻词。
- **内容安全**：8 档预设全部排除 `high` / `medium` 内容标记词；`cet4_core` 与 `cet6_core` 的 `exclude_flags` 由空集改为 `{"high","medium"}`，预设输出 `content_flag_counts` 均为 `none`。
- **词性再修正 15 个**（`pos_extra.py`）：accurate/adequate/delicate/desolate/desperate/fortunate/immediate/ultimate/intimate/moderate/dual/oral→adj，climate/frigate→noun，heal→verb；重建后迁移仅 6 词（climate/frigate/intimate G5→G4，heal/oral G4→G5，dual G4→G6）。
- **学段分布**：G1 400 / G2 400 / G3 1,689 / G4 1,712 / **G5 2,359 / G6 3,699** / G7 5,494；CJI 均值 59.4，GAI 均值 60.02；clean-room CJI 均值 59.97，r=0.9991 / MAD 0.69 / 阶段一致 94.38% / 学段一致 96.95%。
- **诊断刷新**：GAI 边界 ±1 3,054（19.39%）、±2 6,143（39.00%）、±3 8,969（56.94%）；低确定 5,754（36.53%）；provenance 8/8 PASS；G5 学习计划 30 天/每日 20 词 → 600 新词/1,900 复习事件。
- **报告与数据契约**：`reports/v1.18/curriculum_alignment_v138.json`（ok=true）、`grade_migration_v137_to_v138.json`（changed_n=6）、`dist_data/cijie-1.38.0/`（lexicon 15,753 / clean 15,753 / core_content 9,511 / senses_phrases 649）；测试 **283 项通过**（skipped 2）。
- **诚实边界**：G6/G7 核心内容仍为 45.01%/23.41%，未追求全量 100%；G1→G2→G3 的 CJI 均值梯度仍非严格递增（G3 吸收 the/of/man 等高频功能词）；`grade_rank` 同带由易到难是排序口径修正，未改动 CGF-1.4/GAI-1.2 公式与切点；词性修正为规则表 + 人工复核式判断，不是真人逐词标注；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## [1.37.0] — 2026-12-24

### 学段证据地板、8 档课标量级预设、G1–G4 核心内容 100% 与词性修正

- **补充词证据地板**：`grade_alignment.py` 新增 `evidence_band_floor()`；`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6（大学基础）**，不再把 `quasar / zygote / gluon / alkene` 等 41 个词放进初中、124 个词放进高中；唯一儿童池豁免词为 `sunroom`（G2）。
- **学段再校准**：G1 400 / G2 400 / G3 1,689 / **G4 1,712 / G5 2,360 / G6 3,698** / G7 5,494；迁移审计 `grade_migration_v136_to_v137.json`：15,753 词中 **171 词（1.09%）**变化（G4→G6 42、G5→G6 124、G4→G5 3、G3↔G4 各 1），净变化 G4 −45、G5 −121、G6 +166。
- **8 档原创可配置学段量级预设**（`SCHOOL_PRESETS`，非官方课标词表）：`primary_basic` 500（G1 400+G2 100）、`primary_core` 800（G1 400+G2 400）、`junior_basic` 1,600、`junior_core` 1,800、`senior_basic` 3,000、`senior_core` 3,500、`cet4_core` 4,500、`cet6_core` 6,000；全部达到目标词数。
- **原创核心内容补齐 51 条**（`core_content_v137.py`）：G3 3 条（furnish / gallant / mallow）+ G4 48 条（aglow、angrily、inquire、wigwam 等），合计 **9,292 条**；**G1 100% / G2 100% / G3 100% / G4 100%**，G5 90.72%、G6 45.00%、G7 23.41%，总覆盖 58.99%；`audit_core_content.py` 0 问题。
- **词性修正 14 个**（`pos_extra.py`）：furnish→verb、cunning→adj、aglow→adj、bleat/clatter/jeer→verb，以及 abrade/demote/rehire/resize/retool→verb、costar/prefab/mynah→noun。
- **报告与诊断**：`curriculum_alignment_v137.json`（8 档预设画像、词性/主题 Top10、相邻档新增词难度、G3–G7 难度梯度、G1–G4 核心 100%、补充词地板审计）；`gai_boundary_v132.json` ±1 3,058 / ±2 6,150 / ±3 8,972；AI 编辑预审核心 9,292 条 0 问题；provenance 8/8 PASS；clean-room r=0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.95%；G1 400/G2 400/G3 1,623/G4 1,668/G5 2,342/G6 3,719/G7 5,601。
- **数据契约**：`dist_data/cijie-1.37.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 9,292 / senses_phrases 649）；测试 275 项通过（skipped 2）。
- **诚实边界**：补充词仍是短文本+强收缩的证据，抬至 G6 是保守默认，不等于其真实难度已被实测；v1.37 未重训 CGF/GAI 权重，仅加学段证据地板与 14 个词性修正；G1→G2→G3 的均值梯度非严格递增（G3 吸收 the/of/man 等高频功能词，G3 均值 36.53 低于 G2 39.52），G3–G7 梯度严格递增；G5–G7 核心内容覆盖仍为 90.72%/45.00%/23.41%；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## [1.36.0] — 2026-12-24

### G1/G2 均衡 400/400、儿童池扩至 800、学段校准与课标阶段适配

- **修复儿童词大小写匹配**：`child_language.py` 中 `Monday…Sunday`、`January…December` 等首字母大写词此前无法命中小写词条；统一小写后新增 19 个合资格词（另 1 个 `market` 仍在成人排除表，保持排除）。同时把 `adv` 纳入儿童可接受词性，修复 `up` 等常用副词。
- **新增原创「小学中段 3–4 年级」扩展词 107 个**（`src/cijie/child_extension_v136.py`，按食物/家居/身体/学校/运动/交通/社区/自然等原创主题分组），全部 `content_flag=none`、全部通过 `child_suitability` 硬过滤。儿童池达到 **800**（tier 0 246 / tier 1 273 / tier 2 281）。
- **AI 模拟教师预审**：3 位模拟教师对 126 个新入池词投票；首轮 `cycling / skiing / subway` 仅 1/3 支持 G2，已替换为 `shell / mail / lip`；复审 **126/126 通过**（88 票 3/3、38 票 2/3），结果 `reports/v1.18/ai_teacher_review_v136.json`（明确 synthetic，非真人）。
- **G1/G2 均衡分配**：`_child_selection` 改为候选池均分；G1=400、G2=400（v1.35 为 400/274）。tier 3 通用高频词仍不进低龄带。
- **词库分布**：G1 400 / G2 400 / G3 1,689 / G4 1,757 / G5 2,481 / G6 3,532 / G7 5,494；CJI 均值仍为 59.4。clean-room：G1 400 / G2 400 / G3 1,625 / G4 1,713 / G5 2,458 / G6 3,556 / G7 5,601；CJI 均值 59.97；r=0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.78%。
- **迁移审计**（`grade_migration_v135_to_v136.json`）：15,753 词中 **143 词（0.91%）**学段变化，净变化 G2 +126、G3 −94、G4 −13、G5 −12、G6 −1、G7 −6；G1/G2 内部互换 17 词。
- **核心原创内容补齐**：新增 `core_content_v136.py` 5 条（`badminton / hamburger / toothbrush / toothpaste / volleyball`），核心释义例句 **9,241 条**（+5），总覆盖 **58.66%**；G1 400/400=100%、G2 400/400=100%、G3 1,686/1,689=99.82%、G4 1,668/1,757=94.93%、G5 2,138/2,481=86.18%、G6 1,663/3,532=47.08%、G7 1,286/5,494=23.41%；`audit_core_content.py` 0 问题。另修复 v1.35 遗留的 18 个多词性词 `pos_secondary` 未随义项同步问题（多词性词 105→123）。
- **学段/课标阶段适配报告**（`reports/v1.18/curriculum_alignment_v136.json`）：`primary_core` 800 词 = G1 400 + G2 400，核心内容覆盖 100%；`junior_core` 1,800（覆盖 99.83%）、`senior_core` 3,500（97.63%）、`cet4_core` 4,500（96.89%）、`cet6_core` 6,000（94.62%）。这些是原创可配置预设，用于近似对标常见中国英语学习累计量，**不是官方课标词表，也不复制任何教材目录/单元词表**。
- **文档与测试**：新增 `scripts/curriculum_alignment_v136.py`、`scripts/ai_teacher_review_v136.py`、`scripts/export_data_contract_v136.py`、`tests/test_v39.py`；数据契约 `dist_data/cijie-1.36.0/`；**269 项测试通过**（skipped 2）。
- **诚实边界**：107 个扩展词是 AI 辅助整理 + AI 模拟教师预审的原创代理清单，不是真人教师评定或官方课标；G3–G7 核心内容覆盖仍为 99.82%/94.93%/86.18%/47.08%/23.41%；词频 1.4 的 1,010 个 medium 补充词、现代语料 53 篇/9,295 token、GAI 边界、高级词内控线、clean-room 精度、单一外部效标、AI 模拟非真人、未做律师意见/软著/商标等边界与 v1.35 相同；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。

## [1.35.0] — 2026-12-24

### 形态回退归零、65 篇原创语料、原创核心内容与义项短语扩容

- **21 篇新增原创现代说明文**：`mod_033`–`mod_053`（约 2,765 词，全部 ORIGINAL），逐词覆盖 v1.34 全部 **484 个形态回退词**（0 遗漏）。manifest 扩至 **65 篇、10,700 词**（12 篇短文 + 53 篇现代说明文），`corpus_manifest_audit.py`：65/65 eligible=true。
- **词频 1.4**：`scripts/build_frequency_profile_v135.py` 以 53 篇现代语料（9,295 token）重建；经验贝叶斯收缩保持 prior 2.0 / K=10,000。覆盖 **15,753/15,753=100%**：`own_profile 14,743 / own_modern_supplement 1,010`，**`morphological_backoff=0`、`missing=0`**；补充词 zipf **3.46–3.75**。全库不再有 low 置信词频（14,743 high + 1,010 medium）。
- **双词库重建**：默认 CJI 均值 **59.4**；阶段 S1 205 / S2 2,094 / S3 4,797 / S4 2,352 / S5 2,496 / S6 3,809；学段 **G1 400 / G2 274 / G3 1,783 / G4 1,770 / G5 2,493 / G6 3,533 / G7 5,500**。clean-room CJI 均值 59.97；r=0.9991、MAD 0.69、阶段一致 94.36%、学段一致 96.81%；IPA 全空。
- **迁移审计**（`frequency_migration_v135.json`）：旧 484 morph 全部转为 supplemental；全库阶段变化 **221（1.40%）**，主要 G7→G6 87、G6→G5 39、G5→G4 31；CJI 平均绝对变化 0.231。补充词相对 zipf=1.0 阶段敏感度 48.22%（中位 |ΔCJI| 12.2、最大 18.2）。
- **原创核心内容 +263 条**：新增 `src/cijie/core_content_v135.py`（G6 131 条，含 G2 `sunroom` 1 条，实际按学段同步）→ 核心释义例句 **9,236 条**，总覆盖 **58.62%**；G1 100% / G2 100% / G3 99.83% / G4 94.97% / G5 86.24% / G6 47.10% / G7 23.40%。`audit_core_content.py` 0 问题。
- **义项与短语 +104 条**：新增 `src/cijie/senses_phrases_v135.py`（22 个多义词 44 条义项，如 table/screen/check/note/state/treat；60 条常用短语）→ 义项 **280 条**、短语 **369 条**、合计 649 条。
- **诊断更新**：GAI 边界 ±1 内 3,061（19.43%）、±2 内 6,150（39.04%）、±3 内 8,972（56.95%）；AI 预审低确定（max p<0.8）5,763（36.58%）。`ai_editorial_review_v133.py` 核心 9,236 条 0 问题，义项/短语 649 条 41 条启发式提示（多为不规则屈折）。来源自检 8/8 PASS。
- **契约与文档**：`scripts/export_data_contract_v135.py` 导出 `dist_data/cijie-1.35.0/`（schema 仍 `cijie-data-contract-1.1`）；NOTICE、LEXICON、README、合规说明、软著材料、发布报告同步；新增 `tests/test_v38.py`，全量 **263 项测试通过**（skipped 2）。
- **诚实边界**：1,010 个现代补充词是短文本（多为单次出现）+ 强收缩的中等证据，不等同于大池实测；现代语料仅 53 篇/9,295 token；核心内容 G6/G7 覆盖 47.10%/23.40% 仍低；义项/短语仅 649 条；GAI ±2 内 39.04%；高级词内控线 94.96%（below_min 6）；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师正式意见/软著/商标；不能绝对保证“零法律风险”；默认版 IPA 仍来自 CMUdict/Misaki 转换（clean 版无 IPA）。

## [1.34.0] — 2026-12-24

### 零缺失词频 1.3、44 篇原创语料与全链路重估

- **9 篇原创现代说明文**：新增 `data/own_corpus/texts/mod_024.txt … mod_032.txt`（覆盖生物、化学/物理、数据/统计、公民生活、饮食、音乐艺术、工具交通、身体学习、健康设计），精准覆盖 v1.33 全部 262 个 missing 词（0 个未覆盖）并覆盖 42 个形态回退词。manifest 扩至 **44 篇、7,935 词**，`corpus_manifest_audit.py`：n_docs=44 / n_eligible=44 / eligible=true。
- **自有词频 1.3**：`scripts/build_frequency_profile_v134.py` 改为经验贝叶斯收缩——现代独有词不再被压到 zipf<1，而是 `MODERN_PRIOR_ZIPF=2.0`、`MODERN_SHRINK_K=10000.0`、`z=2.0+w·(zipf_modern−2.0)`（`w=N/(N+10000)`）。结果覆盖 **15,753/15,753=100%**：`own_profile 14,743 / own_modern_supplement 526 / own_morph_backoff 484`，`missing 0 / fallback_1 0`；补充词 zipf 3.26–3.50；框架标识 `CiJie-Original-Frequency-1.3`。
- **重建双词库**：默认词库与 clean-room 词库均重新生成并同步进 `src/cijie/data/`。默认：CJI 均值 **59.63**；阶段 S1 205/S2 2,094/S3 4,730/S4 2,363/S5 2,439/S6 3,922；学段 **G1 400 / G2 273 / G3 1,783 / G4 1,736 / G5 2,485 / G6 3,488 / G7 5,588**。clean-room：CJI 均值 60.2；r=0.9992、MAD 0.693、阶段一致 94.64%、学段一致 96.96%。
- **迁移与敏感性审计**：`frequency_migration_v134.json` 旧 262 missing 全部转实测，42 个旧 morph 转实测、484 仍 low；全库阶段变化 319（2.03%），主要 G7→G6 128、G6→G5 77。`fallback_sensitivity_v132.json`：supplemental 526 相对 1.0 阶段变化 55.13%（中位 |ΔCJI| 11.95），morph 484 为 29.34%（6.85）。`gai_boundary_v132.json`：±1 内 2,964、±2 内 5,990、±3 内 8,815；AI 编辑预审低确定（max p<0.8）5,610（35.61%）。
- **核心内容同步**：8,973 条原创释义例句随新学段重算覆盖：G3 1,780/1,783、G4 1,680/1,736、G5 2,151/2,485、G6 1,525/3,488、G7 1,164/5,588，总 56.96%；`audit_core_content.py` 0 问题；义项 236 条、短语 309 条；AI 编辑预审核心 0 问题（synthetic，非真人）。
- **契约与文档**：新增 `scripts/export_data_contract_v134.py`，导出 `dist_data/cijie-1.34.0/`（schema 仍 `cijie-data-contract-1.1`，lexicon_version 1.34.0）；`NOTICE`、`docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.34.md`、`docs/IP_REGISTRATION_PACK_v1.34.md`、`reports/v1.18/RELEASE_REPORT_v1.34.0.md` 同步；新增 `tests/test_v37.py`，全量 **257 项测试通过**（skipped 2）。
- **诚实边界**：484 个 morph 回退仍是低置信弱先验；526 个 modern supplement 是短文本实测+收缩（中置信），不等同于大池实测；32 篇现代语料仍小；G6/G7 内容覆盖 43.72%/20.83% 仍低；GAI ±2 内 38.0%；高级词内控线 94.96%（below_min 6）略低于 95%；clean-room 精度略低；外部效标仍仅 1 个；AI 模拟非真人；未做律师正式意见/软著/商标；不能绝对保证“零法律风险”；默认版 IPA 仍来自 CMUdict/Misaki 转换（clean 版无 IPA）。

## [1.33.0] — 2026-12-23

### 双版本词库、彻底移除 wordfreq、词频收缩先验、GAI 软概率与学习计划

- **clean-room 词库**：新增 `scripts/build_clean_lexicon_v133.py` 与 `data/cijie_lexicon_clean.tsv`（15,753 词，与默认版同词表；`ipa` 全空、`ipa_source=clean_room_none`，不含任何 CMU/Misaki 派生字符串）。CJI 相关 r=0.9992、平均绝对差 0.70、阶段一致率 94.64%、学段一致率 96.96%；P 维用拼写估计（可靠性 r=0.76），作为“零第三方音标依赖”发行版，默认版仍保留高精度 IPA。
- **wordfreq 彻底移除**：`benchmark.py` / `cli.py` / `reliability.py` / `audit_lexicon_deep.py` 中可选 `wordfreq` 导入与兼容路径全部删除；显式请求会报错。`verify_provenance_v133.py` 断言源码无 wordfreq 运行时导入。
- **词频 1.2（收缩先验）**：`build_frequency_profile_v133.py` 对 526 个形态回退词做 50% 收缩（`1 + 0.5×(raw−1)`）；相对回退 1.0 的阶段变化 50.95%→**29.28%**（154/526），中位 |ΔCJI| 11.55→**6.80**，最大 26.1→15.4。重建后学段：G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,378 / G6 3,445 / G7 5,746；CJI 均值 60.09。
- **GAI 软概率**：`grade_alignment.gai_level_posterior(gai, sigma=2.0)` 输出 L1–L7 概率（非负、和为 1）；GAI 边界诊断更新：±2 内 5,950 词（37.8%）、±1 内 2,967 词（18.8%）；软概率低确定（max p<0.8）5,583 词（35.4%）。
- **原创内容**：新增 `core_content_v133.py`（119 条）→ 核心释义例句 **8,973 条**（覆盖率 56.96%；G3 缺 3 / G4 缺 48 / G5 缺 227 / G6 缺 1,921 / G7 缺 4,581）；修正 `euphoria` 释义缺失；`audit_core_content.py` 0 问题，`ai_editorial_review_v133.py` 核心内容 0 问题（规则化 synthetic，非真人）。
- **学习计划**：新增 `cijie.study_plan`（`build_study_plan` / `select_plan_words`）与 `export_study_plan_v133.py`，原创 1/3/7/14/30 天间隔排程；G5 30 天×20 示例计划 600 新词、1,900 次复习事件。
- **治理与契约**：新增 `data/provenance_matrix.json`、`scripts/verify_provenance_v133.py`（8 项 PASS）、`docs/IP_REGISTRATION_PACK_v1.33.md`、`docs/COMPLIANCE_AND_CONTENT_v1.33.md`；数据契约升级 `cijie-data-contract-1.1`（新增 `lexicon_clean.jsonl` 与 `gai_level_posterior` 字段）；CI 增加来源与复审步骤；新增 `tests/test_v36.py`（8 项），全量 **250 项测试通过**。
- **诚实边界**：526 个形态回退词仍是弱先验、262 个 missing 仍占位；现代原创语料仅 23 篇；核心内容 G6/G7 覆盖仍低；GAI 边界密集；clean-room 版精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证“零法律风险”。

## [1.32.0] — 2026-12-23

### 证据分层、现代原创语料、内容扩容、GAI 余量与数据契约

- **CI 与基线自洽**：`.github/workflows/ci.yml` 删除 `wordfreq==3.1.1` 安装步骤，新增 clean-env 断言（未安装 wordfreq）；`scripts/check_baseline.py` 重写为自有词频路径（不再 import wordfreq），全部 24 项基线通过；CI 审计脚本切到 `audit_own_default_v132.py`。
- **自有词频 1.1**：新增 23 篇原创现代说明文（`data/own_corpus/texts/mod_001..023.txt`，约 2,835 词元）并写入 manifest；`scripts/build_frequency_profile_v132.py` 以公版聚合计数 + 现代原创语料为实测，另做保守形态回退；覆盖率 14,743→**15,491/15,753**，原 1,010 回退降至 **262 missing**（G6 60 / G7 202）。词库新增 `frequency_evidence` 与 `zipf_confidence` 两列（57→**60 列**）：`corpus_measured 14,743 / supplemental_corpus 222 / morphological_backoff 526 / missing 262`，对应 `high/medium/low/none`。
- **儿童池防弱先验误入**：重建时发现形态回退把 `goatfish/costar/motherboard` 等推入 G2，已在 `child_language.py` 规定非实测/补充词频不得用于 tier 2/3 儿童池准入；G2 恢复为 273 词且 G1/G2 原创内容 100%。
- **GAI 边界诊断**：`grade_alignment.py` 新增 `gai_margin` 列与 `gai_margin_lt_1/lt_2` 统计；`scripts/analyze_gai_boundary_v132.py` 量化 ±1/±2 分切点敏感性（6,033 词在 ±2 内、3,002 词在 ±1 内）。
- **回退敏感性**：`scripts/fallback_sensitivity_v132.py` 固定 IPA/标注只变 zipf：`morphological_backoff` 526 词中 268 词（50.95%）阶段相对 `zipf=1.0` 改变，中位 |ΔCJI| 11.55、最大 26.1；`supplemental_corpus` 222 词最大 |ΔCJI| 0.5；`fallback_1` 不变。明确 low-confidence 不是实测频率。
- **原创内容扩容**：新增 `core_content_v132.py` 420 条（G5 200 / G6 120 / G7 100）→ 核心内容 **8,855 条**（总覆盖 56.21%；G5 87.69%、G6 44.03%、G7 18.73%）；新增 `senses_phrases_v132.py` 104 条义项 + 109 条短语 → 义项 **236 条**（118 词）、短语 **309 条**；105 个多词性词全部 ≥2 义项。`audit_core_content.py` 0 问题，`export_core_content.py` 重导出。
- **审校队列与 AI 预审**：`scripts/review_queue_v132.py` 输出 15,753 词 P0–P3 风险分层队列（P0 内容敏感 93 + 低阶 4,221；P1 1,001；P2 484；P3 9,954）与规则化 AI 预审（8,855 条 0 标记，明确 synthetic，不修改 `review_status`）。
- **数据契约**：`scripts/export_data_contract_v132.py` 生成 `dist_data/cijie-1.32.0/`（`lexicon.jsonl`、`core_content.jsonl`、`senses_phrases.jsonl`、`schema.json`、`manifest.json`、`NOTICE`），`schema_version=cijie-data-contract-1.0`、`lexicon_version=1.32.0`，manifest 记录行数与 SHA-256。
- **版本与测试**：版本升至 1.32.0；新增 `tests/test_v35.py`（7 项），历史测试更新当前数据断言但保留 `own_default_v130/v131` 历史快照断言；全量 **242 项测试通过**。
- **诚实边界**：526 个形态回退是弱先验；262 个 missing 仍占位；23 篇现代语料仍小；6,033 词 GAI 在边界 ±2 分内；G6/G7 原创内容仍低；G3 缺 22、G4 缺 93、G5 缺 302、G6 缺 1,937、G7 缺 4,544；义项仅 118 词、短语 309；IPA 仍为 CMUdict/Misaki 转换（NOTICE 已声明）；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标；GitHub 旧不可达对象缓存不能保证物理清零。

## [1.31.0] — 2026-12-23

### 完全自有版权的合规收口：NOTICE、逐词词频来源、学段迁移、内容扩充与历史清理

- **NOTICE 与发行包**：新增仓库根目录 `NOTICE` 与 `src/cijie/NOTICE`（随 wheel/sdist 分发），集中声明代码 MIT、内容 `CiJie-Original-Content-1.0`、自有词频 `CiJie-Original-Frequency-1.0`、CMUdict BSD 风格致谢、Misaki Apache-2.0 与 Wang & Chen CC BY 4.0 聚合统计说明；`license-audit` 输出新增 `notice_present` 与 `zipf_sources`。
- **逐词透明度**：词库新增 `zipf_source` 列（57 列）：`own_profile` 14,743 词 / `fallback_1` 1,010 词（G6 98 / G7 912），下游可明确区分“自有语料实测”与“保守回退 1.0”，不再黑箱。
- **学段迁移**：新增 `scripts/grade_migration_v130.py` 与 `reports/v1.18/grade_migration_v129_to_v130.tsv`（5,176 词 old→new 学段对照，仅标签、不含旧词频数值），供旧资料/旧预设复核。
- **原创内容扩容**：新增 G5 60 条 + G6 30 条 + G7 30 条 = **120 条原创释义/例句**（选自各学段高频缺内容词），核心内容 8,315→**8,435 条**；G5 覆盖 79.79%→**82.32%**、G6 40.77%→**41.66%**、G7 15.73%→**16.25%**，总覆盖 **53.55%**。义项 112→**132 条**（66 词）、短语 180→**200 条**。
- **复现脚本**：`data/own_corpus/own_pd_kids_ids_v129.txt`（419 个儿童池编号）与 `scripts/download_pd_corpus_v131.py`（把公版文本下载到仓库外目录、可 `--verify-sha` 比对，不下发原文）入库，补齐词频画像复现链路。
- **验证（全部 AI 模拟/内部，不是真人）**：锚点 ρ=0.9653、exact 0.7467、adjacent 0.9933（自有词频）；嵌套验证与 AI 模拟稳定性（教师 α 0.9378、ICC 0.9383；重测 ICC 0.9678）重跑并归档；学段预设按新词库重导出 5 套；G5/G7 资料样例包各 10 词质检通过。
- **Git 历史清理**：重写历史移除 `data/cijie_lexicon.tsv`、`src/cijie/data/cijie_lexicon.tsv`、`data/cijie_lexicon_mit.tsv`、`data/external/frequencywords_en_zipf.tsv` 的旧 blob；旧 Release（< v1.30）资产下架，仅保留 v1.30+ 干净资产（详见 `docs/HISTORY_PURGE_v1.31.md`）。
- **诚实边界**：1,010 个专业/现代词仍为回退值；公版语料时代偏差（5 个书面词落 S4）未消除；IPA 仍为 CMUdict/Misaki 转换结果（已补 NOTICE，但非自研全量 G2P）；外部效标仍只有一个；AI 模拟非真人；未做律师复核/软著/商标；GitHub 对已删除旧对象可能存在短期缓存，不能承诺“全网零残留”。

## [1.30.0] — 2026-12-23

### 默认词库切换为完全自有词频（CiJie-Original-Frequency-1.0），彻底摆脱 wordfreq

- **决策**：按「完全自己的、完全版权」目标，把 v1.29 的干净候选 profile 正式设为默认。默认词库 `data/cijie_lexicon.tsv` 与随包 `src/cijie/data/cijie_lexicon.tsv` 共 15,753 词，`zipf` 全部来自公版文本 + 原创语料自建词频（覆盖 93.59%，14,743 词；1,010 词回退 1.0）；与 v1.29 候选一致（SHA-256 `ACB34A95…`）。
- **摆脱 wordfreq**：`scripts/build_lexicon.py` 默认 `--zipf-map data/own_corpus/own_frequency_profile.tsv`，删除 wordfreq 回退分支；新增 `src/cijie/frequency.py`，让 benchmark / autolabel-eval / validate --nested / diagnostics / calibrate-reliability 默认读取随包词库自有 zipf，不再因环境装有 wordfreq 而自动启用（仅显式 `use_wordfreq=True` 走兼容路径）；`pyproject.toml` 移除 `freq` 可选依赖；`provenance.py` 来源台账与第三方声明更新。
- **学段与内容**：新学段分布 G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,370 / G6 3,370 / G7 5,829；核心原创内容新增 `fireside`、`overcoat` 2 条 G2 原创释义/例句 → **8,315 条**，G1/G2 100% 覆盖；按新学段覆盖 G3 99.83% / G4 97.22% / G5 79.79% / G6 40.77% / G7 15.73%（如实披露）。高阶检查集达标率 95.8%（5 个罕见书面词落回 S4）。
- **效标（如实保留）**：外部 L2 AoA 0.4382（95% CI 0.3971–0.4765）vs v1.29 wordfreq 基线 0.4678（Δ −0.0296）；新旧 CJI Spearman 0.9271，5,176 词学段变化。
- **审计与样例**：新增 `scripts/audit_own_default_v130.py` → `reports/v1.18/own_default_v130.json`；用新默认词库重生成 `reports/v1.18/materials_sample_v130_g2/`、`..._g6/` 样例包；新增 `docs/OWN_FREQUENCY_v1.30.md`、`reports/v1.18/RELEASE_REPORT_v1.30.0.md`、`tests/test_v33.py`；全量 **228 项测试通过**。
- **诚实边界**：音标仍主要来自 CMUdict / Misaki 转换结果（保留第三方声明）；公版语料缺现代生活词；AI 模拟验证、无真人数据、未做律师复核/软著/商标；Git 历史旧提交仍含 v1.29 及更早的 wordfreq 派生词库，对外发布请以 v1.30.0+ tag/Release 为准。

## [1.29.0] — 2026-12-23

### 自有公版词频 profile（Project Gutenberg + 原创语料，零第三方词频许可风险）

- **数据**：版权到期公版英文文本 977 本（通用 561 + 儿童/校园 416），原始 3,260 万词次；儿童题材权重 ×12 后 2.58 亿加权词次、218,891 词形；文本原件不入库，仅保留聚合计数与来源清单。
- **结果**：覆盖词库 **93.59%**（14,743/15,753）；外部 L2 AoA **0.4382**（95% CI 0.3971–0.4765，默认 0.4678，Δ −0.0296）；与默认 CJI Spearman 0.9271；5,176 词学段变化。
- **决策**：未达采用门槛（覆盖率≥95% 且效标不低于默认−0.01），**默认词库不切换**；干净候选入库 `data/cijie_lexicon_pd.tsv`，可用 `--zipf-map` 显式采用。详见 `docs/OWN_PD_FREQUENCY_v1.29.md`。
- **工程**：`scripts/build_lexicon.py` 支持 `--zipf-fallback` / `--zipf-source-label`，提供 `--zipf-map` 时不再导入 wordfreq；新增 `build_pd_corpus_frequency_v129.py`、`evaluate_pd_profile_v129.py`、`audit_lexicon_distribution_v129.py`。
- **P1/P2 补齐**：词库分布审计（`lexicon_distribution_audit_v129.json`）；义项/短语缺口量化（292 条、义项覆盖 0.36%）；G2/G6 资料生成端到端样例包质检通过；新增 `tests/test_v32.py`。

## [1.28.1] — 2026-12-23

### 撤回 MIT FrequencyWords profile（不切换默认词库）

- **决策**：不采用 MIT FrequencyWords 干净词频 profile；不引入任何新增第三方数据许可风险。默认词库 `data/cijie_lexicon.tsv` 保持不变。
- **撤回内容**：从仓库移出 `data/cijie_lexicon_mit.tsv` 与 `data/external/frequencywords_en_zipf.tsv`；报告 verdict 改为 `not_adopted_license_concern_withdrawn`；`docs/MIT_FREQUENCY_PROFILE_v1.28.md` 加注“不采用”。
- **保留内容**：评估脚本与评估报告作为审计记录；新增决策记录 `docs/DECISION_v1.28.1_MIT_PROFILE_NOT_ADOPTED.md`。

## [1.28.0] — 2026-12-23

### MIT FrequencyWords 干净词频 profile（摆脱 wordfreq 的新路径）

- **新发现**：用 MIT 许可的 FrequencyWords（166 万词形、7.35 亿词次）替换 wordfreq 派生 `zipf` 并完整重建 CGF-1.4 词库：覆盖 **99.87%**、与原 CJI Spearman **0.9783**、平均绝对变化 2.84 分；**外部 L2 AoA 效标从 0.4678 提升到 0.5214（95% CI 0.4835–0.5589）**——换干净数据后效标反而更好。
- **新增交付物**：`data/external/frequencywords_en_zipf.tsv`、`data/cijie_lexicon_mit.tsv`、`reports/v1.18/lexicon_mit_summary.json`、`reports/v1.18/mit_frequency_profile_v128.json`、`scripts/build_mit_frequency_map_v128.py`、`scripts/evaluate_mit_profile_v128.py`、`docs/MIT_FREQUENCY_PROFILE_v1.28.md`。
- **为何暂不切换默认**：3,549 个词学段变化，核心内容学段标签与 G5 130 条缺口需迁移；默认词库 `data/cijie_lexicon.tsv` 不变，MIT profile 作为候选 ready。
- **测试与版本**：新增 `tests/test_v31.py`；全量 **216 项测试通过**；版本 1.28.0，算法继续冻结 CGF-1.4。

## [1.27.0] — 2026-12-23

### wordfreq 退出实验、多评分者与 Bootstrap CI、G6/G7 主题包第二批

- **wordfreq 退出实验（未采用）**：新增 `scripts/clean_frequency_experiment_v127.py`、`docs/WORDFREQ_EXIT_PLAN_v1.27.md`。自有语料 + 本地 6 本公有领域小说（共 782,016 词次、27,791 词形，文本未入库）替换 `zipf`：覆盖 69.95%，与原 CJI Spearman 0.9367，但**外部 L2 AoA 效标从 0.4678 降到 0.3532**，判定 `not_adopted`；主词库 `zipf` 未替换，仍披露 wordfreq 许可待复核。
- **真人研究分析器升级**：`scripts/human_study_real_analyze.py` 支持 ≥2 名评分者，新增 `--bootstrap N` 百分位 95% CI（教师 α/ICC、学生 Pearson/ICC/SEM）。
- **扩大模拟演练（非真人）**：新增 `scripts/human_study_pilot_v127.py`：3 名模拟评分者 × 300 条、45 名模拟学生 × 200 词 × 4 周、200 次 Bootstrap；教师 ICC 0.8928 [0.8743, 0.9058]，学生重测 ICC 0.9763 [0.9549, 0.9867]；输出 `synthetic_pilot=true / is_real_data=false`。
- **G6/G7 主题包第二批**：新增 `core_content_g6_v127a.py`、`core_content_g7_v127a.py` 各 40 条；核心内容 8,233 → **8,313 条**，G6 560/3,431=16.32%、G7 560/5,129=10.92%、总覆盖 52.77%；审计 0 问题。
- **测试与版本**：新增 `tests/test_v30.py`；全量 **213 项测试通过**；版本 1.27.0，算法继续冻结 CGF-1.4。

## [1.26.0] — 2026-12-23

### 原创语料包落地、真人工具箱演练、G6/G7 主题迷你包

- **原创语料扩展包 12 篇落地**：新增 `scripts/build_original_corpus_pack_v126.py` 与 `data/own_corpus/texts/orig_001–012.txt`（12 篇独立原创英文短文，1,405 词）；`data/own_corpus/manifest.tsv` 写入 12 条 `ORIGINAL` 记录；`corpus_manifest_audit.py` 导出 `n_docs=12 / n_eligible=12 / eligible=true / issues=[]`。`build_own_corpus_zipf.py` 支持 `--manifest` / `--text-root`，纳入合规清单文本并记录 `manifest_docs_included=12`。
- **自有语料重建**：68,920 词次、10,526 词形、覆盖 8,391/15,753（**53.27%**）；`own_corpus_gate.py` 仍 `passed=false`、`minimum_usable_met=false`，主词库 `zipf` **未替换**。
- **真人研究工具箱端到端演练**：新增 `scripts/human_study_pilot_v126.py`，按真人同样的 CSV 字段生成模拟填写文件（教师 R1/R2 六维评分、45 人×100 词 4 周重测），再调用 `human_study_real_analyze.py` 的真实校验/统计函数；输出 `reports/v1.18/human_study_pilot_v126.json` 明确标注 `synthetic_pilot=true / is_real_data=false`。教师 ICC(2,1)=0.9029、重测总分 ICC=0.9602、SEM=3.66 分为模拟演练值，**不是真人研究**。
- **G6/G7 学科主题迷你包**：新增 `core_content_g6_v126a.py`、`core_content_g7_v126a.py` 各 20 条（科学/技术/社会议题）；核心内容由 8,193 扩至 **8,233 条**，G6 **520/3,431=15.16%**、G7 **520/5,129=10.14%**，总覆盖率 **52.26%**；审计 8,233 条 0 问题；已重新导出 `data/cijie_core_content.tsv`。
- **测试与版本**：新增 `tests/test_v29.py`，同步 `CORE_ENTRIES` 断言为 8,233；全量 **209 项测试通过**；版本 1.26.0，算法继续冻结 **CGF-1.4**。
- **诚实保留**：G6/G7 仍为稀疏覆盖；自有语料 6.89 万词次、距 1,000 万词次门槛极远；真人研究仍未实施（只有模板与模拟演练）；wordfreq 数据许可未清零；CGF-1.5 未采用；软著/商标/律师复核未提交；词库仍自动预标注。

## [1.25.0] — 2026-12-23

### G5 100%、G6/G7 各 500、语料清单审计、真人研究工具箱与多种子模拟

- **原创内容扩至 8,193 条（+953）**：新增 `core_content_g5_v125a–d.py`（G5 553 条，G5 **2,773/2,773 = 100%**）、`core_content_g6_v125a–b.py`（G6 200 条，G6 **500/3,431 = 14.57%**）、`core_content_g7_v125a–b.py`（G7 200 条，G7 **500/5,129 = 9.75%**）；G1–G5 全部 100%，总覆盖率 **52.01%**。审计 8,193 条 0 问题；已导出 `data/cijie_core_content.tsv`。
- **G6/G7 成本—收益评估**：新增 `docs/G6_G7_EXPANSION_EVAL_v1.25.md`；频率加权覆盖 G6 70.48%、G7 47.90%；剩余 G6 2,931 条、G7 4,629 条，暂以 500 条为阶段上限，不宣称全覆盖。
- **语料扩展包协议**：新增 `scripts/corpus_manifest_audit.py`、`data/own_corpus/manifest.tsv`（仅表头）、`docs/CORPUS_PACK_PROTOCOL.md`；许可白名单 `ORIGINAL/PUBLIC-DOMAIN/CC0-1.0/CC-BY-4.0`，拒绝教材/词典/试题/不明抓取；逐篇校验 SHA-256 与词数。当前 0 篇，`eligible=false`。
- **真人研究工具箱**：新增 `scripts/human_study_kit.py`、`scripts/human_study_real_analyze.py`、`docs/HUMAN_STUDY_KIT_v1.25.md`，并生成 `reports/v1.18/human_study_kit/`（300 条评分表、45 人重测模板、知情同意模板）；真实数据脚本会拒绝缺值、非法分值、评分者不足等。
- **多种子模拟复核**：新增 `scripts/ai_human_study_v125.py`；5 个种子下教师总分 ICC 0.9304–0.9476、单维最低 ICC 0.7438–0.7897、重测总分 ICC 0.9600–0.9785、SEM 5.15–7.38；全部 `synthetic=true`，不是真人研究。
- **自有语料**：重建为 66,796 词次、10,444 词形、覆盖 8,381/15,753（**53.20%**）；`own_corpus_gate.py` 仍 `passed=false`，主词库 `zipf` 未替换。
- **许可复核**：新增 `docs/LICENSE_REVIEW_v1.25.md`（6 个律师问题、A/B/C 三条路线、对外表述红线）；许可状态未清零，不构成法律意见。
- **测试与版本**：新增 `tests/test_v28.py`，全量 205 项测试通过；版本 1.25.0，算法版本保持 CGF-1.4。

## [1.24.0] — 2026-12-23

### G5 80% 覆盖、G6/G7 各 300 条、模拟真人研究 v2 与语料门槛

- **原创内容扩至 7,240 条（+805）**：新增 `core_content_g5_v124a–c.py`（G5 555 条，G5 **2,220/2,773 = 80.06%**）、`core_content_g6_v124a.py`（G6 100 条，G6 300/3,431 = 8.74%）、`core_content_g7_v124a.py`（G7 150 条，G7 300/5,129 = 5.85%）；G1–G4 保持 100%，总覆盖率 **45.96%**。`audit_core_content.py` 7,240 条 0 问题；已重新导出 `data/cijie_core_content.tsv`。
- **AI 模拟真人研究 v2**：新增 `scripts/ai_human_study_v124.py`。2 名 AI 模拟教师 × 300 条 × 6 维 rubric（语义、搭配、语法、学段适配、中立性、版权安全）双盲：总分 α=0.9300、ICC(2,1)=0.9305，六个维度 ICC 0.751–0.802；1 个 AI 模拟班 45 人 × 200 词 4 周无干预重测：总分 Pearson 0.9566、ICC 0.9570、题目 p 相关 0.8938、SEM 7.16 分。**全部为合成数据，不是真人研究**；同步给出真人复现协议（2 名教师、≥40 人班级、知情同意与匿名化）。
- **自有语料更新与发布门槛**：用 7,240 条原创内容重建语料，得 59,771 词次、9,357 词形、覆盖词库 7,463/15,753（**47.38%**）；新增 `scripts/own_corpus_gate.py`，按 1,000 万词次 / 10 万词形 / 95% 覆盖率检查，结果 `passed=false`，继续保留外部频率并标注来源，不得宣称完全脱离外部数据。
- **诚实保留的边界**：G6/G7 仍各仅 300 条（8.74%/5.85%）；G5 尚有 553 条缺口；自有语料规模远未达到替换门槛；wordfreq 数据许可仍待复核；CGF-1.4 继续冻结；模拟数据不能替代真人效度证据；软著/商标/律师复核均未提交。
- **测试与版本**：新增 `tests/test_v27.py`，全量测试通过；同步 `README`、`docs/LEXICON.md`、`docs/PROVENANCE.md`、`docs/CONTENT_PROVENANCE_LOG.md`、`docs/CONTENT_QUALITY_RUBRIC.md`；版本 1.24.0，算法版本保持 CGF-1.4。

## [1.23.0] — 2026-12-23

### G5 60% 覆盖、G6/G7 试点、影子模型与模拟真人验证

- **原创内容扩至 6,435 条（+1,011）**：新增 `core_content_g5_v123a–c.py`（G5 661 条，G5 1,665/2,773，**60.04%**）、`core_content_g6_v123a.py`（G6 200 条）、`core_content_g7_v123a.py`（G7 150 条）；G1–G4 保持 100%，总覆盖率 40.85%。`audit_core_content.py` 6,435 条 0 问题。
- **CGF-1.5 影子评估**：新增 `src/cijie/scoring_v15.py` 与 `scripts/cgf15_shadow.py`，P/O 合并、M 移出总分、X 权重升至 0.37；全库与 CGF-1.4 Spearman 0.9840，但外部 L2 AoA 从 0.4680 降到 0.4224，**不切换正式算法**（CGF-1.4 继续冻结），详见 `docs/CGF_1.5_SHADOW.md`。
- **自有语料词频基线**：新增 `scripts/build_own_corpus_zipf.py` 与 `data/own_corpus/`；53,522 词次、8,398 词形、覆盖词库 6,662/15,753（42.29%）。链路可用但规模不足，未替换主词库 wordfreq 数值，详见 `docs/OWN_CORPUS_ZIPF.md`。
- **AI 模拟真人验证**：新增 `scripts/ai_human_sim_v123.py`；2 名 AI 模拟教师 × 300 条双盲（α 0.5319、ICC 0.5469、相邻一致 100%）、200 词 × 80 人 4 周重测（总分 ICC 0.9792）、1200 人 × 60 题 2PL（b 恢复 r 0.9844、RMSE 0.1601）与 MH-DIF（3/3 检出、0 假阳性）。全部标注 `synthetic`，不是真人研究。
- **IP 登记材料包**：新增 `docs/IP_FILING_PACK_v1.23.md`（代码规模、软著材料、商标 9/41/42 类建议、律师复核问题单）；均未提交，不宣称已登记/已注册。
- **测试与版本**：新增 `tests/test_v26.py`，全量 198 项测试通过；`CHANGELOG`、`README`、`docs/LEXICON.md`、`docs/PROVENANCE.md`、`docs/CONTENT_QUALITY_RUBRIC.md` 同步；版本 1.23.0，算法版本保持 CGF-1.4。

## [1.22.0] — 2026-12-23

### 词族口径、G4 全量原创、G5 高频、元数据补强与效度诊断

- **词条/词族结构层**：新增 `src/cijie/entry_structure.py` 与词库列 `entry_type / word_family_id / family_method / family_size`；15,753 个词条归并为 13,482 个保守词族（base 13,200 / derived 2,324 / inflected 139 / proper_name 85 / abbreviation 5）；`lemma` 链接由 31 扩至 160。
- **原创内容扩至 5,424 条（+2,124）**：新增 `core_content_g4_v122a–e.py`（G4 剩余 1,324 条，G4 1,864/1,864 全覆盖）与 `core_content_g5_v122a–d.py`（G5 高频 800 条，G5 1,004/2,773，36.2%）。`audit_core_content.py` 5,424 条 0 问题。G6/G7 仍无原创释义，未宣称全库覆盖。
- **可审计元数据**：新增 `src/cijie/metadata_v122.py`，输出 `register_est/register_method/register_conf`、`themes/theme_method`、`opacity_est/opacity_method`；`register_est` 与 `opacity_est` 覆盖 100%，top 5,000 的 `themes` 非 general 39.0%；估计值不进入 CGF-1.4 校准，不覆盖原 `register/opacity`。
- **效度与算法诊断**：新增 `scripts/validity_v122.py`、`docs/ALGORITHM_DIAGNOSTICS_v1.22.md`；诊断锚点 150 词：VIF <5，P–O 0.849、C–X 0.822；消融 C −0.333 / X −0.207 / F −0.120，M 无增量；原始概率 ECE 0.180 → 校准 0.074；CJI vs zipf −0.666；外部 L2 AoA n=1,743，Spearman ≈0.47，G4/G5 轻微倒挂 0.12 年。
- **许可与边界**：新增 `docs/IP_AND_LICENSING_v1.22.md`、`docs/CEFR_CSE_CROSSWALK.md`、`docs/CONTENT_PROVENANCE_LOG.md`；修正 wordfreq 许可表述（代码 Apache-2.0，数据含 CC BY-SA 4.0 来源）；`build_lexicon.py` 新增 `--zipf-map` 支持自有语料词频。
- **测试与验证**：195 项通过；`tests/test_v25.py` 覆盖词族、元数据、G4/G5 覆盖与版本；AI 模拟教师盲评 α=0.8457 / ICC=0.8828 / 相邻命中 97.14%，儿童适龄 4.524 / 97.11%，Rasch vs CJI 0.9485（合成预验证，不是真人数据）。

## [1.21.0] — 2026-12-23

### 词性根治、G3 全量内容、义项/短语与屈折词族

- **词性修正第二批（122 词）**：新增 `src/cijie/pos_review_v121.py`，修复 `-y/-ery/-ent/-ant/-ing` 形态规则把名词误判为形容词/动词的问题：`assembly/butterfly/jelly/scenery/sergeant/eggplant/component/prevent/represent/setting/funding/wrestling/offspring/rally/accent` 等；已接入 `autolabel.py` 并在重建后落库。`pos_blank_count=0`，词性覆盖 100%。
- **原创核心内容扩至 3,300 条（+1,705）**：新增 `core_content_g3_v121a–d.py`（G3 剩余 1,104 词全部补齐）、`core_content_g4_v121.py`（300 条）、`core_content_g4_v121b.py`（100 条）、`core_content_g5_v121.py`（100 条）、`core_content_g5_v121b.py`（100 条）及 G2 `butterfly`。G1 400/400、G2 292/292、G3 1,864/1,864（100%）全覆盖；G4 540/1,864（29.0%）、G5 204/2,773（7.4%）；`audit_core_content.py` 3,300 条 0 问题。
- **义项与短语扩展**：新增 `senses_v121.py`（30 词 × 2 义项，60 条）与 `phrases_v121.py`（100 条）；义项 52→**112 条**，短语 80→**180 条**；导出 `data/cijie_senses_phrases.tsv` 292 条。
- **屈折词族层**：新增 `word_family.py`，以原创规则 + 常见例外表生成名词复数、动词三单/现在分词/过去式/过去分词、形容词比较级/最高级；只做可靠屈折，**不自动编造派生词族**。同步提供 `inflect_forms` 导出与测试。
- **次要词性自动补全**：`grade_alignment.py` 在 `POS_SECONDARY` 缺省时采用原创义项中的异于主词性的首个词性，`pos_secondary` 72→**100** 词。
- **重建与验证**：词库 15,753 词；G1 400 / G2 292 / G3 1,864 / G4 1,864 / G5 2,773 / G6 3,431 / G7 5,129；L1 456 / L2 939 / L3 1,043 / L4 1,981 / L5 2,763 / L6 3,439 / L7 5,132；191 项测试通过。
- **AI 模拟与外部效标重跑**：教师盲评 α=0.8457 / ICC=0.8828 / 相邻命中 97.14%；儿童适龄均分 4.524、适龄率 97.11%；Rasch vs CJI 0.9485；真实 L2 AoA 外部效标 Spearman 0.4678（95% CI 0.4277–0.5053），GAI 0.4742。
- **仍诚实保留**：G4 原创释义 29.0%、G5 7.4%、G6–G7 暂未覆盖；register 49.71%；theme 非 general 27.47%；派生词族未自动生成；语域/主题仍为启发式；AI 验证为合成预验证；外部效标为中等相关；不承诺绝对零法律风险。

## [1.20.0] — 2026-12-23

### 词性误标修复、原创内容与义项短语扩展

- **词性误标复核（G1–G4 高频词）**：新增 `src/cijie/pos_review_v120.py`，修复 `-y/-ent/-ant/-ing` 形态规则造成的高频误标：`president/attorney/valley/writing/learning/content` 等改回名词，`gay` 改回形容词，`according` 改为介词；覆盖 `parent/elephant`、`comedy/honey/jersey/jury`、`college/ministry/penny/puppy` 等 140 余词。重建后 `pos_blank_count=0`、`pos_coverage=1.0`。
- **原创核心内容扩至 1,595 条**：新增 `core_content_g3_v120.py`（220 条 G3 高频词）、`core_content_g4_v120.py`（140 条 G4 高频词）及 G2 `tenant`；G1 400/400、G2 291/291 全覆盖，G3 760/1,864（40.8%），G4 140/1,859（7.5%）；`audit_core_content.py` 1,595 条 0 问题。
- **多义词与短语扩展**：新增 `senses_v120.py`（10 个常用词 × 2 义项，共 20 条）与 `phrases_v120.py`（50 条常用短语）；义项 32→52 条，短语 30→80 条；`data/cijie_senses_phrases.tsv` 导出 132 条。
- **重建与验证**：词库 15,753 词；G1 400 / G2 291 / G3 1,864 / G4 1,859 / G5 2,758 / G6 3,448 / G7 5,133；L1 456 / L2 939 / L3 1,043 / L4 1,976 / L5 2,748 / L6 3,455 / L7 5,136；186 项测试通过。
- **AI 模拟与外部效标重跑**：教师盲评 α=0.8320/ICC=0.8814/相邻命中 98.00%；G1/G2 691 词儿童适龄均分 4.529、适龄率 97.11%；Rasch 与 CJI 0.9536；真实 L2 AoA 外部效标 Spearman 0.4677（95% CI 0.4273–0.5053）。
- **仍诚实保留**：G3 原创释义 40.8%、G4 7.5%、G5–G7 近乎 0；G7 773 词为单一主词性；语域 49.71%；AI 验证为合成预验证；外部效标中等相关；不承诺绝对零法律风险。

## [1.19.0] — 2026-12-23

### 边界补齐（词性、安全标记、原创释义）

- **词性覆盖 100%**：新增 `src/cijie/pos_g7_curated.py`（773 词），为 G7 715 / G6 24 / G3 20 / G4 12 / G5 2 个原词性空值补单一主词性；`autolabel.py` 在 `EXTRA_POS` 后、形态后缀规则前应用。重建后 `pos_blank_count=0`、`pos_coverage=1.0`；受词性影响的自动具象度同步升至 99.71%。诚实边界：这 773 词是 AI 模拟人工核定的**单一主词性**，未覆盖次要词性。
- **敏感词扩展**：`maturity.py` 新增 high（`champagne/holocaust/genocide/massacre/pornography/brothel/intercourse` 等）与 medium（`cannonade/chloroform/crucifixion/cutthroat/guillotine/molest/blunderbuss/concubine/nightshade` 等）；重建后内容标记 none 15,660 / medium 50 / high 43，新增词均按最低学段地板落位（如 `champagne/holocaust`→G6/high、`intercourse`→G7/high）。
- **原创释义例句扩至 1,234 条**：新增 `core_content_v119.py`（7 条）与 `core_content_g3_v119.py`（120 条）；G1 400/400、G2 290/290 全覆盖，G3 覆盖 412→539/1,871（28.8%）。`scripts/audit_core_content.py` 1,234 条 0 问题。
- **重建与验证**：词库 15,753 词；G1 400 / G2 290 / G3 1,871 / G4 1,870 / G5 2,743 / G6 3,448 / G7 5,131；L1 456 / L2 934 / L3 1,055 / L4 1,985 / L5 2,734 / L6 3,455 / L7 5,134。深度审计无重复/非法字符/不规则词形探针失败；181 项测试通过。
- **仍诚实保留**：G3 原创释义 28.8%，G4–G7 近乎 0（缺词不编造）；register 49.71%；G7 单一主词性；AI 验证为合成预验证；外部效标为中等相关；不承诺绝对零法律风险。

## [1.18.1] — 2026-12-23

### 内容与验证收口

- **原创内容 QA**：新增 `scripts/audit_core_content.py`，检查 1,100 条原创释义/例句的词头出现、冠词搭配、敏感词示例、重复/空字段；修正 `bake`（a apple → an apple）、`ok`（okay → ok）、`beer`（改为成人限定中性例句）三处；输出 `reports/v1.18/core_content_audit.json`（issue_counts 为空）。
- **核心内容学段动态同步**：`core_content.py` 启动时用随包词库同步 `grade_band`，`export_core_content.py` 同样按词库导出；修复历史 G1 标签残留（如 `attack/battle→G4`、`beer→G5`）。
- **AI 模拟真人验证扩展**：`ai_validation.py` 新增 `simulate_child_review()`，用独立于 CJI/GAI/child_tier 的特征模拟 3 位儿童适龄审查员，对全部 G1/G2 共 683 词评分（1–5，≥4 视为适龄）；共识均分 4.522、适龄率 96.63%、23 词进入复核清单；输出 `ai_child_review.csv` 与 `ai_validation.json` 的 `child_appropriateness_review`。明确标注为合成预验证，不是真人评审。
- **测试**：181 项测试通过。

## [1.18.0] — 2026-12-23

### 新增与修复（儿童适龄、全库词性纠错、敏感词派生匹配、稳定难度层与学段预设）

- **儿童语义场层 CLS-1.0**：新增 `src/cijie/child_language.py`，含早阶核心词、儿童核心词、儿童主题、成人主题排除与显式成人概念排除。G1 400 词全部来自早阶/儿童核心池，补齐颜色、家庭、食物、动物、动作动词；`beer/access/debt/attack/battle/evil/career/market/region/growth` 不再进入 G1。G2 只从儿童池选词（本版 283 词），`child_tier=3` 通用高频词不再进入低龄带；儿童池不足时不兜底成人词。
- **全库词性纠错**：新增 `src/cijie/pos_review_v118.py`，修复 `children/grandchildren/abdomen/oxygen` 等名词、`awful/naive/pious/edible/usable/viable/liable/stable/golden/barren` 等形容词、`waive/lament/shoot/kill/attack` 等动词及 `-en` 结尾伪动词；补 8 个新增基础词词性；新增 72 条 `pos_secondary` 与 31 条高置信 `lemma` 映射（仅当目标词在词库内）。`autolabel.py` 将 `POS_FIXES` 置于 `CORE_G1_POS` 之前。
- **敏感词与派生匹配**：重写 `maturity.py`，存量 high/medium 词扩充并加入屈折/派生词干匹配；`cigarettes/smoking/killers/deaths/guns/wars/drugs` 等可识别；G1/G2 全部 `content_flag=none`。新增最低学段地板：medium→G4、high→G5，不再把所有敏感词堆入 G7。
- **GAI-1.2 稳定难度层**：固定 `LEVEL_CUTS=(32.0,37.0,43.5,50.0,57.0,68.0)` 生成 L1–L7 绝对层；新增 `select_school_preset()` 与 `SCHOOL_PRESETS`（primary 800 / junior 1800 / senior 3500 / CET4 4500 / CET6 6000）；新增 CLI `school-presets` 并导出 `reports/v1.18/school_presets/` 五套 TSV。旧固定配额模式保留为 `quotas=` 兼容入口。
- **词库扩至 15,753 词**：`part39.txt` 补 `cent/eraser/glasses/grandma/noodles/rainy/snowy/windy`。
- **原创核心内容扩至 1,100 条**：新增 `core_content_g1_v118.py`（197 条）与 `core_content_g2_v118.py`（217 条）；G1 400/400、G2 283/283 全部拥有原创中文释义与原创英文例句；其余为种子层，缺词不编造释义。
- **审计、验证与发布**：`audit_lexicon_deep.py` 增加 G1 敏感词/词性探针、`pos_review`、`levels`、`child_bands_eligible`；重跑 AI 模拟教师盲评与学生试测（`reports/v1.18/ai_validation/`，`synthetic_ai_validation` 标签）；重跑真实 L2 AoA 外部效标（`reports/v1.18/external_aoa/`）；新增 `tests/test_v22.py`，181 项测试通过；`pyproject.toml`、`CITATION.cff`、README、来源台账同步。

### 实测变化

- 词库 15,753 词；G1 400 / G2 283 / G3 1,874 / G4 1,873 / G5 2,743 / G6 3,257 / G7 5,323；L1 456 / L2 933 / L3 1,057 / L4 1,983 / L5 2,735 / L6 3,264 / L7 5,325。
- 覆盖率：IPA 100%、词性 95.09%、语域 49.71%、具象度 94.82%、主题非 general 27.47%；内容标记 none 15,672 / medium 42 / high 39。
- G1 400/400、G2 283/283 原创释义与例句全覆盖；G3 种子覆盖 22.0%。
- 外部效标：匹配 1,743/1,835（94.99%）；CJI vs L2 AoA Spearman 0.4666（95% CI 0.4268–0.5041），GAI 0.4734；方向自检 −0.8243。
- AI 模拟验证（非真人）：教师盲评 α 0.8324、ICC 0.8765、相邻学段命中 96.29%；学生试测 42 题 × 210 人收敛，Rasch 难度 vs CJI Spearman 0.9335。

### 已知边界

- 词库仍是自动辅助预标注版：POS 95.09%（773 词空值，主要是高阶词）、语域 49.71%、具象度 94.82%；G1/G2 已做规则化与儿童池专项治理，但不等同于 15,753 词逐词人工词典审校。
- G3–G7 绝大多数词仍无原创释义/例句（G3 22.0%，G4–G7 接近 0），不编造释义；后续可按同一格式扩充或由教师按合法来源补充。
- AI 模拟教师/学生为合成数据，不是真人外部效度；外部效标仍只是与 L2 AoA 的中等相关（0.4666），不是课程效度或考试难度。
- 115 个多主重音词、Misaki 与自研规则音标未逐词母语者听审；G2 283 词中仍可能有个别偏成人或抽象的边缘词，需真实教师复核。
- “零法律风险”不能由工程审计担保：许可链已尽量清晰（无 GPL/AGPL/NC/SA，未分发第三方原始词典/数据，保留署名），正式商发前仍需律师复核第三方许可原文。

## [1.17.0] — 2026-12-22

### 新增与修复（词库深审、G1 词性复核、词形还原收口；CGF-1.4 / GAI-1.1 公式不变）

- **词库扩容至 15,745 词**：`part37.txt` 补 339 个原缺失的基础/现代常用词（`go`、`ten`–`ninety`、序数、`creep/sting/stink`、`app/blog/girlfriend/favourite` 等）；`part38.txt` 补 94 个事实性名称与常用词（星期、月份、国籍/语言、国家/城市、节日、称谓缩写、`thanks/oh/ah` 等感叹词）。
- **G1 全量词性复核**：新增 `src/cijie/pos_core_g1.py`，按原创例句与首要义项核定 G1 400 词词性（修正 `ago/ahead/far/clean/cut/go` 等被误标为名词），并修正 106 个抽象名词的具象度；新增 `src/cijie/pos_supplement.py` 对 94 个补词与 38 个原低置信词显式核定词性，低置信且无词性样本清零。
- **原创核心内容扩至 678 条**：新增 `src/cijie/core_content_g1_plus.py`，使 G1 400/400 全部拥有原创中文释义与原创英文例句；`data/cijie_core_content.tsv` 重新导出。
- **词形还原修复**：`lemmatize.py` 补全大量不规则动词/过去分词、`lying/dying/tying/laid` 等映射，并支持规则 `-er/-est/-ier/-iest` 比较级/最高级；`lemma_id` 改为词条自身标识，不再盲目词干化（修复 `always→alway`、`abacus→abacu` 等 1,018 条错误）。
- **音标与音节**：新增 `syllable_count` / `phoneme_count` 两列；修正 `cod`（/kɑd/）与 `tv`（/ˌtiˈvi/）两家 CMU 展开/逐字母读法，加入构建期 `MANUAL_IPA_OVERRIDES`；IPA 覆盖 100%（CMU 14,601 + 拼写变体 37 + Misaki 1,055 + 本项目 52）。
- **主题覆盖**：新增 94 个事实性名称的精确主题覆盖，避免 `europe→rope` 等子串误判；主题覆盖 4,321/15,745（27.44%）。
- **深度审计**：新增 `scripts/audit_lexicon_deep.py` 与 `reports/v1.17/deep_audit.json`；G1 `missing_core_content=[]`、`pos_mismatch=[]`、`pos_unmapped=[]`；不规则词形探针 0 失败；高频 5k/10k 还原覆盖 90.42%/84.81%；115 个多主重音词透明披露。
- **发布物**：`reports/v1.17/RELEASE_REPORT.md`、`reports/v1.17/passages/`（18 篇原创文本）、`reports/v1.17/review_queue_g1_g4.tsv`（600 条）、`reports/v1.17/external_aoa_validation.json`；文档与测试同步。

### 实测变化

- 词库 15,745 词；阶段 S1 181 / S2 2,183 / S3 5,089 / S4 2,459 / S5 1,922 / S6 3,911；平均 CJI 58.77；GAI 均值 59.36。
- 学段 G1 400 / G2 800 / G3 1,100 / G4 1,800 / G5 2,400 / G6 3,500 / G7 5,745。
- 覆盖率：IPA 100%、词性 95.09%、语域 49.72%、具象度 94.82%、不透明性 1.98%；confidence 中 15,433 / 高 312。
- 原创核心 678 条（G1 400/400）；主题 general 11,424 + 41 个主题 4,321；18 篇原创文本；170 项测试全部通过。
- 外部效标（新词库重跑）：匹配 1,740/1,835（94.8%）；CJI vs L2 AoA Spearman 0.4690（95% CI 0.4286–0.5033），GAI 0.4758；方向自检 −0.8242。

### 已知边界

- 词库仍是自动辅助预标注版：POS 覆盖 95.09%、语域 49.72%、具象度 94.82%，G1 已专项核定但 G2–G7 未全量人工复核；主题覆盖 27.44% 仍是种子启发式，G2–G7 无全量原创释义。
- 115 个 CMU 多主重音词保留原始标注并在审计中披露；音标与词形仍为机器/规则预标注，未逐词母语者听审。
- 高频 5k/10k 未覆盖部分主要是有原则排除的人名/地名等专名、缩写、脏话、口语缩合；不代表“覆盖所有英文文本”。
- 外部效标只是与 L2 AoA 的方向性相关（0.4690），且 S6 均值较 S5 有 0.03 岁小幅回落；非课程效度、非教师盲评、非真实学生试测。
- “零法律风险”不能由工程审计担保：许可链已尽量清晰（无 GPL/AGPL/NC/SA，未分发第三方原始词典/数据，保留署名），正式商发前仍需律师复核第三方许可原文。

## [1.16.0] — 2026-12-22

### 新增

- **真实人类外部效标验证**：新增 `src/cijie/external_validation.py` 与 CLI `external-validation`；采用 Wang & Chen (2020) 中国英语学习者 L2 习得年龄/熟悉度常模（CC BY 4.0，1,835 词），仅输出聚合统计、不分发原始数据。匹配 1,714 词（93.4%）；L2 AoA 与 CJI Spearman 0.4859（95% CI 0.4479–0.5210），与 GAI 0.4921；AoA 与熟悉度 −0.8249 方向自检通过。报告明确这是方向性效标，不是课程效度。
- **自研 G2P 替代 eSpeak**：新增 `src/cijie/g2p.py`，构建期优先读取 Misaki 英语 gold/silver 词典（Apache-2.0），拼写变体/词缀/复合词与少量例外由本项目规则生成；词库 IPA 来源为 CMU 14,208、Misaki 1,054、本项目规则 50（43 形态 + 7 手写），**eSpeak 清零**，IPA 仍 100%。
- **G1 原创释义与例句全覆盖**：新增 `src/cijie/core_content_g1.py`（344 词原创中文释义 + 原创例句），合计 501 条原创核心内容，G1 400/400 全覆盖；`data/cijie_core_content.tsv` 同步。
- **原创分级短文/对话/听力脚本**：新增 `src/cijie/passages.py` 与 CLI `make-passages`；18 篇 G1–G6 原创文本（6 短文 + 6 对话 + 6 听力脚本），含原文、原创理解题/参考答案、词数、词库覆盖率与平均 CJI；不对应任何教材单元或课文。
- **主题覆盖扩展**：`themes.py` 扩至 41 个主题并增强派生/复合词启发式；词库主题覆盖 4,140/15,312（27.04%），并调整 `education` 优先级修复主题吸附。
- **G1–G4 定向复核队列**：`scripts/make_lexicon_review_queue.py` 新增 `--grade-bands`，生成 `reports/v1.16/review_queue_g1_g4.tsv`。
- **来源台账更新**：`provenance.py`、`docs/PROVENANCE.md`、`docs/LEXICON.md`、`docs/COPYRIGHT.md`、`docs/MATERIALS.md`、`docs/ALGORITHM.md` 同步为 Misaki/自研 G2P 与 CC BY 4.0 署名；新增 `docs/EXTERNAL_VALIDATION.md`。

### 实测变化

- 词库 15,312 词；阶段 S1 288 / S2 1,941 / S3 4,902 / S4 2,439 / S5 1,869 / S6 3,873；平均 CJI 58.92；GAI 均值 59.51。
- 主题：general 11,172 + 41 个主题 4,140；原创核心 501 条（G1 400/400）；原创文本 18 篇。
- IPA 100%（CMU 14,208 + Misaki 1,054 + 本项目 50）；词性 95.13%、语域 49.83%、具象度 95.01%。

### 已知边界

- 外部效标只验证与 L2 AoA 的方向一致性，不是中国课程标准效度、不是独立教师盲评，也不是真实学生试测；仍需按 `docs/VALIDATION_PROTOCOL.md` 做真人验证。
- 音标已去 eSpeak，但 Misaki 参考与自研规则仍是机器/规则预标注，未逐词人工听审。
- 501 条原创释义/例句覆盖 G1 全部与部分高频词，G2–G7 其余词不编造释义；主题覆盖 27.04%，仍是种子启发式；18 篇原创文本是样库而非无限生成器；G1–G4 队列不等于人工复核已完成。

## [1.15.0] — 2026-12-22

### 新增

- **框架 CiJie-2.1**：CGF-1.4 保持冻结；GAI-1.1、CGM-1.1 与 AI 模拟预验证层；包版本 1.15.0。
- **AI 模拟教师盲评与学生试测**：新增 `src/cijie/ai_validation.py` 与 CLI `ai-validation`；350 词 × 3 位合成评分者（α 0.8371、ICC 0.8908、相邻学段命中 96.6%），210 名合成学生 × 42 题 Rasch（收敛，与 CJI 排序相关 0.9511）。报告明确 `synthetic_ai_validation`、`external_validity=false`；不是真人外部效度。
- **词形还原与文本画像增强**：新增 `src/cijie/lemmatize.py`；`profile-text` 可把 `likes/running/children/went` 映射回词库原形，并输出 `lemmatized_tokens` / `n_lemmatized_tokens`。
- **内容安全默认**：新增 `src/cijie/maturity.py`；GAI-1.1 在排序时将 `content_flag=medium/high` 的词后置（32 high + 18 medium），不删除。
- **原创内容种子**：新增 `src/cijie/core_content.py`（157 个高频词中文释义+原创例句）与 `src/cijie/senses_phrases.py`（32 条多义项 + 30 条短语）；导出 `data/cijie_core_content.tsv`、`data/cijie_senses_phrases.tsv`。`materials.py` 自动填入原创释义/例句并记录覆盖数。
- **资料过滤**：`make-materials` 新增 `--exclude-flagged`、`--exclude-espeak`；`word_list.tsv` 新增 `lemma_id`、`content_flag`、`meaning_zh`、`example_original`、`sense_count` 列。
- **主题扩充**：`themes.py` 扩到 22 个主题，并加屈折/派生/复合词启发式；词库主题覆盖 216 → 2,194 词（14.3%）。
- **匿名作答数据闭环**：新增 `src/cijie/feedback.py` 与 CLI `feedback-report`；校验 `participant_id,item_id,correct`，拒绝疑似手机号/邮箱 ID，拟合 Rasch 并输出 `feedback_report.json` / `item_calibration.tsv`，不复制原始日志。
- **词库新增列**：`content_flag`、`lemma_id`；`data/cijie_lexicon.tsv` 与包内副本同步。
- **文档与测试**：新增 `docs/AI_VALIDATION.md`、`docs/DATA_LOOP.md`；新增 `tests/test_v20.py`；156 项测试通过。

### 已知边界

- AI 教师/学生均为合成数据，不能替代真人外部验证；核心内容种子仅 157 词，主题覆盖 14.3%，自动短文/对话/听力脚本仍未生成；eSpeak 音标仍需商用前核对。

## [1.14.0] — 2026-12-22

### 新增

- **整体框架 CiJie-2.0**：核心测量层 CGF-1.4 保持冻结，新增学段对齐层 **GAI-1.0** 与学习资料生成层 **CGM-1.0**；包版本 1.14.0。
- **GAI 学段对齐**：新增 `src/cijie/grade_alignment.py`，按 `GAI = 100 × (0.60×CJI/100 + 0.40×(1−ease))` 计算 0–100 学段适配指数，按 G1–G7 原创默认配额（400/800/1100/1800/2400/3500/5312）确定性分配；支持 `grade-map --quotas` 自定义配额。
- **中文母语迁移画像**：新增 `src/cijie/l2_profile.py`，输出 `l2_zh_load`（0–100，辅助列，不进入 CJI），覆盖 θ/ð、/v/、/ʒ/、/r/、/æ/、辅音丛、词尾辅音、长词与不规则拼写；无 IPA 时拼写估计并标记。
- **主题与文本画像**：新增 `src/cijie/themes.py`（原创轻量主题标签）与 `src/cijie/text_profile.py`（文本词元覆盖、阶段/学段占比、平均 CJI、新词列表）。
- **原创学习资料生成与质检**：新增 `src/cijie/materials.py`（CGM-1.0），生成 `word_list.tsv`、`word_cards.md`、`worksheet.md`、`answer_key.md`、`manifest.json`；所有模板/中文指令原创，不复制教材课文、单元标题、词典释义或第三方例句。
- **来源台账与许可审计**：新增 `src/cijie/provenance.py`、`docs/PROVENANCE.md`；新增 `license-audit` 命令，审计 `ipa_source`、`review_status`、学段分布与第三方声明。
- **许可改为可商用**：`LICENSE-DOCS.md` 改为 **CiJie Original Content License 1.0**（作者保留版权，允许含商业用途的使用并须署名；作者本人自用不受限制）；代码仍为 MIT；不再使用 CC BY-NC-SA 数据许可。
- **CLI 与文档**：新增 `grade-map`、`make-materials`、`profile-text`、`license-audit`；新增 `docs/GRADE_ALIGNMENT.md`、`docs/MATERIALS.md`；新增 `tests/test_v19.py`。
- **词库新增列**：`gai / gai_ease / gai_missing / grade_band / grade_band_zh / grade_band_en / grade_span / grade_rank / l2_zh_load / theme`。

### 已知边界

- G1–G7 配额与 GAI 为原创启发式，不是官方课标/教材对应；仍需教师盲评与学生数据校准。
- 词库复核状态不变：15,000 词 `auto_assisted_unreviewed`、312 词 `curated_overrides_unreviewed`；1,104 个 `espeak_ng_ipa` 为机器 G2P。商用许可覆盖原创内容，不等于自动完成内容审校或第三方条款审查。

## [1.13.0] — 2026-12-22

### 新增与修复

- **eSpeak 音标归一化修复**：`normalize_espeak_ipa()` 移入 `cijie.phonology` 并修复成音节辅音（`n̩/l̩/m̩` → `ən/əl/əm`）、喉塞音 `ʔ` 在成音节鼻音前还原为 `t`、`ɜ/ɚ` 保留 r 色彩等规则；如 *glutton* `glˈətən`、*rumba* `rˈəmbə`、*capybara* `kˌæpɪbˈɑrə`。1,104 个 `espeak_ng_ipa` 全部重新生成，结构审计仍为 0 缺失/0 非法字符/0 无元音。
- **高阶词语义标注层**：新增 `src/cijie/semantics_extra.py`，为 `part35/36` 的 312 个高阶词逐词整理具象度与语义不透明性（concreteness 1.5–3.5；opacity 0.45–0.85），并新增 `guess_opacity()`；`autolabel.auto_annotate()` 返回 `curated` 字段集合，使这些 curated 字段按 annotation 证据计，不再被当作低可靠性启发式。
- **X 维度缺失分项归一化**：`compute_X()` 不再把缺失的 opacity 当作 0 占位，而是只对实际提供的 register/pos/opacity 按权重归一化；修正了“未测量被误当成低难度”的模型偏差。基线自动模式随之改善：anchor auto ρ 0.8188→0.8387、holdout auto ρ 0.8547→0.8611。
- **词性补正**：修正 high-level *stalwart* → adj，以及复查发现的 *crumbly* → adj、*gosling* → noun、*ablate* → verb、*forecourt* → noun。
- **透明度**：词库新增 `review_status=curated_overrides_unreviewed`（312 词）与 `auto_assisted_unreviewed`（15,000 词）；新增 `opacity_coverage`、`curated_override_words` 摘要字段。
- **自动验收升级**：新增 `tests/test_v18.py`，断言 eSpeak 归一化、审计结构、312 个 curated 词、X 缺失分项归一化、高阶检查集 ≥99% 达标与 ≥94% S5/S6。

### 实测变化

- 词库 15,312 词；阶段分布 S1 288 / S2 1,941 / S3 4,903 / S4 2,438 / S5 1,871 / S6 3,871。
- 覆盖率：IPA 100.00%、词性 95.13%、语域 49.83%、具象度 95.01%、不透明性 2.04%（312 个高阶词）；平均 CJI 58.92。
- 高阶检查集：119/119 覆盖，105→118 达标（**99.16%**），S5/S6 占比 **94.96%**，平均 CJI 71.4；仅 *pariah* 62.8（S4）低于 S5。
- 熟词僻义/搭配检查集：50/50 覆盖，100% 不超过 S3，平均 CJI 30.59。
- 词库质检：0 错误、1 条警告（阶段分布不均衡）；133 项测试全部通过，基线检查全部通过（anchor auto ρ 0.8387、holdout auto ρ 0.8611）。

### 已知局限（诚实保留）

- 1,104 个 `espeak_ng_ipa` 与 37 个拼写变体音标仍是机器/规则生成，未逐词由母语者人工听审；本次修复了已知归一化缺陷，但不宣称达到词典级精校。
- curated 语义层只覆盖 312 个高阶词，其余 15,000 词仍以启发式为主；`register` 仍有约一半词保守弃权，`opacity` 仅在 312 个高阶词上提供。312 个 curated 词也只是 AI 辅助未复核（`curated_overrides_unreviewed`）。
- *pariah* 仍低于 S5 最低线（62.8 vs 64.8）；其词义偏“社会弃民/outcast”，在模型中是具体与抽象特征边界词，保留原值而不为达标强行改分。
- 词频仅来自 `wordfreq==3.1.1` 通用语料，学术语域词在通用语料中的频率可能被低估；模型边界仍是作者体系内的校准。

## [1.12.0] — 2026-12-22

### 新增与修复

- **IPA 补全到 100%**：保留 CMUdict 直接命中 14,171 词；对 `authorise/calibre/flavour` 等 37 个英式拼写词，用保守拼写归一化复用 CMU 音标并标记 `cmudict_spelling_variant`；其余 1,104 词用 `piper-tts` 内置 eSpeak NG 音素化器生成，标记 `espeak_ng_ipa`；原 177 个词缀近似合成不再使用（回退机制保留但计数为 0）。
- **音标审计**：新增 `scripts/audit_ipa.py` 与 `reports/v1.12/ipa_audit.json`；结构审计结果为缺 IPA 0、非法来源 0、非法字符 0、无元音 0。
- **高阶词词性复查**：修正 `part35/36` 中75 个被后缀规则误判的高阶词词性（如 arcane/daunting/inveterate→adj、rhapsody/lethargy→noun、exhort/daunt/flout→verb 等），通过 `pos_extra.py` 的 `POS_OVERRIDES` 覆盖。
- **高阶词语域人工归类**：新增 `src/cijie/register_extra.py`，为 312 个高阶词给出 formal（278）或 academic（34）语域，降低 X 维度因 `register` 空值而中性化造成的低估。
- **高阶检查集复验**：119 个高阶检查词覆盖率 100%，达标率 88.24%（v1.11 为 85.71%），S5/S6 占比 68.07%，平均 CJI 67.79；50 个熟词僻义/搭配词 100% 不超过 S3。
- **自动验收升级**：`tests/test_v17.py` 改为断言 IPA 覆盖率 100%、来源透明、审计无结构错误、高阶词词性/语域修正生效。

### 实测变化

- 词库 15,312 词；阶段分布 S1 320 / S2 1,741 / S3 4,949 / S4 3,014 / S5 2,565 / S6 2,723。
- 覆盖率：IPA 100.00%、词性 95.13%、语域 49.83%、具象度 95.00%；置信度 中 15,312 / 低 0；平均 CJI 57.97。
- 词库质检：0 错误、1 条警告（仅阶段分布不均衡）；128 项测试全部通过，基线检查全部通过。

### 已知局限

- 1,104 个 `espeak_ng_ipa` 音标由 G2P 生成，未逐词人工听审；eSpeak 的美式 pronunciation 与 CMU 在元音/重音记法上可能存在差异，只适合预标注。
- 高阶检查集仍有 14 个词低于原定严格阶段线（13 个学术词、1 个文学词），多数落在 S4 而非 S5，反映词频与语料证据下的边界差异，不是格式错误。
- 语域人工归类只覆盖 `part35/36` 高阶词，其余词仍以保守弃权为主；全部词条仍是 `auto_assisted_unreviewed`。

## [1.11.0] — 2026-12-22

### 新增与修复

- **P0 质量修复**：新增 `src/cijie/pos_extra.py`，为 1,481 个低置信度词补充原创人工词性归类，并在 `autolabel.guess_pos` 中接入；重建后低置信度词从 1,481 降至 **0**。
- **IPA 保守词缀合成**：对 CMUdict 未收录词，使用 22 条保守词缀规则合成近似音标，并以 `ipa_source=affix_composed_approx` 显式标注，绝不伪装成 CMU 发音；共补 177 词，IPA 覆盖率提升至 **93.70%**。
- **派生词抽查**：抽查 `part22` 派生词，修正 `accrual` 的词性误判（adj → noun）；其余 29 个抽查词通过。
- **P1 专八对齐检查集**：新增 `data/lexicon_src/part36.txt` 36 个高阶学术/文学词；新增 `data/validation/advanced_check.tsv`（119 个学术/文学词）与 `data/validation/polysemy_collocation.tsv`（50 个熟词僻义/搭配词），以及 `scripts/validate_advanced.py`。
- **P2 自动验收**：新增 `tests/test_v17.py`，把词库规模、词性覆盖、IPA 覆盖率、低置信度比例、高阶检查集和熟词僻义不过度升级固化为回归测试。

### 实测变化

- 词库 **15,312 词**；阶段分布 S1 320 / S2 1,741 / S3 4,970 / S4 3,001 / S5 2,496 / S6 2,784。
- 覆盖率：IPA 93.70%（CMU 14,171 + 保守词缀合成 177，缺 964）、词性 95.04%、语域 48.80%、具象度 94.92%；置信度 中 15,312 / 低 0；平均 CJI 58.00。
- 高阶检查集：119/119 命中（覆盖率 100%），87.4% 达到各自最低阶段，S5/S6 占比 63.03%，平均 CJI 68.09。
- 熟词僻义/搭配检查集：50/50 命中，100% 不超过 S3，平均 CJI 30.26。
- 词库质检：0 错误、965 条警告（964 条缺 IPA + 1 条阶段分布不均衡）；全部词条仍为 `auto_assisted_unreviewed`。
- 测试 126 项全部通过，基线检查全部通过。

### 已知局限

- 964 个低频/专业/派生词仍无可靠 IPA；177 个合成音标为近似值，只适合作为预标注，不宜直接作为词典级音标发布。
- 高阶检查集中 17 个词仍低于预期最低阶段（15 个学术词、2 个文学词，其中部分为相对高频词如 daunting、paradigm），说明 S5/S6 边界仍需结合义项/语料继续校准。
- 熟词僻义检查只验证“基础词条没有被整体推高”，不代表词条内多义项已全部覆盖；词库仍是 lemma 级，不是义项级词典。

## [1.10.0] — 2026-12-22

### 新增

- **高阶人文补漏包**：在 15,001 词基础上新增 `data/lexicon_src/part35.txt` 276 个高阶人文/学术抽象词（如 arbiter、bellicose、brevity、ebullient、fastidious、inexorable、perspicacious、proclivity、sagacious、serendipity、surreptitious、verisimilitude 等），重建 `data/cijie_lexicon.tsv` 与 `reports/lexicon_v1/summary.json`。
- **补漏验收**：内部 509 个专八/GRE 级高阶人文词抽样命中率从 46% 提升到 100%；该抽样不是官方专八词表，只用于验证“高阶人文词条缺口”已补上。
- **文档与元数据**：`docs/LEXICON.md`、`README.md` 更新到 15,276 词；版本号升至 1.10.0。

### 实测变化

- 15,276 词；阶段分布 S1 320 / S2 1,741 / S3 4,562 / S4 2,984 / S5 2,804 / S6 2,865（S6 增加 105 词）。
- 覆盖率：IPA 92.56%、词性 85.26%、语域 48.79%、具象度 85.14%；置信度 中 13,795 / 低 1,481；平均 CJI 58.52。
- 词库质检 0 错误、1,138 条警告（1,137 条缺 IPA + 1 条阶段分布不均衡）；全部词条仍为 `auto_assisted_unreviewed`。

### 已知局限

- 该包补的是高阶人文词条覆盖，不是官方专八词表；专八的词义辨析、搭配、翻译写作能力不能由词库覆盖直接推出。
- 1,137 个词缺 CMUdict IPA，1,481 个低置信度词；仍需按复核队列人工核对。

## [1.9.0] — 2026-12-22

### 新增

- **词库规模扩充到 15,001 词**：经“英语学习基石规模”评估，确定 15,000 词条为目标，在 8,276 词上新增 `data/lexicon_src/part22.txt` … `part34.txt`，含形态派生候选（剔除专名/品牌/非规范词）、分领域学术与专业词、基础功能词与英式拼写；跨文件重复候选 10,816 条已去重。重建 `data/cijie_lexicon.tsv` 与 `reports/lexicon_v1/summary.json`。
- **目标规模评估写入文档**：`docs/LEXICON.md` 新增“为什么选 1.5 万”一节，说明 15,000 词条约对应 7,000–9,000 个词族，覆盖 C1–C2/书面英语 98% 的核心范围；1.8 万–2 万更适合作为后续扩展包。
- **词性规则扩充**：`src/cijie/autolabel.py` 增加学术/学科/复合名词后缀（如 `-logy/-nomy/-metry/-ics/-ium/-craft/-field/-line` 等），抵消扩词带来的词性覆盖率下降。
- **测试**：`tests/test_v16.py` 将词库规模下界提高到 15,000 词，继续校验词性覆盖 ≥85% 与 800 条复核队列。

### 实测变化

- 15,001 词；阶段分布 S1 320 / S2 1,741 / S3 4,532 / S4 2,907 / S5 2,741 / S6 2,760（S6 从 663 词增至 2,760 词）。
- 覆盖率：IPA 92.67%、词性 85.3%、语域 48.78%、具象度 85.17%；置信度 中 13,553 / 低 1,448；平均 CJI 58.34。
- 词库质检 0 错误、1,100 条警告（1,099 条缺 IPA + 1 条阶段分布不均衡）；全部词条仍为 `auto_assisted_unreviewed`。

### 已知局限

- 词库以 headword/词条计数，不等于 word family 数；15,001 词条大致对应 7,000–9,000 个词族，不能对外宣称“1.5 万个词族”。
- 扩词带来 IPA/词性覆盖下降与 1,448 个低置信度词；1,099 个词无 CMUdict IPA。自动标注覆盖不等于正确率，仍需按复核队列人工核对。
- 1.8 万–2 万词的边际收益递减且复核成本高，本轮未采用；如需要应作为独立扩展包推进。

## [1.8.0] — 2026-12-22

### 新增

- **词库规模扩充到 8,276 词**：在 6,021 词上新增 `data/lexicon_src/part17.txt` … `part21.txt` 共 5,240 个原创增补词（职业、地理、科学、医学、法律、艺术、体育、军事、高阶动词与形容词等），跨文件候选去重 5,510 条；重建 `data/cijie_lexicon.tsv` 与 `reports/lexicon_v1/summary.json`。
- **复核队列扩展到 800 条**：`scripts/make_lexicon_review_queue.py` 默认 `--limit 800`，重生成 `reports/lexicon_v1/review_queue.tsv`。
- **测试**：`tests/test_v16.py` 改为校验 ≥8,000 词、词性覆盖 ≥85%、复核队列 800 条。

### 实测变化

- 8,276 词；阶段分布 S1 311 / S2 1,660 / S3 3,143 / S4 1,379 / S5 1,120 / S6 663（S6 从 361 词增至 663 词）。
- 覆盖率：IPA 98.3%、词性 87.2%、语域 47.6%、具象度 87.0%；置信度 中 7,544 / 低 732；平均 CJI 52.37。
- 词库质检 0 错误、144 条警告（143 条缺 IPA + 1 条阶段分布不均衡）；全部词条仍为 `auto_assisted_unreviewed`。

### 已知局限

- 扩充越高阶，语域保守弃权率越高（47.6%），缺 IPA 词增至 143 个；自动标注覆盖不等于正确率。
- 8,276 词仍不是英语全量词典，定位为常用与中高级学术核心词表；需按复核队列人工核对。

## [1.7.0] — 2026-12-22

### 新增

- **词库规模扩充到 6,021 词**：在 3,036 基础词上新增 `data/lexicon_src/part6.txt` … `part16.txt` 共 2,985 个原创增补词（日常主题词、进阶学术/科学/社会词汇），跨文件候选去重 2,997 条；重建 `data/cijie_lexicon.tsv` 与 `reports/lexicon_v1/summary.json`。
- **复核队列扩展到 600 条**：`scripts/make_lexicon_review_queue.py` 默认 `--limit 600`，重生成 `reports/lexicon_v1/review_queue.tsv`。
- **测试**：`tests/test_v16.py` 改为校验 ≥6,000 词、词性覆盖 ≥85%、复核队列 600 条。

### 实测变化

- 6,021 词；阶段分布 S1 309 / S2 1,564 / S3 2,238 / S4 876 / S5 673 / S6 361（S6 从 8 词增至 361 词）。
- 覆盖率：IPA 98.0%、词性 88.9%、语域 51.5%、具象度 88.5%；置信度 中 5,558 / 低 463；平均 CJI 49.91。
- 词库质检 0 错误、119 条警告（118 条缺 IPA + 1 条阶段分布不均衡）；全部词条仍为 `auto_assisted_unreviewed`。

### 已知局限

- 增补词未进入常见词词性白名单的比例较高，语域保守弃权率上升；118 个词缺 CMUdict IPA。
- 词库仍非全量英语词典，不覆盖全部学术词汇；仍需按复核队列人工核对。

## [1.6.0] — 2026-12-22

### 新增

- **常见词词性白名单** `src/cijie/pos_lexicon.py`：原创编排的常见功能词/形容词/动词/名词/数词/副词白名单，修正纯形态规则对高频不规则词的误判（如 `bed`、`garden`、`family`、`red`、`get`、`seven`）；词库词性覆盖 87.1% → **100%**，具象度覆盖 87.1% → **99.4%**。
- **人工复核队列**：`src/cijie/lexicon_review.py` 与 `scripts/make_lexicon_review_queue.py`，按置信度、词频、字段弃权、短词、易误判词尾、边界距离排序；生成 `reports/lexicon_v1/review_queue.tsv`（400 条，附原因）。
- **具象度启发式修正**：对 `-y/-em/-ice/-age/-ing/-or` 结尾名词降低默认具象度，锚点具象度 MAE 1.1467 → 1.0867。
- **测试**：`tests/test_v16.py` 新增 5 项，全套 115 → **120 项**。

### 词库 v1.1 实测变化

- 3,036 词；IPA 100%、词性 100%、语域 68.0%、具象度 99.4%；置信度全部「中」（证据覆盖率提升，不代表人工核对）。
- 阶段分布：S1 306 / S2 1,436 / S3 960 / S4 225 / S5 101 / S6 8；平均 CJI 41.6。
- 全部词条仍为 `review_status=auto_assisted_unreviewed`，需按复核队列逐词核对后才可标记人工复核。

### 已知局限

- 词性白名单只给单一首要词性；锚点自动词性 100% 为开发集拟合结果，不能当作独立验证。留出集自动精确 41.7%、相邻 86.7%。
- 语域仍保守弃权（覆盖 68.0%），`opacity` 仍留空；词库仍偏基础词，S6 仅 8 词。

## [1.5.0] — 2026-12-22

### 新增

- **原创轻量分级词库 v1**：`data/lexicon_src/part1.txt` … `part5.txt` 自拟候选词（3,036 个唯一小写英文词）→ `scripts/build_lexicon.py` 生成 `data/cijie_lexicon.tsv` 与 `reports/lexicon_v1/summary.json`；同步随包分发至 `src/cijie/data/cijie_lexicon.tsv`。字段含 IPA、词性、语域、具象度、zipf、阶段、CJI、Monte Carlo 区间、校准阶别概率、置信度、证据充分度与复核状态。选词完全原创，未引用教材/词典/大纲/商业词库。
- **分级词库质检**：`lexicon.validate_graded_lexicon` 与 CLI `check-graded-lexicon <path> [--json]`，校验必需列、重复词、字符、阶段、置信度、数值范围、词性/语域合法值；同时报告阶段/置信度/复核状态分布与不均衡警告。
- **文档**：新增 `docs/LEXICON.md`（规模、字段、覆盖率、已知局限、版权许可、复核路线）；`pyproject.toml` 新增 `lexicon` 可选依赖（`wordfreq==3.1.1`、`eng-to-ipa`）。
- **测试**：`tests/test_v15.py` 新增 5 项，全套 110 → **115 项**。

### 词库 v1 实测统计

- 3,036 词；IPA 覆盖 100%；自动词性 87.1%、语域 68.0%、具象度 87.1%；opacity 留空弃权。
- 阶段分布：S1 491 / S2 1,292 / S3 907 / S4 233 / S5 105 / S6 8；置信度：中 2,886、低 150、高 0。
- 全部词条 `review_status=auto_assisted_unreviewed`，`source=original_curated_v1`。

### 已知局限（词库 v1）

- 自动词性/语域/具象度为启发式候选，存在误判（如短词被默认名词、部分动词/名词混淆）；尚未逐词人工复核或外部评分者验证。
- 词库偏基础词，S6 仅 8 词；不是教材同步词表，也不是覆盖全学段的学术词库。

## [1.4.0] — 2026-12-22

### 新增

- **概率校准产品化**：`calibration.PROBABILITY_CALIBRATION`（锚点默认温度 2.0、均匀混合 0.15）与 `transform_stage_probabilities`；`estimate_uncertainty(..., calibrate_probabilities=True)` / `analyze_with_uncertainty(..., calibrate_probabilities=True)` 输出校准后 `stage_probability`、`probability_model="temperature_uniform_calibrated"`、`probability_calibration`，并保留 `stage_probability_raw`。CLI `score/batch --calibrate-probabilities`；批量新增 `stage_probability_raw`、`probability_model` 两列。默认仍保留原始 MC 概率。
- **影子结构实验**：`diagnostics.model_variant_analysis` 与 CLI `diagnostics` 的 `model_variants`，在同一冻结边界下对比完整六维、去 M 五维、P/O 合并、四维核心、去 P、去 O；含配对 Bootstrap CI/p。锚点：去 M 78.7%（ρ 0.968，Δ CI [−2.0,+2.0]pp）、P/O 合并 78.0%、四维核心 78.0%，不自动替换默认模型。
- **不确定性来源分解**：`diagnostics.uncertainty_attribution` 与 `score --decompose-uncertainty`，顺序分解 CJI 方差为输入测量误差 vs 权重/λ，并单独报告 bootstrap 边界下阶段翻转率；示例 `cat` 输入 74.4% / 权重λ 25.6%。
- **分组诊断与公平性**：`diagnostics.subgroup_diagnostics` 与 CLI `diagnostics` 的 `subgroup_fairness`，按阶段、词长、词频段分组（可选 mode）；最大差距仅统计 n≥5 的组。锚点：阶段 28.0pp、词长 25.8pp、词频段 10.8pp。
- **外部验证工具包**：`scripts/make_rating_sheets.py` 生成匿名评分表与协调者 `blind_key.csv`；`docs/EXTERNAL_VALIDATION_KIT.md`、`docs/PREREGISTRATION_TEMPLATE.md`、`examples/ratings_template.csv`、`examples/rasch_responses_template.csv`；`reports/v1.4/external_kit/` 为 150 词 3 评分者示例。
- **发布与工程元数据**：`CITATION.cff`、`CONTRIBUTING.md`、`pyproject.toml` 描述更新；`tests/test_v14.py` 新增 6 项测试，全套 104 → **110 项**；`reports/v1.4/` 新增诊断报告与 v1.4 评估报告。

### 变更/修复

- 算法版本 `CGF-1.3` → `CGF-1.4`；包版本 `1.3.0` → `1.4.0`；`reliability` / `simulation` 报告版本字段同步更新。
- `diagnostics.temperature_uniform_transform` 委托给 `calibration.transform_stage_probabilities`，避免概率变换逻辑双份实现。
- `score/batch` 保持未启用开关时的原始 MC 概率语义；启用校准不会改变 top-1 排序。
- 文档更新：`README.md`、`docs/ALGORITHM.md`、`docs/CALIBRATION.md`、`docs/VALIDATION_PROTOCOL.md`、`CHANGELOG.md`。

### 已知局限（v1.4 仍需诚实披露）

- 尚无独立评分者与真实学习者数据；影子模型与公平性差距均为 150 词作者锚点上的探索性结果，不能据此删维或宣称无偏。
- 默认校准参数（2.0 / 0.15）拟合自作者锚点；高 stakes 决策前需在独立数据上重新拟合。
- 分组差距（尤其 S4、5–6 字母与 ≥5 词频段）提示潜在难度偏差，需要外部大样本预分层复核。
- 不确定性分解依赖权重/λ 扰动先验（SD 0.15），是顺序方差分解而非唯一因果份额。
- GitHub 发布尚未完成：本机凭据管理器中的令牌请求 `api.github.com/user` 返回 401（已失效），且 `github.com:443` 连接超时；v1.4.0 已本地提交并打标签，待用户更新有效 PAT 后推送、创建仓库与 Release（Zenodo DOI 需 GitHub 仓库启用后才可申请）。

## [1.3.0] — 2026-12-22

### 新增

- **经验可靠性校准** `reliability.py`：`python -m cijie calibrate-reliability` 在 150 词原创锚点上用平方 Pearson 相关校准代理测量可靠性 → P 拼写 0.76、C 自动 0.46、X 自动 0.47（n=139）、M 无独立参照保留先验 0.40；自动词性覆盖 80.0%/覆盖内准确率 70.0%，自动语域覆盖 62.0%/覆盖内准确率 69.9%。X 自动可靠性改为按已提供子字段（语域 .60 / 词性 .25 / 不透明性 .15）加权合成。
- **保守弃权自动标注** `autolabel.py`：语域只在有词频证据时给出高置信判断（非拉丁长词低 zipf→academic、特定 7–8 字母中频段→school、高频短词→everyday），其余返回 `None`；覆盖率从 100% 降至 62%，覆盖内准确率从 40.0% 升至 69.9%，自动模式锚点精确 32.7%→40.0%、相邻 82.7%→78.0%，留出集自动精确 38.3%→45.0%、相邻 83.3%→86.7%。人工与无词频（含 IPA）主结果不变。
- **边界不确定性传播**：`validation.bootstrap_boundary_samples` 按阶段内重抽样重算中位数中点边界；`estimate_uncertainty(..., boundary_samples=...)` 将边界抽样纳入 `stage_probability`，并输出 `boundary_model`。
- **嵌套验证增强**：`nested_cross_validate` 新增合并 OOF 的配对 Bootstrap（nested vs fixed）；`repeated_nested_cv` 支持 `validate --nested --repeats N`。v1.3 实测 Δ精确 −5.3 pp，95% CI [−13.0, +1.3]、p=0.172；5 次重复：嵌套 76.1%±1.5% vs 对照 77.1%±0.8%。
- **维度结构与增量诊断** `diagnostics.py`：`dimension_correlations`（Spearman/Pearson 矩阵、VIF）、`ablation_analysis`（逐维删除 + 配对 Bootstrap CI/p）、`evaluate_stage_probabilities`（Brier/log loss/top-label ECE）。v1.3 锚点 VIF 全部 <5（Max P 4.48）；删除 F/C/X 显著下降（+12.0/+33.3/+20.7 pp，p<0.001），P/O/M 不显著（M Δ 0.0 pp, p=1.000）。
- **阶段概率校准**：`temperature_uniform_transform`、`fit_probability_calibrator`、`cross_validated_probability_calibration`（5 折折外温度缩放+均匀混合）。锚点原始概率过度自信（Brier 0.393 / ECE 0.195 / log loss 3.73），折外校准后 Brier 0.356 / ECE 0.080 / log loss 0.77，top-1 准确率保持 79.3%。
- **统计工具蒙特卡洛自证** `simulation.py` + `python -m cijie simulate`：Rasch 难度恢复 ρ=0.970、RMSE=0.291、SE 95% 覆盖 95.8%、Infit=1.000、分离信度 0.937；MH DIF 零效应目标题误报 0.0%（任意题 2.5%）、1.2 logit 目标题检出 100%；BT 95% CI 覆盖率 100%、RMSE=0.132；IRR ICC(2,1)=0.819、α=0.808。仅自证实现，不代表真实效度。
- **可安装包数据**：`data/anchor_lexicon.tsv`、`data/holdout_lexicon.tsv` 同步到 `src/cijie/data/` 并写入 `package-data`，`default_data_dir()` 安装后可用；新增数据副本一致性测试与异地加载测试。
- **CLI**：新增 `calibrate-reliability`、`diagnostics`、`simulate`；`benchmark` / `autolabel-eval` 新增 `--out`；`validate` 新增 `--repeats`。
- **报告与测试**：新增 `reports/v1.3/` 全量报告（基准/验证/可靠性/诊断/模拟/零标注与仅词频）；新增 `tests/test_v13.py`，全套测试 97 → **104 项**；CI 更新（见 worktree）。

### 变更/修复

- 算法版本 `CGF-1.2` → `CGF-1.3`；包版本 `1.2.0` → `1.3.0`。
- 自动/零标注模式的证据权重随经验可靠性更新：P 拼写 0.40→0.76、C 自动 0.35→0.46、X 自动 0.45→0.47（按子字段合成）。完整人工模式与无词频含 IPA 模式指标及冻结边界 `[29.6, 42.2, 56.0, 64.8, 72.7]` 不变。
- `diagnostics.dimension_correlations` 在缺词频时可自动退化到可用维度子集（≥3 维），完全共线时以 VIF=999 哨兵值披露。
- 修复 `scripts/check_baseline.py` 阈值（按 v1.3 自动模式新实测值留安全边际），新增自动语域覆盖率断言。
- 文档全面更新为 CGF-1.3：`README.md`、`docs/ALGORITHM.md`、`docs/CALIBRATION.md`、`docs/COPYRIGHT.md`、`docs/VALIDATION_PROTOCOL.md`。

### 已知局限（v1.3 仍需诚实披露）

- 参照标签由同一作者编写：经验可靠性是「作者体系内代理」，不是独立评分者信度；M 无独立参照保留 0.40。
- 维度并非正交（P–O 相关 0.849、C–X 0.822）；M 在当前锚点缺少可检出独立增量，保留它仅为形态学可解释性与后续检验。
- 默认 `stage_probability` 仍是未校准的 Monte Carlo 敏感性概率，系统性过度自信（ECE 0.195）；用于决策前应使用折外校准器或按自有数据重新拟合。
- 尚未收集独立评分者、真实学习者 Rasch 数据或外部常模；`simulate` 只验证工具实现与区间行为。
- 150 词规模下数据驱动权重的嵌套 CV 仍不优于先验权重；默认权重保持不变。
- GitHub 推送仍受本机令牌 401 与 `github.com` DNS 解析失败阻塞，仓库暂未推送到远端。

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
