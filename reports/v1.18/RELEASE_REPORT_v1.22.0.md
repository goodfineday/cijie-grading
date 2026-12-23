# 词阶 CiJie v1.22.0 发布报告

发布日期：2026-12-23
仓库：https://github.com/goodfineday/cijie-grading
版本：`1.22.0`（框架 `CiJie-2.2`，核心测量 `CGF-1.4` 冻结，学段对齐 `GAI-1.2`）

## 1. 一句话结论

v1.22.0 把上一轮诊断中的 P0–P2 建议落成了可运行、可审计的数据与文档：**词条/词族口径分开、G4 原创内容补到 100%、G5 补高频 800 条、top 5,000 元数据可审计补强、算法共线性/消融/校准诊断、CEFR/CSE 原创对照与 IP 许可收口**；同时把此前遗漏的 **wordfreq 数据许可（数据含 CC BY-SA 4.0 来源）** 明确写入风险清单，并提供 `--zipf-map` 自有语料替换通道。

## 2. 关键结果

| 项目 | v1.21.0 | v1.22.0 |
|---|---|---|
| 词条数 | 15,753 | 15,753 |
| 保守词族数 | 未区分 | **13,482**（平均 1.168 条/族，最大 7） |
| entry_type | 无 | base 13,200 / derived 2,324 / inflected 139 / proper_name 85 / abbreviation 5 |
| lemma 链接 | 31 | **160** |
| 原创释义/例句 | 3,300 | **5,424**（+2,124） |
| G1/G2/G3 覆盖 | 400/400、292/292、1,864/1,864 | 同左（100%） |
| G4 覆盖 | 540/1,864（29.0%） | **1,864/1,864（100%）** |
| G5 覆盖 | 204/2,773（7.4%） | **1,004/2,773（36.2%）** |
| G6/G7 覆盖 | 0 | 0（诚实保留） |
| 总核心覆盖率 | 20.95% | **34.43%** |
| register curated / est | 49.71% / — | 49.71% / **100%** |
| opacity curated / est | 1.98% / — | 1.98% / **100%** |
| themes 多标签 top 5,000 非 general | — | **39.0%** |
| 测试 | 191 | **195 通过** |
| 内容审计 | 3,300 条 0 问题 | **5,424 条 0 问题** |

学段分布保持不变：G1 400 / G2 292 / G3 1,864 / G4 1,864 / G5 2,773 / G6 3,431 / G7 5,129；平均 CJI 58.42。

## 3. 新增数据层

- `entry_structure.py`：`entry_type`、`word_family_id`、`family_method`、`family_size`；`lemma` 字段扩展。词族只合并可确认的屈折与保守派生，未识别派生词各自成族，所以 13,482 是**偏保守的上限口径**，不是完整词根词典。
- `metadata_v122.py`：`register_est/register_method/register_conf`、`themes/theme_method`、`opacity_est/opacity_method`。估计值不进入 CGF-1.4 校准，不覆盖原 `register/opacity`。
- 词库列从 45 增至 **56**；摘要新增 `entry_structure`、`metadata_v122` 与 `zipf_source`。

## 4. 效度与算法诊断（诚实版）

- **六维相关/VIF（锚点 n=150）**：VIF 均 <5；但 P–O Spearman 0.849、C–X 0.822 偏高，六维不是相互独立的潜变量。
- **消融**：C 去掉后精确命中 −0.333，X −0.207，F −0.120；P −0.020、O −0.020、M 0.000。当前 M 维度无可测增量。
- **概率校准**：原始 ECE 0.180、Brier 0.394、log loss 3.73；5 折温度校准后 ECE **0.074**、Brier 0.355、log loss 0.765。
- **共线性**：CJI vs zipf Spearman **−0.666**，GAI vs zipf **−0.704**，CJI vs GAI **0.996**；属于设计性共线，不能当独立效度。
- **外部 L2 AoA**：n=1,743，CJI Spearman 0.4678（95% CI 0.4277–0.5053），GAI 0.4742；G1–G7 均值 11.75/12.81/13.59/14.24/**14.12**/14.51/14.62，G4/G5 仍轻微倒挂 0.12 年。
- **AI 模拟验证（合成，不是真人）**：教师盲评 350 词、3 评审，α=0.8457、ICC=0.8828、相邻命中 97.14%、与 CJI Spearman 0.9586；儿童适龄 692 词均分 4.524、适龄率 97.11%；Rasch vs CJI 0.9485，收敛。**exact accuracy 仅 0.42**，说明档内边界仍有分歧。

## 5. 许可与 IP 收口

- 新增 `docs/IP_AND_LICENSING_v1.22.md`：权利分层、AI 内容证据链、算法保护（软著/商标/商业秘密/数据资产）、话术红线、上线 10 项清单。
- 新增 `docs/CEFR_CSE_CROSSWALK.md`：G1–G7 对 CEFR/CSE 的原创描述性参考，明确**不是官方对标**。
- 新增 `docs/CONTENT_PROVENANCE_LOG.md`、`docs/CONTENT_QUALITY_RUBRIC.md`：记录 AI 辅助起草 + 作者筛选 + 自动审计，不宣称全人工。
- **重要修正**：wordfreq 3.1.1 代码为 Apache-2.0，但其 METADATA 说明数据文件可含 **CC BY-SA 4.0** 来源。`build_lexicon.py` 新增 `--zipf-map`，可用自有语料 `word,zipf` 表替换 `zipf` 数值；摘要标记 `own_corpus_zipf_map`。
- 仍不承诺“绝对零法律风险”；正式商发前需律师复核第三方许可与商标。

## 6. 仍然诚实保留的局限

1. **G6/G7 无原创释义/例句**：5,424/15,753 = 34.4%，G5 仅 36.2%，G6/G7 为 0。
2. **词族数是上限口径**：13,482 未识别派生词各自成族，真实词族数可能更少；无完整词根/派生词典。
3. **元数据估计非人工标注**：register_est/opacity_est 100% 覆盖是规则估计，置信度与准确率未逐条验证；themes 仍有 61% top 5,000 为 general。
4. **算法共线性与 M 维冗余**：P–O、C–X 高相关；M 消融无增量；CJI/GAI 与词频强共线。
5. **效标与验证**：G4/G5 L2 AoA 轻微倒挂；AI 验证为合成数据；无真人重测、无真人双盲、无阅读/cloze/lexical decision 效度。
6. **自动标注未全库人工复核**：15,441 条仍 `auto_assisted_unreviewed`，312 条 `curated_overrides_unreviewed`。
7. **许可**：wordfreq 数据许可需复核或替换；CMUdict/Misaki/CC BY 4.0 需保留 attribution。
8. **发音**：IPA 为词典参考/规则预标注，未逐词母语者听审；115 词存在多主重音标注。

## 7. 下一步建议（不阻塞本次发布）

- 用自有语料重算 zipf（`python -m cijie corpus` → `--zipf-map`），形成不依赖 wordfreq 数值的商发版。
- 若允许 CGF-1.5：合并 P/O、重估 M 的权重或降为提示项；先做历史分数映射。
- G6/G7 先立 rubric 再做 300–500 条试点；G5 继续补到 60–80%。
- 真人小样本：2 名教师双盲 300 条 + 200 词 4 周重测 + 小程序匿名作答拟合 2PL/DIF。
- 商标近似检索与软著登记；上线前律师复核。

## 8. 发布产物

- Git tag：`v1.22.0`
- `dist/cijie_grading-1.22.0-py3-none-any.whl`
- `dist/cijie_grading-1.22.0.tar.gz`
- GitHub Release 与本报告、测试/审计/诊断结果一并可追溯。

> 本报告为工程与数据说明，不构成法律意见或考试效果承诺。