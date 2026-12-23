# 词阶 CiJie v1.25.0 发布报告

**发布日期**：2026-12-23  
**版本**：v1.25.0（算法版本保持 **CGF-1.4**，框架 **CiJie-2.2**）  
**仓库**：`https://github.com/goodfineday/cijie-grading`

> 一句话：G5 补到 **100%**，G6/G7 各扩到 **500 条**（建议区间上沿），原创核心内容达 **8,193 条**；新增语料扩展包清单审计、真人研究工具箱、5 种子模拟稳定性复核与许可复核问题单；**边界仍未清零，全部如实列出**。

## 1. 本版完成内容

### 1.1 原创核心内容：7,240 → 8,193 条（+953）

| 学段 | 原有 | 新增 | 现有 | 学段总量 | 覆盖率 | 频率加权覆盖* |
|---|---:|---:|---:|---:|---:|---:|
| G1 | 400 | 0 | 400 | 400 | 100% | 100% |
| G2 | 292 | 0 | 292 | 292 | 100% | 100% |
| G3 | 1,864 | 0 | 1,864 | 1,864 | 100% | 100% |
| G4 | 1,864 | 0 | 1,864 | 1,864 | 100% | 100% |
| G5 | 2,220 | 553 | 2,773 | 2,773 | **100%** | 100% |
| G6 | 300 | 200 | 500 | 3,431 | 14.57% | 70.48% |
| G7 | 300 | 200 | 500 | 5,129 | 9.75% | 47.90% |
| **合计** | **7,240** | **953** | **8,193** | **15,753** | **52.01%** | — |

\* `10^zipf` 相对权重口径，只用于排序判断，不是语料实测词频。

- 新增模块：`core_content_g5_v125a–d.py`（553）、`core_content_g6_v125a–b.py`（200）、`core_content_g7_v125a–b.py`（200），已并入 `core_content.py`。
- 选词：按各学段缺口 Zipf 降序；G5 补齐全部 553 个缺口；G6/G7 跳过 20 个敏感社会/政治/低价值词，补到各 500 条。
- 审计：`audit_core_content.py` → **8,193 条，0 问题**（修正 6 处词头形态/敏感例句词后通过）。
- 导出：`data/cijie_core_content.tsv`（8,193 条）。

### 1.2 G6/G7 成本—收益评估

- 频率加权覆盖 G6 70.48%、G7 47.90%，说明 500 条已覆盖两阶最常用部分。
- 若全量覆盖，G6 还需 2,931 条、G7 还需 4,629 条；相对本版各新增 200 条，分别是约 14.7 倍与 23.1 倍。
- 结论：**暂以 500 条为阶段上限**，不建议盲目全量硬铺；详见 `docs/G6_G7_EXPANSION_EVAL_v1.25.md`。

### 1.3 语料扩展包协议与清单审计

- 新增 `data/own_corpus/manifest.tsv`（仅表头）、`scripts/corpus_manifest_audit.py`、`docs/CORPUS_PACK_PROTOCOL.md`。
- 许可白名单：`ORIGINAL`、`PUBLIC-DOMAIN`、`CC0-1.0`、`CC-BY-4.0`；来源白名单：`original`、`public_domain`、`licensed`。
- 明确拒绝：教材、词典、试题、不明抓取、来源类型未知。
- 逐篇校验：文件存在、SHA-256、词数、重复编号、重复文件哈希。
- 当前：0 篇，`eligible=false`；因此自有语料仍只来自项目原创内容。

### 1.4 自有语料更新

- 66,796 词次、10,444 词形，覆盖词库 **8,381/15,753 = 53.20%**（v1.24 为 59,771 / 9,357 / 47.38%）。
- `own_corpus_gate.py`：门槛 1,000 万词次 / 10 万词形 / 95% 覆盖，当前 **`passed=false`、`minimum_usable_met=false`**。
- 决策：主词库 `zipf` **不替换**，不宣称“完全脱离外部数据”。

### 1.5 真人研究工具箱与多种子模拟

- 新增 `scripts/human_study_kit.py` → `reports/v1.18/human_study_kit/`：
  - `teacher_rating_template.csv`（300 条匿名条目，6 维 1–5 分）
  - `student_retest_template.csv`（45 人 × 200 词前后测 0/1）
  - `CONSENT_TEMPLATE.md`、`README.md`
- 新增 `scripts/human_study_real_analyze.py`：拒绝缺值、非整数、超出 1–5、评分者不足 2 人、学生不足 10 人；输出 α/ICC、重测 ICC、SEM。
- 新增 `scripts/ai_human_study_v125.py`（5 个种子）：

| 指标 | 最小值 | 平均值 | 最大值 |
|---|---:|---:|---:|
| 教师总分 α | 0.9297 | 0.9391 | 0.9472 |
| 教师总分 ICC | 0.9304 | 0.9396 | 0.9476 |
| 单维最低 ICC | 0.7438 | 0.7697 | 0.7897 |
| 重测总分 ICC | 0.9600 | 0.9702 | 0.9785 |
| 题目通过率 r | 0.8778 | 0.8939 | 0.9145 |
| SEM | 5.15 | 6.39 | 7.38 |

- **全部为合成数据（`synthetic=true`），不是真人研究**；单维最低 ICC 偶尔低于 0.75，提示版权安全/搭配自然维度仍是真人培训重点。
- 详见 `docs/HUMAN_STUDY_KIT_v1.25.md`。

### 1.6 许可复核问题单

- 新增 `docs/LICENSE_REVIEW_v1.25.md`：列出 6 个需执业律师回答的问题、A/B/C 三条路线（维持现状+披露 / 切自有语料 / 换许可清晰频率）与对外表述红线。
- **不是法律意见**；wordfreq 数据许可仍未清零，路线 A 为当前临时决策。

### 1.7 文档、版本与测试

- 新增：`docs/G6_G7_EXPANSION_EVAL_v1.25.md`、`docs/CORPUS_PACK_PROTOCOL.md`、`docs/HUMAN_STUDY_KIT_v1.25.md`、`docs/LICENSE_REVIEW_v1.25.md`、`docs/IP_FILING_PACK_v1.25.md`、本报告。
- 更新：`README`、`CHANGELOG`、`LEXICON`、`PROVENANCE`、`OWN_CORPUS_ZIPF`、`CONTENT_QUALITY_RUBRIC`、`CONTENT_PROVENANCE_LOG`、`IP_AND_LICENSING_v1.22`、`pyproject.toml`、`CITATION.cff`、`src/cijie/__init__.py`。
- 版本 1.25.0；算法保持 CGF-1.4；新增 `tests/test_v28.py`，全量 205 项测试通过。

## 2. 诚实保留的局限（未解决，不粉饰）

| 局限 | 现状 | 影响 |
|---|---|---|
| G6/G7 仍稀疏 | G6 14.57%、G7 9.75% | 高阶词大部分仍无原创释义/例句；不能称“G6/G7 全覆盖”或“专八全覆盖” |
| 自有语料规模不足 | 6.68 万词次、53.20% 覆盖 | 不能替换 wordfreq，不能称“完全自有数据” |
| 外部/授权语料清单为空 | 0 篇 | 语料扩展只有协议与审计工具，尚未实际扩容 |
| wordfreq 数据许可未清零 | 仍沿用原 `zipf` 来源 | 商发前需律师意见；当前风险未消除 |
| 模拟研究非真人 | 全部 `synthetic=true` | 不能替代真人教师盲评与真实学习者重测 |
| 真人研究尚未实施 | 只有模板与分析脚本 | 真实信度/效度数据仍缺 |
| 外部效标有限 | 外部 AoA Spearman 约 0.468（v1.23） | 仅中等相关；G4/G5 轻微倒挂仍披露 |
| CGF-1.5 未采用 | 外部效标从 0.468 降至 0.422 | 正式算法继续冻结 CGF-1.4 |
| 软著/商标/律师复核未提交 | 仅材料包 | 不宣称已登记、已注册、零风险 |
| 词库为自动预标注 | 未逐词人工复核 | 不是人工词典或官方大纲词表 |

## 3. 下一步建议（v1.26 候选）

1. **真人小样本研究**：用 `human_study_kit` 找 2 名教师做 100–300 条盲评、1 个班做 100–200 词重测；先小规模，再扩大；模拟数据仅作预演。
2. **语料合法扩容**：按 `CORPUS_PACK_PROTOCOL` 先录入 10–20 篇公有领域/CC0/CC-BY 文本，跑清单审计；不要直接抓教材/词典。
3. **许可收口**：把 `LICENSE_REVIEW_v1.25.md` 交执业律师，拿书面意见决定 A/B/C；在结论前不宣传“完全自有/零风险”。
4. **G6/G7 主题包**：如继续扩充，优先做学科主题包（科学/社科/职业）而非全量硬铺，并用频率加权衡量收益。
5. **IP 落地**：按 `IP_FILING_PACK_v1.25.md` 提交软著登记、商标检索与律师复核。

## 4. 复现命令

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
$env:PYTHONUTF8='1'
python scripts\audit_core_content.py --out reports\v1.18\core_content_audit.json
python scripts\export_core_content.py
python scripts\build_own_corpus_zipf.py --include-docs --report reports\v1.18\own_corpus_zipf_report.json
python scripts\own_corpus_gate.py --out reports\v1.18\own_corpus_gate.json
python scripts\corpus_manifest_audit.py --out reports\v1.18\corpus_manifest_audit.json
python scripts\human_study_kit.py
python scripts\ai_human_study_v125.py
python -m unittest discover -s tests -q
```

## 5. 本版结论

v1.25 在不改变算法（CGF-1.4 冻结）的前提下，把 G1–G5 的原创释义/例句做到全量覆盖，G6/G7 推进到各 500 条并给出成本—收益依据；同时把“语料扩容、真人验证、许可复核”从口头建议变成可执行工具与硬约束。仍未达到“G6/G7 全覆盖、自有语料可替换、真人效度充分、许可完全收口、IP 已登记”，这些差距已如实写入上表，对外材料不应省略。