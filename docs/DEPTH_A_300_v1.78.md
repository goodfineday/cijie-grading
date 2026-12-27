# 小升初衔接 300 词 A 级深度样板（v1.78）

> 数据：`reports/v1.18/launch_pack_v178.json`、`reports/v1.18/depth_a_300_v178.tsv`、`reports/v1.18/learning_loop_build_v178.json`
>
> 全部内容为项目 AI 辅助原创并经规则校验，`synthetic=true / human_review=false`，仍待真人教师复核；无真实学生数据。本样板是产品起步样板，不是官方词表，也不是对整个 Top 2,000 的完成声明。

## 1. 选词口径（可复现）

- **来源池**：`junior_core` 预设中的教学 `depth` 实词（名词/动词/形容词），排除 `content_flag` 为 `high/medium` 的词；
- **编辑排除表**：103 个仅用于学习端选词的排除项，分三类：
  1. 疑似屈折形 / 同形词元数据（如 `thought`、`found`、`lay`、`felt`、`used`、`left`、`means` 等），优先留在识别/回退层；
  2. 文学 / 历史 / 宗教语境或旧式称呼（如 `sir`、`lord`、`chapter`、`fellow`、`captain`、`queen`、`maid` 等）；
  3. 歧义或起步优先级较低（如 `bill`、`chief`、`pride`、`vast`、`firm`、`self`、`further` 等）。
- **词性配额**：名词 140 / 动词 90 / 形容词 70，合计 300；避免纯按 GAI 升序时名词占满词包（初版无配额时名词 254 / 动词 16 / 形容词 30，已废弃）。
- **每类排序**：`zipf − 0.15 × max(0, grade − 3)` 降序，同分按 GAI、字母序；
- **学习顺序**：合并后按 GAI 升序、同 GAI 按 zipf 降序、再按字母序稳定排序（与离线 HTML 的 JS 计划器完全一致）。
- **不改动词库**：完整词库仍为 15,753 词；核心内容 15,753、用法 3,145、义项/短语 4,535、短文 91 均未变化。

## 2. 300 词构成

| 维度 | 结果 |
|---|---|
| 总词数 | 300 |
| 学段带 | G1 115 · G2 80 · G3 101 · G4 4 |
| 词性 | 名词 140 · 动词 90 · 形容词 70 |
| 核心释义 / 原创例句 / 中文译文 | 300 / 300 / 300 |
| 用法提示（含搭配 + 中文易错点） | 300 / 300 |
| 词义四选一检索题 | 300 / 300（四个选项均去重） |
| 例句完形四选一检索题 | 300 / 300（四个选项均去重） |
| 至少具备义项或短语之一 | 300 / 300（A 级起步教学完整 100%） |
| 同时具备义项与短语 | 242 / 300（80.67%） |
| 缺义项 | 28 词 |
| 缺短语 | 30 词 |
| 义项与短语都缺 | 0 词 |

> 数据字段：`with_sense=272`、`with_phrase=270`；`reports/v1.18/depth_a_300_v178.tsv` 的 `a_depth_complete=True` 共 242 行（双层完整口径）。
> 口径说明：`depth_basic_complete=300` 指“核心释义 + 译文 + 用法 + 双题型检索 + 至少一层深度（义项或短语之一）”；`depth_both_complete=242` 指“义项与短语两层都具备”。两者在 `reports/v1.18/learning_loop_build_v178.json` 中分开报告，避免把“至少一层”误读成“两层都全”。

## 3. 学习顺序前 30 词

`man, home, head, face, set, hand, room, child, side, house, air, place, night, bed, sea, son, name, girl, sun, water, fire, dog, year, top, heart, book, town, eye, hour, light`

后 20 词：

`forget, sense, desire, interest, feeling, public, chance, truth, general, reason, company, afternoon, present, remember, question, business, different, possible, beautiful, understand`

完整 300 行（含每词 GAI、zipf、义项数、短语数、缺口层）见 `reports/v1.18/depth_a_300_v178.tsv`。

## 4. 与学习闭环的对接

- 300 词全部进入离线学习应用的词卡、词义题、完形题与 28 天计划池；
- 12 题定级从这 300 词中按 G2/G3/G4 均衡抽取：4 + 4 + 4，词义题 6、完形题 6；
- 分层阅读只选 v1.77 审计 ≥95% 的 6 篇 G3/G4 短文：
  - G3：《A Kite in the Afternoon》100.00%、《The Bean Tent》98.68%、《A Bird on the Balcony》98.65%
  - G4：《The Corner Mirror》100.00%、《A Quiet Hour》98.67%、《A Weather Warning》98.53%
- 300 行原创录音脚本：`reports/v1.18/audio_recording_script_v178.tsv`；当前 `dist/` 中音频文件 0 个。

## 5. 仍然存在的缺口（不掩盖）

1. **义项/短语双层完整度只有 80.67%**：28 词缺义项、30 词缺短语（互不重叠），例如 `bed`/`sea`/`dog`/`year` 缺义项，`sun`/`arm`/`father`/`camp` 缺短语；下一轮优先补齐这 58 条缺口，而不是继续扩尾部词条。
2. **词表范围仍只是 300 词起步样板**：`junior_core` 的 `depth` 目标为 1,454 词（v1.77 口径），其余高频词的 A 级深度仍需按缺口队列继续做；Top 2,000/3,000 的“教透”尚未完成。
3. **学段带以 G1–G3 为主**：G4 仅 4 词，因为 `junior_core` 中 G4+ 高频 depth 实词本就较少；面向初一/初二提升需要另建更高学段学习包或允许跨预设选词。
4. **没有真人复核**：300 词的准确性、自然度、适龄性与译文仍需教师抽评；本版本提供空白试点工具包，不提供伪造的真人评分。
5. **音频未录制**：只有录音脚本与设备本地朗读，没有项目原创音频文件。

## 6. 下一步（按优先级）

1. 用 `dist/cijie-v1.78-real-pilot-kit.html` 找 1 位教师试读 20–30 条，并完成 A/B 前后测小样本预试点（仅作可行性，不作效果宣传）；
2. 补齐 300 词中 58 条义项/短语缺口，并把同一口径复制到 `primary_core` 与 `junior_basic` 的起步 300 词；
3. 录制/买断授权 300 条音频，保留授权凭证，升级音频状态；
4. 修复 G1/G2 低于 95% 可解码性的短文，再扩展每学段阅读阶梯。