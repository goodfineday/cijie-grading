# v1.39 版权、来源与内容治理说明

## 1. 本轮变更

- **新增原创小学中段主题词 229 个**（`src/cijie/child_extension_v139.py`）：全部为本项目按通用生活主题自行整理的英文词条，主题为食物、动物与自然、家居、学校、运动、艺术、衣物、社区、时间、日常；**未从任何教材单元词表、词典、词库或官方课标词表复制**。
- **新增 122 个高频功能词**（`src/cijie/child_language.py` 的 `EARLY_FUNCTION_WORDS`）：`the / of / to / and / can / should / this / that ...` 等基础功能词属于英语公有领域基础词汇，本项目只做“原创清单 + 原创分级归属”，不复制任何现成词表。
- **关闭自动主题猜测进入低龄带**：`child_language.py` 中自动主题猜测改标 `child_theme_diagnostic_only`（tier 3），只用于诊断，不参与 G1/G2 选词，避免把 `alight / ballad / breadth / boiler` 等误入 G2。
- **学段/课标量级预设扩至 11 档**（`src/cijie/grade_alignment.py`）：新增 `senior_compulsory` 2,100、`senior_selective` 3,100、`senior_elective` 4,200；全部 11 档达到目标、核心内容 100%、内容标记全部 `none`。`reference` 字段只记录公开课标的**量级区间**，不复制官方词表、目录或单元编排。`senior_core` 3,500 标注为“产品参考档，不对应课标原文”；CET 标注为“非官方大纲”。
- **再修正 37 个词性误判**（`src/cijie/pos_extra.py` 追加 34 个 G1/G2 高频词与 `alight / thence / incline` 3 个边界词；`pos_core_g1.py` 末尾覆盖 `only→adv`、`talk / watch→verb`；`autolabel.py` 让 `POS_OVERRIDES` 最高优先）。
- **许可结构不变**：代码 MIT；原创词库/标注/释义/例句/义项/短语/文档 `CiJie-Original-Content-1.0`；默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（`NOTICE` 已声明）；clean-room 版不含任何第三方 IPA 字符串；wordfreq 兼容代码已删除，本轮没有引入任何新的第三方数据、词频、词表或代码依赖。

## 2. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**。
- `scripts/audit_core_content.py`：**9,511 条核心内容 0 问题**。
- `scripts/ai_editorial_review_v133.py`：核心 9,511 条 0 问题；义项/短语 649 条 41 条启发式提示；`human_review=false`（规则化 AI 预审，非真人）。
- `scripts/curriculum_alignment_v139.py`：**ok=true**；11 档全部 `selected=target`、`core_coverage=1.0`、`content_flag_counts={"none": target}`；122 个功能词全部在 G1；G1/G2 自动主题猜测 0；G3–G5 的 `supplemental_corpus` 0。
- `scripts/compare_clean_room_v133.py`：r=0.9991、MAD 0.69、阶段一致 94.40%、学段一致 96.93%。
- `scripts/analyze_gai_boundary_v132.py`：±1 3,053 / ±2 6,142 / ±3 8,969。
- `scripts/export_study_plan_v133.py`：G5 30 天/每日 20 → 600 新词/1,900 复习事件。
- 测试：**291 项通过（skipped 2）**，含新增 `tests/test_v42.py` 8 项（版本、学段计数、功能词与自动主题、G1–G5 核心 100%、11 档核心 100% 且无敏感、37 个词性、v139 报告、迁移 436 词）。

## 3. 版权链（逐层自查）

| 层 | 来源 | 版权/许可状态 | 商用注意 |
|---|---|---|---|
| 算法 CGF-1.4 / GAI-1.2 | 本项目独立设计、公式与权重公开在源码与文档 | 本项目原创；代码 MIT | 可商用；保留 MIT 声明 |
| 候选词表（15,753 词） | 本项目按通用主题、学术层级与基础需求自拟 | `CiJie-Original-Content-1.0`（可商用，须署名） | 可商用；不要宣称“官方词表” |
| 词频 1.4 | 公版文本聚合计数（Project Gutenberg 版权到期文本）+ 65 篇原创语料 + 本项目收缩公式 | 自有画像；不含 wordfreq 数据 | 可商用；本轮未变 |
| 标注（词性、语域、具象度、不透明性、主题、学段） | 本项目规则/表/自动标注 + AI 模拟审校 | 自有标注 | 非人工词典，建议标注“自动辅助” |
| 核心释义/例句/义项/短语 | 本项目独立撰写 | `CiJie-Original-Content-1.0` | 可商用；9,511 / 649 条 |
| 默认版 IPA | CMUdict（BSD 风格）+ Misaki（Apache-2.0）构建期转换 | 第三方；`NOTICE` 已致谢 | 随默认版发行须保留 `NOTICE`；如需最干净发行用 clean-room 版 |
| clean-room 版 | IPA 全空，P 维用拼写估计 | 不含第三方 IPA 字符串 | “零第三方音标依赖”的保守替代 |
| 本轮新增 229 词 + 122 功能词 | 本项目原创清单 | 同 `CiJie-Original-Content-1.0` | 非教材/非课标词表 |

## 4. 内容安全与低龄适龄

- G1/G2 共 800 词全部 `content_flag=none`，且全部通过 `child_suitability` 硬过滤（排除成人主题、暴力/敏感/抽象学术词等）。
- 11 档预设全部排除 `high` 与 `medium` 内容标记词：`content_flag_counts == {"none": target}`。
- 自动主题猜测不再参与低龄选词：避免“看起来像儿童主题、实际不适龄或不常用”的词进入 G2。
- G1/G2 词性修正：`only→adv`、`talk / watch→verb`、`play / please / study ...` 等 37 个词经 `POS_OVERRIDES` 最高优先覆盖；修正后 G1/G2 的具象度/不透明性由自动规则同步更新。

## 5. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟审校**，未做全库真人复核；AI 模拟不是真人验证。
2. 229 个扩展词与 122 个功能词是 AI 辅助整理的原创代理清单，不是真人教师评定；学校正式使用前建议本地教师复核。
3. 1,010 个现代补充词是短文本实测 + 强收缩（medium）；抬至 G6 是保守默认，不等于真实难度已被实测。
4. 现代语料仅 53 篇 / 9,295 token；公版文本仍占词频主体（257,867,523 token）。
5. 核心内容 G6/G7 覆盖为 45.04% / 23.48%，仍不是全库词典；义项 280 条、短语 369 条。G1–G5 与 11 档预设已 100%，但 G6/G7 未追求全量硬铺。
6. G1→G2→G3 学段均值梯度非严格递增（G2 37.40 > G3 36.96；中位数严格递增）；11 档累计均值也非严格单调（见 `docs/CURRICULUM_ALIGNMENT_v1.39.md` §6）。
7. GAI 切点 ±2 内 6,142 词（38.99%），低确定 36.56%；高级词占比内控线 94.96%（below_min 6）。
8. 本轮为儿童池选取、预设、词性表修正，**未改 CGF-1.4 / GAI-1.2 公式与切点**，也不是重新训练模型。
9. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA 但 P 维精度略低。
10. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
11. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.39.md`）。