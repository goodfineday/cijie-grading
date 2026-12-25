# 词阶 CiJie v1.48 内容质量与学段缺口台账

本文件由 `scripts/content_quality_audit_v148.py` 生成；只读诊断，不修改冻结词库或算法。

## 1. 学段核心覆盖

| 学段 | 词库词数 | 原创核心 | 覆盖率 |
|---|---:|---:|---:|
| G1 | 400 | 400 | 100.00% |
| G2 | 400 | 400 | 100.00% |
| G3 | 1579 | 1579 | 100.00% |
| G4 | 1608 | 1608 | 100.00% |
| G5 | 2496 | 2496 | 100.00% |
| G6 | 3783 | 3145 | 83.14% |
| G7 | 5487 | 2879 | 52.47% |

## 2. G6/G7 词频分层覆盖

| 每学段取词频前 N | G6 | G7 |
|---:|---:|---:|
| 1750 | 100.00% | 100.00% |
| 2000 | 99.00% | 99.70% |
| 2250 | 98.27% | 99.20% |
| 2500 | 95.48% | 97.12% |
| 3000 | 87.10% | 86.33% |

## 3. 仍缺核心的高频词（前 30，按 zipf 降序）

- **G6**（剩余 638 词）：`epilepsy`(3.23), `tally`(3.22), `bristly`(3.21), `underwood`(3.19), `chastity`(3.18), `gilding`(3.18), `burgundy`(3.17), `burlesque`(3.16), `smithy`(3.16), `portage`(3.15), `harangue`(3.14), `sluice`(3.14), `stanch`(3.14), `avenging`(3.13), `fineness`(3.13), `sunbonnet`(3.13), `celerity`(3.11), `sisterly`(3.11), `betrothal`(3.10), `crabbed`(3.10), `carnage`(3.08), `beehive`(3.07), `conjugal`(3.07), `gravelly`(3.07), `priestly`(3.07), `radish`(3.07), `firebrand`(3.05), `steerage`(3.05), `bilious`(3.03), `cornice`(3.03)
- **G7**（剩余 2608 词）：`hungarian`(3.25), `dismissing`(3.23), `compassionate`(3.18), `bloodless`(3.15), `consummation`(3.15), `reparation`(3.15), `incarnation`(3.14), `unpleasantness`(3.12), `assassination`(3.11), `inadvertently`(3.06), `mathematician`(3.05), `unpretentious`(3.05), `commiseration`(3.04), `courageously`(3.03), `displease`(3.03), `enlistment`(3.03), `excusable`(3.03), `gooseberry`(3.03), `immobility`(3.03), `inactivity`(3.03), `jellyfish`(3.03), `mediocrity`(3.03), `postponement`(3.03), `secretive`(3.03), `sportsmanship`(3.03), `botanical`(3.02), `contemplative`(3.02), `defenseless`(3.02), `enactment`(3.02), `groundless`(3.02)

## 4. 内部原创文本自检

- 核心例句：12507 条，唯一例句 12507 条，重复 0 条。
- 义项/短语：2365 条（义项 1071 / 短语 1294），重复短语 0 条。
- 8-gram 重复实例占比：0.21%（内部模板化参考，非外部查重）。
- 核心词学段与词库学段不一致：0 条。

## 5. 下一轮校准线索（不修改本轮冻结算法）

- **G7 高频待复判**：`consequently`(4.27)、`unfortunately`(4.26)、`considerably`(4.24)、`comparatively`(4.23)、`deliberately`(4.23)、`unconsciously`(4.23)
- **G6 低频待复判**：`aerosol`(0.59)、`airfield`(0.59)、`antigen`(0.59)、`aphid`(0.59)、`aquifer`(0.59)、`artwork`(0.59)、`avian`(0.59)、`avocado`(0.59)、`bagel`(0.59)、`bailout`(0.59)、`banger`(0.59)、`batik`(0.59)、`bikini`(0.59)、`biomass`(0.59)、`biome`(0.59)

## 6. 诚实边界

- 词频为本项目原创画像 CiJie-Original-Frequency-1.4；未引入 wordfreq 或任何新第三方词频/词表。
- 8-gram 仅做项目内部重复检查，不等同于外部查重结论。
- 词性/学段清单仅提供审校线索；主词库 IPA 仍为 CMUdict/Misaki + 人工校订（本轮暂不追求 IPA 完全自有版权）。
