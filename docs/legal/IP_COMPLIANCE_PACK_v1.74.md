# IP 合规材料包索引（v1.74）

版本：v1.74.0（2026-12-27）  
状态：**内部准备材料，未完成律师审阅，不是法律意见，也不构成法律意见**。当前未提交软著、未注册商标、未办理时间戳/公证、未取得 DOI；不宣称完全确权或绝对零风险。

## 1. 材料导航

| 主题 | 文件 |
|---|---|
| 权属与来源台账 | `docs/PROVENANCE_v1.74.md` |
| 合规与内容治理 | `docs/COMPLIANCE_AND_CONTENT_v1.74.md` |
| 法务总体清单 | `docs/legal/LAWYER_REVIEW_BRIEF_v1.74.md` |
| AI 模拟法务备忘录 | `docs/legal/AI_SIMULATED_COUNSEL_MEMO_v1.74.md` |
| 儿童数据 DPIA 模板 | `docs/legal/DPIA_AND_DATA_GOVERNANCE_v1.74.md` |
| 权属与证据链 | `docs/legal/CHAIN_OF_TITLE_AND_EVIDENCE_v1.74.md` |
| 商标与宣传筛查 | `docs/legal/TRADEMARK_AND_CLAIMS_SCREENING_v1.74.md` |
| 软著登记清单 | `docs/legal/REGISTRATION_MATERIALS_v1.74.md` |
| 试点同意模板 | `docs/legal/PILOT_CONSENT_TEMPLATES_v1.74.md` |
| AI 辅助与作者记录 | `docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.74.md` |
| 第三方声明 | `NOTICE`、`LICENSE`、`LICENSE-CONTENT.md`、`LICENSE-DOCS.md` |
| 资产指纹 | `reports/v1.18/ip_asset_manifest_v169.json` / `.tsv` |

## 2. 权利分层

- **代码**（`src/`、`scripts/`、`tests/`）：MIT。
- **原创内容与文档**：CiJie Original Content License 1.0；作者保留版权，允许含商业用途的使用与改编，须保留署名与声明；禁止把教材、词典、官方课标词表或第三方题库作为衍生输入。
- **主词库与原创语料**：自有 CGF-1.4 / GAI-1.2、原创释义/例句/译文/义项/短语/用法/短文/话题规则。
- **IPA**：按用户决定暂不作为完全自有版权阻塞项；来源为 CMUdict（BSD 风格）、Misaki（Apache-2.0）转换结果、52 条手工校订；不宣称 IPA 全部原创。
- **外部效标**：Wang & Chen (2020) 仅引用聚合统计。

## 3. 已完成 / 未完成

已完成：
- 版本化版权声明、NOTICE、逐条来源台账（`content_provenance` 15,753 行 + 全内容层 `full_content_provenance_v174` 23,213 行，未归因 0）。
- IP 资产清单与 combined sha256（`ip_asset_manifest_v174`）。
- v1.69 内容修复（`content_overrides_v169.py` 11 条）、v1.74 新增 40 个 G6 高中核心实词的 51 条义项与 80 条短语（全部配原创译文），新增跨 11 档预设缺口队列、全层 23,213 行来源台账；v1.71 新增 284 条用法（junior_core 缺口 224 条 + G6/G7 60 条）、66 条义项与 129 条净增短语、含打印讲义的教师产品包、11 档学段深度画像与 junior_core 缺口队列。
- 4 份 AI 辅助法务/治理文档与 5 份 v1.74 准备材料。

未完成：
- 执业律师审阅
- 软件著作权登记提交
- 商标检索与注册
- 时间戳/公证
- Zenodo DOI
- 真人教师审校与真实数据试点伦理审批

## 4. 风险提示（需律师确认）

1. **AI 辅助内容的可版权性与作者身份**：不同法域对纯 AI 生成内容的保护标准不同；项目以作者主导的选编、结构化、改写、规则校验与代码表达为核心，需律师评估可主张范围。
2. **IPA 第三方许可**：CMUdict 与 Misaki 的再分发/署名条款需在 NOTICE 中持续保留；若未来商业发行要求更严格，可考虑逐步替换为自研 G2P 或人工校订。
3. **商标与品牌名**：“词阶 / CiJie”需做近似检索；本版**未检索、未注册**。
4. **宣传用语**：不得使用“官方课标”“配套教材”“真人验证”“零风险”等表述；详见 `TRADEMARK_AND_CLAIMS_SCREENING_v1.74.md`。
5. **未成年人数据**：当前无真实数据；未来试点前须完成伦理、监护同意、DPIA 与律师审阅。

## 5. 结论

v1.74 的 IP 材料包已覆盖来源、许可、登记准备与宣传红线，但仍是**未完成外部确认**的内部合规准备；在律师审阅与登记完成前，不对外宣称“完全确权”或“绝对零法律风险”。