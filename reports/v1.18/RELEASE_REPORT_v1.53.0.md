# 词阶 CiJie v1.53.0 发布报告

- 发布日期：2026-12-25
- 版本：1.53.0（算法 CGF-1.4 / GAI-1.2 / 词频 CiJie-Original-Frequency-1.4）
- 主题：高频词用法层扩容、高频多义/短语补强与学段均衡

## 核心结果

| 指标 | v1.52.0 | v1.53.0 |
|---|---:|---:|
| 词库词数 | 15,753 | 15,753 |
| 原创核心释义/例句 | 13,907 | 13,907 |
| 义项 / 短语 / 合计 | 1,171 / 1,509 / 2,680 | **1,251 / 1,615 / 2,866** |
| 用法易错提示 | 216（97 词） | **518（340 词）** |
| 用法层 G4–G7 条数 | 52 | **141** |
| top500 词用法覆盖 | 8.20% | **51.20%** |
| top1000 词用法覆盖 | 6.00% | **27.60%** |
| G1–G6 核心覆盖 | 100% | 100% |
| G7 核心覆盖 | 66.36% | 66.36% |
| 全库精确重复例句 | 0 | 0 |
| 内部 8-gram 重复实例占比 | 0.17% | 0.17% |
| 小学 / 初中 / 高中 / 高中进阶探针 | 100% / 58.17% / 81.13% / 72.29% | 100% / 58.17% / 81.13% / 72.29% |
| 来源核验 | 8/8 PASS | 8/8 PASS |
| 测试 | 354 OK | **363 OK（skipped=2）** |

## 内容建设

- **用法易错层 +302 条**：`usage_notes_v153.py`，覆盖 243 个新词；叠加 v1.52 的 216 条后共 **518 条 / 340 词**。重点补齐冠词（the/a/an）、介词（in/on/at/by/for/with/through/under/over 等）、情态动词（can/could/will/should/may/must 等）、代词（it/one/this/that/which/who/whose 等）、连词（and/or/but/though/while/if/when/until/since 等）与限定词（every/each/both/all/some/any/many/much/few/little 等），并加入 achieve/approach/benefit/challenge/communicate/concentrate/decrease/define/describe/develop/discuss/environment/evidence/explore/function/ignore/increase/involve/method/occur/require/respond/theory/process/research/strategy/common/available 等学术用法。语域 neutral 338 / formal 135 / academic 32 / informal 13；学段 G1 122 / G2 83 / G3 172 / G4 47 / G5 51 / G6 23 / G7 20。
- **高频义项 +80 条**：`senses_v153.py`，40 个高频多义词各 2 条（little/man/school/part/heart/poor/next/sure/country/second/sight/body/number/sleep/found/saw/felt/used/while/off/through/under/over/down/up/out/each/few/far/half/door/water/time/way/back/home/end/name/world/word）；并入后义项 **1,251 条**。
- **缺失短语/固定表达 +106 条**：`phrases_v153.py`，含 a pair of / a piece of / on the way / at the age of / fall asleep / in space / on show / out of date / out of work / so that / how about / why not / would like to / be used to / have a headache / to sum up / as well / compared with / keep in touch with / a great deal of / a variety of / a wide range of / compared to / be committed to / be exposed to / be subject to / have access to / have no choice but to / in honour of / in memory of / in no way / keep pace with / lost track of / not to mention / on the grounds of / out of the question / under pressure / what if 等；并入后短语 **1,615 条**，义项/短语合计 **2,866 条**（+186）。
- **逐条来源台账保持 13,907/13,907**：v1.53 未新增核心词条，核心逐词来源台账不变；用法、义项、短语模块均在 `LICENSE-CONTENT.md` 与 `LICENSE-DOCS.md` 覆盖范围内，统一标注原创内容许可 1.0。

## 效度与深度（`validity_evidence_v153.json` / `VALIDITY_EVIDENCE_v1.53.md`）

- 学段 CJI 均值：G1 33.86 / G2 37.88 / G3 37.13 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63；中位数：32.7 / 35.3 / 37.4 / 45.7 / 51.8 / 59.8 / 76.0。
- G2−G3 均值差 0.7558，2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0；中位数方向正常（35.3 < 37.4），已如实解释为抽样波动并保留披露。
- GAI 后验低置信（<0.8）5,639 / 15,753 = 35.8%。
- 高频分层：top500 有义项 48.00% / 多义 30.80% / 短语 56.60% / 用法 51.20%；top1000 用法 27.60%；top2000 用法 15.15%；top3000 用法 10.53%。全库摊薄：核心词有义项 913（6.57%）、多义 290（2.09%）、有短语 862（6.20%）、有用法 340（2.44%）、三者兼备 144（1.04%）。
- 低频尾部：核心 zipf<2.5 1,282 条（9.22%），G6 核心中占 24.03%；核心 zipf 中位数 3.46。
- 真实外部效标：AoA n=1,740，ρ(CJI, AoA)=0.469（95% CI [0.4286, 0.5033]）。真实逐词增量效度：**不可得**（缺少外部原始表；未伪造）。AI 模拟教师面板：R² 0.6531 → 0.6970，ΔR²=0.0439，`synthetic=true / human_review=false`，存在循环性。

## 审计与测试

- `audit_core_content.py`：13,907 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 13,907 条 0 问题；义项/短语 2,866 条 0 问题（规则化 AI 复审，非真人）。
- `validate_usage_notes()`：518 条 0 问题；TSV 与包内副本一致（518 行，UTF-8 BOM）。
- `verify_provenance_v133.py`：8/8 PASS；默认词频 `own_profile 14,743 / own_modern_supplement 1,010`；IPA `cmudict_ipa 14,494 / misaki_lexicon_ipa 1,055 / cijie_manual_ipa 204`；无 wordfreq runtime import。
- `content_quality_audit_v153.py`：重复例句 0；8-gram 重复实例占比 0.17%；义项 ID / 短语文本重复 0；核心学段不一致 0。
- `curriculum_alignment_v153.py`：`ok=true`；11 档预设核心 100%、均值与中位数严格递增；探针 100% / 58.17% / 81.13% / 72.29%。
- `project_health_v153.py`：词库 15,753 / 核心 13,907 / 义项+短语 2,866 / 用法 518 / 来源台账 13,907 / 话题 6,595 行；`curriculum_matrix.ok=true`（11 档全部达到目标）。
- 单元测试：**363 tests OK（skipped=2）**，含新增 `tests/test_v54.py`。
- 数据契约：`dist_data/cijie-1.53.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 13,907 / senses_phrases 2,866 / word_topics 6,595 / words_tagged 6,333 / usage_notes 518 / content_provenance 13,907）。
- 冒烟：`.smoke_v153` 干净虚拟环境安装 wheel 后输出 `1.53.0 1251 1615 518 7 0`，随后删除临时环境。

## 产物与体积

- `dist/cijie_grading-1.53.0-py3-none-any.whl`（3,290,509 bytes）
- `dist/cijie_grading-1.53.0.tar.gz`（3,213,090 bytes）
- `dist/cijie-1.53.0-data-contract.zip`（5,729,681 bytes）

## 版权与诚实边界

- 未使用 wordfreq，未引入任何新的第三方词频、词典、词表或语料；新增用法、义项、短语与例句均为 AI 辅助独立撰写并经规则校验，不冒充真人研究。
- 主词库标准 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 人工校订 204）；按用户要求暂不追求 IPA 完全自有版权，项目不宣称 IPA 完全自创或绝对零法律风险。
- G1–G6 核心覆盖 100%，G7 仍余 1,846 词未覆盖；用法/义项/短语优先做厚高频段，全库摊薄深度仍低；真实逐词增量效度、真人教师双评与学生试测未实施。
- 8-gram 仅为内部重复检查，不等同外部查重；11 档预设、四套探针与 AI 面板为原创可配置预设/方向性自检/模拟，不是官方课标词表或真人金标准。
- 法律边界：`LICENSE-CONTENT.md` 与合规说明仅作工程声明，不构成法律意见；重大商业发布前建议律师复核并另行办理软著与商标。