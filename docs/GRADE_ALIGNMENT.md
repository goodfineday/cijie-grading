# 学段对齐层 GAI-1.2（Grade Alignment Index）与学段预设（v1.75）

> **v1.77 更新（2026-12-27）**：当前版本 `v1.77.0`；保留既有探针读数（99.35%、37.90 等）作为历史基线，新增三层教学目标（depth/usage/recognition）与 G1–G7 深度画像（`docs/GRADE_DEPTH_PROFILE_v1.77.md`）；11 档预设仍是项目原创量级锚点，不是官方课标。


> **v1.76 更新（2026-12-27）**：11 档累计预设仍为项目原创量级锚点，不是官方课标；新增教学有效目标口径（排除功能词/数词/感叹词/屈折/专名/缩写）与 G1–G7 原始学段带画像；原始学段带 G2 平均 CJI 37.90 高于 G3 37.14 的倒挂已做审计（不修改冻结算法），独立探针覆盖保持 99.35%；详见 `docs/G2_G3_ORDER_AUDIT_v1.76.md`。

> **v1.75 历史版本**：义项/短语 **4,535 条（1,921 义项 + 2,614 短语）**，面向 `senior_core` 缺口新增 **40 个 G6/G7 高中核心实词的 61 条义项 + 74 条短语**，并为 30 个高中 G6/G7 词新增用法提示，用法层 **3,145 条 / 2,852 词**；`junior_core` 覆盖用法 100.0% / 义项 **53.94%** / 短语 **62.06%** / 话题 54.56%，缺口降至 **812 词**（三层完整 756 词 / 48.21%）；`senior_basic` 用法/义项/短语 85.83% / 38.90% / 43.53%，`senior_core` 78.23% / 34.40% / 38.60%；升级初中/高中双学段 40 词教师包与 AI 模拟端到端走查；全内容层来源台账 **23,524 行**；仍为 AI 辅助原创与模拟审校（`synthetic=true / human_review=false`），没有真实学生数据，不宣称绝对零法律风险。


## 1. 定位

CGF-1.4 回答「这个词本身有多难」；GAI-1.2 回答「在中国学生的英语学习路径中，它更适合放到哪个学段」。GAI **不复制任何教材目录、课标词表、考试大纲词表或机构词表**，只使用本项目词库中的数值字段与原创规则，输出可审计的学段建议。G1–G7 是**原创学段适配带**，不是官方对应；可用学段预设导出。

## 2. 公式

对词条 \(w\)：

\[
	ext{ease}(w)=0.45\,e_{freq}+0.20\,e_{conc}+0.12\,e_{len}+0.13\,e_{reg}+0.10\,e_{pos}
\]

\[
GAI(w)=100\left(0.60\cdot 
rac{CJI(w)}{100}+0.40\cdot(1-	ext{ease}(w))
ight)
\]

- \(e_{freq}=\mathrm{clip}((	ext{zipf}-2)/5,0,1)\)：高频更容易早学；
- \(e_{conc}=\mathrm{clip}((	ext{concreteness}-1)/4,0,1)\)：具体词更容易早学；
- \(e_{len}=\mathrm{clip}(1-(\max(0,L-2))/10,0,1)\)：短词更容易早学；
- \(e_{reg}\)：everyday=1.0，school=0.75，formal=0.40，academic=0.15，缺失=0.5；
- \(e_{pos}\)：功能词=1.0，num=0.85，noun=0.70，adj=0.60，verb=0.55，adv=0.45，phrase=0.35，idiom=0.20，缺失=0.5。

缺失标注用中性值，并写入 `gai_missing`；不假装精确。

## 3. 绝对难度层 L1–L7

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

## 4. 分配算法（v1.62）

1. **G1（400 词）**：从 `child_language.py` 的儿童池按 `child_tier`（-1 高频功能词、0 早阶核心、1 儿童核心、2 儿童主题/基础语义）与儿童分选词；`child_tier=3` 的通用高频词不进入低龄带；`content_flag` 为 medium/high 或成人概念排除表中的词不进入。
2. **G2（400 词）**：继续从儿童池的 tier -1–2 选，v1.36 起儿童池扩至 800 并均衡为 G1 400 / G2 400。
3. **G3（1,579 词）**：其余词中 `level` 为 L1–L3 的衔接层（含少量未进 G1/G2 的儿童主题词）。
4. **G4–G7**：按 `level` 归入同层，再应用内容敏感最低学段地板：`medium → G4`、`high → G5`；不会把所有敏感词都堆入 G7。
5. 每个词同时输出 `level`、`grade_band`、`child_eligible`、`child_tier`、`child_score`、`child_reasons`、`pos_secondary`、`lemma`。

旧版“按全库 GAI 排序后固定配额切段”仍可通过显式 `quotas=` 调用，仅用于兼容导出与测试，不再是默认构建路径。

## 5. 默认配额与累计上限

| 代码 | 学段 | 默认配额 | 累计 | 说明 |
|---|---|---:|---:|---|
| G1 | 小学低段（1–2 年级） | 400 | 400 | 儿童池 tier -1/0/1 |
| G2 | 小学中段（3–4 年级） | 400 | 800 | 儿童池 tier 1/2；与 G1 均衡 |
| G3 | 小学高段（5–6 年级） | 1,579 | 2,379 | 剩余 L1–L3 与儿童主题词 |
| G4 | 初中（7–9 年级） | 1,608 | 3,987 | L4 为主；medium 地板 |
| G5 | 高中（10–12 年级） | 2,491 | 6,478 | L5 为主；high 地板 |
| G6 | 大学基础 / 四六级核心 | 3,788 | 10,266 | L6 |
| G7 | 学术与专业拓展 | 5,487 | 15,753 | L7 |

默认配额合计 15,753，与当前词库规模一致；学段带边界按规则自动生成，不是官方课标。

### 学段导出预设（v1.62 锚点优先）

| 预设 | 标签 | 累计目标 | 最高带 | 排除内容标记 | 选词模式 |
|---|---|---:|---|---|---|
| `primary_basic` | 小学基础 | 500 | G2 | high/medium | child_first |
| `primary_core` | 小学核心 | 800 | G2 | high/medium | child_first |
| `junior_basic` | 初中基础 | 1,600 | G7 | high/medium | curriculum_priority |
| `junior_core` | 初中核心 | 1,800 | G7 | high/medium | curriculum_priority |
| `senior_compulsory` | 高中必修 | 2,100 | G7 | 不排除 | curriculum_priority |
| `senior_basic` | 高中基础 | 3,000 | G7 | 不排除 | curriculum_priority |
| `senior_selective` | 高中选择性必修 | 3,100 | G7 | 不排除 | curriculum_priority |
| `senior_core` | 高中核心 | 3,500 | G7 | 不排除 | curriculum_priority |
| `senior_elective` | 高中选修提高 | 4,200 | G7 | 不排除 | curriculum_priority |
| `cet4_core` | CET4 核心 | 4,500 | G7 | 不排除 | curriculum_priority |
| `cet6_core` | CET6 核心 | 6,000 | G7 | 不排除 | curriculum_priority |

**v1.62 选词策略（`selection_mode=curriculum_priority`）**：

1. 锁定全部非敏感 G1+G2（800 词），不再对 G3 预设“每带固定配额”而把 `ability / prepare / decide / useful / popular` 等高通用词挤出初中核心。
2. 先纳入该档的**原创学段锚点**（`STAGE_ANCHORS_V162`：由项目原创探针词与现代主题词构成）；每档设有锚点 CJI 上限（`junior_basic 55 / junior_core 80 / senior_compulsory 55 / senior_basic 65 / senior_selective 70 / senior_core 80 / senior_elective 90 / cet4_core 90 / cet6_core 90`），防止高阶锚点被硬塞进低学段；`senior_elective / cet4_core / cet6_core` 用 90 上限纳入 `technology / globalization / sustainable` 等高 CJI 现代主题锚点，保证高阶档位覆盖。
3. 剩余席位按 `priority = zipf + 0.10(base)/0.02(derived)/−0.50(inflected/proper/abbrev) + 0.03(academic)` 从高到低补齐；区分基础/派生/屈折词形，避免屈折词与专名挤占核心。
4. 移除旧版 22 个话题统一 +0.65、base +0.20、种子 +10 与 60% 种子席位上限；旧策略通过 `policy="v1.59"` 显式调用，仅用于历史复现与测试。

**结果**（`reports/v1.18/curriculum_alignment_v162.json`，`ok=true`）：

- 11 档 `selected == target`，核心覆盖 100%；CJI 均值与中位数均严格递增。
- 预设探针覆盖（方向性锚点覆盖）：`primary_core` 100%（225/225）、`junior_core` 99.35%（152/153，唯一缺 `fear`，因 medium 内容标记在小学/初中预设被过滤）、`senior_core` 100%（212/212）、`cet6_core` 100%（231/231）。
- **探针同时是 v1.62 锚点来源与回归检查，因此覆盖率只是设计一致性指标，不是官方课标覆盖率或独立外部效度证据。** 独立效度仍需真实学生/教师数据。
- **v1.63 说明**：学段算法、配额、锚点与选词策略沿用 v1.62，未改 CGF-1.4 / GAI-1.2；v1.63 只补齐例句中文译文与导出字段，因此上述探针覆盖与难度统计保持不变。

预设只是本库的原创分层截取顺序，不是任何官方词表。导出示例：

```powershell
$env:PYTHONPATH = "src"
python -m cijie school-presets --input data/cijie_lexicon.tsv --preset junior_core --out-dir exports --json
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
4. 多义词、短语、词族尚未按义项拆分；主词库仍是一词一条，另有 1,331 义项 / 1,715 短语独立条目。
5. 内容敏感词表是产品安全默认，不是价值判断或审查；派生匹配降低漏标但不保证穷尽，教师可按场景覆盖。
6. G2 绝对难度带 CJI 均值（37.90）略高于 G3（37.14），差约 0.76，bootstrap 95% CI 跨 0；中位数方向正常（35.35 < 37.4）。这是“低龄词表先保适龄、后保均值”的设计取舍，不隐藏。
7. 学段锚点清单、探针与 CJI 上限均为本项目原创参数；其有效性需要真实学生与教师数据校准，v1.62 尚未获得真实数据。


## v1.64 说明

- CGF-1.4 / GAI-1.2、11 档学段预设、锚点与选词策略沿用 v1.62，未改算法；因此探针覆盖与难度统计（初中 99.35% 等）保持不变。
- 话题索引扩至 8,767 行 / 8,347 词（52.99%），仅作为原创话题筛选辅助，不改变学段归属与 CJI；规则线索不等同人工逐词校对。
- 11 档仍是本项目原创可配置累计预设，不是官方课标词表；v1.64 无真实学生数据。

## v1.65 说明

- CGF-1.4 / GAI-1.2、11 档学段预设、锚点与选词策略沿用 v1.62，未改算法；因此原有四套探针覆盖（小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%）与 CJI 中位数保持稳定。
- 新增三套**独立留出探针**（`src/cijie/holdout_probes_v165.py`，未参与选词、`used_for_selection=false`）用于事后检查：primary_core 100%（60/60）、junior_basic 58.75%（47/80）、junior_core **65.0%（52/80）**、senior_basic 61.17%、senior_selective 72.82%、senior_core **98.06%（101/103）**、cet4_core/cet6_core 100%。它们由 AI 辅助挑选，不是官方课标或第三方效度证据；`junior_core` 的 65.0% 是真实短板信号，已如实写入 `reports/v1.18/holdout_eval_v165.json`，未为追求数字调整预设或破坏 CJI 单调性。
- 话题索引重建为 8,829 行 / 8,412 词（53.40%），新增精度覆盖只影响话题标签，不改变学段归属与 CJI。
- v1.65 仍没有真实学生数据；11 档仍是原创可配置累计预设，不是官方课标词表。

## v1.66 更新说明（2026-12-26）

- 版本 1.66.0；学段框架仍为 GAI-1.2 与 v1.62 锚点优先策略，未为数字调整预设。
- 独立留出探针：`primary_core` 100%、`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103）、`cet4_core`/`cet6_core` 100%；`junior_core` 仍是真实短板。
- 四套原创探针仍为方向性自检（小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%）；不是官方课标词表。

## v1.70 更新说明（2026-12-27）

- 版本 1.70.0；CGF-1.4 / GAI-1.2 与 15,753 词主词库冻结。
- 用法层 2,805 条 / 2,561 词（G4 393 / G5 447）；top2000/3000/5000 覆盖 95.00%/80.50%/50.76%。
- `teacher-pack` 教师产品包；11 档深度画像（junior_core 用法/义项/短语/话题 87.56%/38.11%/34.94%/54.56%）；junior_core 缺口队列 1,411/1,800 词（389 完整，21.61%）。
- 21,944 行全层来源台账；复核队列 high 0 / medium 403 / low 733；800 条模拟审校均分 4.9865。
- 没有真实学生数据、真人双评、伦理批准、律师意见或登记；IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.69 更新说明（2026-12-26）

- **版本**：1.69.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.69.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,656 行）。
- **用法层**：2,645 条 / 2,401 词（v1.69 新增 64 条原创用法，G4–G7 各 16 条）；top2000/3000/5000 覆盖 94.20% / 75.43% / 47.56%；例句与译文 100% 覆盖、0 重复；修正 `neighbourhood` 重复译文与繁体「兩万」。
- **核心定向修复**：`content_overrides_v169.py` 11 条（`batik` 人称错误 + 10 条 “The museum displays …” 模板化开头）；模板开头占比 6.10%→6.04%；核心仍 15,753 条且译文 100%。
- **话题索引**：`curriculum_topics_v169.py` 新增 104 个精选词标签 → 9,314 行 / 8,848 词（56.17%）。
- **短文与预教**：91 篇短文审计通过，专名排除后可识别率 99.58%；`passage_preteach_v169.tsv` 输出 263 行超学段词预教清单（G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0）。
- **CAT 原型**：`cat_v169.py` EAP + 最大 Fisher + SE 停时 + 25% 单题曝光上限；600 名模拟受测者 × 120 模拟题：平均 18.185 题、RMSE 0.3457（固定 20 题 0.4067）、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；`synthetic=true`，`calibration_gate.eligible=false`。
- **学习增益模拟**：`efficacy_v169.py` pre/post/delayed 分析 + 真实数据 attestation 护栏；240 名模拟学生：增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104），延时保持差 2.7716（d=0.5219）；真实队列未 attest 被拒绝（`ok=false`）；不是真实提分证据。
- **审校与队列**：`content_review_ledger_v169.tsv` 21,784 条全部 `pass_rubric`（synthetic=true / human_review=false）；800 条模拟审校均分 4.983、below4=0、精确一致率 0.9885；`content_remediation_queue_v169.tsv` 标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729）。
- **专家与治理**：`docs/AI_EXPERT_PANEL_REVIEW_v1.69.md`（5 位 AI 模拟专家，综合 3.9/5，阶段 research_prototype_pre_pilot）；新增 4 份 AI 模拟法务/治理文档及 5 份 v1.69 登记/同意/律师简报/IP 包/AI 作者记录；均未提交、未生效。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；`junior_core` 独立留出 65.0%（52/80）短板未变；不宣称绝对零法律风险。

## v1.68 更新说明（2026-12-26）

- **版本**：1.68.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.68.0/`（31,100 行；含义项 7,993 / 短语 5,828 / 用法 19,302 行）。
- **用法层**：2,581 条 / 2,337 词（+54 源条目，净增 46 条 / 34 词）；top2000/3000/5000 覆盖 93.55% / 73.87% / 46.28%；例句与译文 100% 覆盖、0 重复。
- **短文**：91 篇（G1–G7 每学段 13 篇），7,843 词；专名 164 token 单列后可识别率 99.58%；`passage_quality_v168.json` passed=true，0 warning/problem。
- **义项/短语**：保持 3,295 条（1,452 义项 + 1,843 短语），本轮不硬凑新增。
- **审校与压力测试**：800 条分层规则审校（core 147 / usage 140 / sense 61 / phrase 61 / passage 91）均分 4.9825、below4=0；1,000 模拟学生 × 120 题压力测试（含随意作答、缺失、DIF 注入）2PL 收敛、α=0.94、边际信度 0.9607、难度恢复 ρ=0.9929，`calibration_gate=false`；全部是 AI 模拟，不是真人证据。
- **治理材料**：新增 `docs/PILOT_PROTOCOL_v1.68.md`、`docs/CALIBRATION_POLICY_v1.68.md`、`docs/HUMAN_REVIEW_KIT_v1.68.md`、`docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md`、空白 500 行真人工作表；均未收集真人数据。
- **审计与留痕**：`quality_audit_v168.json` passed=true；`content_review_ledger_v168.tsv` 21,720 条全部 `pass_rubric`（synthetic=true / human_review=false）；独立留出 `junior_core` 仍为 65.0%（52/80）。
- **诚实边界**：没有真实学生数据、真人教师双评、伦理批准、律师意见、软著/商标/DOI；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。

## v1.67 更新说明（2026-12-26）

- 版本 1.67.0；学段框架仍为 GAI-1.2 与 v1.62 锚点优先策略，主词库学段分布未变，未为数字调整预设。
- 独立留出探针不变：`primary_core` 100%、`junior_core` 65.0%（52/80）、`senior_core` 98.06%（101/103）、`cet4_core`/`cet6_core` 100%；`junior_core` 仍是真实短板。
- 新增 `validity_sim_v167.py` 在 `junior_core` 预设 100 词上做 AI 模拟学生 30,000 条作答的管线自检（`synthetic_demo`），不能替代真实学段效度研究；四套原创探针仍为方向性自检，不是官方课标词表。

## v1.74 更新说明（2026-12-27）

- **版本**：1.74.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变；数据契约与 11 档学习包重建至 `dist_data/cijie-1.74.0/`（31,100 行；含义项 10,307 / 短语 11,716 / 用法 22,973 行）。
- **义项与短语**：新增 `senses_phrases_v173.py` 及 A/B/C/D 四组（99 条义项 + 170 条短语，覆盖 85 个高频实词），全部含唯一原创中文译文；合计 **4,284 条（1,812 + 2,472）**，`duplicate_zh=0`。
- **junior_core 深度**：用法 100.0% / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；缺口 **1,084 词**（三层完整 **716 词 / 39.78%**；缺用法 0 / 缺义项 878 / 缺短语 751）；不使用 holdout 选词。
- **可交互 CAT 原型**：新增 `cat start/answer/status` CLI 与 `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>` 本地 API；题项参数为 CJI 映射的模拟值（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，不作高利害决策。
- **全层台账与审校**：**23,213 条**（核心 15,753 / 用法 3,085 / 义项短语 4,284 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.9835**（不是真人）；均 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；CAT 与学习增益模拟仍 `calibration_gate.eligible=false`；不宣称绝对零法律风险。

## v1.72 更新说明（2026-12-27）
- **版本**：1.72.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **义项/短语双扩容**：新增 `src/cijie/senses_phrases_v172.py` 及 A/B/C 三组（144 条义项 + 242 条短语，覆盖 121 个 `junior_core` 高频实词），全部含原创英文例句与唯一中文译文；合计 **3,884 条（1,662 义项 + 2,222 短语）**，`duplicate_zh=0`、缺译文 0。
- **junior_core 深度**：用法 100.0% / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%；缺口队列 **1,207 词**（三层完整 **593 词 / 32.94%**，缺用法 0 / 缺义项 963 / 缺短语 867）；只用预设成员 + 词频，不使用 holdout 选词。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.72.0/`；11 档学习包 31,100 行（含用法 22,973 行 / 含义项 9,495 行 / 含短语 10,548 行）。
- **内容证据**：全内容层逐条来源/审校台账 **22,813 条**（核心 15,753 / 用法 3,085 / 义项短语 3,884 / 短文 91），未归因 0；800 条 AI 模拟双评均分 **4.983**，全部 `synthetic=true / human_review=false`。
- **边界**：仍无真实学生数据、真人教师双评与法务登记；AI 模拟审校、教师意见与专家评审不冒充真人。

## v1.71 更新说明（2026-12-27）

- **版本**：1.71.0；算法仍冻结 CGF-1.4 / GAI-1.2，主词库 15,753 词与学段分布不变。
- **用法层**：新增 `sources/v1.71/usage_new_01..05.txt` 共 284 条（净增 280 条），合计 **3,085 条 / 2,822 词**；`junior_core` 1,800 词用法覆盖 **100.0%**（缺用法 0）。
- **义项/短语**：新增 `src/cijie/senses_phrases_v171.py` 66 条义项 + 143 条短语源条目（净增 129 条短语），合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部含唯一中文译文。
- **教师产品包**：新增自包含 A4 打印讲义 `print_pack.html`（内联 CSS、无外链/脚本/图片、HTML 转义），教师包共 7 个文件 + `manifest.json` + 确定性 ZIP。
- **数据契约与学习包**：重建至 `dist_data/cijie-1.71.0/`（31,100 行；含义项 8,308 / 短语 8,901 / 用法 22,973 行），阶段包短语挂载与 SDK 一致。
- **内容证据**：全内容层来源/审校台账 **22,427 条**（核心 15,753 / 用法 3,085 / 义项短语 3,498 / 短文 91），未归因 0；AI 模拟审校均分 4.9855，全部为 `synthetic=true / human_review=false`。
- **缺口与边界**：`junior_core` 缺口队列 1,354 词（三层完整 446 词 / 24.78%；缺义项 1,084 / 缺短语 1,033 / 缺用法 0）；仍无真实学生数据、真人双评与法务登记。
