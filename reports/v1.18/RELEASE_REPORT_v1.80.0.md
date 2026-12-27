# 词阶 CiJie v1.80.0 发布报告

- 发布日期：2026-12-27
- 版本：`1.80.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.79.0（GitHub Release 499598266）

## 1. 版本定位

v1.80 把 v1.79 的 6 周衔接营从“练习与排程”推进为**带输出诊断、错词本和打印闭环的学习系统**：离线应用新增拼写 8 类错因诊断、中译英 6 种自动预检、按错因统计、可打印/可导出 Markdown 的错词本；内容侧清零 v1.79 遗留的 8 组同词跨层例句复用，新增适龄与中文自然度 lint；证据侧补齐试点伦理流程、教师抽检包、AI 模拟预审（明确标注非真人）与空白数据模板。全部内容仍为自有原创 / AI 辅助原创，`synthetic=true / human_review=false`。

## 2. 冻结基线与内容总量（与 v1.79 一致）

| 数据层 | 规模 | 状态 |
|---|---|---|
| 主词库 | 15,753 词 | 冻结不变 |
| 核心释义/原创例句/中文译文 | 15,753 条 | 100%，全部 `example_zh` |
| 用法易错提示 | 3,145 条 / 2,852 词 | 例句与译文质量问题修复 8 条，条数不变 |
| 义项 + 短语 | 4,535 条（1,921 + 2,614） | 冻结不变 |
| 原创分级短文 | 91 篇（G1–G7 各 13 篇） | 冻结不变 |
| 话题索引 | 9,314 行 / 8,848 词（56.17%） | 冻结不变 |
| 11 档学段学习包 | 31,100 行 | 冻结不变 |
| 全层复核状态 | 23,524 行 | 全部 `ai_simulated_pass_pending_human / human_reviewed=false` |

学习端派生补充层保持 v1.79 的 58 条（28 条义项 + 30 条短语），不改动冻结主内容库统计。

## 3. v1.80 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 输出反馈与错词本引擎 | `src/cijie/learning_loop_v180.py` | 拼写 8 类错因诊断（正确/空/少字母/多字母/相邻换位/元音混淆/字母替换/多处差异）、中译英 6 种预检（exact/likely_ok/partial/missing_target/too_short/empty）、错因统计、错词本生成与 Markdown 渲染、可用性问卷汇总（无真人数据时 `awaiting_human_data`） |
| 离线学习应用 v1.80 | `dist/cijie-learning-loop-v1.80.html` | 702,902 字节；SHA-256 `c13ebdc4e0787563ed4480c0479cd79e0a047c1acc1653937ab518efdf21dbd5`；无网络、无外部资源；状态 schema `1.2`，兼容导入 1.1 / 1.0；新增错因诊断、自动预检、周报错因分布、错词本打印/另存 PDF、导出 Markdown |
| 300 词学习包 | `reports/v1.18/launch_pack_v180.json` | 300 卡；名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；`app_schema=cijie-learning-app-state-1.2` |
| 300 词深度表 | `reports/v1.18/depth_a_300_v180.tsv` | 300 行；义项+短语双层完整 300/300；拼写题 300、中译英题 300 |
| 录音脚本 | `reports/v1.18/audio_recording_script_v180.tsv` | 300 行；随包音频 0 |
| 错词本工具包 | `docs/MISTAKE_BOOK_v1.80.md`、`dist/cijie-v1.80-mistake-book.html` | 4 词 AI 构造示例（`synthetic=true / real_human_data=false`）；离线 HTML 无外链、含打印样式；每词带重写/遮住中文默写横线与使用说明 |
| 内容质量 lint 2.0 | `docs/CONTENT_QA_v1.80.md`、`reports/v1.18/content_lint_v180.json` | 300 词、1,670 条例句/译文；`blockers=0`；同词跨层复用 0 组（清零 v1.79 的 8 组）、对 v1.79 旧包重算同样 0 组；仅 1 类警告（24 条跨词相同中文译文）；敏感词 0 命中；中文自然度各项 0；英文平均 8.09 词、最长 13 词 |
| 试点流程文档 | `docs/PILOT_PROTOCOL_v1.80.md`、`docs/ETHICS_CONSENT_v1.80.md` | 匿名编码、监护人同意、学生 assent、退出机制、存储与删除、样本量建议；均为空白模板与流程，不是已获批伦理材料 |
| 真人教师抽检包 | `docs/TEACHER_REVIEW_KIT_v1.80.md`、`reports/v1.18/teacher_review_sheet_v180.csv` | 60 词分层等距样本、5 维 1–5 分评分表，全部空白的真人待评列（`reviewer_type=human_required`、`human_review=false`） |
| 可用性问卷 | `docs/USABILITY_SURVEY_v1.80.md`、`reports/v1.18/usability_survey_v180.json` | 6 题 1–5 分；状态 `awaiting_human_data`，有效作答 0，均分 `null` |
| AI 模拟教师预审 | `docs/AI_SIMULATED_REVIEW_v1.80.md`、`reports/v1.18/ai_simulated_teacher_review_v180.json` | 规则预审 60 词，11 词被标记优先复核；五维均分 5.0 / 4.82 / 4.82 / 5.0 / 5.0；全部 `synthetic=true`、`human_review=false`、`real_teacher_data=false`，**不是真人教师评分** |
| 空白试点数据模板 | `reports/v1.18/pilot_data_template_v180.csv`、`reports/v1.18/pilot_data_template_v180.json` | 仅表头、0 行；等待真实试点后填写 |
| 学习应用审计 | `reports/v1.18/learning_loop_audit_v180.json` | 30 项全部通过；`same_word_cross_layer_example_reuse_groups=0`；HTML 哈希与构建一致 |
| 应用逻辑冒烟 | `reports/v1.18/smoke_app_logic_v180.json` | Node 运行：拼写 8 类、中译英 6 判定、Day 1 全流程、Day 2 复习、Day 3 错词加练、Day 7 周复盘、错词本、1.1/1.0 状态迁移、导出 Markdown 均通过 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.80.md`、`reports/v1.18/project_health_v180.json` | 汇总冻结数字、学习闭环、缺口与证据画像 |
| 文档一致性 | `reports/v1.18/doc_consistency_v180.json` | 45 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v180.json` | 17 项全部通过：v1.75 冻结数字与 v1.78/v1.79 历史块保留，README 当前版本块唯一 |
| 数据契约 | `dist_data/cijie-1.80.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.80.0`；11 档 31,100 行；NOTICE 三处同步 |
| CI | `.github/workflows/ci.yml` 新增 `v180_offline_learning_loop` job | Python 3.11 + Node 20：重建、审计、冒烟、lint、错词本、证据工具包，然后运行 `test_v79` + `test_v80` |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 阶段包 / 证据包 / SHA256SUMS） | 打包后校验 SHA-256 与 GitHub API 核验 |

## 4. 质量数字

- 300 词基础完整口径：**300/300（100%）**；义项与短语双层完整：**300/300（100%）**；拼写题 300/300、中译英自评题 300/300。
- 6 周计划：42 天、36 学习日 + 6 复盘日、1,088 次间隔复习、覆盖 300 词无重复（沿用 v1.79 排程）。
- 内容质量 lint：1,670 条例句/译文，`blockers=0`、1 类警告（24 条跨词相同中文译文）；同词跨层例句复用 **0 组**（v1.79 为 8 组）；跨词共享短语 23 组（同一短语合理挂在两个中心词下）；中文自然度 8 项检查均为 0；英文句长平均 8.09 词、最长 13 词，中文平均 12.45 字、最长 24 字。
- 错因诊断与预检：8 类拼写错因、6 种中译英预检均由审计与 Node 冒烟逐项验证；应用审计 30/30 通过。
- 证据工具包：AI 规则预审 60 词、11 词 flag；真人教师评分 0、真实学生数据 0、真实可用性答卷 0。
- 自动化测试：**705 项通过、2 项跳过**（`python -m unittest discover -s tests -p "test_*.py"`）。
- 全量重建 `scripts/rebuild_v180.py` 通过（含数据契约 1.80.0 与阶段包导出）；文档一致性 45/45、历史守卫 17/17 通过。

## 5. 诚实边界

- 全部内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条、真人校准 0、真实可用性答卷 0**；`calibrated=false`、`calibration_gate_eligible=false`。AI 模拟教师预审的 5.0 / 4.82 等分数是规则模拟，不是真人评分，不得写入任何“真人验证通过”字段，也不得作为学习效果或提分宣传依据。
- 随包原创音频 0 个（仅 300 行录音脚本，`rights_status=pending_original_recording_or_buyout_tts_license`）；无语音识别/跟读评分。
- G1/G2 共 31 篇短文原学段带可解码率仍低于 95%（平均 81.81%）；G4–G7 与 Top 2,000/3,000 A 级深度样板尚未完成；24 条跨词相同中文译文待教师复核。
- IPA 按当前决策暂不作为完全自有版权阻塞项；沿用既有来源声明。
- 不是官方课标或教材配套；不宣称绝对零法律风险；律师意见、软著、商标、时间戳/DOI 尚未办理。