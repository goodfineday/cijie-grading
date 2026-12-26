# 词阶 CiJie 项目健康总览（v1.66）

本文件由 `scripts/project_health_v166.py` 生成，用于快速查看当前数据、原创内容、学段对齐与验证状态。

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
- 义项/短语：**3,216** 条（1412 义项 / 1804 短语）
- 用法易错层：**2,335** 条 / 覆盖 **2103** 词（其中中文译文 **2,335** 条，synthetic=true / human_review=false）
- 学段学习包：11 个预设 / 31,100 行（核心覆盖 31,100；含义项 7,881 / 短语 5,726 / 用法 17,585）
- 逐条来源台账：**15,753** 行 / 核心覆盖 **100.00%**

## 3. 学段对齐

- 对齐审计：`ok=True`；选词策略：`v1.62`；11 档预设核心覆盖：100%
- 探针覆盖：小学 100.00% / 初中 99.35% / 高中 100.00% / 高中进阶 100.00%
- CJI 中位数：G1 32.7 / G2 35.35 / G3 37.4 / G4 45.7 / G5 51.8 / G6 59.8 / G7 76.0

## 4. 话题与验证

- 话题索引：**8,830 行 / 8,413 词 / 53.41%**
- AI 编辑复审：核心 0 问题；义项/短语 0 问题（synthetic，非真人）
- AI 模拟用法审校：全量 21304 条，通过 None，失败 None（synthetic=True / human_review=False）
- v1.66 例句译文全量审计：`passed=True`；核心 15,753/15,753、用法 2,335/2,335 含中文译文（synthetic=true / human_review=false）
- AI 模拟面板：`synthetic=True`，`human_review=False`
- 效度证据：G2−G3 均值差 0.7584，95% CI [-0.1425, 1.7312]；AI 模拟面板 ΔR²=0.0439（非真实增量效度）
- v1.66 独立留出探针：`{"primary_holdout": {"n": 60, "in_lexicon": 60, "missing_from_lexicon": [], "overlap_with_original_probes": 0, "by_preset": {"primary_basic": 0.45, "primary_core": 1.0, "junior_basic": 1.0, "junior_core": 1.0, "senior_compulsory": 1.0, "senior_basic": 1.0, "senior_selective": 1.0, "senior_core": 1.0, "senior_elective": 1.0, "cet4_core": 1.0, "cet6_core": 1.0}, "relevant_presets": ["primary_basic", "primary_core"], "relevant_coverage": {"primary_basic": {"covered": 27, "coverage": 0.45}, "primary_core": {"covered": 60, "coverage": 1.0}}}, "junior_holdout": {"n": 80, "in_lexicon": 80, "missing_from_lexicon": [], "overlap_with_original_probes": 0, "by_preset": {"primary_basic": 0.0, "primary_core": 0.0, "junior_basic": 0.5875, "junior_core": 0.65, "senior_compulsory": 0.7375, "senior_basic": 0.9, "senior_selective": 0.9125, "senior_core": 0.9375, "senior_elective": 0.9625, "cet4_core": 0.97`
- v1.66 话题精度样本：`{"version": "1.66.0", "lexicon_words": 15753, "tagged_words": 8413, "coverage_all_words": 0.5341, "content_words": 15511, "content_words_tagged": 8389, "coverage_content_words": 0.5408, "word_topic_rows": 8830, "multi_topic_words": 398, "tagged_by_grade": {"G1": {"tagged": 208, "total": 400, "coverage": 0.52}, "G2": {"tagged": 264, "total": 400, "coverage": 0.66}, "G3": {"tagged": 752, "total": 1579, "coverage": 0.4763}, "G4": {"tagged": 635, "total": 1608, "coverage": 0.3949}, "G5": {"tagged": `
- v1.66 语义质量样本：`{"version": "1.66.0", "rows": 120, "by_type": {"core": {"n": 38, "mean_overall": 4.974, "below_5_items": ["sg166-001", "sg166-109", "sg166-112", "sg166-114"]}, "passage": {"n": 12, "mean_overall": 5.0, "below_5_items": []}, "phrase": {"n": 16, "mean_overall": 5.0, "below_5_items": []}, "sense": {"n": 16, "mean_overall": 5.0, "below_5_items": []}, "usage": {"n": 38, "mean_overall": 5.0, "below_5_items": []}}, "mean_scores": {"accuracy_1_5": 5.0, "naturalness_1_5": 5.0, "age_fit_1_5": 4.967, "tran`
- v1.66 分级短文：63 篇；逐项 `passed=True`；词表可识别率 0.9957
- v1.66 资产哈希存证清单：`305` 个文件，`combined_sha256=ecf0a66c851d9c0d2cb3738bab9c0641689a1fdfb5147ca0383e44880f605688`

## 5. 诚实边界

- 主词库 IPA 100% 覆盖：CMUdict 14,609 + 拼写变体 37 + Misaki 1,055 + 本项目手工校订 52；v1.66 暂不将 IPA 完全自有版权作为阻塞项，clean-room 版仅作敏感性对照。
- G1–G7 原创核心内容 100%（15,753/15,753）；词频前 2,750 覆盖率均 100%。
- 义项/短语共 3,216 条（义项 1,412 / 短语 1,804），用法易错层 2,335 条覆盖 2,103 词；高频前 500/1,000/2,000/3,000 词用法覆盖 100.0%/100.0%/82.0%/66.1%，全库摊薄深度仍低，深度资源优先覆盖高频与学术搭配。
- 逐条来源台账覆盖核心内容 15,753/15,753；human_review=false，AI 辅助生成必须如实标注。
- 缺少外部 AoA 逐词原始表，真实逐词增量效度暂不可计算；报告中的增量诊断来自 AI 模拟教师面板（synthetic=true / human_review=false）。
- 四套学段探针同时作为选词锚点来源与回归检查，不是官方课标词表，也不是独立效度金标准；v1.66 另建三套独立留出探针（primary 60 / junior 80 / academic 103，与原探针 0 重叠、used_for_selection=false），结果为 junior_core 65.0%（52/80）、senior_core 98.06%（101/103）、cet4_core/cet6_core 100%、primary_core 100%，属于偏保守的真实短板信号，不能粉饰成 100%。
- 11 档预设仍是本项目原创可配置累计档，不是官方课标词表；v1.66 为保护 CJI 单调性与原有锚点测试，未为追求留出数字而调整初中预设。
- AI 模拟审校全部标记 synthetic=true / human_review=false，不能冒充真人研究；v1.66 审校台账覆盖 15,753 核心 + 2,335 用法 + 3,216 义项/短语 + 63 篇短文，但仍是规则审校与 AI 模拟。
- v1.66 中文译文与英文例句均为本项目 AI 原创合成内容（无外部机翻接口接入），仍需真人教师终审与专业法律意见评估；语义金标准扩至 120 条并由两位 AI 模拟评分员独立双评（共识均分 4.992，4 条非满分均如实保留为适龄性/搭配改进线索），仍不是真人双盲信度。
- G2/G3 绝对难度带均值存在轻微倒挂（bootstrap 95% CI 跨 0），中位数递增；本报告不隐藏该限制。
- 真实学生数据、真人教师双评、律师意见、软件著作权/商标/DOI 尚未完成；AI 模拟审校与合成效度不能冒充这些外部证据。v1.66 已形成软著、商标、隐私与监护人同意、律师尽调材料草稿，但均未提交或生效。
- AI 辅助生成内容的可版权性需结合实际人工编辑与专业法律意见评估；本项目不宣称绝对零法律风险或“已完全确权”。
- v1.66 话题索引覆盖 53.41%（8,413/15,753 词，8,830 行）；新增精度覆盖规则并修复 badminton/cellist/costal/bonnet 等明确误标，但话题金标准 98 条（72 主话题 / 12 负例 / 14 纠错）均为 AI 模拟教师标注，三项 100% 只代表样本内审计，不是全库精确率估计或真人双人标注。
- v1.66 分级短文扩至 63 篇（G1–G7 每学段 9 篇），全部含原创中文译文与 2 道以上理解题；专有名词单列后词表可识别率 0.9957；每篇 above_grade_words 附中文释义作为预教清单；内部 n-gram 重复占比 0.0015，不等同于外部查重。
