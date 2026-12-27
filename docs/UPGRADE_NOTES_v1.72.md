# 词阶 CiJie v1.72.0 升级说明

发布日期：2026-12-27  
上一版本：v1.71.0  
版本定位：**junior_core 义项与短语双扩容（+144 义项 / +242 短语 / 121 个高频实词）+ 原创例译与全层台账同步 + 缺口队列再平衡**；不改变主词库 15,753 词与 CGF-1.4 / GAI-1.2 分级算法。

## 1. 本轮核心变化

### 1.1 义项与短语：3,884 条（1,662 + 2,222）

- 新增 `src/cijie/senses_phrases_v172.py` 及三组源数据模块 `senses_phrases_v172_a/b/c.py`，共 **386 条**原创内容：
  - **144 条义项**（`*.v172.*`），覆盖 121 个高频实词中的多义与词性转换，如 `race`（比赛 / 种族 / 疾行）、`stream`（小溪 / 流动）、`fortune`（运气 / 财富）、`opening`（开幕 / 空缺）、`march`（行进 / 三月）、`fancy`（精致的 / 想要）。
  - **242 条短语/搭配**，每个词至少 2 条，覆盖 G1–G6 生活、校园、自然、社会与学术搭配，如 `a piece of information`、`sufficient time`、`from top to bottom`。
- 义项/短语总量由 3,498 条（1,518 + 1,980）增至 **3,884 条（1,662 + 2,222）**；全部条目均含**唯一原创中文译文**（3,884/3,884，`duplicate_zh=0`）。
- 全部内容 `origin=cijie_original_ai_assisted_v1.72`、`synthetic=true / human_review=false`；英文例句与中文译文均为本项目原创、AI 辅助撰写并经确定性规则校验，未接外部机翻接口。
- 按学段分布：G1 366 / G2 584 / G3 701 / G4 748 / G5 705 / G6 626 / G7 154（义项与短语合计）。

### 1.2 junior_core 学段深度提升

- `junior_core`（1,800 词）：
  - 用法覆盖 **100.0%**（3,085 条用法层支撑）；
  - 义项覆盖 **46.50%**（v1.71 为 39.78%）；
  - 短语覆盖 **51.83%**（v1.71 为 42.61%）；
  - 话题覆盖 54.56%。
- `junior_core` 缺口队列由 1,354 词降至 **1,207 词**；三层完整词由 446 词（24.78%）升至 **593 词（32.94%）**；缺用法 **0** / 缺义项 **963** / 缺短语 **867**。
- 缺口队列仍只用预设成员 + 词频 + 内容层计数生成，**不使用独立留出探针选词**；`reports/v1.18/junior_gap_queue_v172.tsv` 可直接作为下一轮内容建设与教师复核排序依据。

### 1.3 其他学段画像同步

- 11 档学段深度画像全部刷新，详见 `reports/v1.18/grade_depth_profile_v172.json` 与 `docs/GRADE_DEPTH_PROFILE_v1.72.md`。
- `primary_basic`：用法 100.0% / 义项 43.40% / 短语 60.80%；`primary_core`：100.0% / 46.12% / 59.50%；`junior_basic`：100.0% / 49.44% / 55.00%。
- `senior_compulsory` 至 `cet6_core` 画像同步更新，作为高学段内容深化的基线；本轮不新增高学段用法或基础词库。

### 1.4 质量审计与模拟审校

- `quality_audit_v172.json`：`passed=true`；核心 15,753、用法 3,085 译文 100% 覆盖；缺译文 0、重复英文例句 0、重复中文译文 0；义项/短语 3,884 条校验失败 0。
- 逐条 AI 模拟审校台账 **22,813 条**（核心 15,753 + 用法 3,085 + 义项短语 3,884 + 短文 91）全部 `pass_rubric`，标注 `synthetic=true / human_review=false`。
- 500 条分层 AI 模拟双评：均分 **4.983**、pass≥4 1.0、below4=0、精确一致率 0.988、PABAK 1.0；其中 sense 均分 4.9795、phrase 均分 4.9918。**这是 AI 模拟评分，不是真人审校**。
- `content_quality_v172.json`：核心 15,753 / 用法 3,085（2,822 词）/ 义项 1,662 / 短语 2,222 / 短文 91，全部与导出一致。

### 1.5 全内容层来源台账与权属记录

- `full_content_provenance_v172.tsv/.json` 共 **22,813 行**（核心 15,753 + 用法 3,085 + 义项短语 3,884 + 短文 91），未归因 0。
- 全行 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`；义项短语源批次记为 `accumulated:v1.52-v1.72`。
- `ip_asset_manifest_v172.tsv/.json` 覆盖核心数据、完整源码、脚本、来源批次、测试、文档与顶层许可/元数据文件，**文件数、总字节数与 combined_sha256 以最终重算的 JSON 为准**。软著、作品登记、商标、时间戳/公证、律师意见均**未提交或生效**。

### 1.6 教师产品包、课标对齐与效度边界

- `teacher-pack` 继续输出 7 个文件（含自包含 A4 `print_pack.html`）+ manifest + 确定性 ZIP；`teacher_pack_review_v172.json` 11 项检查全部通过，AI 模拟教师可用性 4.5/5（非真人课堂试用）。
- 话题索引 9,314 行 / 8,848 词（56.17%）；91 篇原创分级短文与 263 行预教清单保持。
- 独立留出探针未参与选词：`junior_core` **65.0%（52/80）** 短板未变；`senior_core` 98.06%（101/103）；`primary_core`/`cet4_core`/`cet6_core` 100%。该结果提示：内容层深度提升不等于预设覆盖自动提升，后续需单独审视 `junior_core` 选词边界与探针构成，不能为了探针牺牲学段适配。
- CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）沿用上一版，保持 `calibration_gate.eligible=false`；**不是真实学生证据**。

### 1.7 复核队列与模拟专家评审

- 复核优先队列仍标记 1,136 条、导出 300 条（high 0 / medium 403 / low 733），均为核心模板化开头等规则触发，**标记不等于确认错误**。
- 5 位 AI 模拟专家评审综合 **4.0/5**，阶段 `research_prototype_pre_pilot`；`synthetic=true / human_review=false`，不构成法律意见或真人同行评议。

## 2. 兼容性

- 数据结构与 API 向后兼容；`senses_phrases_v172.py` 为新增数据模块，不修改既有 `sense_id`、短语文本或既有条目顺序。
- 义项短语 3,498→3,884 条；全层台账 22,427→22,813；其余主词库、用法、短文、话题、11 档预设均保持不变。
- 旧版 `dist_data/cijie-1.71.0/` 与报告保留为历史快照。

## 3. 如何复现

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
Set-Location 'F:\词汇分级'
python scripts\export_senses_phrases_v167.py
python scripts\rebuild_v172.py
python -m unittest discover -s tests -q
```

`rebuild_v172.py` 将依次重建核心/义项/用法/话题、深度画像、缺口队列、全层来源、预教清单、质量与内容审计、复核队列、AI 模拟审校、留出、CAT/增益模拟、登记统计、IP 清单、教师包评审、专家评审与文档一致性检查。

## 4. 诚实边界

- 仍**没有真实学生数据、真人教师双评、伦理审批、预注册、学校审批或监护人同意**；AI 模拟审校、专家评审、CAT 与增益结果均不得冒充真实证据。
- 11 档学段预设与深度画像是**原创可配置预设**，不是官方课标或教材词表；不使用“配套/同步教材”等表述。
- IPA 按用户决定暂不作为完全自有版权阻塞项；项目不宣称“完全确权”或“绝对零法律风险”。
- 本轮新增内容为原创 / AI 辅助，长尾语义与适龄性仍可能存在未被规则发现的偏差，需真人教师按复核队列抽检。

## 5. 变更文件

- 数据模块：`src/cijie/senses_phrases_v172.py`、`senses_phrases_v172_a.py`、`senses_phrases_v172_b.py`、`senses_phrases_v172_c.py`；挂接 `src/cijie/senses_phrases.py`。
- 数据导出：`data/cijie_senses_phrases.tsv`、`src/cijie/data/cijie_senses_phrases_zh.tsv`、`reports/v1.18/sense_translations_v167.json`。
- 脚本：`scripts/*_v172.py`、`scripts/rebuild_v172.py`、更新 `scripts/export_senses_phrases_v167.py`。
- 报告：`reports/v1.18/*_v172.json/.tsv`、`reports/v1.18/RELEASE_REPORT_v1.72.0.md`。
- 文档：`docs/UPGRADE_NOTES_v1.72.md`、`docs/CONTENT_QUALITY_v1.72.md`、`docs/CONTENT_REVIEW_TRAIL_v1.72.md`、`docs/COMPLIANCE_AND_CONTENT_v1.72.md`、`docs/PROVENANCE_v1.72.md`、`docs/GRADE_DEPTH_PROFILE_v1.72.md`、`docs/PROJECT_HEALTH_v1.72.md`、`docs/AI_EXPERT_PANEL_REVIEW_v1.72.md`、`docs/TEACHER_PACK_REVIEW_v1.72.md` 与 `docs/legal/*_v1.72.md`。
- 测试：`tests/test_v72.py`。
- 用法层沿用口径：**3,085 条 / 2,822 词**，top2000/top3000/top5000 覆盖 **95.90% / 82.90% / 54.56%**；AI 模拟审校与 AI 模拟教师意见**不能替代真人**教师或学生证据。
