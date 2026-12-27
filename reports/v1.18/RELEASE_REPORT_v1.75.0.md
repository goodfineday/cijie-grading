# 词阶 CiJie v1.75.0 发布报告

发布日期：2026-12-27  
仓库：`https://github.com/goodfineday/cijie-grading`  
版本：`1.75.0`（上一正式版 `1.74.0`）  
主题：**高中 G6/G7 深度再补 + 30 条高中用法 + 初中/高中双学段教师包与 AI 模拟端到端走查 + 全层台账/模拟证据链同步重建**

> 诚实边界：全部新增义项、短语、例句、中文译文与用法提示均为本项目 AI 辅助原创并经规则校验，统一 `synthetic=true / human_review=false`，**不是真人审校**。本版仍**没有真实学生数据、没有真人教师双评、没有伦理批准/监护人同意、没有律师意见/软著/商标/DOI**，不宣称绝对零法律风险。11 档预设与缺口队列是项目原创量级锚点与优先级工具，不是官方课标或考试范围。IPA 按用户决定暂不作为完全自有版权阻塞项。

## 1. 版本内容

- **高中学段义项/短语再扩层**：新增 `src/cijie/senses_phrases_v175.py`、`senses_phrases_v175_a.py`、`senses_phrases_v175_b.py`，覆盖 40 个 G6/G7 高中核心学术/多义实词（28 个 G6 + 12 个 G7），新增 **61 条义项 + 74 条短语 = 135 条**；义项/短语总量 **4,419 条（1,873 义项 + 2,546 短语）**，G6 861 / G7 197，全部含唯一原创中文译文，`duplicate_zh=0`。
- **G6/G7 用法补强**：新增 `sources/v1.75/usage_new_a.txt` **30 条**原创用法（27 个 G6 + 3 个 G7）；用法层总量 **3,115 条 / 2,852 词**，分学段 G6 389 / G7 137，top2000 / top3000 / top5000 覆盖 **95.95% / 83.47% / 55.08%**，例句与中文译文全覆盖。
- **代表新词**：experience、conversation、influence、difference、importance、comfortable、permission、everywhere、thoroughly、delightful、disappointment、department、distribution、experienced、accordingly、educational、additional、intellectual、settlement、association、extraordinary、intelligent、invitation、neighborhood、community、reasonable、attractive、consequently、unfortunately、considerably、deliberately、industrial、institution、previously、significance、commercial、inspiration、applicable、significant。
- **学段深度**：`junior_core` 用法 100.0% / 义项 **52.44%** / 短语 **60.28%** / 话题 54.56%；`senior_basic` 用法/义项/短语 **85.83% / 38.90% / 43.53%**；`senior_selective` **84.74% / 37.94% / 42.48%**；`senior_core` **78.23% / 34.40% / 38.60%**；`junior_basic` 义项 55.50% / 短语 63.50%；缺口队列降至 **1,070 词**、三层完整 **730 词（40.56%；缺用法 0 / 缺义项 856 / 缺短语 715）**。
- **双学段教师产品包**：`teacher-pack` 生成初中 `junior_core` 40 词（用法 40 / 义项 18 / 短语 25 词）与高中 `senior_core` 40 词（用法 40 / 义项 40 / 短语 40 词）两个演示包，各 7 文件（含自包含 A4 `print_pack.html`）+ ZIP；`teacher_pack_review_v175.json` 共 **22/22** 项检查通过、AI 模拟教师评分 **4.583/5**、`real_classroom_trial=false`。
- **AI 模拟端到端走查**：新增 `scripts/teacher_workflow_walkthrough_v175.py` 与 `docs/TEACHER_WORKFLOW_WALKTHROUGH_v1.75.md`，4 个 AI 模拟 persona 走查双学段教师包、40/40 词 SDK 检索与 2 条 CAT 流程（各 18 题），`checks_ok=true`、`synthetic=true / human_review=false`。
- **全层台账与模拟审校**：`full_content_provenance_v175` 与 `content_review_ledger_v175` 均 **23,378 行**（核心 15,753 + 用法 3,115 + 义项短语 4,419 + 短文 91）；未归因 0，全部 `human_review=false`；500 条分层 AI 模拟双评均分 **4.984**、below4=0、精确一致率 0.988、PABAK 1.0。
- **产品与验证**：CAT 模拟（600×120，平均 18.185 题、RMSE 0.3457）与学习增益模拟（240 人、增益差 4.2978、d=0.8104、保持差 2.7716）保持 `calibration_gate.eligible=false`；`junior_core` 独立留出 65.0%（52/80）与 `senior_core` 98.06%（101/103）如实披露；5 位 AI 模拟专家面板综合 4.0/5、readiness=`research_prototype_pre_pilot`。
- **学段学习包**：31,100 行（核心 31,100、含义项 10,839、含短语 12,475、含用法 23,128）；数据契约 `senses_phrases=4,419`、`usage_notes=3,115`。
- **跨 11 档缺口队列**：`preset_gap_queues_v175` 覆盖 11 档预设，总缺口行 23,314；`junior_core` 1,070 / `senior_basic` 2,171 / `senior_core` 2,659 / `cet6_core` 5,151，不使用 holdout 选词。

## 2. 验证结果

| 检查 | 结果 |
| --- | --- |
| `python scripts/rebuild_v175.py` | **ALL STEPS PASSED**（28 步：核心 23 + 数据契约/阶段包 2 + 报告 3） |
| `python scripts/doc_consistency_v175.py` | **ok=true，63 项检查，issues=[]** |
| `python -m unittest discover -s tests -p "test_*.py"` | **Ran 626 tests OK（skipped=2）**；新增 `tests/test_v75.py`（11 项），旧测试活数据口径同步、历史冻结报告断言保持原值 |
| `quality_audit_v175.json` | `passed=true`；核心 15,753 / 用法 3,115 / 义项短语 4,419 缺译文 0 / 重复英文例句 0 / 重复中文译文 0 / 校验失败 0 |
| `full_content_provenance_v175.json` | 23,378 行，未归因 0 |
| `ai_human_sim_review_v175.json` | 500 条，均分 4.984，`synthetic=true / human_review=false` |
| `holdout_eval_v175.json` | `used_for_selection=false`；`junior_core` 65.0%（52/80）短板未粉饰 |
| `teacher_pack_review_v175.json` | `checks_ok=true`，22/22 项通过，2 个演示包，`real_classroom_trial=false` |
| `teacher_workflow_walkthrough_v175.json` | `checks_ok=true`，4 个模拟 persona，2 条 CAT 流程完成 |
| wheel 安装冒烟 | 版本 `1.75.0`、义项短语 `1873/2546/4419`、历史来源与 CAT CLI 正常（见发布记录） |

## 3. 资产清单

- `dist/cijie_grading-1.75.0-py3-none-any.whl`
- `dist/cijie_grading-1.75.0.tar.gz`
- `dist/cijie-1.75.0-data-contract.zip`（数据契约 + 11 档学段包）
- `dist/cijie-1.75.0-stage-packs.zip`（11 档 / 31,100 行）
- `dist/cijie-1.75.0-evidence-pack.zip`（报告、台账、文档、脚本、测试与 `SHA256SUMS.txt`）
- `dist/SHA256SUMS_v1.75.0.txt`（五个资产 SHA-256 的权威值）

## 4. 来源与登记草稿统计

- IP 资产清单：`ip_asset_manifest_v175.json`：**1,278 个文件、77,721,145 字节**，combined SHA-256 `a3f49f45b729035c5a002d2fe513ceadd8b06f718261730678042a80c26399bf`。
- 登记草稿：`registration_stats_v175.json`：源码 242 文件 / 49,552 行（约 992 页）；脚本 388 文件 / 60,275 行；测试 74 文件 / 10,422 行；Markdown 文档 335 文件 / 20,086 行；`submitted=false`。

## 5. 未完成事项（必须如实保留）

1. 真实学生匿名试点与 ≥300 人真实校准（`calibration_gate.eligible=false` 不得绕过）。
2. 真人教师双评 500 条（当前 500 行为空白工作表与 AI 模拟）。
3. 伦理审查、学校审批、监护人同意、学生 assent 与 DPIA 实施。
4. 软件著作权、作品登记、商标、时间戳/公证、真人律师意见、Zenodo DOI。
5. 第三方 IPA 来源披露保持现状（CMUdict 14,609 / spelling variant 37 / Misaki 1,055 / manual 52）。
6. 下一轮内容建设仍按跨 11 档缺口队列补齐：优先 `junior_core` 的 856 个缺义项/715 个缺短语词与 `senior_core` 的 2,659 个缺口词；不以覆盖数字替代真实效度证据。

详见 `docs/UPGRADE_NOTES_v1.75.md`、`docs/GRADE_DEPTH_PROFILE_v1.75.md`、`docs/GRADE_GAP_QUEUES_v1.75.md`、`docs/PROJECT_HEALTH_v1.75.md`、`docs/TEACHER_PACK_REVIEW_v1.75.md`、`docs/TEACHER_WORKFLOW_WALKTHROUGH_v1.75.md`、`docs/AI_EXPERT_PANEL_REVIEW_v1.75.md`。