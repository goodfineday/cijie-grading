# 300 词 A 级深度样板 v1.79（义项 + 短语 300/300）

## 1. 口径

- **A 级基础完整**：至少具备义项或短语之一（v1.78 已达 300/300）。
- **A 级双层完整**：同时具备至少 1 条义项和至少 1 条短语（v1.78 为 242/300，v1.79 达到 300/300）。
- 补充条目放在独立 TSV `src/cijie/data/launch_depth_supplement_v179.tsv`（28 条义项 + 30 条短语），学习包构建时合并，卡片记录 `supplement_layers`，条目记录 `origin=cijie_original_ai_assisted_v1.79`；不修改冻结主内容库。

## 2. 结果

| 指标 | 数值 |
|---|---|
| 卡片总数 | 300（名词 140 / 动词 90 / 形容词 70） |
| 学段带 | G1 115 / G2 80 / G3 101 / G4 4 |
| 核心字段 / 译文 / 用法 / 词义题 / 完形题 | 300/300 |
| 义项覆盖 | 300/300 |
| 短语覆盖 | 300/300 |
| 双层完整（`depth_both_complete`） | **300/300（100.0%）** |
| 由 v1.79 补充层补齐的卡片 | 58（缺义项 28 词 + 缺短语 30 词，无重叠） |
| 拼写输出题 | 300/300 |
| 中译英自评题 | 300/300 |
| 录音脚本 | 300 行（0 个随包音频） |

## 3. 列说明（`reports/v1.18/depth_a_300_v179.tsv`）

`rank, word, grade_band, pos, gai, zipf, has_core, has_usage, sense_n, phrase_n, has_topic, has_cloze_quiz, has_production, supplement_layers, a_depth_complete, missing_layers`

## 4. 内容质量 lint

- `reports/v1.18/content_quality_v179.json`：blockers=0，warnings=1。
- 检查 1,670 条例句与译文，义项 481 条、短语 507 条、用法 382 条。
- 唯一警告：同词跨层例句复用 8 组（同一词的核心/义项/短语/用法层使用同一例句），规则 lint 不阻断，属后续真人审校可优化项；跨词重复例句为 0（同一短语挂载到多个中心词属于设计行为）。
- 全部 300 词与 58 条补充层仍为 AI 辅助原创，`synthetic=true / human_review=false`，待真人教师复核。
