# 词阶 CiJie v1.71.0 升级说明

发布日期：2026-12-27  
上一版本：v1.70.0  
版本定位：**junior_core 用法缺口清零 + G6/G7 用法补强 + 义项/短语扩充 + 可打印教师讲义 + 全内容层 22,427 条来源/审校台账**，不改变主词库 15,753 词与 CGF-1.4 分级算法。

## 1. 本轮核心变化

### 1.1 用法层扩容：3,085 条 / 2,822 词

- 新增 `sources/v1.71/usage_new_01.txt`–`usage_new_05.txt` 共 5 个批次、284 条原创用法（8 字段管道格式，逐批校验 0 问题）：`usage_new_01/02/04.txt` 各 56 条、`usage_new_03.txt` 53 条、`usage_new_05.txt` 63 条。经导出器对全量批次幂等去重后，用法总条数由 2,805 净增至 3,085（+280）。
- 其中 224 条补齐 `junior_core` 上一轮缺口队列中的全部缺用法词，使 `junior_core` 1,800 词用法覆盖达到 **100.0%**；另 60 条补强 G6/G7 用法。
- 学段分布：G1 251 / G2 414 / G3 1,057 / G4 402 / G5 465 / G6 362 / G7 134（v1.70 为 G1 215 / G2 289 / G3 1,033 / G4 393 / G5 447 / G6 321 / G7 107；分档净变化受既有条目更新影响，合计净增 280 条）。
- 高频覆盖：top500 **100.00%**、top1000 **100.00%**、top2000 **95.90%**、top3000 **82.90%**、top5000 **54.56%**（v1.70 为 100.00% / 100.00% / 95.00% / 80.50% / 50.76%）。
- `scripts/export_usage_v171.py` 的批次列表同时包含 v1.70 与 v1.71（修复过全局替换导致 v1.70 批次丢失的数据回退风险）。
- `data/cijie_usage_notes.tsv` 与 `src/cijie/data/cijie_usage_notes.tsv` 保持字节一致。

### 1.2 义项与短语扩容：3,498 条（1,518 + 1,980）

- 新增 `src/cijie/senses_phrases_v171.py`：66 条原创多义/词性义项与 143 条原创短语（14 条与既有短语文本重复，幂等跳过；净增 129 条短语），全部含原创英文例句、中文译文与显式词锚点。
- `cijie.senses_phrases.PHRASE_BY_TEXT` 的键统一为小写（修复此前含大写字母的短语无法被 `phrase_for_text()` 命中的大小写查找 bug）。
- 义项/短语层由 3,295 条（1,452 + 1,843）增至 **3,498 条（1,518 + 1,980）**；`scripts/export_senses_phrases_v167.py` 的 origin 标注为 `cijie_original_ai_assisted_v1.71`，报告 `version` 同步为 1.71.0。

### 1.3 教师产品包（teacher-pack）A4 打印讲义

- `src/cijie/teacher_pack.py` 新增自包含 `print_pack.html`：内联 CSS + `@media print`，无外部字体、脚本或图片，面向 A4 离线打印。
- 内容包含：预教词表（前 24 词，含音标/词性/学段/中文释义）、最多 6 条用法聚焦卡片（搭配、例句、译文、易错提示）、首篇原创短文（英文 + 中文译文 + 理解题参考答案）、课堂输出任务（词库 + 造句横线）、版权与 `synthetic=true / human_review=false` 边界说明；所有数据经 `html.escape` 转义。
- `teacher-pack` 一次输出 7 个文件：`teacher_guide.md`、`preteach_list.tsv`、`usage_focus.md`、`review_checklist.md`、`passage_lesson.md`、`print_pack.html`、`parent_report_template.md`，另加 `manifest.json` 与确定性同名 ZIP。
- 用 `--preset junior_core --limit 12` 生成 `out/v171/teacher_demo/` 与 `teacher_demo.zip` 冒烟包；`print_pack.html` 已检查无外链、无脚本、无 `src=`。
- 教师指南、打印讲义与家长报告模板中的教学建议均为 AI 模拟教研建议，`synthetic=true / human_review=false`，不是真人课堂实践或临床诊断。

### 1.4 11 档学段深度画像

- `scripts/grade_depth_profile_v171.py` 读取 11 档预设，输出 `reports/v1.18/grade_depth_profile_v171.json` 与 `docs/GRADE_DEPTH_PROFILE_v1.71.md`。
- `junior_core`（1,800 词）：核心 100.0%、用法 **100.0%**（2,026 条）、义项 **39.78%**（1,142 条）、短语 **42.61%**（1,662 条）、话题 54.56%。
- 画像只做诊断，不自动改词库；短语覆盖统一通过 `cijie.sdk._phrase_index()` 统计。

### 1.5 junior_core 缺口优先队列

- `scripts/junior_gap_queue_v171.py` 输出 `reports/v1.18/junior_gap_queue_v171.tsv/.json`。
- 仅使用预设成员 + zipf + 内容层计数，**不使用 holdout 选词**。
- 结果：1,800 词中 1,354 词至少缺一层；三层完整 446 词（24.78%，v1.70 为 389 词 / 21.61%）；缺用法 **0** / 缺义项 1,084 / 缺短语 1,033。队列用于下一轮优先补初中义项与短语。

### 1.6 全内容层 22,427 条逐条来源台账

- `scripts/build_full_provenance_v171.py` 覆盖核心 15,753 + 用法 3,085 + 义项短语 3,498 + 短文 91 = **22,427 行**。
- 全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`；`unattributed_core=0 / unattributed_usage=0`。
- 义项短语来源批次统一标记为 `accumulated:v1.52-v1.71`，兼容历史别名与行号修正逻辑保留。

### 1.7 复核队列、审校与质量审计

- `quality_audit_v171.json`：`passed=true`；核心 15,753 与用法 3,085 中文译文全覆盖，缺译文 0、重复例句 0、重复译文 0；义项短语 3,498 校验失败 0；`ratio_mean` core 1.7068 / usage 1.466。
- 逐条 AI 模拟审校台账 **22,427 条**全部 `pass_rubric`（`reviewer_type=ai_simulated_teacher`，`synthetic=true / human_review=false`）。
- 500 条分层 AI 模拟双评：总均分 **4.9855**、pass≥4 1.0、below4=0、精确一致率 0.99；by_type：core n=147 / 4.9949、usage n=140 / 4.9946、sense n=61 / 5.0、phrase n=61 / 4.9918、passage n=91 / 4.9423。
- 复核优先队列：flagged 1,136 / exported 300 / high 0 / medium 403 / low 733；全部由核心模板化开头等低中优先级规则触发，红旗不等于确认错误。

### 1.8 短文、话题、学段包与独立留出

- 91 篇短文审计通过：`lemma_known_ratio=0.9958`，无 warning/problem；预教清单 263 行（G1 7.23 / G2 5.92 / G3 2.38 / G4 2.62 / G5 1.15 / G6 0.92 / G7 0）。
- 话题索引沿用 9,314 行 / 8,848 词 / 56.17%；数据契约 `dist_data/cijie-1.71.0/` 与 11 档阶段包重建。
- 独立留出未参与选词：`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103）、`primary_core`/`cet4_core`/`cet6_core` 100%。
- CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457，固定 20 题 0.4067，信度 0.8789，CI 0.9467）与学习增益模拟（240 人，增益差 4.2978，d=0.8104，保持差 2.7716）数值沿用，仅 `calibration_gate.eligible=false`，不是真实效度证据。

## 2. 兼容性

- 数据结构与 API 向后兼容；`senses_phrases_v171.py` 为新增数据模块；`print_pack.html` 为 `teacher-pack` 新增输出文件。
- 用法由 2,805→3,085 条 / 2,561→2,822 词；义项短语由 3,295→3,498 条；复核台账 21,944→22,427；教师包 6→7 个文件。
- 旧数据契约保留在 `dist_data/cijie-1.70.0/`。

## 3. 如何复现

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
Set-Location 'F:\词汇分级'
python scripts\export_usage_v171.py
python scripts\export_senses_phrases_v167.py
python scripts\grade_depth_profile_v171.py
python scripts\junior_gap_queue_v171.py
python scripts\build_full_provenance_v171.py
python scripts\remediation_queue_v171.py
python scripts\quality_audit_v171.py
python scripts\content_quality_audit_v171.py
python scripts\passages_audit_v171.py
python scripts\export_passage_preteach_v171.py
python scripts\review_trail_v171.py
python scripts\ai_human_sim_review_v171.py
python scripts\make_human_review_kit_v171.py
python scripts\holdout_eval_v171.py
python scripts\cat_eval_v171.py
python scripts\efficacy_sim_v171.py
python scripts\registration_stats_v171.py
python scripts\ai_expert_panel_v171.py
python scripts\export_data_contract_v140.py --out-dir dist_data\cijie-1.71.0
python scripts\export_stage_packs_v154.py --out-dir dist_data\cijie-1.71.0\stage_packs
python scripts\build_ip_manifest_v171.py
python scripts\project_health_v171.py
python scripts\doc_consistency_v171.py
python -m unittest discover -s tests -q
```

> 必须设置 `PYTHONPATH=F:\词汇分级\src`，否则 Python 会导入已安装的旧版 `cijie` 包。

## 4. 尚未完成 / 诚实边界

- **没有真实学生数据、没有真人教师双评**；AI 模拟审校、AI 模拟教研建议、AI 模拟专家评审、CAT 模拟与学习增益模拟全部 `synthetic=true / human_review=false`，不能替代真人证据。
- `junior_core` 用法已清零，但仍有 1,354 词至少缺一层（缺义项 1,084 / 缺短语 1,033），G4–G7 用法仍薄于 G3；独立留出 `junior_core` 65.0% 短板未变。
- 11 档预设与深度画像是原创启发式，不是官方课标或考试范围；教师包打印讲义仅完成离线冒烟，尚未经过真人教师课堂试用。
- IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称 IPA 全部原创。
- 软著、商标、时间戳/公证、律师意见、伦理审批、预注册、DOI 均未提交/未办理；不宣称“完全确权”或“绝对零法律风险”。
- 本版不修改 CGF-1.4 分级模型与 15,753 词主词库。