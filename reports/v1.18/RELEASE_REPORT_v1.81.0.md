# 词阶 CiJie v1.81.0 发布报告

- 发布日期：2026-12-27
- 版本：`1.81.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.80.0（GitHub Release 499627528）

## 1. 版本定位

v1.81 把 v1.80 的离线学习闭环升级为**可交付的 6 周旗舰课程系统**：新增多学生独立档案（状态 schema `1.3`，兼容 1.2/1.1/1.0）、10 词听写专项、6 个每周输出任务、家长一页纸 / 教师观察摘要 / 6 周结营报告与 Markdown 导出、全档案备份信封；同时交付可离线打印的 6 周课程包（Markdown + HTML）与全库内容 lint 基线（核心 15,753 + 用法 3,145 + 义项 1,921 + 短语 2,614 = 23,433 条例句/译文、91 篇短文），返修共享短语与个别译文问题，并以 12 名模拟学生完成 42 天链路走查。全部内容仍为自有原创 / AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据仍为 0。

## 2. 冻结基线与内容总量（与 v1.80 一致）

| 数据层 | 规模 | 状态 |
|---|---|---|
| 主词库 | 15,753 词 | 冻结不变 |
| 核心释义/原创例句/中文译文 | 15,753 条 | 100%，全部含中文译文 |
| 用法易错提示 | 3,145 条 / 2,852 词 | 冻结条数不变，修复个别译文问题 |
| 义项 + 短语 | 4,535 条（1,921 + 2,614） | 冻结条数不变，返修 23 组共享短语与 1 个义项例句 |
| 原创分级短文 | 91 篇（G1–G7 各 13 篇） | 冻结不变 |
| 话题索引 | 9,314 行 / 8,848 词 | 冻结不变 |
| 11 档学段学习包 | 31,100 行 | 冻结不变 |
| 全层复核状态 | 23,524 行 | 全部 `ai_simulated_pass_pending_human / human_reviewed=false` |

学习端 300 词包补充层沿用 v1.79 的 58 条（28 条义项 + 30 条短语），不改动冻结主内容库统计。

## 3. v1.81 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 旗舰课程引擎 | `src/cijie/learning_loop_v181.py` | 多学生档案、状态 `cijie-learning-app-state-1.3`、10 词听写、6 个周输出任务、进度/周汇总、家长/教师/结营/组合报告与 Markdown、备份信封构建与校验 |
| 离线学习应用 v1.81 | `dist/cijie-learning-loop-v1.81.html` | 733,506 字节；SHA-256 `61b1f5a91b7584fafc5efc7b1e672713b855cca0174cfb06bd8d201b8c8fc22c`；无网络、无外部资源、0 个随包音频；多学生档案、10 词听写（设备本地 `speechSynthesis`）、周输出任务、家长/教师/结营报告与 Markdown 导出、全档案备份 |
| 300 词学习包 | `reports/v1.18/launch_pack_v181.json` | 300 卡；名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；`app_schema=cijie-learning-app-state-1.3`；义项/短语/用法/拼写/中译英均 300/300 |
| 300 词深度表 | `reports/v1.18/depth_a_300_v181.tsv` | 300 行；双层完整 300/300；补充层 58 条（28 义项 + 30 短语） |
| 录音脚本 | `reports/v1.18/audio_recording_script_v181.tsv` | 300 行；随包音频 0 |
| 6 周课程包 | `dist/cijie-6week-course-kit-v1.81.md`、`dist/cijie-6week-course-kit-v1.81.html` | 6 周 42 天、6 个周输出任务、6 个周主题；可离线打印 A4；`synthetic=true / real_student_data=false` |
| 错词本示例 | `docs/MISTAKE_BOOK_v1.81.md`、`dist/cijie-v1.81-mistake-book.html` | 4 词 AI 构造示例（`synthetic=true / real_human_data=false`）；离线 HTML 含打印样式与默写横线 |
| 全库内容 lint 基线 | `docs/CONTENT_QA_v1.81.md`、`reports/v1.18/content_lint_v181.json` | 全库 23,433 条例句/译文 + 91 篇短文，`blockers=0`；5 类规则警告：80 组跨条目重复例句、89 组跨条目相同中文译文、522 条短语屈折规则未命中、126 条适龄敏感词语境复核（65 条目标词/屈折 + 61 条语境）、21 条中文含 ASCII（不阻断） |
| 300 词包内容质量 | `reports/v1.18/content_lint_v181.json` | 1,670 条例句/译文；`blockers=0`；同词跨层复用 0 组、跨词重复例句 0 组、跨词相同译文 0 组、敏感词 0、英文风格问题 0；英文平均 8.1 词、最长 13 词，中文平均 12.48 字、最长 24 字 |
| 内容返修 | `data/cijie_core_content.tsv`、`src/cijie/data/cijie_example_zh.tsv`、`src/cijie/learning_loop_v181.py` | 23 组共享短语改写独立英文例句与中文译文；`kind` 种类义项换用独立问句；修复 `sock` 译文多余空格 1 条；两处数据文件同步 |
| 课程与音频文档 | `docs/COURSE_MAP_v1.81.md`、`docs/AUDIO_PLAN_v1.81.md` | 课程地图明确不是官方课标、复习节奏 1/3/7/14；音频计划明确 `synthetic=true` 边界与 0 随包音频 |
| 模拟教师预审 | `docs/AI_SIMULATED_REVIEW_v1.81.md`、`reports/v1.18/ai_simulated_teacher_review_v181.json` | 60 词抽样，`flagged_count=0`，五维均分全 5.0；`synthetic=true / human_review=false / real_teacher_data=false`，**不是真人教师评分** |
| 模拟班级 6 周走查 | `docs/SIMULATED_CLASS_TRIAL_v1.81.md`、`reports/v1.18/simulated_class_trial_v181.json` | 12 名模拟学生、42 天；10 人完成 42 天；平均完成 39.67 天、总正确率 70.61%、拼写 68.64%、掌握 91.25 词、阅读 2.75 篇；全部 `synthetic=true / real_student_data=false`，仅软件链路走查 |
| 学习应用审计 | `reports/v1.18/learning_loop_audit_v181.json` | 13 项全部通过；跨词重复例句 0、重复译文 0；离线干净；JavaScript 语法通过；HTML 哈希与构建一致 |
| 应用逻辑冒烟 | `reports/v1.18/smoke_app_logic_v181.json` | Node 运行：Day 1 流程、错词、翻译预检、听写 10 题（9 对 / 90%）、2 学生档案、周报、错词本均通过 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.81.md`、`reports/v1.18/project_health_v181.json` | 汇总冻结数字、学习闭环、全库 lint 警告、证据画像与真实数据状态 |
| 文档一致性 | `reports/v1.18/doc_consistency_v181.json` | 53 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v181.json` | 20 项全部通过：v1.75 冻结锚点、v1.78/v1.79/v1.80 历史块保留，v1.81 当前块唯一 |
| 升级与边界文档 | `docs/UPGRADE_NOTES_v1.81.md`、`docs/LEARNING_LOOP_v1.81.md`、`docs/EVIDENCE_STATUS_v1.81.md`、`README.md`、`CHANGELOG.md`、`docs/ROADMAP.md`、`docs/MODEL_CARD.md`、`docs/DATA_CARD.md` 等 | 当前版本统一为 v1.81，历史版本块保留；v1.82 优先级写入路线图 |
| 版本元数据 | `pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`、`src/cijie/NOTICE`、`src/cijie/__init__.py` | 版本 `1.81.0`；NOTICE 三处字节一致（统一 LF） |
| 数据契约 | `dist_data/cijie-1.81.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.81.0`；11 档 31,100 行；NOTICE 三处同步（目录按 .gitignore 本地生成，不提交） |
| CI | `.github/workflows/ci.yml` 新增 `v181_flagship_course_loop` job | Python 3.11 + Node 20：构建应用、审计、冒烟、内容 lint、课程包、错词本、证据工具包、健康/文档/历史守卫，然后运行 `test_v81` |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 阶段包 / 证据包 / SHA256SUMS） | 打包后校验 SHA-256 与 GitHub API 核验 |

## 4. 质量数字

- 300 词学习包：300 卡，基础完整 300/300，义项与短语双层完整 300/300，拼写题 300/300、中译英题 300/300；1,670 条例句/译文 0 blockers、0 组跨词重复、0 组同词跨层复用、0 敏感词。
- 6 周计划：42 天（36 个学习日 + 6 个周复盘日）、1,088 次间隔复习、覆盖 300 词无重复；每周新词 `[54, 54, 48, 48, 48, 48]`。
- 全库 lint：23,433 条例句/译文 + 91 篇短文，`blockers=0`，5 类规则警告均进入 v1.82 内容分化与教师抽检清单（80 组重复例句、89 组相同译文、522 条短语屈折未命中、126 条敏感词语境复核、21 条中文含 ASCII）。
- 报告与备份：家长/教师/结营/组合报告与 Markdown、备份信封 roundtrip 与非法输入校验、状态 1.2/1.1/1.0 迁移均由 `test_v81`、审计与 Node 冒烟验证。
- AI 模拟教师预审：60 词抽样，flagged 0；真人教师评分 0、真实学生数据 0、真实可用性答卷 0。
- 模拟班级：12 名模拟学生走查 42 天链路，10 人完成；结果仅证明软件链路可运行，不是学习效果证据。
- 自动化测试：**717 项运行、715 项通过、2 项跳过**（`python -m unittest discover -s tests -p "test_*.py"`）。
- 全量重建 `scripts/rebuild_v181.py` 通过（含数据契约 1.81.0 与阶段包导出）；文档一致性 53/53、历史守卫 20/20 通过。

## 5. 诚实边界

- 全部内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条、真人校准 0、真实可用性答卷 0**；`calibrated=false`、`calibration_gate_eligible=false`。AI 模拟教师预审的 5.0 分与模拟班级数据均为合成，不是真人评分或学习效果证据，不得写入任何“真人验证通过”字段，也不得作为提分宣传依据。
- 随包原创音频 0 个（仅 300 行录音脚本，`rights_status=pending_original_recording_or_buyout_tts_license`）；听写与朗读仅使用设备本地 `speechSynthesis`；无语音识别/跟读评分。
- 全库仍有 80 组跨条目重复例句、89 组跨条目相同中文译文、522 条短语屈折规则未命中、126 条适龄敏感词语境复核、21 条中文含 ASCII 待处理或教师抽检；300 词包内已清零跨词重复与敏感词。
- G1/G2 共 31 篇短文原学段带可解码率仍低于 95%（平均 81.81%）；G4–G7 与 Top 2,000/3,000 A 级深度样板尚未完成。
- IPA 按当前决策暂不作为完全自有版权阻塞项；沿用既有来源声明。
- 不是官方课标或教材配套；不宣称绝对零法律风险；律师意见、软著、商标、时间戳/DOI 尚未办理。