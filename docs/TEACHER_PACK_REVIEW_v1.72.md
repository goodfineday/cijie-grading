# 教师产品包可打印讲义评审（v1.72，AI 模拟）

生成日期：2026-12-27。性质：**AI 模拟教师规则化可用性自评，不是真人教师课堂试用**；`synthetic=true / human_review=false`。

## 1. 演示包

- 预设：`junior_core`；词数：**40**；预教词行：**40**。
- 输出文件：`parent_report_template.md`, `passage_lesson.md`, `preteach_list.tsv`, `print_pack.html`, `review_checklist.md`, `teacher_guide.md`, `usage_focus.md`（7 个）+ `manifest.json` + 同名确定性 ZIP。
- `print_pack.html`：11,968 bytes；自包含、无外链/脚本/图片，含 A4 `@page` 与 `@media print` CSS。

## 2. 自动检查

| 检查 | 结果 | 说明 |
|---|---|---|
| `seven_files_declared` | PASS | declared=['parent_report_template.md', 'passage_lesson.md', 'preteach_list.tsv', 'print_pack.html', 'review_checklist.md', 'teacher_guide.md', 'usage_focus.md'] |
| `file_hashes_match_manifest` | PASS | files=7 |
| `print_pack_self_contained` | PASS | bytes=11968 |
| `print_pack_a4_print_css` | PASS | A4 + @page + @media print |
| `print_pack_sections` | PASS | missing=[] |
| `print_pack_synthetic_notice` | PASS | synthetic disclosure |
| `print_pack_escaped` | PASS | no script/handler injection |
| `preteach_rows_present` | PASS | rows=40 |
| `count_matches_manifest` | PASS | count=40 |
| `zip_contains_all` | PASS | entries=8 |
| `manifest_disclosure` | PASS | synthetic=True human_review=False |

## 3. AI 模拟教师评分（1–5，非真人）

| 维度 | 分数 |
|---|---:|
| `structure_clarity` | 5 |
| `age_fit_for_junior_core` | 4 |
| `print_readiness` | 5 |
| `time_saving` | 4 |
| `answer_support` | 4 |
| `copyright_clarity` | 5 |

- 综合：**4.5/5**；阶段：`demo_ready_for_human_teacher_trial`。
- 评分仅由确定性检查驱动，用于确认打印讲义结构完整、可离线打开、可作答；不能替代真人教师对难度、课堂节奏与版式的判断。

## 4. 下一步

- 请 2–3 位真人教师实际打印并试读，收集：打印页数、字号可读性、预教词是否过多、用法卡片是否够用、短文问题是否适配课堂。
- 当前**尚无任何真人填写数据**；不得对外宣称已通过真实课堂验证。
