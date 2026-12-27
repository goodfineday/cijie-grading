# 词阶 CiJie v1.81.0 升级说明

> 版本 `1.81.0`（2026-12-27）；算法 CGF-1.4 / GAI-1.2 与主词库 15,753 词冻结不变；冻结主内容库核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行均未改写（仅修复 `sock` 译文 1 条并在 `data/cijie_core_content.tsv` 与 `src/cijie/data/cijie_example_zh.tsv` 同步）。
>
> 全部 AI 辅助内容与模拟数据均为 `synthetic=true / human_review=false`；真实学生数据 0、真人教师评分 0；不宣称提分，不宣称绝对零法律风险。

## 1. 这一版解决什么问题

v1.80 已具备 300 词样板、6 周 42 天计划、拼写诊断与错词本，但只是“单人单机学习循环”。v1.81 把它推进为**可给一个家庭或一个班直接用的 6 周旗舰课程**，并给内容质量建立全库基线：

1. **多学生档案**：同一台设备可建多个独立档案，各自保存定级、计划、掌握度、错词、听写与报告，互不串数据。
2. **听写专项**：每日 10 词听写，错词优先，支持设备本地 `speechSynthesis` 朗读（0 个随包音频）。
3. **周输出任务**：6 周共 6 个周输出任务，每周 1 个原创输出任务（说/写/海报/演讲等），每周主题与本周词表一致。
4. **三类报告 + 组合报告**：家长一页纸、教师观察摘要、6 周结营报告，均可离线导出 Markdown；只汇总本机记录，不排名、不预测成绩。
5. **备份与迁移**：全档案备份信封 `cijie-learning-app-backup-1.0`，可导出/导入 JSON；状态格式升级为 `cijie-learning-app-state-1.3`，兼容 1.2 / 1.1 / 1.0 迁移。
6. **内容质量**：300 词包 24 组共享语境返修后，1,670 条例句/译文 0 blockers、同词跨层复用 0 组、跨词重复例句 0 组、跨词相同中文译文 0 组、敏感词 0；AI 模拟教师预审 60 词 flagged 0（五维均分 5.0）。
7. **全库 lint 基线**：23,433 条例句/译文（核心 15,753 + 用法 3,145 + 义项 1,921 + 短语 2,614）+ 91 篇短文 0 blockers；警告逐项列入 v1.82 与人工抽检。

## 2. 新增顶层 API

`src/cijie/learning_loop_v181.py` 新增并导出：

- 包与任务：`build_launch_pack_v181` / `pack_stats_v181` / `weekly_output_tasks` / `week_output_task` / `current_week`。
- 汇总：`summarize_state` / `summarize_week` / `mastery_of_card`。
- 报告：`build_parent_report` / `build_teacher_report` / `build_graduation_report` / `build_learning_report` / `render_parent_report_markdown` / `render_teacher_report_markdown` / `render_graduation_report_markdown` / `render_learning_report_markdown`。
- 备份：`build_backup_envelope` / `validate_backup_envelope`。
- Schema 常量：`APP_STATE_SCHEMA_V181 = "cijie-learning-app-state-1.3"`、`BACKUP_SCHEMA = "cijie-learning-app-backup-1.0"`、`REPORT_SCHEMA = "cijie-learning-report-1.0"`、`PARENT_REPORT_SCHEMA`、`TEACHER_REPORT_SCHEMA`、`GRADUATION_REPORT_SCHEMA`、`COURSE_KIT_SCHEMA = "cijie-course-kit-1.0"`、`LEGACY_APP_SCHEMAS`。

每个周输出任务字段：`week / theme / title / output_type / min_words_used / estimated_minutes / prompt / sentence_starters / checklist / parent_prompt / teacher_note`（没有 `success_criteria`，检查清单为 `checklist`）。

## 3. 内容与质量变化

- **300 词包**：300/300 核心+译文+用法+检索+拼写+中译英，义项与短语双层 300/300（含 58 条学习端补充层：28 条义项 + 30 条短语）；1,670 条例句/译文；同词跨层复用 0 组；跨词重复例句 0；跨词相同中文译文 0；敏感词 0；英文风格 0。
- **共享语境返修**：23 组共享短语中的一方改写独立英文例句与中文译文（保留短语复现），`kind` 义项改为 `What kind of story do you like to read? / 你喜欢读哪种故事？`。
- **数据修复**：`sock` 译文 `一只蓝袜子在 地板上。` → `一只蓝袜子在地板上。`；同步 data 与 src 两份 TSV。
- **全库 lint 警告**：跨条目重复例句 80 组、重复中文译文 89 组、适龄敏感词 126 条（目标词本身或屈折 65 条 + 语境 61 条）、短语屈折规则未命中 522 条。它们不阻断发布，但已列入 v1.82 内容分化与教师抽检清单；规则 lint 通过不等于真人教师认可。
- **冻结边界**：不改写主词库与冻结主内容库总量；11 档学段预设与 6 周主题是项目原创适配，不是官方课标。

## 4. 课程包、证据与文档

- `dist/cijie-learning-loop-v1.81.html`：733,506 字节，单文件离线，无外链、无第三方脚本/字体/图片/音频。
- `dist/cijie-6week-course-kit-v1.81.md` / `.html`：6 周课程地图、周输出任务、家长一页纸、教师观察摘要、结营报告模板与 A4 打印样式。
- `docs/AUDIO_PLAN_v1.81.md`：0 个随包音频，本地朗读/听写调用系统 `speechSynthesis`，并列出未来原创录音或买断 TTS 的权利链步骤。
- `docs/COURSE_MAP_v1.81.md`：G1–G7 自研学段能力图谱与 6 周课程地图。
- `docs/CONTENT_QA_v1.81.md`、`docs/AI_SIMULATED_REVIEW_v1.81.md`、`docs/SIMULATED_CLASS_TRIAL_v1.81.md`：全库 lint、AI 模拟教师预审（60 词 flagged 0）与 12 名模拟学生 6 周走查（10 人完成 42 天，平均 39.67 天、总正确率 70.61%、拼写 68.64%、已掌握 91.25 词、阅读 2.75 篇），全部为模拟，**不是学习效果证据**。
- 工具包状态：试点工具包保持 `awaiting_human_data`；AI 模拟不冒充真人；0 条真人教师评分、0 条真实学生数据。

## 5. 升级与兼容

- 直接替换 `dist/cijie-learning-loop-v1.80.html` 为 `v1.81`；旧版本地记录首次打开时按 `1.2 → 1.3` 自动迁移，原数据保留。建议先在旧版导出备份，再在新版用“备份导入”恢复。
- Python 包升级到 `1.81.0` 后，旧 API（`build_launch_pack_v180` 等）仍可用；v1.81 新 API 见上。
- 守卫脚本：`scripts/doc_consistency_v181.py`、`scripts/history_guard_v181.py`、`scripts/project_health_v181.py`、`scripts/rebuild_v181.py`；v1.80 守卫在版本不是 1.80.0 时自动委派到 v1.81。
- 回归测试：`tests/test_v81.py`；全量 `python -m unittest discover -s tests -p "test_*.py"`。

## 6. 仍然存在的真实边界（不是文案，是事实）

- 真实学生数据 0、真人教师评分 0、真实可用性答卷 0、伦理审批未办；`calibration_gate.eligible=false`，不宣称提分或学习效果。
- 全库跨条目重复例句 80 组、重复中文译文 89 组、敏感词 126 条、短语屈折未命中 522 条待 v1.82 与教师抽检。
- G1/G2 低可解码短文修复队列、G4–G7 与 Top 2,000/3,000 深度缺口仍在。
- 0 个原创音频文件；未来录音或买断 TTS 需完成权利链。
- 律师意见、软著、商标、时间戳/公证、Zenodo DOI 未办；不宣称完全零法律风险。
