# 词阶 CiJie v1.67.0 升级说明

更新日期：2026-12-26
版本：v1.67.0（算法仍为冻结的 CGF-1.4 / GAI-1.2，本轮不改分级模型与主词库 15,753 词）

## 1. 本轮目标与完成度

针对上一轮诊断出的 P1 内容短板与工具链缺口，本轮完成“内容扩容 + 效度工具链补齐 + 登记材料准备”三类工作；仍未完成真人双评、真实学生数据、律师意见与登记提交。

| 项目 | v1.66.0 | v1.67.0 | 状态 |
|---|---:|---:|---|
| 核心原创内容（释义+例句+中文译文） | 15,753（8 条定点修订） | 15,753（保持，100% 含译文、重复 0） | 冻结不动 |
| 用法易错层 | 2,335 条 / 2,103 词 | **2,535 条 / 2,303 词** | +200 条，覆盖额外 200 个高频缺口词 |
| 词频 top2000 / 3000 / 5000 用法覆盖率 | 82.0% / 66.1% / 41.62% | **92.00% / 72.77% / 45.62%** | top2000 达 92% |
| 义项 / 短语 | 1,412 / 1,804 = 3,216 | **1,452 / 1,843 = 3,295** | +40 义项、+39 短语（净增 79） |
| 原创分级短文 | 63（每学段 9） | **77（每学段 11）** | +14 篇，全部含原创译文与 ≥2 道题 |
| 短文词表可识别率（专名单列） | 99.57% | **99.59%** | 77 篇 `passed=true`，0 warning |
| 话题索引 | 8,830 行 / 8,413 词（53.41%） | **9,166 行 / 8,744 词（55.51%）** | +331 词高精度补标，内容词覆盖 56.22% |
| 话题精确度回归样本 | 98 条 | **119 条**（新增 12 正例 + 9 负例） | 三项 100%，仍为 AI 模拟样本 |
| 语义金标准 | 120 条（v1.66 完整样本） | **新增 80 条增量样本双评** | 保守共识均分 4.994，2 条适龄性 4 分 |
| AI 模拟审校留痕 | 21,367 条 | **21,660 条** | 全部 `synthetic=true / human_review=false` |
| 效度工具链 | Rasch 1PL + 效标相关 | **新增 2PL MML-EM、Cronbach α、分半信度、MH-DIF；AI 模拟学生 300×100=30,000 条作答跑通** | 全部 `synthetic_demo`，非真人证据 |
| 登记与存证材料 | 法律草稿/律师简报 | **新增登记材料准备包（软著/作品登记/商标/时间戳/未成年人合规）、注册统计、874 文件哈希清单** | 均未提交或生效 |
| 独立留出探针 | 不变 | 不变 | `junior_core` 仍为 65.0% 短板，未粉饰 |

## 2. 内容升级明细

### 2.1 高频用法层 +200 条

- 新增版本化来源：`sources/v1.67/usage_new_01.txt`～`usage_new_04.txt`（各 50 条，含 word / pos / collocation / collocation_zh / l1_pitfall_zh / register / grade_band / example_original / example_zh）。
- 选取 top2000 中尚无用法提示的 200 个内容词（如 `accept`、`achieve`、`advice`、`avoid`、`balance` 等），全部原创搭配、汉语母语负迁移提示、语域标注、原创例句与中文译文。
- 新增 `scripts/export_usage_v167.py`：合并 v1.64–v1.67 源批次、幂等去重、严格校验（词头/屈折、字段、例句与译文一致性）。首次导出发现 `pen` 例句与既有 `with` 例句重复，已改写为 `She signed the card with a blue pen.` 后通过。
- 合并后 **2,535 条 / 2,303 词**；学段分布 G1 215 / G2 288 / G3 1,001 / G4 302 / G5 338 / G6 301 / G7 90。

### 2.2 义项/短语扩容（+79 条净增）

- 新增 `src/cijie/senses_phrases_v167.py`：40 条高频多义义项（如 `practice` 名词义、`range` 动词义、`scale` 名词义、`sign` 动词义、`character` 名词义、`encourage` 动词义、`function` 名词义）与 40 条动词/学术短语（如 `accuse of`、`apologize for`、`beware of`、`distinguish from`、`infer from`、`hinge on`、`in light of`、`on the threshold of`）。
- 接入 `senses_phrases.py` 同一去重注册流程；`scripts/export_senses_phrases_v167.py` 导出 **3,295 行 = 1,452 义项 + 1,843 短语**，全部含唯一中文译文（duplicate_zh=0，errors=0）。
- 学段分布 G1 266 / G2 386 / G3 584 / G4 653 / G5 646 / G6 607 / G7 153。

### 2.3 分级短文扩至 77 篇（每学段 11 篇）

- 新增 `src/cijie/passages_v167.py`：G1–G7 每学段新增 2 篇（passage / dialogue 两类），含原创标题、主题、正文、中文译文与 2 道带答案理解题；全部原创虚构，不改编教材角色或课文。
- 新增篇目 ID：`g1_puddle_frog`、`g1_two_cakes`、`g2_fresh_garden`、`g2_librarian_note`、`g3_paper_arch`、`g3_saturday_stall`、`g4_garden_plan`、`g4_bike_clinic`、`g5_solar_oven`、`g5_museum_guides`、`g6_route_survey`、`g6_pool_test`、`g7_ai_tutor_debate`、`g7_weekly_gazette`。
- `scripts/passages_audit_v167.py` 结果：`passed=true`，`problems=[]`，`warnings=[]`；全库 77 篇共 6,696 词，专名 144 token 单列后词表可识别率 **99.59%**；各学段平均词数 G1 54.8 / G2 64.9 / G3 74.2 / G4 82.4 / G5 92.4 / G6 103.2 / G7 136.9；超学段词占比 G1 19.69% / G2 11.97% / G3 3.86% / G4 3.75% / G5 1.62% / G6 0.93% / G7 0%；每篇输出 `above_grade_words` 及中文释义作为预教清单。

### 2.4 话题索引第三轮高精度补标（+331 词）

- 新增 `src/cijie/curriculum_topics_v167.py`：仅对前序规则未命中的词，使用人工整理的多字专业名词线索（动物/植物/医学/科学/法律商业/家居/服饰/交通/时间/艺术/文化/地理）。
- 匹配约束：2 字线索只允许整项或“线索+的/地/者/人”开头匹配，3 字及以上才子串；`geography_places` 仅整项或“地名+的/人/语/地区/省/市”匹配，避免“墨西哥卷饼 → 墨西哥”类误命中。期间移除歧义线索并修正 burrito/pasta/paella/paneer 等回归样本。
- 最终 `data/cijie_word_topics.tsv`：**9,166 行 / 8,744 词（覆盖 55.51%）**；内容词 15,511 个中 8,720 个有标签（56.22%）；多话题词 403。方法计数：untagged 7,009 / v1.40_theme 4,535 / v1.43_academic_suffix 1,858 / v1.64_meaning_cue 2,009 / v1.65_precision_override 11 / v1.67_semantic_cue 331。
- `scripts/topic_precision_audit_v167.py`：119 条金标准回归样本（72 主话题 / 21 负例 / 26 覆盖精确检查），主话题命中 100%、负例特异度 100%、覆盖精确检查 100%；全部 AI 模拟标注，`synthetic=true / human_review=false`，不是全库精确率估计。

## 3. 证据、效度与登记材料升级

### 3.1 80 条增量语义双评（AI 模拟，非真人）

- 样本构成：usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6；固定随机种子可复现。
- 两位确定性规则的 AI 模拟评分员独立评分（语义准确 vs 教学适龄/自然度），再取保守共识（min）。
- 共识均分 **4.994/5**，通过率 100%，2 条非满分（G7 两篇篇幅偏长，适龄性 4 分）；双评 320 单元精确一致率 **99.38%**，PABAK **0.9875**；普通二次加权 kappa 为 0.0 左右，原因是评分高度集中 5 分且仅 2 处分歧，报告同时给出 PABAK 并说明“病程率悖论”。
- 数据：`sources/v1.67/semantic_sample.json`、`rater_a.json`、`rater_b.json`、`data/cijie_semantic_gold_v167.tsv`、`reports/v1.18/semantic_audit_v167.json`。

### 3.2 真实效度分析管线补齐（2PL + 信度 + DIF）与 AI 模拟学生自检

- 新增 `src/cijie/psychometrics_v167.py`：
  - `fit_2pl_mml`：纯 Python 2PL 边际极大似然 EM（正态先验、分位求积节点、Laplace 标准误）；
  - `cronbach_alpha`、`split_half_reliability`；
  - `mantel_haenszel_dif`：按总分十分位分层的 MH 比值比、CMH 卡方与 ETS A/B/C 分类。
- 新增 `scripts/validity_sim_v167.py`：AI 模拟学生 300 人（A/B 组各 150）× `junior_core` 100 词 = **30,000 条作答**；明确 `data_origin=synthetic_demo`、`synthetic=true`、`human_data=false`、`real_evidence=false`，不得冒充真人。
- 自检结果：
  - Rasch 1PL 收敛，有效题项/被试 100/300，题项分离信度 0.9894，被试分离信度 0.9385；模拟机制下 ρ(Rasch, CJI)=0.9752（95% CI 0.9546–0.9832）；
  - 2PL MML-EM 收敛（23 次迭代），区分度均值 1.317（范围 0.508–2.636）；恢复模拟真值难度 ρ=0.9771、区分度 ρ=0.7828；
  - Cronbach α=0.9384；奇偶分半 Spearman-Brown=0.9412；
  - MH-DIF 对 3 个注入 +1.0 logit 组 B 优势的题项检出 3/3，非注入误报 1 个（`marriage`）；仅为管线灵敏度自检，不是真人 DIF 证据。
- 报告：`reports/v1.18/validity_study_v167.json`、`.md`、`validity_study_v167_2pl.tsv`、`validity_study_v167_dif.tsv`。

### 3.3 登记与存证材料准备包（均未提交）

- 新增 `docs/legal/REGISTRATION_MATERIALS_v1.67.md`：软著 V1.67.0 草稿、作品自愿登记样本建议、商标类别建议（9/16/41/42 类）、时间戳/公证流程、未成年人合规清单与提交前确认项。
- 新增 `docs/legal/IP_COMPLIANCE_PACK_v1.67.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md`、`LAWYER_REVIEW_BRIEF_v1.67.md`。
- 新增 `scripts/registration_stats_v167.py`：统计源码 218 文件 / 45,096 行（约 902 页，按 50 行/页估算）等指标；输出 `reports/v1.18/registration_stats_v167.json`（最终数字以该 JSON 为准）。
- `ip_asset_manifest_v167` 记录核心数据、完整源码/脚本、来源批次、测试、文档、顶层许可，最终文件数与组合 SHA-256 以 `reports/v1.18/ip_asset_manifest_v167.json` 为准。
- 以上**全部为草稿/准备材料，均未向任何机构提交，也不产生登记效力**。

## 4. 诚实边界（未因本轮升级而消失）

1. 本轮**仍无真人教师双评、无真实学生试测**；新增的 80 条语义双评与 300×100 效度分析均为 AI 模拟，不能冒充真人双评或真实效度。
2. `junior_core` 留出覆盖 65.0%（52/80）仍是真实短板；本轮未为数字调整初中预设。
3. 话题索引覆盖 55.51%，119 条金标准为 AI 模拟回归样本，不是全库精确率或真人双人标注；大量未标注词为通用/低频/功能词。
4. 2PL/DIF 仅用模拟数据验证管线实现；真实学生数据上的参数漂移、模型拟合与公平性需真人试点检验。
5. IPA 按用户决定暂不作为完全自有版权阻塞项；主词库仍含 CMUdict/Misaki 来源并逐条记录。
6. 软著、作品登记、商标、时间戳/公证、律师意见均未提交或生效；不宣称绝对零法律风险。

## 5. 复现命令

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/rebuild_v167.py          # 一键重建数据、全部 v1.67 审计、效度自检、数据契约、学习包与文档一致性
python -m unittest discover -s tests    # 全量测试
python scripts/doc_consistency_v167.py  # 文档口径一致性
```