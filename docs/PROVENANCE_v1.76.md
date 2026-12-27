# v1.76 来源与权属台账

日期：2026-12-27。性质：工程留痕与登记准备材料，**不构成法律意见**。

## 1. 权利分层

- 代码（`src/`、`scripts/`、`tests/`）：MIT。
- 词库、算法规范、原创释义/例句/中文译文、义项/短语、用法提示、短文、题目、话题规则、文档：CiJie Original Content License 1.0。
- IPA：按用户决定暂不作为完全自有版权阻塞项；来源为 CMUdict / 拼写变体 / Misaki（Apache-2.0）转换与 52 条手工校订，保留 NOTICE，不宣称 IPA 全部原创。

## 2. 全内容层逐条台账

`reports/v1.18/full_content_provenance_v176.tsv/.json` 共 **23,524 行**（用法覆盖 2,852 词，短文 91 篇）：

| 层 | 行数 | origin | license | synthetic / human_review |
|---|---:|---|---|---|
| 核心释义/例句/译文 | 15,753 | cijie_original_authorship | CiJie-Original-Content-1.0 | true / false |
| 用法提示 | 3,145 | 同上 | 同上 | true / false |
| 义项与短语 | 4,535 | 同上 | 同上 | true / false |
| 短文 | 91 | 同上 | 同上 | true / false |

- `unattributed_core=0 / unattributed_usage=0`；全部行均标注原创来源与许可。
- 核心层另保留 `data/cijie_core_provenance.tsv`（15,753 行，含 AI 辅助、许可与来源模块）。

## 3. 来源批次与可复现

- 用法批次：v1.52–v1.71 累计（v1.71 新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条）；`scripts/export_usage_v171.py` 可重建（3,145 条 / 2,852 词）。
- 义项/短语批次：`src/cijie/senses_phrases_v176.py`、`senses_phrases_v176_a.py`、`senses_phrases_v176_b.py`（v1.76 新增 61 条义项 + 74 条短语，覆盖 40 个 G6 高中核心实词）；`scripts/export_senses_phrases_v167.py` 重建（4,535 条）。
- 教师包：`src/cijie/teacher_pack.py`，确定性 ZIP；内容来自已登记的核心/用法/义项/短语/短文，不引入新第三方文本。
- 词频：自建公版（Project Gutenberg 版权到期，977 本，文本未分发）+ 65 篇原创语料；未使用 wordfreq 或第三方频率表。
- 书面表达红线：不照搬教材单元标题、目录、课文、例题、阅读理解、角色名；不写“配套/同步教材”。

## 4. 拟人/模拟声明

- 所有 AI 辅助生成内容（例句、译文、用法、义项、短语、短文、教师指南）均 `synthetic=true / human_review=false`。
- AI 模拟审校、模拟专家评审、CAT 与学习增益模拟均不是真人；`calibration_gate` 拒绝模拟数据进入正式校准。
- 真实学生数据、真人教师双评均未开展。

## 5. 未完成的法律动作

- 软著、作品登记、商标检索/注册、可信时间戳/公证、真人律师意见、伦理审批、预注册、DOI 均未办理。
- 本文件不构成法律意见；商业发布前请律师审阅，不宣称“完全版权已确权”或“绝对零法律风险”。

## v1.76 证据分级字段

- `evidence_level=synthetic_ai_assisted`：每条内容仍为 `synthetic=true / human_review=false`；证据分级画像随数据契约与阶段包 manifest 一并分发，便于下游读取。

