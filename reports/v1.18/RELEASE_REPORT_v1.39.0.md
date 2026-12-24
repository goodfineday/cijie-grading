# 词阶 CiJie v1.39.0 发布报告

- 发布日期：2026-12-24
- 版本：1.39.0（CGF-1.4 / GAI-1.2 / CiJie-2.2 冻结）
- 主题：**11 档课标量级预设、G1/G2 儿童词库重排、低龄词性再修正**

## 1. 一句话结论

v1.39.0 在不改算法公式、不引入任何新的第三方数据的前提下，把学段量级预设从 8 档扩到 **11 档**（补全高中必修/选择性必修/选修提高），把 G1/G2 从“实词为主 + 自动主题猜测”改为“**122 个高频功能词优先 + 显式儿童清单 800**”，并再修正 **37 个**低龄/边界词性误判；全部 11 档达到目标词数、核心内容 100%、无 `high/medium` 内容标记；测试 **291 项通过**。

## 2. 关键数据

| 指标 | v1.38.0 | v1.39.0 |
|---|---:|---:|
| 词条总数 | 15,753 | 15,753 |
| 学段 G1 / G2 / G3 / G4 / G5 / G6 / G7 | 400 / 400 / 1,689 / 1,712 / 2,359 / 3,699 / 5,494 | **400 / 400 / 1,630 / 1,758 / 2,365 / 3,701 / 5,499** |
| CJI 均值（默认） | 59.4 | **59.41** |
| GAI 均值（默认） | 60.02 | **60.03** |
| 阶段 S1–S6（默认） | — | **198 / 2,099 / 4,800 / 2,352 / 2,495 / 3,809** |
| clean-room CJI 均值 | 59.97 | **59.98** |
| clean-room r / MAD | 0.9991 / 0.69 | **0.9991 / 0.69** |
| clean-room 阶段 / 学段一致 | 94.38% / 96.95% | **94.40% / 96.93%** |
| 学段/课标预设 | 8 档 | **11 档** |
| 预设核心内容覆盖 | 8/8 = 100% | **11/11 = 100%** |
| 预设内容标记 | 全 none | **全 none** |
| 核心释义/例句 | 9,511 | **9,511** |
| G1–G5 核心覆盖 | 100% | **100%** |
| G6 / G7 核心覆盖 | 45.01% / 23.41% | **45.04%（1,667/3,701）/ 23.48%（1,291/5,499）** |
| 义项 / 短语 | 280 / 369 | **280 / 369** |
| 学段迁移词数 | 6（0.15%） | **436（2.77%）** |
| 测试 | 283 通过 | **291 通过（skipped 2）** |

## 3. 11 档预设（全部 `selected=target`、核心 100%、无敏感标记）

| 预设 | 目标 | 学段来源 | CJI 均值 / 中位 | GAI 均值 / 中位 | zipf 均值 |
|---|---:|---|---:|---:|---:|
| `primary_basic` | 500 | G1 400 + G2 100 | 34.56 / 32.8 | 33.98 / 32.5 | 5.19 |
| `primary_core` | 800 | G1 400 + G2 400 | 35.63 / 33.4 | 35.37 / 33.1 | 4.98 |
| `junior_basic` | 1,600 | G1–G2 + G3 800 | 34.75 / 34.0 | 34.57 / 33.9 | 4.86 |
| `junior_core` | 1,800 | G1–G2 + G3 1,000 | 35.09 / 34.4 | 34.94 / 34.4 | 4.84 |
| `senior_compulsory` | 2,100 | G1–G2 + G3 1,300 | 35.74 / 35.2 | 35.73 / 35.2 | 4.79 |
| `senior_basic` | 3,000 | G1–G3 + G4 570 | 37.84 / 37.85 | 38.14 / 38.1 | 4.59 |
| `senior_selective` | 3,100 | G1–G3 + G4 670 | 38.06 / 38.2 | 38.38 / 38.4 | 4.57 |
| `senior_core` | 3,500 | G1–G3 + G4 1,070 | 38.92 / 39.5 | 39.34 / 40.3 | 4.49 |
| `senior_elective` | 4,200 | G1–G3 + G4 1,731 + G5 39 | 40.39 / 41.4 | 40.93 / 42.4 | 4.35 |
| `cet4_core` | 4,500 | G1–G4 非敏感 + G5 339 | 40.98 / 42.1 | 41.57 / 43.2 | 4.30 |
| `cet6_core` | 6,000 | G1–G4 非敏感 + G5 1,839 | 43.66 / 44.9 | 44.49 / 45.9 | 4.10 |

## 4. 变更明细

1. **`src/cijie/child_extension_v139.py`（新增）**：229 个原创小学中段适龄主题词（食物/动物自然/家居/学校/运动/艺术/衣物/社区/时间/日常），全部 `content_flag=none`、通过 `child_suitability`。
2. **`src/cijie/child_language.py`**：新增 `EARLY_FUNCTION_WORDS` 122 词，tier -1；`GRADE34_EXTENSION_V139` 纳入 tier 2；自动主题猜测改 tier 3 `child_theme_diagnostic_only`，不参与 G1/G2。
3. **`src/cijie/grade_alignment.py`**：`SCHOOL_PRESETS` 新增 `senior_compulsory 2100`、`senior_selective 3100`、`senior_elective 4200`，共 11 档；全部 `exclude_flags={"high","medium"}`；`reference` 写入已核实量级区间；`grade_summary` 输出 `reference`。
4. **`src/cijie/pos_extra.py`**：追加 37 个词性修正（34 个 G1/G2 高频词 + `alight / incline / thence`）。
5. **`src/cijie/pos_core_g1.py`**：末尾覆盖 `only→adv`、`talk / watch→verb` 及对应具象度。
6. **`src/cijie/autolabel.py`**：`guess_pos()` 最前增加 `if w in POS_OVERRIDES: return POS_OVERRIDES[w]`，解决 `play / please / study` 被 `CURATED_POS` 遮蔽。
7. **版本与测试**：`__version__="1.39.0"`、`pyproject.toml`、`CITATION.cff` 同步；旧测试断言批量更新；新增 `tests/test_v42.py` 8 项；全量 **291 项通过（skipped 2）**。

## 5. 诊断与审计

| 报告 | 结果 |
|---|---|
| `curriculum_alignment_v139.json` | **ok=true**；11 档全部达目标/核心 100%/无敏感；122 个功能词全在 G1；G1/G2 自动主题 0；G3–G5 补充词 0 |
| `grade_migration_v138_to_v139.json` / `.tsv` | shared 15,753；changed **436（2.77%）**；净变化 G3 −59、G4 +46、G5 +6、G6 +2、G7 +5 |
| `core_content_audit.json` | **9,511 条，0 问题，ok=true** |
| `ai_editorial_review_v133.json` | core 9,511 条 0 问题；senses/phrases 649 条 41 条启发式提示；`human_review=false` |
| `gai_boundary_v132.json` | ±1 **3,053** / ±2 **6,142** / ±3 **8,969**；按学段 ±1：G1 89 / G2 108 / G3 540 / G4 557 / G5 625 / G6 741 / G7 393 |
| `provenance_v133.json` | **8/8 PASS** |
| `clean_room_sensitivity_v133.json` | r=0.9991、MAD 0.69、p95 1.7、max 3.7、阶段一致 94.40%、学段一致 96.93% |
| `study_plan_v133.json` | G5 30 天/每日 20 → 600 新词/1,900 复习事件 |
| `review_queue_v132.tsv` | precheck_flagged 0 |
| `fallback_sensitivity_v132.json` | 1,010 个补充词相对 zipf=1.0 阶段敏感度约 48% |

## 6. 学段中位数梯度（默认库）

G1 32.7 / G2 34.4 / G3 37.1 / G4 45.6 / G5 51.8 / G6 59.9 / G7 76.0 —— 严格递增。

均值：G1 30.1 / G2 37.40 / G3 36.96 / G4 45.1 / G5 51.1 / G6 60.0 / G7 76.1（G4–G7 数值以 `reports/lexicon_v1/summary.json` 与 `curriculum_alignment_v139.json` 为准；G2 均值略高于 G3）。**G2 37.40 > G3 36.96 的均值倒挂已如实记录**：G3 吸收了 `the / of / man` 等高频功能词与低难度词，中位数仍严格递增。

## 7. 发布资产

- `dist/cijie_grading-1.39.0-py3-none-any.whl`
- `dist/cijie_grading-1.39.0.tar.gz`
- `dist/cijie-1.39.0-data-contract.zip`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.39.0`

## 8. 诚实边界（必须对外保留）

1. G6/G7 核心内容覆盖 45.04% / 23.48%，仍不是全库词典；义项 280 / 短语 369 只覆盖少量常用词。
2. 1,010 个现代补充词为短文本 + 强收缩（medium），抬至 G6 是保守默认，不是实测难度。
3. 现代原创语料仅 53 篇 / 9,295 token；公版文本 257,867,523 token 占主体。
4. G1→G2→G3 均值非严格递增；11 档累计均值也非严格单调（`junior_basic` 34.75 < `primary_core` 35.63）。
5. GAI ±2 内 38.99%（6,142 词），低确定 36.56%（5,760 词）。
6. 高级词内控线 94.96%（below_min 6）。
7. clean-room 精度略低，阶段一致 94.40%、学段一致 96.93%。
8. 外部效标仅 Wang & Chen (2020) 一个。
9. 122 个功能词与 229 个扩展词为 AI 辅助整理 + AI 模拟审校，**不是真人教师评定**；AI 模拟审校不是真人验证。
10. 未做律师正式法律意见、软著登记、商标注册；不能绝对保证“零法律风险”。
11. 默认版 IPA 来自 CMUdict/Misaki 构建期转换；clean-room 版无 IPA。
12. 本轮未改 CGF-1.4 / GAI-1.2 公式与切点；课标数字只作量级参考，11 档为原创可配置产品预设，不是官方词表。