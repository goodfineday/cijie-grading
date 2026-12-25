# 词阶 CiJie v1.60.0 发布报告

- 发布日期：2026-12-25
- 版本：`1.60.0`（CGF-1.4 / GAI-1.2，评分公式未改；IPA 未改）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 许可证：代码 MIT；原创释义/例句/短语/用法与数据文档按 `LICENSE-CONTENT.md`；IPA 暂按用户要求不追求完全自有版权，来源如实披露。
- 性质：全部 AI 辅助原创内容与规则审计均为 `synthetic=true / human_review=false`；11 档为原创可配置学段预设，不是官方课标词表；**无真实学生数据**。

## 一、本轮完成的核心工作

| # | v1.59 遗留问题 | v1.60 处理 | 证据 |
|---|---|---|---|
| 1 | 1,846 个 G7 词缺原创核心释义与英文例句，SDK 返回 `content_status=missing` | 新增 10 个 G7 原创内容模块 + 聚合模块，补齐 1,846 条；`CORE_ENTRIES` / `CORE_BY_WORD` 达到 15,753 | `src/cijie/core_content_v160*.py`、`data/cijie_core_content.tsv` |
| 2 | 逐条来源台账止于 13,907 条 | `AGGREGATE_MODULES` 加入 `core_content_v160`，重导 15,753 条台账；新条目批次 1.60 | `data/cijie_core_provenance.tsv`、`scripts/export_provenance_v152.py` |
| 3 | 无针对全量覆盖的自动验收与 AI 模拟审校记录 | 新增 `scripts/quality_audit_v160.py`、`quality_audit_v160.json`、`ai_simulated_review_v160.json`（384 条确定性抽样，0 失败） | `reports/v1.18/` |
| 4 | 静态质量/对齐/效度报告仍停留在旧核心数 | 刷新内容质量、学段对齐、外部方向性、效度、项目健康、审校队列与 AI 编辑复审报告；对齐报告按配置范围披露敏感词排除 | `reports/v1.18/*.json`、`docs/CONTENT_QUALITY_v1.54.md` 等 |
| 5 | 数据契约与学习包仍为 1.59.0、核心 13,907 | 重建 `dist_data/cijie-1.60.0/` 数据契约与 11 档学习包（31,100 行、核心 100%） | `dist_data/cijie-1.60.0/manifest.json`、`stage_packs/manifest.json` |
| 6 | 测试与文档未覆盖 v1.60 | 新增 `tests/test_v60.py`（7 项）；更新旧测试硬编码；README / CHANGELOG / 升级说明 / 本报告 / DATA_CARD / MODEL_CARD / PROVENANCE / ROADMAP 同步 | `tests/test_v60.py`、本文件 |

## 二、数据快照

| 指标 | 数值 |
|---|---|
| 主词库 | 15,753 词（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487） |
| IPA 覆盖 | 100%（来源分布与 v1.59 相同：cmudict_ipa 14,609 / misaki_lexicon_ipa 1,055 / cijie_manual_ipa 52 / cmudict_spelling_variant 37） |
| 原创核心内容 | **15,753 条**；G1–G7 每个学段覆盖率 **100%**；v1.60 新增 **1,846 条 G7** |
| 核心例句重复 | 精确重复 **0**；全库 15,753 条例句均包含词头；长度 4–15 词 |
| 新条目质量 | 1,846 条：释义纯中文、例句 5–12 词、含词头、无重复 |
| 核心内容来源台账 | 15,753 行 / 15,753 词（100%）；新 1,846 条 `batch_version=1.60`、`synthetic=true`、`human_review=false` |
| 义项 / 短语 / 用法 | 1,331 / 1,715（合计 3,046）/ 758（与 v1.59 相同） |
| 话题索引 | 6,595 行 / 6,333 词 |
| 内容标记 | none 15,660 / medium 50 / high 43（与 v1.59 相同） |
| 例句中文译文 | 仍为 **0 条**，状态 `pending_original_translation_no_external_mt`（不接外部机翻） |
| 11 档学段预设 | 500 / 800 / 1,600 / 1,800 / 2,100 / 3,000 / 3,100 / 3,500 / 4,200 / 4,500 / 6,000；数量 100% 达标、核心覆盖 100% |
| 学习包导出 | 11 档 / 31,100 行；有义项 7,556、有短语 5,319、有用法 4,935 |

## 三、学段口径与版权口径

- 小学/初中 4 档继续排除 `medium/high` 内容标记；高中与 CET 7 档按 v1.59 设计允许敏感词按学段排序进入，并在刷新后的学段对齐报告中逐档披露数量（`unfiltered_presets_with_flagged_terms`）。
- 11 档是**自有版权、可配置的量级与主题对齐**，不逐词复制任何官方词表，不标“配套/同步教材”。
- 新增 1,846 条释义/例句均为独立原创撰写，未接入外部词典、教材、题库、机器翻译或版权词表；逐条记录来源模块与批次。
- IPA 按用户要求暂不追求完全自有版权，来源如实披露；clean 词库仍为无 IPA 的 clean-room 对照版本，不用于学习产品。

## 四、测试与校验

| 检查 | 结果 |
|---|---|
| 全量测试 `python -m unittest discover -s tests -p "test_*.py"` | **439 项通过，skipped=2**（约 111 秒；日志 `reports/v1.18/tests_v160.log`） |
| 新增 `tests/test_v60.py` | 7 项全部通过 |
| `scripts/quality_audit_v160.py` | `passed=true`（`reports/v1.18/quality_audit_v160.json`） |
| AI 模拟审校 | 384 条抽样 / 0 失败（`reports/v1.18/ai_simulated_review_v160.json`；`synthetic=true / human_review=false`） |
| 数据契约 | `dist_data/cijie-1.60.0/manifest.json`：lexicon 15,753 / core_content 15,753 / content_provenance 15,753 / senses_phrases 3,046 / word_topics 6,595 / usage 758 |
| 学段学习包 | `dist_data/cijie-1.60.0/stage_packs/manifest.json`：11 档 / 31,100 行 / 核心 100% |
| 构建与冒烟 | wheel/sdist 构建，独立虚拟环境安装冒烟：版本 1.60.0、`aardvark`/`zoologist` 内容完整、`was → be` |

## 五、诚实边界

1. 内容（释义/例句/用法/导出）均为 AI 辅助原创并经规则校验，不是真人编写或真人审校；本轮未冒充真人。
2. 15,753 条例句尚无原创中文译文；本轮未接入任何外部机器翻译，避免来源污染。
3. 当前没有真实学生数据；真人教师双评、律师复核、软著、商标与 Zenodo DOI 均未完成；不宣称绝对零法律风险。
4. 新条目虽经规则校验与 AI 模拟审校，仍可能存在不自然表达或释义偏差，正式出版/教学使用前建议真人编审。
5. 学段预设、探针与课标量级仅为原创方向性对齐，不是官方课标、教材或考试范围。