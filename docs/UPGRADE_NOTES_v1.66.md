# 词阶 CiJie v1.66.0 升级说明

更新日期：2026-12-26
版本：v1.66.0（算法仍为冻结的 CGF-1.4 / GAI-1.2，本轮不改分级模型与主词库 15,753 词）

## 1. 本轮目标与完成度

针对上一轮“问题与不足”清单中可在一个版本内落地的 P0/P1 项，本轮完成：

| 项目 | v1.65.0 | v1.66.0 | 状态 |
|---|---:|---:|---|
| 核心原创内容（释义+例句+中文译文） | 15,753 | 15,753（8 条定点修订） | 100% 覆盖 |
| 用法易错层 | 2,135 条 / 1,903 词 | **2,335 条 / 2,103 词** | +200 条，覆盖 top3000–5000 |
| 词频 top2000 / 3000 / 5000 用法覆盖率 | 82.0% / 59.4% / 37.6% | **82.0% / 66.1% / 41.62%** | 中高频段抬升 |
| 义项 / 短语 | 1,371 / 1,775 = 3,146 | **1,412 / 1,804 = 3,216** | +41 义项，净增 +29 短语（11 条与既有重复已去重） |
| 原创分级短文 | 49（每学段 7） | **63（每学段 9）** | +14 篇 |
| 短文专名排除后可识别率 | — | **99.57%** | 63 篇全部含译文与 ≥2 道带答案题 |
| 语义金标准 | 42 条，单评 | **120 条，两位 AI 模拟评分员独立双评** | 共识均分 4.992，4 条非满分 |
| AI 模拟审校留痕 | 21,083 条 | **21,367 条** | 全部 `synthetic=true / human_review=false` |
| 话题索引 | 8,830 行 / 8,413 词（53.41%） | 不变 | 话题金标准 98 条不变，仍是 AI 模拟样本 |
| 独立留出探针 | primary/junior/academic | 不变 | `junior_core` 仍为 65.0% 短板，未粉饰 |

## 2. 内容升级明细

### 2.1 用法层 +200 条（top3000–5000 中高频）

- 新增版本化来源：`sources/v1.66/usage_new_01.txt`～`usage_new_04.txt`（各 50 条）。
- 选词来自 `out/v166/usage_gap.py` 诊断出的 top2001–5000 未覆盖词，覆盖 `extended / frequent / meadow / earn / overcome / dig` 等 200 个中高频词。
- 新增 `scripts/export_usage_v166.py`：从 `sources/v1.64`（基线 + 新批）、`sources/v1.65`、`sources/v1.66` 合并，输出 `data/cijie_usage_notes.tsv` 与包内副本；同键幂等替换、词头/例句/译文校验。
- 修复 2 条例句词头缺失：`overcome` 原用过去式改为原形；`dig` 原用 dug 改为原形。
- AI 模拟双评发现 `sharp + noun` 搭配标签与表语例句不匹配，已在导出阶段定点修订为 `sharp enough to`（来源仍可追溯）。

### 2.2 义项/短语扩容（G5–G7 学术多义与逻辑短语）

- 新增 `src/cijie/senses_phrases_v166.py`：`SENSE_V166_ENTRIES` 41 条、`PHRASE_V166_ENTRIES` 40 条源条目，全部原创例句 + 中文译文，`origin=cijie_original_ai_assisted_v1.66`。
- 合并后实际净增 **41 义项 + 29 短语**（11 条短语名与既有短语重复，自动去重并在报告中如实说明）。
- 总计 **3,216 条（1,412 义项 + 1,804 短语）**，全部含唯一中文译文；学段分布 G1 266 / G2 386 / G3 579 / G4 632 / G5 619 / G6 597 / G7 137。

### 2.3 语义与适龄性定点修复（8 条）

新增 `src/cijie/content_overrides_v166.py`，已合并进 `core_content.py` 并导出到 `data/cijie_core_content.tsv`：

- `ostler`：标注“旧时用语”，例句改为古老故事语境，降低突兀感；
- `cistern`：改为村庄收集雨水的实用场景，避免阴森联想；
- `excellently`：替换生硬搭配，改为校园剧语境；
- `lapidary`：释义补“宝石匠”名词义，匹配例句；
- `cobble`：释义补“用圆石铺（路）”动词义，匹配例句；
- `federally`：释义改为“由联邦政府（资助或管理）”，去掉生硬“地”字；
- `mocha`：释义明确为“摩卡咖啡”；
- `pueblo`：释义补充“普韦布洛（美洲原住民传统村落）”。

### 2.4 分级短文扩至 63 篇

- 新增 `src/cijie/passages_v166.py`：14 篇（G1–G7 每学段 +2），全部原创标题、正文、中文译文、2 道带答案理解题。
- 低学段有意控制超纲词与句子长度：G1 平均 55.9 词、G2 64.7 词；超学段词占比均值 G1 21.46% / G2 11.69% / G3 3.75% / G4 3.43% / G5 1.53% / G6 0.73% / G7 0%。
- 新增 `scripts/passages_audit_v166.py`：把 `Mina/Sam/Nora/Leo/Priya/Daniel` 等专名单独统计，不再误算生词；每篇输出 `above_grade_words` 及中文释义，直接可作为课前预教清单。

## 3. 证据与审校升级

- `data/cijie_semantic_gold_v166.tsv`：120 条分层样本（core 38 / usage 38 / sense 16 / phrase 16 / passage 12），两位 AI 模拟评分员分别按“语义准确”与“教学适龄/自然度”独立评分，再取保守共识（min）。
  - 共识均分 **4.992**，通过率 100%，4 条非满分（`ostler`、`morgue`、`casino`、`federally` 的适龄性 4 分），全部如实保留为改进线索。
  - 双评 480 个评分单元：精确一致率 **99.17%**，±1 内一致 **100%**，PABAK **0.9833**；普通二次加权 kappa 约 0.0，是评分高度偏 5 分且仅 4 处 5/4 分歧导致的“病程率悖论”，报告中同时给出 PABAK 并说明，不拿 kappa 误导。
- 新增 `scripts/make_semantic_sample_v166.py`、`build_semantic_gold_v166.py`、`semantic_audit_v166.py`、`semantic_audit_v166.json`。
- 新增真人审校工具包：`scripts/make_human_review_kit_v166.py` 生成空白工作表 `reports/v1.18/human_review_worksheet_v166.tsv`（120 行，不预填 AI 分数）；`scripts/analyze_human_review_v166.py` 仅接受真人完整填写后汇总一致性，拒绝空白表。
- `quality_audit_v166.json`：核心 15,753 + 用法 2,335 + 义项短语 3,216 例句译文全部覆盖、0 失败、0 重复例句。
- `content_review_ledger_v166.tsv`：21,367 条逐条 AI 模拟审校留痕（核心 15,753 + 用法 2,335 + 义项短语 3,216 + 短文 63），全部 `synthetic=true / human_review=false`。

## 4. 诚实边界（未因本轮升级而消失）

1. 本轮**仍无真人教师双评、无真实学生试测、无 IRT/DIF**；AI 模拟双评、PABAK 与金标准不能冒充真人信度，不是真人双盲。
2. `junior_core` 留出覆盖 65.0%（52/80）仍是真实短板；本轮扩的是用法/义项/短文，没有为数字调整初中预设。
3. 话题索引仍 53.41% 覆盖、98 条 AI 模拟话题金标准不变，不是全库精确率。
4. IPA 按用户决定暂不作为完全自有版权阻塞项；主词库仍含 CMUdict/Misaki 来源并逐条记录。
5. 软著、商标、时间戳/公证、律师意见均未提交或生效；本轮只更新内部存证清单与律师尽调包。
6. 不宣称绝对零法律风险；AI 辅助内容的可版权性与商业使用边界需专业律师评估。

## 5. 复现命令

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/rebuild_v166.py          # 一键重建数据、全部 v1.66 审计、文档与一致性检查
python -m unittest discover -s tests    # 全量测试
python scripts/doc_consistency_v166.py  # 文档口径一致性
```