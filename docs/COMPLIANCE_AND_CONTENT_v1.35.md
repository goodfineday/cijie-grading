# v1.35 版权、来源与内容治理说明

## 1. 本轮变更

- 新增 21 篇原创现代说明文（`mod_033`–`mod_053`，全部 `ORIGINAL`，本项目独立撰写），覆盖 v1.34 全部 484 个形态回退词；原创语料累计 **65 篇、10,700 词**（12 篇短文 + 53 篇现代说明文）。
- 词频画像升级为 **CiJie-Original-Frequency-1.4**：基础池 14,743 词直接实测；现代独有词 1,010 词使用经验贝叶斯收缩 `z=2.0+w·(zipf_modern−2.0)`、`w=N/(N+10000)`，zipf 3.46–3.75；`morphological_backoff=0`、`missing=0`。
- 新增 263 条原创核心释义/例句（`core_content_v135.py`），核心内容合计 **9,236 条**；新增 44 条义项 + 60 条短语（`senses_phrases_v135.py`），义项合计 **280 条**、短语 **369 条**，全部独立撰写。
- 未引入任何新的第三方词频表、教材、词典或题库数据；未恢复 wordfreq；未新增第三方许可。

## 2. 许可结构（不变）

| 资产 | 许可 | 说明 |
|---|---|---|
| 源代码 `src/`、`scripts/`、`tests/` | MIT | 见 `LICENSE` |
| 算法规范、词库、原创释义/例句、义项/短语、模板、文档、原创语料 | CiJie-Original-Content-1.0 | 见 `LICENSE-DOCS.md`；署名后可用于商业小程序 |
| 默认版 IPA（`cmudict_ipa` / `cmudict_spelling_variant` / `misaki_lexicon_ipa`） | 第三方许可（BSD 风格 / Apache-2.0） | 仅在默认版；`NOTICE` 已保留致谢与声明 |
| clean-room 词库 | 不含第三方 IPA 字符串 | `ipa_source=clean_room_none`；P 维使用自有拼写估计（可靠性 r=0.76） |

## 3. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**（默认 zipf 来源 2 类、默认 IPA 来源声明、IPA 覆盖 15,753、clean 版无外部 IPA、两版词表一致、manifest 65=65、源码无 wordfreq 导入、provenance_matrix 存在）；报告 `reports/v1.18/provenance_v133.json`。
- `scripts/corpus_manifest_audit.py`：65 篇全部通过许可/哈希/词数审计，`eligible=true`；报告 `reports/v1.18/corpus_manifest_audit.json`。
- `scripts/audit_core_content.py`：9,236 条核心内容 0 问题。
- `scripts/ai_editorial_review_v133.py`：核心 9,236 条 0 问题；义项/短语 649 条 41 条启发式提示（多为不规则屈折）；明确 `human_review=false`、为规则化 synthetic 预审。
- 测试：**263 项通过（skipped 2）**，含 `tests/test_v38.py`（形态回退归零、65 篇语料、词频 1.4 报告、核心/义项短语、数据契约 v1.35）。

## 4. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟预审**，未做全库真人复核；AI 模拟不是真人验证。
2. 1,010 个现代补充词是短文本实测 + 强收缩（zipf 3.46–3.75，medium 置信），其中 484 个为新覆盖、多为单次出现；相对 zipf=1.0 阶段敏感度 48.22%，不等同于大池实测。
3. 现代原创语料 53 篇、9,295 token，规模仍小；公版时代语料（257,867,523 token）仍占词频主体，现代用法/新词的系统性误差无法排除。
4. 核心内容 G6/G7 覆盖 47.10%/23.40%，义项 280 条、短语 369 条，远未覆盖全库。
5. GAI 切点 ±2 内 6,150 词（39.04%），软概率只表达不确定性，不提升标签绝对精度。
6. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA，但 P 维精度略低。
7. 高级词占比内控线 95%，v1.35 为 94.96%（below_min 6 个），属边界噪声级，已披露。
8. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
9. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.35.md`）。