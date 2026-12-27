# 词阶 CiJie v1.79.0 发布报告

- 发布日期：2026-12-27
- 版本：`1.79.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.78.0（GitHub Release 499545643）

## 1. 版本定位

v1.79 把 v1.78 的小升初学习闭环从“可运行的 MVP”推进为**可完整交付的 6 周衔接营**：300 词样板义项与短语双层补齐到 300/300（新增 58 条独立原创补充层，不改动冻结主词库）、新增拼写与中译英输出练习、5 级透明掌握度、错词加练、6 周 42 天排程与打印包、内容质量 lint，并保持完全自有内容与 AI 模拟标注边界。

## 2. 冻结基线与内容总量（与 v1.78 一致）

| 数据层 | 规模 | 状态 |
|---|---|---|
| 主词库 | 15,753 词 | 冻结不变 |
| 核心释义/原创例句/中文译文 | 15,753 条 | 100%，全部 `example_zh` |
| 用法易错提示 | 3,145 条 / 2,852 词 | 冻结不变 |
| 义项 + 短语 | 4,535 条（1,921 + 2,614） | 冻结不变 |
| 原创分级短文 | 91 篇（G1–G7 各 13 篇） | 冻结不变 |
| 话题索引 | 9,314 行 / 8,848 词（56.17%） | 冻结不变 |
| 11 档学段学习包 | 31,100 行 | 冻结不变 |
| 全层复核状态 | 23,524 行 | 全部 `ai_simulated_pass_pending_human / human_reviewed=false` |

学习端派生补充层：`src/cijie/data/launch_depth_supplement_v179.tsv` 58 条（28 条义项 + 30 条短语，`origin=cijie_original_ai_assisted_v1.79`，`synthetic=true / human_review=false`），仅服务 300 词样板，不改变冻结主内容库统计。

## 3. v1.79 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 学习闭环引擎 v1.79 | `src/cijie/learning_loop_v179.py` | 300 词双层补齐、拼写/中译英题、5 级掌握度更新、错词加练、6 周 42 天排程、周汇总 |
| 离线学习应用 | `dist/cijie-learning-loop-v1.79.html` | 681,825 字节；SHA-256 `1fb550dddf37002315a349e552921ca03ef3f519481cb348e284895a304dc024`；无网络、无外部资源、无内嵌音频；状态 schema 1.1 并兼容导入 1.0 |
| 300 词学习包 | `reports/v1.18/launch_pack_v179.json` | 300 卡；名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4 |
| 300 词深度表 | `reports/v1.18/depth_a_300_v179.tsv` | 300 行；`a_depth_complete=true` 300 行；义项 300 / 短语 300 / 拼写题 300 / 中译英题 300 |
| 6 周衔接营打印包 | `docs/SIX_WEEK_CAMP_v1.79.md`、`dist/cijie-v1.79-six-week-camp.html` | 6 周主题、42 天日程、家长一页纸、教师说明、6 张周复盘表、300 词分周词表 |
| 空白真人试点包 | `docs/REAL_PILOT_KIT_v1.79.md`、`dist/cijie-v1.79-real-pilot-kit.html` | A/B 各 20 题、单词零重叠、`awaiting_human_data`、`real_human_data=false` |
| 合成流程走查 | `docs/AI_SIMULATED_WALKTHROUGH_v1.79.md`、`reports/v1.18/ai_simulated_walkthrough_v179.json` | 12 个虚构画像、13,328 次交互（识别 12,041 / 63.1%；输出 1,287 / 48.3%；错词加练 2,810）、0 空白天；**不是学习效果证据** |
| 内容质量 lint | `docs/CONTENT_QA_v1.79.md`、`reports/v1.18/content_quality_v179.json` | 1,670 条例句/译文；`blockers=0`；1 类警告（8 组同词跨层例句复用，跨词重复 0） |
| 学习应用审计 | `reports/v1.18/learning_loop_audit_v179.json` | 25 项全部通过；JS 语法检查通过 |
| 应用逻辑冒烟 | `reports/v1.18/smoke_app_logic_v179.json` | 6 周 42 天计划、错词加练、Day 1 历史记录通过 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.79.md`、`reports/v1.18/project_health_v179.json` | 汇总内容、闭环、衔接营、证据与缺口 |
| 文档一致性 | `reports/v1.18/doc_consistency_v179.json` | 41 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v179.json` | v1.75 冻结数字与 v1.78 历史块未被覆盖，README 单一当前版本块 |
| 数据契约 | `dist_data/cijie-1.79.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.79.0`；11 档 31,100 行；NOTICE 三处同步 |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 阶段包 / 证据包 / SHA256SUMS） | 打包后校验 SHA-256 与 GitHub API 核验 |

## 4. 质量数字

- 300 词基础完整口径：**300/300（100%）**；义项与短语双层完整：**300/300（100%）**（v1.78 为 242/300、80.67%）。
- 输出练习：拼写题 300/300、中译英自评题 300/300。
- 6 周计划：6 周 42 天、36 学习日 + 6 复盘日（第 7/14/21/28/35/42 天，新词 0）、周新词 `[54,54,48,48,48,48]`、总复习事件 1,088、覆盖 300 词无重复。
- 掌握度：5 级（未接触/见过/能辨认/能拼写/已掌握），新词识别答对后进入拼写输出，答错降级并次日复习；错词加练最多 6 个且不重复当天计划。
- 学习应用审计 25/25 通过；内容质量 lint 1,670 条 `blockers=0`；应用冒烟通过。
- 自动化测试：**690 项通过、2 项跳过**（`python -m unittest discover -s tests -p "test_*.py"`）。
- 全量重建 `scripts/rebuild_v179.py` 通过；文档一致性 41/41 通过；历史守卫通过。

## 5. 诚实边界

- 全部内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条、真人校准 0**；`calibrated=false`、`calibration_gate_eligible=false`。
- 12 个合成画像、63.1% 合成识别正确率、48.3% 合成输出正确率仅用于软件流程压力测试，**不是学习效果证据**，不得用于宣传提分。
- 无随包原创音频（仅 300 行录音脚本，`rights_status=pending_original_recording_or_buyout_tts_license`）；无语音识别/跟读评分。
- G1/G2 共 31 篇短文原学段带可解码率仍低于 95%（平均 81.81%）；G4–G7 与 Top 2,000/3,000 A 级深度样板尚未完成。
- IPA 按当前决策暂不作为完全自有版权阻塞项；沿用既有来源声明。
- 不是官方课标或教材配套；不宣称绝对零法律风险；律师意见、软著、商标、时间戳/DOI 尚未办理。