# 词阶 CiJie v1.77.0 发布报告

> 发布时间：2026-12-27。版本 `1.77.0`；标签 `v1.77.0`；仓库 `goodfineday/cijie-grading`。
> 定位：在冻结主词库与 CGF-1.4 / GAI-1.2 的前提下，把三层教学目标、词性覆盖审计、深度充分度、优先缺口队列、多维内容 lint、短文可解码性、真人教师证据工具包与逐条复核状态做成可审计工程；**不继续盲目扩条目，不把 AI 模拟当真人证据**。

## 1. 本版核心交付

| 模块 | 产物 | 关键读数 |
|---|---|---|
| 三层教学目标 | `src/cijie/teaching_tiers_v177.py`、`docs/GRADE_DEPTH_PROFILE_v1.77.md` | depth / usage / recognition；`junior_core` n=1,800，depth 目标 1,454，usage 目标 314，recognition 32 |
| 词性覆盖层 | `src/cijie/lexical_overrides.py`、`lexical_metadata_audit_v177.json` | 6 条覆盖；审计 16 词，5 词实际改变，3 词移出 depth；不写回冻结主词库 |
| 优先缺口队列 | `reports/v1.18/priority_*_gap_queue_v177.tsv` | depth 33,938 行 / usage 1,180 行；11 档 + G1–G7 全覆盖；仅候选优先级 |
| 多维内容 lint | `reports/v1.18/content_lint_v177.json` | `passed=true`，blockers=0，advisories=3；四层 empty_zh / duplicate_example / duplicate_zh_strict / zh_no_cjk / zh_length_suspect 全为 0 |
| 短文可解码性 | `reports/v1.18/passage_decodability_v177.json`、`decodability_remediation_v177.tsv` | 91 篇；G1 均值 81.81% → G7 100%；31 篇低于 95% 进入修复队列 |
| 真人教师证据工具包 | `teacher_review_worksheet_v177.tsv`、`teacher_pairwise_difficulty_v177.tsv`、`analyze_teacher_review_v177.py` | 240 主评 + 24 重叠锚题（264 条，T1/T2/T3）+ 40 对比较；0 条真人评分，`status=awaiting_human_data` |
| 逐条复核状态 | `data/cijie_review_status_v177.tsv`、`src/cijie/review_status.py` | 23,524 行（core 15,753 / usage 3,145 / senses_phrases 4,535 / passage 91）；全部 `ai_simulated_pass_pending_human`、`human_reviewed=false` |
| SDK | `sdk.lookup_word`、`cijie.__init__` | 新增 `content_review_status`、`content_human_reviewed`；导出三层分类与状态查询 |
| 工程收敛 | `scripts/rebuild_v177.py`、`history_guard_v177.py`、`doc_consistency_v177.py` | 单一重建入口；历史文档守卫；文档一致性 35 项通过 |

## 2. 内容与学段读数

- 内容总量保持：主词库 15,753；用法 3,145 条 / 2,852 词；义项 1,921 + 短语 2,614 = 4,535；短文 91 篇；话题索引 9,314 行 / 8,848 词；学习包 31,100 行（含核心 31,100 / 义项 11,082 / 短语 12,794 / 用法 23,128）。
- `junior_core`：depth 义项覆盖 62.86% / 短语 64.86% / 两层都覆盖 49.66% / 充分度≥1 占 40.37% / 平均充分度 0.6087；usage 目标覆盖 100.0%。
- G1–G7 depth 义项覆盖：65.62% / 59.66% / 36.12% / **7.93%** / **4.79%** / **2.80%** / **0.45%**；G4–G7 深度不足被显式保留，未用 AI 自动灌水掩盖。
- 独立留出探针保持 v1.76 结果：`junior_core` 65.0%（52/80）短板未变；`senior_core` 98.06%（101/103）；`calibration_gate.eligible=false`。

## 3. 诚实边界与未完成项

- **没有真实学生数据、没有真人教师评分**；教师工具包是空白待填表，`real_human_data=false`，不冒充真人证据。
- **没有伦理批准/监护人同意、没有预注册、没有真实 IRT 标定**；CAT 与学习增益仍为模拟。
- **没有律师意见、软著登记、商标、可信时间戳、DOI**；不宣称“完全零法律风险”或“已完全确权”。
- IPA 按用户决定暂不作为完全自有版权阻塞项；全部 AI 辅助内容与模拟审校为 `synthetic=true / human_review=false`。
- 明确遗留：G4–G7 深度缺口、G1/G2 短文可解码性低于 95%、优先队列头部语料噪声、lint `recent_bad` 字段技术债，均在文档记录为后续内容任务。

## 4. 验证结果

| 验证 | 结果 |
|---|---|
| v1.77 全量重建 `scripts/rebuild_v177.py` | `ALL STEPS PASSED` |
| 文档一致性 `doc_consistency_v177.py` | 35 项通过，`issues=[]` |
| 历史文档守卫 `history_guard_v177.py` | `ok=true`；v1.75 历史块保持 4,419 / 3,115 / 23,378 |
| 全量单元测试 | `Ran 654 tests OK (skipped=2)`（含新增 `tests/test_v77.py` 12 项） |
| wheel 隔离安装冒烟 | `cijie.__version__=1.77.0`；`lookup_word('apple')` 返回 `content_review_status=ai_simulated_pass_pending_human`、`content_human_reviewed=False`；`review_status_summary().rows=23524` |
| 数据契约 `dist_data/cijie-1.77.0` | `lexicon_version=1.77.0`，`evidence_profile.evidence_level=synthetic_ai_assisted` |
| 学习包 manifest | `version=1.77.0`，totals 31,100 / 31,100 / 11,082 / 12,794 / 23,128 |

## 5. 发布资产（SHA-256）

| 资产 | 字节 | SHA-256 |
|---|---:|---|
| `cijie_grading-1.77.0-py3-none-any.whl` | 4,731,793 | `4602f368c501aa2dd0327ed7581f34de10668f758fb5f7a801df767da6bd42f4` |
| `cijie_grading-1.77.0.tar.gz` | 4,669,239 | `904533116f8eeed23dac387ad8a6a81d3d19aeb9288fa021d3d50e1a2a1ebb6c` |
| `cijie-1.77.0-data-contract.zip` | 17,861,242 | `3c74b0ab32851685e35af6acc29363a3a819077288442e44f9ecf35cd5da27fa` |
| `cijie-1.77.0-stage-packs.zip` | 9,909,409 | `2739204e902dec2f840a86d58761ccb0baf9c100d347b167a6d8dc11f170d1aa` |
| `cijie-1.77.0-evidence-pack.zip` | 2,593,039 | `520ba12a2789230c49c1b58705f938c747cffb6c81025f0f1d252ead10069d43` |

- 本地提交：`630f6252e772e8181c8e28b7bbcccd526f7274df`。
- GitHub Release id：`499495041`（非草稿、非预发布）；标签对象：`62ba4e36ed61e5e2b1f784b61274af041dc37992`，指向发布提交 `defc2fae7991b431a8233def1a19365d6e2e08af`；`main` 随后仅追加本发布报告，代码与数据树一致。
- Release 校验：5 个远程资产大小与 `sha256:` digest 全部与本地一致；Release 正文与本地报告 `body_match=true`；远程 `main` tree 与本地 `HEAD^{tree}` `tree_match=true`。
- Release 链接：https://github.com/goodfineday/cijie-grading/releases/tag/v1.77.0

## 6. 后续路线（不在 v1.77 假装完成）

1. 用教师工具包真正采集 T1/T2/T3 评分与 40 对比较，回收后运行 `analyze_teacher_review_v177.py`，把 `awaiting_human_data` 转为真实统计。
2. 按优先缺口队列先处理 G4/G5 高频教学实词（对队列头部去噪后），再推进 G6/G7；每批新增均走 `content_lint_v177` 与人工模拟复核。
3. 按 `decodability_remediation_v177.tsv` 先修复 G1/G2 低于 95% 的 24 篇短文，再处理 G3/G4 7 篇。
4. 采集匿名学生数据前先完成伦理审批、监护人同意/学生 assent 与预注册；在此之前保持 `calibration_gate.eligible=false`。
5. 处理 lint 技术债：将 `recent_bad` 改为读取 provenance 来源列，并对队列排序引入现代学校话题相关性权重。