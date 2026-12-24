# v1.40 版权、来源与内容治理说明

## 1. 本轮变更

- **G1/G2 新增 9 个基础语义词**（`src/cijie/child_language.py` `FOUNDATIONAL_SETS`）：`zero / first / second / third / fourth / fifth / colour / color / number`，tier 2、`child_reasons=foundational_set`，进入 G2；G1 400 / G2 400 不变。这些是英语公有领域基础词汇，本项目只做“原创清单 + 原创分级归属”，不复制任何现成词表。
- **初中及以上 8 档预设改为课程优先选词**（`src/cijie/grade_alignment.py` `curriculum_priority` / `select_school_preset`）：锁定全部非敏感 G1+G2，再从 G3–G5 按 `zipf − 0.012×GAI` 补足。`reference` 字段只记录公开课标的**量级区间**，不复制官方词表、目录或单元编排；`senior_core 3,500` 标注“产品参考档，不对应课标原文”；CET 标注“非官方大纲”。
- **再修正 53 个高频词性误判**（`src/cijie/pos_extra.py` `POS_OVERRIDES`）：39 个高频动词 + 14 个高频形容词；全部为本项目根据常用词义的人工规则表，不来自任何词典标签。
- **新增 17 个原创课程话题多标签索引**（`src/cijie/curriculum_topics.py`、`data/cijie_word_topics.tsv`）：把现有 40 个细主题归并为 17 个课程话题，支持多标签（4,589 条 word-topic、4,328 词有标签，27.47%）。话题名、归并规则、中文/英文标签均为本项目自拟，**不来自任何教材单元、课标附录或第三方词库**。
- **新增 4 套原创 K12 覆盖探针**（`src/cijie/curriculum_probes.py`，primary 225 / junior 153 / senior 212 / senior_advanced 231）：全部为本项目独立挑选的公有领域基础词汇；**不是官方词表，不能宣称官方覆盖率**，只用于内部方向性自检。
- **核心内容微调**：`src/cijie/core_content_g1.py` 将 `second` 例句改为 `She tried a second puzzle after lunch.`（7 词），用于适配 G2 句长规则，使规则化预审 0 标记；核心内容总数仍为 9,511 条、义项 280 / 短语 369。
- **许可结构不变**：代码 MIT；原创词库/标注/释义/例句/义项/短语/话题索引/探针/文档 `CiJie-Original-Content-1.0`；默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（`NOTICE` 已声明）；clean-room 版不含任何第三方 IPA 字符串；wordfreq 兼容代码已删除，**本轮没有引入任何新的第三方数据、词频、词表、探针或代码依赖**。

## 2. 可验证断言（本轮全部重跑）

- `scripts/verify_provenance_v133.py`：**8/8 PASS**。
- `scripts/audit_core_content.py`：**9,511 条核心内容 0 问题**。
- `scripts/ai_editorial_review_v133.py`：核心 9,511 条 0 问题；义项/短语 649 条 41 条启发式提示；`human_review=false`（规则化 AI 预审，非真人）。
- `scripts/review_queue_v132.py`：`precheck_flagged=0`；`flag_counts={"example_length":0}`（v1.40 缩短 `second` 例句后从 1 归零）。
- `scripts/curriculum_alignment_v140.py`：**ok=true**；11 档全部 `selected=target`、`core_coverage=1.0`、`content_flag_counts={"none": target}`；11 档 CJI 均值与中位严格递增；122 个功能词全部在 G1；9 个基础语义词全部在 G1/G2；G1/G2 自动主题猜测 0；G3–G5 的 `supplemental_corpus` 0。
- 探针：`primary_core` 212/225=94.22%；`junior_core` 82/153=53.59%；`senior_core` 167/212=78.77%；`cet6_core` 对 `senior_advanced` 133/231=57.58%。
- `scripts/compare_clean_room_v133.py`：r=0.9991、MAD 0.69、阶段一致 94.39%、学段一致 96.92%。
- `scripts/analyze_gai_boundary_v132.py`：±1 3,053 / ±2 6,132 / ±3 8,973；低确定 5,749（36.49%）。
- `scripts/export_study_plan_v133.py`：G5 30 天/每日 20 → 600 新词/1,900 复习事件。
- `scripts/check_baseline.py`：全部基线检查通过（无 wordfreq 路径）；`scripts/audit_lexicon_deep.py`（`reports/v1.18/deep_audit_v140.json`）：0 结构问题。
- 测试：**298 项通过（skipped 2）**，含新增 `tests/test_v43.py` 7 项（版本、基础语义集入 G2、课程优先选词与 11 档严格递增、53 个词性修正、17 话题索引、v140 诊断报告、v140 数据契约 topics）。

## 3. 版权链（逐层自查）

| 层 | 来源 | 版权/许可状态 | 商用注意 |
|---|---|---|---|
| 算法 CGF-1.4 / GAI-1.2 | 本项目独立设计、公式与权重公开在源码与文档 | 本项目原创；代码 MIT | 可商用；保留 MIT 声明 |
| 候选词表（15,753 词） | 本项目按通用主题、学术层级与基础需求自拟 | `CiJie-Original-Content-1.0`（可商用，须署名） | 可商用；不要宣称“官方词表” |
| 词频 1.4 | 公版文本聚合计数（Project Gutenberg 版权到期文本）+ 65 篇原创语料 + 本项目收缩公式 | 自有画像；不含 wordfreq 数据 | 可商用；本轮未变 |
| 标注（词性、语域、具象度、不透明性、主题、学段） | 本项目规则/表/自动标注 + AI 模拟审校 | 自有标注 | 非人工词典，建议标注“自动辅助” |
| 核心释义/例句/义项/短语 | 本项目独立撰写 | `CiJie-Original-Content-1.0` | 可商用；9,511 / 649 条 |
| **17 话题索引（4,589 行）** | 本项目自拟话题名 + 归并规则 + 多标签扫描 | `CiJie-Original-Content-1.0` | 可商用；非教材单元目录 |
| **4 套 K12 探针** | 本项目按通用英语学习经验独立挑选的公有领域基础词 | `CiJie-Original-Content-1.0` | 内部自检用；不得宣传为官方课标词表 |
| 默认版 IPA | CMUdict（BSD 风格）+ Misaki（Apache-2.0）构建期转换 | 第三方；`NOTICE` 已致谢 | 随默认版发行须保留 `NOTICE`；如需最干净发行用 clean-room 版 |
| clean-room 版 | IPA 全空，P 维用拼写估计 | 不含第三方 IPA 字符串 | “零第三方音标依赖”的保守替代 |
| **本轮 9 基础语义集 + 17 话题 + 4 探针** | 本项目原创清单/规则 | 同 `CiJie-Original-Content-1.0` | 非教材/非课标词表 |

## 4. 内容安全与低龄适龄

- G1/G2 共 800 词全部 `content_flag=none`，且全部通过 `child_suitability` 硬过滤（排除成人主题、暴力/敏感/抽象学术词等）；9 个基础语义词均在 G2，`content_flag=none`。
- 11 档预设全部排除 `high` 与 `medium` 内容标记词：`content_flag_counts == {"none": target}`。
- G1/G2 自动主题猜测词数为 0；自动主题猜测只作为诊断（tier 3）。
- 53 个词性修正后，G3–G5 及 11 档预设的词性分布更准确（例如 `manage / mention / reduce / refuse / solve` 归为动词，`calm / honest / wise` 归为形容词）；不影响 `content_flag` 硬过滤。
- 17 话题索引仅做主题归类，不包含任何人物、机构、地址、电话、账号等个人信息；4 套探针均为普通基础词，不含敏感内容。

## 5. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟审校**，未做全库真人复核；AI 模拟不是真人验证。
2. 9 个基础语义词、17 个话题规则与 4 套探针均为 AI 辅助/规则自检的原创代理，不是真人教师评定；学校正式使用前建议本地教师复核。
3. 1,010 个现代补充词是短文本实测 + 强收缩（medium）；抬至 G6 是保守默认，不等于真实难度已被实测。
4. 现代语料仅 53 篇 / 9,295 token；公版文本仍占词频主体（257,867,523 token）。
5. 核心内容 G6/G7 覆盖为 45.06% / 23.49%，仍不是全库词典；义项 280 条、短语 369 条。G1–G5 与 11 档预设已 100%，但 G6/G7 未追求全量硬铺。
6. 学段层 CJI 均值 G2 37.31 略高于 G3 37.02（中位数 34.5 < 37.2 严格递增，G3→G7 均值/中位严格递增）；v1.40 已消除 11 档预设层的非单调，但未改 G1–G7 切点来掩盖学段层现象。
7. GAI 切点 ±2 内 6,132 词（38.92%），低确定 36.49%；高级词占比内控线 94.96%（below_min 6）。
8. 话题索引只覆盖 27.47% 词条；4 套探针只是方向性自检，`primary_core` 仍有 13 个基础词在 G3–G5，`junior_core` 53.59%、`senior_core` 78.77%、`cet6_core` 对 `senior_advanced` 57.58%。
9. 本轮为儿童池、预设、词性表、话题索引与探针的改动，**未改 CGF-1.4 / GAI-1.2 公式与切点**；不是重新训练模型，也没有引入新外部数据。
10. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA 但 P 维精度略低。
11. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
12. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.40.md`）。就本项目可控范围而言：**词库、词频、释义/例句、话题索引、探针均为自有原创或自有计算，未复制教材/词典/第三方词库，亦未恢复 wordfreq**。