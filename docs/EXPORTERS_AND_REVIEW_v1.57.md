# 多端学习导出与复习闭环（v1.57）

v1.57 把 CiJie 从“能分级、能查词、能提供 API”继续推进到“能直接拿去学”：

- **多端导出层** `src/cijie/exporters.py`：把 11 档学段预设或自定义词表导出为 Anki、Quizlet、Excel（XLSX）、A4 打印 HTML、JSON/CSV 与小程序离线包，并打成确定性 ZIP。
- **复习闭环层** `src/cijie/review.py`：用本地匿名 JSON 状态记录学习者的作答，按项目原创透明规则安排 1/3/7/14/30/60 天复习，并给出错因分布、薄弱词与每日计划。

全部实现只使用 Python 标准库，不新增第三方依赖；不复制 Anki、FSRS、SM2 或任何外部模板/词表。释义、例句、用法与导出内容继续标注 `synthetic=true / human_review=false`；11 档预设是**原创可配置预设，不是官方课标词表**。

## 一、多端学习导出

### 1. 快速使用

```bash
# 导出初中核心预设（默认全部格式 + ZIP）
cijie export --preset junior_core --out exports/junior_core

# 只导出 Anki / Quizlet / XLSX
cijie export --preset primary_core --out exports/primary_core --format anki --format quizlet --format xlsx

# 导出自定义词表（自动还原常见屈折形式）
cijie export --words "environment, protect, improve, culture" --out exports/my_words

# 从词表文件导出（TXT 或含 word 列的 CSV/TSV）
cijie export --input words.csv --out exports/from_file

# 生成结果用 JSON 输出，方便脚本接入
cijie export --preset senior_basic --out exports/senior_basic --json
```

Python SDK：

```python
from cijie import export_learning_pack

result = export_learning_pack(
    preset="junior_core",
    out_dir="exports/junior_core",
    formats=("anki", "quizlet", "xlsx", "html", "json", "csv", "miniprogram"),
)
print(result["count"], result["bundle"])
```

### 2. 导出文件

| 文件 | 用途 | 说明 |
|---|---|---|
| `words.json` | 结构化数据 | 含 schema、来源、词数、完整词条与边界声明 |
| `words.csv` | 通用表格 | UTF-8 BOM，Excel/WPS 直接打开；含音标、词性、释义、例句、义项、短语、易错用法、CJI/GAI/学段等 |
| `anki_import.tsv` | Anki 导入 | `#separator:tab` / `#html:true` / `#columns:Front	Back	Tags`；正面=单词+音标，背面=词性+释义+原创例句+易错提示；标签 `CiJie::G3`、`CiJie::preset_junior_core` |
| `quizlet_import.tsv` | Quizlet 导入 | 两列：单词（含音标）与释义+例句 |
| `cijie_words.xlsx` | Excel 工作簿 | 最小 OOXML，含“词表”与“说明”两页；冻结首行、筛选、表头样式、列宽与自动换行；无宏、无外链 |
| `printable.html` | A4 打印页 / 另存 PDF | 自包含 HTML/CSS，无外部资源；适合打印词表或浏览器打印为 PDF |
| `miniprogram/` | 小程序离线包 | `manifest.json`、`words.jsonl`（一行一词的紧凑 JSON）、`plan.json`（7 天均分学习顺序） |
| `manifest.json` | 检索与校验 | 记录来源、词数、未匹配词、每个文件的字节数与 SHA-256、边界声明 |
| `<out_dir>.zip` | 一键分发 | 确定性 ZIP（固定时间戳与排序），包含上述全部文件与 `manifest.json`；同样的输入产生同样的 ZIP |

> Anki / Quizlet 文件是“可导入文本”，不包含任何第三方媒体、模板或受版权保护的内容；导入后可在对应软件中自行选择卡组/学习集。HTML 打印页可直接用浏览器打印或“另存为 PDF”，不依赖外部字体或网络。

### 3. 输入与限制

- `--preset` 只能取 11 档原创学段预设之一：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_compulsory` 2,100、`senior_basic` 3,000、`senior_selective` 3,100、`senior_core` 3,500、`senior_elective` 4,200、`cet4_core` 4,500、`cet6_core` 6,000。
- 自定义词表会做词形还原与去重（如 `environments → environment`）；未收录词写入 `unknown_words`，不参与导出；一个词都匹配不到时报错。
- 单次最多导出 6,000 个匹配词；导出格式可用 `--format` 重复指定，省略即全部格式。
- 预设来源不会复制任何教材单元标题、目录、课文、例题或角色名；`source.type=preset` 只表示本项目自有的累计学段预设。

## 二、间隔复习与错词诊断

### 1. 快速使用

```bash
# 1) 创建匿名学习者状态（learner_id 只能是匿名编号）
cijie review init --learner-id student_01 --preset junior_core --state var/student_01.json --date 2026-12-20

# 2) 导入作答记录（CSV/TSV：word,correct[,error_type,date]）
cijie review update --state var/student_01.json --input responses.csv --date 2026-12-21

# 3) 生成某天计划（Markdown + JSON）
cijie review plan --state var/student_01.json --date 2026-12-22 --new-limit 10 --review-limit 20 --out var/plan_2026-12-22.md --json-out var/plan_2026-12-22.json

# 4) 单独查看错因与薄弱词
cijie review diagnose --state var/student_01.json
```

作答记录示例 `responses.csv`：

```csv
word,correct,error_type,date
environment,0,spelling,2026-12-20
environment,1,,2026-12-21
protect,0,meaning,2026-12-21
improve,1,,2026-12-21
```

`correct` 支持 `0/1`、`true/false`、`对/错`、`正确/错误`；`error_type` 支持 `meaning`（词义）、`spelling`（拼写）、`pronunciation`（发音/音标）、`usage`（用法/搭配）、`listening`（听辨）、`form`（词形变化）、`other`（其他），也支持常见中文别名。答对时忽略 `error_type`。

### 2. 复习规则（原创透明表）

| 阶段 | 标签 | 答对后间隔 | 答错处理 |
|---:|---|---:|---|
| 0 | 未掌握 | 1 天 | 保持 0，次日重来 |
| 1 | 初识 | 1 天 | 降到 0，次日重来 |
| 2 | 再认 | 3 天 | 降到 0，次日重来 |
| 3 | 不稳定 | 7 天 | 降到 1，次日重来 |
| 4 | 熟悉 | 14 天 | 降到 2，次日重来 |
| 5 | 稳固 | 30 天 | 降到 3，次日重来 |
| 6 | 掌握 | 60 天 | 降到 4，次日重来 |

- 第一次答对：从未掌握（0）进入初识（1），下次间隔 1 天；之后每次答对升一级，最高 6。
- 答错：阶段降两级（最低 0），`lapses` 加一，次日必须重来；`last_error_type` 记录最近错因。
- 这个阶段表是**本项目自定义的透明规则**，不是 SM2/FSRS 的实现，也没有复制任何第三方排程算法或参数。
- 每日计划由三部分组成：**到期复习**（`next_due <= 当天`，按逾期天数、阶段、遗忘次数排序）、**薄弱词**（正确率 < 0.8 或有过遗忘且不在到期列表中的词）、**新词**（来自预设中尚未学过的词，按预设顺序取 `--new-limit` 个）。

### 3. 错词诊断

诊断输出 `cijie-error-diagnosis-1.0`：

- `error_counts`：按错因类型累计次数；
- `weak_words`：按风险分排序（正确率不足、遗忘次数、阶段偏低共同决定），每个词给出 `last_error_type_zh` 与 `suggested_focus` 学习动作；
- `summary`：词卡数、掌握、稳固、学习中、未掌握与薄弱词数量。

错因来自学习者或教师填写的 `error_type`，只用于安排复习，**不是临床、学术或教学诊断结论**；薄弱词与建议动作不替代教师判断。

### 4. 隐私与数据边界

- 状态文件是本地 JSON，不包含姓名、手机号、邮箱或原始答案；`learner_id` 必须是 1–64 位匿名编号，拒绝邮箱/手机号格式。
- `history` 只记录 `date / word / correct / error_type`，最多保留最近 10,000 条；不复制原始日志到任何远端。
- 导出包与复习状态中的词条内容仍来自 CiJie 词库：代码 MIT；原创内容按 `LICENSE-CONTENT.md` 的 CiJie Original Content License 1.0；释义/例句/用法为 AI 辅助原创内容（`synthetic=true / human_review=false`）。
- 11 档预设只是按中国学段累计词汇量量级设计的原创可配置预设，不是官方课标、教材或考试范围；不能把覆盖率宣称为官方课标覆盖率。
- 当前没有真实学生试测、真人教师双评、律师意见、软著、商标或 Zenodo DOI；本版本也不新增任何外部词频、语料、词典或第三方模板。