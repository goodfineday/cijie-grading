# 学段对齐层 GAI-1.0（Grade Alignment Index）

## 1. 定位

CGF-1.4 回答「这个词本身有多难」；GAI-1.0 回答「在中国学生的英语学习路径中，它更适合放到哪个学段」。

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
| G7 | 学术与专业拓展 | 5,312 | 15,312 |

分配算法：按 `(GAI 升序, zipf 降序, word 升序)` 排序，再按配额顺序切分；排序完全确定，重复运行结果一致。若词表规模变化，默认配额把余量放入最后一档；也可用 `--quotas` 自定义 7 个整数。

> 这些配额是产品分段参数，不是官方课标要求。它们让各段词量呈平滑梯度，但真正的学段效度仍需教师评定与学生作答数据校准。

## 4. 中文母语迁移负荷

每个词另算 `l2_zh_load`（0–100，可选辅助列，不进入 CJI）：齿擦音 θ/ð、/v/、/ʒ/、/r/、/æ/、辅音丛、词尾辅音、长词与不规则拼写。无 IPA 时用拼写估计并标记；它只用于提示教学重点，不是诊断量表。

## 5. 命令

```powershell
$env:PYTHONPATH = "src"
# 为现有词库补 GAI / 学段 / l2_zh_load / theme
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --summary reports/v1.14/grade_alignment.json --json

# 自定义配额
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --quotas 300,700,1000,1800,2400,3500,5612
```

新版 `scripts/build_lexicon.py` 已内置 GAI，重建的 `data/cijie_lexicon.tsv` 直接包含 `gai`、`grade_band`、`l2_zh_load`、`theme` 列。

## 6. 诚实局限

1. 没有真实年龄习得（AoA）常模、儿童语料频率或教师评分常模；GAI 是透明启发式，不是心理测量量表。
2. 配额是作者为产品分段设定的默认值，不是任何教材/课标的官方词量。
3. `register`、`opacity` 等输入字段本身部分为自动标注/curated 未复核；GAI 继承了这些字段的不确定性。
4. 多义词、短语和词族尚未按义项拆分；一个词条一个 GAI 只是当前数据模型下的近似。
5. 需用 `docs/VALIDATION_PROTOCOL.md` 的教师盲评、Rasch 与学生数据继续校准，才能把“参考学段”升级为“验证过的学段”。