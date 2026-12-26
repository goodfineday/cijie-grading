# 词阶 CiJie v1.67.0 真人审校工具包

本工具包用于把当前“AI 模拟审校”升级为“真人教师双盲审校”。目前只生成了空白工作表与汇总脚本，**尚未采集任何真人数据**。

## 1. 文件

| 文件 | 用途 |
|---|---|
| `reports/v1.18/human_review_worksheet_v167.tsv` | 80 条 v1.67 增量样本工作表，评分列与评语列留空 |
| `scripts/make_human_review_kit_v167.py` | 从固定种子样本重新生成空白工作表 |
| `scripts/analyze_human_review_v167.py` | 校验两位真人填写完整性并计算一致率、普通/加权 kappa、PABAK |
| `reports/v1.18/human_review_kit_v167.json` | 工作表元数据与填写说明 |

样本构成：usage 30、sense 15、phrase 15、passage 14、core 回归 6；与 `data/cijie_semantic_gold_v167.tsv` 同一抽样，便于后续对比 AI 模拟与真人评分，但不得把 AI 分数作为真人参考。

v1.66 的 120 条完整样本工作表（`reports/v1.18/human_review_worksheet_v166.tsv`）继续保留；建议第一阶段先完成 v1.66 的 120 条，再用本 80 条覆盖 v1.67 新增内容，两套表格分开汇总，不混写。

## 2. 审校流程（建议 2 位独立教师 + 1 位仲裁）

1. 招募至少 2 位小学/初中/高中英语教师，签署知情同意与保密声明（如用于研究或产品宣传）；不收集学生个人信息。
2. 每位教师各自填写一份 TSV：
   - `reviewer_id`：匿名编号（如 T01、T02），不要填真实姓名；
   - `review_date`：YYYY-MM-DD；
   - `accuracy_1_5`（语义准确）、`naturalness_1_5`（英文自然）、`age_fit_1_5`（学段适龄）、`translation_1_5`（中文译文）为 1–5 整数；
   - `overall_pass`：`true` / `false`；
   - `comment`：具体问题与修改建议。
3. 两位教师**独立完成、不得互看结果、不得查看 AI 评分**；完成后交给项目方。
4. 运行汇总（v1.67 工作表）：

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'; Set-Location 'F:\词汇分级'
python scripts/analyze_human_review_v167.py T01.tsv T02.tsv
```

5. 对分歧 ≥2 分或 `overall_pass` 不一致的条目，由第三位仲裁者复核并记录；修改内容后重新跑 `quality_audit_v167.py` 与相关审计。

## 3. 填写约束

- 不允许留空评分列；脚本会拒绝空白或不完整文件。
- 评分只能为 1–5 整数，超出范围会报错。
- 若样本量或分层需调整，修改生成脚本的种子/配额后重新生成，不要手工挑几条“好看”的样本。
- 真人审校结果单独保存在 `reports/v1.18/human_review_summary_v167.json`，`reviewer_type=human_teacher`、`synthetic=false`、`human_review=true`，不得与 AI 模拟金标准混写。

## 4. 预算与排期建议

- 80 条 × 4 维度 ≈ 每位教师 40–60 分钟；v1.66 的 120 条约 60–90 分钟，建议按学段拆成 2–3 次完成，避免疲劳。
- 第一阶段先做 80–200 条双评，目标是得到首批真人信度与问题清单；第二阶段再扩展到 300–500 条覆盖冷僻/多义/低学段内容。
- 真人数据回收后，优先修复 `overall_pass=false` 或任一维度 ≤3 的条目，再决定是否调整分级/选题策略。
- 真实学生试测另行使用 `pilot` 模块与匿名作答协议；本轮 `validity_study_v167` 是模拟自检，不能替代真实试点。
- 本工具包不替代律师对 AI 辅助内容可版权性的评估。