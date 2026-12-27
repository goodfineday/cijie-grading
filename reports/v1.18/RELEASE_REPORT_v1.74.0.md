# 词阶 CiJie v1.74.0 发布报告

发布日期：2026-12-27  
仓库：`https://github.com/goodfineday/cijie-grading`  
版本：`1.74.0`（上一正式版 `1.73.0`）  
主题：**高中学段深度补齐 + 跨 11 档预设多学段缺口队列 + 全层台账/模拟证据链同步重建**

> 诚实边界：全部新增义项、短语、例句与中文译文均为本项目 AI 辅助原创并经规则校验，统一 `synthetic=true / human_review=false`，**不是真人审校**。本版仍**没有真实学生数据、没有真人教师双评、没有伦理批准/监护人同意、没有律师意见/软著/商标/DOI**，不宣称绝对零法律风险。11 档预设与缺口队列是项目原创量级锚点与优先级工具，不是官方课标或考试范围。IPA 按用户决定暂不作为完全自有版权阻塞项。

## 1. 版本内容

- **高中学段扩层**：新增 `src/cijie/senses_phrases_v174.py`、`senses_phrases_v174_a.py`、`senses_phrases_v174_b.py`，围绕 `senior_core` 缺口队列 40 个 G6 高中核心学术/多义实词新增 **51 条义项 + 80 条短语 = 131 条**；义项/短语总量 **4,284 条（1,812 义项 + 2,472 短语）**，全部含唯一原创中文译文，`duplicate_zh=0`。
- **代表词条**：especially、particularly、development、frequently、gradually、nevertheless、collection、explanation、impression、understanding、remarkable、intelligence、instruction、friendship、assistance、connection、examination、employment、expedition、description、protection、possibility、observation、individual、mysterious、punishment、unexpected。
- **学段深度**：`junior_core` 用法 100.0% / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；`senior_basic` 义项/短语 **37.87% / 42.13%**；`senior_core` 用法 77.37% / 义项 **33.31%** / 短语 **37.17%**；缺口 1,084 词、三层完整 716 词（39.78%；缺用法 0 / 缺义项 864 / 缺短语 730）。
- **跨预设多学段缺口队列**：新增 `scripts/preset_gap_queue_v174.py`，覆盖全部 11 档预设，输出 `preset_gap_queues_v174.tsv/json` 与 `docs/GRADE_GAP_QUEUES_v1.74.md`；`junior_core` 1,084 / `senior_basic` 2,210 / `senior_core` 2,705 / `cet6_core` 5,197 缺口；不使用 holdout 选词。
- **全层台账与模拟审校**：`full_content_provenance_v174` 与 `content_review_ledger_v174` 均 **23,213 行**（核心 15,753 + 用法 3,085 + 义项短语 4,284 + 短文 91）；未归因 0，全部 `human_review=false`；500 条分层 AI 模拟双评均分 **4.984**、below4=0、精确一致率 0.9885、PABAK 1.0。
- **产品与验证**：教师包 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，自动检查 11/11 通过、AI 模拟教师评分 4.5/5、`real_classroom_trial=false`；CAT 模拟（600×120，平均 18.185 题、RMSE 0.3457）与学习增益模拟（240 人、增益差 4.2978、d=0.8104）保持 `calibration_gate.eligible=false`；`junior_core` 独立留出 65.0%（52/80）与 `senior_core` 98.06%（101/103）如实披露；角色模拟专家面板综合 4.0/5、readiness=`research_prototype_pre_pilot`。
- **学段学习包**：31,100 行（核心 31,100、含义项 10,599、含短语 12,128、含用法 22,973）；数据契约 `senses_phrases=4,284`、`usage_notes=3,085`。

## 2. 验证结果

| 检查 | 结果 |
| --- | --- |
| `python scripts/rebuild_v174.py` | **ALL STEPS PASSED**（27 步，核心 22 + 数据契约/阶段包 2 + 报告 3） |
| `python scripts/doc_consistency_v174.py` | **ok=true，62 项检查，issues=[]** |
| `python -m unittest discover -s tests -p "test_*.py"` | **Ran 615 tests OK（skipped=2）**；新增 `tests/test_v74.py`（9 项），旧测试活数据口径同步、历史冻结报告断言保持原值 |
| `quality_audit_v174.json` | `passed=true`；义项短语 4,284 条缺译文 0 / 重复英文例句 0 / 重复中文译文 0 / 校验失败 0 |
| `full_content_provenance_v174.json` | 23,213 行，未归因 0 |
| `ai_human_sim_review_v174.json` | 500 条，均分 4.984，`synthetic=true / human_review=false` |
| `holdout_eval_v174.json` | `used_for_selection=false`；`junior_core` 65.0%（52/80）短板未粉饰 |
| `teacher_pack_review_v174.json` | `checks_ok=true`，11/11 项通过，`real_classroom_trial=false` |
| wheel 安装冒烟 | 版本 `1.74.0`、义项短语 `4284`、历史来源与 CAT CLI 正常（见发布记录） |

## 3. 资产清单

- `dist/cijie_grading-1.74.0-py3-none-any.whl`（4,497,565 字节）
- `dist/cijie_grading-1.74.0.tar.gz`（4,432,411 字节）
- `dist/cijie-1.74.0-data-contract.zip`（数据契约 + 11 档学段包）
- `dist/cijie-1.74.0-stage-packs.zip`（11 档 / 31,100 行）
- `dist/cijie-1.74.0-evidence-pack.zip`（报告、台账、文档、脚本、测试与 `SHA256SUMS.txt`）
- `dist/SHA256SUMS_v1.74.0.txt`（五个资产 SHA-256 的权威值）

## 4. 来源与登记草稿统计

- IP 资产清单：`ip_asset_manifest_v174.json`：**1,223 个文件、76,968,287 字节**，combined SHA-256 `7fd1245b5ec140a962380bfa2a5ceb85dd629d3b903b179f97512936be6df549`。
- 登记草稿：`registration_stats_v174.json`：源码 239 文件 / 49,335 行（约 987 页）；脚本 364 文件 / 56,837 行；测试 73 文件 / 10,194 行；Markdown 文档 312 文件 / 18,930 行；`submitted=false`。

## 5. 未完成事项（必须如实保留）

1. 真实学生匿名试点与 ≥300 人真实校准（`calibration_gate.eligible=false` 不得绕过）。
2. 真人教师双评 500 条（当前 500 行为空白工作表与 AI 模拟）。
3. 伦理审查、学校审批、监护人同意、学生 assent 与 DPIA 实施。
4. 软件著作权、作品登记、商标、时间戳/公证、真人律师意见、Zenodo DOI。
5. 第三方 IPA 来源披露保持现状（CMUdict 14,609 / spelling variant 37 / Misaki 1,055 / manual 52）。

详见 `docs/UPGRADE_NOTES_v1.74.md`、`docs/GRADE_DEPTH_PROFILE_v1.74.md`、`docs/GRADE_GAP_QUEUES_v1.74.md`、`docs/PROJECT_HEALTH_v1.74.md`、`docs/AI_EXPERT_PANEL_REVIEW_v1.74.md`。
