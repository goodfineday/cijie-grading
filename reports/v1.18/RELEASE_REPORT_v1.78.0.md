# 词阶 CiJie v1.78.0 发布报告

- 发布日期：2026-12-27
- 版本：`1.78.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 主词库：15,753 词（冻结，未增删）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 上一版本：v1.77.0（GitHub Release 499495041）

## 1. 版本定位

v1.78 的重点不是继续堆词条，而是**把已有词库、原创内容与科学分级真正接成一条学生可以离线使用的每日学习闭环**，并用 300 词小升初衔接样板验证内容标准，同时把“真人证据”与“AI 合成走查”清楚分开。

## 2. 冻结基线与内容总量（与 v1.77 一致）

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

## 3. v1.78 交付物

| 产物 | 路径 | 要点 |
|---|---|---|
| 学习闭环引擎 | `src/cijie/learning_loop_v178.py` | 300 词选词/词卡、12 题启发式定级、28 天计划、6 篇阅读、试点组卷、周报摘要、深度审计行 |
| 离线学习应用 | `dist/cijie-learning-loop-v1.78.html` | 496,809 字节；SHA-256 `ee27af897b73b38af26674c0eefb09284b7eb724922b54e2ca506ca0969fc9de`；无网络、无外部资源、无内嵌音频 |
| 300 词学习包 | `reports/v1.18/launch_pack_v178.json` | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4 |
| 300 词深度表 | `reports/v1.18/depth_a_300_v178.tsv` | 300 行；`a_depth_complete=true` 242 行 |
| 原创录音脚本 | `reports/v1.18/audio_recording_script_v178.tsv` | 300 行；`pending_original_recording_or_buyout_tts_license`；0 个随包音频 |
| 空白真人试点包 | `docs/REAL_PILOT_KIT_v1.78.md`、`dist/cijie-v1.78-real-pilot-kit.html` | A/B 各 20 题、单词零重叠、`awaiting_human_data` |
| 合成流程走查 | `docs/AI_SIMULATED_WALKTHROUGH_v1.78.md`、`reports/v1.18/ai_simulated_walkthrough_v178.json` | 12 个虚构画像、8,865 次模拟交互、0 空白天；**不是学习效果证据** |
| 学习应用审计 | `reports/v1.18/learning_loop_audit_v178.json` | 17 项全部通过；JS 语法检查通过 |
| 健康总览 | `docs/PROJECT_HEALTH_v1.78.md`、`reports/v1.18/project_health_v178.json` | 汇总内容、闭环、证据与缺口 |
| 文档一致性 | `reports/v1.18/doc_consistency_v178.json` | 36 项全部通过 |
| 历史守卫 | `reports/v1.18/history_guard_v178.json` | v1.75 冻结数字未被覆盖，README 单一当前版本块 |
| 数据契约 | `dist_data/cijie-1.78.0/`（manifest / schema / JSONL / NOTICE / stage_packs） | `lexicon_version=1.78.0`；11 档 31,100 行；NOTICE 三处同步 |
| 发布资产 | `dist/`（wheel / sdist / 数据契约 / 阶段包 / 证据包 / ZIP） | 打包完成后校验 SHA-256 |

## 4. 质量数字

- 300 词基础完整口径（核心+译文+用法+双题型检索+义项或短语至少一层）：**300/300（100%）**。
- 义项与短语双层完整：**242/300（80.67%）**；缺义项 28 词、缺短语 30 词、两层都缺 0 词。
- 双题型检索：300/300 词义四选一 + 300/300 例句完形四选一，选项均四个且去重。
- 学习端阅读：6 篇 G3/G4 短文，own-band 可解码率 98.53%–100.00%，全部 ≥95%。
- 试点试卷：A/B 各 20 题，单词重叠 0。
- 学习记录：仅浏览器 `localStorage`；无网络请求、无第三方脚本/字体/图片/音频。
- 自动化测试：**585 项全部通过**（`python -m unittest discover -s tests -p "test_v*.py"`）。
- 学习闭环审计：17/17 通过；文档一致性：36/36 通过；历史守卫通过；全量重建 `scripts/rebuild_v178.py` 通过。

## 5. 诚实边界

- 全内容与学习端派生内容仍为 AI 辅助原创：`synthetic=true / human_review=false`，证据等级 `synthetic_ai_assisted`。
- **真实学生数据 0 条、真人教师评分 0 条**；`calibrated=false`、`calibration_gate_eligible=false`。
- 12 个合成画像与 63.0% 合成正确率只用于软件流程压力测试，**不是学习效果证据**，不用于宣传提分。
- 12 题定级与 1/3/7/14 天间隔是项目原创透明启发式，不是标准化心理测量、不是 IRT/Rasch、不用于高利害决策。
- 11 档预设是项目原创可配置量级口径，**不是官方课标**；300 词样板也不是官方词表。
- 0 个原创音频；应用内朗读仅调用设备/浏览器系统 `speechSynthesis`。
- G1/G2 有 31 篇短文 own-band 可解码率低于 95% 的修复队列，本版本未直接改写；学习端只选 ≥95% 的 G3/G4 篇目。
- 全库 Top 2,000/3,000 A 级深度、G4–G7 学段深度缺口仍在。
- IPA 按用户决定暂不作为完全自有版权阻塞项；律师意见、软著、商标、时间戳与 DOI 仍未办理；不宣称绝对零法律风险。

## 6. 上一版本以来的变化

- 新增学习闭环引擎、离线单文件应用、300 词深度样板、6 篇可解码阅读、28 天透明计划、12 题启发式定级与周报摘要。
- 新增 300 行原创录音脚本（0 音频）、空白真人试点工具包（A/B 卷、同意书、记录表）与 12 画像合成流程走查。
- 版本、README、MODEL_CARD、DATA_CARD、ROADMAP、CHANGELOG、CITATION、.zenodo、NOTICE、pyproject 与 SDK/LEXICON/GRADE_ALIGNMENT 文档同步到 1.78.0。
- 新增 `project_health_v178.py`、`doc_consistency_v178.py`、`history_guard_v178.py`、`rebuild_v178.py`、`tests/test_v78.py`；旧版文档一致性/历史守卫脚本在非自身版本时委派至 v1.78 检查。
- 修复小样本 `build_launch_cards(limit<60)` 的干扰项池不足问题（300 词主产物不受影响，SHA-256 不变）。

## 7. 复现命令（Windows PowerShell）

```powershell
cd 'F:\词汇分级'
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\rebuild_v178.py
python -m unittest discover -s tests -p "test_v*.py"
```

## 8. 下一阶段

P0：启动真人试点（伦理/监护人同意 → 至少 1 位教师 + 1 个班前后测与内容抽评）。P1：补齐 300 词样板 58 条单层缺口、修复 31 篇低可解码短文、继续 Top 2,000 A 级深度。P2：原创音频或合法买断 TTS、PWA/导出增强。P3：在真实数据与真人双评完成前保持现有证据等级，不升级“已验证”表述。