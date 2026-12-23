# v1.34 版权、来源与内容治理说明

## 1. 本轮变更

- 新增 9 篇原创现代说明文（`mod_024`–`mod_032`，全部 `ORIGINAL`，本项目独立撰写），覆盖旧版 262 个 `missing` 词中的全部 262 个，并覆盖 42 个形态回退词。
- 词频画像升级为 **CiJie-Original-Frequency-1.3**：基础池（Project Gutenberg 公版聚合计数 + 儿童/校园加权，总 token 257,874,053）实测 14,743 词；现代独有词用经验贝叶斯收缩 `z=2.0+w·(zipf_modern−2.0)`、`w=N/(N+10000)`，526 词；形态回退词保持 50% 向 1.0 收缩，484 词；`missing=0`。
- 重建默认词库与 clean-room 词库（同一词表、同一词频、同一 CGF-1.4 代码；clean 版 `ipa` 为空）。
- 未引入任何新的第三方词频表、教材、词典或题库数据；未恢复 wordfreq；未新增第三方许可。

## 2. 许可结构（不变）

| 资产 | 许可 | 说明 |
|---|---|---|
| 源代码 `src/`、`scripts/`、`tests/` | MIT | 见 `LICENSE` |
| 算法规范、词库、原创释义/例句、模板、文档、原创语料 | CiJie-Original-Content-1.0 | 见 `LICENSE-DOCS.md`；署名后可用于商业小程序 |
| 默认版 IPA（`cmudict_ipa` / `cmudict_spelling_variant` / `misaki_lexicon_ipa`） | 第三方许可（BSD 风格 / Apache-2.0） | 仅在默认版；`NOTICE` 已保留致谢与声明 |
| clean-room 词库 | 不含第三方 IPA 字符串 | `ipa_source=clean_room_none`；P 维使用自有拼写估计（可靠性 r=0.76） |

## 3. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**（默认 zipf 来源 3 类、默认 IPA 来源声明、IPA 覆盖 15,753、clean 版无外部 IPA、两版词表一致、manifest 44=44、源码无 wordfreq 导入、provenance_matrix 存在）；报告 `reports/v1.18/provenance_v133.json`。
- `scripts/corpus_manifest_audit.py`：44 篇全部通过许可/哈希/词数审计，`eligible=true`；报告 `reports/v1.18/corpus_manifest_audit.json`。
- `scripts/audit_core_content.py`：8,973 条核心内容 0 问题。
- `scripts/ai_editorial_review_v133.py`：核心 8,973 条 0 问题；义项/短语 545 条 33 条启发式提示（多为不规则屈折）；明确 `human_review=false`、为规则化 synthetic 预审。
- 测试：**257 项通过（skipped 2）**，含 `tests/test_v37.py`（零缺失词频、44 篇语料、迁移报告、clean 版、数据契约 v1.34）。

## 4. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟预审**，未做全库真人复核；AI 模拟不是真人验证。
2. 484 个形态回退词仍为低置信弱先验；526 个现代补充词为短文本实测 + 收缩估计（zipf 3.26–3.50），相对 zipf=1.0 阶段敏感度 55.13%，不等同于大池实测。
3. 现代原创语料 32 篇、约 6,530 词，规模仍小；公版时代语料仍占词频主体，现代用法/新词的系统性误差无法排除。
4. 核心内容 G6/G7 覆盖 43.72%/20.83%，义项 236 条、短语 309 条，远未覆盖全库。
5. GAI 切点 ±2 内 5,990 词（38.0%），软概率只表达不确定性，不提升标签绝对精度。
6. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA，但 P 维精度略低。
7. 高级词占比内控线 95%，v1.34 为 94.96%（below_min 6 个），属边界噪声级，已披露。
8. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
9. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.34.md`）。