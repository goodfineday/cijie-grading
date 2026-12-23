# 词阶 CiJie v1.19.0 发布报告

> 日期：2026-12-23。版本：**v1.19.0**（框架 CiJie-2.2 / CGF-1.4 / GAI-1.2，版本号独立递增）。本轮无外部教材/词典/商业词表输入；新增内容均为原创。

## 一、本轮解决的核心边界

1. **词性空值清零（100%）**：新增 `src/cijie/pos_g7_curated.py`，为 773 个原词性空值（G7 715 / G6 24 / G3 20 / G4 12 / G5 2）补单一主词性；接入 `autolabel.py`（位于 `EXTRA_POS` 后、词缀规则前）。重建后 `pos_blank_count=0`、`pos_coverage=1.0`。受词性输入影响的自动具象度覆盖同步由 94.82% 升至 **99.71%**。
2. **敏感词扩展并保持学段地板**：`maturity.py` 的 high 新增 `champagne / holocaust / genocide / massacre / pornography / brothel / intercourse` 等；medium 新增 `cannonade / chloroform / crucifixion / cutthroat / guillotine / molest / blunderbuss / concubine / nightshade` 等。重建后 `none 15,660 / medium 50 / high 43`；`champagne/holocaust → G6/high`、`intercourse → G7/high`，多数新增中敏词落 G7/medium。
3. **原创释义与例句扩至 1,234 条**：新增 `core_content_v119.py`（G1 `goodbye` + G2 6 词）与 `core_content_g3_v119.py`（120 个 G3 高频缺口词）。重建后 G1 **400/400**、G2 **290/290** 全覆盖；G3 由 412 升至 **539/1,871（28.8%）**。`scripts/audit_core_content.py` 输出 1,234 条、`issue_counts={}`、`ok=true`。
4. **G7 词性补齐后重平衡**：因具象度自动补齐，G2 儿童池由 283 扩至 290；G6/G7 与 L 层分布随之重算，所有配额合计仍为 15,753。

## 二、实测数据（重建后）

| 指标 | 结果 |
|---|---|
| 词库规模 | 15,753 词（无重复、无非法字符） |
| 学段 G1–G7 | 400 / 290 / 1,871 / 1,870 / 2,743 / 3,448 / 5,131 |
| 绝对层 L1–L7 | 456 / 934 / 1,055 / 1,985 / 2,734 / 3,455 / 5,134 |
| 阶段 S1–S6 | 180 / 2,185 / 5,108 / 2,510 / 2,256 / 3,514；平均 CJI 58.44 |
| IPA | 100%（CMU 14,646 + Misaki 1,055 + 本项目 52） |
| 词性 | **100.00%**（空值 0） |
| 语域 / 具象度 / 不透明性 | 49.71% / 99.71% / 1.98%（312 高阶词） |
| 主题非 general | 27.47%（4,328 词） |
| 内容标记 | none 15,660 / medium 50 / high 43 |
| 原创核心内容 | 1,234 条（G1/G2 全覆盖，G3 539 条） |

## 三、验证结果

- **单元测试**：181 项全部通过（`python -m unittest discover -s tests -q`）。
- **深度审计**：`reports/v1.18/deep_audit.json`：无重复、无非法字符、不规则词形探针 0 失败、词性空值 0、IPA/音节/音素数 0 空值；`pos_review` 已知探针 0 失败；115 个 CMU 多主重音仅披露不改写。
- **内容审计**：`reports/v1.18/core_content_audit.json`：1,234 条、0 问题。
- **AI 模拟真人预验证**（合成数据，非真人）：
  - 教师盲评：350 词 × 3 位 AI 模拟教师，α=0.8314、ICC=0.8867、相邻命中 97.71%、与 CJI Spearman 0.9639。
  - 儿童适龄：G1/G2 共 690 词，共识均分 4.535、适龄率 97.25%、19 词复核清单。
  - 学生试测：210 名 AI 模拟学生 × 42 题，Rasch 收敛（11 轮），Rasch 难度与 CJI Spearman 0.9557。
- **真实人类外部效标**（Wang & Chen 2020 L2 AoA，CC BY 4.0，仅用汇总统计）：匹配 1,743/1,835（94.99%）；CJI vs L2 AoA Spearman 0.4675（95% CI 0.4278–0.5046），GAI 0.4737（95% CI 0.4348–0.5098）；熟悉度方向自检 −0.8243。

## 四、仍诚实保留的边界

- **G3–G7 原创释义仍不完整**：G3 28.8%，G4–G7 近乎 0；缺词不编造，仍以种子层为主。
- **G7 773 词为单一主词性**：由 AI 模拟人工核校，不是逐词真人词典审定，也未覆盖次要词性。
- **语域覆盖 49.71%**、主题非 general 27.47%：保守规则只给有证据的词，未强行补全。
- **AI 验证均为合成预验证**：写作、儿童适龄与 Rasch 结果均不能替代真实教师/学生研究。
- **外部效标为中等相关**：L2 AoA 是主观习得年龄，且仅 1,835 词、范围有限；不等于中国课标或教材校准。
- **不承诺绝对零法律风险**：已做到独立原创、可溯源、第三方输入仅数值/构建期参考；但任何词表仍建议发布前做一次自身法务/出版规范核对。

## 五、复现与发布

```powershell
$env:PYTHONPATH = "F:\词汇分级\src"; $env:PYTHONUTF8 = "1"
python scripts\build_lexicon.py --samples 120 --out data\cijie_lexicon.tsv --summary reports\lexicon_v1\summary.json
Copy-Item data\cijie_lexicon.tsv src\cijie\data\cijie_lexicon.tsv -Force
python scripts\audit_core_content.py --out reports\v1.18\core_content_audit.json
python scripts\export_core_content.py
python scripts\audit_lexicon_deep.py --lexicon data\cijie_lexicon.tsv --out reports\v1.18\deep_audit.json
python -m unittest discover -s tests -q
```

发布：GitHub `goodfineday/cijie-grading`，tag `v1.19.0`，Release 附 wheel 与 sdist。