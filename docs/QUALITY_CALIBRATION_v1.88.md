# 词阶 CiJie v1.88.0 AI 模拟评审提示校准

- 来源：`reports/v1.18/review_calibration_v187.json` 中 33 条 v1.86 AI 模拟 `revise_hint`。
- v1.87 分类：26 条 `likely_false_positive` + 7 条 `needs_human_spotcheck`。
- v1.88 确定性复核：33 条全部为 `likely_false_positive`，`needs_human_spotcheck 0 条`（无待抽检）。
- 规则改进：
  1. **引号/括号句末标点**：剥离末尾引号、括号、书名号后再判断 `. ! ? …`，4 条引语不再误报；
  2. **子串/连字符误报**：按整词边界计数，`how/wind/foot/a/an/dr` 等子串误报关闭；`first-aid ... aid` 识别为固定短语；
  3. **自然重复**：`paper boat`、`zero to zero` 等自然重复判为不损害自然度；
  4. **短释义阈值**：短中文释义与译文长度比阈值误报保持 `likely_false_positive`（20 条）。
- 重要边界：这是规则校准，不是人工复核；原提示全部保留，`human_review=false`、`synthetic=true`、`real_student_data=false` 不变。
