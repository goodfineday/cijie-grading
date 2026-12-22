# 词阶 CiJie 来源台账与商业合规说明

> 结论先行：**原创算法、选词、标注、学段配额与学习资料模板归作者所有，采用可商用的 CiJie Original Content License 1.0；商业小程序可以使用。** 但第三方工具生成的音标、词频和未复核标注仍需按本页逐项确认，不能把“算法原创”误当成“所有字段已经法律审查”。

## 1. 来源矩阵

| 内容 | 位置/字段 | 来源 | 许可/状态 | 商业使用提示 |
|---|---|---|---|---|
| 六维算法、GAI、CGM 模板 | `src/cijie/**`、`docs/**` | 本项目原创 | 代码 MIT；文档 `CiJie-Original-Content-1.0` | 可商用；保留版权与署名 |
| 选词与词库编排 | `data/lexicon_src/**`、`data/cijie_lexicon.tsv` | 本项目原创候选与整理 | `CiJie-Original-Content-1.0` | 可商用；不复制教材/词典/考纲词表 |
| 锚点/留出集 | `data/anchor_lexicon.tsv`、`data/holdout_lexicon.tsv` | 本项目原创 | `CiJie-Original-Content-1.0` | 可商用；建议保留引文 |
| 学段配额 G1–G7 | `grade_alignment.py` | 本项目原创默认配额 | `CiJie-Original-Content-1.0` | 是“建议配额”，不是官方大纲 |
| 学习资料模板 | `materials.py` 生成的词卡/练习纸/答案页 | 本项目原创 | `CiJie-Original-Content-1.0` | 可商用；不复制教材练习/课文 |
| CMUdict IPA | `ipa_source=cmudict_ipa` / `cmudict_spelling_variant` | CMU Pronouncing Dictionary（构建时经 `eng-to-ipa`） | CMUdict 通知条款；仓库不分发原始词典 | 保留 Carnegie Mellon University 致谢并复核当期条款 |
| eSpeak NG IPA | `ipa_source=espeak_ng_ipa`（1,104 词） | `piper-tts` 内置 eSpeak NG 音素化器（仅构建时） | eSpeak NG 为 GPL 系工具；仓库不分发其代码/语音数据，只保存音素串 | 商用发布前复核“工具输出”条款；建议逐步人工听审或替换高风险词 |
| wordfreq zipf | `zipf` 字段 | `wordfreq==3.1.1`（仅构建时读取数值） | Apache-2.0 上游条款；仓库不分发包与语料 | 保留通知并按上游条款复核 |
| 用户输入词表 | `cijie batch/grade-map/make-materials` 输入 | 用户提供 | 由用户自行确保权利 | 算法只计算，不改变输入权属 |

## 2. 为什么“词库可商用”不等于“可以不再复核”

- **许可层面**：原创内容已改为可商用许可，不再有 CC BY-NC-SA 的非商业限制；作者自己的小程序可直接使用。
- **事实层面**：15,000 词仍是 `auto_assisted_unreviewed`，312 个高阶词是 `curated_overrides_unreviewed`；1,104 个 eSpeak 音标是机器 G2P。许可是“授权”，不是“内容准确率保证”。
- **发布层面**：小程序/出版物面向用户时，建议把 `review_status` 与 `ipa_source` 留在后台/说明页；核心词表按 `review_queue.tsv` 做人工抽审，尤其是儿童启蒙内容。

## 3. 第三方署名文本（可直接放入 About / 版权页）

```text
Pronunciation data includes conversions from the CMU Pronouncing Dictionary
(Carnegie Mellon University). Frequency features were computed at build time
with wordfreq 3.1.1. A subset of IPA entries was generated at build time with
the eSpeak NG phonemizer via piper-tts. Third-party components remain under
their own licenses; no third-party source code or raw dictionary is bundled.
```

中文版：

```text
本产品的音标部分包含由 CMU Pronouncing Dictionary（卡内基梅隆大学）转写的结果；
词频特征在构建时使用 wordfreq 3.1.1 计算；部分音标在构建时由 piper-tts 内置的
eSpeak NG 音素化器生成。第三方组件仍受其各自许可约束，本产品不分发其源代码或原始词典。
```

## 4. 商业发布前检查清单

- [ ] 保留本仓库版权声明与署名「词阶 CiJie · goodfineday」；
- [ ] 在应用“关于/许可”页放置第 3 节第三方声明；
- [ ] 确认未把教材单元标题、目录、课文、例句、角色名或词典释义放进产品；
- [ ] 核心词表完成人工抽审，或明确标注“自动辅助/参考分级”；
- [ ] 上线前让律师核对 CMUdict、wordfreq、eSpeak NG 当期许可原文；
- [ ] 如使用用户自有词表，保留其来源与授权记录。

## 5. 工程审计命令

```powershell
$env:PYTHONPATH = "src"
python -m cijie license-audit data/cijie_lexicon.tsv
python -m cijie license-audit data/cijie_lexicon.tsv --json
```

输出会列出 `ipa_source`、`review_status`、`grade_counts`、警告和第三方声明。它是工程自查，不构成法律意见。

## 6. v1.15 新增内容与合成数据声明

- **原创核心内容种子**：`src/cijie/core_content.py`（157 个高频词中文释义与原创例句）与 `src/cijie/senses_phrases.py`（32 条多义项 + 30 条高频短语）由本项目独立撰写；导出文件为 `data/cijie_core_content.tsv`、`data/cijie_senses_phrases.tsv`。均适用 `CiJie-Original-Content-1.0`。
- **AI 模拟预验证数据**：`reports/v1.15/ai_teacher_ratings.csv`、`ai_student_responses.csv`、`ai_validation.json` 为合成数据（`synthetic_ai_validation`、`external_validity=false`），不是真人教师/学生记录。它们可用于内部回归与流程自检，**不得**在宣传或论文中写成真实外部验证结果。
- **商用建议**：面向低龄发布时，可在资料生成命令中同时使用 `--exclude-flagged` 与 `--exclude-espeak`；这降低风险但不替代对第三方条款的最终核对与人工审校。