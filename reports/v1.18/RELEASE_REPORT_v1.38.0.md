# 词阶 CiJie v1.38.0 发布报告

> 日期：2026-12-24　版本：1.38.0　算法：CGF-1.4 / GAI-1.2（公式与切点冻结）　词频：CiJie-Original-Frequency-1.4

## 1. 一句话

**G5 原创核心内容补齐 219 条，G1–G5 与全部 8 档学段预设核心覆盖均达到 100%，8 档预设全部排除敏感内容标记；同一学段内改为按难度由易到难选取，并再修正 15 个明显词性误判。**

## 2. 本轮解决的问题

1. **v1.37 的 G5 核心内容还缺 219 个词**（覆盖 90.72%），导致 `cet4_core`/`cet6_core` 的核心覆盖只有 98.98%/96.78%。本版补齐 219 条原创释义/例句后，**G1–G5 全部 100%，8 档预设全部 100%**。
2. **同带内排序方向不一致**：此前 `grade_rank` 在同一学段内按高 GAI 优先，导致 `senior_core` 从 G4 中优先取较难的词，而把 easier 的 G4 词留到后面。本版统一为「非敏感优先 → level → GAI 从易到难」，`grade_rank=1` = 该带最应先学词。
3. **CET 预设仍含敏感标记**：`cet4_core`/`cet6_core` 之前不排除 `high`/`medium`；本版统一排除，8 档预设输出全部为 `content_flag_counts={"none": target}`。
4. **仍有 15 个常见词词性明显误判**（如 accurate/adequate 被 -ate 规则标为动词、climate 被标为动词、heal 被标为名词）。本版在 `pos_extra.py` 中修正。

## 3. 学段与预设结果

- **默认库**：15,753 词 / 60 列；G1 400 / G2 400 / G3 1,689 / G4 1,712 / **G5 2,359 / G6 3,699** / G7 5,494；CJI 均值 59.4，GAI 均值 60.02。
- **迁移**（v1.37→v1.38）：15,753 词中 **6 词**变化（climate/frigate/intimate G5→G4，heal/oral G4→G5，dual G4→G6）；净变化 G4 0、G5 −1、G6 +1。
- **8 档预设**（全部达到目标、全部核心 100%、全部无敏感标记）：

| 预设 | 目标 | 学段构成 | 核心覆盖 | CJI 均值 |
|---|---:|---|---:|---:|
| `primary_basic` | 500 | G1 400 + G2 100 | 100% | 36.14 |
| `primary_core` | 800 | G1 400 + G2 400 | 100% | 37.23 |
| `junior_basic` | 1,600 | G1 400 + G2 400 + G3 800 | 100% | 35.14 |
| `junior_core` | 1,800 | G1 400 + G2 400 + G3 1,000 | 100% | 35.37 |
| `senior_basic` | 3,000 | G1–G3 + G4 511 | 100% | 37.88 |
| `senior_core` | 3,500 | G1–G3 + G4 1,011 | 100% | 38.94 |
| `cet4_core` | 4,500 | G1–G4 非敏感 + G5 326 | 100% | 40.98 |
| `cet6_core` | 6,000 | G1–G4 非敏感 + G5 1,826 | 100% | 43.65 |

- **预设排序效果**：`senior_core` 的 G4 增量 GAI 范围 43.5–47.5，优先词为 explain、laughter、setting、badly、bearing、damage 等；不再优先 hovel、larder 等生僻词。
- **相邻档新增词**：`primary_core→junior_basic` 新增 800 词 CJI 均值 33.04（高频功能词/易词补入，cumulative 均值仍为非严格递增，如实记录）；`junior_core→senior_basic` 1,200 词 CJI 41.66；`senior_core→cet4_core` 1,000 词 CJI 48.12；`cet4_core→cet6_core` 1,500 词 CJI 51.67。

## 4. 核心内容与质量审计

- 核心释义/例句 **9,511 条**（+219），覆盖 **60.38%**；分学段 G1 100% / G2 100% / G3 100% / G4 100% / G5 100% / G6 45.01% / G7 23.41%。
- 义项 280 条、短语 369 条，合计 649 条（未变）。
- `audit_core_content.py`：9,511 条 **0 问题**；`ai_editorial_review_v133.py`：核心 9,511 条 0 问题，义项/短语 41 条启发式提示（非真人）。
- clean-room：CJI 均值 59.97；与默认版 r=0.9991、MAD 0.69、阶段一致 94.38%、学段一致 96.95%。
- GAI 边界：±1 3,054（19.39%）、±2 6,143（39.00%）、±3 8,969（56.94%）；低确定 5,754（36.53%）。
- 来源自检 8/8 PASS；学习计划 G5 30 天/每日 20 → 600 新词/1,900 复习事件；审校队列 precheck_flagged 0。
- 测试 **283 项通过（skipped 2）**，新增 `tests/test_v41.py` 8 项。

## 5. 产物

- `dist/cijie_grading-1.38.0-py3-none-any.whl`
- `dist/cijie_grading-1.38.0.tar.gz`
- `dist/cijie-1.38.0-data-contract.zip`
- `dist_data/cijie-1.38.0/`：manifest 计数 lexicon 15,753 / lexicon_clean 15,753 / core_content 9,511 / senses_phrases 649。

## 6. 诚实保留的边界

1. **G6/G7 核心内容未全量补齐**：45.01% / 23.41%；8 档预设已 100%，但若导出 G6/G7 全量词表仍需另行补写原创释义。
2. **G1→G2→G3 均值梯度非严格递增**：G3 吸收 the/of/man 等高频功能词，均值 36.53 低于 G2 39.52；G3→G7 严格递增。这是儿童池保守策略的结构性结果，不是错误。
3. **本轮未改 CGF-1.4 / GAI-1.2 公式与切点**：只改同带排序、预设敏感词排除与 15 个词性修正；排序修正会改变预设组成，但不改变单词语义难度分。
4. **15 个词性修正为规则表 + 人工复核式判断**，不是全库真人逐词标注；词库整体仍为自动辅助预标注，`review_status` 保留 `auto_assisted_unreviewed`。
5. **1,010 个现代补充词仍是短文本 + 强收缩（medium）**，抬至 G6 是保守默认；现代原创语料仅 53 篇 / 9,295 token；公版文本占词频主体。
6. **AI 模拟与规则预审不是真人验证**；外部效标仅 Wang & Chen (2020) 一个；未做律师正式意见、软著登记或商标注册；不能绝对保证零法律风险。
7. 默认版 IPA 来自 CMUdict/Misaki 构建期转换（NOTICE 已声明）；clean-room 版无 IPA、P 维精度略低。

## 7. 复现命令

```powershell
Set-Location 'F:\词汇分级'
$env:PYTHONPATH='F:\词汇分级\src'; $env:PYTHONUTF8='1'
python scripts\build_lexicon.py --src-dir data\lexicon_src --out data\cijie_lexicon.tsv --summary reports\lexicon_v1\summary.json --samples 300
python scripts\build_clean_lexicon_v133.py --src-dir data\lexicon_src --out data\cijie_lexicon_clean.tsv --summary reports\lexicon_v1\summary_clean.json --samples 300
python scripts\export_core_content.py
python scripts\curriculum_alignment_v138.py
python -m unittest discover -s tests -q
```