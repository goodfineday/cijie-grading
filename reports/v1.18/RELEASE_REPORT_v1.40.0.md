# 词阶 CiJie v1.40.0 发布报告

- 发布日期：2026-12-24
- 版本：1.40.0（CGF-1.4 / GAI-1.2 / CiJie-2.2 冻结）
- 主题：**基础语义集入 G2、课程优先选词、53 个词性修正、17 个原创话题索引与 4 套 K12 原创探针**

## 1. 一句话结论

v1.40.0 在不改算法公式、不引入任何新的第三方数据/词频/词表的前提下：把 9 个基础语义词补进 G2；把初中及以上 8 档累计预设从“按学段顺序截取”改为“**锁定全部 G1+G2，再从 G3–G5 按 `zipf − 0.012×GAI` 课程优先补足**”，从而**消除 11 档预设的难度非单调**，并让 `junior_core` / `senior_core` 真正含部分 G5 高频词；再修正 53 个高频动词/形容词词性；新增 17 个原创课程话题多标签索引与 4 套原创 K12 探针（明确非官方词表）。全部 11 档达到目标词数、核心 100%、无 `high/medium` 标记；测试 **298 项通过**。

## 2. 关键数据

| 指标 | v1.39.0 | v1.40.0 |
|---|---:|---:|
| 词条总数 | 15,753 | 15,753 |
| 词族数 | 13,482 | 13,413 |
| 学段 G1 / G2 / G3 / G4 / G5 / G6 / G7 | 400 / 400 / 1,630 / 1,758 / 2,365 / 3,701 / 5,499 | **400 / 400 / 1,624 / 1,750 / 2,377 / 3,702 / 5,500** |
| 阶段 S1–S6（默认） | 198 / 2,099 / 4,800 / 2,352 / 2,495 / 3,809 | **195 / 2,099 / 4,802 / 2,353 / 2,495 / 3,809** |
| CJI 均值（默认） | 59.41 | **59.43** |
| GAI 均值（默认） | 60.03 | **60.05** |
| clean-room CJI 均值 | 59.98 | **60.00** |
| clean-room 学段 | 400/400/1,563/1,711/2,353/3,720/5,606 | **400/400/1,560/1,700/2,365/3,721/5,607** |
| clean-room r / MAD | 0.9991 / 0.69 | **0.9991 / 0.69** |
| clean-room 阶段 / 学段一致 | 94.40% / 96.93% | **94.39% / 96.92%** |
| 学段/课标预设 | 11 档 | **11 档（课程优先重选）** |
| 预设层 CJI 均值单调 | 非严格（`junior_basic` 低于 `primary_core`） | **11 档均值与中位严格递增** |
| 11 档核心覆盖 / 内容标记 | 11/11 = 100% / 全 none | **11/11 = 100% / 全 none** |
| 核心释义/例句 | 9,511 | **9,511** |
| G1–G5 核心覆盖 | 100% | **100%** |
| G6 / G7 核心覆盖 | 45.04%（1,667/3,701）/ 23.48%（1,291/5,499） | **45.06%（1,668/3,702）/ 23.49%（1,292/5,500）** |
| 义项 / 短语 | 280 / 369 | **280 / 369** |
| 课程话题索引 | 无 | **17 话题 / 4,589 条 word-topic / 4,328 词有标签（27.47%）** |
| K12 原创探针 | 无 | **4 套（primary 225 / junior 153 / senior 212 / senior_advanced 231）** |
| 测试 | 291 通过 | **298 通过（skipped 2）** |

## 3. 11 档预设（全部 `selected=target`、核心 100%、无敏感标记、严格递增）

| 预设 | 目标 | 学段来源 | CJI 均值 / 中位 | GAI 均值 / 中位 | zipf 均值 | 话题覆盖 |
|---|---:|---|---:|---:|---:|---:|
| `primary_basic` | 500 | G1 400 + G2 100 | 34.56 / 32.8 | 33.98 / 32.5 | 5.19 | 49.60% |
| `primary_core` | 800 | G1 400 + G2 400 | 35.58 / 33.4 | 35.33 / 33.1 | 4.99 | 50.38% |
| `junior_basic` | 1,600 | G1–G2 + G3 678 + G4 75 + G5 47 | 36.69 / 35.1 | 36.47 / 34.95 | 5.00 | 42.50% |
| `junior_core` | 1,800 | G1–G2 + G3 825 + G4 105 + G5 70 | 37.03 / 35.5 | 36.87 / 35.3 | 4.95 | 41.83% |
| `senior_compulsory` | 2,100 | G1–G2 + G3 1,028 + G4 165 + G5 107 | 37.49 / 36.0 | 37.40 / 35.8 | 4.89 | 40.29% |
| `senior_basic` | 3,000 | G1–G2 + G3 1,457 + G4 418 + G5 325 | 39.29 / 38.0 | 39.45 / 38.2 | 4.70 | 37.70% |
| `senior_selective` | 3,100 | G1–G2 + G3 1,496 + G4 452 + G5 352 | 39.46 / 38.2 | 39.66 / 38.6 | 4.68 | 37.32% |
| `senior_core` | 3,500 | G1–G2 + G3 1,591 + G4 627 + G5 482 | 40.22 / 39.6 | 40.55 / 40.4 | 4.61 | 35.63% |
| `senior_elective` | 4,200 | G1–G2 + G3 1,624 + G4 1,020 + G5 756 | 41.42 / 41.5 | 41.96 / 42.4 | 4.48 | 32.62% |
| `cet4_core` | 4,500 | G1–G2 + G3 1,624 + G4 1,215 + G5 861 | 41.86 / 42.1 | 42.47 / 43.3 | 4.43 | 31.64% |
| `cet6_core` | 6,000 | G1–G2 + G3 1,624 + G4 1,723 + G5 1,853 | 43.81 / 44.9 | 44.66 / 45.9 | 4.15 | 27.53% |

## 4. 变更明细

1. **`src/cijie/child_language.py`**：新增 `FOUNDATIONAL_SETS` 9 词（`zero / first / second / third / fourth / fifth / colour / color / number`），tier 2、`foundational_set`；G1 400 / G2 400 不变；儿童池 tier 分布 -1 122 / 0 240 / 1 272 / 2 237 / 3 612（诊断）。
2. **`src/cijie/grade_alignment.py`**：`SCHOOL_PRESETS` 增加 `selection_mode`（`child_first` / `curriculum_priority`）与新增 `CURRICULUM_PRIORITY_ALPHA=0.012`、`curriculum_priority()`；`select_school_preset()` 重写为两种模式；初中及以上 8 档 `max_band` 调整为 G5；`grade_summary()` 输出 `selection_mode`。
3. **`src/cijie/pos_extra.py`**：`POS_OVERRIDES` 追加 53 个修正（39 动词：`admit / advise / afford / assure / attend / beg / behold / belong / bless / bury / chase / depend / donate / earn / elect / excite / greet / inform / injure / insist / invite / invent / manage / mention / reduce / refuse / relax / remind / remove / repair / repeat / reveal / revise / select / solve / steal / suffer / warn / wrap`；14 形容词：`calm / dead / exact / honest / loose / mad / narrow / rapid / rude / shy / solid / stupid / tight / wise`）。
4. **`src/cijie/curriculum_topics.py`（新增）**：17 个原创课程话题（40 个细主题归并），`topics_for_word()` 支持精确 + 屈折基 + 复合规则的**多标签**扫描；`topic_counts()` / `topic_coverage()`。
5. **`src/cijie/curriculum_probes.py`（新增）**：4 套原创探针 `PRIMARY_PROBE` 225、`JUNIOR_PROBE` 153、`SENIOR_COMMON_PROBE` 212、`SENIOR_ADVANCED_PROBE` 231；文档明确“方向性自检、非官方词表”。
6. **`src/cijie/core_content_g1.py`**：`second` 例句改为 `She tried a second puzzle after lunch.`（7 词），解决 G2 句长规则预审 1 条标记；核心总数仍 9,511。
7. **新增脚本**：`scripts/build_topic_index_v140.py`、`scripts/curriculum_alignment_v140.py`、`scripts/export_data_contract_v140.py`。
8. **版本与测试**：`__version__="1.40.0"`、`pyproject.toml`、`CITATION.cff` 同步；旧测试断言批量更新（学段计数、版本、数据契约路径）；新增 `tests/test_v43.py` 7 项；全量 **298 项通过（skipped 2）**。
9. **NOTICE**：`NOTICE` 与 `src/cijie/NOTICE` 同步插入 v1.40 补充声明（哈希一致）；未新增第三方数据/依赖。

## 5. 诊断与审计（全部本轮重跑）

| 报告 | 结果 |
|---|---|
| `curriculum_alignment_v140.json` | **ok=true**；11 档全部达目标/核心 100%/无敏感/严格递增；122 个功能词全在 G1；9 个基础语义词全在 G1/G2；G1/G2 自动主题 0；G3–G5 补充词 0 |
| `word_topics_v140.json` | 17 话题；4,589 条 word-topic；4,328 词有标签（27.47%）；多标签词 248 个 |
| `core_content_audit.json` | **9,511 条，0 问题，ok=true** |
| `ai_editorial_review_v133.json` | core 9,511 条 0 问题；senses/phrases 649 条 41 条启发式提示；`human_review=false` |
| `review_queue_v132.tsv` / `ai_pre_review_v132.json` | **precheck_flagged=0**；`example_length=0` |
| `gai_boundary_v132.json` | ±1 **3,053** / ±2 **6,132** / ±3 **8,973**；按学段 ±1：G1 89 / G2 104 / G3 541 / G4 558 / G5 627 / G6 741 / G7 393 |
| `provenance_v133.json` | **8/8 PASS** |
| `clean_room_sensitivity_v133.json` | r=0.9991、MAD 0.69、p95 1.7、max 3.7、阶段一致 94.39%、学段一致 96.92% |
| `study_plan_v133.json` | G5 30 天/每日 20 → 600 新词/1,900 复习事件 |
| `fallback_sensitivity_v132.json` | 1,010 个补充词相对 zipf=1.0 阶段敏感度约 48.22% |
| `deep_audit_v140.json` | 深度结构审计 0 问题 |
| `check_baseline_v140.log` | 全部基线检查通过（无 wordfreq 路径） |

## 6. K12 原创探针覆盖（方向性自检，非官方词表）

| 探针 | 词数 | 在 G1–G5 | 对应预设 | 覆盖 |
|---|---:|---:|---|---:|
| `primary` | 225 | 225（100%） | `primary_core` 800 | **212（94.22%）** |
| `junior` | 153 | 136（88.89%） | `junior_core` 1,800 | **82（53.59%）** |
| `senior`（常见高中词） | 212 | 182（85.85%） | `senior_core` 3,500 | **167（78.77%）** |
| `senior_advanced`（超高中核心） | 231 | 133（57.58%） | `cet6_core` 6,000 | **133（57.58%）** |

`primary_core` 未覆盖的 13 个基础词：`eighteen / eighth / fifteen / fourteen / nineteen / ninth / pork / seventeen / seventh / sixteen / sixth / tenth / thirteen`（位于 G3–G5）。

## 7. 学段中位数与均值（默认库）

- 中位数：G1 32.7 / G2 34.5 / G3 37.2 / G4 45.6 / G5 51.8 / G6 59.9 / G7 76.0 —— 严格递增。
- 均值：G1 33.86 / G2 37.31 / G3 37.02 / G4 45.47 / G5 51.72 / G6 60.40 / G7 76.63 —— **G2 37.31 仍略高于 G3 37.02**（与 v1.39 的 37.40 > 36.96 同源）；G3→G7 均值/中位严格递增。预设层已严格递增。

## 8. 发布资产

- `dist/cijie_grading-1.40.0-py3-none-any.whl`
- `dist/cijie_grading-1.40.0.tar.gz`
- `dist/cijie-1.40.0-data-contract.zip`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.40.0`

## 9. 诚实边界（必须对外保留）

1. G6/G7 核心内容覆盖 45.06% / 23.49%，仍不是全库词典；义项 280 / 短语 369 只覆盖少量常用词。
2. 1,010 个现代补充词为短文本 + 强收缩（medium），抬至 G6 是保守默认，不是实测难度。
3. 现代原创语料仅 53 篇 / 9,295 token；公版文本 257,867,523 token 占主体。
4. 学段层 CJI 均值 G2 37.31 仍略高于 G3 37.02（中位数严格递增，G3→G7 均值/中位严格递增）；这是低龄适龄优先的设计取舍，未改切点掩盖。
5. GAI ±2 内 38.92%（6,132 词），低确定 36.49%（5,749 词）。
6. 高级词内控线 94.96%（below_min 6）。
7. 话题索引仅覆盖 27.47% 词条；4 套探针只是原创方向性自检，**不是官方词表/官方覆盖率**；`primary_core` 仍有 13 个基础词在 G3–G5，`junior_core` 53.59%、`senior_core` 78.77%、`cet6_core` 对 `senior_advanced` 57.58%。
8. clean-room 精度略低，阶段一致 94.39%、学段一致 96.92%。
9. 外部效标仅 Wang & Chen (2020) 一个。
10. 9 个基础语义词、17 话题规则与 4 套探针为 AI 辅助/规则自检的原创代理，**不是真人教师评定**；AI 模拟审校不是真人验证。
11. 未做律师正式法律意见、软著登记、商标注册；不能绝对保证“零法律风险”。
12. 默认版 IPA 来自 CMUdict/Misaki 构建期转换；clean-room 版无 IPA。
13. 本轮未改 CGF-1.4 / GAI-1.2 公式与切点；课标数字只作量级参考，11 档为原创可配置产品预设，不是官方词表；本轮未引入新的第三方数据，未恢复 wordfreq。