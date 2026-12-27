# 词阶 CiJie v1.82.0 发布报告

- 发布日期：2026-12-28
- 版本：`1.82.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.81.0（GitHub Release 499706904）

## 1. 版本定位

v1.82 把学习端从单一 6 周课程扩展为**覆盖 G1–G7 六个学段的成长路径与听说训练闭环**，同时补齐内容质量治理与证据链台账：六条原创学段路径（不重叠覆盖 15,753 词、每条 12 周主题计划）、单文件离线应用 `cijie-stage-paths-v1.82.html`（300 组 × 3 模式听说训练、7 类拼读支持、4 级写作阶梯、本机进度）、全库内容 lint（0 blockers、375 行人工复核队列）、AI 规则预审对抗校准（420 探针，明确语义错配盲区）、真实试点空白台账（0 行、`awaiting_human_data`）以及作者身份与 AI 来源声明。全部内容仍为自有原创 / AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据与真人教师评分仍为 0。

## 2. 冻结基线（与 v1.81 一致）

| 数据层 | 规模 | 状态 |
|---|---|---|
| 主词库 | 15,753 词 | 冻结不变 |
| 核心释义/原创例句/中文译文 | 15,753 条 | 冻结不变 |
| 用法易错提示 | 3,145 条 / 2,852 词 | 冻结不变 |
| 义项 + 短语 | 4,535 条（1,921 + 2,614） | 冻结不变 |
| 原创分级短文 | 91 篇（G1–G7 各 13 篇） | 冻结不变 |
| 话题索引 | 9,314 行 / 8,848 词 | 冻结不变 |
| 11 档学段学习包 | 31,100 行 | 冻结不变 |
| 全层复核状态 | 23,524 行 | 全部 `human_reviewed=false` |

## 3. v1.82 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 学段路径引擎 | `src/cijie/learning_loop_v182.py` | 六学段路径与 12 周计划、听说实验室数据、拼读/写作阶梯、进度汇总；导出 API 已纳入 `cijie.__init__` |
| 离线学段应用 | `dist/cijie-stage-paths-v1.82.html` | 314,321 字节；SHA-256 `2c02ebc51cf61dec54ef110707b2f263f3f2c4bcdbf7ffc3bd1f1d3d09e349c9`；无网络、无第三方脚本/字体/图片/音频、0 个随包音频；仅调用设备本地 `speechSynthesis`；进度存本机 `localStorage`（`cijie_stage_paths_v182_state`） |
| 可打印学段指南 | `dist/cijie-stage-path-guide-v1.82.md` | 六学段目标、周计划与边界说明 |
| 学段包报告 | `reports/v1.18/stage_pack_v182.json` | `cijie-stage-pack-1.0`；6 条路径、6 份 12 周计划、300 组听说训练、7 类拼读、4 级写作；`not_official_curriculum=true` |
| 应用构建与审计 | `reports/v1.18/stage_app_build_v182.json`、`stage_app_audit_v182.json` | 16 项审计全部通过；HTML 大小与 SHA-256 和构建报告一致；离线干净 |
| 全库内容 lint | `docs/CONTENT_QA_v1.82.md`、`reports/v1.18/content_lint_v182.json` | 全库 23,433 条例句/译文 + 91 篇短文，`blockers=0`、`warnings=5`；短语屈折与宾语插入匹配使未命中 522→59；重复例句 80 组、重复译文 89 组、敏感词 126 条、中文含拉丁字母 21 条 |
| 人工复核队列 | `reports/v1.18/content_review_queue_v182.csv`、`docs/CONTENT_REVIEW_QUEUE_v1.82.md` | UTF-8 BOM；1 表头 + 375 行，全部 `pending_human_review`、已复核 0；分类与 lint 警告一一对应 |
| AI 规则预审对抗校准 | `docs/AI_REVIEW_CALIBRATION_v1.82.md`、`reports/v1.18/ai_review_calibration_v182.json` | 60 卡 × 7 条件 = 420 探针；可检出缺陷召回 99.3%（298/300）、干净误报 0.0%、语义错配漏检 100%；合成数据，不是真人评分 |
| 真实试点空白台账 | `docs/PILOT_STATUS_v1.82.md`、`docs/REAL_PILOT_PROTOCOL_v1.82.md`、`reports/v1.18/pilot_data_template_v182.csv` | 仅表头 0 行；状态 `awaiting_human_data`、`real_student_data=false`；禁止以模拟数据冒充真实试点 |
| 作者身份与 AI 来源声明 | `docs/AUTHORSHIP_AND_AI_PROVENANCE_v1.82.md` | 原创/辅助边界、逐层来源、非法律意见声明 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.82.md`、`reports/v1.18/project_health_v182.json` | 冻结数字、学段应用、内容队列、校准、试点与证据画像汇总 |
| 文档一致性 | `reports/v1.18/doc_consistency_v182.json` | 45 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v182.json` | 25 项全部通过：v1.75 冻结块与 v1.78–v1.81 历史块保留，v1.82 当前块唯一 |
| 升级与边界文档 | `docs/UPGRADE_NOTES_v1.82.md`、`docs/STAGE_PATHS_v1.82.md`、`docs/LISTENING_LAB_v1.82.md`、`README.md`、`CHANGELOG.md`、`docs/ROADMAP.md`、`docs/MODEL_CARD.md`、`docs/DATA_CARD.md` 等 | 当前版本统一为 v1.82，历史版本块保留 |
| 版本元数据 | `pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`、`src/cijie/NOTICE`、`src/cijie/__init__.py` | 版本 `1.82.0`；NOTICE 三处字节一致（统一 LF） |
| 数据契约 | `dist_data/cijie-1.82.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.82.0`；11 档 31,100 行；NOTICE 与根 NOTICE 同步 |
| 重建与测试 | `scripts/rebuild_v182.py`、`tests/test_v82.py`、旧测试当前版本断言滚动 | 一键重建 12 步全部通过；`test_v82` 9 项通过；v1.81 文档/历史守卫委派到 v1.82 |
| CI | `.github/workflows/ci.yml` 新增 `v182_stage_paths_and_listening` job | Python 3.11 + Node 20：构建/审计应用、全库 lint、复核队列、对抗校准、试点台账、数据契约与学段包导出、健康/文档/历史守卫、`test_v82` |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 学段包 / 证据包 / SHA256SUMS） | 打包后校验 SHA-256 与 GitHub API 核验 |

## 4. 质量数字

- 六学段路径：不重叠覆盖 15,753 词（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5–G6 6,279 / G7 5,487）；每条 12 周、每周 5 天、4 条 can-do 与出口证据；全部标记 `not_official_curriculum`。
- 听说实验室：300 组 × 3 模式（听音选词、听句选义、听写）共 900 道数据；7 类拼读支持、4 级写作阶梯；`bundled_audio_files=0`，仅设备 `speechSynthesis`，不做发音评测。
- 内容 lint：300 词包 1,670 条例句/译文 0 blockers、0 跨词重复、0 敏感词；全库 23,433 条例句/译文 + 91 篇短文 0 blockers、5 类警告。
- 人工复核队列：375 行（重复例句 80、重复译文 89、敏感语境 126、短语未命中 59、中文含拉丁字母 21），全部待人工复核，已复核 0。
- 规则预审对抗校准：可检出缺陷召回 99.3%、干净误报 0.0%、语义错配漏检 100%；合成数据，不能替代真人评审。
- 自动化测试：**726 项运行、724 项通过、2 项跳过**（`python -m unittest discover -s tests -p "test_*.py"`）。
- 全量重建 `scripts/rebuild_v182.py` 通过；文档一致性 45/45、历史守卫 25/25 通过。

## 5. 诚实边界

- 全部内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条、真人校准 0、真实可用性答卷 0**；`calibrated=false`、`calibration_gate_eligible=false`。AI 规则预审校准为合成探针，不是真人评分或学习效果证据。
- 随包原创音频 0 个；听力与朗读仅调用设备本地 `speechSynthesis`，不提供录音、语音识别或发音评测；浏览器/系统语音可用性与质量因设备而异。
- 全库仍有 375 行人工复核队列待处理（80 组重复例句、89 组重复译文、126 条敏感语境、59 条短语未命中、21 条中文含拉丁字母）；复核完成前不得宣称全库清零。
- G1/G2 短文原学段带可解码率平均仍为 81.81%；G4–G7 深度样板、真实逐词增量效度与真实试点仍在路线图中。
- IPA 按当前决策暂不作为完全自有版权阻塞项；沿用既有来源与 NOTICE 声明。
- 学段路径为项目原创能力梯度设计，不是官方课标或教材目录，也不宣称官方覆盖率；不宣称提分或绝对零法律风险；律师意见、软著、商标、时间戳/DOI 尚未办理。