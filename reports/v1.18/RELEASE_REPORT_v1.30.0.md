# 词阶 CiJie v1.30.0 发布报告

**发布日期**：2026-12-23  
**版本**：v1.30.0（算法继续冻结 **CGF-1.4**，框架 **CiJie-2.2**）  
**一句话**：把 v1.29 跑通的「公版文本 + 原创语料」自有词频画像正式设为**默认**——默认词库、默认构建、默认评测/诊断全部摆脱 `wordfreq`；同时如实披露效标下降、学段漂移与剩余第三方成分（IPA）。

## 1. 本轮做了什么

| 项目 | 交付 | 状态 |
|---|---|---|
| P0 默认词库含 wordfreq 派生值 | `data/cijie_lexicon.tsv` 与 `src/cijie/data/cijie_lexicon.tsv` 重建为自有词频版本（15,753 词，SHA-256 `ACB34A95…`）；`zipf` 仅来自 CiJie-Original-Frequency-1.0 | ✅ 许可问题清零（词频维度） |
| P0 默认构建依赖 wordfreq | `scripts/build_lexicon.py` 默认 `--zipf-map data/own_corpus/own_frequency_profile.tsv`，删除 wordfreq 回退；`pyproject.toml` 移除 `freq = ["wordfreq==3.1.1"]`，`lexicon` 仅留 eng-to-ipa / misaki | ✅ |
| P0 库内自动调用 wordfreq | 新增 `src/cijie/frequency.py`；benchmark / autolabel-eval / validate --nested / diagnostics / calibrate-reliability / probability_calibration_from_lexicon 默认用随包词库自有 zipf，只有显式 `use_wordfreq=True` 才走兼容路径 | ✅ |
| P0 来源台账/许可声明 | `provenance.py` 以 `own_frequency_profile` 取代 `wordfreq_zipf`；第三方声明不再列 wordfreq；更新 `docs/IP_AND_LICENSING_v1.22.md`、`docs/WORDFREQ_EXIT_PLAN_v1.27.md` | ✅ |
| P1 新学段下的核心内容覆盖 | 新增 `fireside`、`overcoat` 两条 G2 原创释义/例句 → 核心内容 **8,315 条**；G1 400/400、G2 273/273 全覆盖；G3 99.83% / G4 97.22% / G5 79.79% / G6 40.77% / G7 15.73% | ✅ 已披露新覆盖率 |
| P1 审计与样例 | `scripts/audit_own_default_v130.py` → `reports/v1.18/own_default_v130.json`；新默认重生成 `materials_sample_v130_g2/`、`..._g6/` 样例包 | ✅ |
| P1 高阶词回归检查 | 高阶检查集 119 词：达标率 95.8%（5 词落回 S4）、S5/S6 84.87%、平均 CJI 70.5 | ⚠️ 较旧画像 99.2% 下降，如实保留 |
| P2 义项/短语、G6/G7 核心内容、真人效标、律师/软著/商标 | 本轮未扩充/未实施 | ⏳ 如实保留 |

## 2. 关键数字（新旧对照）

| 指标 | v1.29 旧默认（wordfreq 派生） | v1.30 新默认（自有词频） |
|---|---|---|
| `zipf` 覆盖 | 15,753 / 15,753 | 14,743 / 15,753 = **93.59%**（1,010 词回退 1.0） |
| 外部 L2 AoA（n=1,743） | 0.4678 | **0.4382**（95% CI 0.3971–0.4765），Δ −0.0296 |
| CJI 新旧 Spearman | — | 0.9271（平均绝对差 4.63，最大 32.8） |
| 学段分布 | 400 / 292 / 1,864 / 1,864 / 2,773 / 3,431 / 5,129 | **400 / 273 / 1,783 / 1,728 / 2,370 / 3,370 / 5,829** |
| 学段变化词数 | — | 5,176 |
| 核心原创内容 | 8,313 条；G1–G5 100% | **8,315 条**；G1 100% / G2 100% / G3 99.83% / G4 97.22% / G5 79.79% / G6 40.77% / G7 15.73% |
| 锚点基准（默认自有词频） | — | ρ 0.9653、精确 74.67%、相邻 99.33%、各阶均值单调递增 |
| 高阶检查集 | 达标 99.2%、S5/S6 94.96% | 达标 95.8%、S5/S6 84.87%、平均 CJI 70.5 |
| 测试 | 222 项 | **228 项通过** |

## 3. 诚实保留的边界

1. **不是绝对“零风险”**：词频已完全自有，但音标仍主要来自 CMUdict（BSD 风格声明）与 Misaki（Apache-2.0）转换结果，商用请保留 `THIRD_PARTY_NOTICES`；外部效标（CC BY 4.0）仅在报告以聚合统计出现。
2. **效标下降**：0.4382 < 0.4678，属中等相关；不得宣称优于旧画像或“专八全覆盖”。
3. **现代词缺口**：1,010 个未覆盖词（website/podcast/pizza/soccer/smartphone 等）使用保守回退 zipf=1.0，主要集中在 G6/G7。
4. **罕见书面词偏高**：florid / pariah / reprobate / stalwart / surfeit 5 词落回 S4，公版文学语料的时代/文体偏差仍在。
5. **学段漂移**：5,176 词学段改变，G5 及以上核心内容覆盖下降；教师/用户需按新 `grade_band` 重新取词。
6. **义项/短语、G6/G7 核心内容、真人验证、律师复核/软著/商标**：仍未完成。
7. **Git 历史**：v1.29.0 及更早提交仍包含 wordfreq 派生数值的旧词库；对外发布与商用请以 v1.30.0 及之后的 tag/Release 资产为准（如要彻底清除历史需重写 Git 历史并强推）。

## 4. 交付物清单

- 数据：`data/own_corpus/own_frequency_profile.tsv`（规范自有词频表）、`data/cijie_lexicon.tsv`、`src/cijie/data/cijie_lexicon.tsv`
- 新脚本：`scripts/audit_own_default_v130.py`
- 修改脚本：`scripts/build_lexicon.py`（默认自有词频、删除 wordfreq 回退）
- 新模块：`src/cijie/frequency.py`
- 修改模块：`src/cijie/benchmark.py`、`src/cijie/cli.py`、`src/cijie/diagnostics.py`、`src/cijie/reliability.py`、`src/cijie/provenance.py`、`src/cijie/core_content.py`
- 报告：`reports/v1.18/own_default_v130.json`、`reports/lexicon_v1/summary.json`、`reports/v1.18/lexicon_summary_v129_wordfreq_archive.json`（旧基线归档）
- 文档：`docs/OWN_FREQUENCY_v1.30.md`、`CHANGELOG.md`、`README.md`、`docs/WORDFREQ_EXIT_PLAN_v1.27.md`、`docs/IP_AND_LICENSING_v1.22.md`、`docs/OWN_PD_FREQUENCY_v1.29.md`
- 样例：`reports/v1.18/materials_sample_v130_g2/`、`reports/v1.18/materials_sample_v130_g6/`
- 测试：新增 `tests/test_v33.py`，同步 v18/v21/v23–v33 的分布/版本断言；全量 **228 项测试通过**