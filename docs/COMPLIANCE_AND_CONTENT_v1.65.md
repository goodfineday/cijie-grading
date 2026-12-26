# 词阶 CiJie v1.65 合规与内容权属手册

> 版本：1.65.0　日期：2026-12-26　适用：`词阶 CiJie` 词库、原创内容、数据契约与学习包
> 性质：项目方自检与对外说明手册，**不是律师意见**；不宣称绝对零法律风险，也不宣称“已完全确权”。

## 1. 权属与来源总览

| 资产 | 来源与生成方式 | 许可/声明 | 当前状态 |
|---|---|---|---|
| CGF-1.4 分级算法、GAI-1.2 学段层 | 本项目独立设计、公式与规则公开可审计 | 代码 MIT（见 `LICENSE`） | 原创 |
| 主词库 15,753 词（词头/难度/学段/主题） | 本项目自建；词频为自有画像 `CiJie-Original-Frequency-1.4`（公版+自有语料） | `CiJie-Original-Content-1.0` | 原创 |
| 核心释义 + 原创英文例句 + 中文译文 | 15,753 条；AI 辅助原创撰写、规则审计、历史错误定点修复 | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 原创，待真人终审 |
| 义项 1,371 + 短语 1,775 = 3,146 条及中文译文 | 本项目 AI 辅助原创，v1.65 新增 41 义项 + 60 短语，全部含唯一译文 | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 原创，待真人终审 |
| 用法易错层 2,135 条 / 1,903 词 | 本项目 AI 辅助原创，v1.65 新增 260 条 G6/G7 学术用法并全量校验 | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 原创，待真人终审 |
| 话题索引 8,829 行 / 8,412 词 | 本项目自拟 18 个原创话题 + 自有释义线索 + v1.65 精度覆盖 | `CiJie-Original-Content-1.0` | 原创，规则式归类 |
| 分级短文/对话/听力 49 篇（G1–G7 每学段 7 篇）+ 中文译文 | 本项目独立创作虚构场景 | `CiJie-Original-Content-1.0`；`synthetic=true / human_review=false` | 原创 |
| 国际音标 IPA | 构建期参考 CMUdict（BSD 风格许可）与 Misaki（Apache-2.0）并叠加本项目规则/人工校订 | 按用户决定：v1.65 **暂不把 IPA 完全自有版权作为阻塞项** | 见 §3 |
| 数据契约、学习包、SDK、导出器 | 本项目代码生成 | 代码 MIT；数据 `CiJie-Original-Content-1.0` | 原创 |
| 法律与合规材料包（v1.65） | 本项目起草，AI 辅助整理 | 文档许可；不构成法律意见 | 草稿，未提交/未生效 |

详细逐条来源见 `data/cijie_core_provenance.tsv`（15,753 行）、`docs/PROVENANCE.md` 与 `docs/legal/`。

## 2. 原创红线自查（v1.65）

- 未复制任何教材单元标题、目录编排、课文原文、例题、习题、阅读理解材料或教材专属角色名；
- 未标注“配套教材”“同步教材”“教材版”等误导性字样；全部例句、对话、短文、题目、角色与情节为独立原创；
- 未引入 external machine translation API；中文译文由本项目 AI 原创撰写并逐条规则校验；
- 未复制任何商业词典释义、例句或词表；通用基础词汇与交际句型属公有领域；
- 未引入新的第三方许可数据源；词频画像完全由本项目脚本对公版语料与原创语料统计生成；
- v1.65 新增的源批次（`sources/v1.64/`、`sources/v1.65/`）均由本项目生成；
- AI 生成内容如实标注 `synthetic=true / human_review=false`，不冒充真人教师、学生或律师意见；话题与语义金标准同样标注 `ai_simulated_teacher`。

## 3. IPA 与第三方依赖说明

- 按用户 2026-12-25/26 明确决定：**暂时不用考虑 IPA 完全版权风险**，因此 v1.65 不将 IPA 重构为完全自有作为交付阻塞；
- 默认词库 IPA 100% 覆盖：`cmudict_ipa` 14,609 + `cmudict_spelling_variant` 37 + `misaki_lexicon_ipa` 1,055 + `cijie_manual_ipa` 52；CMUdict 为 BSD 风格许可，Misaki 为 Apache-2.0；项目方仍应在正式出版或融资前请专业律师评估署名与 NOTICE 合规；
- `data/cijie_lexicon_clean.tsv` 不含第三方音标字符串，仅用于稳健性对照，不作为主交付。

## 4. 审校与证据状态（必须如实披露）

- **已完成（AI 模拟/规则）**：
  - v1.65 AI 模拟教师逐条留痕 **21,083 条**（核心 15,753 / 用法 2,135 / 义项短语 3,146 / 短文 49），全部 `pass_rubric`；台账见 `reports/v1.18/content_review_ledger_v165.tsv`，汇总见 `reports/v1.18/content_review_summary_v165.json`；
  - 语义金标准 42 条均分 4.982（3 条非满分已记录）；话题金标准 98 条样本内三项 100%（非全库精确率）；分级短文 49 篇审计 `passed=true`；
  - 独立留出探针：primary_core 100%、junior_core **65.0%**、senior_core 98.06%、cet4_core/cet6_core 100%；由 AI 辅助挑选，`used_for_selection=false`。
- **未完成**：真人教师逐条终审、真实学生试测、独立外部效度复现、律师正式意见、软件著作权登记、作品自愿登记、商标检索/注册、可信时间戳/公证、DOI 注册、在线产品伦理审查与真实监护人同意；
- **不得宣称**：不能宣称“已完成真人审校”“经真实学生验证”“完全零法律风险”“已完全确权”“官方课标词表”“初中覆盖 100%”；
- 真人研究流程见 `docs/HUMAN_PILOT_PROTOCOL_v1.64.md` 与 `docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md`；在完成前，对外材料应统一注明“AI 辅助原创 + 规则审计，待真人终审”。

## 5. 商业化前建议动作（按优先级）

1. **版权存证**：用 `python scripts/build_ip_manifest_v165.py` 对当前提交重新生成 `reports/v1.18/ip_asset_manifest_v165.tsv`，打包源码/数据/文档后做可信时间戳或公证保管；
2. **律师尽调**：携 `docs/legal/LAWYER_REVIEW_BRIEF_v1.65.md` 重点确认 AI 辅助内容的可版权性、人类贡献与独创性、MIT 与内容许可边界、IPA 许可、未成年人数据合规；
3. **软件著作权**：按 `docs/legal/SOFTWARE_COPYRIGHT_DRAFT_v1.65.md` 补充权利人信息、源程序节选与说明书后提交登记；
4. **商标**：按 `docs/legal/TRADEMARK_AND_BRAND_NOTES_v1.65.md` 先做近似检索，再评估第 9 / 41 / 42 / 16 / 35 类申请；
5. **真人审校**：按学段分层抽样（覆盖 G6/G7 新增 260 条用法、101 条义项短语与 14 篇新短文；对 `junior_core` 65.0% 短板做专项复核），由至少 2 名教师独立双评并报告一致性；
6. **上线合规**：若上线小程序/App，按 `docs/legal/PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md` 完成隐私政策、监护人单独同意、数据最小化与删除机制，再开展真实学生试测。

## 6. 结论

v1.65 在“完全自有内容、可复现、可审计”上继续前进：用法/义项短语/短文/话题进一步扩容与纠错，新增独立留出探针、AI 模拟金标准与成体系的法律权属草稿材料；同时如实承认 `junior_core` 65.0% 的短板与所有未完成的真人/法律事项。**本手册不构成法律意见，也不替代真人审校与正式知识产权登记；项目方不宣称绝对零法律风险。**