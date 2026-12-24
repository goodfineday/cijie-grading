# 软件著作权登记材料清单（v1.40）

> 本清单是准备建议，不代表已提交或已获登记；具体材料以中国版权保护中心最新要求为准，不构成法律意见。

## 1. 建议登记对象

- 软件名称建议：**词阶 CiJie 英语词汇分级与学习材料生成系统 V1.40.0**（以实际申报名为准）。
- 版本号：V1.40.0；开发完成日期：2026-12-24；首次发表：如已上传 GitHub Release，可按实际日期填写。
- 权利取得方式：原始取得；权利范围：全部权利。

## 2. 源代码材料

- 源程序前后各连续 30 页（不足 60 页提交全部），页眉标注软件名称与版本号，页码连续。
- 建议选取：`src/cijie/scoring.py`、`grade_alignment.py`、`child_language.py`、`child_extension_v136.py`、`child_extension_v139.py`、`curriculum_topics.py`、`curriculum_probes.py`、`autolabel.py`、`pos_extra.py`、`pos_core_g1.py`、`frequency.py`、`study_plan.py`、`core_content*.py`、`senses_phrases*.py` 及 `scripts/build_lexicon.py`、`scripts/build_frequency_profile_v135.py`、`scripts/build_topic_index_v140.py`、`scripts/curriculum_alignment_v140.py`、`scripts/export_data_contract_v140.py`。
- 每页不少于 50 行（除最后一页）；不得包含第三方版权代码原文；MIT 第三方片段需保留原许可声明。

## 3. 说明书材料

- 软件说明书（操作说明、功能模块、运行环境、算法流程）：可基于 `README.md`、`docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.40.md`、`docs/CURRICULUM_ALIGNMENT_v1.40.md`、`reports/v1.18/RELEASE_REPORT_v1.40.0.md` 整理。
- 重点描述：**CGF-1.4 六维评分 → GAI-1.2 学段对齐 → 儿童池 800（功能词 122 + 原有核心 512 + 原创扩展/基础语义集 tier 2 共 237 候选；G1 400 / G2 400；自动主题仅诊断；补充词证据地板）→ 课程优先选词（锁定 G1+G2，再按 `zipf − 0.012×GAI` 从 G3–G5 补足）→ 11 档原创学段量级预设（全部 100% 核心内容、全部无敏感标记、CJI 均值与中位严格递增）→ 17 个原创课程话题多标签索引 + 4 套原创 K12 覆盖探针 → CiJie-Original-Frequency-1.4 自建词频 → 原创学习计划/资料生成 → v1.40 数据契约**完整链路。
- 截图建议使用不含第三方词典/教材内容的本地演示界面。

## 4. 权属与原创证明材料

1. 源码与数据版本记录：Git 提交历史、`CHANGELOG.md`、各版本 Release 记录。
2. 学段校准证明：`src/cijie/child_extension_v136.py`、`src/cijie/child_extension_v139.py`、`src/cijie/child_language.py`、`src/cijie/grade_alignment.py`、`src/cijie/core_content_v137.py`、`src/cijie/core_content_v138.py`、`src/cijie/core_content_g1.py`（v1.40 `second` 例句微调）、`tests/test_v41.py`、`tests/test_v42.py`、`tests/test_v43.py`、`reports/v1.18/ai_teacher_review_v136.json`（注明 synthetic，非真人）、`reports/v1.18/curriculum_alignment_v140.json`。
3. 词频模型说明：`reports/v1.18/own_frequency_v135.json`（公式、先验、覆盖、来源计数；本轮未变）。
4. 原创语料证明：`data/own_corpus/manifest.tsv`（65 篇、`ORIGINAL`、SHA-256）与 `reports/v1.18/corpus_manifest_audit.json`。
5. 来源自检：`reports/v1.18/provenance_v133.json`、`data/provenance_matrix.json`、`NOTICE`（v1.40 补充声明）。
6. 原创内容证明：`data/cijie_core_content.tsv`（9,511 条）、`data/cijie_senses_phrases.tsv`（649 条）、`reports/v1.18/core_content_audit.json`、`reports/v1.18/ai_editorial_review_v133.json`（注明 synthetic，非真人）、`reports/v1.18/ai_pre_review_v132.json`（0 标记）。
7. 话题与探针证据：`src/cijie/curriculum_topics.py`、`src/cijie/curriculum_probes.py`、`data/cijie_word_topics.tsv`（4,589 行）、`reports/v1.18/word_topics_v140.json`、`dist_data/cijie-1.40.0/word_topics.jsonl`。
8. 第三方组件清单：MIT 源码、CMUdict（BSD 风格）、Misaki lexicon（Apache-2.0）；默认版 IPA 如随软件发行，需保留 `NOTICE` 致谢；clean-room 版不含第三方 IPA 字符串。

## 5. 提交前检查（建议）

- [ ] 确认申报材料中**不包含**教材单元标题、目录、课文、例题、阅读理解或教材专属角色名。
- [ ] 确认未使用“配套/同步教材”“官方指定”“官方课标词表”等字样；学段预设仅表述为“原创可配置累计预设，用于近似对标常见词汇量目标”；17 话题仅表述为“原创课程话题索引，非教材目录”。
- [ ] 确认 4 套 K12 探针不被宣传为“官方词表”或“官方覆盖率”；对外只能称“原创方向性自检”。
- [ ] 默认版如商用发行：保留 CMUdict/Misaki 致谢；或选用 clean-room 词库以完全不含第三方 IPA 字符串。
- [ ] 如计划商标注册：核查第 9/41/42 类是否已被在先注册，再做检索与申请（本项目未做商标检索）。
- [ ] 由执业律师/代理机构做一次正式法务复核；本清单不构成法律意见。
- [ ] 不建议宣称“零法律风险”“真人验证”或“官方大纲全覆盖”。

## 6. 本轮新增可主张的原创点

- **课程优先选词算法**：`priority = zipf − 0.012×GAI`，锁定 G1+G2 后从 G3–G5 补足累计预设；含可审计的系数选择理由与对比边界。
- **G1/G2 基础语义集**（9 词，`FOUNDATIONAL_SETS`）：在 400/400 结构不变的前提下修正基础数词/序数词/颜色词缺失。
- **17 个原创课程话题多标签索引**（47 条归并规则、4,589 条 word-topic）：从 40 个细主题到课程话题的可解释映射与多标签扫描（精确 + 屈折基 + 复合规则）。
- **4 套原创 K12 覆盖探针**与“方向性自检、非官方词表”的披露模板（含 `senior_advanced` 诚实边界）。
- **53 个高频词性修正**（39 动词 + 14 形容词）及 `POS_OVERRIDES` 最高优先机制。
- **v1.40 数据契约新增 `word_topics.jsonl` 与每词 `topics` 字段**，并完整刷新诊断报告链（核心审计、AI 预审、来源、清洁室、边界、学习计划、深度审计、基线检查）。