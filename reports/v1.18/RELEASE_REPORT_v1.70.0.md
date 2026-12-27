# 词阶 CiJie v1.70.0 发布报告

发布日期：2026-12-27
版本：v1.70.0（算法 CGF-1.4 / GAI-1.2 冻结；主词库 15,753 词不变）

## 1. 一句话结论

v1.70.0 在保持分级算法、主词库与完全自有/可控来源红线不变的前提下，把用法易错层扩至 **2,805 条 / 2,561 词**（G4 393 / G5 447；top2000 覆盖 **95.00%**），新增可直接交付的 **教师产品包 `teacher-pack`**（预教词表、用法重点、复核清单、原创短文课卡、家长报告模板与确定性 ZIP）、**11 档学段深度画像**、**junior_core 缺口队列**（1,411/1,800 词仍有缺口）与 **21,944 行全层来源台账**，并完成复核队列降噪、质量审计与 AI 模拟审校/专家评审收口。**真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/时间戳与 DOI 仍全部未完成；所有模拟结果如实标注 `synthetic=true / human_review=false`，不宣称绝对零法律风险；IPA 按用户决定暂不作为完全自有版权阻塞项。**

## 2. 核心数据对比

| 指标 | v1.69.0 | v1.70.0 |
|---|---:|---:|
| 核心词库 | 15,753 | 15,753（冻结） |
| 核心释义/例句/中文译文 | 15,753（100%） | 15,753（100%） |
| 用法易错层 | 2,645 条 / 2,401 词 | **2,805 条 / 2,561 词**（+160 条 / +160 词，G4 +71 / G5 +85 / G6 +3 / G7 +1 净变化） |
| top2000/3000/5000 用法覆盖 | 94.20% / 75.43% / 47.56% | **95.00% / 80.50% / 50.76%**（内容词 95.16% / 79.77% / 49.08%） |
| 用法学段分布 G1–G7 | 215/289/1033/322/362/318/106 | **215/289/1033/393/447/321/107** |
| 义项 / 短语 / 合计 | 1,452 / 1,843 / 3,295 | 1,452 / 1,843 / 3,295（保持） |
| 话题索引 | 9,314 行 / 8,848 词（56.17%） | 9,314 行 / 8,848 词（56.17%，保持） |
| 分级短文 / 预教清单 | 91 篇 / 263 行 | 91 篇 / 263 行（保持；可识别率 0.9958） |
| 全层来源台账 | — | **21,944 行**（core 15,753 + usage 2,805 + senses_phrases 3,295 + passages 91；未归因 0） |
| 复核队列 | 标记 1,181 / 导出 300（high 5） | **标记 1,136 / 导出 300（high 0 / medium 403 / low 733）** |
| 学段深度画像 | — | **11 档**；junior_core 用法/义项/短语/话题 87.56% / 38.11% / 34.94% / 54.56% |
| junior_core 缺口队列 | — | **1,411/1,800 词有缺口（389 完整，21.61%）**；缺用法 224 / 缺义项 1,114 / 缺短语 1,171 |
| 教师产品包 | — | **`teacher-pack` CLI/SDK**：6 份文件 + manifest + 确定性 ZIP |
| AI 模拟审校留痕 | 21,784 | **21,944**（全部 pass_rubric；synthetic=true / human_review=false） |
| 扩展分层模拟审校 | 500 条（均分 4.983） | **500 条（均分 4.9865，below4=0，精确一致率 0.991）** |
| 自适应测评 / 学习增益（模拟） | 18.185 题 / 增益差 4.2978 | 同前（保持 `calibration_gate.eligible=false`） |
| 模拟专家评审 | 3.9/5 | **4.0/5**（5 位 AI 模拟专家；不是真人） |
| 学段学习包 | 11 档 / 31,100 行（with_usage 19,656） | 11 档 / 31,100 行（with_usage **20,572**） |
| 独立留出 junior_core | 65.0%（52/80） | 65.0%（52/80，短板未变、如实披露） |

## 3. 新增与修复

- **G4/G5 用法扩容**：新增 `sources/v1.70/usage_new_01.txt`、`usage_new_02.txt`（各 80 条、8 字段），`scripts/export_usage_v170.py` 合并去重校验；`data/cijie_usage_notes.tsv` 与 `src/cijie/data/cijie_usage_notes.tsv` 字节一致，全部带原创中文译文，0 重复例句/译文。
- **教师产品包**：新增 `src/cijie/teacher_pack.py`（`TEACHER_PACK_SCHEMA = "cijie-teacher-pack-1.0"`），`cli.py` 新增 `teacher-pack`，`sdk.py` 新增 `export_teacher_pack` 并在 `__init__.py` 导出；支持 `words` 或 `preset` 二选一（修复 preset `source.type` 被覆盖与同时传入未报错两处问题），默认均匀抽取 40 词、上限 200 词；输出 `teacher_guide.md`、`preteach_list.tsv`、`usage_focus.md`、`review_checklist.md`、`passage_lesson.md`、`parent_report_template.md`、`manifest.json` 与 ZIP；教学建议均为 AI 模拟教研建议。
- **学段深度画像与缺口队列**：新增 `scripts/grade_depth_profile_v170.py`（11 档；修复短语覆盖误用字段，改用 `cijie.sdk._phrase_index()`）与 `scripts/junior_gap_queue_v170.py`；缺口队列仅使用预设成员 + 词频，不使用独立留出探针选词。
- **全层来源台账**：新增 `scripts/build_full_provenance_v170.py`，21,944 行全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`；兼容 `sharp + noun` 历史别名后未归因 0。
- **复核队列降噪**：`scripts/remediation_queue_v170.py` 将 `translation_ratio_extreme` 阈值由 `>3.2 或 <0.85` 调整为 `>3.8 或 <0.60`，消除 limit/very/edge/focus/salty 5 条健康译文 high 误报；结果 high 0 / medium 403 / low 733。
- **审计、留痕与专家评审**：`quality_audit_v170.json`（`version=1.70.0, passed=true`；core 15,753 + usage 2,805 + senses_phrases 3,295 中文译文 100%、0 重复例句/译文）与 `review_trail_v170.py` 21,944 条台账；`ai_human_sim_review_v170.py` 500 条分层模拟（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）；`make_human_review_kit_v170.py` 输出 500 行空白真人复核工作表和工具包；`ai_expert_panel_v170.py` 5 位 AI 模拟专家综合 4.0/5。
- **脚本**：新增 `export_usage_v170.py`、`grade_depth_profile_v170.py`、`junior_gap_queue_v170.py`、`build_full_provenance_v170.py`、`rebuild_v170.py`、`doc_consistency_v170.py`，并更新/复制 v1.70 审计、复核、效度与清单脚本。`cat_eval_v170.py` 与 `efficacy_sim_v170.py` 沿用 `cijie.cat_v169` / `cijie.efficacy_v169` 模块，保持模拟与 `calibration_gate.eligible=false`。
- **文档/元数据**：新增 `UPGRADE_NOTES_v1.70.md`、`CONTENT_REVIEW_TRAIL_v1.70.md`、`CONTENT_QUALITY_v1.70.md`、`PROVENANCE_v1.70.md`、`COMPLIANCE_AND_CONTENT_v1.70.md`、`HUMAN_REVIEW_KIT_v1.70.md`、`PILOT_PROTOCOL_v1.70.md`、`CALIBRATION_POLICY_v1.70.md`、`GRADE_DEPTH_PROFILE_v1.70.md`、`PROJECT_HEALTH_v1.70.md`、`AI_EXPERT_PANEL_REVIEW_v1.70.md` 与 9 份 `docs/legal/*_v1.70.md`；同步 README/CHANGELOG/NOTICE/Data Card/Model Card/SDK/LEXICON/GRADE_ALIGNMENT/ROADMAP；版本号 1.70.0 同步至 `__init__.py`、`pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE`（三处字节一致）。

## 4. 审计与测试

- `quality_audit_v170.json`：`passed=true`；core 15,753 / usage 2,805 / senses+phrases 3,295 中文译文全覆盖；缺译文 0、重复例句 0、重复译文 0；译文长度比均值 core 1.7068 / usage 1.466。
- `passage_quality_v170.json`：91 篇，`passed=true`，可识别率 0.9958，0 warning/problem；`passage_preteach_v170.tsv/.json` 91 篇 / 263 行。
- `content_review_summary_v170.json`：21,944 条全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。
- `ai_human_sim_review_v170.json`：500 条规则代理分层审校，均分 4.9865、pass_rate_ge4 1.0、below4=0、all5=0.956、精确一致率 0.991，全部 `synthetic=true / human_review=false`。
- `cat_eval_v170.json` / `efficacy_trial_sim_v170.json`：全部 `synthetic=true / human_data=false / real_evidence=false`，`calibration_gate.eligible=false`；CAT 平均 18.185 题、RMSE 0.3457、信度 0.8789、CI 0.9467；增益差 4.2978（d=0.8104）、保持差 2.7716。
- `holdout_eval_v170.json`：`used_for_selection=false`；`primary_core`/`cet4_core`/`cet6_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）。
- `grade_depth_profile_v170.json`：11 档；`junior_gap_queue_v170.tsv/.json`：1,800 词 / 1,411 有缺口 / 389 完整（21.61%）。
- `full_content_provenance_v170.tsv/.json`：21,944 行，未归因 0。
- `registration_stats_v170.json`：src 225 文件 / 约 4.73 万行 / 估算约 947 页；scripts 274；tests 69；docs 227 篇；`submitted=false`。
- `ip_asset_manifest_v170.tsv/.json`：文件数与 combined_sha256 以最终清单 JSON 为准；软著/作品登记/商标/时间戳/律师意见均未提交或生效。
- `doc_consistency_v170.py`：`ok=true`、`issues=[]`。
- 全量测试：`python -m unittest discover -s tests` → **573 tests OK（skipped=2）**；新增 `tests/test_v70.py`（12 项），同步 v59–v69 旧测试的活数据口径，历史快照断言保持原值。

## 5. 未完成事项与下一步（AI 模拟专家 P0/P1）

- **P0（真实使用前必须完成）**：真实试点伦理/学校审批、监护人同意与 DPIA；用真实匿名数据完成 ≥300 人校准后再启用 CAT 或“精准”表述；提交软著/作品登记/商标/时间戳，并取得执业律师对 AI 辅助与许可的书面意见。
- **P1（未来 90 天）**：按 `junior_gap_queue_v170.tsv` 前 200 词优先补初中义项与短语；继续补 G6/G7 用法；在教师包 demo 中收集真人教师反馈并迭代；完成一轮真人教师 500 条盲评并公开一致性与分歧处理结果。

## 6. 构建产物

- `dist/cijie_grading-1.70.0-py3-none-any.whl`
- `dist/cijie_grading-1.70.0.tar.gz`
- `dist/cijie-1.70.0-data-contract.zip`
- `dist/cijie-1.70.0-stage-packs.zip`
- `dist/cijie-1.70.0-evidence-pack.zip`
- `dist/SHA256SUMS_v1.70.0.txt`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.70.0`（资产与哈希以发布页为准）
