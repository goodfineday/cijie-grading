# AI 辅助生成溯源与运行清单 v1.76

> 本文件记录 v1.76 新增原创内容的生成方式、可核验文件哈希与验证步骤；它不构成法律意见，也不宣称“完全无版权风险”。

## 1. 生成方式（诚实披露）

- 新增义项 49 条、短语 68 条、用法 30 条均由本项目在受控工作流中由 AI 助手辅助原创撰写，并立即经过确定性 Python 规则校验与导出；未复制任何教材、词典、教辅或第三方例句/译文。
- 结构化运行清单：`reports/v1.18/generation_run_manifest_v176.json`（含新增模块/源文件的 SHA-256、字节数、词表、条数、origin、验证脚本与局限）。
- 基础模型名称/版本**未记录在仓库中**：本仓库不声称可由固定模型版本逐字复现原文；可复现的是数据、规则校验与版本化构建。
- `synthetic=true / human_review=false`：新增内容尚未经真人教师逐条审阅；当前证据级别为 `synthetic_ai_assisted`。

## 2. 来源与合并路径

| 层 | 源文件 | 导出/合并 | 条目数 |
| --- | --- | --- | ---: |
| G4 义项/短语 | `src/cijie/senses_phrases_v176_a.py` | `senses_phrases_v176.py` → `senses_phrases.py` → `scripts/export_senses_phrases_v167.py` | 20 词；义项/短语见导出报告 |
| G5 义项/短语 | `src/cijie/senses_phrases_v176_b.py` | 同上 | 20 词 |
| G4/G5 用法 | `sources/v1.76/usage_new_a.txt` | `scripts/export_usage_v171.py` | 30 条 |

- 新增合计：49 条义项 + 68 条短语 + 30 条用法；义项/短语层总量 4,535 条（1,921 + 2,614），用法层总量 3,145 条 / 2,852 词。
- origin：`cijie_original_ai_assisted_v1.76`；每条 Entry 带 `synthetic=True, human_review=False`，导出后逐条进入来源台账与审校台账（23,524 行）。
- 短语校验包括：短语逐字出现在例句中、英文例句与中文译文全库唯一、例句长度/译文长度比例、句长与标点规则；见 `scripts/quality_audit_v176.py` 与 `reports/v1.18/quality_audit_v176.json`。

## 3. 复现命令

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONPATH='F:\词汇分级\src'
python scripts\export_senses_phrases_v167.py
python scripts\export_usage_v171.py
python scripts\rebuild_v176.py --skip-dist
```

## 4. 证据边界

- 本清单是技术溯源记录，不是公证、时间戳或律师意见；
- 文件哈希只能证明当前仓库文件内容，不能单独证明作者身份或版权归属；
- 生成内容的可版权性、AI 参与程度与登记策略需由执业律师评估（见 `docs/legal/LAWYER_REVIEW_BRIEF_v1.76.md`）。
