# 词阶 CiJie v1.73.0 升级说明

发布日期：2026-12-27  
上一版本：v1.72.0  
版本定位：**junior_core 义项与短语再扩容（+99 义项 / +170 短语 / 85 个高频实词）+ 可交互 CAT 原型（CLI/API）+ 23,082 条全层台账 + 元数据文案修复**；不改变主词库 15,753 词与 CGF-1.4 / GAI-1.2 分级算法。

## 1. 本轮核心变化

### 1.1 义项与短语：4,153 条（1,761 + 2,392）

- 新增 `src/cijie/senses_phrases_v173.py` 及四组源数据模块 `senses_phrases_v173_a/b/c/d.py`，共 **269 条**原创内容：
  - **99 条义项**（`*.v173.*`），覆盖 85 个高频实词中的多义与词性转换；多义词在基础义项之外给出第二义项，如 `chapter`（章节 / 人生阶段）、`circle`（圆形 / 圈子）、`passage`（段落 / 通道）、`license`（许可证 / 许可）、`property`（财产 / 性质）、`foundation`（地基 / 基金会）、`appearance`（外表 / 出现）、`expression`（表达 / 表情）等。
  - **170 条短语/搭配**，围绕 G1–G6 生活、校园、自然、社会与学术场景，如 `a beautiful morning`、`in the north`、`main idea`、`social life`、`public property`、`physical education`、`great satisfaction` 等。
- 词表按学段分组：A 组 G1–G2 28 词（small / beautiful / brother / son / grandfather / cow / sheep / tent 等）；B 组 G3 28 词（chapter / king / city / church / north / army / bridge / college / advice / hotel 等）；C 组 G3–G5 24 词（marry / active / freedom / mystery / passage / copyright / property / license / confidence / sympathy / education / foundation / appearance 等）；D 组 G5–G6 5 词（literature / imagination / impossible / expression / satisfaction）。
- 义项/短语总量由 3,498 条（1,518 + 1,980）增至 **4,153 条（1,761 + 2,392）**；全部条目均含**唯一原创中文译文**（4,153/4,153，`duplicate_zh=0`）。
- 全部内容 `origin=cijie_original_ai_assisted_v1.73`、`synthetic=true / human_review=false`；英文例句与中文译文均为本项目原创、AI 辅助撰写并经确定性规则校验，未接外部机翻接口。
- 按学段分布（义项与短语合计）：G1 386 / G2 623 / G3 790 / G4 818 / G5 744 / G6 638 / G7 154。

### 1.2 junior_core 学段深度提升

- `junior_core`（1,800 词）：
  - 用法覆盖 **100.0%**（3,085 条用法层支撑）；
  - 义项覆盖 **51.22%**（v1.72 为 46.50%）；
  - 短语覆盖 **58.28%**（v1.72 为 51.83%）；
  - 话题覆盖 54.56%。
- `junior_core` 缺口队列由 1,207 词降至 **1,102 词**；三层完整词由 593 词（32.94%）升至 **698 词（38.78%）**；缺用法 **0** / 缺义项 **878** / 缺短语 **751**。
- 缺口队列仍只用预设成员 + 词频 + 内容层计数生成，**不使用独立留出探针选词**；`reports/v1.18/junior_gap_queue_v173.tsv` 可直接作为下一轮内容建设与教师复核排序依据。

### 1.3 其他学段画像同步

- 11 档学段深度画像全部刷新，详见 `reports/v1.18/grade_depth_profile_v173.json` 与 `docs/GRADE_DEPTH_PROFILE_v1.73.md`。
- `primary_basic`：用法 100.0% / 义项 47.20% / 短语 66.80%；`primary_core`：100.0% / 49.62% / 65.12%；`junior_basic`：100.0% / 54.75% / 62.00%；`senior_basic`：85.33% / 36.53% / 40.37%；`cet6_core`：46.43% / 19.95% / 23.10%。
- 用法层沿用 3,085 条 / 2,822 词，高频前 2,000 / 3,000 / 5,000 词覆盖率保持 **95.90% / 82.90% / 54.56%**；本轮未新增高学段用法或基础词库，高学段深度仍是下一轮重点。

### 1.4 可交互 CAT 原型（CLI 与本地 API）

- 新增 `src/cijie/cat_runtime_v173.py`：从 `CORE_ENTRIES` 与词库词义生成确定性 120 题 4 选 1 词义题库，按学段轮转抽样；复用 v1.69 的 EAP 估计与最大 Fisher 信息选题。
- CLI：`cijie cat start --state <json>`、`cijie cat answer --state <json> --choice 1-4`、`cijie cat status --state <json>`，状态可 JSON 序列化续答。
- 本地 API：`POST /v1/cat/session`、`POST /v1/cat/answer`、`GET /v1/cat/session/<id>`；服务端会话上限 500。
- **严格边界**：题项区分度/难度参数由 CJI 确定性映射为模拟值（`a=seed+7` 哈希映射 0.8–1.6，`b=clip((cji-50)/15,-2.2,2.2)`），明确标记 `synthetic_parameters=true / real_evidence=false`；**不是真实 IRT 标定，不得用于高利害决策**。

### 1.5 质量审计与模拟审校

- `quality_audit_v173.json`：`passed=true`；核心 15,753、用法 3,085 译文 100% 覆盖；缺译文 0、重复英文例句 0、重复中文译文 0；义项/短语 4,153 条校验失败 0。
- 逐条 AI 模拟审校台账 **23,082 条**（核心 15,753 + 用法 3,085 + 义项短语 4,153 + 短文 91）全部 `pass_rubric`，标注 `synthetic=true / human_review=false`。
- 500 条分层 AI 模拟双评：均分 **4.9835**、pass≥4 1.0、below4=0、精确一致率 0.988、PABAK 1.0；其中 core 4.9949、usage 4.9946、sense 4.9836、phrase 4.9918、passage 4.9423。**这是 AI 模拟评分，不是真人审校**。
- `content_quality_v173.json`：核心 15,753 / 用法 3,085（2,822 词）/ 义项 1,761 / 短语 2,392 / 短文 91，全部与导出一致。

### 1.6 全内容层来源台账与权属记录

- `full_content_provenance_v173.tsv/.json` 共 **23,082 行**（核心 15,753 + 用法 3,085 + 义项短语 4,153 + 短文 91），未归因 0。
- 全行 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`；义项短语源批次记为 `accumulated:v1.52-v1.73`。
- `ip_asset_manifest_v173.tsv/.json` 覆盖核心数据、完整源码、脚本、来源批次、测试、文档与顶层许可/元数据文件，最终文件数、总字节数与 combined_sha256 以 `reports/v1.18/ip_asset_manifest_v173.json` 为准。软著、作品登记、商标、时间戳/公证、律师意见均**未提交或生效**。

### 1.7 教师产品包、课标对齐与效度边界

- `teacher-pack` 继续输出 7 个文件（含自包含 A4 `print_pack.html`）+ manifest + 确定性 ZIP；`teacher_pack_review_v173.json` 11 项检查全部通过，AI 模拟教师可用性 4.5/5（非真人课堂试用）。
- 话题索引 9,314 行 / 8,848 词（56.17%）；91 篇原创分级短文与 263 行预教清单保持。
- 独立留出探针未参与选词：`junior_core` **65.0%（52/80）** 短板未变；`senior_core` 98.06%（101/103）；`primary_core`/`cet4_core`/`cet6_core` 100%。内容层深度提升不等于预设覆盖自动提升，不能为探针牺牲学段适配。
- CAT 批量模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104、保持差 2.7716）沿用上一版并保持 `calibration_gate.eligible=false`；**不是真实学生证据**。

### 1.8 复核队列、模拟专家评审与元数据修复

- 复核优先队列仍标记 1,136 条、导出 300 条（high 0 / medium 403 / low 733），均为核心模板化开头等规则触发，**标记不等于确认错误**。
- 5 位 AI 模拟专家评审综合 **4.0/5**，阶段 `research_prototype_pre_pilot`；`synthetic=true / human_review=false`，不构成法律意见或真人同行评议。
- 修正 v1.72 模块与聚合注释“120 个高频实词”应为 121；重写 `pyproject.toml`、`CITATION.cff` 中停留在 v1.70 的旧摘要，并同步 `.zenodo.json`、`NOTICE`（根目录 / 包内 / 数据契约三处字节一致）至 1.73.0。

## 2. 兼容性

- 数据结构与 API 向后兼容；`senses_phrases_v173.py` 为新增数据模块，不修改既有 `sense_id`、短语文本或既有条目顺序；CAT 为新增 CLI/API 端点，不改动既有词库/复习/采集接口。
- 义项短语 3,884→4,153 条；全层台账 22,813→23,082；其余主词库、用法、短文、话题、11 档预设均保持不变。
- 旧版 `dist_data/cijie-1.72.0/` 与报告保留为历史快照。

## 3. 如何复现

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
Set-Location 'F:\词汇分级'
python scripts\rebuild_v173.py            # 全量重建
python scripts\doc_consistency_v173.py    # 61 项一致性检查
python -m unittest discover -s tests -p 'test_*.py'
```

## 4. 诚实边界

- 仍**没有真实学生数据、没有真人教师双评、没有伦理批准/预注册/监护人同意/DPIA**；所有 AI 模拟审校、模拟教师、模拟双评、模拟专家意见与 CAT 模拟参数均标注 `synthetic=true / human_review=false`，**不能替代真人**，不构成真实效度或提分证据。
- 11 档预设是原创启发式累计档，**不是官方课标**；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/时间戳/DOI 未办理。
- 本文件与项目任何材料均**不宣称绝对零法律风险**；商业发布前请结合专业律师意见与真实人工编辑/审校留痕评估可版权性。
