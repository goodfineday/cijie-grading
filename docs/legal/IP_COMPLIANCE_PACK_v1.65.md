# 词阶 CiJie v1.65 知识产权与合规材料包

> 本材料包是**申请与尽调准备材料**，不是律师法律意见，也不代表已完成任何官方登记。  
> “完全自有版权”在本项目中是**来源设计与证据链目标**；AI 辅助生成内容能否受到著作权保护、以及保护范围，需由执业律师结合具体法域判断。

## 1. 本期已形成的材料

| 材料 | 路径 | 状态 |
|---|---|---|
| 核心资产 SHA-256 清单 | `reports/v1.18/ip_asset_manifest_v165.tsv` / `.json` | 已生成 |
| 律师尽调问题清单 | `docs/legal/LAWYER_REVIEW_BRIEF_v1.65.md` | 已生成 |
| 软著登记信息草稿 | `docs/legal/SOFTWARE_COPYRIGHT_DRAFT_v1.65.md` | 待提交 |
| 商标类别与品牌检索备忘录 | `docs/legal/TRADEMARK_AND_BRAND_NOTES_v1.65.md` | 待检索/申请 |
| 隐私政策与未成年人合规模板 | `docs/legal/PRIVACY_AND_MINOR_COMPLIANCE_TEMPLATE_v1.65.md` | 模板 |
| 真人试测家长知情同意书 | `docs/legal/PARENT_GUARDIAN_CONSENT_v1.65.md` | 模板 |
| AI 辅助创作与作者贡献记录 | `docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.65.md` | 已生成 |
| 内容许可与来源边界 | `LICENSE-CONTENT.md`、`NOTICE`、`docs/COMPLIANCE_AND_CONTENT_v1.64.md` | 已有 |

## 2. 权属来源结构

1. **算法与代码**：项目自研，仓库代码以 MIT License 发布；核心算法版本 CGF-1.4 / GAI-1.2，框架 CiJie-2.2。
2. **原创内容数据**：核心释义/例句/译文、用法提示、义项/短语、话题索引、分级短文等，均由本项目独立撰写或 AI 辅助原创生成，按 `CiJie-Original-Content-1.0` 管理；逐条来源字段明确标注 `ai_assisted`、`synthetic`、`human_review=false`。
3. **公版词频画像与自有语料**：使用 Project Gutenberg 公版文本与本项目原创短文，不引入 wordfreq 等第三方词频许可；详细来源见 `NOTICE` 与 `docs/PROVENANCE.md`。
4. **IPA 音标**：来自开放许可词表与人工校订（CMUdict、Misaki 等）；按用户 2026-12-25 决定，本期不作为发布阻塞项，但商用前仍应逐项核对 NOTICE 与许可条款。
5. **外部效标**：Wang & Chen (2020) 仅使用 CC BY 4.0 聚合统计，不复制原始条目；引用见 `CITATION.cff` 与效度报告。

## 3. 尚未完成、不能宣称已完成的事项

- [ ] 软件著作权登记（中国版权保护中心）
- [ ] 作品自愿登记（如适用）
- [ ] “词阶 / CiJie”商标检索与注册
- [ ] 可信时间戳或公证处存证
- [ ] 执业律师对 AI 辅助内容可版权性、贡献度与许可边界的书面意见
- [ ] 真实学生试测的监护人同意、伦理审查与数据合规落地

## 4. 建议办理顺序

1. 用本仓库 `main` 分支某一干净提交构建发布包，重新运行 `python scripts/build_ip_manifest_v165.py` 固化哈希。
2. 将源码、数据、文档与哈希清单打包，做可信时间戳或公证保管；保留 Git 提交记录与 Release 资产。
3. 携 `LAWYER_REVIEW_BRIEF_v1.65.md` 咨询知识产权律师，优先确认：AI 辅助内容的可版权性、数据编排的独创性、IPA 许可、MIT 与内容许可的分界。
4. 在律师确认后提交软著登记与商标申请。
5. 上线任何面向未成年人的产品前，先完成隐私政策、监护人同意、数据最小化与撤回机制，再进行真人试测。