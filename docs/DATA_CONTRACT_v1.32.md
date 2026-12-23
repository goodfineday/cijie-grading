# 数据契约 v1.32.0（面向小程序与外部工具）

本版新增 `dist_data/cijie-1.32.0/` 稳定导出，小程序/服务端只依赖该目录的 JSONL 与 manifest，不直接解析 Python 源码或 TSV。`dist_data/` 不进入 Git 历史（避免重复存储 27MB 文本），GitHub Release 另附 `cijie-1.32.0-data-contract.zip`（约 2.2MB），本地可通过下方命令重新生成。

## 1. 目录内容

| 文件 | 记录数 | 说明 |
|---|---:|---|
| `lexicon.jsonl` | 15,753 | 每行一个词条；类型化字段 + `content` 嵌套对象（原创释义/例句） |
| `core_content.jsonl` | 8,855 | 词、中文释义、原创例句、学段 |
| `senses_phrases.jsonl` | 545 | 236 条义项 + 309 条短语 |
| `schema.json` | — | JSON Schema（字段类型、必填项） |
| `manifest.json` | — | 版本、行数、每文件字节数与 SHA-256、字段说明 |
| `NOTICE` | — | 合规声明副本 |

## 2. 版本字段

- `schema_version`: `cijie-data-contract-1.0`（结构变更时递增）
- `lexicon_version`: `1.32.0`（随发布版本）
- `frequency`（`manifest.source_and_license.frequency`）：自有词频画像 `CiJie-Original-Frequency-1.1`

## 3. 稳定性约定

- **只增不改**：已有字段名/语义不破坏性变更；新字段先写入 `schema.json` 与 `manifest.json` 的字段说明。
- `lexicon.jsonl` 的 `content` 为可空对象：无原创释义的词为 `null`，下游不得把空字符串当释义展示。
- 下游展示难度必须同时读取 `zipf_confidence` / `frequency_evidence`；`low` / `none` 不建议用于高利害分级。
- 学段边界词建议同时读取 `gai_margin`（`<2` 视为边界词，展示时保留不确定性提示）。
- `review_status` 目前只有 `auto_assisted_unreviewed` / `curated_overrides_unreviewed`；不得在客户端改写为 `human_reviewed`。
- 更新数据时按 `manifest.json` 的 SHA-256 校验；不要手改 JSONL。

## 4. 生成命令

```powershell
$env:PYTHONPATH = "src"
python scripts/export_data_contract_v132.py
```

脚本会重建 `dist_data/cijie-1.32.0/`，并打印每个文件的字节数与 SHA-256。