# 词阶 CiJie v1.58 升级说明：正确性、现代主题学段覆盖与同形词原创内容

- 版本：`1.58.0`（CGF-1.4 / GAI-1.2 冻结；未修改分级算法阈值）
- 日期：2026-12-25
- 原则：词条总量保持 **15,753**、原创核心释义/例句保持 **13,907 条**、义项/短语保持 **1,331 / 1,715 条（3,046）**、用法保持 **758 条**；所有新增或修订释义/例句均为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`；11 档学段预设是**原创可配置预设，不是官方课标、教材或考试范围**；IPA 按用户要求暂不追求完全自有版权。

## 一、修复的正确性问题

### 1. 间隔复习与状态安全（`src/cijie/review.py`）

| 问题 | v1.58 修复 |
|---|---|
| 乱序作答记录按输入顺序应用，旧日期会把新阶段回滚 | 先解析并按 `(date, 原始下标)` 稳定排序；仅按时间顺序应用 |
| 重复导入同一 CSV 会重复累加 attempts/correct | 以历史 `(date, word)` 为幂等键：结果相同则跳过并计入 `skipped_duplicates`，结果冲突则报错 |
| 作答日期可早于创建日期或早于该词上次复习日期 | 明确拒绝并给出原因，保护时间线 |
| `attempts` 达到 1000 上限后 `correct` 仍继续增加导致 `accuracy > 1` | `correct` 与 `attempts` 同步封顶 |
| 状态文件只做浅校验 | 校验 cards/history 结构、stage 0–6、计数非负、`correct <= attempts`、accuracy 与 `correct/attempts` 偏差 ≤ 0.02、日期严格 `YYYY-MM-DD`、历史字段与正确结果一致 |
| 日期解析允许 `2026-1-2` 等非规范格式 | 改为严格 `YYYY-MM-DD`；支持 `datetime`/`date` 对象 |
| 薄弱词上限因 `diagnose_state(top_n=10)` 截断而可能返回 0 | 计划生成时取全部薄弱词再应用 `weak_limit` |
| 初高中预设新词优先 `the/and/was` 等 G1/G2 功能词 | 非小学预设优先 G3+ 新词，G3+ 用尽后再回退 G1/G2 |
| 状态/计划写盘换行随平台变化 | 状态与计划文件强制 LF、结尾换行、原子替换 |

### 2. 多端导出确定性（`src/cijie/exporters.py`）

- JSON / HTML / manifest / 计划文件统一通过原子写入强制 LF 与结尾换行；
- XLSX 使用固定时间戳（1980-01-01）与排序条目，重复导出字节一致；
- 小程序 7 天计划用 `divmod` 分配余数：15 词为 `3/2/2/2/2/2/2`，不再出现 `3/3/3/3/3/0/0`；
- 导出前清理上一次生成的已知产物（`words.json`、`words.csv`、`anki_import.tsv`、`quizlet_import.tsv`、`cijie_words.xlsx`、`printable.html`、`manifest.json`、`miniprogram/`），保留用户自定义文件；
- `preset` 参数统一大小写归一；ZIP 临时文件写入后原子替换。

## 二、学段预设：现代主题覆盖重构（`src/cijie/grade_alignment.py`）

### 根因

旧版 `curriculum_priority` 把 `CURRICULUM_PRIORITY_ALPHA=0.0`，排序完全依赖历史公版语料词频（19 世纪文本占比较高），导致现代科技/环境/社会词被系统性压低：`junior_core`、`senior_compulsory`、`senior_core` 均无 `technology / data / software / climate / pollution / volunteer / stress / sustainable / innovation / globalization / assessment / algorithm / digital`。

### v1.58 方案（不改 CJI / GAI / 学段带，只改预设内部选词）

1. **固定学段配额**：保留 11 档目标总量与 G1/G2 锁定 400/400 的既有口径，按 `PRESET_BAND_QUOTAS_V158` 分配 G3–G7；
2. **原创现代种子与主题加权**：`CURRICULUM_MODERN_SEED_TERMS`（110 词）按项目编辑顺序优先，其余词加现代主题 +0.65、base +0.20、屈折/专名 −0.50、学术 +0.10；种子顺序是项目编辑选择，不是任何官方词表；
3. **核心内容覆盖过滤**：只选择已有原创核心释义/例句的词，预设 `core_coverage` 保持 1.0；
4. **输出顺序兼容**：G1/G2 在前，其余按既有 `curriculum_priority` 降序，保持历史导出与测试契约；选词集合由新配额决定。

### 结果（`reports/v1.18/upgrade_audit_v158.json`）

- 13 个审计点名词在 `junior_basic / junior_core / senior_compulsory / senior_basic / senior_selective / senior_core / senior_elective / cet4_core / cet6_core` 全部命中（缺失 0）；
- 旧词频尾部词 `goodly / wistful / approbation / hovel` 不再进入 `senior_core`；
- 全部 11 档核心覆盖 1.0；总量保持 500 / 800 / 1,600 / 1,800 / 2,100 / 3,000 / 3,100 / 3,500 / 4,200 / 4,500 / 6,000。

| 预设 | 总量 | G1 | G2 | G3 | G4 | G5 | G6 | G7 | 现代13词 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| primary_basic | 500 | 400 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| primary_core | 800 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 |
| junior_basic | 1,600 | 400 | 400 | 588 | 89 | 81 | 28 | 14 | 13 |
| junior_core | 1,800 | 400 | 400 | 708 | 122 | 106 | 44 | 20 | 13 |
| senior_compulsory | 2,100 | 400 | 400 | 872 | 168 | 158 | 78 | 24 | 13 |
| senior_basic | 3,000 | 400 | 400 | 1,293 | 331 | 311 | 235 | 30 | 13 |
| senior_selective | 3,100 | 400 | 400 | 1,321 | 353 | 329 | 257 | 40 | 13 |
| senior_core | 3,500 | 400 | 400 | 1,430 | 461 | 440 | 320 | 49 | 13 |
| senior_elective | 4,200 | 400 | 400 | 1,541 | 640 | 654 | 421 | 144 | 13 |
| cet4_core | 4,500 | 400 | 400 | 1,557 | 731 | 740 | 463 | 209 | 13 |
| cet6_core | 6,000 | 400 | 400 | 1,579 | 1,153 | 1,089 | 788 | 591 | 13 |

## 三、同形词元数据与原创内容修正（`src/cijie/content_overrides_v158.py`）

原问题：通用词形还原把独立词义并入屈折词（found→find、saw→see、lay→lie 等），`PROPER_NAMES` 又把 may/march/august/china 简单标成 `proper_name`。v1.58 对 17 个词条原地覆盖，不新增词条、不改变词频或学段带：

| 单词 | entry_type | lemma | 修正后核心释义（原创） | 原创例句 |
|---|---|---|---|---|
| found | base | found | 建立；创办；find 的过去式 | They plan to found a school reading club this year. |
| may | base | may | 可以；可能；五月（May） | May I open the window after class? |
| march | base | march | 行进；游行；三月（March） | The students march in the school parade every spring. |
| august | base | august | 八月（August）；威严的 | The new term begins in August. |
| polish | base | polish | 擦亮；抛光；波兰的；波兰语 | Please polish your shoes before the ceremony. |
| china | base | china | 中国；瓷器 | China is famous for fine china. |
| saw | base | saw | 锯子；看见（see 的过去式） | He used a saw to cut the wood. |
| lay | base | lay | 放置；下蛋；lie 的过去式 | Please lay the books on the desk. |
| rose | base | rose | 玫瑰；rise 的过去式 | A red rose is growing beside the gate. |
| shot | base | shot | 射击；投篮；镜头；shoot 的过去式 | He took a shot at the basket. |
| spoke | base | spoke | 辐条；说话（speak 的过去式） | One spoke of the wheel was broken. |
| thought | base | thought | 想法；思考；think 的过去式 | That is a useful thought for our project. |
| bit | base | bit | 一点；少量；咬（bite 的过去式） | Add a bit of salt to the soup. |
| felt | base | felt | 感觉（feel 的过去式）；毛毡 | She felt happy after the good news. |
| drunk | base | drunk | 喝醉的；喝（drink 的过去分词） | He has drunk enough water for today. |
| had | inflected | have | 有；吃（have 的过去式/过去分词） | She had a red apple after lunch. |
| was | inflected | be | 是（be 的过去式） | The film was interesting from the first scene. |

- `entry_structure.classify_word` 与 `grade_alignment.enrich_rows` 已接入覆盖表，未来重建词库时结构字段保持一致；
- 两份主词库 TSV 的 `entry_type / lemma / word_family_id / family_method / pos / pos_secondary` 与 `family_size` 已同步；
- 17 条覆盖的 §来源台账均标记 `source_module=content_overrides_v158`、`batch_version=1.58`、`ai_assisted=true`、`human_review=false`；
- 未新增 `pos_secondary`（仍保持 123 个多词性词口径，避免破坏既有义项覆盖不变量）；多义信息完整写入核心释义。

## 四、验证与边界

- 新增 `tests/test_v58.py` 14 项 v1.58 回归测试：乱序作答不回滚、重复导入幂等、冲突/早日期拒绝、状态校验与计数封顶、薄弱词上限、导出清理/LF、7 天均分、XLSX 字节确定性、同形词字段/内容、13 个现代词进入初高中与 CET 预设、旧尾部词退出 `senior_core`、来源台账覆盖；
- 新增 `scripts/quality_audit_v158.py` → `reports/v1.18/upgrade_audit_v158.json`：17/17 同形词通过、现代词覆盖 `modern_all_covered=true`、核心例句精确重复 0、全库（核心+义项+短语）精确重复 0、来源覆盖 13,907 条；
- 全量测试命令：`python -m unittest discover -s tests`（见发布报告记录的实际结果）；
- **诚实边界**：本版本是工程正确性、预设覆盖与原创内容修订，不是学习效果验证；项目仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成；不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权；G7 核心覆盖仍为 66.36%（3,641/5,487），未覆盖词不编造释义。
