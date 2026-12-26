# 词阶 CiJie v1.69.0 发布报告

发布日期：2026-12-26
版本：v1.69.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.69.0 在保持分级算法、主词库和完全自有/可控来源红线不变的前提下，把用法易错层扩至 **2,645 条 / 2,401 词**（top2000 覆盖 **94.20%**）、话题索引扩至 **9,314 行 / 8,848 词（56.17%）**，新增 **CAT 自适应测评原型**与**学习增益/真实试点分析接口**（均带 `calibration_gate` 与真实数据 attestation 护栏），并补齐短文预教清单、复核优先队列、500 条分层 AI 模拟审校、21,784 条审校台账、5 位 AI 模拟专家评审与 v1.69 法务/治理材料。**真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/时间戳与 DOI 仍全部未完成；所有模拟结果如实标注 `synthetic=true / human_review=false`，不宣称绝对零法律风险。**

## 2. 核心数据对比

| 指标 | v1.68.0 | v1.69.0 |
|---|---:|---:|
| 核心词库 | 15,753 | 15,753（冻结） |
| 核心释义/例句/中文译文 | 15,753（100%） | 15,753（100%；11 条定点修复） |
| 用法易错层 | 2,581 条 / 2,337 词 | **2,645 条 / 2,401 词**（净增 64 条 / 64 词） |
| top2000/3000/5000 用法覆盖 | 93.55% / 73.87% / 46.28% | **94.20% / 75.43% / 47.56%**（内容词 94.44% / 74.49% / 45.83%） |
| 用法学段分布 G1–G7 | 215/289/1033/306/346/302/90 | **215/289/1033/322/362/318/106** |
| 义项 / 短语 / 合计 | 1,452 / 1,843 / 3,295 | 1,452 / 1,843 / 3,295（保持） |
| 话题索引 | 9,166 行 / 8,744 词（55.51%） | **9,314 行 / 8,848 词（56.17%）**（新增 104 个精选标签） |
| 分级短文 | 91 篇（每学段 13） | 91 篇（保持；新增 263 行预教清单） |
| 短文可识别率 | 99.58% | **99.58%（0.9958，0 warning/problem）** |
| 核心模板化开头占比 | 6.10% | **6.04%**（“The museum displays” 31→21 次） |
| AI 模拟审校留痕 | 21,720 | **21,784** |
| 扩展分层模拟审校 | 500 条（均分 4.9825） | **500 条（均分 4.983，below4=0）** |
| 自适应测评（模拟） | — | **600 人 × 120 题**：平均 18.185 题、RMSE 0.3457、信度 0.8789、曝光上限 25% |
| 学习增益（模拟） | — | **240 人**：增益差 4.2978（d=0.8104），延时保持差 2.7716（d=0.5219） |
| 模拟专家评审 | — | **5 位专家综合 3.9/5**，阶段 `research_prototype_pre_pilot` |
| 学段学习包 | 11 档 / 31,100 行（with_usage 19,302） | 11 档 / 31,100 行（with_usage **19,656**） |
| 独立留出 `junior_core` | 65.0%（52/80） | 65.0%（52/80，短板未变、如实披露） |

## 3. 新增与修复

- **用法层**：新增 `sources/v1.69/usage_new_01.txt`（64 条原创用法，G4–G7 各 16 条），`scripts/export_usage_v169.py` 合并去重校验；修正 `neighbourhood` 重复译文与繁体「兩万」；`data/cijie_usage_notes.tsv` 与包内副本字节一致。
- **核心定点修复**：新增 `src/cijie/content_overrides_v169.py`（11 条：`batik` 中英文人称不一致 1 条 + “The museum displays …” 模板开头 10 条改写），接入 `core_content.py`。
- **话题索引**：新增 `src/cijie/curriculum_topics_v169.py`（104 个精选标签 + 极窄 `-ics/-metry` 规则，只补空不覆盖），`scripts/build_topic_index_v140.py` 接入。
- **短文预教清单**：新增 `scripts/export_passage_preteach_v169.py`，91 篇导出 263 行；篇均超学段词 G1 7.23 / G2 5.92 / G3 2.38 / G4 2.62 / G5 1.15 / G6 0.92 / G7 0；明确为自有学段标签提示，不是官方分级或外部效度结论。
- **复核优先队列**：新增 `scripts/remediation_queue_v169.py`，标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729）。
- **CAT 自适应测评原型**：新增 `src/cijie/cat_v169.py`（EAP 能力估计、最大 Fisher 选题、SE 停时、按受测者人数比例限制曝光）与 `scripts/cat_eval_v169.py`。修复曝光上限 bug：原按累计作答数计算导致单题曝光 100%，改为 `ceil(cap × n_persons)`，无可选题时才放宽。结果：CAT 平均 18.185 题、RMSE 0.3457、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；固定 20 题为 RMSE 0.4067、信度 0.8324；最大单题曝光 0.25、使用 103 题；SE 达标停时 319 人 / 最大题数停时 281 人。`calibration_gate.eligible=false`。
- **学习增益与真实试点接口**：新增 `src/cijie/efficacy_v169.py`（pre/post/delayed 三波、增益差、Cohen's d、bootstrap CI、分学段、延时保持、真实数据 attestation 护栏）与 `scripts/efficacy_sim_v169.py`。240 名模拟学生（120/120），延时缺失 10 人（4.17%）：增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104，调整后差 4.4084）；延时保持差 2.7716（95% CI 1.3619–4.0864，d=0.5219）；分学段 G4 5.1858 / G5 3.8044 / G6 4.5620 / G7 3.8870。真实队列未 attest 被拒绝（`ok=false`）。
- **审校与专家评审**：`scripts/review_trail_v169.py` 生成 21,784 条规则台账（全部 `pass_rubric`）；`scripts/ai_human_sim_review_v169.py` 生成 500 条分层样本（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）：均分 4.983，pass≥4 为 1.0，below4=0，all5=0.942，精确一致率 0.9885，PABAK 1.0；`human_review_worksheet_v169.tsv` 500 行保持空白。`scripts/ai_expert_panel_v169.py` 生成 5 位 AI 模拟专家评审（3.9/5）。
- **治理与法务材料**：`PILOT_PROTOCOL_v1.69.md`、`CALIBRATION_POLICY_v1.69.md`、`HUMAN_REVIEW_KIT_v1.69.md`、`CONTENT_REVIEW_TRAIL_v1.69.md`、`docs/legal/` 下 `AI_SIMULATED_COUNSEL_MEMO_v1.69.md`、`DPIA_AND_DATA_GOVERNANCE_v1.69.md`、`CHAIN_OF_TITLE_AND_EVIDENCE_v1.69.md`、`TRADEMARK_AND_CLAIMS_SCREENING_v1.69.md`、`PILOT_CONSENT_TEMPLATES_v1.69.md`、`REGISTRATION_MATERIALS_v1.69.md`、`IP_COMPLIANCE_PACK_v1.69.md`、`LAWYER_REVIEW_BRIEF_v1.69.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.69.md`。
- **脚本**：新增 `export_usage_v169.py`、`export_passage_preteach_v169.py`、`remediation_queue_v169.py`、`cat_eval_v169.py`、`efficacy_sim_v169.py`、`ai_expert_panel_v169.py`、`quality_audit_v169.py`、`content_quality_audit_v169.py`、`review_trail_v169.py`、`passages_audit_v169.py`、`holdout_eval_v169.py`、`ai_human_sim_review_v169.py`、`make_human_review_kit_v169.py`、`analyze_human_review_v169.py`、`registration_stats_v169.py`、`project_health_v169.py`、`build_ip_manifest_v169.py`、`rebuild_v169.py`、`doc_consistency_v169.py`。
- **文档/元数据**：新增 `UPGRADE_NOTES_v1.69.md`、`CONTENT_QUALITY_v1.69.md`、`PROVENANCE_v1.69.md`、`COMPLIANCE_AND_CONTENT_v1.69.md`、`PROJECT_HEALTH_v1.69.md`、`AI_EXPERT_PANEL_REVIEW_v1.69.md`；同步 README/CHANGELOG/NOTICE/Data Card/Model Card/SDK/LEXICON/GRADE_ALIGNMENT/ROADMAP；版本号 1.69.0 同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`（三处字节一致）。

## 4. 审计与测试

- `quality_audit_v169.json`：`passed=true`；core 15,753 / usage 2,645 / senses+phrases 3,295 中文译文全覆盖；0 失败、0 重复例句、0 重复译文。
- `content_quality_v169.json`：核心句长均值 7.68 词、用法 8.29、义项短语 8.8；模板开头占比 6.04% / 1.85% / 2.03%；用法覆盖 top2000/3000/5000 = 94.20% / 75.43% / 47.56%。
- `passage_quality_v169.json`：91 篇，`passed=true`，可识别率 0.9958，0 warning/problem；G1/G2 超学段词占比 18.19% / 11.83%，由 263 行预教清单缓解但仍需教师判断。
- `content_review_summary_v169.json`：21,784 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v169.json`：500 条规则代理分层审校，全部 `synthetic=true / human_review=false`。
- `cat_eval_v169.json` / `efficacy_trial_sim_v169.json`：全部 `synthetic=true / human_data=false / real_evidence=false`，`calibration_gate.eligible=false`。
- `holdout_eval_v169.json`：`used_for_selection=false`；`primary_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）、`cet4_core/cet6_core` 100%。
- `registration_stats_v169.json`：src 224 文件 / 46,758 行 / 估算 936 页；scripts 252；tests 68；docs 207 篇；`submitted=false`。
- `ip_asset_manifest_v169.tsv/.json`：文件数与 combined_sha256 以最终清单 JSON 为准；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v169.py`：`ok=true`、`issues=[]`。
- 全量测试：`python -m unittest discover -s tests` → **561 tests OK（skipped=2）**；新增 `tests/test_v69.py`，同步 v56、v64–v66 旧测试的活数据口径，历史快照断言保持原值。

## 5. 未完成事项与下一步（AI 模拟专家 P0/P1）

- **P0（真实使用前必须完成）**：真实试点伦理/学校审批、监护人同意与 DPIA；用真实匿名数据完成 ≥300 人校准后再启用 CAT 或“精准”表述；提交软著/作品登记/商标/时间戳，并取得执业律师对 AI 辅助与许可的书面意见。
- **P1（未来 90 天）**：G4–G5 用法补 150–200 条并优先处理 `junior_core` 缺口词；把预教清单、复核队列、教师报告接入产品导出；完成一轮真人教师 500 条盲评并公开一致性与分歧处理结果。

## 6. 构建产物

- `dist/cijie_grading-1.69.0-py3-none-any.whl`
- `dist/cijie_grading-1.69.0.tar.gz`
- `dist/cijie-1.69.0-data-contract.zip`
- `dist/cijie-1.69.0-stage-packs.zip`
- `dist/cijie-1.69.0-evidence-pack.zip`
- `dist/SHA256SUMS_v1.69.0.txt`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.69.0`（资产与哈希以发布页为准）