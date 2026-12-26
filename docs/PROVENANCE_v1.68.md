# 词阶 CiJie 来源台账与商业合规说明（v1.68）

> 结论先行：**算法、选词规则、学段配额、原创释义/例句/短文/对话、义项/短语、用法提示、话题规则、学习包与文档，由本项目独立构建，采用可商用的 CiJie Original Content License 1.0；代码为 MIT。** 本文件不构成法律意见。CMUdict、Misaki、Wang & Chen (2020) 等第三方成分仍受各自许可约束；AI 辅助内容未经真人逐条复核（`human_review=false`）；律师复核、软著、商标、时间戳/公证与 DOI 尚未办理。

## 1. v1.68 新增/变更来源

| 内容 | 位置 | 来源/许可 | 状态 |
|---|---|---|---|
| 用法易错提示（+54 源条目，合并后 2,581 条 / 2,337 词） | `sources/v1.68/usage_new_01.txt`、`data/cijie_usage_notes.tsv`、`src/cijie/data/cijie_usage_notes.tsv` | 本项目原创（AI 辅助 + 规则审计） | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false`；v1.68 净增 46 条、34 词 |
| 分级短文（+14 篇，共 91 篇） | `src/cijie/passages_v168.py`、`src/cijie/passages.py` | 本项目原创虚构 | `CiJie-Original-Content-1.0`；全部含中文译文与 2–4 题；不对应任何教材 |
| AI 模拟规则审校（500 条） | `sources/v1.68/review_*.json`、`reports/v1.18/ai_human_sim_review_v168.json`、`reports/v1.18/human_review_worksheet_v168.tsv` | 项目内规则代理；空白表供真人使用 | `synthetic=true / human_review=false`；不得冒充真人 |
| 效度压力测试（1,000×120 模拟） | `src/cijie/psychometrics_v168.py`、`scripts/validity_stress_v168.py`、`reports/v1.18/validity_stress_v168.*` | 项目内模拟数据 | `synthetic_demo / synthetic=true / human_data=false / real_evidence=false`；不进入校准 |
| 试点协议、伦理模板、校准政策 | `docs/PILOT_PROTOCOL_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md` | 本项目起草 | 待律师/伦理审查；未实施 |
| 主词库、核心内容、义项/短语、话题索引 | 同 v1.67 | 本项目原创；话题规则启发式 | 保持 v1.67 基线，计数不变 |
| 词频画像 | `zipf`、`data/own_corpus/**` | `CiJie-Original-Frequency-1.4`：公版 Project Gutenberg 文本（977 本，未分发）+ 65 篇原创语料 | 无 wordfreq；公版文本有时代偏差 |
| IPA | 主词库 `ipa` 字段 | CMUdict 14,609 + 拼写变体 37 + Misaki 1,055 + 本项目手工校订 52 | 按用户决定暂不作完全自有版权阻塞项；保留致谢与许可复核 |
| 外部效标 | `reports/v1.17/external_aoa_validation.json` | Wang & Chen (2020), CC BY 4.0，仅聚合统计 | 保留引用；可商用 |

## 2. 自有版权与 AI 辅助的边界

- **原创表达**：释义、例句、中文译文、用法提示、义项/短语解释、短文/对话、题目与解析由本项目设计、生成与整理；不复制教材单元标题、目录顺序、课文、例题、阅读理解材料或教材专属角色名。
- **不声称“纯人类从零手写”**：当前数据主要由 AI 辅助生成并经规则审计（`synthetic=true / human_review=false`）。著作权法上的作者身份、独创性判断与 AI 生成内容可登记性，需由执业律师/代理机构按现行规则核查；本项目不提供法律结论。
- **不声称“绝对零风险”**：基础英语单词、常用搭配与交际句型属公有领域，但具体例句/译文仍需在商业上线前做抽审与侵权检索；IPA 仍有第三方许可边界。
- **不声称“真人验证已完成”**：500 条审校、1,000×120 压力测试均为 AI 模拟；真实真人双评、学生试测、伦理批准、预注册与监护人同意尚未发生。

## 3. 商用发布检查清单（建议）

- [ ] 保留 `LICENSE`、`LICENSE-CONTENT.md`、`NOTICE` 与第三方署名文本。
- [ ] 产品页面与数据接口保留 `review_status`、`ipa_source` 与“AI 辅助/参考分级”标识。
- [ ] 不把 500 条规则审校或 1,000×120 模拟测试宣传为真人数据。
- [ ] 儿童向内容上线前做真人教师抽审与当地未成年人合规评估。
- [ ] 正式校准前完成伦理批准、监护人同意、真人复核与预注册（见 `CALIBRATION_POLICY_v1.68.md`）。
- [ ] 高 stakes 分班/测评场景对低置信 GAI 词与自动辅助标注进行人工复核。

## 4. 第三方署名文本（可直接放入 About / 版权页）

```text
Pronunciation data includes conversions from the CMU Pronouncing Dictionary
(Carnegie Mellon University), build-time reference to the Misaki English
pronunciation lexicon (Apache-2.0), and original CiJie manual/rule
transcriptions. Frequency values are computed by CiJie's own profile from
public-domain Project Gutenberg texts (977 books, not redistributed) and 65
original CiJie corpus texts. External criterion: Wang & Chen (2020),
Frontiers in Psychology 11:554785, DOI 10.3389/fpsyg.2020.554785 (CC BY 4.0;
aggregate statistics only). AI-assisted content and simulated reviews are
labeled synthetic=true / human_review=false.
```

## 5. 版本

- v1.68.0，2026-12-26；与 `NOTICE`、`LICENSE-CONTENT.md`、`docs/legal/IP_COMPLIANCE_PACK_v1.68.md` 配套阅读。