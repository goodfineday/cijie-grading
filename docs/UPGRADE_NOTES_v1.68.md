# 词阶 CiJie v1.68.0 升级说明

更新日期：2026-12-26
版本：v1.68.0（算法仍为冻结的 CGF-1.4 / GAI-1.2；不改分级模型与主词库 15,753 词）

## 1. 本轮目标与完成度

本轮针对上一轮自评中“内容深度仍不够、证据以规则代理为主、缺少给真人试点/伦理/校准/法律用的可执行材料”的不足，完成 **内容扩容、AI 模拟审校扩展、效度压力测试、真人试点与伦理材料、校准准入护栏、法律与合规材料更新** 五类工作。

| 项目 | v1.67.0 | v1.68.0 | 说明 |
|---|---:|---:|---|
| 核心原创内容 | 15,753 | 15,753 | 保持冻结；释义/例句/译文 100% 覆盖、重复 0 |
| 用法易错层 | 2,535 条 / 2,303 词 | **2,581 条 / 2,337 词** | 新增 54 条源条目，合并去重后净增 46 条、34 个新词 |
| 词频 top2000/3000/5000 用法覆盖率 | 92.00% / 72.77% / 45.62% | **93.55% / 73.87% / 46.28%** | top2000 内容词覆盖 93.88% |
| 义项 / 短语 | 1,452 / 1,843 = 3,295 | **1,452 / 1,843 = 3,295** | 本轮未硬凑数量；候选常见短语多已覆盖 |
| 原创分级短文 | 77（每学段 11） | **91（每学段 13）** | 新增 14 篇（G1–G7 各 2 篇），全部含原创译文与 2–4 道题 |
| 短文审计 | passed=true | **passed=true** | 91 篇共 7,843 词，专名单列后可识别率 99.58%，0 problem / 0 warning |
| 话题索引 | 9,166 行 / 8,744 词（55.51%） | 9,166 行 / 8,744 词（55.51%） | 本轮不扩张话题规则，保留 v1.67 结果 |
| 扩展 AI 模拟审校 | 80 条增量语义样本 | **500 条分层规则审校** | core 147 / usage 140 / sense 61 / phrase 61 / passage 91；`synthetic=true / human_review=false` |
| 效度压力测试 | 300 模拟学生 × 100 题 | **1,000 模拟学生 × 120 题** | 含缺失/随意作答/2PL 恢复/DIF/拟合/校准拒绝门槛演示 |
| AI 模拟审校留痕 | 21,660 条 | **21,720 条** | 全部 `pass_rubric`；仍为规则代理，不是真人审校 |
| 真人试点/伦理/校准材料 | 仅有原则说明 | **新增试点协议、监护同意/学生 assent 模板、伦理清单、校准准入政策** | 均为待执行模板，未冒充已实施 |
| 法律与合规材料 | v1.67 草稿 | **v1.68 更新** | 明确 AI 辅助作者身份边界；软著/商标/时间戳/公证/律师意见仍未办理 |

## 2. 内容升级明细

### 2.1 用法易错层：+54 条源条目（合并后 2,581 条 / 2,337 词）

- 新增版本化来源：`sources/v1.68/usage_new_01.txt`（54 条，8 字段：`word|pos|collocation|collocation_zh|l1_pitfall_zh|register|example_original|example_zh`；纯 TSV，不含注释行）。
- 新增 `scripts/export_usage_v168.py`：由 v1.67 导出器改造，`BATCH_DIRS` 纳入 `sources/v1.68`，与 v1.64–v1.67 批次幂等合并、校验去重。
- 导出结果：`base=1311 new_batches=1278 merged=2581 words=2337`；学段分布 G1 215 / G2 289 / G3 1,033 / G4 306 / G5 346 / G6 302 / G7 90。
- 说明：54 条源条目中部分落在已覆盖词/同键替换，因此净增 46 条、34 个新词；不宣称每个源条目都成为净新增。

### 2.2 分级短文扩至 91 篇（每学段 13 篇）

- 新增 `src/cijie/passages_v168.py`：14 篇原创短文/对话，篇目 ID：`g1_red_kite`、`g1_two_tea_cups`、`g2_weather_chart`、`g2_lunch_note`、`g3_shelf_map`、`g3_bean_tent`、`g4_battery_box`、`g4_quiet_hour`、`g5_bread_not_wasted`、`g5_creek_marker`、`g6_chatbot_wrong`、`g6_early_bus`、`g7_cool_roof`、`g7_headline_question`。
- 每篇含原创标题、主题、正文、中文译文与 2–4 道带答案理解题；全部为项目虚构场景，不对应任何教材单元、课文或角色。
- `scripts/passages_audit_v168.py` 结果：`passed=true`、`problems=[]`、`warnings=[]`；全库 91 篇共 **7,843 词**，专名单列 164 token 后词表可识别率 **99.58%**；新增 G1 两篇超学段词约 9.4% / 10.4%，新增 G2 两篇约 11.1% / 10.9%，每篇继续输出超学段词预教清单；5/8-gram 重复 11 条（多为任务说明短句，属提示性重复）。

### 2.3 义项/短语：不硬凑数量

- 对候选常见短语核查后发现现有 1,843 条已基本覆盖；多数高频单义词已有义项。因此本轮不新增义项/短语，避免为数量重复已有内容。3,295 条 = 1,452 义项 + 1,843 短语保持不变。

## 3. 证据与治理升级

### 3.1 500 条分层 AI 模拟规则审校（不是真人）

- `scripts/ai_human_sim_review_v168.py`：core 147（21×7）/ usage 140（20×7）/ sense 61 / phrase 61 / passage 91 共 500 条；固定种子可复现。
- 输出：`sources/v1.68/review_sample.json`、`review_rater_a.json`、`review_rater_b.json`、`reports/v1.18/ai_human_sim_review_v168.json`。
- 结果：总体均分 **4.9825**，pass≥4 **100%**，below4 **0**；all-5 rate 94%；8 维单元中适龄性非满分 24 个、译文非满分 6 个；两位规则代理精确一致率 **98.8%**，准确性二值 PABAK 1.0。
- 明确标注 `kind=rule_based_ai_simulated_expanded_review`、`synthetic=true`、`human_review=false`；规则代理只能排查结构/长度/词表/翻译对应，不能替代真人语义与教学适龄性审校。

### 3.2 1,000 名模拟学生 × 120 题效度压力测试

- 新增 `src/cijie/psychometrics_v168.py`：项目信息/测验信息、边际信度、题目/人拟合、带诊断的 2PL MML-EM、校准准入门槛 `calibration_gate`。
- `scripts/validity_stress_v168.py` 生成 1,000 名模拟学生 × 120 题作答计划，并注入 3% 随意作答（30 人，p=0.5）、5% 部分缺失（50 人，随机缺失 30%）、4 个 DIF 题（B 组 +1.0 logit），另做 20 次零 DIF 重复模拟。
- 结果：2PL 收敛（30 次迭代）；α=0.94；边际信度 0.9607；难度恢复 ρ=0.9929 / RMSE 0.2365；区分度恢复 ρ=0.8957 / RMSE 0.1628；CJI 与估计难度 ρ=0.9889；平均 item outfit 0.9593、misfit 0；DIF 检出 4/4、非注入误报 0、零 DIF 误报率 0.0213/题；person outfit 正常 0.9049 vs 随意作答 2.6328。
- `calibration_gate` 返回 `eligible=false`，明确拒绝原因：`data_origin_not_real`、`ethics_not_approved`、`guardian_consent_missing`、`human_review_missing`、`analysis_not_pre_registered`。**所有模拟数据一律不得进入正式校准。**
- 报告与脚本强制 `synthetic_demo / synthetic=true / human_data=false / real_evidence=false`；上述数值只证明管线与算法在受控模拟下可用，不是真人数据结论。

### 3.3 真人试点、伦理与校准材料（可执行模板，未实施）

- `docs/PILOT_PROTOCOL_v1.68.md`：真人双评 + 学生试测的研究问题、样本量、流程、匿名化、预注册分析计划、停止规则与时间表。
- `docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`：学校/机构同意、监护人知情同意、学生 assent、数据最小化与撤回机制模板（待律师与伦理审查）。
- `docs/HUMAN_REVIEW_KIT_v1.68.md` + `reports/v1.18/human_review_worksheet_v168.tsv`（500 行空白表）：真人教师双评工具包。
- `docs/CALIBRATION_POLICY_v1.68.md`：正式参数校准的准入条件、版本冻结、回滚、合成数据禁用与披露政策。

### 3.4 内容质量仪表与审校留痕

- `reports/v1.18/quality_audit_v168.json`：核心 15,753 + 用法 2,581 + 义项短语 3,295 全部含中文译文；0 失败、0 重复例句/译文、无占位符。
- `reports/v1.18/content_quality_v168.json`：用法覆盖率、句长、译文长度比异常提示、开头三元组模板化占比、短文主题/体裁多样性等确定性统计；详见 `docs/CONTENT_QUALITY_v1.68.md`。
- `reports/v1.18/content_review_ledger_v168.tsv`：21,720 条逐条规则留痕，全部 `pass_rubric`，`synthetic=true / human_review=false`。

## 4. 数据契约、学习包与版本

- 数据契约与学习包：`dist_data/cijie-1.68.0/`；11 档学段预设共 31,100 行，where `with_core=31,100 / with_sense=7,993 / with_phrase=5,828 / with_usage=19,302`（v1.67 为 19,071，+231）。
- 版本号同步：`src/cijie/__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 与 README/CHANGELOG/NOTICE 等统一为 **1.68.0**。
- 一键重建：`scripts/rebuild_v168.py`（默认全量；`--skip-dist` 为 CI 快速模式）。

## 5. 仍存在的边界与未完成事项（不粉饰）

- **没有真实学生作答数据，也没有真人教师双评**；500 条审校与 1,000×120 压力测试全部是 AI 模拟/规则代理，`human_review=false`。
- 真人体比、监护人同意、伦理批准、预注册、律师意见、软著、作品登记、商标、时间戳/公证、Zenodo DOI 均**尚未发生/未提交**。
- 核心 15,753 条自动辅助标注仍未逐条真人复核；15,753 词摊薄到 2,581 条用法仍非词典级覆盖；`junior_core` 留出探针覆盖 65.0% 短板未变。
- 跨词库/跨教材的具体对标仍属启发式预设，不是官方课标；不宣称绝对零法律风险。
- IPA 按用户决定暂不作为完全自有版权阻塞项，来源边界见 `PROVENANCE_v1.68.md`。