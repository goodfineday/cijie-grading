# v1.74 版权链与权属证据清单（Chain of Title）

> 本清单用于内部自查与提交登记/律师前的材料整理，不构成法律意见；“已完成”仅指工程留痕，不等于法律确权。

## 1. 资产构成

| 资产 | 位置 | 权属/来源 | 登记/存证状态 |
|---|---|---|---|
| 分级算法与源码 | `src/cijie/` | 项目方原创；AI 辅助编码 | 软著未提交 |
| 主词库与分级标签 | `data/cijie_lexicon.tsv` | 项目方原创词表与算法 | 作品登记未提交 |
| 原创核心释义/例句/译文 | `data/cijie_core_content.tsv`、`src/cijie/core_content.py` | 项目方原创；AI 辅助，规则校验 | 未登记 |
| 用法易错层 | `data/cijie_usage_notes.tsv` | 项目方原创；v1.74 新增 99 义项 + 170 短语（v1.72 新增 144 义项 + 242 短语；用法沿用 v1.71 的 284 条） | 未登记 |
| 义项/短语 | `data/cijie_senses_phrases.tsv`、`src/cijie/senses_phrases.py` | 项目方原创 | 未登记 |
| 分级短文 | `src/cijie/passages*.py` | 项目方原创虚构场景 | 未登记 |
| 话题索引 | `data/cijie_word_topics.tsv` | 项目方自拟 18 话题 | 未登记 |
| 教师产品包模板 | `src/cijie/teacher_pack.py` | 项目方原创模板；AI 辅助起草 | 未登记 |
| 全内容层来源台账 | `reports/v1.18/full_content_provenance_v174.tsv` | 项目方原创/AI 辅助；23,213 行 | 未登记 |
| 文档与报告 | `docs/`、`reports/` | 项目方原创 | 未登记 |
| IPA 音标 | `data/cijie_lexicon.tsv` | CMUdict / Misaki 等开放许可来源 + 人工校订 | 保留 NOTICE；不主张符号版权 |
| 词频画像 | `data/`、脚本 | 自建公版+原创语料 | 附来源说明 |

## 2. 创作时间线与版本证据

- 版本化源批次：`sources/v1.64/` 至 `sources/v1.74/`，每次扩充有明确来源与规则校验。
- 审校留痕：`reports/v1.18/content_review_ledger_v169.tsv`（AI 模拟，23,213 条，synthetic=true）。
- 真人复核材料：`reports/v1.18/human_review_worksheet_v169.tsv`（500 行空白，尚无真人填写）。
- 资产清单：`reports/v1.18/ip_asset_manifest_v169.tsv`（含文件 SHA-256；在发布构建后生成）。
- Git 提交历史（本地 + 远端）与 Release tag 构成版本时间线；建议再做可信时间戳/区块链存证。

## 3. AI 辅助记录要点

- 所有 AI 生成/模拟内容均标注 `synthetic=true / human_review=false`；不存在把 AI 评审写成真人评审的记录。
- AI 辅助参与：例句/译文起草、用法提示、短文起草、规则审校、模拟专家评审、代码辅助。
- 人工/确定性控制：项目方设定标准、筛选、定点覆盖（`content_overrides_v169.py`）、规则审计、版本发布。
- 建议保存：每次批次的提示模板、筛选规则、拒绝样本原因、修订前后对照。

## 4. 尚未完成（不得宣称已闭环）

- [ ] 软件著作权登记
- [ ] 作品登记/数据库汇编登记（视当地制度）
- [ ] “词阶 / CiJie”商标检索与注册
- [ ] 可信时间戳/存证
- [ ] 真人律师对 AI 辅助作者身份与许可的书面意见
- [ ] DOI / 学术预注册
- [ ] 真实试点伦理审批与监护人同意

## 5. 对外表述红线

- 可以说：“原创词库与学习材料”“自主研发分级算法”“版本化来源与审校记录”“模拟验证原型”。
- 不应说：“100% 原创零风险”“完全版权已确权”“教育部指定/官方词表”“配套/同步教材”“真人专家验证”“真实学生提分证据”。