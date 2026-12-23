# 原创内容创作与审核日志（Content Provenance Log）

用途：为“项目主导、AI 辅助起草、作者筛选、自动审计”的内容形成时间与责任证据链。每批新增/修改内容追加一行；真实 prompt 全文如不便入库，可记录其哈希与存放位置。

| 日期 | 版本 | 文件/批次 | 数量 | 创作方式 | 审核与修改 | 结果 |
|---|---|---|---|---|---|---|
| 2026-12-23 | v1.22.0 | `core_content_g4_v122a.py`–`e.py` | G4 1,324 条 | 作者确定 rubric，AI 按统一 TSV 格式起草；词条均来自项目自选 G4 缺口清单 | 作者筛选；`audit_core_content.py` 检查词头出现、冠词、敏感词、重复；修复 20 处 | 0 问题 |
| 2026-12-23 | v1.22.0 | `core_content_g5_v122a.py`–`d.py` | G5 高频 800 条 | 同上，按词频降序取 G5 缺口前 800 | 同上 | 0 问题 |
| 2026-12-23 | v1.22.0 | `entry_structure.py`、`metadata_v122.py` | 全库 15,753 行 | 原创规则代码；估计值带 method/confidence | 单元测试与摘要抽查；不覆盖 curated 字段 | 待测试 |
| 2026-12-23 | v1.22.0 | `docs/CEFR_CSE_CROSSWALK.md`、`docs/IP_AND_LICENSING_v1.22.md` | 文档 | 作者主导撰写，AI 辅助整理 | 明确非官方对标、非法律意见 | 已归档 |

## 创作 rubric（核心内容）

1. 中文释义简洁、常用义优先；不抄任何词典措辞。
2. 英文例句独立原创，4–14 词，自然搭配，学段适配，不出现教材角色或课文情节。
3. 例句必须包含词头原形（屈折词头除外），避免 `a`/`an` 搭配错误。
4. 例句尽量不含审计敏感词表中的额外敏感词；敏感词头本身用中性、教育性语境。
5. 不出现商标、品牌推广、真实人物评价、政治敏感或歧视性内容。
6. 每批新增后运行 `python scripts/audit_core_content.py`，必须 `ok=true`。

## 声明

以上内容是项目作者主导下的原创编写与 AI 辅助起草产物，已做自动审计与作者筛选；不宣称“全人工撰写”，也不把自动审计等同于真人语义审校。AI 辅助内容的著作权可保护性因法域而异，建议结合汇编/数据库权利与后续人工实质修改记录使用。

| 日期 | 版本 | 文件/数据集 | 数量 | 生产方式 | 人工/AI审校 | 审计结果 |
|---|---|---|---|---|---|---|
| 2026-12-23 | v1.23.0 | `core_content_g5_v123a.py`–`c.py` | G5 661 条 | 作者定 rubric，AI 按统一 TSV 起草；词条取自项目 G5 频率缺口 | 作者筛选；自动审计；修正 7 处词头/敏感词问题 | 0 问题 |
| 2026-12-23 | v1.23.0 | `core_content_g6_v123a.py`、`core_content_g7_v123a.py` | G6 200 条 + G7 150 条 | 按 G6/G7 学术试点 rubric 起草 | 同上；G6/G7 仅试点 | 0 问题 |
| 2026-12-23 | v1.23.0 | `scoring_v15.py`、`cgf15_shadow.py`、`own_corpus`、`ai_human_sim_v123.py` | 影子模型/语料/模拟数据 | 原创代码；模拟数据确定性随机生成 | 测试与报告复核；全部标注 synthetic | 未采用/全合成 |
| 2026-12-23 | v1.24.0 | `core_content_g5_v124a.py`–`c.py` | G5 555 条 | 作者定 rubric，AI 按统一 TSV 起草；词条取自项目 G5 频率缺口（跳过 1 个不雅词，用 `gondola` 替代） | 自动审计；修正 4 处词头/敏感词问题 | 0 问题 |
| 2026-12-23 | v1.24.0 | `core_content_g6_v124a.py`、`core_content_g7_v124a.py` | G6 100 条 + G7 150 条 | 按 G6/G7 学术词 rubric 起草；G7 跳过 3 个敏感社会/政治词，用后续缺口词补足 | 自动审计；G6/G7 仍为稀疏覆盖 | 0 问题 |
| 2026-12-23 | v1.24.0 | `ai_human_study_v124.py`、`own_corpus_gate.py`、`own_corpus` | 模拟研究/门槛/语料 | 原创代码；模拟数据确定性随机生成 | 测试与报告复核；全部标注 synthetic | 未采用外部替换/全合成 |
| 2026-12-23 | v1.25.0 | `core_content_g5_v125a.py`–`d.py` | G5 553 条 | 作者定 rubric，AI 按统一 TSV 起草；补齐 G5 全部缺口 | 自动审计；修正 6 处词头/敏感词问题 | 0 问题 |
| 2026-12-23 | v1.25.0 | `core_content_g6_v125a.py`–`b.py`、`core_content_g7_v125a.py`–`b.py` | G6 200 条 + G7 200 条 | 按 G6/G7 学术词 rubric 起草；跳过敏感社会/政治词 | 自动审计；G6/G7 各达 500 条，仍稀疏 | 0 问题 |
| 2026-12-23 | v1.25.0 | `corpus_manifest_audit.py`、`human_study_kit.py`、`human_study_real_analyze.py`、`ai_human_study_v125.py` | 工具/模板/模拟数据 | 原创代码；模板与模拟数据确定性生成 | 测试与报告复核；模拟全部标注 synthetic | 清单 0 篇/非真人 |
| 2026-12-23 | v1.26.0 | `core_content_g6_v126a.py`、`core_content_g7_v126a.py` | G6 20 条 + G7 20 条 | 作者定“科学/技术/社会议题”主题包 rubric，AI 起草；例句均为独立原创 | 自动审计 8,233 条 0 问题；G6/G7 各 520 条，仍稀疏 | 0 问题 |
| 2026-12-23 | v1.26.0 | `build_original_corpus_pack_v126.py`、`data/own_corpus/texts/orig_001–012.txt` | 12 篇原创英文短文（1,405 词） | 本项目独立原创；题材为市场、阅览室、潮池、维修咖啡馆、夜车、种子图书馆、河流清洁、气象站、社区花园、天文社、自行车工坊、口述史 | 清单审计 12/12 通过（SHA-256、词数、许可、来源类型） | 合规，非外部文本 |
| 2026-12-23 | v1.26.0 | `human_study_pilot_v126.py`、`human_study_pilot_v126.json` | AI 模拟试点数据 | 原创代码；模拟评分/重测数据确定性随机生成 | 真实分析函数校验通过；输出标记 `synthetic_pilot=true / is_real_data=false` | 非真人 |
| 2026-12-23 | v1.27.0 | `core_content_g6_v127a.py`、`core_content_g7_v127a.py` | G6 40 条 + G7 40 条 | 作者定学科主题包 rubric，AI 起草；例句独立原创 | 自动审计 8,313 条 0 问题；G6/G7 各 560 条 | 0 问题 |
| 2026-12-23 | v1.27.0 | `clean_frequency_experiment_v127.py`、`wordfreq_exit_plan` | 干净词频实验 | 自有语料 + 本地公有领域文本；文本未入库 | 外部 L2 AoA 0.3532 < 0.4678，判定不采用 | 未替换 wordfreq |
| 2026-12-23 | v1.27.0 | `human_study_pilot_v127.py`、`human_study_real_analyze.py` | 模拟演练与 CI 工具 | 原创代码；模拟数据确定性生成 | 输出 `synthetic_pilot=true / is_real_data=false` | 非真人 |
