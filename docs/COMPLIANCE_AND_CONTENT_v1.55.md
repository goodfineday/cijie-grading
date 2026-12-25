# 合规、内容与诚实边界说明（v1.55.0）

- 版本：1.55.0（算法 CGF-1.4 / 学段 GAI-1.2 / 词频 CiJie-Original-Frequency-1.4，均自 v1.4/v1.30 起冻结）
- 日期：2026-12-25
- 主题：可信度收口；本轮**不新增**词条、释义、例句、义项、短语或用法。

## 1. 分层授权

| 资产 | 许可 | 说明 |
|---|---|---|
| 源代码 `src/`、`scripts/`、`tests/` | MIT | 见 `LICENSE` |
| 算法规范、词库、原创释义/例句、义项/短语、用法提示、学习包、文档 | CiJie Original Content License 1.0 | 见 `LICENSE-DOCS.md` 与 `LICENSE-CONTENT.md`；保留署名，允许含商业用途使用与改编 |
| 第三方发音参考（CMUdict、Misaki） | 各自原许可 | 仅用于生成标准 IPA；其条款与署名见 `NOTICE`、`docs/PROVENANCE.md` |
| 外部效标 Wang & Chen (2020) AoA | CC BY 4.0 | 仅使用聚合统计，不随仓库分发原始逐词表 |

## 2. 本轮变更与合规核对

- README、`LICENSE-DOCS.md`、`docs/PROVENANCE.md` 的过期表述已清洗：当前默认路径不使用 `wordfreq`，也不再引用 `eSpeak NG`；历史实验与历史声明保留在明确标注的历史区块，供审计追溯。
- 新增 `docs/MODEL_CARD.md`、`docs/DATA_CARD.md`、`docs/REAL_VALIDATION_PLAYBOOK.md`、`docs/ROADMAP.md` 与 `.zenodo.json`，均不包含新的第三方数据、文本、词表或语料。
- `scripts/real_efficacy_v155.py` 只处理用户自行提供的匿名作答日志，不内置、不下载任何外部数据；报告仅输出聚合统计与词项校准表。
- 数据契约 `dist_data/cijie-1.55.0/` 与 v1.54 数据内容一致，仅版本与 manifest 更新为 `1.55.0`；11 档学习包 31,100 行不变。
- 主词库 15,753 词、IPA 100%（CMUdict 14,494 / Misaki 1,055 / CiJie 人工校订 204）保持不变。按用户要求，暂不追求 IPA 完全自有版权；**不宣称 IPA 完全原创或绝对零法律风险**。

## 3. 原创性与版权边界

- 主词库、释义、例句、义项、短语、用法提示、话题索引、学习包与文档均为项目自有或 AI 辅助独立撰写内容；AI 辅助内容统一标注 `synthetic=true / human_review=false`，未冒充真人教师、学生或审稿人。
- 不复制教材单元标题、目录编排、课文原文、例题、阅读理解材料或教材专属角色名；不标注“配套/同步教材”；11 档学习包为原创可配置学段预设，不是官方课标词表。
- 未使用 wordfreq、未引入任何新的第三方词频/词典/词表/语料；自有词频来自版权到期 Project Gutenberg 文本（原件未分发）与 65 篇原创语料。
- 仍待外部资源完成：真实学生试测、真人教师双评、律师复核、软件著作权登记、商标检索与注册、Zenodo DOI 正式归档。上述事项完成前，不宣称“已获法律认证”或“零法律风险”。

## 4. 诚实边界清单

1. **没有真实学生数据**：仓库当前所有效度数字来自历史冻结实验、公开外部效标（AoA，n=1,740）或 AI 模拟面板；合成演示数据只用于工具自检。
2. **真实逐词增量效度不可得**：缺少外部 AoA 逐词原始表，不伪造、不重复联网折腾。
3. **GAI 低置信 35.8%**：学段软概率低于 0.8 的词条占 5,639 / 15,753，属于需优先复核对象。
4. **G7 核心覆盖 66.36%**：仍余 1,846 词未覆盖原创核心释义/例句；G1–G6 为 100%。
5. **G2−G3 均值差方向**：均值差 0.7558，95% bootstrap CI [-0.1425, 1.7274] 跨 0；中位数方向正常（35.3 < 37.4）。
6. **AI 模拟教师面板**：ΔR²=0.0439，仅作诊断，存在循环性，`synthetic=true / human_review=false`。
7. **学习包不是官方课标**：仅作学段量级与话题覆盖参考，不代表官方词表或考试范围。
8. **IPA 边界**：标准 IPA 覆盖 100%，但来源为开放许可发音资源 + 人工校订，非完全从零原创。

## 5. 可复现审计命令

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "F:\词汇分级\src"
python scripts\doc_consistency_v155.py
python -m unittest discover -s tests
python scripts\audit_own_default_v132.py
python scripts\audit_core_content.py
python scripts\verify_provenance_v133.py
python scripts\ai_editorial_review_v133.py
python -m cijie license-audit data\cijie_lexicon.tsv --json
```