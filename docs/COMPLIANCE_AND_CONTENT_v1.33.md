# v1.33 版权、来源与内容治理说明

版本：1.33.0（2026-12-23）
算法：CGF-1.4 / GAI-1.2 / 自有词频 CiJie-Original-Frequency-1.2

## 1. 本轮变更

- **词频 1.2**：形态回退估计向占位下限 1.0 收缩 50%（`est = 1 + 0.5×(raw−1)`）；来源仍是自有画像，`frequency_evidence` / `zipf_confidence` 不变。
- **wordfreq 彻底移除**：v1.32 已切换自有词频，v1.33 删除 `benchmark.py` / `cli.py` / `reliability.py` / `audit_lexicon_deep.py` 中所有可选 `wordfreq` 导入与兼容路径；显式请求会报错。
- **clean-room 词库**：`data/cijie_lexicon_clean.tsv` 与默认版同词表，但 `ipa` 全空、`ipa_source=clean_room_none`，不包含任何 CMU/Misaki 派生字符串。
- **GAI 软概率**：新增 `gai_level_posterior`，对 L1–L7 输出概率，减少边界硬切段的“伪精确”。
- **原创内容**：核心释义+例句 8,855 → **8,973**（+118），修正 1 条释义缺失（`euphoria`），并校验全部核心内容结尾标点/中文释义/词条出现。
- **学习计划**：新增 `cijie.study_plan.build_study_plan`，原创 1/3/7/14/30 天间隔。
- **治理**：新增 `data/provenance_matrix.json` 与 `scripts/verify_provenance_v133.py`（8 项 PASS），CI 增加来源与 AI 形式复审步骤。

## 2. 许可结构

| 资产 | 许可 |
|---|---|
| `src/` `scripts/` `tests/` 代码 | MIT（`LICENSE`） |
| 词库、词频、原创释义例句、义项短语、文档 | CiJie-Original-Content-1.0（`LICENSE-DOCS.md`） |
| 默认版 IPA 字符串 | 来源已在 `NOTICE` 声明：CMUdict（BSD 风格）、Misaki（Apache-2.0）构建期转换 |
| clean-room 版 | 无第三方 IPA 字符串；P 维用本项目拼写估计 |

## 3. 可验证断言

- `verify_provenance_v133.py`：默认 zipf 来源仅 4 类自有来源；默认 IPA 来源均在声明清单；clean 版 IPA 全空；35 篇原创语料与 manifest 一致；源码无 wordfreq 导入。
- `audit_core_content.py`：8,973 条 0 问题。
- `ai_editorial_review_v133.py`：核心内容 0 问题；义项短语 545 条中 33 条形式启发式标记（多为不规则屈折，需人工复核）；GAI 软概率低确定（max p<0.8）5,583 词（35.4%）。
- `fallback_sensitivity_v132.json`（按当前词库重算）：形态回退 526 词中 154 词（29.28%）相对回退 1.0 改变阶段。

## 4. 诚实边界

- AI 预审为规则化 synthetic 检查，不等于真人审校；`review_status` 不变。
- 未做律师法律意见、软件著作权登记、商标注册；材料准备见 `docs/IP_REGISTRATION_PACK_v1.33.md`。
- clean-room 版是“零第三方音标依赖”方案，精度低于默认版（阶段一致率 94.64%，学段一致率 96.96%）。
- 词频缺失 262 词仍以 `zipf=1.0` 占位；526 个形态回退词仍是弱先验。
- 仅一个外部效标（Wang & Chen, 2020），无新增第三方数据。