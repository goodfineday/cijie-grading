# 合规、来源与内容边界（v1.56）

> 版本：`1.56.0`；日期：2026-12-25。本文说明 v1.56 新增的 SDK、本地 API、Pilot Kit 与规则预检审校队列的来源、许可、隐私与**诚实边界**。本文不是律师意见，也不构成对绝对零法律风险的承诺。

## 1. 一句话结论

v1.56 是**代码与工具层增量**：新增 `sdk.py`、`api_server.py`、`pilot.py`、`efficacy.py`、`cli.py` 子命令与 `content_review_queue_v156.py`；**没有新增任何第三方词频、语料、词典、词表、图片或音标数据**，**没有修改词库、核心释义/例句、义项/短语、用法或 `review_status`**。代码为 MIT，原创内容仍按 `LICENSE-CONTENT.md` 的 CiJie Original Content License 1.0；第三方 IPA 与外部效标仍按 `NOTICE` 与 `docs/PROVENANCE.md` 声明。

## 2. 新增内容与来源台账

| 资产 | 路径 | 来源/生成方式 | 许可/边界 |
|---|---|---|---|
| 高层 SDK | `src/cijie/sdk.py` | 本项目原创 Python 代码；读取既有词库与内容层 | MIT；不新增数据 |
| 本地 HTTP API | `src/cijie/api_server.py` | 本项目原创，仅标准库 | MIT；默认本地监听，无鉴权，不面向公网 |
| Pilot Kit | `src/cijie/pilot.py` | 本项目原创；抽样只读既有词库 | MIT；输出为空白模板，`contains_real_data=false` |
| 真实效度分析 | `src/cijie/efficacy.py` | 从 v1.55 `scripts/real_efficacy_v155.py` 提炼，行为保持一致 | MIT；真实队列必须 `--attest-real` |
| CLI 扩展 | `src/cijie/cli.py` | 本项目原创 | MIT |
| 规则预检队列 | `scripts/content_review_queue_v156.py` → `reports/v1.18/content_review_queue_v156.tsv`、`content_review_summary_v156.json`、`docs/CONTENT_REVIEW_QUEUE_v1.56.md` | 本项目原创确定性规则，对词频前 3,000 词做预检 | 仅规则预检；`synthetic=true / human_review=false / reviewed_count=0`；不改变词库与内容 |
| 演示词表报告 | `docs/DEMO_WORDLIST_REPORT_v1.56.md`、`reports/v1.18/demo_wordlist_v156.json` | 用 30 个常见词调用本项目 SDK 生成 | 演示用；词表由维护者临时选取，不是任何教材单元词表 |
| 数据契约 | `dist_data/cijie-1.56.0/` | 由既有数据用 `export_data_contract_v140.py` 与 `export_stage_packs_v154.py` 重建 | 数据内容与 v1.55 一致；仅版本号与 manifest 更新 |

**没有引入**：wordfreq、eSpeak NG、任何新词典/词表/教材文本/试题/第三方 API/第三方语料；没有新增 IPA 来源；没有新增 AI 生成的核心内容。

## 3. AI 辅助与真人审校状态

- 现有 15,753 词主词库：`review_status=auto_assisted_unreviewed`；核心内容 13,907 条、义项/短语 3,046 条、用法 758 条沿用既有来源台账与 `synthetic=true / human_review=false` 标记。
- v1.56 新增规则预检队列：对 3,000 条高频词生成风险分与标记，高风险 33 条、中风险 371 条、低风险 2,596 条；**没有真人审校**，`reviewed_count=0`，`human_decision / corrected_* / reviewer_notes / reviewed_by / reviewed_at` 等列留空，等待真人复核。
- 规则预检**不是** AI 模拟真人，更不是真人；它只按确定性规则给人工排序。其标记与分值不写回词库，也不改变 `review_status`。
- 评分模型输出的 AI 模拟教师/学生结果（如 v1.52 的 ΔR²=0.0439）继续只作为**合成诊断**，不构成真实效度证据。

## 4. 隐私与数据保护（API 与 Pilot Kit）

1. **最小字段**：作答采集只接受 `participant_id, item_id, correct, group, grade`；额外字段（例如 `name`）整条拒绝。
2. **拒绝 PII**：`participant_id` 必须为 3–64 位不透明 ID；拒绝邮箱与疑似手机号；`group/grade` 只接受 1–32 位粗粒度代码；不接受自由文本、录音、IP、设备指纹。
3. **本地存储**：原始 CSV 只写入 `--data-dir` 指定的本地目录；API 默认不输出访问日志；摘要端点只返回聚合计数。
4. **去重与限额**：同一 `(participant_id, item_id)` 只保留首次；请求体 2 MB、单词 2,000、记录 2,000 上限，降低滥用与意外大请求风险。
5. **不面向公网**：默认绑定 `127.0.0.1`，无鉴权、无内置 HTTPS/限流；公网或跨设备部署必须由部署方加反向代理、HTTPS、鉴权与限流，并遵守当地个人信息保护法规。
6. **真实采集前**：必须完成知情同意、监护人或学校同意、预注册与匿名映射管理；原始日志不得提交 Git 或公开网盘。详见 `docs/PILOT_KIT_v1.56.md` 与 `docs/REAL_VALIDATION_PLAYBOOK.md`。

## 5. 版权与许可边界

- **代码**：MIT（见 `LICENSE`）。
- **原创文档/词库/内容/学习包**：CiJie Original Content License 1.0（见 `LICENSE-CONTENT.md`）；允许含商业用途的使用，须署名，具体以文件正文为准。
- **IPA**：主词库 IPA 100% 覆盖，来源 CMUdict 14,494 / Misaki 1,055 / CiJie manual revisions 204；按用户当前决策**暂不追求 IPA 完全自有版权**，但每个词必须带标准 IPA；本项目不宣称 IPA 为完全原创或零风险。
- **外部效标**：Wang & Chen (2020) L2 年龄习得常模（CC BY 4.0），只使用聚合统计，不复制原始表。
- **词频**：CiJie-Original-Frequency-1.4，仅用公版 Project Gutenberg 文本与项目原创语料；不使用 wordfreq 或任何第三方频率表。
- **第三方名称**：文中提及的教材、考试、机构名称仅作量级参照或事实说明，不意味着关联、授权或配套；11 档预设**不是官方课标词表**，项目不使用“配套/同步教材”等表述。

## 6. 诚实边界与未完成项

- 仍**没有真实学生数据**；`sample_adequacy=insufficient` 时不得宣称效度成立，`synthetic_demo` 仅用于工具自检。
- 仍**没有真人教师双评**、律师意见、软件著作权登记、商标注册或 Zenodo DOI；`.zenodo.json` 只是归档元数据草稿。
- 规则预检队列仅覆盖词频前 3,000 词，不等于全库审校；核心内容中可能仍有表述、难度或适龄性问题，需真人复核。
- CJI 是相对排序指标，GAI 低置信约 35.8%，G2−G3 均值差置信区间跨 0，G7 核心覆盖 66.36%；这些既有局限在 v1.56 未改变。
- 本地 API 没有鉴权与限流，不能直接暴露公网；SDK/API 不处理语义消歧与句法复杂度。
- 本项目**不宣称绝对零法律风险**；正式商用前建议由律师复核许可、商标、隐私与内容合规。

## 7. 复核清单（v1.56）

- [x] 新代码未引入第三方运行依赖（仅标准库 + 既有项目依赖）。
- [x] 未修改词库、核心内容、义项/短语、用法文件与 `review_status`。
- [x] 规则预检产物明确标记 `synthetic=true / human_review=false / reviewed_count=0`。
- [x] Pilot Kit 明确 `contains_real_data=false`；真实队列必须 `--attest-real`。
- [x] API 作答字段白名单、PII 拒绝、去重、限额与默认本地绑定已由 `tests/test_v57.py` 覆盖。
- [x] 版本号在包、`CITATION.cff`、`.zenodo.json`、manifest 与 README 当前状态中一致为 `1.56.0`。
- [ ] 真人复核规则预检队列高风险条目（33 条）。
- [ ] 真实学生试测、真人教师双评、律师复核、软著、商标与 DOI（均待外部资源/真实数据）。