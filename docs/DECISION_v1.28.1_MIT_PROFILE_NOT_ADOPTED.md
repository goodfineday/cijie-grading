# 决策记录：不采用 MIT FrequencyWords 词频 profile（v1.28.1）

- **日期**：2026-12-23
- **决策人**：项目所有者（用户）
- **状态**：生效

## 决策

不采用 v1.28.0 评估的 MIT FrequencyWords 干净词频 profile，**不切换默认词库**，并从仓库移出该 profile 的派生数据文件（`data/cijie_lexicon_mit.tsv`、`data/external/frequencywords_en_zipf.tsv`）。

## 理由

1. 项目要求**不引入任何新增第三方数据许可风险**。MIT 为 FrequencyWords 仓库声明许可，但其上游数据（OpenSubtitles 派生）的最终法律意见未经律师确认。
2. 默认词库 `data/cijie_lexicon.tsv` 保持不变，避免 3,549 词学段变动与核心内容标签迁移风险。
3. 后续如需摆脱 wordfreq，优先探索**公共领域语料（如 Project Gutenberg 等版权到期文本）+ 自有原创语料**的自有计算路线，或取得书面法律意见后再评估第三方许可数据。

## 撤回范围

- 移出仓库：`data/cijie_lexicon_mit.tsv`、`data/external/frequencywords_en_zipf.tsv`
- 报告 verdict：`reports/v1.18/mit_frequency_profile_v128.json` 改为 `not_adopted_license_concern_withdrawn`
- 文档 `docs/MIT_FREQUENCY_PROFILE_v1.28.md` 加注“不采用”，仅保留为评估与审计记录
- 评估脚本与报告保留（不含第三方数据），供审计复现

## 当前状态（诚实说明）

- 默认词库与 v1.27/v1.28.0 一致，**未切换**；wordfreq 派生频率值的许可复核问题仍然存在，本次决策未新增风险，也未消除既有风险。
- 本决策不构成法律意见；正式商用前建议律师确认许可。
