# 真实学习效度验证 Playbook（v1.55）

> 目的：把“闪念单词”等学习产品中的匿名作答日志，转成可复核的 Rasch/CJI 效度证据。当前仓库**没有真实学生数据**；在采集到真实数据之前，所有 AI 模拟结果必须标注 `synthetic=true / human_review=false`，不得冒充真人研究。

## 1. 数据格式与隐私

CSV / TSV，至少三列：

| 列 | 说明 |
|---|---|
| `participant_id` | 匿名伪 ID，不得使用姓名、手机号、邮箱、学号等可识别信息 |
| `item_id` | 英文词项（小写，需能在词库中匹配） |
| `correct` | 0 / 1 |

可选列：`group`（学段/地区/班级等粗粒度分组，用于 DIF）、`grade`（学生所在年级）。

- 不采集自由文本、录音、IP、设备指纹；原始日志只留在业务端最小必要范围。
- 报告只输出聚合统计与词项难度表；提交到仓库前删除原始日志。
- 儿童数据需监护人知情同意并遵守当地法规。

## 2. 采集设计

- **样本**：正式分析建议 ≥100 名学生、≥300 个词项、≥10,000 次作答；初测试点可 ≥50 名学生、≥100 词。
- **选词**：覆盖各学段，避免只收错词或只收高频简单词；建议从学段学习包分层抽样。
- **作答**：同一词多次作答时保留首次或按预注册规则聚合；所有规则在研究开始前写死。
- **预注册**：先写下假设（例如“Rasch 词项难度与 CJI 的 Spearman ρ ≥ 0.5”）、样本目标、排除标准与主要终点，再开始分析。

## 3. 运行分析

> v1.56 起推荐优先使用 **Pilot Kit**：`python -m cijie pilot init --out var/pilot_kit` 生成分层题项、空白模板、协议与预注册模板；采集完成后运行 `python -m cijie pilot analyze --input responses.csv --out reports/pilot --cohort real --attest-real`。也可以直接调用本地 API `POST /v1/responses`（字段白名单、PII 拒绝、去重）。详见 [`docs/PILOT_KIT_v1.56.md`](PILOT_KIT_v1.56.md) 与 [`docs/SDK_AND_API.md`](SDK_AND_API.md)。旧入口仍可直接使用：

```powershell
$env:PYTHONPATH = "src"
python scripts/real_efficacy_v155.py `
  --input responses.csv `
  --out reports/real_efficacy `
  --cohort real `
  --attest-real
```

- `--cohort real` 必须同时提供 `--attest-real`（确认输入为已获知情同意、去标识化的真实数据），否则拒绝运行；报告标记 `data_origin=real`、`synthetic=false`。
- `--cohort synthetic_demo` 仅用于工具自检，报告强制标记 `synthetic=true`、`real_evidence=false`，不得用于对外宣传。
- 输入小样本（<50 人或 <100 词）时仍输出结果，但 `sample_adequacy=insufficient`，不会给出“效度已成立”的结论。

## 4. 报告指标

| 指标 | 含义 | 参考解读 |
|---|---|---|
| 参与者 / 题项 / 有效作答 | 数据规模 | ≥100 人、≥300 词、≥10,000 次为正式证据门槛 |
| Rasch 分离信度 / 拟合 | 测量稳定性 | 分离信度 ≥0.7 较好；MNSQ 0.5–1.5 可接受 |
| Spearman ρ(Rasch, CJI) | 词项实际难度与 CJI 的排序一致性 | ≥0.5 中等以上支持；<0.3 需警惕 |
| Bootstrap 95% CI | 相关性不确定性 | 区间窄且不跨 0 更强 |
| 分学段均值 | 不同学段样本表现 | 用于检查方向性，不做因果推断 |
| DIF（分组） | 词项在不同群体的相对难度差异 | 需单独运行 `python -m cijie dif`（脚本暂不自动计算）；显著题项进入人工复核，不自动删题 |

## 5. 结论写法

- 只有真实数据报告可以写“真实学生样本效度证据”；必须写清样本量、来源、时间窗、缺失率与局限。
- 相关不等于因果；横断数据不能证明“CJI 能预测长期学习成效”，需要纵向或干预设计。
- 任何结果都不得表述为“官方课标覆盖率”或“绝对零风险”。

## 6. 常见问题

- **词项无法匹配词库**：检查拼写、词形还原与小写；未匹配题项会在报告中列出，不参与相关分析。
- **全对/全错题项**：Rasch 会自动剔除，报告会列出 dropped_items；若大量题项被剔除，说明选词过易/过难。
- **样本太小**：不要用 AI 合成数据“补足”样本；报告如实标记样本不足，待继续采集。
- **数据泄露**：原始 CSV 不得提交到 Git；只提交脱敏后的聚合报告（如需）。