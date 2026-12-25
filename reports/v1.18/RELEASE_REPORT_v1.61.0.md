# 词阶 CiJie v1.61.0 发布报告

- 发布日期：2026-12-25
- 版本：`1.61.0`（CGF-1.4 / GAI-1.2，评分公式未改；词库 15,753 词与 IPA 未改）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 许可证：代码 MIT；原创释义/例句/短语/用法与数据文档按 `LICENSE-CONTENT.md`；IPA 暂按用户要求不追求完全自有版权，来源如实披露。
- 性质：全部 AI 辅助原创内容与规则审计均为 `synthetic=true / human_review=false`；11 档为原创可配置学段预设，不是官方课标词表；**无真实学生数据**。

## 一、本轮完成的核心工作

| # | v1.60 遗留问题 | v1.61 处理 | 证据 |
|---|---|---|---|
| 1 | 用法易错层仅 758 条 / 526 词，top1000 中 553 个高频词缺用法提示 | 新增 5 批原创用法模块（112/110/110/110/111 条）+ 聚合模块，用法层达到 **1,311 条 / 1,079 词** | `src/cijie/usage_notes_v161*.py`、`data/cijie_usage_notes.tsv` |
| 2 | 路线图深度 SLA 未验证 | top500 100% / top1000 99.8% / top2000 51.8% / top3000 35.0%，全部达到或超过 90%/70%/50%/35% | `reports/v1.18/quality_audit_v161.json` |
| 3 | 缺少用法层专项审计与模拟审校记录 | 新增 `scripts/quality_audit_v161.py`、`quality_audit_v161.json`（`passed=true`）、`ai_simulated_review_v161.json`（240 条抽样，0 失败） | `reports/v1.18/` |
| 4 | 历史与新增用法例句存在 4 组重复 | 改写 `sun`/`tree`/`early`/`off` 例句并修正 `early` 词性；全库 1,311 条用法例句精确重复 **0** | `usage_notes_v154.py`、`usage_notes_v161_a.py`、TSV |
| 5 | 数据契约与学习包仍为 1.60.0、用法 758 | 重建 `dist_data/cijie-1.61.0/`；11 档学习包 31,100 行，含用法 4,935→**10,172** | `dist_data/cijie-1.61.0/manifest.json`、`stage_packs/manifest.json` |
| 6 | 测试与文档未覆盖 v1.61 | 新增 `tests/test_v61.py`（7 项）；更新旧测试硬编码；README / CHANGELOG / 升级说明 / 本报告 / DATA_CARD / MODEL_CARD / PROVENANCE / ROADMAP 同步 | `tests/test_v61.py`、`scripts/doc_consistency_v161.py` |

## 二、数据快照

| 指标 | 数值 |
|---|---|
| 主词库 | 15,753 词（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487） |
| IPA 覆盖 | 100%（cmudict_ipa 14,609 / misaki_lexicon_ipa 1,055 / cijie_manual_ipa 52 / cmudict_spelling_variant 37） |
| 原创核心内容 | 15,753 条；G1–G7 每个学段覆盖率 **100%** |
| 义项 / 短语 | 1,331 / 1,715（合计 3,046） |
| 用法易错提示 | **1,311 条 / 1,079 词**（v1.60 为 758 / 526）；学段 G1 201 / G2 212 / G3 503 / G4 129 / G5 178 / G6 57 / G7 31；语域 academic 93 / formal 183 / informal 17 / neutral 1,018 |
| 用法高频覆盖 | top500 500/500=**100%**、top1000 998/1000=**99.8%**、top2000 1,036/2000=**51.8%**、top3000 1,050/3000=**35.0%**、top5000 约 21.4%；全库 1,079/15,753=6.85% |
| 用法例句 | 1,311 条，精确重复 **0**，长度 4–13 词；`validate_usage_notes` 0 问题 |
| 话题索引 | 6,595 行 / 6,333 词 |
| 内容标记 | none 15,660 / medium 50 / high 43（未改） |
| 例句中文译文 | 仍为 **0 条**，状态 `pending_original_translation_no_external_mt`（不接外部机翻） |
| 11 档学段预设 | 500 / 800 / 1,600 / 1,800 / 2,100 / 3,000 / 3,100 / 3,500 / 4,200 / 4,500 / 6,000；数量 100% 达标、核心覆盖 100% |
| 学习包导出 | 11 档 / 31,100 行；有义项 7,556、有短语 5,319、有用法 **10,172** |

## 三、学段口径与版权口径

- 小学/初中 4 档继续排除 `medium/high` 内容标记；高中与 CET 7 档按 v1.59 设计允许敏感词按学段排序进入，并在学段对齐报告中逐档披露。
- 11 档是**自有版权、可配置的量级与主题对齐**，不逐词复制任何官方词表，不标“配套/同步教材”。
- 新增 553 条用法提示为独立原创撰写，未使用外部词典、教材、题库、机器翻译或版权词表；逐条记录来源批次与 `synthetic=true / human_review=false`。
- IPA 按用户要求暂不追求完全自有版权，来源如实披露；clean 词库仍为无 IPA 的 clean-room 对照版本，不用于学习产品。

## 四、测试与校验

| 检查 | 结果 |
|---|---|
| 全量测试 `python -m unittest discover -s tests -p "test_*.py"` | **446 项通过，skipped=2**（日志 `reports/v1.18/tests_v161.log`） |
| 新增 `tests/test_v61.py` | 7 项全部通过 |
| `scripts/quality_audit_v161.py` | `passed=true`（`reports/v1.18/quality_audit_v161.json`） |
| AI 模拟审校 | 240 条抽样 / 0 失败（`reports/v1.18/ai_simulated_review_v161.json`；`synthetic=true / human_review=false`） |
| 文档一致性 | `scripts/doc_consistency_v161.py` → issues=0 |
| 数据契约 | `dist_data/cijie-1.61.0/manifest.json`：lexicon 15,753 / core_content 15,753 / content_provenance 15,753 / senses_phrases 3,046 / usage_notes 1,311 / word_topics 6,595 |
| 学段学习包 | `dist_data/cijie-1.61.0/stage_packs/manifest.json`：11 档 / 31,100 行 / 含用法 10,172 |
| 构建与冒烟 | wheel/sdist 构建，独立虚拟环境安装冒烟：版本 1.61.0、`was → be`、用法层 1,311 条 |

## 五、诚实边界

1. 内容（释义/例句/用法/导出）均为 AI 辅助原创并经规则校验，不是真人编写或真人审校；本轮 AI 模拟审校未冒充真人。
2. 15,753 条核心例句与 1,311 条用法例句尚无原创中文译文；本轮未接入任何外部机器翻译，避免来源污染。
3. 当前没有真实学生数据；真人教师双评、律师复核、软著、商标与 Zenodo DOI 均未完成；不宣称绝对零法律风险。
4. 新增用法提示虽经字段校验与规则审校，仍可能存在不自然表达、搭配偏好或语域判断偏差，正式出版/教学使用前建议真人教师抽检。
5. 学段预设、探针与课标量级仅为原创方向性对齐，不是官方课标、教材或考试范围；全库用法摊薄深度 6.85% 仍低，深度优先服务高频词。
