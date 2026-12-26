# 词阶 CiJie v1.66.0 内容审校留痕与证据说明

更新日期：2026-12-26

## 1. 全量 AI 模拟审校留痕

- 脚本：`scripts/review_trail_v166.py`
- 台账：`reports/v1.18/content_review_ledger_v166.tsv`
- 汇总：`reports/v1.18/content_review_summary_v166.json`
- 规模：**21,367 条**
  - 核心释义/例句/译文：15,753
  - 用法易错层：2,335
  - 义项/短语：3,216
  - 分级短文：63
- 结论：全部 `pass_rubric`；审校者为 `ai_sim_teacher_v166`，`synthetic=true`、`human_review=false`。
- 边界：这是确定性规则 + AI 模拟教师逐条留痕，**不是真人审校**；不能用它宣称真人已审核。

## 2. 例句译文全量审计

- 脚本：`scripts/quality_audit_v166.py`
- 结果：`reports/v1.18/quality_audit_v166.json`，`passed=true`
  - 核心 15,753 / 15,753 含中文译文，0 失败，0 重复例句；
  - 用法 2,335 / 2,335 含中文译文，0 失败，0 重复例句；
  - 义项/短语 3,216 条中文译文全部唯一（见 `reports/v1.18/sense_translations_v166.json`）。

## 3. 语义质量 AI 模拟双评（v1.66 新增）

- 样本：`sources/v1.66/semantic_sample.json`，**120 条**分层抽样（core 38 / usage 38 / sense 16 / phrase 16 / passage 12），固定种子可复现。
- 两位 AI 模拟评分员：
  - `rater_a`：语义准确审校角色；
  - `rater_b`：教学适龄与自然度审校角色。
- 数据：
  - `sources/v1.66/rater_a.json`、`rater_b.json`（独立评分）；
  - `data/cijie_semantic_gold_v166.tsv`（合并字段 + 保守共识 min）；
  - `reports/v1.18/semantic_audit_v166.json`。
- 共识结果：均分 **4.992**，通过率 100%；4 条非满分（`ostler`、`morgue`、`casino`、`federally`，均为适龄性 4 分），保留为教师提示，不强行拉满。
- 一致性：480 个评分单元中精确一致率 **99.17%**，±1 内一致 **100%**，PABAK **0.9833**；普通二次加权 kappa 为 0.0 左右，属于评分高度偏 5 分且仅 4 处 5/4 分歧导致的“病程率悖论”，报告同时给出 PABAK 与解释，不单独用 kappa 误导。
- 发现并修复：
  1. `sharp` 用法标签 `sharp + noun` 与表语例句不匹配 → 导出层改为 `sharp enough to`；
  2. `lapidary`、`cobble` 释义务与例句不匹配/缺义项 → 补充对应义项；
  3. `federally` 中文释义“地”字生硬 → 改为“由联邦政府（资助或管理）”；
  4. `mocha`、`pueblo` 释义过简 → 明确为“摩卡咖啡”“普韦布洛（美洲原住民传统村落）”。

## 4. 短文质量审计

- 脚本：`scripts/passages_audit_v166.py`
- 结果：`reports/v1.18/passage_quality_v166.json`，`passed=true`，无 warning / problem。
- 63 篇（每学段 9 篇），全部含中文译文与 ≥2 道带答案题；
- 专有名词（126 个 token）单列后词表可识别率 99.57%；
- 超学段词占比均值：G1 21.46%、G2 11.69%、G3 3.75%、G4 3.43%、G5 1.53%、G6 0.73%、G7 0%；每篇输出 `above_grade_words` 及中文释义供预教；
- 内部 5/8-gram 重复仅作模板化自检，不等同外部查重。

## 5. 真人审校工具包（待采集）

- 工作表：`reports/v1.18/human_review_worksheet_v166.tsv`（120 行，空白评分列，不预填 AI 分数，避免锚定）；
- 说明：`docs/HUMAN_REVIEW_KIT_v1.66.md`；
- 汇总：`scripts/analyze_human_review_v166.py`，只接受两位真人完整填写，输出 `human_review_summary_v166.json`；
- 当前状态：**尚未采集任何真人评分**，`human_review` 仍为 false。

## 6. 仍存在的质量短板

1. 语义金标准仍是 AI 模拟双评（尽管角色分离、独立评分、共识合并），不是真人双盲；
2. 120 条样本不能代表全库 15,753 + 2,335 + 3,216 + 63 条内容；
3. 话题金标准仍为 98 条单评样本，话题覆盖率 53.41%；
4. 留出探针 `junior_core` 65.0% 是真实短板；
5. 低学段短文虽控制超纲词，但 G1 超学段词比例 21.46%，仍需课堂预教。