# 词阶 CiJie v1.67.0 版权、许可与内容合规说明

更新日期：2026-12-26
适用范围：v1.67.0 数据包、源码包、学习包与随附文档。
声明：本文是项目内部合规自查与证据说明，不是法律意见书；任何商业发布前建议由执业律师复核。

## 1. 权利归属与许可

- **代码/算法**：本项目原创 CGF-1.4 分级算法、GAI-1.2 学段对齐层、心理测量与导出脚本、效度模拟管线；按仓库根 `LICENSE` 所述许可发布。
- **原创内容**：15,753 条核心释义/例句/中文译文、2,535 条用法易错提示、1,452 条义项、1,843 条短语、77 篇分级短文、话题索引规则与短文题目均为本项目 AI 辅助原创或人工编写，按 `LICENSE-CONTENT.md` 管理。
- **文档**：按 `LICENSE-DOCS.md` 管理。
- **第三方**：外部公开数据源、许可与用途逐项记录在 `docs/PROVENANCE_v1.67.md` 与 `data/cijie_provenance.tsv`；不使用 wordfreq、不接入外部机翻接口、不复制教材单元标题/目录/课文/例题/角色名。

## 2. 内容来源分层

| 内容层 | 规模 | 产生方式 | 证据字段 |
|---|---:|---|---|
| 分级词库 | 15,753 词 | 自建词频画像 + 原创 CGF/GAI 规则 + AI 辅助校准 | `data/cijie_provenance.tsv` |
| 核心释义/例句/中文译文 | 15,753 条 | 项目原创；v1.67 保持冻结 | `data/cijie_core_content.tsv` |
| 用法易错层 | 2,535 条 / 2,303 词 | v1.52–v1.67 分批次原创；v1.67 新增 200 条，修正 1 条例句重复 | `sources/v1.67/usage_new_01..04.txt`、`scripts/export_usage_v167.py` |
| 义项/短语 | 3,295 条（1,452 + 1,843） | 项目原创 + AI 辅助；v1.67 新增 40 义项 + 净增 39 短语 | `src/cijie/senses_phrases_v167.py` |
| 分级短文 | 77 篇 | 项目原创；v1.67 新增 14 篇 | `src/cijie/passages_v167.py`、`passage_quality_v167.json` |
| 话题索引 | 9,166 行 / 8,744 词 | 项目规则 + v1.67 第三轮高精度补标 331 词 | `src/cijie/curriculum_topics_v167.py`、`data/cijie_word_topics.tsv` |
| AI 模拟审校 | 21,660 条 | 规则 + AI 模拟教师，逐条留痕 | `reports/v1.18/content_review_ledger_v167.tsv`，`synthetic=true`、`human_review=false` |
| 增量语义金标准 | 80 条 | 两位 AI 模拟评分员独立双评 + 保守共识 | `data/cijie_semantic_gold_v167.tsv`、`semantic_audit_v167.json` |
| 效度自检数据 | 300 模拟学生 × 100 词 | AI 模拟作答（`synthetic_demo`） | `validity_study_v167.json`，`human_data=false`、`real_evidence=false` |

## 3. AI 辅助创作披露

- 所有 AI 生成/辅助内容均标注 `synthetic=true`、`human_review=false`；未冒充真人教师、真人学生或真人评审。
- v1.67 未使用外部机器翻译 API；中文译文由项目内 AI 生成并经受规则审计与 AI 模拟抽检。AI 生成内容的版权可保护性在不同法域存在不确定性，商业发布前应取得律师意见。
- 新增“真人审校工具包”（`docs/HUMAN_REVIEW_KIT_v1.67.md`、`reports/v1.18/human_review_worksheet_v167.tsv`）用于后续采集真人双盲评分；目前工作表为空，**不构成真人数据**。
- 新增效度分析代码与 AI 模拟学生自检（2PL、α、分半、MH-DIF）只用于工程验证，不得在宣传中表述为“真实学生试测通过”“真实 DIF 检验”或“真人信度”。

## 4. IPA 与第三方许可边界

- 词库逐词带 IPA；按用户 2026-12-25 决定，本轮暂不将“IPA 完全自有版权”作为阻塞项：当前 IPA 来源为 CMUdict、拼写变体、Misaki 及本项目手工/规则校订，逐词来源保留在词库字段与 `docs/PROVENANCE_v1.67.md`。
- CMUdict、Misaki 等第三方许可与署名要求按原许可执行；如未来要求全链路自有，可切换到 clean-room 敏感性版本，但该版本不作为学习词表。
- 不使用教材原文、教材单元标题/目录顺序、例题、阅读理解材料或教材专属角色名；不标注“配套/同步教材”。
- 分级与选题贴合中国学段（G1–G7 / 11 档预设）依据的是自建话题体系与学段配额，不是任何教材的单元编排或官方课标词表。

## 5. 未成年人合规

- 本数据包本身不收集任何未成年人个人信息；不包含登录、支付或联网上报逻辑。
- 若接入小程序/学习产品，涉及未成年人个人信息时应按 `docs/legal/PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md`、`PARENT_GUARDIAN_CONSENT_v1.65.md` 落实监护人同意、最小必要、本地优先与删除机制。
- 内容侧：短文与例句避免暴力、恐怖、成人化场景；AI 模拟双评对 G7 两篇篇幅偏长的新增短文标注适龄性 4 分并保留为教师提示；v1.66 已保留 `ostler`、`morgue`、`casino`、`federally` 适龄提示，不作为必学扩展。

## 6. 存证与登记材料

- 资产哈希清单：`reports/v1.18/ip_asset_manifest_v167.tsv` / `.json`（核心数据、完整源码/脚本、来源批次、测试、文档、顶层许可与元数据文件，SHA-256；最终文件数与组合摘要以 JSON 为准）。
- 登记准备包：`docs/legal/REGISTRATION_MATERIALS_v1.67.md`（软著申请表草稿、作品登记样本建议、商标类别建议、时间戳/公证流程、未成年人合规清单、提交前确认项）。
- 作者与 AI 辅助记录：`docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md`。
- 律师尽调简报：`docs/legal/LAWYER_REVIEW_BRIEF_v1.67.md`；合规自查：`docs/legal/IP_COMPLIANCE_PACK_v1.67.md`。
- 存证归档包：`dist/cijie-1.67.0-evidence-pack.zip`（含审计报告、金标准、审校留痕、IP 清单、法律文档草稿；构建产物以发布记录为准）。
- **尚未完成/未提交**：软件著作权登记、作品自愿登记、商标注册、可信时间戳/公证、律师法律意见书、真人教师双评、真实学生试测与真实 IRT/DIF。以上均未提交、未生效，也不得在宣传中声称已完成。

## 7. 结论

v1.67.0 继续沿“完全自有/可控来源”方向推进：用法层高频覆盖抬升至 92.00%、义项短语净增 79 条、短文扩至 77 篇、话题索引升至 55.51%，并补齐 2PL/信度/DIF 工具链与登记准备包；同时明确保留全部模拟数据边界。法律上的最终权属、AI 内容可版权性与第三方许可边界仍需专业律师确认，本说明不构成“零风险”保证。