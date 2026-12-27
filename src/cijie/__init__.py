"""词阶 CiJie · 六维六阶词汇难度分级算法。

整体框架 CiJie-2.2 = 核心测量层 CGF-1.4 + 学段对齐层 GAI-1.2 +
学习资料生成层 CGM-1.1 + AI 模拟预验证层。
v1.18 为儿童适龄层、绝对难度层、全库词性/敏感词复核与学段预设版本；
v1.19 补齐 G7 长难词单一主词性、扩展高/中敏感词、追加 G1/G2/G3 原创释义与例句；
v1.20 修复 -y/-ent/-ant/-ing 词性误标，原创释义/例句扩至 1,595 条，义项 52 条、短语 80 条；
v1.21 追加 122 个词性修正，G3–G5 原创释义/例句扩至 3,300 条，义项 112 条、短语 180 条，新增屈折词族层；
v1.22 新增词条/词族结构层与可审计元数据补强，G4 原创内容补至 100%，G5 补高频 800 条，核心原创内容达 5,424 条；
v1.23 G5 覆盖提升至 60.0%，新增 G6 200 条/G7 150 条试点，核心内容达 6,435 条；新增 CGF-1.5 影子评估、自有语料词频管线与 AI 模拟真人验证；
v1.24 G5 覆盖提升至 80.06%，G6/G7 各扩至 300 条，核心原创内容达 7,240 条；新增 AI 模拟真人研究 v2（分维度盲评与单班重测）与自有语料门槛检查；
v1.25 G5 补至 100%，G6/G7 各扩至 500 条，核心原创内容达 8,193 条；新增语料扩展包清单审计、真人研究工具箱与多种子模拟复核。
v1.26 原创语料扩展包落地 12 篇原创短文（1,405 词，manifest 12/12 合规），真人研究工具箱完成 AI 模拟端到端演练，G6/G7 学科主题迷你包各 +20 条，核心原创内容达 8,233 条；v1.27 G6/G7 各再 +40 条，核心内容达 8,313 条；分析器支持 3+ 评分者与 Bootstrap CI，新增干净词频替换敏感性实验（未采用）；v1.28 新增 MIT FrequencyWords 干净词频 profile（覆盖 99.87%、外部 L2 AoA 0.5214），v1.30 起默认词频切换为自建公版+原创语料词频画像 CiJie-Original-Frequency-1.0，库内评测/构建不再依赖 wordfreq；v1.31 补 NOTICE 与发行包声明、逐词 zipf_source 透明列、学段迁移对照表、公版语料复现脚本，原创核心内容扩至 8,435 条、义项 132 条、短语 200 条；v1.32 将自有词频升级为 CiJie-Original-Frequency-1.1（新增 23 篇原创现代语料、保守形态回退与证据/置信分层字段 frequency_evidence、zipf_confidence），新增 GAI 边界余量 gai_margin，核心原创内容扩至 8,855 条、义项 236 条、短语 309 条，并新增风险分层审校队列与稳定数据契约导出。v1.33 新增无第三方音标依赖的 clean-room 词库、彻底移除 wordfreq 兼容路径、词频 1.2 收缩先验、GAI 软概率与 1/3/7/14/30 天原创学习计划；v1.34 将词频升级为 CiJie-Original-Frequency-1.3（现代独有词经验贝叶斯收缩，44 篇原创语料，全库 15,753 词零缺失覆盖），并全链路重建双词库、迁移审计与数据契约；v1.35 新增 21 篇原创现代说明文（共 65 篇、10,700 词），覆盖全部 484 个形态回退词，词频升级 CiJie-Original-Frequency-1.4（supplemental 1,010、morph 0、missing 0），原创核心释义/例句扩至 9,236 条、义项 280 条、短语 369 条。v1.36 修复星期/月份大小写匹配并新增 107 个原创小学中段扩展词，儿童池扩至 800、G1/G2 均衡为 400/400；新增 5 条 G2 核心内容（共 9,241 条），并输出学段/课标阶段适配报告（primary 800 / junior 1,800 / senior 3,500 / CET4 4,500 / CET6 6,000 累计预设）。v1.37 新增补充词学段证据地板（1,010 个 short-text 补充词最低 G6）、8 档原创可配置学段量级预设（500/800/1,600/1,800/3,000/3,500/4,500/6,000），修正 14 个词性误判，并补齐 51 条原创核心内容至 9,292 条（G1–G4 覆盖 100%）。v1.38 补齐 219 条 G5 原创核心内容至 9,511 条（G1–G5 与 8 档预设核心覆盖均 100%），8 档预设统一排除 high/medium 内容标记，同一学段内改为按由易到难排序，并再修正 15 个词性误判。v1.39 将 122 个高频功能词（冠词/代词/介词/连词/助动词/情态动词/疑问词/基础副词）纳入 G1 儿童优先池，G1/G2 改为「高频功能词 + 显式儿童核心/扩展清单」并停用自动主题猜测；新增 3 个课标量级参考预设（高中必修 2,100、选择性必修 3,100、选修提高 4,200），共 11 档累计预设；再修正 37 个明显词性误判（含小学高频词与学段边界词）。v1.40 在 G1/G2 增加 9 个基础语义词（zero/序数词/colour/color/number）；初中及以上 8 档预设改为「锁定全部 G1+G2，再从 G3–G5 按 zipf−0.012×GAI 课程优先分补足」；再修正 53 个高频动词/形容词词性；新增 17 个原创课程话题多标签索引（data/cijie_word_topics.tsv）与四套原创 K12 覆盖探针（primary/junior/senior/senior_advanced，仅为方向性自检、非官方词表）。v1.41 实现主词库 15,753 词逐词标准 IPA 100% 覆盖（开放许可 CMUdict/Misaki + 204 词人工校订），新增 clean-room 对照库与 IPA 审计；v1.42 以系统化词性修正（1,155 词）、基础数词/序数词补全至 25 词、G3–G5 课程优先 α=0、话题索引一词族回溯、原创核心内容扩至 9,871 条（G1–G5 100%、G6 51.44%、G7 26.28%），使 G1–G5 核心覆盖与全学段预设核心覆盖达到 100%，小学探针覆盖率 100%；新增项目健康看板（project_health_v142.py）。v1.43 面向中国学段学生继续补齐 G6/G7 词频前 1,000 高频核心缺口 263 条（核心释义/例句 10,134 条，G6/G7 词频前 1,000 覆盖率均 100%），新增 166 条原创多义义项与 185 条学术/抽象搭配短语（义项/短语合计 1,000 条），新增第 18 个原创话题“学术探究”及保守形态规则（话题索引 6,595 行 / 6,333 词 / 40.20%），并新增 v1.43 项目健康看板；全部新增中文释义与英文例句均为独立撰写，未引入 wordfreq 或任何新的第三方词频/词表。v1.44 将 G6/G7 词频前 1,250 核心缺口再补齐 449 条（核心释义/例句 10,597 条），并补齐四套原创学段探针最后 14 个缺口词；新增 200 条高频短语/搭配/习语（义项/短语合计 1,200 条，义项 446 / 短语 754）；新增 v1.44 健康看板与诊断报告；全部新增内容独立撰写，不引入任何新的第三方词频、词典或词表。v1.45 将 G6/G7 词频第 1251–1500 名核心缺口再补齐 405 条（G6 203 + G7 202），核心释义/例句 11,002 条；G1–G7 词频前 1,500 覆盖率均达 100%；新增 200 条高频短语/搭配/习语（义项/短语 1,400 条，义项 446 / 短语 954）；全部新增内容独立撰写，未引入 wordfreq 或任何新的第三方词频、词典、词表。v1.50 新增 400 条 G7 学术与专业拓展原创核心释义/例句（核心内容 13,407 条，G7 覆盖 59.76%），并将初高中及以上 9 档学段预设的候选池由 G3–G5 扩展为 G3–G7、按词频优先选词（CET6/高中进阶探针覆盖由 54.98% 提升至 72.29%，高中探针 81.13%），使高频常用词不再因绝对难度学段标签被挡在学段累计词表之外；全部新增内容独立撰写，未引入 wordfreq 或任何新的第三方词频、词典或词表。v1.50 面向中国学段学生新增 500 条 G6/G7 高频缺口原创核心释义/例句（G6 250 + G7 250），核心内容达 13,407 条，G6 覆盖 89.74%（3,395/3,783）、G7 64.32%（3,529/5,487），G1–G5 保持 100%，G6/G7 词频前 2,750 覆盖率均达 100%；全部新增内容独立撰写，未使用 wordfreq，v1.51 补齐 G6 剩余全部 388 个缺口词，并新增 112 条 G7 高频缺口，共 500 条原创核心释义/例句（核心内容达 15,753 条）；G1–G6 原创核心覆盖全部 100%，G7 覆盖 66.36%（3,641/5,487）；G6/G7 词频前 2,750 覆盖率保持 100%；全部新增内容独立撰写，未使用 wordfreq，未引入任何新的第三方词频、词典或词表。v1.52 从覆盖率工程转向学习效用与证据透明：新增 100 条高频多义词义项（义项 1,171 条）与 215 条日常/学术搭配短语（短语 1,509 条，合计 2,680 条），新增 216 条用法易错层（搭配 + 中文 L1 负迁移提示 + 语域标记，synthetic=true / human_review=false），新增核心内容逐条来源台账（15,753/15,753）与内容许可分界；发布科学效度证据报告（学段 CJI 分布、G2/G3 均值倒挂 bootstrap 解释、高频分层深度覆盖、低频尾部、AI 模拟增量诊断边界），并扩展数据契约输出 usage_notes.jsonl 与 content_provenance.jsonl。v1.53 聚焦学习效用深度与学段均衡：新增 302 条原创用法易错提示（用法层达 518 条、覆盖 340 词，G4–G7 分布由 52 条提高到 141 条）、80 条高频多义义项（义项 1,251 条）与 106 条缺失固定搭配/学术短语（短语 1,615 条，义项/短语合计 2,866 条）；高频前 500 词用法层覆盖由 8.2% 提升至 51.2%，前 1,000 词由 6.1% 提升至 27.6%；全部新增内容为原创撰写并经规则校验，仍以 synthetic=true / human_review=false 如实标注。v1.54 继续扩充学习深度并新增中国学段学习包：用法易错层增至 758 条（覆盖 526 词，高频前 500/1,000/2,000 词覆盖 72.4%/44.5%/24.2%），义项增至 1,331 条、短语增至 1,715 条（义项/短语合计 3,046 条）；新增 11 个原创累计预设的学段学习包（31,100 行，核心覆盖 100%，含音标、释义、例句、义项、短语、用法与话题），并同步输出 manifest 与 zip；全部新增内容为原创撰写并经规则校验，仍以 synthetic=true / human_review=false 如实标注。v1.57 新增多端导出层（Anki/Quizlet/XLSX/打印 HTML/JSON/CSV/小程序离线包/确定性 ZIP，支持 11 档预设或自定义词表）与本地匿名复习闭环（1/3/7/14/30/60 天原创阶段表、错词诊断、每日计划与 Markdown 报告）；未修改词库与内容数据。v1.58 修复复习乱序回滚/重复导入/日期校验/薄弱词上限与导出确定性（LF、XLSX/ZIP 字节稳定、7 天均分、旧产物清理），重构初高中 9 档预设为“学段配额 + 现代主题种子/加权优先 + 核心内容覆盖过滤”，使 technology/data/software/climate/pollution/volunteer/stress/sustainable/innovation/globalization/assessment/algorithm/digital 等现代词进入初中核心及高中各档，并修正 found/may/march/august/polish/china/saw/lay/rose/shot/spoke/thought/bit/felt/drunk/had/was 等 17 个同形词元数据与原创核心释义/例句；词条总量 15,753 与核心内容 15,753 条保持不变。v1.59 重建全库标准美式 IPA（重读 AH→ʌ、重读 ER→ɜr、多音节单一主重音、多读音取 citation 首变体；15,753 词零缺失，14,609 词来自 CMUdict，1,055 词来自 Misaki 英语词表，52 词人工校订，37 词拼写变体），修复复习答错次日重来与状态日期顺序校验，允许同日多次作答 attempt_id 幂等；重构 11 档预设的内容标记与种子配额（小学/初中保留 high/medium 过滤，高中与 CET 不再整类排除；种子按学段设置 CJI 上限与每带 60% 席位上限，现代主题词按 junior_basic→junior_core→senior→CET 梯度进入）；修复同形词/屈折词元数据与 SDK lemma/entry_type/word_family_id/pos_secondary 输出，lookup('was')→be、lookup('went')→go，短语按全部实词中心词挂载；小程序 7 天计划改为每日上限 20 词并披露剩余词数，CSV 统一 UTF-8 BOM+LF 且导出先 staging 后整体替换；1,846 个缺核心内容的 G7 词显式标记 content_status=missing，不编造释义；例句中文译文未接外部机翻，保持 pending_original_translation 状态。v1.60 补齐最后 1,846 个 G7 词的原创中文释义与英文例句，核心内容由 13,907 条增至 15,753 条，G1–G7 七个学段核心覆盖全部达到 100%；全部新增条目为独立原创撰写并经结构规则校验，仍标注 synthetic=true / human_review=false，未引入任何新的第三方词典、释义或例句来源；同时补充 AI 模拟审校报告与全量内容质量审计。v1.61 将用法易错层由 758 条扩充至 1,311 条（新增 553 个高频缺口词，覆盖词数由 526 增至 1,079），高频前 500/1,000/2,000/3,000 词用法覆盖率提升至 100%/99.8%/51.8%/35.0%；全部新增条目为原创 AI 辅助撰写并经规则校验，仍标注 synthetic=true / human_review=false。v1.62 围绕“伟大项目”补齐三块系统性短板：一是 11 档学段预设改为“原创学段锚点优先 + 纯词频+轻微词形奖励兜底”，移除 22 话题统一 +0.65 与种子 +10 的全局倾斜，锁定 G1+G2 并按学段 CJI 上限纳入原创锚点，初中/高中/CET6 原创探针覆盖率提升至 99.35%/100%/100%，11 档 CJI 均值与中位数严格递增；二是用法层全量 1,311 条规范化（学段不低于词头、词性统一受控简写、词边界/例句/大小写校验，修复 hard→hardly、Mother's Day、serious 例句等错误）；三是 CITATION/NOTICE/LEXICON/GRADE_ALIGNMENT/PROJECT_HEALTH/SDK/DATA_CARD/MODEL_CARD 等对外文档与元数据全面同步，并新增 v1.62 质量审计、课程对齐、健康看板与文档一致性检查；真实学生效度、真人双评、版权登记等仍明确列为未完成外部证据。
 v1.70 面向教师落地与证据闭环：新增 160 条 G4/G5 学段原创用法（用法层达 2,805 条 / 2,561 词，G4 393 / G5 447，高频前 2,000/3,000/5,000 词覆盖 95.00%/80.50%/50.76%），新增教师产品包导出（预教词表、用法重点、复核清单、原创短文课卡、家长报告模板与确定性 ZIP），新增 11 档学段深度画像与 `junior_core` 缺口优先队列，新增覆盖核心/用法/义项短语/短文四层的 21,944 条逐条来源台账，并将复核队列译文比阈值由 0.85–3.2 调整为 0.60–3.8 以消除 5 条健康译文误报；全部新增内容仍为原创/AI 辅助并经规则校验，synthetic=true / human_review=false；没有真实学生数据，11 档预设不是官方课标，软著/商标/律师意见/DOI 均未办理，不宣称绝对零法律风险。

v1.73 围绕“内容深度 + 可执行产品原型 + 文档真实性”继续收口：新增 85 个 junior_core 高频实词的 99 条原创义项与 170 条原创短语（义项/短语层达 4,153 条：1,761 义项 + 2,392 短语，全部含唯一中文译文，新增例句与译文均精确唯一、跨层不重复）；junior_core 义项覆盖由 46.50% 提升至 51.22%、短语覆盖由 51.83% 提升至 58.28%、三层完整词由 593 增至 698（38.78%），缺口词由 1,207 降至 1,102（缺义项 878、缺短语 751、缺用法 0），primary_basic/primary_core/junior_basic 学段深度同步提升；新增可交互 CAT 原型（`cijie cat start/answer/status` 与本地 API `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>`），题项参数明确标为 CJI 映射的模拟参数（synthetic_parameters=true / real_evidence=false），不作高利害决策；全内容层来源/审校台账扩至 23,082 条（15,753 核心 + 3,085 用法 + 4,153 义项短语 + 91 短文），全量仍标 synthetic=true / human_review=false；修复 v1.72 模块与聚合注释中“120 个高频实词”应为 121 的文案漂移，并同步修正 pyproject/CITATION/NOTICE 等元数据中的旧版本摘要。真实学生数据、真人教师双评、伦理审批、软著/商标/律师意见/DOI 仍未完成，不宣称绝对零法律风险。
v1.74 面向高中学段深度与学生证据链继续扩层：围绕 senior_core 缺口队列新增 40 个 G6 高中核心学术与多义实词的 51 条原创义项与 80 条原创搭配短语（义项/短语层达 4,284 条：1,812 义项 + 2,472 短语，全部含唯一中文译文且例句/译文跨层不重复）；junior_core 义项覆盖 52.00%、短语覆盖 59.44%、缺口词降至 1,084（三层完整 716 词，39.78%），senior_basic/senior_core 义项覆盖提升至 37.87%/33.31%、短语覆盖提升至 42.13%/37.17%；全内容层来源/审校台账扩至 23,213 条（15,753 核心 + 3,085 用法 + 4,284 义项短语 + 91 短文）；新增跨预设多学段缺口队列（覆盖初高中与 CET 共 7 档重点预设）、教师包校验通过（7 文件含 A4 可打印讲义与 manifest）、CAT 原型与 AI 模拟审校/模拟效度报告同步重建；全部新增内容为原创/AI 辅助并经规则校验，仍标 synthetic=true / human_review=false；真实学生数据、真人教师双评、伦理审批、软著/商标/律师意见/DOI 仍未完成，不宣称绝对零法律风险。
v1.75 面向高中学段深度与双学段教师闭环继续扩层：从 senior_core 跨预设缺口队列精选 40 个 G6/G7 核心学术与多义实词（28 个 G6 + 12 个 G7），新增 61 条原创义项与 74 条原创搭配短语（义项/短语层达 4,419 条：1,873 义项 + 2,546 短语，全部含唯一中文译文且例句/译文跨层不重复）；新增 30 条 G6/G7 原创用法易错提示（用法层达 3,115 条 / 2,852 词）；junior_core 义项覆盖 52.44%、短语覆盖 60.28%、缺口词降至 1,070（三层完整 730 词，40.56%），senior_basic/senior_core 义项覆盖提升至 38.90%/34.40%、短语覆盖提升至 43.53%/38.60%、用法覆盖提升至 85.83%/78.23%；全内容层来源/审校台账扩至 23,378 条（15,753 核心 + 3,115 用法 + 4,419 义项短语 + 91 短文）；教师产品包升级为初中 junior_core 与高中 senior_core 双学段 40 词演示评审（各 7 文件 + manifest + ZIP，含 A4 自包含可打印讲义），并新增 AI 模拟教师/学生端到端走查；全部新增内容为原创/AI 辅助并经规则校验，仍标 synthetic=true / human_review=false；真实学生数据、真人教师双评、伦理审批、软著/商标/律师意见/DOI 仍未完成，不宣称绝对零法律风险。
v1.76 从“数量覆盖”转向“学段真实性 + 外证优先 + 证据分级”：面向真实初/高中学段（G4/G5）40 个高频教学实词新增 49 条原创义项与 68 条原创短语（义项/短语层达 4,535 条：1,921 义项 + 2,614 短语），新增 30 条 G4/G5 原创用法（用法层达 3,145 条 / 2,852 词）；新增教学有效目标口径（功能词/屈折词形不强制义项短语）、G1–G7 原始学段带深度画像、G4/G5 学段缺口队列、证据分级 evidence_level 与生成溯源清单、学习者画像与测评蓝图；全量模拟审校扩展至 800 条（20% 双评），仍全部标记 synthetic=true / human_review=false，无真实学生数据，不宣称绝对零法律风险。
v1.77 面向“科学分级 + 真实学段 + 可审计外证”收口：新增三层教学目标（depth/usage/recognition）与期望深度/充分度、6 词可审计词性覆盖层、11 档与 G1–G7 深度画像、优先缺口队列（depth 33,938 / usage 1,180）、多维内容 lint（blockers=0）、91 篇短文可解码性审计、23,524 行逐条复核状态与真人教师证据工具包（240 主评 + 24 锚题 + 40 对难度比较，0 条真人数据）；内容总量保持 15,753 / 3,145 / 4,535 / 91；全部 AI 辅助内容仍 synthetic=true / human_review=false，无真实学生数据，不宣称绝对零法律风险。
v1.78 从“内容基础设施”迈出学习闭环第一步：新增小升初英语衔接 300 词学习包（名词 140 / 动词 90 / 形容词 70；全部具备核心释义、原创例句与中文译文、用法提示与双题型检索；242 词同时具备义项与短语，58 词具备其中一层）、12 题 3 分钟启发式定级、28 天透明间隔计划、单文件离线学习应用（dist/cijie-learning-loop-v1.78.html，无外链/无第三方脚本/无内嵌音频）、6 篇 G3/G4 可解码性 ≥95% 分级阅读、本地匿名周报与 JSON 导出、300 行原创录音脚本（0 个随包音频）、真人空白试点工具包（A/B 各 20 题、前后测无词重叠）与诚实标注的 12 人合成流程走查；学习闭环仍为 AI 辅助原创、待真人复核与真实试点，未宣称学习效果；v1.78 不修改词库总量（15,753 / 3,145 / 4,535 / 91）与分层数据。
v1.79 面向“质量收口 + 学习机制 2.0 + 6 周衔接营”：新增 58 条学习端双层深度补充条目（28 条义项 + 30 条短语，独立补充 TSV，不修改冻结主内容库），使小升初 300 词样板义项与短语双层完整达到 300/300；为每词新增拼写与中译英输出练习；新增透明掌握度状态（未接触/见过/能辨认/能拼写/已掌握）与错词加练选择；新增 6 周 42 天衔接营计划（36 个学习日覆盖全部 300 词，每第 7 天复盘且无新词，1/3/7/14 天间隔复习，本周前 8 词并入复盘）；新增 6 周衔接营打印包、内容质量 lint、v1.79 离线学习应用与审计冒烟；全部新增内容仍为 AI 辅助原创、synthetic=true / human_review=false，无真实学生数据，不宣称学习效果；仍无项目原创音频、律师意见、软著/商标/DOI。

v1.80 新增输出反馈闭环（拼写 8 类错因诊断、中译英 6 判定预检、错词本打印与 Markdown 导出、状态格式 1.2 兼容 1.1/1.0），清零 8 组同词跨层例句复用，内容 lint 2.0 仅剩 24 条跨词相同中文译文警告，并补齐试点流程、伦理同意、教师 60 词抽检表、可用性问卷与 AI 规则预审（synthetic=true / human_review=false）。
v1.81 把 300 词 6 周衔接营推进为旗舰课程：新增多学生独立档案与全档案备份（状态格式 1.3，兼容 1.2/1.1/1.0）、10 词听写专项（调用设备本地语音，不夹带音频）、6 个周输出任务、家长一页纸/教师观察摘要/6 周结营报告与 Markdown 导出；新增全库内容 lint 基线、AI 模拟教师评审团与模拟班级试点（全部 synthetic=true / human_review=false）；真实学生与真人教师数据仍为 0，不宣称学习效果或绝对零法律风险。
v1.82 从“6 周旗舰课程”升级为“全学段成长路径 + 听说读写闭环”：新增六条原创学段路径（小学低/中/高、小初衔接、初中、高中，不重叠覆盖 G1–G7 主词库 15,753 词）与每条 12 周主题计划，新增 300 组离线听力实验室数据（听音选词/听句选义/听写三种模式，零随包音频、仅调用设备本地 speechSynthesis）、7 类拼读支持、4 级写作阶梯与本地进度汇总；新增单文件离线应用 dist/cijie-stage-paths-v1.82.html、学段打印指南与阶段包；内容侧升级短语词元屈折与宾语插入匹配、生成全库人工复核队列、AI 规则预审对抗校准与真实试点空白台账；全部 AI 模拟数据仍 synthetic=true / human_review=false，真实教师与真实学生数据仍为 0。
"""

__version__ = "1.82.0"
__algorithm_version__ = "CGF-1.4"
__framework_version__ = "CiJie-2.2"

from .ai_validation import run_ai_validation
from .core_content import CORE_ENTRIES, core_for_word
from .feedback import analyze_feedback, write_feedback_report
from .exporters import EXPORT_SCHEMA, export_learning_pack, preset_word_list
from .teacher_pack import TEACHER_PACK_SCHEMA, export_teacher_pack
from .evidence import CURRENT_EVIDENCE_LEVEL, evidence_profile
from .review_status import item_review_status, review_status_summary
from .teaching_tiers_v177 import classify_teaching_tier, depth_adequacy, depth_demand  # noqa: E402
from .learning_loop_v178 import (  # noqa: E402
    DIAGNOSTIC_SCHEMA,
    LAUNCH_PACK_SCHEMA,
    LAUNCH_PLAN_SCHEMA,
    LEARNING_LOOP_SCHEMA,
    PLAN_REVIEW_OFFSETS,
    build_depth_a_rows,
    build_diagnostic_items,
    build_launch_cards,
    build_launch_pack,
    build_launch_plan,
    build_learner_summary,
    markdown_pilot_form,
    pack_stats,
    render_pilot_form_items,
    score_diagnostic,
    select_launch_words,
    select_reading_passages,
)
from .learning_loop_v179 import (  # noqa: E402
    APP_STATE_SCHEMA,
    CAMP_DAILY_NEW,
    CAMP_DAYS,
    CAMP_PLAN_SCHEMA,
    CAMP_SUMMARY_SCHEMA,
    CAMP_WEEKS,
    DEPTH_A_SCHEMA,
    MASTERY_LABELS,
    MASTERY_SCHEMA,
    PRODUCTION_SCHEMA,
    build_camp_plan,
    build_camp_summary,
    build_depth_a_rows_v179,
    build_launch_cards_v179,
    build_launch_pack_v179,
    load_launch_supplement,
    mastery_level,
    new_mastery_record,
    pack_stats_v179,
    select_extra_review,
    supplement_stats,
    update_mastery,
)
from .learning_loop_v180 import (  # noqa: E402
    APP_STATE_SCHEMA as APP_STATE_SCHEMA_V180,
    ERROR_ADVICE,
    ERROR_TYPE_LABELS,
    FEEDBACK_SCHEMA,
    MISTAKE_BOOK_SCHEMA,
    SPELLING_DIAGNOSIS_SCHEMA,
    USABILITY_ITEMS,
    USABILITY_SCALE,
    USABILITY_SURVEY_SCHEMA,
    build_launch_pack_v180,
    build_mistake_book,
    check_translation_answer,
    diagnose_spelling,
    normalize_answer,
    pack_stats_v180,
    render_mistake_book_markdown,
    spelling_error_stats,
    summarize_usability,
    target_word_forms,
)
from .learning_loop_v181 import (  # noqa: E402
    APP_STATE_SCHEMA as APP_STATE_SCHEMA_V181,
    BACKUP_SCHEMA,
    COURSE_KIT_SCHEMA,
    GRADUATION_REPORT_SCHEMA,
    LEGACY_APP_SCHEMAS,
    PARENT_REPORT_SCHEMA,
    REPORT_BOUNDARY,
    REPORT_SCHEMA,
    TEACHER_REPORT_SCHEMA,
    WEEK_OUTPUT_TASKS,
    build_backup_envelope,
    build_graduation_report,
    build_launch_pack_v181,
    build_learning_report,
    build_parent_report,
    build_teacher_report,
    current_week,
    mastery_of_card,
    pack_stats_v181,
    render_graduation_report_markdown,
    render_learning_report_markdown,
    render_parent_report_markdown,
    render_teacher_report_markdown,
    summarize_state,
    summarize_week,
    validate_backup_envelope,
    week_output_task,
    weekly_output_tasks,
)
from .learning_loop_v182 import (  # noqa: E402
    PHONICS_SUPPORT,
    STAGE_APP_SCHEMA,
    STAGE_PACK_SCHEMA,
    STAGE_PATHS,
    STAGE_PROGRESS_SCHEMA,
    WRITING_PROGRESSION,
    build_listening_lab,
    build_stage_pack_v182,
    build_stage_plan,
    placement_to_stage,
    stage_path,
    stage_paths,
    summarize_stage_progress,
)
from .review import (
    DIAGNOSIS_SCHEMA,
    PLAN_SCHEMA,
    REVIEW_SCHEMA,
    apply_responses,
    build_daily_plan,
    diagnose_state,
    init_learner_state,
    load_learner_state,
    load_response_rows,
    render_plan_markdown,
    save_learner_state,
    validate_learner_id,
)
from .grade_alignment import compute_gai, enrich_rows, gai_level_posterior, grade_summary
from .lemmatize import candidate_lemmas, lemma_form
from .materials import generate_word_cards, generate_worksheet, validate_materials, write_materials
from .provenance import CONTENT_LICENSE, audit_lexicon
from .senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES, phrase_for_text, senses_for_word
from .scoring import (
    Weights,
    analyze,
    analyze_with_uncertainty,
    estimate_uncertainty,
    score_word,
)
from .sdk import analyze_text, analyze_wordlist, batch_grade, list_presets, lookup_word, render_wordlist_markdown
from .pilot import analyze_pilot, sample_pilot_items, write_pilot_kit
from .efficacy import analyze_file as analyze_real_efficacy
from .stages import STAGES, stage_for
from .study_plan import build_study_plan, select_plan_words
from .text_profile import profile_text
from .usage_notes import (
    USAGE_NOTES,
    usage_note_summary,
    usage_notes_for_word,
    validate_usage_notes,
)
from .word_family import inflect_forms

__all__ = [
    "__version__",
    "__algorithm_version__",
    "__framework_version__",
    "CONTENT_LICENSE",
    "Weights",
    "analyze",
    "analyze_with_uncertainty",
    "estimate_uncertainty",
    "score_word",
    "STAGES",
    "stage_for",
    "compute_gai",
    "enrich_rows",
    "grade_summary",
    "gai_level_posterior",
    "build_study_plan",
    "select_plan_words",
    "generate_word_cards",
    "generate_worksheet",
    "validate_materials",
    "write_materials",
    "audit_lexicon",
    "profile_text",
    "run_ai_validation",
    "analyze_feedback",
    "write_feedback_report",
    "CORE_ENTRIES",
    "core_for_word",
    "candidate_lemmas",
    "lemma_form",
    "SENSE_ENTRIES",
    "PHRASE_ENTRIES",
    "senses_for_word",
    "phrase_for_text",
    "USAGE_NOTES",
    "usage_notes_for_word",
    "usage_note_summary",
    "validate_usage_notes",
    "inflect_forms",
    "lookup_word",
    "batch_grade",
    "list_presets",
    "analyze_wordlist",
    "analyze_text",
    "render_wordlist_markdown",
    "sample_pilot_items",
    "write_pilot_kit",
    "analyze_pilot",
    "analyze_real_efficacy",
    "EXPORT_SCHEMA",
    "export_learning_pack",
    "TEACHER_PACK_SCHEMA",
    "export_teacher_pack",
    "CURRENT_EVIDENCE_LEVEL",
    "evidence_profile",
    "preset_word_list",
    "REVIEW_SCHEMA",
    "PLAN_SCHEMA",
    "DIAGNOSIS_SCHEMA",
    "init_learner_state",
    "apply_responses",
    "build_daily_plan",
    "diagnose_state",
    "render_plan_markdown",
    "load_learner_state",
    "save_learner_state",
    "load_response_rows",
    "validate_learner_id",
    "LEARNING_LOOP_SCHEMA",
    "LAUNCH_PACK_SCHEMA",
    "LAUNCH_PLAN_SCHEMA",
    "DIAGNOSTIC_SCHEMA",
    "PLAN_REVIEW_OFFSETS",
    "select_launch_words",
    "build_launch_cards",
    "build_diagnostic_items",
    "score_diagnostic",
    "build_launch_plan",
    "build_launch_pack",
    "pack_stats",
    "build_depth_a_rows",
    "select_reading_passages",
    "render_pilot_form_items",
    "markdown_pilot_form",
    "build_learner_summary",
    "MASTERY_LABELS",
    "MASTERY_SCHEMA",
    "CAMP_PLAN_SCHEMA",
    "CAMP_SUMMARY_SCHEMA",
    "PRODUCTION_SCHEMA",
    "APP_STATE_SCHEMA",
    "DEPTH_A_SCHEMA",
    "CAMP_WEEKS",
    "CAMP_DAYS",
    "CAMP_DAILY_NEW",
    "load_launch_supplement",
    "supplement_stats",
    "build_launch_cards_v179",
    "build_launch_pack_v179",
    "pack_stats_v179",
    "build_depth_a_rows_v179",
    "new_mastery_record",
    "mastery_level",
    "update_mastery",
    "select_extra_review",
    "build_camp_plan",
    "build_camp_summary",
    "APP_STATE_SCHEMA_V180",
    "FEEDBACK_SCHEMA",
    "SPELLING_DIAGNOSIS_SCHEMA",
    "MISTAKE_BOOK_SCHEMA",
    "USABILITY_SURVEY_SCHEMA",
    "ERROR_TYPE_LABELS",
    "ERROR_ADVICE",
    "USABILITY_ITEMS",
    "USABILITY_SCALE",
    "target_word_forms",
    "normalize_answer",
    "check_translation_answer",
    "diagnose_spelling",
    "spelling_error_stats",
    "build_launch_pack_v180",
    "pack_stats_v180",
    "build_mistake_book",
    "render_mistake_book_markdown",
    "summarize_usability",
    "APP_STATE_SCHEMA_V181",
    "BACKUP_SCHEMA",
    "COURSE_KIT_SCHEMA",
    "GRADUATION_REPORT_SCHEMA",
    "LEGACY_APP_SCHEMAS",
    "PARENT_REPORT_SCHEMA",
    "REPORT_BOUNDARY",
    "REPORT_SCHEMA",
    "TEACHER_REPORT_SCHEMA",
    "WEEK_OUTPUT_TASKS",
    "build_backup_envelope",
    "build_graduation_report",
    "build_launch_pack_v181",
    "build_learning_report",
    "build_parent_report",
    "build_teacher_report",
    "current_week",
    "mastery_of_card",
    "pack_stats_v181",
    "render_graduation_report_markdown",
    "render_learning_report_markdown",
    "render_parent_report_markdown",
    "render_teacher_report_markdown",
    "summarize_state",
    "summarize_week",
    "validate_backup_envelope",
    "week_output_task",
    "weekly_output_tasks",
    "STAGE_PACK_SCHEMA",
    "STAGE_APP_SCHEMA",
    "STAGE_PROGRESS_SCHEMA",
    "STAGE_PATHS",
    "PHONICS_SUPPORT",
    "WRITING_PROGRESSION",
    "stage_path",
    "stage_paths",
    "placement_to_stage",
    "build_stage_plan",
    "build_listening_lab",
    "summarize_stage_progress",
    "build_stage_pack_v182",
]


