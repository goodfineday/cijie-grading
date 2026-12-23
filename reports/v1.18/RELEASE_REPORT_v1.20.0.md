# 词阶 CiJie v1.20.0 发布报告

> 日期：2026-12-23。版本：**v1.20.0**（框架 CiJie-2.2 / CGF-1.4 / GAI-1.2，版本号独立递增）。本轮无外部教材/词典/商业词表输入；新增内容均为原创。

## 一、本轮核心改进

1. **修复形态规则造成的高频词性误标**：新增 `src/cijie/pos_review_v120.py`，针对 `-y/-ent/-ant/-ing` 规则误判做逐词复核（AI 模拟人工核校，单一主词性）：
   - 名词改回：`president / attorney / valley / writing / learning / content / academy / comedy / honey / jersey / jury / ministry / penny / puppy / recovery / valley` 等 110 余词；含 G1 `parent / elephant`。
   - 动词改回：`marry / pray / delay / spray / obey / satisfy / verify / occupy / vary / hurry` 等。
   - 其他：`gay → adj`、`according → prep`、`display → noun`。
   - 重建后 `pos_blank_count=0`、`pos_coverage=1.0`，词性覆盖仍为 100%，但准确性明显提升。
2. **原创释义/例句扩至 1,595 条**：
   - 新增 `core_content_g3_v120.py`（220 条 G3 高频词）。
   - 新增 `core_content_g4_v120.py`（140 条 G4 高频词）。
   - 补 `tenant`（重建后进入 G2）。
   - 覆盖：G1 400/400、G2 291/291 全覆盖；G3 760/1,864（40.8%）；G4 140/1,859（7.5%）。
   - `audit_core_content.py`：1,595 条、`issue_counts={}`、`ok=true`。
3. **多义词与短语扩展**：
   - `senses_v120.py`：10 个常用词（`run/take/get/make/head/hand/face/point/rest/matter`）× 2 义项，共 20 条。
   - `phrases_v120.py`：50 条高频短语（`break down / bring up / carry out / figure out / pay attention to / take part in` 等）。
   - 义项 32→**52 条**，短语 30→**80 条**；`data/cijie_senses_phrases.tsv` 导出 132 条。

## 二、实测数据（重建后）

| 指标 | 结果 |
|---|---|
| 词库规模 | 15,753 词（无重复、无非法字符） |
| 学段 G1–G7 | 400 / 291 / 1,864 / 1,859 / 2,758 / 3,448 / 5,133 |
| 绝对层 L1–L7 | 456 / 939 / 1,043 / 1,976 / 2,748 / 3,455 / 5,136 |
| 阶段 S1–S6 | 180 / 2,179 / 5,114 / 2,510 / 2,257 / 3,513；平均 CJI 58.44 |
| IPA | 100%（CMU 14,646 + Misaki 1,055 + 本项目 52） |
| 词性 | 100.00%（空值 0；修复 140 余误标） |
| 语域 / 具象度 / 不透明性 | 49.71% / 99.71% / 1.98%（312 高阶词） |
| 主题非 general | 27.47%（4,328 词） |
| 内容标记 | none 15,660 / medium 50 / high 43 |
| 原创核心内容 | 1,595 条（G1/G2 全覆盖，G3 40.8%，G4 7.5%） |
| 义项 / 短语 | 52 / 80 条 |

## 三、验证结果

- **单元测试**：186 项全部通过（新增 `tests/test_v23.py` 覆盖 v1.20 词性/内容/短语/义项）。
- **深度审计**：`reports/v1.18/deep_audit.json`：无重复、无非法字符、不规则词形探针 0 失败、词性空值 0、IPA/音节/音素数 0 空值；`pos_review` 已知探针 0 失败；115 个 CMU 多主重音仅披露不改写。
- **内容审计**：`reports/v1.18/core_content_audit.json`：1,595 条、0 问题。
- **AI 模拟真人预验证**（合成数据，非真人）：
  - 教师盲评：350 词 × 3 位 AI 模拟教师，α=0.8320、ICC=0.8814、相邻命中 98.00%、与 CJI Spearman 0.9556。
  - 儿童适龄：G1/G2 共 691 词，共识均分 4.529、适龄率 97.11%、20 词复核清单。
  - 学生试测：210 名 AI 模拟学生 × 42 题，Rasch 收敛，Rasch 难度与 CJI Spearman 0.9536。
- **真实人类外部效标**（Wang & Chen 2020 L2 AoA，CC BY 4.0，仅用汇总统计）：匹配 1,743/1,835（94.99%）；CJI vs L2 AoA Spearman 0.4677（95% CI 0.4273–0.5053），GAI 0.4739；熟悉度方向自检 −0.8243。

## 四、仍诚实保留的边界

- **原创释义仍不完整**：G3 40.8%、G4 7.5%、G5–G7 近乎 0；缺词不编造，仍以种子层为主。
- **单一主词性**：1,595 条释义对应的词及 v1.20 修正词均为单一主词性；未覆盖全部次要词性/多义项（多义项仅 52 条）。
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

发布：GitHub `goodfineday/cijie-grading`，tag `v1.20.0`，Release 附 wheel 与 sdist。