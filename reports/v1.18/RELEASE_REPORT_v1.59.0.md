# 词阶 CiJie v1.59.0 发布报告

- 发布日期：2026-12-25
- 版本：`1.59.0`（CGF-1.4 / GAI-1.2，分数公式未改）
- 仓库：<https://github.com/goodfineday/cijie-grading>
- 许可证：代码 MIT；原创释义/例句/短语/用法与数据文档按 `LICENSE-CONTENT.md`；IPA 暂按用户要求不追求完全自有版权，来源如实披露。
- 性质：全部 AI 辅助原创内容与规则审计均为 `synthetic=true / human_review=false`；11 档为原创可配置学段预设，不是官方课标词表；**无真实学生数据**。

## 一、本轮解决的九组问题

| # | 问题（v1.58 审计定位） | v1.59 处理 | 证据 |
|---|---|---|---|
| 1 | IPA 系统性错误（`ʌ→ə`、`ɜr→ər`、`does→dɪz`、`spring→spərɪŋ`、多主重音、`ə` 落在重读音节） | CMUdict 批量首读音 + 标准美式转换；单一主重音；修复旧归一化 | `src/cijie/ipa.py`、`ipa_audit_v159.json` |
| 2 | 复习答错调度不一致、日期顺序未校验、同日多答无法顺序导入 | 答错统一次日复习；状态日期顺序校验；`attempt_id` 幂等 | `src/cijie/review.py`、`tests/test_v59.py` |
| 3 | 中高学段把 `medium/high` 内容标记整类排除，误伤 `death/fight/fear/crime` | 小学/初中继续排除；高中与 CET 7 档不再整类排除 | `grade_alignment.py` |
| 4 | 现代种子词全局硬优先，低学段/高学段梯度失真 | 种子 CJI 上限 + 学段配额 + 种子占比上限 0.60 | `PRESET_SEED_CJI_CEILING_V159`、`PRESET_BAND_QUOTAS_V159` |
| 5 | 小程序 7 天计划把数百词均分，单日不可执行 | 每日新词上限 20；7 天只排 140 词并报告剩余；schema 1.1 | `plan.json`、`exporters.py` |
| 6 | 屈折形词元/同形词次词性/SDK 字段缺失 | 13 个屈折形归并；`pos_secondary` 回落；SDK 输出完整词元字段 | `sdk.py`、`content_overrides_v158.py` |
| 7 | 短语只挂部分中心词；缺内容仍像完整记录 | 短语挂全部实词中心词；缺失内容显式 `content_status=missing` | `sdk.py`、`cijie_core_content.tsv` |
| 8 | 导出非原子、CSV 为 CRLF、失败可能破坏旧包 | staging + 备份整体替换、失败回滚；BOM + LF；XLSX 原子写 | `exporters.py`、单测 |
| 9 | 文档/审计/证据缺口 | 新审计脚本、升级说明、发布报告、README/CHANGELOG | 本文件、`reports/v1.18/quality_audit_v159.json` |

## 二、数据快照

| 指标 | 数值 |
|---|---|
| 主词库 | 15,753 词（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487） |
| IPA 覆盖 | 100%（缺失 0、坏字符 0、多主重音 0、多音节无主重音 0、重读开头 `ə` 0） |
| IPA 来源 | `cmudict_ipa` 14,609 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 52 / `cmudict_spelling_variant` 37 |
| 含 `ʌ` 词 | 1,189；含 `ɜr` 词 691 |
| 原创核心内容 | 13,907 条；G1–G6 覆盖 100%，G7 缺 1,846 词（全部显式 `missing`，未编造） |
| 义项 / 短语 | 1,331 / 1,715，合计 3,046；短语 1,715 条已有确定性 ID |
| 用法 | 758 条 |
| 多词性 `pos_secondary` | 307 词 |
| 内容标记 | none 15,660 / medium 50 / high 43 |
| 例句中文译文 | 0 条，状态 `pending_original_translation_no_external_mt`（不接外部机翻） |
| 11 档学段预设 | 500 / 800 / 1,600 / 1,800 / 2,100 / 3,000 / 3,100 / 3,500 / 4,200 / 4,500 / 6,000，数量 100% 达标、平均 CJI 严格递增 |
| 学习包导出 | 11 档 / 31,100 行；有义项 7,556、有短语 5,319、有用法 4,935 |

## 三、学段口径

- `primary_basic / primary_core`：儿童优先（`child_first`），内容标记仅 `none`。
- `junior_basic / junior_core`：仍排除 `medium / high`；`junior_core` 现代关键词 11/13，刻意不含 `globalization / sustainable`。
- `senior_compulsory / senior_basic / senior_selective / senior_core / senior_elective / cet4_core / cet6_core`：内容标记不再整类排除；现代关键词 13/13；`death / fight / fear / crime` 可按学段排序进入。
- 再次说明：以上为**自有版权、可配置的量级与主题对齐**，不逐词复制任何官方词表，不标“配套/同步教材”。

## 四、测试与校验

| 检查 | 结果 |
|---|---|
| 全量测试 `python -m unittest discover -s tests -p "test_*.py"` | **432 项通过，skipped=2**（`reports/v1.18/test_run_v159_full.txt`） |
| 新增 `tests/test_v59.py` | 12 项全部通过（IPA、复习、预设、SDK、导出/回滚） |
| `scripts/quality_audit_v159.py` | `passed=true`（version 1.59.0；`reports/v1.18/quality_audit_v159.json`） |
| 数据契约 | `dist_data/cijie-1.59.0/manifest.json`：lexicon 15,753 / core 13,907 / senses_phrases 3,046 / word_topics 6,595 / usage 758 |
| 学段学习包 | `dist_data/cijie-1.59.0/stage_packs/manifest.json`：11 档 / 31,100 行 / 核心 100% |
| 数据确定性 | 主词库 LF 并与包内副本同字节；CSV 为 UTF-8 BOM + LF |

## 五、诚实边界

1. 内容（释义/例句/用法/导出）均为 AI 辅助原创并经规则校验，不是真人编写或真人审校；本轮未冒充真人。
2. 无真实学生试测数据、无真人教师双评、无律师法律意见、无软著/商标/DOI；不宣称绝对零法律风险。
3. IPA 采用开放许可来源 + 少量项目校订，按用户要求现阶段不追求音标完全自有版权；若未来要求完全自有，应切换到 clean-room / 自研 G2P 路线并单独评估质量。
4. 1,846 个 G7 词缺核心释义/例句；例句中文译文全部待补。后续应用AI拟定但必须单列并标注 synthetic，不能把“生成完成”表述为“已人工审校”。
5. 派生 clean 词库未在本轮全量重建，仅作 clean-room 敏感性对照，不替代主学习词库。