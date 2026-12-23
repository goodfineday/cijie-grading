# 语料扩展包协议（v1.25）

> 目标：让“自有语料扩容”不再靠口头承诺，而是每篇文本可核验许可、来源、哈希与词数；任何不合格文本不进入词频。

## 1. 目录与清单

```
data/own_corpus/
├─ manifest.tsv          # 文档清单（见字段表）
├─ texts/                # 放已获授权的 .txt（UTF-8）
└─ own_corpus_freq.tsv   # 构建产物
```

`manifest.tsv` 字段：

| 字段 | 说明 |
|---|---|
| `doc_id` | 唯一编号，如 `PD-0001` |
| `title` | 标题 |
| `author` | 作者；公有领域也需填 |
| `year` | 年份 |
| `license` | 仅允许 `ORIGINAL`、`PUBLIC-DOMAIN`、`CC0-1.0`、`CC-BY-4.0` |
| `source_type` | 仅允许 `original`、`public_domain`、`licensed` |
| `file_path` | 相对 `texts/` 的路径 |
| `sha256` | 文件 SHA-256（小写十六进制） |
| `word_count` | 英文词数（`[A-Za-z]+(?:'[A-Za-z]+)?` 计数） |

**明确拒绝**：教材、词典、试题、来源不明网页抓取、CC-BY-SA/ND 等需再判断的许可。

## 2. 审计命令

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\corpus_manifest_audit.py `
  --manifest data\own_corpus\manifest.tsv `
  --text-root data\own_corpus\texts `
  --out reports\v1.18\corpus_manifest_audit.json
```

审计会逐行检查：许可白名单、来源类型、文件存在、SHA-256、词数、重复编号、重复文件哈希。任何一项失败，该文档不计入 `n_eligible`。

## 3. 当前状态（v1.25）

- `manifest.tsv` 只有表头，0 篇外部/授权文档；`corpus_manifest_audit.json` 为 `eligible=false`。
- 现有自有语料仍只来自项目原创例句 8,193 条、原创短文/对话 18 篇与项目文档：66,796 词次、10,444 词形、覆盖词库 8,381/15,753 = **53.20%**。
- `own_corpus_gate.py` 门槛仍为 1,000 万词次 / 10 万词形 / 95% 覆盖，当前 **`passed=false`**。

## 4. 合法扩容的现实路径

1. **自写原创文本**：围绕学科主题继续写原创短文、对话、说明文；每篇登记 `ORIGINAL`。
2. **确定性公有领域文本**：1929 年前出版且已核验的英文作品、明确公有领域的政府出版物等；逐篇记录来源 URL/扫描件、作者卒年与版本。
3. **明确许可文本**：CC0 或 CC-BY 4.0 且允许商业使用与改编的语料；保留许可证明与署名。
4. **不碰**：任何教材、教辅、词典释义、考试真题、对白字幕库、来源不明抓取。

即使达到 1,000 万词次，也要先跑 `--zipf-map` 重建、全库诊断与外部效标复核；复核前不替换主词库 `zipf`。