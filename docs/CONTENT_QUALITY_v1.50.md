# 词阶 CiJie v1.50 内容质量与学段缺口台账

本文件由 `scripts/content_quality_audit_v150.py` 生成；只读诊断，不修改冻结词库或算法。

## 1. 学段核心覆盖

| 学段 | 词库词数 | 原创核心 | 覆盖率 |
|---|---:|---:|---:|
| G1 | 400 | 400 | 100.00% |
| G2 | 400 | 400 | 100.00% |
| G3 | 1579 | 1579 | 100.00% |
| G4 | 1608 | 1608 | 100.00% |
| G5 | 2496 | 2496 | 100.00% |
| G6 | 3783 | 3395 | 89.74% |
| G7 | 5487 | 3529 | 64.32% |

## 2. G6/G7 词频分层覆盖

| 每学段取词频前 N | G6 | G7 |
|---:|---:|---:|
| 1750 | 100.00% | 100.00% |
| 2000 | 100.00% | 100.00% |
| 2250 | 100.00% | 100.00% |
| 2500 | 100.00% | 100.00% |
| 3000 | 95.43% | 100.00% |

## 3. 仍缺核心的高频词（前 30，按 zipf 降序）

- **G6**（剩余 388 词）：`adjoin`(2.57), `baseless`(2.57), `consign`(2.57), `dampen`(2.57), `jabber`(2.57), `likeable`(2.57), `oversee`(2.57), `retract`(2.57), `subvert`(2.57), `absolve`(2.56), `dignify`(2.56), `hothouse`(2.56), `atrophy`(2.55), `carouse`(2.55), `conspire`(2.55), `dualism`(2.55), `fixation`(2.55), `flawless`(2.55), `mythic`(2.55), `protrude`(2.55), `quatrain`(2.55), `truism`(2.55), `typify`(2.55), `unsettle`(2.55), `votive`(2.55), `baptize`(2.54), `cohesion`(2.54), `diagnose`(2.54), `ellipse`(2.54), `foment`(2.54)
- **G7**（剩余 1958 词）：`agnostic`(2.52), `awfulness`(2.52), `bluntness`(2.52), `conciliation`(2.52), `customarily`(2.52), `disconnect`(2.52), `dramatize`(2.52), `heartbeat`(2.52), `officiate`(2.52), `oscillation`(2.52), `tantamount`(2.52), `understudy`(2.52), `amorphous`(2.51), `appallingly`(2.51), `beneficiary`(2.51), `camaraderie`(2.51), `chaparral`(2.51), `confederation`(2.51), `cornbread`(2.51), `distillation`(2.51), `downloadable`(2.51), `embellishment`(2.51), `extemporaneous`(2.51), `generalise`(2.51), `gladiator`(2.51), `houseboat`(2.51), `invigorate`(2.51), `linguistics`(2.51), `longevity`(2.51), `marginal`(2.51)

## 4. 内部原创文本自检

- 核心例句：13407 条，唯一例句 13407 条，重复 0 条。
- 义项/短语：2365 条（义项 1071 / 短语 1294），重复短语 0 条。
- 8-gram 重复实例占比：0.18%（内部模板化参考，非外部查重）。
- 核心词学段与词库学段不一致：0 条。

## 5. 下一轮校准线索（不修改本轮冻结算法）

- **G7 高频待复判**：`consequently`(4.27)、`unfortunately`(4.26)、`considerably`(4.24)、`comparatively`(4.23)、`deliberately`(4.23)、`unconsciously`(4.23)
- **G6 低频待复判**：`aerosol`(0.59)、`airfield`(0.59)、`antigen`(0.59)、`aphid`(0.59)、`aquifer`(0.59)、`artwork`(0.59)、`avian`(0.59)、`avocado`(0.59)、`bagel`(0.59)、`bailout`(0.59)、`banger`(0.59)、`batik`(0.59)、`bikini`(0.59)、`biomass`(0.59)、`biome`(0.59)

## 6. 诚实边界

- 词频为本项目原创画像 CiJie-Original-Frequency-1.4；未引入 wordfreq 或任何新第三方词频/词表。
- 8-gram 仅做项目内部重复检查，不等同于外部查重结论。
- 词性/学段清单仅提供审校线索；主词库 IPA 仍为 CMUdict/Misaki + 人工校订（本轮暂不追求 IPA 完全自有版权）。
