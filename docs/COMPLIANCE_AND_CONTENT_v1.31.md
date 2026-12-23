# v1.31.0 合规与内容收口说明（完全自有版权路线）

> 本版**不改变** CGF-1.4 算法、不改变默认词频来源（`CiJie-Original-Frequency-1.0`），只做「版权合规收口 + 透明度 + 原创内容 + 复现与清理」。所有验证仍为 **AI 模拟/内部验证**，不是真人研究；本文不构成法律意见。

## 一、这版到底解决了什么

| 上轮建议 | v1.31 落地结果 | 仍诚实保留 |
|---|---|---|
| P0-① IPA 第三方来源、无 NOTICE | 新增根目录 `NOTICE` 并复制进 `src/cijie/NOTICE` 随包分发；`license-audit` 增加 `notice_present` / `zipf_sources`；集中列明 CMUdict（BSD 风格）、Misaki（Apache-2.0）、Wang & Chen（CC BY 4.0 聚合统计） | IPA 仍是转换结果（CMUdict 14,609 + 拼写变体 37 + Misaki 1,055 + 自研 morph 43 / rule 9），**未自建全量 G2P**；商用请保留 NOTICE 并建议律师确认 |
| P0-② 公版语料缺现代词（1,010 词回退 1.0） | 词库新增逐词 `zipf_source` 列：`own_profile` 14,743 / `fallback_1` 1,010（G6 98 / G7 912），不再黑箱；未用“围绕待测词写例句”的方式伪造频率 | 1,010 个专业/现代词仍是回退值 1.0；5 个罕见书面词（florid / pariah / reprobate / stalwart / surfeit）仍受公版文学语料时代偏差影响落 S4 |
| P0-③ Git 历史含旧 wordfreq/MIT blob | 重写 Git 历史，移除 `data/cijie_lexicon.tsv`、`src/cijie/data/cijie_lexicon.tsv`、`data/cijie_lexicon_mit.tsv`、`data/external/frequencywords_en_zipf.tsv` 的历史 blob；旧 Release（< v1.30）资产下架；v1.30+ 新资产为干净数据（详见 `docs/HISTORY_PURGE_v1.31.md`） | GitHub 对已删除对象可能存在缓存/按 SHA 短期可访问，**无法承诺全网零残留**；旧 tag 指向重写后的无数据提交，仅作历史标记 |
| P0-④ 学段漂移、缺迁移表 | 新增 `scripts/grade_migration_v130.py` → `reports/v1.18/grade_migration_v129_to_v130.tsv`（5,176 词 old→new 学段对照，仅标签不含旧词频）与 `.json` 汇总 | 学段变化是换词频画像的必然结果；迁移表用于复核，不代表旧学段是官方标准 |
| P1-⑤ 义项/短语薄 | 新增 10 个多义词 ×2 义项（20 条）+ 20 条短语，全部原创：义项 112→**132 条**（覆盖 66 词，0.42%）、短语 180→**200 条** | 义项/短语仍是种子层，远未覆盖全部多义词 |
| P1-⑥ G6/G7 核心内容 | 新增 G5 60 + G6 30 + G7 30 = **120 条原创释义/例句**；核心内容 8,315→**8,435 条**；覆盖率 G5 79.79%→**82.32%**、G6 40.77%→**41.66%**、G7 15.73%→**16.25%**，总 **53.55%** | G6/G7 仍稀疏，按高频优先补，不追求逐词全覆盖 |
| P1-⑦ 外部效标单一 | 重跑锚点/嵌套验证并归档；外部效标仍只有 Wang & Chen (2020) | **没有第二个许可干净的真人效标**；AI 模拟只作预验证 |
| P1-⑧ 再校准敏感性 | 用自有词频重跑 `validate --nested`：嵌套精确率 0.8000（固定先验 0.7933）、相邻 0.9933；锚点 ρ=0.9653（95% CI 0.9514–0.9728） | 锚点仅 150 词，属内部一致性证据；未改 CGF-1.4 公式 |
| P1-⑨ 15,441 未复核词 | 仍为 `auto_assisted_unreviewed`（312 curated）；本轮扩的是原创内容，不是逐词审校 | 未完成前 3,000 词人工/AI 复核队列 |
| P2-⑩ 语料脚本未入库 | 新增 `data/own_corpus/own_pd_kids_ids_v129.txt`（419 个儿童池编号）与 `scripts/download_pd_corpus_v131.py`（下载到仓库外、`--verify-sha` 可校验） | 不同镜像文件头/换行可能不同，sha 不一致时脚本如实列出 |
| P2-⑪ 历史文档口径 | 本说明 + README/CHANGELOG/旧文档状态注统一以 v1.31 为准 | 历史报告保留原文与日期，不回写成新结论 |
| P2-⑫ 软著/商标/律师 | 仍只能提供材料与 AI 模拟预审，真实提交不可代办 | **未做**律师复核、软著登记、商标检索/申请 |
| P2-⑬ 学段预设复核 | 按 v1.31 默认词库重导出 5 套预设（primary 800 / junior 1,800 / senior 3,500 / CET4 4,500 / CET6 6,000）到 `reports/v1.18/school_presets_v131/` | 预设是原创参考，不是任何官方课标/教材对应，也不是官方专八词表 |
| P2-⑭ 规模/专八 | 词库 15,753 词不变；新增 120 条原创内容提升可用性 | 未扩词表、不宣称“覆盖专八”；如需专八话题需另立原创候选词表并复核 |
| P2-⑮ 资料模板 | 用 v1.31 默认词库重生成 G5/G7 资料样例包（各 10 词，五件套质检通过） | 听写/词根/搭配/错词重测等新模板形态未新增 |

## 二、v1.31 关键数字

- 词库：15,753 词 / **57 列**（新增 `zipf_source`）；学段分布不变 G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,370 / G6 3,370 / G7 5,829。
- 词频：`own_profile` 14,743（93.59%）/ `fallback_1` 1,010（6.41%）；`wordfreq` 不在依赖、不在列名、不在默认构建与评测路径。
- 核心原创内容：**8,435 条**，总覆盖 53.55%；G1 100% / G2 100% / G3 99.83% / G4 97.22% / G5 82.32% / G6 41.66% / G7 16.25%。
- 义项/短语：132 条义项（66 词）/ 200 条短语；`audit_core_content.py` 0 问题。
- 验证（全部自有词频、`wordfreq_used=false`）：
  - 锚点 in-sample：Spearman **0.9653**、exact **0.7467**、adjacent **0.9933**；Bootstrap 95% CI ρ 0.9514–0.9728。
  - 嵌套 5 折（inner 3 折、岭回归重学权重/选 λ/重拟合边界）：mean exact **0.8000**（SD 0.0527）、mean adjacent **0.9933**；固定先验 exact 0.7933。
  - AI 模拟稳定性（5 种子，synthetic，不是真人）：教师 α 0.9378、ICC 0.9383（维度最低均值 0.78）；45 人模拟班重测 ICC 0.9678、SEM 6.46。
- 核心内容/词库同步：`data/cijie_lexicon.tsv` == `src/cijie/data/cijie_lexicon.tsv`；`data/cijie_core_content.tsv` 8,435 行；`data/cijie_senses_phrases.tsv` 332 行。

## 三、许可与版权结构（商用前请读）

1. **代码**：MIT（`LICENSE`）。
2. **算法规范、词库标注、原创释义/例句、义项/短语、资料模板、文档**：`CiJie-Original-Content-1.0`（`LICENSE-DOCS.md`），作者保留版权，允许含商业使用与改编，须署名并保留声明。
3. **词频**：`CiJie-Original-Frequency-1.0`，由本项目脚本统计 Project Gutenberg 美国公版文本（977 本，原文不入库/不分发）+ 本项目原创语料得到；不含 wordfreq / FrequencyWords 等第三方频率数据。
4. **音标**：CMUdict（BSD 风格，须致谢 Carnegie Mellon University）与 Misaki（Apache-2.0，仅转换后 IPA 字符串）以及本项目自研少量规则。**这一项是默认词库中唯一仍含第三方转换结果的列**，已在 `NOTICE` 完整声明。
5. **外部效标**：Wang & Chen (2020) CC BY 4.0；原始 `Table_1.xlsx` 从未进入仓库（被 `.gitignore` 排除），v1.31 本地副本也已删除，仓库只保留聚合统计报告；复跑时自行从论文补充材料下载（说明见 `reports/v1.16/external_data/README.md`，该目录默认不入库）。
6. 不是“零风险”承诺：权利要求、软著、商标与具体商用场景需律师按实际情况复核。

## 四、复现命令

```powershell
$env:PYTHONPATH='F:\词汇分级\src'; $env:PYTHONUTF8='1'
python scripts\build_lexicon.py                      # 重建默认词库（约 6 分钟）
python scripts\export_core_content.py                # 导出 8,435 条核心内容与 332 条义项/短语
python scripts\audit_core_content.py                 # 原创内容审计（应 0 问题）
python scripts\audit_own_default_v131.py             # v1.31 收口审计
python scripts\grade_migration_v130.py --old-lexicon <v1.29 旧词库.tsv>
python -m unittest discover -s tests -q              # 235 项测试
python -m build --no-isolation                       # 构建 wheel / sdist
```