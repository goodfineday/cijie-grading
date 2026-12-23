# 词阶 CiJie v1.23.0 发布报告

**日期**：2026-12-23  
**版本**：v1.23.0（算法版本保持 **CGF-1.4**，框架 **CiJie-2.2**）  
**定位**：把 v1.22 报告第 7 节「下一步建议」中可执行的部分一次落地；不可由本地完成或经检验不成立的，明确保留边界。

---

## 1. 本轮新增内容

### 1.1 原创核心内容扩至 6,435 条（+1,011）

| 学段 | 本轮新增 | 累计 | 词库总量 | 覆盖率 |
|---|---:|---:|---:|---:|
| G1 | 0 | 400 | 400 | 100% |
| G2 | 0 | 292 | 292 | 100% |
| G3 | 0 | 1,864 | 1,864 | 100% |
| G4 | 0 | 1,864 | 1,864 | 100% |
| G5 | 661 | 1,665 | 2,773 | **60.04%** |
| G6 | 200 | 200 | 3,431 | 5.83%（试点） |
| G7 | 150 | 150 | 5,129 | 2.92%（试点） |
| **合计** | **1,011** | **6,435** | **15,753** | **40.85%** |

- 新增模块：`core_content_g5_v123a–c.py`、`core_content_g6_v123a.py`、`core_content_g7_v123a.py`。
- `audit_core_content.py`：6,435 条，**0 问题**（无重复、无 short_example、无 headword_missing、无冠词错误、无敏感例句词）。
- 已导出 `data/cijie_core_content.tsv`（6,435 条）。

### 1.2 G6/G7 试点 rubric

在 `docs/CONTENT_QUALITY_RUBRIC.md` 新增第 5 节：G6/G7 例句 6–18 词、学术/正式语境、允许从句与名词化、一条只承载一个难点、争议话题只描述现象不给立场、中/高 `content_flag` 不进入儿童池。**G6/G7 仍是试点，不宣称全覆盖。**

### 1.3 CGF-1.5 影子模型：做了，但证据不支持切换

新增 `src/cijie/scoring_v15.py`、`scripts/cgf15_shadow.py`、`docs/CGF_1.5_SHADOW.md`。

- 设计：P/O 合并为 PO（0.18），M 移出总分（0），F 0.30 / C 0.15 / X 0.37；保留可靠性加权与 0.25 瓶颈收缩。
- 全库（n=15,753）：与 CGF-1.4 Spearman **0.9840**、Pearson 0.9821；线性等值 R² 0.9646；平均绝对变化 2.44 分。
- **外部 L2 AoA 效标（n=1,743）：CGF-1.4 0.4680 → CGF-1.5 0.4224，下降 0.0456。**
- 决策：**不切换**。正式算法继续冻结为 CGF-1.4；影子模型只保留为研究工具，不进入默认 API，不改变历史分数。这是本轮最重要的“负结果”。

### 1.4 自有语料词频管线

新增 `scripts/build_own_corpus_zipf.py`、`data/own_corpus/`、`docs/OWN_CORPUS_ZIPF.md`。

- 语料：原创例句 + 18 篇原创短文/对话/听力脚本 + 项目文档。
- 规模：**53,522 词次**、8,398 词形；覆盖词库 **6,662/15,753（42.29%）**。
- 结论：链路已可用（`own_corpus_zipf_map.tsv` 可直接喂 `build_lexicon.py --zipf-map`），但规模与覆盖率不足，**未替换**主词库 `zipf`。wordfreq 数据许可仍待复核或替换。

### 1.5 AI 模拟真人验证

新增 `scripts/ai_human_sim_v123.py` 与 `reports/v1.18/ai_human_sim_v123.json`。

| 模块 | 设计 | 结果 |
|---|---|---|
| 教师双盲 | 2 名 AI 模拟教师 × 300 条匿名条目，1–5 分 | Krippendorff α **0.5319**、ICC(2,1) **0.5469**、exact 74.67%、adjacent 100% |
| 4 周重测 | 200 词 × 80 名 AI 模拟学生，无干预 | 学习者总分 Pearson **0.9811**、ICC **0.9792**、题目 p 相关 0.9391 |
| 2PL | 1200 名 AI 模拟学生 × 60 题 | a 恢复 r **0.9154**、b 恢复 r **0.9844**、b RMSE 0.1601、a RMSE 0.1192 |
| MH-DIF | 3 题对焦点组 +1.2 logit 偏移 | **3/3 检出、0 假阳性** |

**边界**：全部为确定性随机模拟（`synthetic=true`），不是真人教师/学生数据；不得用于宣称真人验证、外部效度或商业背书。教师 α 0.53 仅属中等一致，说明 1–5 分整体评分仍受评分者噪声影响，正式使用应改用分维度 rubric 并做真人复核。

### 1.6 IP 登记材料包

新增 `docs/IP_FILING_PACK_v1.23.md`：代码规模（103 个 Python 文件、21,528 行、1,088,529 B）、软著登记素材、商标 9/41/42 类建议、版权复核清单、律师问题单。**均未提交、未注册、未审核**，不得对外宣称已登记或已注册。

---

## 2. 仍然诚实保留的局限

1. **G5 仅 60.04%**：达到本轮 60% 目标，但离 100% 仍远；G6 5.83%、G7 2.92% 只是试点。
2. **CGF-1.5 未通过外部效标**：影子模型外部 AoA 下降，正式算法仍为 CGF-1.4；P–O/C–X 共线、M 冗余问题仍在。
3. **自有语料太小**：5.35 万词次、覆盖 42.29%，不能替代通用语料；主词库 `zipf` 仍来自 wordfreq 数值，许可未完成律师复核。
4. **AI 模拟不是真人**：教师 α 0.53、重测 ICC 0.98 均为合成数据；无真实双盲、无真实 4 周重测、无真实小程序作答的 2PL/DIF。
5. **词库仍是自动预标注**：15,441 条 `auto_assisted_unreviewed`、312 条 `curated_overrides_unreviewed`；IPA 为参考/规则预标注，115 词多主重音。
6. **外部 AoA G4/G5 轻微倒挂 0.12 年**未消除。
7. **词族 13,482 是上限口径**：未识别派生词各自成族。
8. **软著/商标/律师复核未完成**；不承诺绝对零法律风险。

---

## 3. 下一步建议（v1.24 候选）

1. **真实小样本**：找 2 名真人英语教师做 300 条双盲（分维度 rubric），替换 `ai_human_sim` 的教师模块；找 1 个班做 200 词 4 周重测。
2. **扩充自有语料**：以 1,000 万词次、覆盖 ≥95%、4 类文体、100% 自有/公有领域为目标；达到后跑 `--zipf-map` 重建并做全库诊断。
3. **G6/G7 继续试点**：按 rubric 扩到各 300–500 条；G5 向 80% 推进。
4. **许可收口**：优先用自有语料替换 wordfreq 数值，或由律师判断 CC BY-SA 数据派生数值的合规路径。
5. **IP 提交**：完成软著材料排版与商标近似检索，再提交；上线前律师复核。

---

## 4. 复现与验证

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
$env:PYTHONUTF8='1'
Set-Location 'F:\词汇分级'

python scripts\audit_core_content.py --out reports\v1.18\core_content_audit.json
python scripts\export_core_content.py
python scripts\cgf15_shadow.py --lexicon data\cijie_lexicon.tsv `
  --aoa-xlsx reports\v1.16\external_data\Table_1.xlsx `
  --out reports\v1.18\cgf15_shadow.json `
  --rows-out reports\v1.18\cgf15_shadow_rows.tsv
python scripts\build_own_corpus_zipf.py --lexicon data\cijie_lexicon.tsv `
  --out-dir data\own_corpus --report reports\v1.18\own_corpus_zipf_report.json
python scripts\ai_human_sim_v123.py --lexicon data\cijie_lexicon.tsv `
  --out reports\v1.18\ai_human_sim_v123.json
python -m unittest discover -s tests -q
```

**测试**：198 项通过（`test_v26` 新增 3 项）。

---

## 5. 发布清单

- 代码：`scoring_v15.py`、`core_content_g5_v123a–c.py`、`core_content_g6_v123a.py`、`core_content_g7_v123a.py`、`scripts/cgf15_shadow.py`、`scripts/build_own_corpus_zipf.py`、`scripts/ai_human_sim_v123.py`、`tests/test_v26.py`。
- 数据：`data/cijie_core_content.tsv`（6,435 条）、`data/own_corpus/own_corpus_freq.tsv`、`data/own_corpus/own_corpus_zipf_map.tsv`。
- 报告：`reports/v1.18/cgf15_shadow.json`、`cgf15_shadow_rows.tsv`、`own_corpus_zipf_report.json`、`ai_human_sim_v123.json`、`ai_human_sim_v123_teacher_items.csv`、`core_content_audit.json`。
- 文档：`docs/CGF_1.5_SHADOW.md`、`docs/OWN_CORPUS_ZIPF.md`、`docs/IP_FILING_PACK_v1.23.md`，以及更新后的 README / CHANGELOG / LEXICON / PROVENANCE / IP_AND_LICENSING / CONTENT_QUALITY_RUBRIC。
- 版本：`1.23.0`；算法保持 `CGF-1.4`。