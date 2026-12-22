# 学段对齐层 GAI-1.1（Grade Alignment Index）

## 1. 定位

CGF-1.4 回答「这个词本身有多难」；GAI-1.1 回答「在中国学生的英语学习路径中，它更适合放到哪个学段」。

GAI **不复制任何教材目录、课标词表、考试大纲词表或机构词表**。它只使用本项目词库中的数值字段和原创规则，输出可审计的学段建议。G1–G7 是**原创默认配额**，不是官方对应；可以按产品目标覆盖。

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

缺失的标注用中性值，并把字段名写入 `gai_missing`；不假装精确。

## 3. 学段配额（默认值）

| 代码 | 学段 | 默认配额 | 累计 |
|---|---|---:|---:|
| G1 | 小学低段（1–2 年级） | 400 | 400 |
| G2 | 小学中段（3–4 年级） | 800 | 1,200 |
| G3 | 小学高段（5–6 年级） | 1,100 | 2,300 |
| G4 | 初中（7–9 年级） | 1,800 | 4,100 |
| G5 | 高中（10–12 年级） | 2,400 | 6,500 |
| G6 | 大学基础 / 四六级核心 | 3,500 | 10,000 |
| G7 | 学术与专业拓展 | 5,745 | 15,745 |

分配算法：按 `(内容敏感性后置, GAI 升序, zipf 降序, word 升序)` 排序，再按配额顺序切分；排序完全确定，重复运行结果一致。若词表规模变化，默认配额把余量放入最后一档；也可用 `--quotas` 自定义 7 个整数。

**GAI-1.1 新增内容安全默认**：`content_flag` 为 `medium` 或 `high` 的词（暴力、成瘾、成人、严重疾病等，见 `maturity.py`）不会被删除，但默认排到所有普通词之后，因此通常进入 G6–G7；教师/家长可在自有产品中覆盖。v1.17 词库有 34 个 high、18 个 medium 词。

> 这些配额是产品分段参数，不是官方课标要求。它们让各段词量呈平滑梯度，但真正的学段效度仍需教师评定与学生作答数据校准。

## 4. 中文母语迁移负荷

每个词另算 `l2_zh_load`（0–100，可选辅助列，不进入 CJI）：齿擦音 θ/ð、/v/、/ʒ/、/r/、/æ/、辅音丛、词尾辅音、长词与不规则拼写。无 IPA 时用拼写估计并标记；它只用于提示教学重点，不是诊断量表。

## 5. 命令

```powershell
$env:PYTHONPATH = "src"
# 为现有词库补 GAI / 学段 / l2_zh_load / theme
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --summary reports/v1.15/grade_alignment.json --json

# 自定义配额
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --quotas 300,700,1000,1800,2400,3500,5612
```

新版 `scripts/build_lexicon.py` 已内置 GAI，重建的 `data/cijie_lexicon.tsv` 直接包含 `gai`、`grade_band`、`l2_zh_load`、`theme`、`content_flag`、`lemma_id` 列。

## 6. 诚实局限

1. 没有真实年龄习得（AoA）常模、儿童语料频率或教师评分常模；GAI 是透明启发式，不是心理测量量表。
2. 配额是作者为产品分段设定的默认值，不是任何教材/课标的官方词量。
3. `register`、`opacity` 等输入字段本身部分为自动标注/curated 未复核；GAI 继承了这些字段的不确定性。
4. 多义词、短语和词族尚未按义项拆分；v1.15 增加了 `lemma_id` 与 32 条多义项种子，但主词库仍是一词一条，一个 GAI 只是当前数据模型下的近似。
5. 内容敏感性词表是产品安全默认，不是价值判断或审查；词表规模小（50 词），需要教师按场景覆盖。
6. 需用 `docs/VALIDATION_PROTOCOL.md` 的**真人**教师盲评、真实学生 Rasch 与常模继续校准；`docs/AI_VALIDATION.md` 的合成预验证不能替代这一过程。