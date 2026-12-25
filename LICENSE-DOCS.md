# 文档、算法规范与原创数据许可（LICENSE-DOCS）

Copyright (c) 2026 goodfineday（词阶 CiJie）

本仓库中的以下原创内容：

- `docs/` 目录下的算法规范、学段对齐说明、资料生成说明、许可与合规文档；
- `data/` 目录下的原创锚点词表（`anchor_lexicon.tsv`）、留出词表（`holdout_lexicon.tsv`）、分级词库（`cijie_lexicon.tsv`）及其原创选词候选（`lexicon_src/`）；
- `dist_data/cijie-*/stage_packs/` 学段学习包导出（由本项目原创词库、核心释义/例句、义项/短语与用法提示派生，采用同一许可）；
- `data/cijie_core_content.tsv`、`data/cijie_senses_phrases.tsv`、`data/cijie_usage_notes.tsv`、`data/cijie_core_provenance.tsv` 及其源模块 `src/cijie/core_content*.py`、`src/cijie/senses_*.py`、`src/cijie/phrases_*.py`、`src/cijie/usage_notes*.py` 中的原创释义、例句、义项、短语、用法提示与来源台账；
- `reports/` 中由本项目生成的评估报告与示例；
- `examples/` 目录下的原创示例文本；
- `README.md`、`CHANGELOG.md` 等说明性文字；
- 由本项目模板生成的词卡、练习纸、答案页与 manifest；

采用 **词阶原创内容许可 1.0（CiJie Original Content License 1.0）** 授权。  
作者保留著作权；在遵守下列条件的前提下，允许个人、教育及商业使用：

1. **允许使用**：可以免费使用、复制、修改、合并、发布、分发、再许可和/或销售上述原创内容的副本，包括用于小程序、付费课程、会员服务、出版物和 SaaS 产品。
2. **署名**：使用或改编时须保留版权声明，并注明来源「词阶 CiJie（CiJie Grading Framework / CGF）· goodfineday」，不得暗示作者为你的产品背书。
3. **不约束第三方**：本许可只覆盖本项目作者的原创内容。CMU Pronouncing Dictionary、Misaki 发音词典（Apache-2.0）及 Wang & Chen (2020) 外部常模（CC BY 4.0）等第三方组件及其生成物仍受各自条款约束，详见 `docs/PROVENANCE.md` 与 `NOTICE`；本许可不授予任何第三方内容的额外权利。本项目默认路径不使用 wordfreq，也不包含 eSpeak 音标。
4. **商标**：本许可不授予「词阶」「CiJie」「CGF」等名称或标识的商标权。
5. **无担保**：内容按“现状”提供，不附带任何明示或暗示担保；作者不对使用后果承担法律责任。

作者本人作为著作权人，不受上述许可条件限制，可自行将原创内容用于自己的小程序、课程与商业产品。

## 与代码许可的关系

- `src/cijie/**`、`scripts/**`、`tests/**` 等源代码采用 MIT 许可（见 `LICENSE`）；
- 本文件覆盖原创文档、词表、标注、示例与模板，不覆盖第三方组件。

## 独立创作声明

本仓库不包含任何教材、词典、考试大纲或商业语料库的原文词表、释义、例句或编排。  
原创选词、标注、规则、模板和学段配额均为作者独立设计；第三方来源与许可提示见 `docs/PROVENANCE.md`。  
本文件是许可声明，不构成法律意见；重大商业发布前建议由执业律师复核第三方条款与目标市场要求。