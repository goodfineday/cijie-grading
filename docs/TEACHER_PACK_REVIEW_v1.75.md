# 教师产品包双学段可打印讲义评审（v1.75，AI 模拟）

生成日期：2026-12-27。性质：**AI 模拟教师规则化可用性自评，不是真人教师课堂试用**；`synthetic=true / human_review=false`。

## 1. 演示包

| 预设 | 词数 | 预教词行 | 用法词 | 义项词 | 短语词 | print_pack bytes |
|---|---:|---:|---:|---:|---:|---:|
| `junior_core` | 40 | 40 | 40 | 18 | 25 | 11,968 |
| `senior_core` | 40 | 40 | 40 | 40 | 40 | 13,139 |

- 每个演示包输出 7 个文件 + `manifest.json` + 同名确定性 ZIP；`print_pack.html` 自包含、无外链/脚本/图片，含 A4 `@page` 与 `@media print` CSS。

## 2. 自动检查

| 预设 | 检查 | 结果 | 说明 |
|---|---|---|---|
| `junior_core` | `seven_files_declared` | PASS | declared=['parent_report_template.md', 'passage_lesson.md', 'preteach_list.tsv', 'print_pack.html', 'review_checklist.md', 'teacher_guide.md', 'usage_focus.md'] |
| `junior_core` | `file_hashes_match_manifest` | PASS | files=7 |
| `junior_core` | `print_pack_self_contained` | PASS | bytes=11968 |
| `junior_core` | `print_pack_a4_print_css` | PASS | A4 + @page + @media print |
| `junior_core` | `print_pack_sections` | PASS | missing=[] |
| `junior_core` | `print_pack_synthetic_notice` | PASS | synthetic disclosure |
| `junior_core` | `print_pack_escaped` | PASS | no script/handler injection |
| `junior_core` | `preteach_rows_present` | PASS | rows=40 |
| `junior_core` | `count_matches_manifest` | PASS | count=40 |
| `junior_core` | `zip_contains_all` | PASS | entries=8 |
| `junior_core` | `manifest_disclosure` | PASS | synthetic=True human_review=False |
| `senior_core` | `seven_files_declared` | PASS | declared=['parent_report_template.md', 'passage_lesson.md', 'preteach_list.tsv', 'print_pack.html', 'review_checklist.md', 'teacher_guide.md', 'usage_focus.md'] |
| `senior_core` | `file_hashes_match_manifest` | PASS | files=7 |
| `senior_core` | `print_pack_self_contained` | PASS | bytes=13139 |
| `senior_core` | `print_pack_a4_print_css` | PASS | A4 + @page + @media print |
| `senior_core` | `print_pack_sections` | PASS | missing=[] |
| `senior_core` | `print_pack_synthetic_notice` | PASS | synthetic disclosure |
| `senior_core` | `print_pack_escaped` | PASS | no script/handler injection |
| `senior_core` | `preteach_rows_present` | PASS | rows=40 |
| `senior_core` | `count_matches_manifest` | PASS | count=40 |
| `senior_core` | `zip_contains_all` | PASS | entries=8 |
| `senior_core` | `manifest_disclosure` | PASS | synthetic=True human_review=False |

## 3. AI 模拟教师评分（1–5，非真人）

| 预设 | 维度 | 分数 |
|---|---|---:|
| `junior_core` | `structure_clarity` | 5 |
| `junior_core` | `age_fit` | 5 |
| `junior_core` | `print_readiness` | 5 |
| `junior_core` | `time_saving` | 4 |
| `junior_core` | `answer_support` | 4 |
| `junior_core` | `copyright_clarity` | 5 |
| `senior_core` | `structure_clarity` | 5 |
| `senior_core` | `age_fit` | 4 |
| `senior_core` | `print_readiness` | 5 |
| `senior_core` | `time_saving` | 4 |
| `senior_core` | `answer_support` | 4 |
| `senior_core` | `copyright_clarity` | 5 |

- 综合：**4.583/5**；阶段：`dual_stage_demo_ready_for_human_teacher_trial`。
- 评分仅由确定性检查驱动，用于确认打印讲义结构完整、可离线打开、可作答；不能替代真人教师对难度、课堂节奏与版式的判断。

## 4. 下一步

- 请 2–3 位真人教师分别打印初中与高中讲义并试读，收集：打印页数、字号可读性、预教词是否过多、用法与义项卡片是否够用、短文问题是否适配课堂。
- 当前**尚无任何真人填写数据**；不得对外宣称已通过真实课堂验证。
