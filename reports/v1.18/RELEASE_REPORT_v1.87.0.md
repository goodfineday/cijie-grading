# 词阶 CiJie v1.87.0 发布报告

- 发布日期：2026-12-28
- 版本：1.87.0；算法冻结 CGF-1.4 / GAI-1.2；主词库 15,753 词与冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行）均未改写。
- 证据边界：全部新增内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`；真实学生数据 0、真人教师评分 0、人工复核 0、随包音频 0；不是官方课标、不是教材；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。

## 一、学习闭环 3.1：四维分维度间隔复习与严格掌握标准

新增 `src/cijie/learning_loop_v187.py`，在不改写 v1.86/v1.85/v1.84 与冻结主数据的前提下：

- **四维掌握度 2.0**：认读 / 听辨 / 拼写 / 运用各自记录 `success_dates`、`distinct_days`、`spaced_success`、`last_success_date`、`next_due`、`modes`。
- **更严格的等级规则**：4 级需至少 4 次练习、正确率 ≥90%、连续答对 ≥3 次且在至少 3 个不同日期成功；3 级需 ≥3 次、≥75%、连对 ≥2、至少 2 个不同日期；2 级需 ≥2 次、≥50%；否则 1 级。同日多次答对最高只到 2 级，跨 2 天最高 3 级，跨 3 天且满足次数/连对/正确率才到 4 级；答错次日到期。
- **下次到期与分维度复习队列**：4 级 14 天、3 级 7 天、2 级 3 天、1 级次日；`build_skill_review_queue_v187` 返回逾期天数并挂入每日计划 `skill_review_due`，不额外加时。
- **稳定 / 掌握判定**：四维均 ≥3 为稳定，四维均为 4 为掌握；`build_mastery_profile_v187`、`summarize_learning_state_v187`、`build_parent_summary_v187`、`build_next_steps_v187`（始终 3 条）与 `build_teacher_class_report_v187` 同步升级。

## 二、三档学习强度

- `support`（支持）：选做上限 2 项，不改变学段基础时长。
- `standard`（标准）：选做上限 3 项，不改变学段基础时长。
- `challenge`（挑战）：加 5 分钟，选做上限 5 项，并在选做首位加入「连续叙事锚定故事」拓展（`extension_reading`）。
- 审计覆盖越界修复：挑战档插入拓展后再按上限截断，支持/标准/挑战实际任务数为 2 / 3 / 5，挑战总时长 15 → 20 分钟（以小学高为例）。

## 三、12 篇项目原创连续叙事锚定故事

- 新增 `src/cijie/data/anchor_stories_v187.json`（12 篇，六学段各 2 篇，ID `as187_<stage>_01/02`），每篇含标题、正文、参考译文、4 个故事问题、focus words 与可读性画像。
- 审计：12 篇唯一、0 标记；平均 123.8 词（81–162），已知词覆盖均值 0.995（最低 0.971），平均 focus words 17.4（最少 3）。
- 挂载：核心包每学段第 1/9 周（12 周次）；进阶 4 周包第 1 周、12 周包第 1/9 周（10 周次），共 22 周次、唯一 12 篇；每周新增 `reading_tracks`，构成「词境读本 + 连续叙事锚定故事 + 原分级拓展故事」三层阅读。明确不等同 128 周连续故事全覆盖。

## 四、写作反馈 2.0

- `evaluate_writing_v187` 在 v1.86 规则统计上新增：句末标点缺失、小写 `i` 次数、句首变化、重复实词（排除停用词，≥3 次）、`connectors_used`、最多 3 条 `next_steps`、4 项 `revision_checklist`。
- 保持 `rule_feedback_only=true`、`not_a_grade=true`；是规则反馈与修订提示，不是自动评分。

## 五、音频清单 6,540 行与分层生产计划

- 音频清单在 v1.86 的 6,528 行上追加 12 条 `kind="anchor_story"`，共 **6,540 行**（单词 3,200 + 例句 3,200 + 读本 128 + 锚定故事 12）；仍为 **0 个随包音频**，全部 `pending_own_recording_or_buyout_license`。
- 分层生产计划：Tier1 940 行（约 240.3 分钟）/ Tier2 3,200 行（153.3 分钟）/ Tier3 2,400 行（160.0 分钟），合计约 553.7 分钟；16 个 batch、6 项 QC 检查、8 字段权利记录模板。计划只是排期与模板，不是已制作音频；未完成权属登记与 QC 前不得标记 `bundled=true`。

## 六、离线应用与本机存储加固

- `dist/cijie-learning-loop-v1.87.html`，**3,591,254 字节**，SHA-256 `fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94`；单文件、无网络、无第三方资源、无内嵌音频。
- 状态键 `cijie_learning_loop_v187_state_*`，兼容读取 v1.86 旧键；`state.version="1.87.0"`、`schema="cijie-learning-state-v187-1.0"`。
- 新增 localStorage + IndexedDB（库 `cijie_learning_v187`，store `state`）镜像、`navigator.storage.persist()` 请求、`beforeunload` / `visibilitychange` 自动保存；仍不上传云端、不采集真实学生数据。

## 七、内容质量、审计与验证

- 3,200 张课程卡规则扫描：问题卡 0、阻断项 0、通过 True。
- v1.86 AI 模拟评审 33 条 `revise_hint` 校准：26 条 `likely_false_positive` + 7 条 `needs_human_spotcheck`；全部 `human_review=false`，不冒充人工复核，不改写冻结主内容库。
- 重建：`python scripts/rebuild_v187.py` 全部通过——应用构建、应用审计 **110/110**、锚定故事审计 12 篇/0 标记、读本审计 128/0、语义预检 3,200/0、内容质量阻断项 0、数据契约导出（`dist_data/cijie-1.87.0`，15,753 / 3,145 / 4,535）、阶段包 11 档 31,100 行、健康总览 **39/39**、历史守卫 **67/67**、文档一致性 **123/123**。
- 全量单元测试：`Ran 795 tests ... OK (skipped=2)`；新增 `tests/test_v87.py` 22 项全部通过。
- 历史冻结产物保持逐字节不变：v1.86 HTML 3,416,368 字节 SHA `56cef176d265ccfa770f2f63d0801d22b3ad48f90da9649e29a14d574e58f0d6`；v1.85 HTML 2,726,763 字节 SHA `00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f`；v1.84 HTML 1,475,768 字节 SHA `145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97`；v1.83 HTML 343,858 字节 SHA `ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7`。
- CI：新增 v1.87 重建/守卫/测试 job；v1.86 job 改为只跑冻结产物回归，不再重建冻结资产。

## 八、已知不足与下一阶段

1. 锚定故事仅首批 12 篇（六学段各 2 篇、挂载 22 周次），尚未覆盖全部 128 周；下一步需按学段与周主题逐步补齐原创连续叙事，并保持 `synthetic=true / human_review=false` 标注。
2. 音频仍为 0 随包文件，6,540 行只是生产与权属台账；Tier1 940 行可优先启动自有录制或书面买断，完成 QC 与权利登记前不得标记 bundled。
3. 真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟评审与合成学生样例（SYN-V187-01/02/03）只验证流程，不能替代真人证据；试点伦理与教师抽检工具已备但尚未实际执行。
4. IndexedDB 双存储在离线单文件内已实现，但尚未在真实手机浏览器矩阵上完成兼容性与容量实测；旧键迁移仍需真实设备回归。
5. 写作反馈 2.0 仍是表面规则检查，不做语法纠错或语义评分；四维间隔规则与学习强度是教学规则工具，不是标准化测评。
6. 伦理审批、监护人同意模板落地、律师对 AI 辅助作者身份的书面意见、软著、商标与 DOI 尚未办理；不宣称绝对零法律风险。

## 九、资产

- `cijie_grading-1.87.0-py3-none-any.whl`、`cijie_grading-1.87.0.tar.gz`
- `cijie-1.87.0-data-contract.zip`、`cijie-1.87.0-stage-packs.zip`、`cijie-1.87.0-evidence-pack.zip`
- 资产 SHA-256 见 `dist/SHA256SUMS_v1.87.0.txt`（随 GitHub Release 附件发布）。