# 词阶 CiJie v1.52 内容质量与学段缺口台账

本文件由 `scripts/content_quality_audit_v152.py` 生成；只读诊断，不修改冻结词库或算法。

## 1. 学段核心覆盖

| 学段 | 词库词数 | 原创核心 | 覆盖率 |
|---|---:|---:|---:|
| G1 | 400 | 400 | 100.00% |
| G2 | 400 | 400 | 100.00% |
| G3 | 1579 | 1579 | 100.00% |
| G4 | 1608 | 1608 | 100.00% |
| G5 | 2496 | 2496 | 100.00% |
| G6 | 3783 | 3783 | 100.00% |
| G7 | 5487 | 3641 | 66.36% |

## 2. G6/G7 词频分层覆盖

| 每学段取词频前 N | G6 | G7 |
|---:|---:|---:|
| 1750 | 100.00% | 100.00% |
| 2000 | 100.00% | 100.00% |
| 2250 | 100.00% | 100.00% |
| 2500 | 100.00% | 100.00% |
| 3000 | 100.00% | 100.00% |

## 3. 仍缺核心的高频词（前 30，按 zipf 降序）

- **G6**（剩余 0 词）：
- **G7**（剩余 1846 词）：`calamitous`(2.45), `chamomile`(2.45), `communism`(2.45), `concomitant`(2.45), `drumstick`(2.45), `grapefruit`(2.45), `infringe`(2.45), `landslide`(2.45), `neutralize`(2.45), `persimmon`(2.45), `reopening`(2.45), `rereading`(2.45), `separator`(2.45), `spaceship`(2.45), `summarise`(2.45), `transcend`(2.45), `transmute`(2.45), `untangle`(2.45), `apostrophe`(2.44), `astrology`(2.44), `captious`(2.44), `compendium`(2.44), `comprehensively`(2.44), `metaphorical`(2.44), `passivity`(2.44), `shareholder`(2.44), `tolerantly`(2.44), `vegetarian`(2.44), `zoologist`(2.44), `acquittal`(2.43)

## 4. 内部原创文本自检

- 核心例句：13907 条，唯一例句 13907 条，重复 0 条。
- 义项/短语：2680 条（义项 1171 / 短语 1509），重复短语 0 条。
- 8-gram 重复实例占比：0.17%（内部模板化参考，非外部查重）。
- 核心词学段与词库学段不一致：0 条。

## 5. 下一轮校准线索（不修改本轮冻结算法）

- **G7 高频待复判**：`consequently`(4.27)、`unfortunately`(4.26)、`considerably`(4.24)、`comparatively`(4.23)、`deliberately`(4.23)、`unconsciously`(4.23)
- **G6 低频待复判**：`aerosol`(0.59)、`airfield`(0.59)、`antigen`(0.59)、`aphid`(0.59)、`aquifer`(0.59)、`artwork`(0.59)、`avian`(0.59)、`avocado`(0.59)、`bagel`(0.59)、`bailout`(0.59)、`banger`(0.59)、`batik`(0.59)、`bikini`(0.59)、`biomass`(0.59)、`biome`(0.59)

## 6. 诚实边界

- 词频为本项目原创画像 CiJie-Original-Frequency-1.4；未引入 wordfreq 或任何新第三方词频/词表。
- 8-gram 仅做项目内部重复检查，不等同于外部查重结论。
- 词性/学段清单仅提供审校线索；主词库 IPA 仍为 CMUdict/Misaki + 人工校订（本轮暂不追求 IPA 完全自有版权）。
