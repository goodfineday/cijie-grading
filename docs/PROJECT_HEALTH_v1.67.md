# 词阶 CiJie 项目健康总览（v1.67）

本文件由 `scripts/project_health_v167.py` 生成，用于快速查看当前数据、原创内容、学段对齐与验证状态。

## 1. 词库

- 总词数：**15,753**
- 学段分布：G1 400 / G2 400 / G3 1579 / G4 1608 / G5 2491 / G6 3788 / G7 5487
- 标准 IPA 覆盖：**100.00%**（CMUdict 14,609 / 拼写变体 37 / Misaki 1,055 / 本项目手工校订 52）

## 2. 原创核心内容

- 核心释义/例句：**15,753** 条（中文译文 **15,753** 条，覆盖 **100.00%**）
- 分学段：G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487
- 覆盖率：G1–G7 **100%**（7/7 学段，G7 100.00%）
- 词频前 1,000 覆盖率：G1 100.00% / G2 100.00% / G3 100.00% / G4 100.00% / G5 100.00% / G6 100.00% / G7 100.00%
- 词频前 1,250 覆盖率：G1 100.00% / G2 100.00% / G3 100.00% / G4 100.00% / G5 100.00% / G6 100.00% / G7 100.00%
- 词频前 1,500 覆盖率：G1 100.00% / G2 100.00% / G3 100.00% / G4 100.00% / G5 100.00% / G6 100.00% / G7 100.00%
- 词频前 1,750 覆盖率：G1 100.00% / G2 100.00% / G3 100.00% / G4 100.00% / G5 100.00% / G6 100.00% / G7 100.00%
- 词频前 2,750 覆盖率：G1 100.00% / G2 100.00% / G3 100.00% / G4 100.00% / G5 100.00% / G6 100.00% / G7 100.00%
- 义项/短语：**3,295** 条（1452 义项 / 1843 短语）
- 用法易错层：**2,535** 条 / 覆盖 **2303** 词（其中中文译文 **2,535** 条，synthetic=true / human_review=false）
- 学段学习包：11 个预设 / 31,100 行（核心覆盖 31,100；含义项 7,993 / 短语 5,828 / 用法 19,071）
- 逐条来源台账：**15,753** 行 / 核心覆盖 **100.00%**

## 3. 学段对齐

- 对齐审计：`ok=True`；选词策略：`v1.62`；11 档预设核心覆盖：100%
- 探针覆盖：小学 100.00% / 初中 99.35% / 高中 100.00% / 高中进阶 100.00%
- CJI 中位数：G1 32.7 / G2 35.35 / G3 37.4 / G4 45.7 / G5 51.8 / G6 59.8 / G7 76.0

## 4. 话题与验证

- 话题索引：**9,166 行 / 8,744 词 / 55.51%**
- AI 编辑复审：核心 0 问题；义项/短语 0 问题（synthetic，非真人）
- AI 模拟用法审校：全量 21583 条，通过 None，失败 None（synthetic=True / human_review=False）
- v1.67 例句译文全量审计：`passed=True`；核心 15,753/15,753、用法 2,535/2,535 含中文译文（synthetic=true / human_review=false）
- AI 模拟面板：`synthetic=True`，`human_review=False`
- 效度证据：G2−G3 均值差 0.7584，95% CI [-0.1425, 1.7312]；AI 模拟面板 ΔR²=0.0439（非真实增量效度）
- v1.67 独立留出探针：`{"primary_holdout": {"n": 60, "in_lexicon": 60, "missing_from_lexicon": [], "overlap_with_original_probes": 0, "by_preset": {"primary_basic": 0.45, "primary_core": 1.0, "junior_basic": 1.0, "junior_core": 1.0, "senior_compulsory": 1.0, "senior_basic": 1.0, "senior_selective": 1.0, "senior_core": 1.0, "senior_elective": 1.0, "cet4_core": 1.0, "cet6_core": 1.0}, "relevant_presets": ["primary_basic", "primary_core"], "relevant_coverage": {"primary_basic": {"covered": 27, "coverage": 0.45}, "primary_core": {"covered": 60, "coverage": 1.0}}}, "junior_holdout": {"n": 80, "in_lexicon": 80, "missing_from_lexicon": [], "overlap_with_original_probes": 0, "by_preset": {"primary_basic": 0.0, "primary_core": 0.0, "junior_basic": 0.5875, "junior_core": 0.65, "senior_compulsory": 0.7375, "senior_basic": 0.9, "senior_selective": 0.9125, "senior_core": 0.9375, "senior_elective": 0.9625, "cet4_core": 0.97`
- v1.67 话题精度样本：`{"version": "1.67.0", "lexicon_words": 15753, "tagged_words": 8744, "coverage_all_words": 0.5551, "content_words": 15511, "content_words_tagged": 8720, "coverage_content_words": 0.5622, "word_topic_rows": 9166, "multi_topic_words": 403, "tagged_by_grade": {"G1": {"tagged": 209, "total": 400, "coverage": 0.5225}, "G2": {"tagged": 265, "total": 400, "coverage": 0.6625}, "G3": {"tagged": 778, "total": 1579, "coverage": 0.4927}, "G4": {"tagged": 686, "total": 1608, "coverage": 0.4266}, "G5": {"tagge`
- v1.67 语义质量样本：`{"version": "1.67.0", "rows": 80, "sampling": "v1.67 新增增量样本：usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6", "by_type": {"core": {"n": 6, "mean_overall": 5.0, "below_5_items": []}, "passage": {"n": 14, "mean_overall": 4.964, "below_5_items": ["sg167-073", "sg167-074"]}, "phrase": {"n": 15, "mean_overall": 5.0, "below_5_items": []}, "sense": {"n": 15, "mean_overall": 5.0, "below_5_items": []}, "usage": {"n": 30, "mean_overall": 5.0, "below_5_items": []}}, "mean_scores": {"accuracy_1_5":`
- v1.67 分级短文：77 篇；逐项 `passed=True`；词表可识别率 0.9959
- v1.67 资产哈希存证清单：`881` 个文件，`combined_sha256=c24c2abeb0bf427c6d9de35d5dbe961ccd6699424b639f9489b25da4354302d5`
- v1.67 效度管线自检（AI 模拟学生）：`synthetic_demo`，synthetic=True / human_data=False / real_evidence=False；样本 300 人 × 100 词 = 30000 条；2PL 收敛=True，Cronbach α=0.9384，MH-DIF 注入命中 3 / 3、误报 1（仅模拟自检，非真人证据）
- v1.67 登记统计：源码 218 文件 / 45096 行（约 902 页）；脚本 218 个；测试 66 个；所有登记/申请均未提交

## 5. 诚实边界

- 主词库 IPA 100% 覆盖：CMUdict 14,609 + 拼写变体 37 + Misaki 1,055 + 本项目手工校订 52；v1.67 暂不将 IPA 完全自有版权作为阻塞项，clean-room 版仅作敏感性对照。
- G1–G7 原创核心内容 100%（15,753/15,753）；词频前 2,750 覆盖率均 100%。
- 义项/短语共 3,295 条（义项 1,452 / 短语 1,843），用法易错层 2,535 条覆盖 2,303 词；高频前 500/1,000/2,000/3,000 词用法覆盖 100.0%/100.0%/92.0%/72.8%，全库摊薄深度仍低，深度资源优先覆盖高频与学术搭配。
- 逐条来源台账覆盖核心内容 15,753/15,753；human_review=false，AI 辅助生成必须如实标注。
- 缺少外部 AoA 逐词原始表，真实逐词增量效度暂不可计算；报告中的增量诊断来自 AI 模拟教师面板（synthetic=true / human_review=false）。
- 四套学段探针同时作为选词锚点来源与回归检查，不是官方课标词表，也不是独立效度金标准；v1.67 沿用三套独立留出探针（primary 60 / junior 80 / academic 103，与原探针 0 重叠、used_for_selection=false），结果为 junior_core 65.0%（52/80）、senior_core 98.06%（101/103）、cet4_core/cet6_core 100%、primary_core 100%，属于偏保守的真实短板信号，不能粉饰成 100%。
- 11 档预设仍是本项目原创可配置累计档，不是官方课标词表；v1.67 为保护 CJI 单调性与原有锚点测试，未为追求留出数字而调整初中预设。
- AI 模拟审校全部标记 synthetic=true / human_review=false，不能冒充真人研究；v1.67 审校台账覆盖 15,753 核心 + 2,535 用法 + 3,295 义项/短语 + 77 篇短文，但仍是规则审校与 AI 模拟。
- v1.67 中文译文与英文例句均为本项目 AI 原创合成内容（无外部机翻接口接入），仍需真人教师终审与专业法律意见评估；语义金标准新增 80 条增量样本并由两位 AI 模拟评分员独立双评（保守共识均分 4.994，2 条非满分为 G7 篇幅偏长线索），仍不是真人双盲信度。
- G2/G3 绝对难度带均值存在轻微倒挂（bootstrap 95% CI 跨 0），中位数递增；本报告不隐藏该限制。
- 真实学生数据、真人教师双评、律师意见、软件著作权/商标/DOI 尚未完成；AI 模拟审校与合成效度不能冒充这些外部证据。v1.67 已形成登记与存证材料准备包（软著/作品登记/商标/时间戳/未成年人合规清单）与律师尽调简报、源程序统计，但均未提交或生效。
- v1.67 真实效度管线自检使用 AI 模拟学生 300 人 × 100 词 = 30,000 条作答（synthetic_demo，human_data=false，real_evidence=false）：Rasch 收敛、ρ(Rasch,CJI)=0.9752 仅为模拟生成机制下排序；2PL MML-EM 收敛（23 次迭代，恢复模拟真值难度 ρ=0.9771、区分度 ρ=0.7828）；Cronbach α=0.9384；MH-DIF 注入 3 个题项检出 3/3、非注入误报 1 个（灵敏度自检，不是真人 DIF 证据）。
- AI 辅助生成内容的可版权性需结合实际人工编辑与专业法律意见评估；本项目不宣称绝对零法律风险或“已完全确权”。
- v1.67 话题索引覆盖 55.51%（8,744/15,753 词，9,166 行）；新增高精度多字专业名词线索并保留回归样本，但话题金标准 119 条（72 主话题 / 21 负例 / 26 纠错）均为 AI 模拟教师标注，三项 100% 只代表回归样本内审计，不是全库精确率估计或真人双人标注。
- v1.67 分级短文扩至 77 篇（G1–G7 每学段 11 篇），全部含原创中文译文与 2 道以上理解题；专有名词单列后词表可识别率 0.9959；每篇 above_grade_words 附中文释义作为预教清单；内部 n-gram 重复占比 0.0017，不等同于外部查重。
