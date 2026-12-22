# 词阶 CiJie v1.18.0 发布报告

日期：2026-12-23　｜　算法版本：CGF-1.4 / GAI-1.2 / CiJie-2.2　｜　词库：15,753 词　｜　许可：MIT（代码）+ CiJie Original Content License 1.0（数据与原创内容）

## 1. 本版目标

在保持“算法、词库、释义、例句独立原创、可商用、无侵权”的前提下，解决 v1.17 深度复查发现的四类实质问题：

1. G1/G2 儿童适龄性失真（缺颜色/家庭/食物/动作动词，却混入 beer/attack/debt/evil 等成人词）；
2. 全库词性误标（children→verb、awful→noun、`-en` 结尾伪动词等）；
3. 内容敏感词与派生形态漏标；
4. 学段配额随词库扩容漂移、边界不透明。

## 2. 核心改动

### P0 儿童适龄与安全
- 新增 `src/cijie/child_language.py`（CLS-1.0）：`EARLY_CORE_WORDS`、`CHILD_CORE_WORDS`、`CHILD_THEMES`、`ADULT_THEMES`、`CHILD_EXCLUDE_WORDS`、`child_suitability()`。
- G1 400 词全部来自 tier 0/1 儿童核心池；补齐 red/blue/green/yellow/black/pink、apple/egg/rice/bread、sister/brother、read/write/draw/run/jump/swim 等；`beer/access/debt/attack/battle/evil/career/market/region/growth` 均不在 G1。
- G2 只从 tier 0–2 选词，最多 400 词；本版 283 词；儿童池不足时不兜底成人词。
- 重写 `maturity.py`：high/medium 词扩充 + 屈折/派生词干匹配；G1/G2 100% `content_flag=none`；内容敏感词按最低学段地板分配（medium→G4、high→G5），不再集中堆入 G7。

### P0 词性纠错
- 新增 `src/cijie/pos_review_v118.py`：`POS_FIXES` 修复 `children/grandchildren/abdomen/oxygen` 等名词、`awful/naive/pious/edible/usable/viable/liable/stable/golden/barren` 等形容词、`waive/lament/shoot/kill/attack` 等动词；`POS_SECONDARY` 72 条；`LEMMA_OVERRIDES` 31 条有效映射（`children→child`、`better→good` 等，仅目标词在词库内时启用）。
- `autolabel.py` 中 `POS_FIXES` 先于 `CORE_G1_POS`；`-en` 结尾伪动词探针清零。

### P1 结构与内容
- `grade_alignment.py` 升级为 **GAI-1.2**：固定 `LEVEL_CUTS=(32.0,37.0,43.5,50.0,57.0,68.0)` 生成稳定 `level` L1–L7；新增 `SCHOOL_PRESETS` 与 `select_school_preset()`；旧固定配额模式保留兼容。
- CLI 新增 `school-presets`，已导出 `reports/v1.18/school_presets/` 五套词表：primary 800 / junior 1,800 / senior 3,500 / CET4 4,500 / CET6 6,000。
- 词库扩至 15,753 词（`part39.txt` 8 个基础词）。
- 原创释义/例句扩至 **1,100 条**：新增 `core_content_g1_v118.py`（197 条）与 `core_content_g2_v118.py`（217 条）；G1 400/400、G2 283/283 全覆盖；`data/cijie_core_content.tsv` 重新导出。

### P2 验证与发布
- `audit_lexicon_deep.py` 增加 G1 敏感词/词性探针、`pos_review`、`levels`、`child_bands_eligible`；输出 `reports/v1.18/deep_audit.json`。
- AI 模拟教师盲评/学生试测在 v1.18 数据上重跑，输出 `reports/v1.18/ai_validation/`，保留 `synthetic_ai_validation` 与 `external_validity=false`。
- 真实 L2 AoA 外部效标在 v1.18 数据上重跑，输出 `reports/v1.18/external_aoa/`。
- 新增 `tests/test_v22.py`；全量 181 项测试通过。
- 文档同步：README、CHANGELOG、docs/GRADE_ALIGNMENT.md、docs/LEXICON.md、docs/COPYRIGHT.md、CITATION.cff、pyproject.toml、provenance.py。

## 3. 最终实测数据

| 指标 | 数值 |
|---|---|
| 词库规模 | 15,753 词 |
| 学段分布 | G1 400 / G2 283 / G3 1,874 / G4 1,873 / G5 2,743 / G6 3,257 / G7 5,323 |
| 绝对难度层 | L1 456 / L2 933 / L3 1,057 / L4 1,983 / L5 2,735 / L6 3,264 / L7 5,325 |
| 内容标记 | none 15,672 / medium 42 / high 39 |
| G1/G2 原创释义 | G1 400/400；G2 283/283 |
| 全库原创释义 | 1,100 条（6.98%），其余不编造释义 |
| 覆盖率 | IPA 100% / 词性 95.09% / 语域 49.71% / 具象度 94.82% |
| 儿童池 | 总 child_eligible 1,277；可用于 G1/G2 的 tier 0–2 共 683 |
| 多词性 / lemma | 72 条 / 31 条 |
| 外部效标 | 匹配 1,743/1,835（94.99%）；CJI vs L2 AoA Spearman 0.4666（95% CI 0.4268–0.5041）；GAI 0.4734；方向自检 −0.8243 |
| AI 模拟教师盲评 | α 0.8324；ICC 0.8765；相邻学段命中 96.29%；与 CJI Spearman 0.9537 |
| AI 模拟学生试测 | 42 题 × 210 人；Rasch 收敛；难度 vs CJI Spearman 0.9335 |
| 测试 | 181 项通过 |

## 4. 诚实保留的边界

1. 词库仍是自动辅助预标注版：词性覆盖 95.09%（773 词空值，主要是高阶词）、语域 49.71%、具象度 94.82%；G1/G2 已专项治理，但不等同于 15,753 词逐词人工词典审校。
2. G3–G7 绝大多数词仍无原创释义/例句（G3 22.0%，G4–G7 接近 0），不编造释义；后续可按同一格式扩充或由教师按合法来源补充。
3. G2 283 词中仍可能有个别偏成人/抽象的边缘词；儿童池是规则+名单治理，不是真人教师逐词审定。
4. AI 模拟教师/学生为合成数据，不是真人外部效度；外部效标仍只是与 L2 AoA 的中等相关（0.4666），不是课程效度、考试难度或专八能力证明。
5. 115 个多主重音词、Misaki 与自研规则音标未逐词母语者听审。
6. “零法律风险”不能由工程审计担保：许可链已尽量清晰（无 GPL/AGPL/NC/SA，未分发第三方原始词典/数据，保留署名），正式商发前仍需律师复核第三方许可原文；原创释义/例句为独立撰写，但仍建议正式商发前抽样法务审阅。