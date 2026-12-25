# 词阶 CiJie v1.62.0 发布报告

- 发布日期：2026-12-25
- 版本：`1.62.0`
- 算法规范：`CGF-1.4` / `GAI-1.2`（冻结）
- 词频画像：`CiJie-Original-Frequency-1.4`
- 数据契约：`cijie-data-contract-1.1`
- 仓库：<https://github.com/goodfineday/cijie-grading>

## 1. 发布主题

**学段预设锚点优先 + 用法易错层全量规范化 + 对外口径收口**。本版不改变 CGF-1.4 冻结打分公式，集中修复上一轮审计指出的三项系统性短板：

1. **学段预设选词偏差**：旧策略对 22 话题统一 `+0.65`、base `+0.20`、种子 `+10`，导致初中核心漏掉 `ability / prepare / decide / argue / borrow / useful` 等高频基础词、四套探针覆盖偏低。
2. **用法层数据与校验错误**：`hard/hardly ever`、`spend time doing`、`Mother's Day`、`serious + noun` 四条硬错误；词性全称/简写混用；学段带未取 `max(词头, 搭配)`；旧校验只查字段和重复。
3. **对外文档/元数据/法律声明陈旧**：`CITATION.cff` 许可与摘要、`NOTICE`、Data Card / Model Card 的“人工抽检/人工核定”与 `human_review=false` 矛盾、README 当前状态停在 v1.54、SDK 文档停在 v1.58。

## 2. 关键变更

### 2.1 学段预设 `policy="v1.62"`（默认）

- 文件：`src/cijie/grade_alignment.py`
- 新增 `_JUNIOR_MODERN_V162`（11 词）、`_SENIOR_MODERN_V162`（13 词）、9 档 `STAGE_ANCHORS_V162` 锚点池与 CJI 上限。
- 新排序分 `curriculum_priority_v162 = zipf + 0.10(base)/0.02(derived) − 0.50(inflected/proper/abbreviation) + 0.03(academic)`。
- 选择流程：锁定 G1/G2 → 纳入 `cji <= cap` 的锚点 → 剩余席位按优先级补齐（优先 base/derived）→ G1/G2 在前、其余按 `(-priority, cji, word)` 排序。
- 锚点 CJI 上限：`junior_basic 55 / junior_core 80 / senior_compulsory 55 / senior_basic 65 / senior_selective 70 / senior_core 80 / senior_elective 90 / cet4_core 90 / cet6_core 90`；高阶三档用 90 上限纳入 `technology / globalization / sustainable` 等高 CJI 现代主题锚点。
- 兼容：`policy="v1.59"`（也接受 `"v159"` / `"legacy"`）复用 `_select_school_preset_v159`；未知 policy 抛 `ValueError`；小学 500/800 档结果不变。

### 2.2 用法易错层

- 源头修复：`usage_notes_v153.py`（`hard` → `hard to do`、`spend time doing` 例句）、`usage_notes_v154.py`（`Mother's Day`）、`usage_notes_v161_d.py`（`serious + noun` 例句）。
- 全量重建：`scripts/export_usage_v162.py` 从 1,311 行出发幂等替换并重算全部词条；`grade_band = max(词头学段, 搭配实词最高学段)`；词性统一受控简写；`origin=cijie_original_synthetic_v1.52-v1.62`。
- 严格校验：`src/cijie/usage_notes.py` 新增 `contains_head_word`（屈折/双写辅音/不规则动词，不含 -ly 派生）、受控词性、节日所有格大小写、学段带下限、例句含词头（非子串）检查。

### 2.3 证据、文档与数据契约

- 新报告：`curriculum_alignment_v162.json`、`content_quality_v162.json`、`validity_evidence_v162.json`、`external_validation_v162.json`、`curriculum_matrix_v162.json`、`project_health_v162.json`、`quality_audit_v162.json`、`ai_simulated_review_v162.json`。
- 新文档：`docs/CONTENT_QUALITY_v1.62.md`、`docs/VALIDITY_EVIDENCE_v1.62.md`、`docs/CURRICULUM_MATRIX_v1.62.md`、`docs/PROJECT_HEALTH_v1.62.md`、`docs/UPGRADE_NOTES_v1.62.md`。
- 重写/更新：`CITATION.cff`（`license: other-open` 分层说明）、`.zenodo.json`、`NOTICE`、`docs/LEXICON.md`、`docs/GRADE_ALIGNMENT.md`、`docs/DATA_CARD.md`、`docs/MODEL_CARD.md`、`docs/SDK_AND_API.md`、`docs/PROVENANCE.md`、`LICENSE-CONTENT.md`、`README.md`、`docs/ROADMAP.md`、`CHANGELOG.md`。
- 数据契约：`dist_data/cijie-1.62.0/`（8 JSONL + schema + manifest + NOTICE + stage_packs）；阶段包 11 档 / 31,100 行、核心 31,100、有义项 7,736、有短语 5,493、有用法 10,123。

## 3. 验收结果

| 检查 | 结果 |
|---|---|
| 全量单元测试 | **454 项通过，skipped=2**（含新增 `tests/test_v62.py` 8 项） |
| 文档一致性 | `scripts/doc_consistency_v162.py` `ok=true`、0 issue；历史 `doc_consistency_v155/v156` 0 issue |
| 用法层校验 | 1,311 条 / 1,079 词，`validate_usage_notes()` 0 问题；例句重复 0；词性非规范 0；学段带低于词头 0 |
| 用法高频 SLA | top500 100% / top1000 99.8% / top2000 51.8% / top3000 35.0% |
| AI 模拟审校 | 全量 1,311 条通过、失败 0（`synthetic=true / human_review=false`，**不是真人审校**） |
| 11 档预设 | 全部 `selected == target`、核心 100%、中位数严格递增 |
| 四套原创探针 | 小学 100% / 初中 99.35%（152/153，缺 `fear` 因 `content_flag=medium` 按设计排除）/ 高中 100% / 高中进阶 100% |
| 现代主题锚点 | `senior_elective / cet4_core / cet6_core` 13/13 全部进入 |
| 核心内容 | 15,753/15,753，G1–G7 全部 100%；例句精确重复 0 |
| 内容 8-gram 重复 | 0.15%（内部检查，非外部查重） |
| 学段 CJI | 均值 G1 33.86 / G2 37.90 / G3 37.14 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63；G2/G3 均值倒挂已披露，中位数方向正常 |
| 数据契约 | `dist_data/cijie-1.62.0/manifest.json` `lexicon_version=1.62.0`；NOTICE 与根文件字节一致 |
| 文档一致性版本 | `doc_consistency_v162` 核查版本 1.62.0、README 当前块、Data/Model Card、SDK、LEXICON、GRADE_ALIGNMENT、CHANGELOG、CITATION、Zenodo、NOTICE、数据契约与阶段包 |

## 4. 产物

- `cijie-1.62.0-py3-none-any.whl`、`cijie-1.62.0.tar.gz`
- `cijie-1.62.0-data-contract.zip`
- `cijie-1.62.0-stage-packs.zip`
- GitHub Release `v1.62.0`

## 5. 诚实边界

- 全部内容 `synthetic=true / human_review=false`；没有真实学生数据；真人教师双评、律师复核、软著、商标与 Zenodo DOI 尚未完成。
- 例句中文译文仍为 0 条；AI 辅助生成内容的可版权性需结合实际人工编辑、筛选、编排证据与专业律师意见评估。
- IPA 按用户要求暂不追求完全自有版权；项目不宣称 IPA 从零原创，也不宣称绝对零法律风险。
- 11 档预设与四套探针为原创可配置工具，不是官方课标词表；探针覆盖是方向性设计一致性检查，不是独立效度证据。
- G2 均值 37.90 略高于 G3 37.14（bootstrap 95% CI 跨 0），继续如实披露，未为指标好看而调分。