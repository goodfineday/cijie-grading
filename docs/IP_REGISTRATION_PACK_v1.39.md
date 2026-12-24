# 软件著作权登记材料清单（v1.39）

> 本清单是准备建议，不代表已提交或已获登记；具体材料以中国版权保护中心最新要求为准，不构成法律意见。

## 1. 建议登记对象

- 软件名称建议：**词阶 CiJie 英语词汇分级与学习材料生成系统 V1.39.0**（以实际申报名为准）。
- 版本号：V1.39.0；开发完成日期：2026-12-24；首次发表：如已上传 GitHub Release，可按实际日期填写。
- 权利取得方式：原始取得；权利范围：全部权利。

## 2. 源代码材料

- 源程序前后各连续 30 页（不足 60 页提交全部），页眉标注软件名称与版本号，页码连续。
- 建议选取：`src/cijie/scoring.py`、`grade_alignment.py`、`child_language.py`、`child_extension_v136.py`、`child_extension_v139.py`、`autolabel.py`、`pos_extra.py`、`pos_core_g1.py`、`frequency.py`、`study_plan.py`、`core_content*.py`、`senses_phrases*.py` 及 `scripts/build_lexicon.py`、`scripts/build_frequency_profile_v135.py`、`scripts/curriculum_alignment_v139.py`。
- 每页不少于 50 行（除最后一页）；不得包含第三方版权代码原文；MIT 第三方片段需保留原许可声明。

## 3. 说明书材料

- 软件说明书（操作说明、功能模块、运行环境、算法流程）：可基于 `README.md`、`docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.39.md`、`docs/CURRICULUM_ALIGNMENT_v1.39.md`、`reports/v1.18/RELEASE_REPORT_v1.39.0.md` 整理。
- 重点描述：**CGF-1.4 六维评分 → GAI-1.2 学段对齐（儿童池 800 = 功能词 122 + 原有核心 512 + 扩展词 229，G1 400 / G2 400；自动主题仅诊断；补充词证据地板；同带由易到难）→ CiJie-Original-Frequency-1.4 自建词频 → 11 档原创学段量级预设（全部 100% 核心内容、全部无敏感标记）→ 原创学习计划/资料生成**完整链路。
- 截图建议使用不含第三方词典/教材内容的本地演示界面。

## 4. 权属与原创证明材料

1. 源码与数据版本记录：Git 提交历史、`CHANGELOG.md`、各版本 Release 记录。
2. 学段校准证明：`src/cijie/child_extension_v136.py`、`src/cijie/child_extension_v139.py`、`src/cijie/child_language.py`、`src/cijie/core_content_v137.py`、`src/cijie/core_content_v138.py`、`tests/test_v41.py`、`tests/test_v42.py`、`reports/v1.18/ai_teacher_review_v136.json`（注明 synthetic，非真人）、`reports/v1.18/curriculum_alignment_v139.json`、`reports/v1.18/grade_migration_v138_to_v139.json`。
3. 词频模型说明：`reports/v1.18/own_frequency_v135.json`（公式、先验、覆盖、来源计数）。
4. 原创语料证明：`data/own_corpus/manifest.tsv`（65 篇、`ORIGINAL`、SHA-256）与 `reports/v1.18/corpus_manifest_audit.json`。
5. 来源自检：`reports/v1.18/provenance_v133.json`、`data/provenance_matrix.json`、`NOTICE`。
6. 原创内容证明：`data/cijie_core_content.tsv`（9,511 条）、`data/cijie_senses_phrases.tsv`（649 条）、`reports/v1.18/core_content_audit.json`、`reports/v1.18/ai_editorial_review_v133.json`（注明 synthetic，非真人）。
7. 第三方组件清单：MIT 源码、CMUdict（BSD 风格）、Misaki lexicon（Apache-2.0）；默认版 IPA 如随软件发行，需保留 `NOTICE` 致谢；clean-room 版不含第三方 IPA 字符串。

## 5. 提交前检查（建议）

- [ ] 确认申报材料中**不包含**教材单元标题、目录、课文、例题、阅读理解或教材专属角色名。
- [ ] 确认未使用“配套/同步教材”“官方指定”“官方课标词表”等字样；学段预设仅表述为“原创可配置累计预设，用于近似对标常见词汇量目标”。
- [ ] 默认版如商用发行：保留 CMUdict/Misaki 致谢；或选用 clean-room 词库以完全不含第三方 IPA 字符串。
- [ ] 如计划商标注册：核查第 9/41/42 类是否已被在先注册，再做检索与申请（本项目未做商标检索）。
- [ ] 由执业律师/代理机构做一次正式法务复核；本清单不构成法律意见。
- [ ] 不建议宣称“零法律风险”“真人验证”或“官方大纲全覆盖”。

## 6. 本轮新增可主张的原创点

- 高频功能词优先层（tier -1）与“自动主题只做诊断、不参与低龄选词”的双层儿童池选取机制。
- 11 档原创学段量级预设与 `reference` 量级说明结构（可配置、可审计、不复制官方词表）。
- `POS_OVERRIDES` 最高优先的词性修正机制与 37 个低龄/边界词修正表。
- 迁移对照表 `grade_migration_v138_to_v139.json` / `.tsv`（436 词）与完整诊断报告链。