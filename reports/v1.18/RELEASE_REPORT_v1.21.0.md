# 词阶 CiJie v1.21.0 发布报告

> 日期：2026-12-23。版本：**v1.21.0**（框架 CiJie-2.2 / CGF-1.4 / GAI-1.2，版本号独立递增）。本轮无外部教材/词典/商业词表输入；新增释义、例句、义项、短语与屈折规则均为原创。

## 一、本轮核心改进

1. **词性误标第二批根治（122 词）**：新增 `src/cijie/pos_review_v121.py`，覆盖 `-y/-ery/-ent/-ant/-ing` 等后缀规则造成的高频误标：
   - 名词改回：`assembly / butterfly / jelly / scenery / bakery / sergeant / eggplant / component / continent / constituent / ingredient / setting / funding / wrestling / offspring / understanding / lightning / rally / accent / clay` 等。
   - 动词改回：`prevent / represent / comply / multiply` 等。
   - 接入 `autolabel.py` 并于新词库重建后落库；`pos_blank_count=0`、词性覆盖 100%。
2. **原创释义/例句扩至 3,300 条（+1,705）**：
   - 新增 `core_content_g3_v121a–d.py`：G3 剩余 1,104 词全部补齐。
   - 新增 `core_content_g4_v121.py`（300 条）与 `core_content_g4_v121b.py`（100 条）。
   - 新增 `core_content_g5_v121.py`（100 条）与 `core_content_g5_v121b.py`（100 条）。
   - 补 `butterfly`（G2）。
   - 覆盖：G1 400/400、G2 292/292、G3 **1,864/1,864（100%）**全覆盖；G4 540/1,864（29.0%）；G5 204/2,773（7.4%）。
   - `audit_core_content.py`：3,300 条、`issue_counts={}`、`ok=true`。
3. **多义词与短语扩展**：
   - `senses_v121.py`：30 个常用词 × 2 义项，共 60 条。
   - `phrases_v121.py`：100 条常用短语。
   - 义项 52→**112 条**，短语 80→**180 条**；`data/cijie_senses_phrases.tsv` 导出 292 条。
4. **屈折词族层**：新增 `word_family.py`，以原创规则 + 常见例外表生成名词复数、动词第三人称单数/现在分词/过去式/过去分词、形容词比较级/最高级；只生成可靠屈折形式，**不自动编造派生词族**（如 decide→decision）。
5. **次要词性自动补全**：`grade_alignment.py` 在 `POS_SECONDARY` 缺省时采用原创义项中异于主词性的首个词性；`pos_secondary` 由 72 扩至 **100** 词。

## 二、实测数据（重建后）

| 指标 | 结果 |
|---|---|
| 词库规模 | 15,753 词（无重复、无非法字符） |
| 学段 G1–G7 | 400 / 292 / 1,864 / 1,864 / 2,773 / 3,431 / 5,129 |
| 绝对层 L1–L7 | 456 / 939 / 1,043 / 1,981 / 2,763 / 3,439 / 5,132 |
| 阶段 S1–S6 | 180 / 2,179 / 5,132 / 2,494 / 2,255 / 3,513；平均 CJI 58.42 |
| IPA | 100%（CMU 14,646 + Misaki 1,055 + 本项目 52） |
| 词性 | 100.00%（空值 0；v1.21 修正 122 词）；次要词性 100 词 |
| 语域 / 具象度 / 不透明性 | 49.71% / 99.71% / 1.98%（312 高阶词） |
| 主题非 general | 27.47%（4,328 词） |
| 内容标记 | none 15,660 / medium 50 / high 43 |
| 原创核心内容 | 3,300 条（G1/G2/G3 全覆盖，G4 29.0%，G5 7.4%） |
| 义项 / 短语 | 112 / 180 条 |

## 三、验证结果

- **单元测试**：191 项全部通过（新增 `tests/test_v24.py` 覆盖 v1.21 词性、核心内容总量、义项/短语、次要词性与屈折词族）。
- **深度审计**：`reports/v1.18/deep_audit.json`：无重复、无非法字符、不规则词形探针 0 失败、词性空值 0、IPA/音节/音素数 0 空值；`pos_review` 已知探针 0 失败；115 个 CMU 多主重音仅披露不改写。
- **内容审计**：`reports/v1.18/core_content_audit.json`：3,300 条、0 问题。
- **AI 模拟真人预验证**（合成数据，非真人）：
  - 教师盲评：350 词 × 3 位 AI 模拟教师，α=0.8457、ICC=0.8828、相邻命中 97.14%、与 CJI Spearman 0.9586。
  - 儿童适龄：G1/G2 共 692 词，共识均分 4.524、适龄率 97.11%、20 词复核清单。
  - 学生试测：210 名 AI 模拟学生 × 42 题，Rasch 收敛，Rasch 难度与 CJI Spearman 0.9485。
- **真实人类外部效标**（Wang & Chen 2020 L2 AoA，CC BY 4.0，仅用汇总统计）：匹配 1,743/1,835（94.99%）；CJI vs L2 AoA Spearman 0.4678（95% CI 0.4277–0.5053），GAI 0.4742；熟悉度方向自检 −0.8243。
- **学段预设重导出**：`reports/v1.18/school_presets/` 五套预设均达到目标（800/1,800/3,500/4,500/6,000）。

## 四、仍诚实保留的边界

- **原创释义仍不完整**：G4 29.0%、G5 7.4%、G6–G7 暂未覆盖；缺词不编造，仍以种子层为主。
- **单一主词性为主**：`pos_secondary` 仅 100 词；多义项仅 112 条，远未覆盖全部多义词。
- **派生词族未自动生成**：`word_family.py` 只做屈折变化；派生词族需人工核校词源，避免错误生成。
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

发布：GitHub `goodfineday/cijie-grading`，tag `v1.21.0`，Release 附 wheel 与 sdist。