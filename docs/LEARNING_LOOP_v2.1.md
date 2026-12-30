# 词阶 CiJie 学习闭环 v2.1 说明

> **v2.1.0 新增治理**：v2.1.0（2026-12-31）学习应用 7.1：增量层 learning_loop_v210.py + governance_v210.py；主词库 15,753 词、冻结主内容库、CGF-1.4 / GAI-1.2 与 5,600 内容词目 / 5,083 词族 / 267 个加速自学周不变；四层口径 5,600 / 5,083 / 5,858 / 5,341；新增五项治理：① 五层词汇能力目标 ability_tiers_v210（认读/听读/拼读/拼写/运用；CET-6 目标 5,600/5,320/5,040/5,040/4,480，规划目标非实测）；② CET 考试拓展候选包 exam_extension_v210（CET-4 400、CET-6 700 候选，来自主词库未入核心的 S4–S6 基础词，不计入核心；成人零基础先导包复用小学累计 780 内容词 / 922 词族等效，需成人化例句改写）；③ 真实证据状态看板 evidence_status_v210（真人复核 0、真实教师 0、真实学生 0、真实手机矩阵未验证、音频合规未落地、未成年人信息合规未完成、商标版权登记未完成）；④ 适龄/衔接/深度审查清单 review_checklists_v210（小学高 32 个 child_eligible=0 词待复核、84 词精简衔接包、首批 200 词深度队列、低龄读本 321/259/77/32 token 改写）；⑤ 对外词汇量说明书 volume_communication_v210（四层口径定义、建议话术、禁用话术）；状态键 cijie_learning_loop_v210_state_，兼容迁移 v2.0 及更早；学习应用审计 144/144、真实浏览器 E2E 20/20、项目健康 39/39；单文件 dist/cijie-learning-loop-v2.1.html（7,208,041 字节，SHA-256 0cb62c3b7b3384b2d1b395a5a344c447443bbf75d63c546f25559da0ffc6e9be），PWA dist/cijie-pwa-v2.1/（缓存 cijie-pwa-v2.1.0）；全部 synthetic=true / human_review=false，真实学生数据 0。

# 词阶 CiJie 学段课程学习闭环与 v2.1 治理（v2.1）

> 版本 `1.99.0`（2026-12-30）。全部内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false / real_student_data=false`；不是官方课标、官方考试大纲或标准化测评，不宣称提分或绝对零法律风险。主词库 15,753 词与冻结主内容库不变；本轮只升级学习端学段结构治理与应用呈现，不改写任何词条，不引入第三方词表或词频源。

## 0. v2.1 新增治理（学习应用 7.1，2026-12-31；v1.99 治理保留在下文）

- **三线目标 `three_line_targets_v200`**：按词族等效给出保底 / 标准 / 拓展三线并设 ±2% 容差：小学高 605/705/805（当前 769，standard_line）；初中 1,600/1,800/2,000（当前 1,933）；高中 2,100/3,100/4,000（当前 3,204；选修提高 3,791，距 4,000 差 209）；CET-4 4,000/4,100/4,300（当前 4,036，±2% 内）；CET-6 5,300/5,418/5,600（当前 5,341，±2% 内）。三年级起点默认出口 621，**84 词精简衔接包**后 705 达标（完整 150 词后 769）。
- **连续已会率诊断敏感性 `continuous_diagnostic_v200`**：8 个画像（0/40/50/学校基线/70/80/强自学/95%）；零起点总周数 604、学校基线 522、40% 已会率 538、95% 已会率 522。学校基线以下已会率不再用 60%/80% 硬分界，改为连续敏感性表；zero_prior 仍只在 CET-4（70 周）与 CET-6（102 周）延长。
- **年级—学期负荷矩阵 `grade_term_load_matrix_v200`**：18 教学周/学期，共 29 个学期。school_baseline 峰值 12.72 词/周、全部学期适配，高三下为复习学期；strong 峰值 9.39、全部适配；zero_prior 峰值 27.78，超限学期为高一上下、高二上下、高三上、大学第一/二学期、CET-6 第一/二/三学期。衔接可选 24 周（5.83 词/周，封顶 10）不占 522 周。
- **高学段内容深度补齐队列 `depth_priority_queue_v200`**：当前三层完整 456/5,600 = 8.1%；优先学段 CET-4 → CET-6 → 高中 → 初中，每学段下一批 50 词共 200 词（基础词优先 + Zipf 高频排序）；完成后预计 656 词 / 11.7%；距 30% 目标差 1,224 词、距 50% 差 2,344 词。队列只是编辑计划，不由程序自动编造义项/短语/用法。
- **低龄读本改写队列 `reader_rewrite_queue_v200`**：仅覆盖 primary_low / primary_mid / primary_high / bridge；裸覆盖率 65.2% / 80.0% / 90.6% / 91.9%，需改写 token 321 / 259 / 77 / 32（目标 95%）；按累计已知词改写读本，不通过增加 5,600 总量抬覆盖率。
- **K-12 与成人 CET 路径分离 `adult_path_v200`**：K-12 全路径 604 周；成人/大学生从 CET-4 进入，有高中基础按 CET-4 36 周 + CET-6 54 周 = **90 周**；完全零基础只考 CET 需 172 周（CET-4 70 + CET-6 102），不走小学低龄内容。
- **验证与产物**：应用新增六项治理表，payload 同步六字段；学习应用审计 **144/144**、真实浏览器 E2E **20/20**、项目健康 **39/39**；单文件 `dist/cijie-learning-loop-v2.1.html`（7,208,041 字节，SHA-256 `0cb62c3b7b3384b2d1b395a5a344c447443bbf75d63c546f25559da0ffc6e9be`），PWA `dist/cijie-pwa-v2.1/`（缓存 `cijie-pwa-v2.1.0`）；状态键 `cijie_learning_loop_v210_state_`。
- **边界**：不增删 5,600 词、不改主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库不变；未引入第三方词表/词频/语料；全部 `synthetic=true / human_review=false / real_student_data=false`；真实教师与学生数据仍为 0，不宣称提分或绝对零法律风险。


## 1. 八学段课程与四层口径

- 八学段内容词目：小学低 150 / 小学中 240 / 小学高 250 / 小初衔接 140 / 初中 1,020 / 高中 1,400 / 大学英语四级 CET-4 900 / 大学英语六级 CET-6 1,500 = **5,600 个内容词目**，**267 周**（每周 5 个学习日，加速自学周；不是学校学年周）。
- 四层口径：
  1. **内容词目**：累计 150→390→640→780→1,800→3,200→4,100→5,600；
  2. **词族**：按自有 `word_family_id` 归并派生词，累计 150→387→632→767→1,728→2,979→3,793→**5,083**；5,600 内容词目 = 5,083 词族（基础 5,005 + 派生 595，归并减少 517）；另有 78 个仅含派生词的词族按整词先学单列；
  3. **内容词目等效**：内容词目 + 按学段螺旋首次引入的功能词（累计 258），累计 **205→490→777→935→2,005→3,425→4,343→5,858**；
  4. **词族等效**：词族 + 功能词，累计 **205→487→769→922→1,933→3,204→4,036→5,341**，最接近官方“派生词不单列”口径。
- 课程走完 = 基础段 + 提升段，**课程走完 ≠ 学段达标**；10 条动态参考达标线按周计算首次到达周次与缺口，对外报告默认先显示词族等效、再并列内容词目等效。CET-4/CET-6 仅按 5,418 词大纲量级对照，未复制官方词表。

## 1.1 v1.99 新增：条件化排课、高三复习窗口、衔接多模式、读前必看分层、CET 目标线复习包与内容深度审计

- **条件化排课**：`conditional_schedule_v199` 把诊断画像与满负荷推荐周新词上限对齐。school_baseline 与 strong_self_learner 的 522 周校历成立；zero_prior 因 CET-4 900 词/36 周、CET-6 1,500 词/54 周超限，需延长到 **604 周（+82 周）**。CET-4 需 70 周、CET-6 需 102 周，不再强行塞进 522 周。
- **高中高三复习窗口**：`senior_exam_mode_v199` 将高中 108 周拆为前 90 周新学 + 后 18 周复习/测评/查漏。school_baseline 前 90 周总投入 9.2 词/周、strong 7.6 词/周，均低于满负荷上限 13.0；zero_prior 15.56 词/周超限，需按 108 周或压缩复习检查。
- **小初衔接 4 种实施方式**：`bridge_delivery_modes_v199` 对比 summer_18w（7.8 词/周，是小学高 3.5 词/周的 2.24 倍，仅作可选强化）、extended_24w（5.83 词/周，独立自学默认）、embedded_spread_junior（并入初中后合计 7.1 词/周，学校统一安排默认）、diagnostic_gap_only（只补诊断不会的衔接词）。
- **低龄读本支撑词分层**：`early_reader_pre_teach_v199` 将每周越级词拆成读前必看 `pre_teach_words`（小学低/中/高封顶 5/6/8 个）与随文提示 `hover_gloss_words`，其余不再并列要求记忆；早期裸覆盖率仍为 65.2/80.0/90.6/91.9%，读本简化改写列入后续内容迭代。
- **小学高 5 个后移词落地标记**：`primary_high_tier_application_v199` 在周计划中把 quite/whole/perhaps/rather/however 标为 `deferred_preview_words_v199`（只作认读示例、不要求拼写产出）；however 位于提升段周计划；产出核心 218 词（87.2%），认读/预学仅认读 32 词。
- **CET-4 / CET-6 目标线词族复习包（可选）**：`cet_optional_review_packs_v199` 提供 CET-4 111 组、CET-6 77 组双词目词族复习（建议 6/5 周），新增核心词 0，不扩大 5,600；严格词族缺口 103/70 如实保留。
- **5,600 词内容深度覆盖审计**：`course_depth_coverage_v199` 显示基础八字段完整率 100.0%，双义项 8.3%、双短语 4.4%、用法 44.7%、三层完整（义项+短语+用法）8.1%（456 词）；优先补齐学段为 CET-4、CET-6、高中、初中。
- **验证与产物**：学习应用审计 **137/137**、真实浏览器 E2E **19/19**、项目健康 **39/39**；单文件 `dist/cijie-learning-loop-v1.99.html`（7,040,449 字节，SHA-256 `29953f8581cc0705508679aa2b860ced48b02ae67be560d31712abca3f633164`），PWA `dist/cijie-pwa-v1.99/`（缓存 `cijie-pwa-v1.99.0`），状态键 `cijie_learning_loop_v199_state_` 兼容迁移 v1.98 及更早记录。

## 2. v1.96 学段结构治理的八项改造（v1.99 保留并继续生效；节奏/纯度/小学高按下文 v1.99 调整）

### 2.1 学段学习角色与带位纯度（不再把前序词当新词）

- 新增 `LEARNING_ROLE_POLICY_v196` 与四类学习角色：`first_time`（首次新学）、`enrichment`（高阶拓展）、`gap_fill`（前序补漏）、`review`（复现复习）。
- 词卡写入 `learning_role_v196`；选择结果返回 `learning_role_summary_v196`；学段行写入 `learning_role_counts_v196`、`learning_role_pct_v196`、`at_or_above_stage_band`、`stage_band_purity_pct`、`below_stage_band_count/pct`。
- 小学低 / 小学中 / 小学高 / 小初衔接四个学段均为 **100% first_time**。中后学段如实披露：
  - 初中：first_time 314 / enrichment 50 / gap_fill 656 / review 0，带位纯度 **35.7%**；
  - 高中：556 / 61 / 283 / 500，带位纯度 **44.1%**；
  - CET-4：280 / 0 / 267 / 353，带位纯度 **31.1%**；
  - CET-6：387 / 0 / 320 / 793，带位纯度 **25.8%**。
- 带位纯度低于 50% 的初中、高中、CET-4、CET-6 列入 `learning_role_policy_v196.low_purity_stages_below_50pct`；应用在学段详情展示角色构成，并按角色分层布置：首次新学全练，高阶拓展侧重认读与运用，前序补漏只做快速复习，复现复习优先间隔重复。
- 说明：本版不通过简单删词/搬词伪造高纯度，而是在课程词量不变的前提下显式标注“哪些是新词、哪些是巩固或补漏”，便于学校同步与自学者按真实角色安排时间。

### 2.2 三档可持续学习节奏（学校同步 / 自学标准 / 加速可选）

- `STAGE_SCHOOL_WEEKS_v196`：学校同步周 CET-4 由 36 周改为 **72 周**、CET-6 由 50 周改为 **108 周**（六三制与五四制一致），学校同步总周数 **630 周**。
- `compute_pathway_plan_v196` 支持三种模式，默认参数为 `standard_sustainable`：
  - **school_sync（学校同步，630 周）**：每周新词 3.9 / 9.5 / 10 / 10 / 12.5 / 13 / 13 / 14.8，均不高于完整学习日封顶下的建议新词数；
  - **standard_sustainable（自学标准可持续，466 周，默认）**：按每日封顶内的可持续节奏推进，路径模型校验通过；
  - **accelerated（加速，267 周，可选）**：仅在明确选择时启用，初中、CET-6 等学段会超过完整学习日建议值，应用如实提示，不把 267 周包装为默认推荐。
- `pacing_modes_v196` 同时披露 `recommended_weeks_for_full_cap`、`accelerated_speedup_ratio`、`full_peak_cap_utilization_pct`；`pathway_planner.sample_plans` 由 4 条扩为 **7 条**，新增 3 条标准可持续路径（466 / 427 / 338 周）。`load_simulation_v196` 保留简化与完整学习日两种场景及建议每周新词。

### 2.3 初中双轨出口：标准出口与拔高出口并列

- `junior_exit_dual_track_v196.standard_exit`：内容词 1,600 / 词族 1,539 / 内容词词目等效 1,805 / 词族等效 1,744，`meets_1600_* = true`，`meets_1800_family_equivalent = false`。
- 继续保留拔高出口 `enriched_exit`：1,800 / 1,728 / 2,005 / 1,933；新增 `standard_vs_enriched` 差值（内容词 +200、词族 +189、内容词目等效 +200、词族等效 +189）。
- 应用默认按标准出口展示“学段出口”，拔高出口标注为“进阶参考”，避免把拔高口径误读为所有学生默认要求。

### 2.4 CET 衔接复习包重定义：参考线附近，而非虚构全覆盖

- 现行课程内容词族等效已到 CET-4 4,036、CET-6 5,341；自有可入课池剩余仅 25 词。本版不虚构新词、不复制官方大纲词表，把原“达标补强包”改名为 **CET-4 衔接复习包（可选，参考线附近）** / **CET-6 衔接复习包（可选，参考线附近）**。
- 剔除 8 个边角/文学词：lizard、emerald、lavender、slit、calmness、darkly、fanciful、nameless。
- CET-4 包从 G4–G5 通用中频词选 **9** 个：creator、flavour、minimum、plateau、annoy、antique、curate、greed、risky；CET-6 包从 G6 中频词选 **8** 个：skillful、aviation、broadly、chronic、compose、contrive、disabled、enlist。
- 结果：CET-4 词族复习 111，补强后词族等效 **4,044**、剩余严格缺口 **103**；CET-6 词族复习 77，补强后 **5,348**、剩余缺口 **70**；`reference_line_positioning = near_reference_line_not_full_coverage`，并披露 `remaining_pool_count = 25` 与 `edge_words_excluded`。不再以“补强包达标”表述。

### 2.5 高中选修提高：50 周可持续节奏与双重口径

- 选修提高分支仍为 **647 词**，由 `additional_words=647`、`weeks=26`（加速）改为默认 `week_words=13.0`、`weeks=50`，另保留 `accelerated_week_words=25`、`accelerated_weeks=26` 与 `pacing_note`；不插入八学段线性主路径，也不作为 CET-4 前置。
- 四层口径：内容词目 3,847 / 词族 3,566 / 内容词目等效 4,072 / 词族等效 3,791；`delta_vs_4000_4200` 改为 `headword_equivalent_delta_vs_4000=72`、`family_equivalent_delta_vs_4000=-209`，并补 vs 4,200 差值。
- 新增 `benchmark_interpretation`：内容词目等效 `within_range`（4,000–4,200），词族等效 `below_range`（距 4,000 差 209），并明确“词族口径不宣称达标”。

### 2.6 主题与适龄审计字段

- `_theme_matrix_v196` 每个学段新增 `child_eligible_count`、`non_child_eligible_count/pct`、`non_child_eligible_examples[:12]`、`academic_or_formal_share_pct`、`audit_flags`。
- 审计规则：小学段 child-eligible 低于 95% 标记 `early_stage_child_eligible_below_95pct`；小学段学术/正式语体占比高于 2% 标记 `early_stage_academic_formal_above_2pct`；general 占比高于 55% 标记 `general_share_above_55pct`。
- 当前结果：小学高 child-eligible **87.2%**（32 个非适龄词，触发低于 95% 标记）；小学低/中/高触发学术正式语体标记；初中、高中、CET-4、CET-6 触发 general 占比超 55% 标记。加权 general/未标注占比保持 **60.4%**（词库原值 68.1%），规则初筛仍是 `synthetic=true / human_review=false`，不写回冻结词库。

### 2.7 可学内容与学段支撑内容（延续并保留）

- 功能词螺旋配额 **55/45/37/18/50/20/18/15**，累计 258 个，按周挂到 `weeks[].function_words`；441 条自有补充短语（高中 94 / CET-4 160 / CET-6 187）挂到 `weeks[].phrase_supplement`；课程包同步提供 `function_word_pack` 与 `phrase_supplement_pack`。
- 必学短语配额 1,000 条；词卡既有 **1,034** 条 + 自有补充 **441** 条 = 总可用去重 **1,475** 条。
- 拼写变体 30 组（池内移除 26 个）；词族段内基础先派生校正 44 处，35 个跨学段前瞻词族逐项提供 `anchor_preview`；三年级起点 150 词衔接补强包使用后 640 / 632 / 777 / 769；排序诊断八学段首周均不低于阶段均值。

### 2.8 产物、验证与兼容

- 单文件：`dist/cijie-learning-loop-v1.99.html`（7,040,449 字节，SHA-256 `29953f8581cc0705508679aa2b860ced48b02ae67be560d31712abca3f633164`）；PWA：`dist/cijie-pwa-v1.99/`，缓存 `cijie-pwa-v1.99.0`。
- 学习应用审计 **137/137**、桌面 Edge 无头真实浏览器 E2E **19/19**、历史守卫 187/187、项目健康 31/31；单文件与 PWA 不依赖网络和第三方资源，0 个随包音频，仅调用设备本地 `speechSynthesis`。
- 状态键前缀升级为 `cijie_learning_loop_v196_state_`；档案键保留 `cijie_learning_loop_v192_profiles`，兼容迁移 v1.95 及更早状态（`legacy_prefixes` 包含 v195–v185 等）。
- 全部新字段保持数据契约，`synthetic=true / human_review=false / real_student_data=false`；真实学生数据 0、真人教师评分 0。

## 3. 动态参考达标线与边界

- 10 条参考线仍为项目自研“量级参考”，不是官方课标：义教二级 605–805、三级 1,600、三级+基础 1,800、高中必修 2,100、选择性必修 3,000–3,200、CET-4 4,147、CET-6 5,418；课程累计内容词目等效 5,858、词族等效 5,341，CET-6 词族口径仍差 77。
- 主题适龄、带位纯度、学习角色、三档节奏、CET 衔接包与选修双重口径均为规则/算法生成的规划数据；真人教师双评、真实学生试点、真实手机浏览器矩阵、原创音频与律师意见仍未完成，不宣称提分或绝对零法律风险。