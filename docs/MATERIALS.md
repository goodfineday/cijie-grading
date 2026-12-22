# 原创学习资料生成层 CGM-1.0

## 1. 定位

CGM-1.0 把已分级词库转换为可直接使用或二次加工的原创学习资料：

- `word_list.tsv`：目标词表与字段；
- `word_cards.md`：词卡（音标、音节、词性、词阶、学段、主题、中文迁移负荷、复习任务）；
- `worksheet.md`：原创练习纸（看音标写单词、音节分类、发音重点、原创造句、自我检查）；
- `answer_key.md`：参考答案；
- `manifest.json`：词条、文件、原创声明、许可与质检结果。

所有标题、中文指令、练习模板、排版与学习提示由本项目代码原创生成；**不复制教材课文、单元标题、词典释义或第三方例句**，也不编造中文释义（如需释义，请在输入 TSV 中提供合法的 `meaning_zh` 列）。

## 2. 生成流程

```text
已分级词库 TSV
   │  select_rows（学段/主题/指定词/GAI 范围/数量）
   ▼
选中词条
   │  确定性模板（词卡 + 练习纸 + 答案页 + manifest）
   ▼
validate_materials（文件完整、词条覆盖、manifest 一致性）
   │
   ▼
可交付目录 + 人工抽审
```

## 3. 命令

```powershell
$env:PYTHONPATH = "src"

# 按学段生成
python -m cijie make-materials --input data/cijie_lexicon.tsv --out reports/materials/G1 --band G1 --limit 12

# 按主题生成
python -m cijie make-materials --input data/cijie_lexicon.tsv --out reports/materials/animals --theme animals --limit 12

# 指定词表生成
python -m cijie make-materials --input data/cijie_lexicon.tsv --out reports/materials/custom --words cat,dog,apple --json
```

## 4. 文本级检查

```powershell
python -m cijie profile-text examples/sample_corpus.txt --lexicon data/cijie_lexicon.tsv --known-band G3 --json
```

`profile-text` 输出词元数、词库覆盖率、S1–S6 阶段占比、G1–G7 学段占比、平均 CJI、主导阶段、未登录词和相对已学边界的新词。它用于检查配套短文是否超纲，不是完整句法可读性公式。

## 5. 版权与质量边界

- 生成器只使用本项目模板与输入词库字段；不调用外部教材语料，不复制词典释义。
- 词库仍为自动辅助/curated 未复核版；`manifest.json` 的 `review_notice` 会明确提示。用于儿童出版物或正式商用前，请完成核心词人工审校。
- 生成器不生成“看起来像课文”的伪造阅读篇章；需要短文时，应由作者/教师原创撰写或使用合法授权文本，再用 `profile-text` 检查，避免拼凑出不合语法的句子。
- `theme` 标签来自 `themes.py` 的原创小词集，未命中为 `general`，不是完整语义分类。

## 6. 许可

生成资料中的原创模板、指令、排版与编排适用 `CiJie-Original-Content-1.0`（见 `LICENSE-DOCS.md`），可用于自己的小程序与商业产品，须保留署名。音标/词频等第三方字段的来源提示见 `docs/PROVENANCE.md`。