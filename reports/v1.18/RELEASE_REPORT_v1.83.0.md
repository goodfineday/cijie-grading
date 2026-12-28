# 词阶 CiJie v1.83.0 发布报告

- 发布日期：2026-12-28
- 版本：`1.83.0`
- 算法规范：`CGF-1.4` / `CiJie-2.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.82.0（GitHub Release 500127966）

## 1. 版本定位

v1.83 把学习端从“学段路径 + 听说应用”推进为**学习引擎 2.0 + 质量治理工作台 + 教师离线报告 + 音频权属清单**：在不改动冻结词库与主内容库的前提下，新增六学段 × 7 维度能力图谱、四条多入口路径、28 题原创诊断定级、每日 10–20 分钟学习计划、1/3/7/14 天间隔复习、5 级掌握度、家长摘要、教师离线班级报告（本地汇总、匿名、不排名）、5 维语义评分表、300 卡规则预审、420 探针回归校准、375 行人工复核工作台、600 行音频生产权属清单与合成教师班级报告样例。全部新增内容与模拟数据仍为自有原创 / AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据、真人教师评分与随包原创音频仍为 0。

## 2. 冻结基线（与 v1.82 一致）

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

## 3. v1.83 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 学习引擎 2.0 | `src/cijie/learning_loop_v183.py` | 六学段 × 7 维能力图谱、四条入口路径、28 题定级、每日计划、间隔复习、5 级掌握度、家长摘要、教师离线班级报告、语义预审/校准/工作台/音频清单；API 已纳入 `cijie.__init__`，新 `build_daily_plan` 以 `build_daily_plan_v183` 别名导出，不覆盖既有复习 API |
| 离线学习闭环应用 | `dist/cijie-learning-loop-v1.83.html` | 343,858 字节；SHA-256 `ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7`；无网络、无第三方资源、0 个随包音频；设备本地 `speechSynthesis` 朗读/听写降级；状态存 `localStorage`（`cijie_learning_loop_v183_state`）；含定级、每日计划、听音选词/听句选义/听写、到期/错词/新词队列、家长摘要、教师离线班级报告（粘贴/导入 JSON、导出 CSV） |
| 应用构建与审计 | `reports/v1.18/learning_app_build_v183.json`、`learning_app_audit_v183.json` | **20 项审计全部通过**：6 学段、15,753 词、6×7 能力图谱、4 入口、28 题、G1–G7 各 4 题、复习策略、600 行音频清单、5 维评分表、边界标志、HTML 哈希、离线干净、无禁用宣称、Node JS 语法检查 |
| 可打印指南与教师样例 | `dist/cijie-learning-loop-guide-v1.83.md`、`dist/cijie-teacher-class-sample-v1.83.md` | 学习闭环使用说明；合成教师班级报告样例（SYN-S01/S02，非真实学生数据） |
| 语义预审 | `docs/SEMANTIC_QA_v1.83.md`、`reports/v1.18/semantic_precheck_v183.json` | 300 卡表面 + 跨卡规则预审，0 卡标记；仅覆盖目标词、占位符、中英混入、超长、空译文、跨卡重复 |
| 语义回归校准 | `reports/v1.18/semantic_calibration_v183.json` | 60 卡 × 7 条件 = 420 探针：规则可检出召回 1.0、干净误报 0.0、语义错配复制检测 1.0、新造语义错配规则检出 0.0；合成探针，不是真人评分 |
| 人工复核工作台 | `reports/v1.18/review_workbench_v183.csv`、`.json`、`docs/REVIEW_WORKBENCH_v1.83.md` | UTF-8 BOM；1 表头 + 375 行；全部 `pending_human_review`、已复核 0；AI 仅给 `suggested_only_not_human_review` 处置提示，不冒充人工结论 |
| 音频生产权属清单 | `reports/v1.18/audio_manifest_v183.csv`、`.json`、`docs/AUDIO_MANIFEST_v1.83.md` | 600 行（300 单词 W001–W300 + 300 句 S001–S300）；全部 `pending_own_recording_or_buyout_license`、`bundled=false`；随包音频 0 个 |
| 教师离线班级报告 | `docs/TEACHER_CLASS_REPORT_v1.83.md`、`reports/v1.18/teacher_class_report_sample_v183.json` | 2 名合成学生；本地汇总、匿名编号、不排名、不预测成绩、不替代教师观察；不依赖账号或云端 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.83.md`、`reports/v1.18/project_health_v183.json` | 冻结数字、学习引擎、应用审计、语义预审/校准、工作台、音频清单、教师样例、内容 lint 基线与已知缺口汇总 |
| 文档一致性 | `reports/v1.18/doc_consistency_v183.json` | 45 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v183.json` | 29 项全部通过：v1.75 冻结块与 v1.78–v1.82 历史块保留，v1.83 当前块唯一 |
| 升级与边界文档 | `docs/UPGRADE_NOTES_v1.83.md`、`docs/LEARNING_LOOP_v1.83.md`、`README.md`、`CHANGELOG.md`、`docs/MODEL_CARD.md`、`docs/DATA_CARD.md`、`docs/ROADMAP.md`、`docs/LEXICON.md`、`docs/GRADE_ALIGNMENT.md`、`docs/SDK_AND_API.md` 等 | 当前版本统一为 v1.83，历史版本块保留 |
| 版本元数据 | `pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`、`src/cijie/NOTICE`、`src/cijie/__init__.py` | 版本 `1.83.0`；NOTICE 三处字节一致（含 `dist_data/cijie-1.83.0/NOTICE`） |
| 数据契约 | `dist_data/cijie-1.83.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.83.0`；11 档 31,100 行；NOTICE 与根 NOTICE 同步 |
| 重建与测试 | `scripts/rebuild_v183.py`、`tests/test_v83.py`、旧测试当前版本断言滚动 | 一键重建全部步骤通过；`test_v83` 13 项通过；全量 **739 项运行、737 通过、2 跳过** |
| CI | `.github/workflows/ci.yml` 新增 `v183_learning_loop_semantic_qa` job | Python 3.11 + Node 20：全量重建、审计、语义质检、数据契约、守卫与 `test_v83` |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 阶段包 / 证据包 / SHA256SUMS） | 打包后校验 SHA-256 与 GitHub API 核验 |

## 4. 质量数字

- 学习闭环：6 学段不重叠覆盖 15,753 词；6×7 能力维度；4 条多入口路径（零起点、小学三年级、初中七年级、高中起点）；28 题定级、G1–G7 各 4 题；1/3/7/14 天间隔复习；5 级掌握度；每日新词上限 4（小学低/中）或 5（其他学段）。
- 离线应用：343,858 字节，SHA-256 `ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7`；0 外链、0 第三方资源、0 随包音频；设备本地 `speechSynthesis`。
- 语义预审：300 卡、0 卡标记；所有卡片仍需人工按 5 维评分表复核。
- 语义回归校准：420 探针；规则可检出召回 100.0%、干净误报 0.0%、语义错配复制检测 100.0%、新造语义错配规则检出 0.0%（如实披露规则盲区）。
- 人工工作台：375 行（重复例句 80、重复译文 89、敏感语境 126、短语屈折未验证 59、中文含拉丁字母 21），全部 `pending_human_review`、已复核 0；AI 预审仅给处置建议。
- 音频清单：600 行（300 单词 + 300 句），全部待自有录制或书面买断许可，随包音频 0。
- 教师报告样例：2 名合成学生（SYN-S01/S02），`synthetic=true / human_review=false / real_student_data=false`。
- 自动化测试：**739 项运行、737 项通过、2 项跳过**（`python -m unittest discover -s tests -p "test_*.py"`）。
- 全量重建 `scripts/rebuild_v183.py` 全部步骤通过；文档一致性 45/45、历史守卫 29/29 通过。

## 5. 诚实边界

- 全部内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条、独立人工语义复核 0 条、真实可用性答卷 0**；`calibrated=false`、`calibration_gate_eligible=false`。AI 规则预审校准为合成探针，不是真人评分或学习效果证据。
- 随包原创音频 0 个；听力与朗读仅调用设备本地 `speechSynthesis`，不提供录音、语音识别或发音评测；浏览器/系统语音可用性与质量因设备而异。
- 语义规则预审无法可靠识别新造语义错配、翻译腔与学段适切性；420 探针中的 `semantic_swap` 只验证跨卡整句复制译文的检测，新造语义错配规则检出率为 0.0%，必须由真人按 5 维评分表复核。
- 全库仍有 375 行人工复核队列待处理；复核完成前不得宣称全库清零。
- G1/G2 短文原学段带可解码率平均仍为 81.81%；G4–G7 深度样板、真实逐词增量效度与真实试点仍在路线图中。
- IPA 按当前决策暂不作为完全自有版权阻塞项；沿用既有来源与 NOTICE 声明。
- 学段能力图谱为项目原创能力梯度设计，不是官方课标或教材目录，也不宣称官方覆盖率；不宣称提分或绝对零法律风险；律师意见、软著、商标、时间戳/DOI 尚未办理。