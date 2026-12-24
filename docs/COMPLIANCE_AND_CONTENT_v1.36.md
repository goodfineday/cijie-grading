# v1.36 版权、来源与内容治理说明

## 1. 本轮变更

- 修复 `child_language.py` 儿童核心词大小写匹配：`Monday…Sunday`、`January…December` 等首字母大写词此前无法命中小写词条；统一小写后新增 19 个合资格词（`market` 仍在成人排除表，保持排除）；`adv` 纳入儿童可接受词性。
- 新增原创「小学中段 3–4 年级」扩展词 **107 个**（`src/cijie/child_extension_v136.py`）：按食物、家居、身体、学校、运动、交通、社区、自然、动物、物品等**本项目自创主题分组**；不复制任何教材单元词表、课标词表、词典或第三方分级表；全部 `content_flag=none` 并通过 `child_suitability` 硬过滤。
- `grade_alignment.py` 的 `_child_selection` 改为候选池均分：**G1 400 / G2 400**（v1.35 为 400/274）。儿童池合计 800（tier 0 246 / tier 1 273 / tier 2 281）。
- 新增 5 条原创 G2 核心释义/例句（`src/cijie/core_content_v136.py`：badminton / hamburger / toothbrush / toothpaste / volleyball），核心内容合计 **9,241 条**；G1、G2 均 100% 覆盖。
- 重建默认版与 clean-room 版词库；词频画像仍为 **CiJie-Original-Frequency-1.4**（未新增任何第三方词频表、语料、教材、词典或题库；未恢复 wordfreq）。
- 未改变许可结构：代码 MIT；原创词库/标注/释义/例句/义项/短语/文档 `CiJie-Original-Content-1.0`；默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（`NOTICE` 已声明）；clean-room 版不含第三方 IPA 字符串。

## 2. AI 模拟教师预审（非真人）

- 脚本：`scripts/ai_teacher_review_v136.py`；3 位模拟教师分别从语言难度、具象性、课程主题三个角度对 126 个新入池词投票。
- 首轮：`cycling / skiing / subway` 仅 1/3 支持 G2，未通过，已替换为 `shell / mail / lip`。
- 复审：**126/126 通过 G2**（3/3 支持 88 词，2/3 支持 38 词，0 反对）；报告 `reports/v1.18/ai_teacher_review_v136.json`。
- 明确标注 `review_type=ai_simulated_teacher_pre_review_not_human`；**不是真人教师评定，也不是官方课标认定**。

## 3. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**（默认 zipf 来源、默认 IPA 来源声明、IPA 覆盖 15,753、clean 版无外部 IPA、两版词表一致、manifest 65=65、源码无 wordfreq 导入、provenance_matrix 存在）。
- `scripts/audit_core_content.py`：**9,241 条核心内容 0 问题**。
- `scripts/ai_editorial_review_v133.py`：核心 9,241 条 0 问题；义项/短语 649 条 41 条启发式提示（多为不规则屈折）；`human_review=false`。
- `scripts/curriculum_alignment_v136.py`：五个学段预设全部达到目标；`primary_core` 800=G1 400+G2 400，核心覆盖 100%。
- 测试：**269 项通过（skipped 2）**，含 `tests/test_v39.py`（G1/G2 均衡、儿童池 800、扩展词与 AI 预审、核心覆盖、学段预设、迁移 143 词）。

## 4. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟预审**，未做全库真人复核；AI 模拟不是真人验证。
2. 107 个扩展词是 AI 辅助整理的原创代理清单，主题与年级适配判断来自规则与模拟投票，不是真人教师或官方课标的评定；学校正式使用前建议本地教师复核。
3. 1,010 个现代补充词是短文本实测 + 强收缩（zipf 3.46–3.75，medium），不等同于大池实测；现代语料仅 53 篇/9,295 token。
4. 核心内容 G3–G7 覆盖为 99.82% / 94.93% / 86.18% / 47.08% / 23.41%，仍不是全库词典；义项 280 条、短语 369 条。
5. GAI 切点 ±2 内 6,150 词（39.04%），低确定 36.58%；高级词占比内控线 94.96%（below_min 6）。
6. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA 但 P 维精度略低。
7. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
8. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.36.md`）。