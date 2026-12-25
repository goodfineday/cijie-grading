# 词阶 CiJie v1.62.0 升级说明

> 版本：`1.62.0`；算法规范：CGF-1.4 / GAI-1.2；词频画像：CiJie-Original-Frequency-1.4；数据契约：`cijie-data-contract-1.1`。
> 本版不改变冻结的 CGF-1.4 打分公式，重点修三处上一轮审计指出的系统性短板：**学段预设选词偏差、用法易错层数据/校验错误、对外文档与元数据陈旧**。

## 1. 为什么要升级

v1.61 的核心内容与用法覆盖已经到位，但审计发现：

1. **学段预设选词存在结构性偏置**：旧策略对 22 个话题统一 `+0.65`、对 base 词 `+0.20`、对种子词 `+10`，导致初中预设漏掉 `ability / prepare / decide / argue / borrow / useful` 等高频基础词，而部分低频/边缘词被话题加分顶进预设；四套原创探针的初中覆盖只有 62.09%，高中 83.96%，高中进阶 67.97%。
2. **用法层有 4 条硬错误**：`hard` 搭配误标为 `hardly ever`（派生副词被当作词头屈折）、`spend time doing` 例句不含词头、`Mother's Day` 大小写错误、`serious + noun` 例句用了 `seriously`。旧校验只查字段和重复，拦不住这类错误；学段带只按词头算，未取 `max(词头学段, 搭配实词最高学段)`；词性存在 `adjective/adverb/determiner/...` 全称与 `adj/adv/det/...` 简写混用。
3. **对外口径陈旧**：`CITATION.cff` 许可仍写单一 MIT/CC、摘要还是旧统计；`NOTICE` 仍逐版本追加旧补充；Data Card / Model Card 还写“人工抽检/人工核定”与 `human_review=false` 矛盾；README 当前状态停在 v1.54，SDK 文档停在 v1.58；旧探针数字仍被引用。

## 2. 学段预设：`policy="v1.62"` 锚点优先

代码位置：`src/cijie/grade_alignment.py`。

- 新增 9 档原创锚点池 `STAGE_ANCHORS_V162`（小学沿用现有儿童池，初高中/CET 新增 `_JUNIOR_MODERN_V162` 11 词与 `_SENIOR_MODERN_V162` 13 词），每档带 `cji_cap` 上限。
- `senior_elective / cet4_core / cet6_core` 的锚点 CJI 上限为 90，纳入 13 个现代主题锚点（含 `technology / globalization / sustainable`）；低阶档仍用 55–80 上限防止过难词硬塞。
- 排序分改为 `curriculum_priority_v162(row) = zipf + 0.10(base)/0.02(derived) − 0.50(inflected/proper/abbreviation) + 0.03(academic)`；删除 22 话题统一 `+0.65`、base `+0.20`、种子 `+10`。
- 默认 `select_school_preset(rows, preset="primary_core", policy="v1.62")` 步骤：
  1. 锁定 G1/G2（儿童池，已有策略不变）；
  2. 按锚点顺序纳入未锁定且 `cji <= cji_cap` 的锚点词；
  3. 剩余席位按 `curriculum_priority_v162` 降序补齐，优先 base/derived，排除屈折/专名/缩写；不足时再回退全体；
  4. 最终 G1/G2 在前，其余按 `(-priority, cji, word)` 排序。
- 兼容：`policy="v1.59"`（也接受 `"v159"` / `"legacy"`）走保留的 `_select_school_preset_v159`；未知 policy 抛 `ValueError`。`primary_basic` / `primary_core` 结果不变（500 / 800）。
- 结果（`reports/v1.18/curriculum_alignment_v162.json`）：

| 预设 | 词量 | G1/G2/G3/G4/G5/G6/G7 | CJI 均值 / 中位数 |
|---|---:|---|---|
| `primary_basic` | 500 | 400/100/0/0/0/0/0 | 34.59 / 32.9 |
| `primary_core` | 800 | 400/400/0/0/0/0/0 | 35.88 / 33.55 |
| `junior_basic` | 1,600 | 400/400/581/99/97/23/0 | 38.19 / 36.5 |
| `junior_core` | 1,800 | 400/400/699/125/125/44/7 | 38.80 / 36.7 |
| `senior_compulsory` | 2,100 | 0/0/862/189/190/59/0 | 39.07 / 37.2 |
| `senior_basic` | 3,000 | 0/0/1,272/346/350/225/7 | 41.07 / 38.4 |
| `senior_selective` | 3,100 | 0/0/1,299/360/367/258/16 | 41.46 / 38.7 |
| `senior_core` | 3,500 | 0/0/1,377/477/467/317/62 | 42.64 / 40.0 |
| `senior_elective` | 4,200 | 0/0/1,489/624/665/453/169 | 44.55 / 41.95 |
| `cet4_core` | 4,500 | 0/0/1,512/717/756/496/219 | 45.16 / 42.7 |
| `cet6_core` | 6,000 | 0/0/1,536/1,156/1,108/812/588 | 48.13 / 46.0 |

- 探针覆盖：小学 **100%**、初中 **99.35%**（152/153，唯一缺 `fear`：`content_flag=medium` 被小学/初中预设按设计排除）、高中 **100%**、高中进阶 **100%**。这是原创方向性探针，不是官方词表覆盖率。
- 诚实边界：G2 均值 37.90 略高于 G3 37.14（差约 0.76，bootstrap 95% CI 跨 0），中位数方向正常（35.35 < 37.4）；未为指标好看而调分。

## 3. 用法易错层：源头修复 + 全量规范化

- 源头修复：
  - `usage_notes_v153.py`：`hard|adjective|hard to do|很难做|hard to do 中 hard 是形容词，后接动词原形|neutral|This question is hard to answer.`；`spend time doing` 例句改为 `She spends her time reading every evening.`。
  - `usage_notes_v154.py`：`Mother's Day`。
  - `usage_notes_v161_d.py`：`serious + noun` 例句改为 `This is a serious problem for the whole team.`。
- 全量重建（`scripts/export_usage_v162.py`）：1,311 行 / 1,079 词；词性统一受控简写（article→art、auxiliary→aux、determiner→det、conjunction→conj、preposition→prep、pronoun→pron、adverb→adv、adjective→adj、interjection→interj、numeral/number→num）；`grade_band = max(词头学段, 搭配实词最高学段)`；`origin=cijie_original_synthetic_v1.52-v1.62`，仍 `synthetic=true / human_review=false`。
- 校验升级（`src/cijie/usage_notes.py`）：
  - 字段完整性 / 重复 key / 中文含汉字 / 受控词性；
  - `contains_head_word(collocation, word)`：屈折形（含双写辅音与不规则动词表）可接受，`-ly` 派生不接受；
  - 节日所有格 `'s Day` 大小写；`grade_band` 合法且 ≥ 词头学段；例句含词头（非子串）；语域合法。
- 新分布：学段带 `G1 194 / G2 216 / G3 514 / G4 128 / G5 175 / G6 56 / G7 28`；词性 `adj 177 / adv 98 / art 4 / aux 15 / conj 16 / det 28 / interj 5 / modal 12 / noun 479 / num 19 / prep 51 / pron 43 / verb 364`。
- 审计（`reports/v1.18/quality_audit_v162.json`）：`passed=true`；validation 0、例句重复 0、学段带低于词头 0、非规范词性 0；高频覆盖 top500 100% / top1000 99.8% / top2000 51.8% / top3000 35.0%；AI 模拟教师全量 1,311 条审校通过、失败 0（**AI 模拟，不是真人**）。

## 4. 对使用者的影响

- **升级后无需改调用代码**：默认 `select_school_preset` 输出会变化（除小学两档）；依赖旧默认结果的测试或下游缓存请显式传 `policy="v1.59"` 或重建学习包。学习包已重建至 `dist_data/cijie-1.62.0/stage_packs/`（11 档 / 31,100 行，含用法 10,123 行）。
- **数据契约**：路径由 `dist_data/cijie-1.61.0/` 改为 `dist_data/cijie-1.62.0/`；schema 仍 `cijie-data-contract-1.1`，字段未破坏性变更；`NOTICE` 与根目录同步。
- **文档与元数据**：`CITATION.cff` 的 `license` 改为 `other-open`（代码 MIT + 内容 CiJie Original Content License 1.0 分层说明）；`NOTICE` / `.zenodo.json` 重写为当前口径；Data Card / Model Card / SDK / README / ROADMAP / CHANGELOG 更新到 1.62.0。

## 5. 未完成事项（诚实边界）

- 没有真实学生数据；真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成。
- 全部内容 `synthetic=true / human_review=false`；例句中文译文仍为 0 条；AI 辅助生成内容的可版权性需按当地法律与平台规则评估。
- IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。
- 11 档预设与四套探针为原创可配置工具，不是官方课标词表；G2/G3 均值轻微倒挂继续披露。