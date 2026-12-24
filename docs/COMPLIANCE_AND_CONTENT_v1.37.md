# v1.37 版权、来源与内容治理说明

## 1. 本轮变更

- **补充词证据地板**：`grade_alignment.py` 新增 `evidence_band_floor()`；`frequency_evidence=supplemental_corpus` 的 1,010 个短文本强收缩词默认最低进入 G6（大学基础）。这 1,010 个词全部来自本项目 65 篇原创语料中的 53 篇现代说明文，未引入任何第三方词频/语料。
- **学段再校准**：G1 400 / G2 400 / G3 1,689 / G4 1,712 / G5 2,360 / G6 3,698 / G7 5,494；迁移 171 词（1.09%），见 `reports/v1.18/grade_migration_v136_to_v137.json`。
- **8 档原创可配置学段量级预设**：`primary_basic 500`、`primary_core 800`、`junior_basic 1,600`、`junior_core 1,800`、`senior_basic 3,000`、`senior_core 3,500`、`cet4_core 4,500`、`cet6_core 6,000`。这些是产品配置，不是官方课标原文，也不复制任何官方词表、教材目录或单元词表。
- **新增 51 条原创核心释义/例句**（`src/cijie/core_content_v137.py`）：G3 3 条（furnish / gallant / mallow）+ G4 48 条；全部独立撰写，未抄用教材、词典或第三方释义/例句。核心内容合计 **9,292 条**，G1–G4 覆盖均 100%。
- **修正 14 个明显词性误判**（`src/cijie/pos_extra.py`）：furnish→verb、cunning→adj、aglow→adj、bleat→verb、clatter→verb、jeer→verb、abrade/demote/rehire/resize/retool→verb、costar/prefab/mynah→noun。
- 许可结构不变：代码 MIT；原创词库/标注/释义/例句/义项/短语/文档 `CiJie-Original-Content-1.0`；默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（`NOTICE` 已声明）；clean-room 版不含第三方 IPA 字符串。

## 2. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**。
- `scripts/audit_core_content.py`：**9,292 条核心内容 0 问题**。
- `scripts/ai_editorial_review_v133.py`：核心 9,292 条 0 问题；义项/短语 649 条 41 条启发式提示（多为短语词头未逐字出现/不规则屈折）；`human_review=false`。
- `scripts/curriculum_alignment_v137.py`：8 档全部达到目标；G1–G4 核心覆盖 100%；G3–G5 中无 `supplemental_corpus` 词（除儿童池豁免 sunroom）。
- 测试：**275 项通过（skipped 2）**，含 `tests/test_v40.py`（证据地板、词性修正、G1–G4 核心 100%、8 档预设、迁移 171 词）。

## 3. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟预审**，未做全库真人复核；AI 模拟不是真人验证。
2. 1,010 个现代补充词是短文本实测 + 强收缩（medium）；抬至 G6 是保守默认，不等于真实难度已被实测。
3. 现代语料仅 53 篇 / 9,295 token；公版文本仍占词频主体。
4. 核心内容 G5–G7 覆盖为 90.72% / 45.00% / 23.41%，仍不是全库词典；义项 280 条、短语 369 条。
5. G1→G2→G3 学段均值梯度非严格递增（G3 吸收 the/of/man 等高频功能词）；G3→G7 严格递增。
6. GAI 切点 ±2 内 6,150 词（39.04%），低确定 36.58%；高级词占比内控线 94.96%（below_min 6）。
7. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA 但 P 维精度略低。
8. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
9. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.37.md`）。