# 词阶 CiJie 真人审校工具包使用说明（v1.68）

> 当前提供的 500 行工作表是**空白真人采集工具**，不预填分数，避免 AI 模拟评分锚定真人。仓库中**尚无任何真人填写数据**。

## 1. 文件

| 文件 | 用途 |
|---|---|
| `reports/v1.18/human_review_worksheet_v168.tsv` | 500 行空白工作表（UTF-8 BOM，TSV） |
| `reports/v1.18/human_review_kit_v168.json` | 工具包元数据与抽样构成 |
| `scripts/make_human_review_kit_v168.py` | 重新生成空白工作表 |
| `scripts/analyze_human_review_v168.py` | 汇总两位真人教师评分并计算一致性 |

## 2. 抽样构成

- 总 500 条：core 147（每学段 21）/ usage 140（每学段 20）/ sense 61 / phrase 61 / passage 91（每学段 13）。
- 每条含 `item_id`、`item_type`、`source_id`、`grade_band`、`text_en`、`text_zh`、`meta`。
- 样本固定种子从 v1.68 全量数据抽取，可复现。

## 3. 评分步骤

1. 每位教师复制一份工作表，命名为 `rater_<姓名或代号>.tsv`。
2. 独立填写：
   - `human_rater_id`：教师代号（必填，用于校验同一表只属一位教师）；
   - `human_accuracy_1_5`：语义/事实准确；
   - `human_naturalness_1_5`：英文自然度；
   - `human_age_fit_1_5`：与标注学段的适龄性；
   - `human_translation_1_5`：中文译文准确自然；
   - `human_comment`：可选修改建议；
   - `human_review_date`：日期。
3. 不看 `reports/v1.18/ai_human_sim_review_v168.json` 或另一位教师的表。
4. 汇总：
   ```powershell
   python scripts/analyze_human_review_v168.py rater_A.tsv rater_B.tsv
   ```
   输出 `reports/v1.18/human_review_summary_v168.json`；空白、缺列、非 1–5 整数、缺少 rater_id 或一表多人会被拒绝。

## 4. 记录与隐私

- 不收集教师身份证号、手机号等不必要个人信息；使用代号即可。
- 教师可拒绝任何条目；退出不影响工作评价。
- 若后续用于研究/发表，遵循 `docs/PILOT_PROTOCOL_v1.68.md` 与伦理要求。

## 5. 当前状态

- 空白表已生成，真人数据为空。
- AI 模拟规则审校结果另存于 `ai_human_sim_review_v168.json`，`synthetic=true / human_review=false`，禁止填入真人表冒充。