# 词阶 CiJie v1.76.0 发布报告

发布日期：2026-12-27  
仓库：`https://github.com/goodfineday/cijie-grading`  
版本：`1.76.0`（上一正式版 `1.75.0`）  
主题：**真实 G4/G5 学段 40 个教学实词 + 49 义项/68 短语/30 用法 · 教学有效目标口径 · G1–G7 原始学段带画像 · 证据分级 evidence_level · 800 条 AI 模拟审校 · 23,524 条全层台账 · 学习者画像/测评蓝图/预注册方案**

> 诚实边界：全部新增义项、短语、例句、中文译文与用法提示均为本项目 AI 辅助原创并经规则校验，统一 `synthetic=true / human_review=false`，**不是真人审校**。本版仍**没有真实学生数据、没有真人教师双评、没有伦理批准/监护人同意、没有律师意见/软著/商标/DOI**，不宣称绝对零法律风险。11 档预设、G1–G7 学段带与缺口队列均为项目原创工具，不是官方课标或考试范围。IPA 按用户决定暂不作为完全自有版权阻塞项。

## 1. 版本内容

- **真实学段优先的原创扩层**：新增 `src/cijie/senses_phrases_v176_a.py`（G4 20 词）、`senses_phrases_v176_b.py`（G5 20 词）与聚合模块 `senses_phrases_v176.py`，共 40 个高频教学实词、**49 条义项 + 68 条短语 = 117 条**；义项/短语总量 **4,535 条（1,921 义项 + 2,614 短语）**，全部含唯一原创中文译文（`duplicate_zh=0`）；新增短语全部逐字出现在例句中，新增 117 条例句与既有非 v1.76 内容零重复。
- **G4/G5 用法补强**：新增 `sources/v1.76/usage_new_a.txt` **30 条**原创用法；用法层总量 **3,145 条 / 2,852 词**，分学段 G1 251 / G2 414 / G3 1,057 / G4 415 / G5 481 / G6 390 / G7 137；高频前 2,000 / 3,000 / 5,000 覆盖 **95.95% / 83.47% / 55.08%**，例句与中文译文全覆盖。
- **代表新词**：together、thinking、silence、knowledge、character、probably、anxious、somewhat、somehow、gently、president、anyway、closely、consider、explain、material、struggle、delicate；therefore、attention、direction、beginning、terrible、difficult、surprised、determined、difficulty、directly、interested、otherwise、possibly、patience、advantage、section、instance、anywhere、presence、satisfied 等。
- **教学有效目标口径**：新增 `src/cijie/teaching_targets.py`，排除功能词（prep/pron/det/conj/aux/modal/art）、数词/感叹词、屈折词形/专名/缩写；不再把 he/was/two 等功能词列为“缺义项/缺短语”。`junior_core` 1,800 词中教学有效目标 **1,568 个**（排除 232），教学用法 **100.0%** / 教学义项 **60.52%** / 教学短语 **64.22%**；全词口径义项 53.94% / 短语 62.06% 对照保留。
- **G1–G7 原始学段带画像与学段缺口队列**：`grade_depth_profile_v176.json` 覆盖 11 档预设 + 7 个原始学段带，增加多义/多短语加权与平均每实词义项/短语数。真实学段带：G4（1,578 教学实词）教学用法 19.84% / 义项 **8.11%** / 短语 **9.0%**；G5（2,454 教学实词）13.41% / **4.93%** / **8.19%**；G6 8.47% / 3.03% / 4.22%；G7 1.76% / 0.5% / 1.12%。初/高中学段带缺口队列分别排除 26 / 44 个 `content_flag=medium/high` 敏感词。
- **缺口队列**：教学有效目标口径下 `junior_core` 缺口 **812 词**、三层完整 **756 词（48.21%；缺用法 0 / 缺义项 619 / 缺短语 561）**；跨 11 档预设缺口队列总缺口行 **20,615**（`junior_core` 812 / `senior_basic` 1,897 / `senior_core` 2,385 / `cet6_core` 4,872），全部不使用 holdout 选词。
- **证据分级与表述护栏**：新增 `src/cijie/evidence.py`，当前 `evidence_level=synthetic_ai_assisted`、`human_reviewed=false`、`real_student_data=false`、`calibrated=false`、`calibration_gate_eligible=false`；SDK `lookup_word` 新增 `evidence_level / human_reviewed / calibrated`；数据契约 manifest 写入 `evidence_profile` 并新增 `evidence_profile.json`；阶段包 manifest 与项目健康报告透传。
- **AI 模拟审校扩展**：样本由 500 条扩至 **800 条**（核心 280 / 用法 245 / 义项 92 / 短语 92 / 短文 91），其中 **159 条（19.88%）** 第二位规则代理双评；全体均分 **4.9916**、pass≥4 100%、below4=0、双评精确一致率 **0.9969**、PABAK 1.0；空白真人复核工作表同步扩至 800 行。
- **全层来源与审校台账**：`full_content_provenance_v176` 与 `content_review_ledger_v176` 均 **23,524 行**（核心 15,753 + 用法 3,145 + 义项短语 4,535 + 短文 91），未归因 0，全部 `human_review=false`。
- **效度与产品**：CAT 模拟（600×120，平均 18.185 题、RMSE 0.3457）与学习增益模拟（240 人、增益差 4.2978、d=0.8104、保持差 2.7716）保持 `calibration_gate.eligible=false`；`junior_core` 独立留出 65.0%（52/80）、`senior_core` 98.06%（101/103）如实披露；5 位 AI 模拟专家面板综合 4.0/5、readiness=`research_prototype_pre_pilot`；双学段教师包 22/22 检查通过、AI 模拟评分 4.583/5、`real_classroom_trial=false`；走查 4 个模拟 persona、2 条 CAT 流程完成。
- **学段学习包**：31,100 行（核心 31,100、含义项 11,082、含短语 12,794、含用法 23,128）；数据契约 `senses_phrases=4,535`、`usage_notes=3,145`。
- **新增外部效度与合规设计文档**：`docs/LEARNER_PERSONAS_v1.76.md`（公办三年级零起点默认画像 vs 早教/双语等）、`docs/G2_G3_ORDER_AUDIT_v1.76.md`（G2 平均 CJI 37.896 高于 G3 37.137 的构成效应审计，不改冻结算法）、`docs/MEASUREMENT_BLUEPRINT_v1.76.md`（构念分离与 2PL/Rasch/DIF 计划）、`docs/PREREGISTRATION_PLAN_v1.76.md`（未注册草稿、≥500 真实样本校准目标）、`docs/HUMAN_SPOT_CHECK_PLAN_v1.76.md`（真人分层抽检/双评/错误分类）、`docs/GENERATION_PROVENANCE_v1.76.md` 与 `reports/v1.18/generation_run_manifest_v176.json`（9 个关键文件 SHA-256）。

## 2. 验证结果

| 检查 | 结果 |
| --- | --- |
| `python scripts/rebuild_v176.py` | **ALL STEPS PASSED**（全量构建 + 数据契约/阶段包 + 报告 + IP 清单 + 文档一致性） |
| `python scripts/doc_consistency_v176.py` | **ok=true，65 项检查，issues=[]** |
| `python -m unittest discover -s tests` | **Ran 642 tests OK（skipped=2）**；新增 `tests/test_v76.py`（16 项），旧测试活数据口径同步、历史冻结报告断言保持 |
| `quality_audit_v176.json` | `passed=true`；核心 15,753 / 用法 3,145 / 义项短语 4,535 缺译文 0 / 重复英文例句 0 / 重复中文译文 0 / 校验失败 0 |
| `full_content_provenance_v176.json` | 23,524 行，未归因 0 |
| `ai_human_sim_review_v176.json` | 800 条（159 条双评），均分 4.9916，`synthetic=true / human_review=false` |
| `holdout_eval_v176.json` | `used_for_selection=false`；`junior_core` 65.0%（52/80）短板未粉饰 |
| `teacher_pack_review_v176.json` | `checks_ok=true`，22/22 项通过，2 个演示包，`real_classroom_trial=false` |
| `teacher_workflow_walkthrough_v176.json` | `checks_ok=true`，4 个模拟 persona，2 条 CAT 流程完成 |
| wheel 安装冒烟 | 版本 `1.76.0`、义项短语 `1921/2614/4535`、证据字段 `evidence_level=synthetic_ai_assisted` 与 CAT CLI 正常（见发布记录） |

## 3. 资产清单

- `dist/cijie_grading-1.76.0-py3-none-any.whl`
- `dist/cijie_grading-1.76.0.tar.gz`
- `dist/cijie-1.76.0-data-contract.zip`（数据契约 + 11 档学段包）
- `dist/cijie-1.76.0-stage-packs.zip`（11 档 / 31,100 行）
- `dist/cijie-1.76.0-evidence-pack.zip`（报告、台账、文档、脚本、测试与 `SHA256SUMS.txt`）
- `dist/SHA256SUMS_v1.76.0.txt`（五个资产 SHA-256 的权威值）

## 4. 来源与登记草稿统计

- IP 资产清单：`ip_asset_manifest_v176.json`：**1,347 个文件、78,621,599 字节**，combined SHA-256 `57019563bc8354a8b6f5114615e34560907b41b7f8c82415e61ca16e694f9b3f`。
- 登记草稿：`registration_stats_v176.json`：源码 247 文件 / 49,874 行（约 998 页）；脚本 412 文件 / 63,921 行；测试 75 文件 / 10,660 行；Markdown 文档 370 文件 / 21,853 行；`submitted=false`。

## 5. 未完成事项（必须如实保留）

1. 真实学生匿名试点与 ≥500 名有效作答者的 2PL/Rasch 正式校准（≥300 为绝对下限；当前 `calibration_gate.eligible=false` 不得绕过）。
2. 真人教师分层抽检与至少 20% 双评（当前 800 行为空白工作表与 AI 模拟；尚无任何真人填写数据）。
3. 伦理审查、学校审批、监护人同意、学生 assent、DPIA 与平台预注册。
4. 软件著作权、作品登记、商标、时间戳/公证、真人律师意见、Zenodo DOI。
5. 第三方 IPA 来源披露保持现状（CMUdict 14,609 / spelling variant 37 / Misaki 1,055 / manual 52），按用户决定暂不作为完全自有版权阻塞项。
6. 下一轮内容建设按教学有效目标缺口队列推进：优先 `junior_core` 的 619 个缺义项/561 个缺短语词与 G4/G5 真实学段带（教学义项 8.11% / 4.93%），不以覆盖数字替代真实效度证据；G2/G3 均值倒挂、学习者起点画像与 CAT 参数均需真实数据检验。
7. 跨层共享例句 88 句（core∩usage 21、usage∩sense 33、usage∩phrase 34，无三重重叠；各层内部均唯一），历史共享句未在 v1.76 全量改写；后续可在专项清理中按需处理，不影响本版新增 117 条零重复结论。

详见 `docs/UPGRADE_NOTES_v1.76.md`、`docs/GRADE_DEPTH_PROFILE_v1.76.md`、`docs/GRADE_GAP_QUEUES_v1.76.md`、`docs/PROJECT_HEALTH_v1.76.md`、`docs/LEARNER_PERSONAS_v1.76.md`、`docs/G2_G3_ORDER_AUDIT_v1.76.md`、`docs/MEASUREMENT_BLUEPRINT_v1.76.md`、`docs/PREREGISTRATION_PLAN_v1.76.md`、`docs/HUMAN_SPOT_CHECK_PLAN_v1.76.md`、`docs/GENERATION_PROVENANCE_v1.76.md`。
