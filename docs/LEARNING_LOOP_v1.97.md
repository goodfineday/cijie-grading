# 词阶 CiJie 学段课程学习闭环与学段结构治理（v1.97）

> 版本 `1.97.0`（2026-12-30）。全部内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false / real_student_data=false`；不是官方课标、官方考试大纲或标准化测评，不宣称提分或绝对零法律风险。主词库 15,753 词与冻结主内容库不变；本轮只升级学习端学段结构治理与应用呈现，不改写任何词条，不引入第三方词表或词频源。

## 1. 八学段课程与四层口径

- 八学段内容词目：小学低 150 / 小学中 240 / 小学高 250 / 小初衔接 140 / 初中 1,020 / 高中 1,400 / 大学英语四级 CET-4 900 / 大学英语六级 CET-6 1,500 = **5,600 个内容词目**，**267 周**（每周 5 个学习日，加速自学周；不是学校学年周）。
- 四层口径：
  1. **内容词目**：累计 150→390→640→780→1,800→3,200→4,100→5,600；
  2. **词族**：按自有 `word_family_id` 归并派生词，累计 150→387→632→767→1,728→2,979→3,793→**5,083**；5,600 内容词目 = 5,083 词族（基础 5,005 + 派生 595，归并减少 517）；另有 78 个仅含派生词的词族按整词先学单列；
  3. **内容词目等效**：内容词目 + 按学段螺旋首次引入的功能词（累计 258），累计 **205→490→777→935→2,005→3,425→4,343→5,858**；
  4. **词族等效**：词族 + 功能词，累计 **205→487→769→922→1,933→3,204→4,036→5,341**，最接近官方“派生词不单列”口径。
- 课程走完 = 基础段 + 提升段，**课程走完 ≠ 学段达标**；10 条动态参考达标线按周计算首次到达周次与缺口，对外报告默认先显示词族等效、再并列内容词目等效。CET-4/CET-6 仅按 5,418 词大纲量级对照，未复制官方词表。

## 1.1 v1.97 新增：四本账、学年折算、适龄清理与主题多标签

- **学段结构四本账**：`stage_structure_report_v197` 把 5,600 课程覆盖词目拆为带位新增 **2,428（43.4%）**、前序补漏 **1,526**、循环复习 **1,646**；小学低/中/高/衔接 100% 带位新增；初中 364（35.7%）、高中 617（44.1%）、CET-4 280（31.1%）、CET-6 387（25.8%）均低于 KPI 目标（初中 60% / 高中 55% / CET-4 50% / CET-6 50%），列入 `stages_below_kpi`，并给出各学段带位新增缺口（248 / 153 / 170 / 363）与补漏/复习清单样本；不删词搬词伪造纯度，按真实学习角色分层安排。
- **学年口径折算与学校同步审计**：`calendar_normalization_v197` 把三档周数折算为学年：学校同步 630 周 = 17.5 学年（36 周/年），对比现实小学至大学英语约 14.5 年（522 周）多出 **108 周**，`exceeds_real_school_calendar=true`，建议名称“家庭同步复习节奏（非正式学校课时表）”；标准可持续 466 周 = 9.71 学年（48 周/年）/8.96 学年（52 周/年）；加速 267 周 = 7.42/5.56/5.13 学年。
- **小学高适龄性清理清单**：250 词中儿童适龄 218 词（**87.2%**），距 95% 目标至少替换 **20** 词；完整 32 词清单写入 `primary_high_cleanup_v197.words_for_review`（time、let、great、away、way、life、thing、miss、half、own、mind、course、part、end、last、voice、country、project、money、same、story、soon、matter、next、sure、full、quite、whole、almost、perhaps、rather、however），本版只出清单，不改冻结词库。
- **主题多标签初筛与 general 目标**：按自有规则最多补 3 个二级标签（初筛不写回词库）；初中多标签占 5.2%，general 仍占 58.2%（bridge 53.6%、高中 61.1%、CET-4 66.4%、CET-6 68.4%），标 `needs_manual_review`，目标 general ≤ 50%，待真人教研复核。
- 应用新增四个面板：学段结构四本账、学年口径折算与学校同步审计、小学高适龄性清理清单、主题多标签初筛与 general 目标；审计由 127 项增至 **131/131**，项目健康由 31 项增至 **35/35**。

## 2. v1.96 学段结构治理的八项改造（v1.97 保留并继续生效）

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

- 单文件：`dist/cijie-learning-loop-v1.97.html`（6,785,411 字节，SHA-256 `42000c163499b8721f5e06888ce7b9b455f495bb94135205ff0b5a8b0cadcb3b`）；PWA：`dist/cijie-pwa-v1.97/`，缓存 `cijie-pwa-v1.97.0`。
- 学习应用审计 **131/131**、桌面 Edge 无头真实浏览器 E2E **19/19**、历史守卫 187/187、项目健康 31/31；单文件与 PWA 不依赖网络和第三方资源，0 个随包音频，仅调用设备本地 `speechSynthesis`。
- 状态键前缀升级为 `cijie_learning_loop_v196_state_`；档案键保留 `cijie_learning_loop_v192_profiles`，兼容迁移 v1.95 及更早状态（`legacy_prefixes` 包含 v195–v185 等）。
- 全部新字段保持数据契约，`synthetic=true / human_review=false / real_student_data=false`；真实学生数据 0、真人教师评分 0。

## 3. 动态参考达标线与边界

- 10 条参考线仍为项目自研“量级参考”，不是官方课标：义教二级 605–805、三级 1,600、三级+基础 1,800、高中必修 2,100、选择性必修 3,000–3,200、CET-4 4,147、CET-6 5,418；课程累计内容词目等效 5,858、词族等效 5,341，CET-6 词族口径仍差 77。
- 主题适龄、带位纯度、学习角色、三档节奏、CET 衔接包与选修双重口径均为规则/算法生成的规划数据；真人教师双评、真实学生试点、真实手机浏览器矩阵、原创音频与律师意见仍未完成，不宣称提分或绝对零法律风险。