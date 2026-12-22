# 学段对齐层 GAI-1.2（Grade Alignment Index）

## 1. 定位

CGF-1.4 回答「这个词本身有多难」；GAI-1.2 回答「在中国学生的英语学习路径中，它更适合放到哪个学段」。GAI **不复制任何教材目录、课标词表、考试大纲词表或机构词表**，只使用本项目词库中的数值字段与原创规则，输出可审计的学段建议。G1–G7 是**原创学段适配带**，不是官方对应；可用学段预设导出。

## 2. 公式

对词条 \(w\)：

\[
\text{ease}(w)=0.45\,e_{freq}+0.20\,e_{conc}+0.12\,e_{len}+0.13\,e_{reg}+0.10\,e_{pos}
\]

\[
GAI(w)=100\left(0.60\cdot \frac{CJI(w)}{100}+0.40\cdot(1-\text{ease}(w))\right)
\]

- \(e_{freq}=\mathrm{clip}((\text{zipf}-2)/5,0,1)\)：高频更容易早学；
- \(e_{conc}=\mathrm{clip}((\text{concreteness}-1)/4,0,1)\)：具体词更容易早学；
- \(e_{len}=\mathrm{clip}(1-(\max(0,L-2))/10,0,1)\)：短词更容易早学；
- \(e_{reg}\)：everyday=1.0，school=0.75，formal=0.40，academic=0.15，缺失=0.5；
- \(e_{pos}\)：功能词=1.0，num=0.85，noun=0.70，adj=0.60，verb=0.55，adv=0.45，phrase=0.35，idiom=0.20，缺失=0.5。

缺失标注用中性值，并写入 `gai_missing`；不假装精确。

## 3. 绝对难度层 L1–L7（v1.18 新增，不随扩容漂移）

固定切点 `LEVEL_CUTS = (32.0, 37.0, 43.5, 50.0, 57.0, 68.0)`：

| 层 | GAI 区间 | 中文名 | 英文名 |
|---|---|---|---|
| L1 | < 32.0 | 启蒙层 | Emergent |
| L2 | 32.0–37.0 | 基础层 | Foundation |
| L3 | 37.0–43.5 | 发展层 | Developing |
| L4 | 43.5–50.0 | 进阶层 | Intermediate |
| L5 | 50.0–57.0 | 拓展层 | Upper |
| L6 | 57.0–68.0 | 学术层 | Academic |
| L7 | ≥ 68.0 | 专业层 | Specialized |

`level` 是词的稳定属性：词库扩容时，同一 GAI 仍落在同一层。G1/G2 另有儿童池约束，因此低龄带不是简单按 GAI 切分。

## 4. 分配算法（v1.18 默认）

1. **G1（400 词）**：从 `child_language.py` 的儿童池按 `child_tier`（0 早阶核心、1 儿童核心、2 儿童主题）与儿童分选词；`child_tier=3` 的通用高频词不进入低龄带；`content_flag` 为 medium/high 或成人概念排除表中的词不进入。
2. **G2（至多 400 词）**：继续从儿童池的 tier 0–2 选；本版可用池共 683 词，G2 实际 283 词。儿童池不足时不兜底成人词，宁缺毋滥。
3. **G3**：其余词中 `level` 为 L1–L3 的衔接层（含少量未进 G1/G2 的儿童主题词）。
4. **G4–G7**：按 `level` 归入同层，再应用内容敏感最低学段地板：`medium → G4`、`high → G5`；不会把所有敏感词都堆入 G7。
5. 每个词同时输出 `level`、`grade_band`、`child_eligible`、`child_tier`、`child_score`、`child_reasons`、`pos_secondary`、`lemma`。

旧版“按全库 GAI 排序后固定配额切段”仍可通过显式 `quotas=` 调用，仅用于兼容导出与测试，不再是默认构建路径。

## 5. 默认配额与累计上限

| 代码 | 学段 | 默认配额 | 累计 | 说明 |
|---|---|---:|---:|---|
| G1 | 小学低段（1–2 年级） | 400 | 400 | 儿童池 tier 0/1 |
| G2 | 小学中段（3–4 年级） | 400 | 800 | 儿童池 tier 1/2；本版 283 |
| G3 | 小学高段（5–6 年级） | 1,500 | 2,300 | 剩余 L1–L3 与儿童主题词 |
| G4 | 初中（7–9 年级） | 1,800 | 4,100 | L4 为主；medium 地板 |
| G5 | 高中（10–12 年级） | 2,400 | 6,500 | L5 为主；high 地板 |
| G6 | 大学基础 / 四六级核心 | 3,500 | 10,000 | L6 |
| G7 | 学术与专业拓展 | 5,753 | 15,753 | L7 |

默认配额合计 15,753，与 v1.18 词库规模一致；学段带边界按规则自动生成，不是官方课标。

### 学段导出预设（`school-presets`）

| 预设 | 标签 | 累计上限 | 最高带 | 排除内容标记 |
|---|---|---:|---|---|
| `primary_core` | 小学核心 | 800 | G3 | high/medium |
| `junior_core` | 初中核心 | 1,800 | G4 | high/medium |
| `senior_core` | 高中核心 | 3,500 | G6 | high |
| `cet4_core` | CET4 核心 | 4,500 | G6 | 不排除 |
| `cet6_core` | CET6 核心 | 6,000 | G7 | 不排除 |

预设只是本库的分层截取顺序（G1→G7，带内按 `grade_rank`），不是任何官方词表。导出示例：

```powershell
$env:PYTHONPATH = "src"
python -m cijie school-presets --input data/cijie_lexicon.tsv --out-dir reports/v1.18/school_presets
```

## 6. 命令

```powershell
$env:PYTHONPATH = "src"
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --summary reports/v1.18/grade_alignment.json --json
python -m cijie school-presets --input data/cijie_lexicon.tsv --preset primary_core --out-dir exports --json
```

新版 `scripts/build_lexicon.py` 已内置 GAI，重建的 `data/cijie_lexicon.tsv` 直接包含 `gai`、`grade_band`、`level`、`l2_zh_load`、`theme`、`content_flag`、`lemma`、`pos_secondary`、`child_*` 列。

## 7. 诚实局限

1. GAI 是透明启发式，不是心理测量量表；没有真实年龄习得常模、儿童语料频率或教师评分常模。
2. 学段预设是产品分段参数，不是任何教材/课标的官方词量；用于正式商业教材前仍需真实教师复核。
3. `register`、`opacity` 等输入字段部分为自动标注/未复核；GAI 继承其不确定性。
4. 多义词、短语、词族尚未按义项拆分；v1.18 增加 `pos_secondary` 与高置信 `lemma` 映射，但主词库仍是一词一条。
5. 内容敏感词表是产品安全默认，不是价值判断或审查；派生匹配降低漏标但不保证穷尽，教师可按场景覆盖。
6. G2 283 词仍可能有边缘成人/抽象词；G1/G2 已做儿童池与显式排除治理，但不等同于逐词人工审定。