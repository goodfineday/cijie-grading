# 词阶 CiJie v1.69.0 升级说明

发布日期：2026-12-26  
上一版本：v1.68.0  
版本定位：**内容深度 + 测评与学习增益原型 + 治理证据链完善**，不改变主词库 15,753 词与 CGF-1.4 分级算法。

## 1. 本轮核心变化

### 1.1 用法易错层继续扩容：2,645 条 / 2,401 词

- 新增 `sources/v1.69/usage_new_01.txt`（64 条原创用法，G4–G7 各 16 条）。
- `scripts/export_usage_v169.py` 合并 v1.64–v1.69 全部批次，输出 **2,645 条 / 2,401 词**：
  - G1 215 / G2 289 / G3 1,033 / G4 322 / G5 362 / G6 318 / G7 106。
- 高频覆盖继续提升：
  - top2000：**94.20%**（v1.68 为 93.55%）
  - top3000：**75.43%**（v1.68 为 73.87%）
  - top5000：**47.56%**（v1.68 为 46.28%）
- 内容词覆盖：top2000 94.44% / top3000 74.49% / top5000 45.83%。
- 同步修正 2 处问题：`neighbourhood` 重复中文译文；繁体字「兩万」改为「两万」。`data/cijie_usage_notes.tsv` 与包内 `src/cijie/data/cijie_usage_notes.tsv` 保持字节一致。

### 1.2 核心内容定点修复（11 条 overrides）

- 新增 `src/cijie/content_overrides_v169.py`，接入 `core_content.py` 末尾：
  - 修复 `batik` 例句中英文人称不一致（英文 She → 中文「他」改为「她」）。
  - 改写 10 条以 “The museum displays …” 开头的模板化例句，降低开头重复。
- 核心模板化开头占比从 6.10% 降至 **6.04%**；“The museum displays” 从 31 次降至 21 次。
- 重新导出 15,753 条核心内容与 3,295 条义项/短语，中文译文全部保留。

### 1.3 话题索引扩充

- 新增 `src/cijie/curriculum_topics_v169.py`：104 个高频/学科/生活词的精选标签，以及极窄的 `-ics/-metry` 规则，仅在 v1.64/v1.67 之后补空，不覆盖已有标签。
- 结果：**9,314 行 / 8,848 词 / 覆盖率 56.17%**（v1.68 为 9,166 行 / 8,744 词 / 55.51%）。
- 方法分布新增 `v1.69_curated_high_precision: 104`。

### 1.4 短文预教清单

- 新增 `scripts/export_passage_preteach_v169.py`，对 91 篇分级短文导出超过学段标签的预教词表：
  - `reports/v1.18/passage_preteach_v169.tsv`：**263 行**（每篇超学段词去重）。
  - 各学段篇均超学段类型数：G1 7.23 / G2 5.92 / G3 2.38 / G4 2.62 / G5 1.15 / G6 0.92 / G7 0。
- 明确说明：超学段词来自本项目自有学段标签，只是课前预教提示，**不是官方分级或外部效度结论**；教师仍可按课堂情况取舍预教词。

### 1.5 复核优先队列与内容质量看板

- 新增 `scripts/remediation_queue_v169.py`：
  - 对核心层标记 **1,181 行**，导出前 300 条：high 5 / medium 447 / low 729。
  - 主要触发原因：模板化开头、译文比例异常（如中文/英文长度比极端）、标点与空格巡检等。
- `reports/v1.18/content_remediation_queue_v169.tsv` 是后续人工或 AI 精修的优先清单。

### 1.6 CAT 自适应测评原型

- 新增 `src/cijie/cat_v169.py`：EAP 能力估计、先验数值积分、最大 Fisher 信息选题、SE 停时、按受测者人数比例限制题目曝光（cap=25%，超限时先屏蔽，无题可用再放宽）。
- `scripts/cat_eval_v169.py`：600 名模拟受测者 × 120 道模拟题项的 2PL 题库，比较 CAT 与固定 20 题：
  - CAT：平均 **18.185 题**，RMSE **0.3457**，平均 SE 0.3392，经验信度 **0.8789**，95% CI 覆盖 **0.9467**；SE 达标停时 319 人，最大题数停时 281 人。
  - 固定 20 题：RMSE **0.4067**，平均 SE 0.4188，经验信度 0.8324，95% CI 覆盖 0.9600。
  - 曝光：单题最大占比 **25%**，共使用 103 题。
- 明确边界：题库、作答、真值全部为模拟，`synthetic=true / human_data=false / real_evidence=false`；`calibration_gate.eligible=false`，不能当作真实测量学验证或上线依据。

### 1.7 学习增益与真实试点分析接口

- 新增 `src/cijie/efficacy_v169.py`：
  - 支持 pre / post / delayed 三波数据；增益差、Cohen's d、bootstrap 95% CI、按学段分层、延时保持效应。
  - 真实数据护栏：没有数据来源 attestation（真实、伦理批准、监护人同意、预注册、人工审校）时拒绝输出正式结论（`ok=false`）。
- `scripts/efficacy_sim_v169.py`：240 名模拟学生（120 treatment / 120 control），延时后测缺失率 4.17%：
  - 组间增益差 **4.2978** 分（95% CI 2.9301–5.5047），Cohen's d **0.8104**，调整后差 4.4084。
  - 延时保持差 **2.7716** 分（95% CI 1.3619–4.0864，d=0.5219）。
  - 分学段增益差：G4 5.1858（d=0.9768）/ G5 3.8044（0.7184）/ G6 4.5620（0.8358）/ G7 3.8870（0.7447）。
- 全部标注 `synthetic=true / human_data=false / real_evidence=false`；真实队列未 attest 时被护栏拒绝。**模拟增益不是真实提分证据，不能用于对外宣传。**

### 1.8 AI 模拟专家评审与法务/治理文档

- 新增 `scripts/ai_expert_panel_v169.py`，生成 `reports/v1.18/ai_expert_panel_v169.json` 与 `docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`：
  - 5 位 AI 模拟专家（课程、心理测量、儿童伦理、IP、产品工程），综合自评 3.9/5，阶段 `research_prototype_pre_pilot`。
  - 全部标注 `synthetic=true / human_review=false`。
- 新增 5 份法务/治理文档（均为 AI 辅助整理，不是律师意见）：
  - `docs/legal/AI_SIMULATED_COUNSEL_MEMO_v1.69.md`
  - `docs/legal/DPIA_AND_DATA_GOVERNANCE_v1.69.md`
  - `docs/legal/CHAIN_OF_TITLE_AND_EVIDENCE_v1.69.md`
  - `docs/legal/TRADEMARK_AND_CLAIMS_SCREENING_v1.69.md`
  - 并在 `docs/legal/` 补充 v1.69 的登记材料、同意模板、律师审阅简报、IP 合规包与 AI 辅助作者记录。

### 1.9 审计、留出与数据契约 v1.69

- v1.69 全套审计脚本已产出：
  - `quality_audit_v169.json`：`passed=true`；core 15,753 / usage 2,645 中文译文全部存在，0 失败、0 重复；senses/phrases 3,295 校验通过。
  - `content_quality_v169.json`：话题、短文、用法覆盖均更新。
  - `passage_quality_v169.json`：91 篇，`passed=true`，可识别率 0.9958，0 warning/problem。
  - `holdout_eval_v169.json`：primary_core 100%、junior_core 65.0%（52/80）、senior_core 98.06%（101/103）、CET4/CET6 100%；`used_for_selection=false`。
  - `content_review_ledger_v169.tsv`：21,784 条规则审校（core 15,753 + usage 2,645 + senses/phrases 3,295 + passage 91），全部 `pass_rubric`，`synthetic=true / human_review=false`。
  - `ai_human_sim_review_v169.json`：500 条分层样本，总均分 **4.983**，pass≥4 为 1.0，below4=0，精确一致率 0.9885，PABAK 1.0。
  - `human_review_worksheet_v169.tsv`：500 行空白盲评表，尚无任何真人填写。
- 数据契约：`dist_data/cijie-1.69.0/`：lexicon 15,753、core 15,753、senses_phrases 3,295、word_topics 9,314、words_tagged 8,848、usage_notes 2,645、content_provenance 15,753。
- 学段学习包：11 档，31,100 行，`with_usage=19,656`（v1.68 为 19,302）。

## 2. 兼容性

- 数据结构与 API 向后兼容；`cat_v169`、`efficacy_v169` 为新增模块。
- 用法数量由 2,581→2,645；话题行数由 9,166→9,314；学段学习包 with_usage 由 19,302→19,656；复核台账由 21,720→21,784。
- 旧版数据契约仍保留在 `dist_data/cijie-1.68.0/`。

## 3. 如何复现

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
Set-Location 'F:\词汇分级'
python scripts\export_usage_v169.py
python scripts\build_topic_index_v140.py
python scripts\export_core_content.py
python scripts\export_senses_phrases_v167.py
python scripts\export_passage_preteach_v169.py
python scripts\remediation_queue_v169.py
python scripts\cat_eval_v169.py
python scripts\efficacy_sim_v169.py
python scripts\quality_audit_v169.py
python scripts\content_quality_audit_v169.py
python scripts\passages_audit_v169.py
python scripts\holdout_eval_v169.py
python scripts\review_trail_v169.py
python scripts\ai_human_sim_review_v169.py
python scripts\make_human_review_kit_v169.py
python scripts\analyze_human_review_v169.py
python scripts\registration_stats_v169.py
python scripts\ai_expert_panel_v169.py
python scripts\export_data_contract_v140.py
python scripts\export_stage_packs_v154.py
python scripts\build_ip_manifest_v169.py
python scripts\project_health_v169.py
python scripts\doc_consistency_v169.py
python -m unittest discover -s tests -q
```

> 必须设置 `PYTHONPATH=F:\词汇分级\src`，否则 Python 会导入已安装的旧版 `cijie` 包。

## 4. 尚未完成 / 诚实边界

- 没有真实学生数据、真人教师双评、伦理批准、预注册、律师意见；`AI 模拟专家`、`AI 模拟审校`、`CAT 模拟`、`学习增益模拟` 都不能替代真人证据。
- `synthetic=true / human_review=false` 标注贯穿全部模拟报告；`calibration_gate` 对合成/缺审数据一律 `eligible=false`。
- G4–G7 用法深度仍偏低（322 / 362 / 318 / 106 条），留出探针 junior_core 仅 65.0%，是下一阶段主战场。
- G1/G2 短文超学段词仍较多，预教清单只是缓解；真实课堂需教师判断。
- 软著、商标、时间戳/公证、DOI 均未提交；本版不宣称「完全确权」或「绝对零法律风险」；IPA 按用户决定暂不作为阻塞项。
- 本版不修改 CGF-1.4 分级模型、不调整 15,753 词主词库，避免「为新词改算法」的循环论证。