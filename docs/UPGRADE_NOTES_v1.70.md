# 词阶 CiJie v1.70.0 升级说明

发布日期：2026-12-27  
上一版本：v1.69.0  
版本定位：**教师产品包 + G4/G5 用法扩容 + 11 档学段深度画像 + 全内容层 21,944 条来源台账 + 质量治理闭环**，不改变主词库 15,753 词与 CGF-1.4 分级算法。

## 1. 本轮核心变化

### 1.1 G4/G5 用法层扩容：2,805 条 / 2,561 词

- 新增 `sources/v1.70/usage_new_01.txt`（G4 词头 80 条）与 `sources/v1.70/usage_new_02.txt`（G5 词头 80 条），共 160 条原创用法；`scripts/export_usage_v170.py` 合并输出 **2,805 条 / 2,561 词**。
- 学段分布：G1 215 / G2 289 / G3 1,033 / G4 393 / G5 447 / G6 321 / G7 107（v1.69 为 G4 322 / G5 362 / G6 318 / G7 106）。
- 高频覆盖：top2000 **95.00%**、top3000 **80.50%**、top5000 **50.76%**（v1.69 为 94.20% / 75.43% / 47.56%）；内容词覆盖 95.16% / 79.77% / 49.08%。
- 部分新条目的搭配词学段更高，按学段标签被归入 G5/G6/G7，这是规则结果而非错误。
- 修复 3 处 `l1_pitfall_zh` 表述（sadly / endless / permanent / librarian / spiritual / gradual 涉及句），保证中文自然与准确。
- `data/cijie_usage_notes.tsv` 与 `src/cijie/data/cijie_usage_notes.tsv` 保持字节一致。

### 1.2 教师产品包（teacher-pack）

- 新增 `src/cijie/teacher_pack.py`，CLI 新增 `teacher-pack`，SDK 新增 `export_teacher_pack`。
- 一次输出：`teacher_guide.md`、`preteach_list.tsv`、`usage_focus.md`、`review_checklist.md`、`passage_lesson.md`、`parent_report_template.md`、`manifest.json` 与确定性同名 ZIP。
- 支持显式 `words` 或 `preset`（默认按稳定词序均匀抽取 40 词，最多 200 词）；`passage_lesson.md` 自动匹配 3 篇原创分级短文，含译文、理解题与预教提示。
- 修复 preset 导出时 `source.type` 被覆盖为 wordlist 的 bug；用 `--preset junior_core --limit 12` 生成 `out/v170/teacher_demo/` 与 `teacher_demo.zip`。
- 教师指南与家长报告模板中的教学建议均为 AI 模拟教研建议，`synthetic=true / human_review=false`，不是真人课堂实践或临床诊断。

### 1.3 11 档学段深度画像

- 新增 `scripts/grade_depth_profile_v170.py`，读取 11 档预设，输出 `reports/v1.18/grade_depth_profile_v170.json` 与 `docs/GRADE_DEPTH_PROFILE_v1.70.md`。
- `junior_core`（1,800 词）：用法覆盖 87.56%、义项覆盖 38.11%、短语覆盖 34.94%、话题覆盖 54.56%（v1.69 未统计话题）。
- 画像只做诊断，不自动改词库；短语覆盖统一通过 `cijie.sdk._phrase_index()` 统计（修复首版把短语误当 text 字段导致 0 覆盖的问题）。

### 1.4 junior_core 缺口优先队列

- 新增 `scripts/junior_gap_queue_v170.py`，输出 `reports/v1.18/junior_gap_queue_v170.tsv/.json`。
- 仅使用预设成员 + zipf + 内容层计数，**不使用 holdout 选词**。
- 结果：1,800 词中 1,411 词至少缺一层；三层完整 389 词（21.61%）；缺用法 224 / 缺义项 1,114 / 缺短语 1,171。队列用于下一轮优先补初中义项与短语。

### 1.5 全内容层 21,944 条逐条来源台账

- 新增 `scripts/build_full_provenance_v170.py`，覆盖核心 15,753 + 用法 2,805 + 义项短语 3,295 + 短文 91 = **21,944 行**。
- 全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`；`unattributed_core=0 / unattributed_usage=0`。
- 兼容历史别名（`sharp + noun` → `sharp enough to`）并修正 base 行号，解决唯一未归因用法行。

### 1.6 复核队列降噪与质量审计

- `scripts/remediation_queue_v170.py` 将译文长度比 `translation_ratio_extreme` 阈值由 `>3.2 或 <0.85` 调整为 `>3.8 或 <0.60`，消除 5 条简洁自然译文（limit / very / edge / focus / salty）的 high 误报。
- 最新队列：flagged 1,136 / exported 300 / high 0 / medium 403 / low 733；仅剩模板化开头等低中优先级规则。
- `quality_audit_v170.json`：`passed=true`；核心 15,753 与用法 2,805 中文译文全覆盖，0 失败、0 重复例句；义项短语 3,295 校验通过；`ratio_mean` core 1.7068 / usage 1.466。
- 逐条 AI 模拟审校台账 **21,944 条**全部 `pass_rubric`；500 条分层模拟审校均分 **4.9865**、pass≥4 1.0、below4=0、精确一致率 0.991、全 5 分率 0.956，全部 `synthetic=true / human_review=false`。

### 1.7 短文、话题、学段包与独立留出

- 91 篇短文审计通过：`lemma_known_ratio=0.9958`，无 warning/problem；预教清单 263 行（G1 7.23 / G2 5.92 / G3 2.38 / G4 2.62 / G5 1.15 / G6 0.92 / G7 0）。
- 话题索引沿用 9,314 行 / 8,848 词 / 56.17%；数据契约 `dist_data/cijie-1.70.0/` 与 11 档阶段包重建：31,100 行，`with_usage=20,572`（v1.69 19,656）。
- 独立留出未参与选词：`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103）、`primary_core`/`cet4_core`/`cet6_core` 100%。
- CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457，固定 20 题 0.4067，信度 0.8789，CI 0.9467）与学习增益模拟（240 人，增益差 4.2978，d=0.8104，保持差 2.7716）仅更新脚本导入为 `cijie.cat_v169` / `cijie.efficacy_v169`，数值沿用并保持 `calibration_gate.eligible=false`。

## 2. 兼容性

- 数据结构与 API 向后兼容；`teacher_pack.py` 为新增模块；`cli.py` 新增 `teacher-pack` 子命令。
- 用法由 2,645→2,805 条 / 2,401→2,561 词；阶段包 `with_usage` 19,656→20,572；复核台账 21,784→21,944。
- 旧数据契约保留在 `dist_data/cijie-1.69.0/`。

## 3. 如何复现

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
Set-Location 'F:\词汇分级'
python scripts\export_usage_v170.py
python scripts\grade_depth_profile_v170.py
python scripts\junior_gap_queue_v170.py
python scripts\build_full_provenance_v170.py
python scripts\remediation_queue_v170.py
python scripts\quality_audit_v170.py
python scripts\content_quality_audit_v170.py
python scripts\passages_audit_v170.py
python scripts\export_passage_preteach_v170.py
python scripts\review_trail_v170.py
python scripts\ai_human_sim_review_v170.py
python scripts\make_human_review_kit_v170.py
python scripts\holdout_eval_v170.py
python scripts\cat_eval_v170.py
python scripts\efficacy_sim_v170.py
python scripts\registration_stats_v170.py
python scripts\ai_expert_panel_v170.py
python scripts\export_data_contract_v140.py --out-dir dist_data\cijie-1.70.0
python scripts\export_stage_packs_v154.py --out-dir dist_data\cijie-1.70.0\stage_packs
python scripts\build_ip_manifest_v170.py
python scripts\project_health_v170.py
python scripts\doc_consistency_v170.py
python -m unittest discover -s tests -q
```

> 必须设置 `PYTHONPATH=F:\词汇分级\src`，否则 Python 会导入已安装的旧版 `cijie` 包。

## 4. 尚未完成 / 诚实边界

- **没有真实学生数据、没有真人教师双评**；AI 模拟审校、AI 模拟教研建议、AI 模拟专家评审、CAT 模拟与学习增益模拟全部 `synthetic=true / human_review=false`，不能替代真人证据。
- `junior_core` 仍有 1,411 词至少缺一层（缺义项 1,114 / 缺短语 1,171），G4–G7 用法仍薄于 G3；独立留出 `junior_core` 65.0% 短板未变。
- 11 档预设与深度画像是原创启发式，不是官方课标或考试范围；教师包是 CLI/SDK 产物，尚未经过真人教师课堂试用。
- IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称 IPA 全部原创。
- 软著、商标、时间戳/公证、律师意见、伦理审批、预注册、DOI 均未提交/未办理；不宣称“完全确权”或“绝对零法律风险”。
- 本版不修改 CGF-1.4 分级模型与 15,753 词主词库。
