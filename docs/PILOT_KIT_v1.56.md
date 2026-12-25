# 真实学习效度 Pilot Kit（v1.56）

> 版本：`1.56.0`。目的：把“真实学生效度”从口号变成**可执行、可预注册、可审计**的采集流程；在此之前，项目不会用合成数据冒充真实证据。
>
> **当前状态**：`contains_real_data=false`，尚未采集任何真实学生作答；仓库内只有**空白模板**与工具自检用合成演示。规则预检审校队列（`docs/CONTENT_REVIEW_QUEUE_v1.56.md`）也是 `synthetic=true / human_review=false`，不是真人审校。

---

## 1. 这套工具解决什么问题

v1.55 已经有 `scripts/real_efficacy_v155.py` 分析脚本，但老师/研究者还要自己：

1. 决定测哪些词、怎么覆盖易—中—难；
2. 设计匿名作答表；
3. 写知情同意与预注册；
4. 避免把姓名、手机号等 PII 写进 CSV；
5. 判断样本够不够、结果能不能对外说。

v1.56 把这些收拢为 `cijie pilot init` 与 `cijie pilot analyze`，核心在 `src/cijie/pilot.py` 与 `src/cijie/efficacy.py`。旧脚本 `scripts/real_efficacy_v155.py` 保留为兼容入口，行为与 v1.55 一致。

---

## 2. 生成空白采集包

```powershell
cd F:\词汇分级
python -m pip install -e .
$env:PYTHONUTF8 = "1"

python -m cijie pilot init `
  --out var/pilot_kit_junior_core `
  --preset junior_core `
  --participants 50 `
  --items 100 `
  --seed 42
```

默认即 `junior_core`、50 人、100 词、seed 42。生成文件：

| 文件 | 内容 |
|---|---|
| `pilot_items.tsv` | 题项表：`item_id, word, ipa, pos, cji, cji_low, cji_high, gai, grade_band, grade_band_zh, zipf` |
| `responses_template.csv` | 空白作答模板：50 人 × 100 词 = 5,000 行数据 + 表头；`correct/group/grade` 为空 |
| `pilot_protocol.md` | 采集协议：知情同意、匿名 ID、采集步骤、分析命令、结果解读边界 |
| `preregistration_template.md` | 预注册模板：研究问题、假设、纳排、样本量、主要终点、停止规则等 |
| `manifest.json` | 规模、预设、种子、文件清单、样本阈值、`contains_real_data=false`、四分位分层计数 |

抽样规则：`sample_pilot_items` 在目标预设内按 CJI 排序后分四层（Q1 易—Q4 难），`seed` 固定后**可复现**；各层尽量均分。可在 `manifest.json` 的 `strata_counts` 检查覆盖，不要只抽易词或只抽难词。

> 模板里的 `p001...` 是占位匿名 ID，不是真实学生；请勿把真实姓名、手机号、邮箱、学号、身份证号写进任何采集文件。

---

## 3. 采集前的准备（必须由采集方完成）

1. **知情同意与合规**：按所在地法规与学校要求取得监护人/学校同意；说明用途、数据范围、保存期限与退出方式。
2. **预注册**：在 `preregistration_template.md` 填写并冻结主要假设、样本量、主要终点、排除标准与停止规则；分析开始后不要根据结果修改主要终点，偏离预注册必须披露。
3. **匿名映射**：给每名学生分配匿名 `participant_id`（如 `p001`），映射表只保存在本地受控位置，不上传、不入库、不提交 Git。
4. **题项适配**：检查 `pilot_items.tsv` 是否适合目标学生；如需替换，记录原因并保持四分位分层。题项应来自词库，否则 API 会拒收。
5. **采集工具选择**：
   - 纸质/表格：填写 `responses_template.csv`，`correct` 只填 `0` 或 `1`；
   - 本地 API：`python -m cijie serve --data-dir var/pilot`，向 `POST /v1/responses` 提交匿名记录；服务端会拒绝疑似 PII、额外字段、非词库题项与重复记录。

**不要采集**：姓名、手机号、邮箱、学号、身份证号、自由文本、录音、IP、设备指纹。

---

## 4. 采集后分析

```powershell
# 真实队列：必须显式确认输入为已获知情同意、去标识化的真实作答
python -m cijie pilot analyze `
  --input var/pilot_kit_junior_core/responses.csv `
  --out reports/pilot_junior_core `
  --cohort real `
  --attest-real

# 工具自检（合成演示）：只能用于验证流程，不得写入论文、宣传或对家长宣称“已验证”
python -m cijie pilot analyze `
  --input var/synthetic_demo.csv `
  --out var/pilot_synthetic_check `
  --cohort synthetic_demo
```

输出目录包含：

- `real_efficacy_report.json`：机器可读完整报告；
- `real_efficacy_report.md`：人类可读摘要；
- `item_calibration.tsv`：逐题项 Rasch 难度、拟合与 CJI/GAI/zipf 对照。

`cijie pilot analyze --cohort real` 未带 `--attest-real` 时返回码为 2，报告 `ok=false / real_evidence=false`。即使带 `--attest-real`，只要样本未达门槛，仍为 `real_evidence=false`。

### 4.1 样本门槛

| 级别 | 参与者 | 词项 | 作答次数 |
|---|---:|---:|---:|
| pilot（探索性） | ≥50 | ≥100 | ≥1,000 |
| formal（正式效度） | ≥100 | ≥300 | ≥10,000 |

- 未达 pilot：`sample_adequacy=insufficient`，报告可看但**不能宣称效度成立**。
- 达 pilot 未达 formal：`sample_adequacy=pilot`，只能作为**探索性证据**，需披露样本局限。
- 达 formal：`sample_adequacy=formal`，仍需披露抽样方式、地区、年级分布与预注册偏离；不等于“全国常模”。

### 4.2 分析内容

- 词项通过率 → Rasch 词项难度（全对/全错题项会被自动剔除）；
- Rasch 难度与 CJI 的 Spearman 相关及 bootstrap 95% CI；
- CJI/GAI/zipf 与作答表现的方向关系；
- 逐题项拟合、分离度等诊断；
- 样本充分性与 `synthetic / real_evidence` 标记。

### 4.3 如何解读

- Spearman ρ 支持的是**排序一致性**，不是因果效应、不是官方课标效度、不是长期学习成效。
- 若大量题项因全对/全错被剔除，说明题项对该批学生过易/过难，应调整为更合适的预设或分层，而不是反复挑结果。
- 相关高不等于“难度测准了”；相关低也要排查抽样、教学进度、题目歧义、猜测与缺失机制。
- 任何对外材料必须同时写出：样本量、抽样方式、预注册状态、`sample_adequacy`、`synthetic=false` 的前提与局限。

---

## 5. 真实数据、合成数据与 AI 模拟的边界

| 数据类型 | 来源 | 允许用途 | 禁止用途 |
|---|---|---|---|
| 真实学生作答（`cohort=real` + `--attest-real`） | 知情同意、去标识化采集 | 按预注册做效度分析；达门槛后可称“探索性/正式真实样本证据” | 冒充全国常模；未达门槛宣称“验证通过” |
| 合成演示（`cohort=synthetic_demo`） | 代码生成或自检数据 | 验证分析流程、报告格式、CI 回归 | 写入论文、宣传、家长沟通；替换真实样本量 |
| AI 模拟教师/学生（项目其他报告） | AI 生成 | 预审、压力测试、工具演练 | 冒充真人双评/真实试测 |
| 规则预检队列 | 规则脚本 | 排定人工复核优先级 | 冒充真人已审校 |

本项目当前**没有真实学生数据**；因此所有涉及真实效度的表述都必须保持“工具已就绪、真实效度未验证”。

---

## 6. 数据保管与提交规范

- `responses.csv` 原始日志**不得提交到 Git**、不得上传到公开网盘；只提交脱敏后的聚合报告（且需确认无法反推个体）。
- 匿名映射表与原始日志分开存放，设定保存期限，到期删除。
- 公开报告不要包含 `participant_id` 级明细；小样本单元格（如 n<5）避免细分到个人。
- 如果使用本地 API，`--data-dir` 选择受控目录；不要把 `var/pilot` 提交到仓库。

---

## 7. 下一步（采集启动清单）

- [ ] 确定目标人群与学校/机构合作方（覆盖小学高段至高中，避免只测单一城市重点校）。
- [ ] 冻结预注册并留档版本号与日期。
- [ ] 用 `pilot init` 生成与目标预设匹配的题项包，确认分层覆盖与题项适龄性。
- [ ] 完成知情同意与匿名流程演练；先做 5–10 人小规模试采集，检查缺失、重复、题项歧义。
- [ ] 正式采集后运行 `pilot analyze --cohort real --attest-real`，将报告放入 `reports/pilot*/`，并由项目维护者审核后再决定是否更新 Model Card / README 的效度表述。

> 如果采集方需要与“闪念单词”等宿主应用对接，优先使用 [`docs/SDK_AND_API.md`](SDK_AND_API.md) 中的本地 API 与 `POST /v1/responses`，保持最小字段与本地存储。