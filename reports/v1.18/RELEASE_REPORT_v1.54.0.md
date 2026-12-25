# 词阶 CiJie v1.54.0 发布报告

- 发布日期：2026-12-25
- 版本：1.54.0（算法 CGF-1.4 / GAI-1.2 / 词频 CiJie-Original-Frequency-1.4）
- 主题：学习深度再扩容（义项/短语 3,046 条、用法 758 条）与 11 档中国学段学习包落地

## 核心结果

| 指标 | v1.53.0 | v1.54.0 |
|---|---:|---:|
| 词库词数 | 15,753 | 15,753 |
| 原创核心释义/例句 | 13,907 | 13,907 |
| 义项 / 短语 / 合计 | 1,251 / 1,615 / 2,866 | **1,331 / 1,715 / 3,046** |
| 用法易错提示 | 518（340 词） | **758（526 词）** |
| 用法层 G4–G7 条数 | 141 | **188** |
| top500 词用法覆盖 | 51.20% | **72.40%** |
| top1000 词用法覆盖 | 27.60% | **44.50%** |
| top2000 词用法覆盖 | 15.15% | **24.15%** |
| top500 词多义覆盖 | 30.80% | **36.20%** |
| 学段学习包 | — | **11 档 / 31,100 行** |
| G1–G6 核心覆盖 | 100% | 100% |
| G7 核心覆盖 | 66.36% | 66.36% |
| 全库精确重复例句 | 0 | 0 |
| 内部 8-gram 重复实例占比 | 0.17% | 0.17% |
| 小学 / 初中 / 高中 / 高中进阶探针 | 100% / 58.17% / 81.13% / 72.29% | 100% / 58.17% / 81.13% / 72.29% |
| 来源核验 | 8/8 PASS | 8/8 PASS |
| 测试 | 363 OK | **373 OK（skipped=2）** |

## 内容建设

- **用法易错层 +240 条**：`usage_notes_v154.py`（`USAGE_V154_ROWS`，来源 `cijie_original_synthetic_v1.54`）；叠加既有 518 条后共 **758 条 / 526 词**（+240 条 / +186 词）。学段分布 G1 145 / G2 126 / G3 299 / G4 74 / G5 66 / G6 28 / G7 20（G4–G7 188 条）；语域 neutral 504 / formal 170 / academic 67 / informal 17。`data/cijie_usage_notes.tsv` 与包内副本同步为 758 行（UTF-8 BOM）。
- **高频义项 +80 条**：`senses_v154.py`，40 个高频多义/多词性词各 2 条（know/think/find/want/use/miss/story/air/nature/business/reason/chance/power/trouble/interest/company/doubt/sense/law/spirit/truth/human/sort/try/learn/carry/course/moment/voice/report/offer/serve/direct/support/value/process/wonder/experience/control/trade）；并入后义项 **1,331 条**。
- **学术/固定短语 +100 条**：`phrases_v154.py`，含 advocate for / attach importance to / have an impact on / be conducive to / be consistent with / be susceptible to / in conjunction with / shed light on / take account of / be aware that / set the pace / make a point of 等；并入后短语 **1,715 条**，义项/短语合计 **3,046 条**（+180）。3,046 条英文例句全部唯一。
- **11 档中国学段学习包**：`scripts/export_stage_packs_v154.py` → `dist_data/cijie-1.54.0/stage_packs/`。每档一份完整 `.jsonl` + 一份扁平 `.tsv` + `manifest.json`，共 23 个文件、**31,100 行**；核心释义/例句 100%、IPA 100%；含义项 7,550 行、含短语 5,379 行、含用法 4,883 行。
  - 分档（选词数 / 含义项 / 含短语 / 含用法）：primary_basic 500/159/135/194、primary_core 800/281/218/255、junior_basic 1,600/608/419/465、junior_core 1,800/659/455/470、senior_compulsory 2,100/721/501/477、senior_basic 3,000/814/565/493、senior_selective 3,100/818/568/495、senior_core 3,500/843/586/501、senior_elective 4,200/870/621/507、cet4_core 4,500/877/631/509、cet6_core 6,000/900/680/517。
  - 短语回挂规则：优先使用短语的 `word` 元数据；历史无 `word` 的按短语中首个非停用词且出现在词库中的 token 回挂，无法回挂则跳过。
- **逐条来源台账保持 13,907/13,907**：本轮未新增核心词条；新增用法、义项、短语模块均在 `LICENSE-CONTENT.md`、`LICENSE-DOCS.md` 与 `NOTICE` 覆盖范围内，统一标注原创内容许可 1.0。

## 效度与深度（`validity_evidence_v154.json` / `VALIDITY_EVIDENCE_v1.54.md`）

- 学段 CJI 均值：G1 33.8593 / G2 37.8843 / G3 37.1285 / G4 45.5276 / G5 51.6929 / G6 60.3425 / G7 76.6257；中位数：32.7 / 35.3 / 37.4 / 45.7 / 51.8 / 59.8 / 76.0。
- G2−G3 均值差 0.7558，2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0；中位数方向正常（35.3 < 37.4），如实披露。
- GAI 后验低置信（<0.8）5,639 / 15,753 = 35.8%。
- 高频分层：top500 有义项 48.0% / 多义 36.2% / 短语 56.8% / 用法 72.4%；top1000 为 46.4% / 24.9% / 44.6% / 44.5%；top2000 为 36.25% / 15.4% / 31.95% / 24.15%；top3000 为 27.33% / 10.67% / 24.03% / 16.57%。核心全库摊薄：有义项 914（6.57%）/ 多义 330（2.37%）/ 有短语 910（6.54%）/ 有用法 526（3.78%）/ 三者兼备 219（1.57%）。
- 低频尾部：核心 zipf<2.5 1,282 条（9.22%），G6 核心中占 24.03%；核心 zipf 中位数 3.46。
- 真实外部效标：AoA n=1,740，ρ(CJI, AoA)=0.469（95% CI [0.4286, 0.5033]），ρ(GAI, AoA)=0.4758（95% CI [0.4355, 0.5096]）。真实逐词增量效度：**不可得**（缺少外部原始表；未伪造）。AI 模拟教师面板：R² 0.6531 → 0.6970，ΔR²=0.0439，`synthetic=true / human_review=false`，存在循环性。

## 审计与测试

- `audit_core_content.py`：13,907 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 13,907 条 0 问题；义项/短语 3,046 条 0 问题（规则化 AI 复审，非真人）；首轮 8 条 `word_not_in_example` 已改写修复。
- `validate_usage_notes()`：758 条 0 问题；TSV 与包内副本逐字节一致（758 行，UTF-8 BOM）。
- `verify_provenance_v133.py`：8/8 PASS；默认词频 `own_profile 14,743 / own_modern_supplement 1,010`；IPA `cmudict_ipa 14,494 / misaki_lexicon_ipa 1,055 / cijie_manual_ipa 204`；无 wordfreq runtime import。
- `content_quality_audit_v154.py`：重复例句 0；3,046 条义项/短语例句全唯一；8-gram 重复实例占比 0.17%；义项 ID / 短语文本重复 0；核心学段不一致 0。
- `curriculum_alignment_v154.py`：`ok=true`；11 档预设核心 100%、均值与中位数严格递增；探针 100% / 58.17% / 81.13% / 72.29%。
- `project_health_v154.py`：词库 15,753 / 核心 13,907 / 义项+短语 3,046 / 用法 758 / 学习包 31,100 行 / 来源台账 13,907 / 话题 6,595 行；`curriculum_matrix.ok=true`；`stage_packs.available=true`。
- 单元测试：**373 tests OK（skipped=2）**，含新增 `tests/test_v55.py` 与修复后的 `tests/test_v54.py`。
- 数据契约：`dist_data/cijie-1.54.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 13,907 / senses_phrases 3,046 / word_topics 6,595 / words_tagged 6,333 / usage_notes 758 / content_provenance 13,907 / stage_packs 11 档 31,100 行），manifest 同步登记 `stage_packs` 文件清单与 sha256。
- 冒烟：`.smoke_v154` 干净虚拟环境安装 wheel 后输出 `1.54.0 1331 1715 758 11 0`，随后删除临时环境。

## 产物与体积

- `dist/cijie_grading-1.54.0-py3-none-any.whl`（3,326,697 bytes）
- `dist/cijie_grading-1.54.0.tar.gz`（3,249,275 bytes）
- `dist/cijie-1.54.0-data-contract.zip`（9,956,868 bytes；含 8 个 JSONL、schema、manifest、NOTICE 与 `stage_packs/`，共 33 个条目）
- `dist/cijie-1.54.0-stage-packs.zip`（4,525,613 bytes；仅 11 档学习包与 manifest，共 23 个条目）

## 版权与诚实边界

- 未使用 wordfreq，未引入任何新的第三方词频、词典、词表或语料；新增用法、义项、短语、例句与学习包导出均为 AI 辅助独立撰写/本项目原创数据派生并经规则校验，不冒充真人研究。
- 主词库标准 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 人工校订 204）；按用户要求暂不追求 IPA 完全自有版权，项目不宣称 IPA 完全自创或绝对零法律风险。
- G1–G6 核心覆盖 100%，G7 仍余 1,846 词未覆盖；用法/义项/短语优先做厚高频段，全库摊薄深度仍低；真实逐词增量效度、真人教师双评与学生试测未实施。
- 8-gram 仅为内部重复检查，不等同外部查重；11 档预设、四套探针与 AI 面板为原创可配置预设/方向性自检/模拟，不是官方课标词表或真人金标准；学习包为原创预设导出，不是官方课标词表。
- 法律边界：`LICENSE-CONTENT.md` 与合规说明仅作工程声明，不构成法律意见；重大商业发布前建议律师复核并另行办理软著与商标。