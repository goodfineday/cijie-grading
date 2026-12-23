# 词阶 CiJie v1.26.0 发布报告

**发布日**：2026-12-23  
**版本**：v1.26.0（算法版本保持 **CGF-1.4**，框架 **CiJie-2.2**）  
**主线**：把 v1.25 报告里“仍然诚实保留的边界”中**可在纯原创/可审计范围内推进的四项**做成可运行闭环：原创语料包落地、真人工具箱端到端演练、G6/G7 主题迷你包、文档与发布同步。

---

## 1. 本版实际完成

1. **原创语料扩展包 12 篇落地**
   - 新增 `scripts/build_original_corpus_pack_v126.py`，生成 `data/own_corpus/texts/orig_001–012.txt`，共 **12 篇、1,405 词**，题材为市场、阅览室、潮池、维修咖啡馆、夜车、种子图书馆、河流清洁、气象站、社区花园、天文社、自行车工坊、口述史。
   - `data/own_corpus/manifest.tsv` 由“仅表头”变为 **12 条 `ORIGINAL` 记录**，含 SHA-256 与词数。
   - `scripts/corpus_manifest_audit.py` 结果：`n_docs=12 / n_eligible=12 / total_words=1405 / issues=[] / eligible=true`（`reports/v1.18/corpus_manifest_audit.json`）。
   - `scripts/build_own_corpus_zipf.py` 增加 `--manifest`、`--text-root`，只纳入许可白名单且文件存在的文本，报告新增 `manifest_docs_included`。

2. **自有语料重建**
   - 结果：**68,920 词次、10,526 词形、覆盖 8,391/15,753 = 53.27%**（v1.25：66,796 词次 / 10,444 词形 / 53.20%）。
   - `own_corpus_gate.py`：`passed=false`、`minimum_usable_met=false`；与 1,000 万词次 / 10 万词形 / 95% 目标仍差距巨大。
   - **主词库 `zipf` 列未替换**；未宣称“已脱离外部频率”。

3. **真人研究工具箱端到端演练（AI 模拟，非真人）**
   - 新增 `scripts/human_study_pilot_v126.py`：读取 `teacher_rating_template.csv`，生成 2 名模拟评分者 × 300 条 × 6 维的填写文件；生成 45 名模拟学生 × 100 词 × 4 周重测文件；再调用 `human_study_real_analyze.py` 的真实数据校验/统计函数（`analyze_teacher` / `analyze_student`）。
   - 演练值：教师 Krippendorff α(interval)=**0.9021**、ICC(2,1)=**0.9029**；学生总分 Pearson=**0.9627**、ICC(2,1)=**0.9602**、SEM=**3.66** 分。
   - 输出 `reports/v1.18/human_study_pilot_v126.json` 显式覆盖为 `synthetic_pilot=true`、`is_real_data=false`（教师与学生两级均标注），**不得作为真人研究结果引用**。

4. **G6/G7 学科主题迷你包**
   - 新增 `src/cijie/core_content_g6_v126a.py`（20 条：aggregate / automobile / composite / generator / illusion / incorrect / junction / profound / rebellion / workforce / directory / discharge / overhead / readily / sanctuary / soundtrack / translate / treasurer / affection / competent）。
   - 新增 `src/cijie/core_content_g7_v126a.py`（20 条：manipulate / underestimate / disastrous / exaggerated / exclusion / investigative / procurement / rehearsal / reinforce / skeptical / suppression / terminology / validation / absorption / accelerate / circumstance / collateral / congestion / dependence / optimization）。
   - 核心原创内容 **8,193 → 8,233 条**；审计 **8,233 条 0 问题**；`data/cijie_core_content.tsv` 已重导出。
   - 覆盖率：G1–G5 保持 100%；G6 **520/3,431 = 15.16%**、G7 **520/5,129 = 10.14%**；总覆盖 **52.26%**。
   - 频率加权覆盖（10^zipf 近似）：G6 **71.41%**、G7 **48.95%**（v1.25：70.48% / 47.90%）。

5. **版本、测试、构建、发布**
   - 版本号：`1.26.0`（`src/cijie/__init__.py`、`pyproject.toml`、`CITATION.cff`），算法仍 `CGF-1.4`。
   - 新增 `tests/test_v29.py`；同步 `CORE_ENTRIES=8,233`、G6/G7=520、清单 12 篇；全量 **209 项测试通过**。
   - 构建 `dist/cijie_grading-1.26.0-py3-none-any.whl` 与 `.tar.gz`，推送 main、打 annotated tag `v1.26.0`，创建 GitHub Release 并上传 2 个资产。

---

## 2. 仍需诚实保留的边界

| 边界 | 现状 | 为什么本版没有硬跨过去 |
|---|---|---|
| 真人研究 | 只有模板 + AI 模拟试点 | 需要真实教师/学生、知情同意与伦理流程，系统不能伪造 human data |
| 自有语料规模 | 68,920 词次 / 10,526 词形 / 覆盖 53.27% | 12 篇原创短文只增加 2,124 词次；到 1,000 万词次不是一版能完成 |
| G6/G7 覆盖 | 15.16% / 10.14%（频率加权 71.41% / 48.95%） | 全量硬铺成本过高，继续采用“主题包”渐进推进 |
| wordfreq 数据许可 | 未清零 | 需律师复核或替换数据源；本版未改主词库频率 |
| CGF-1.5 | 仅影子研究，未采用 | 外部 L2 AoA 效标下降，不能为了“新”而切换 |
| 外部效标 | L2 AoA 相关约 0.468 | 只是方向性外部效标，不是课程效度或直接难度评分 |
| 软著 / 商标 / 律师意见 | 均未提交 | 需用户真实身份、代理机构与法律委托 |
| 释义/例句质量 | 自动审计通过，非真人逐条审校 | AI 起草 + 规则审计不能等同真人专家审定 |

---

## 3. 对“独立版权与法律风险”的一句话结论

本版新增的 12 篇短文、40 条释义例句、脚本与清单全部为本项目原创或原创工具链产物，不复制教材单元、课文、例题、词典释义或商业词表；但**“原创 + 许可清单”降低风险，不等于法律意见或零风险**。对外可写“独立原创、可审计、支持自有语料”，不可写“官方同步、全覆盖、零风险、真人验证”。

---

## 4. 下一步候选（v1.27）

1. 用原创分级读物批量扩充 `data/own_corpus/texts/`（目标先到 20–30 万词次），每批走同一 manifest 审计与 gate。
2. 把 G6/G7 主题包拆成 10 个学科包（每包 50–100 条），优先高频未覆盖词。
3. 用真实教师小样本（2 人 × 60 条）替换模拟试点，跑 `human_study_real_analyze.py` 并保留原始匿名 CSV。
4. 按 `docs/LICENSE_REVIEW_v1.25.md` 向律师确认 wordfreq 数据许可，决定替换或保留声明。
5. 准备软著材料（源代码 + 文档 + 版本号 v1.26.0）。