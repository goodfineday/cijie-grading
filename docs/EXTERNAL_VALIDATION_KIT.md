# 外部验证工具包（External Validation Kit）

这份工具包用于把“作者自编锚点”升级为“独立评分者 + 真实学习者”的外部证据。工具只能帮助标准化流程，不能替代独立数据本身。

## 1. 评分者盲评（300 词建议）

1. 选定待评词表（如 `data/anchor_lexicon.tsv` + `data/holdout_lexicon.tsv`，或自有合法词表）。
2. 生成匿名评分表：

   ```bash
   python scripts/make_rating_sheets.py --input data/anchor_lexicon.tsv --out reports/external_kit --raters 3 --seed 42
   ```

3. 只把 `rater_1.csv` … `rater_N.csv` 发给评分者；`blind_key.csv` 由协调者保留，**不得发给评分者**。
4. 评分者按 1–6 阶独立打分（1=最常见/最具体，6=最抽象/最学术），可填 `confidence_1_5` 与 `notes`。
5. 回收后按 `blind_id` 汇总成 `ratings.csv`（第一列 `blind_id`，其后每列一名评分者，数值 1–6）：

   ```csv
   blind_id,R1,R2,R3
   W0001,3,3,4
   W0002,5,5,4
   ```

6. 计算一致性：

   ```bash
   python -m cijie irr ratings.csv --level ordinal
   ```

   建议报告 Krippendorff α、ICC(2,1)，并在 `docs/VALIDATION_PROTOCOL.md` 预设阈值下解释。

## 2. 真实学习者 Rasch 验证（建议 200+ 学习者）

Rasch 输入是一个 0/1 作答矩阵 CSV：第一行是词项（或盲评编号），每行一名学习者，1=答对/认识，0=答错/不认识，缺失填 `NA`。

```csv
item,W0001,W0002,W0003,W0004
L001,1,1,0,0
L002,1,0,0,NA
L003,0,0,0,0
```

运行：

```bash
python -m cijie rasch responses.csv --json
```

DIF 输入需第一列为 `group`（0=参照组，1=焦点组），其余列为 0/1 作答：

```csv
group,W0001,W0002,W0003
0,1,1,0
1,0,1,0
```

```bash
python -m cijie dif dif_responses.csv
```

## 3. 预注册最小信息

在收集数据前填写 `docs/PREREGISTRATION_TEMPLATE.md` 并存档（时间戳、样本来源、排除标准、主指标、分析脚本版本）。不要在看到结果后再改主假设。

## 4. 伦理与版权

- 评分者与学习者均需知情同意；学习者数据去标识化，不收集不必要个人信息。
- 待评词表必须是自有原创、公有领域或已获合法授权的词表；不得使用未授权教材词表/课文/例题。
- 外部数据只用于验证，不等于自动获得原词表的再分发授权。

## 5. 结果如何回流

- 评分者一致性结果写入 `reports/external/irr.json`。
- 学习者 Rasch 结果写入 `reports/external/rasch.json`。
- 只有在独立数据上复核后，才考虑冻结新的校准参数或模型变体；在此之前默认模型保持 CGF-1.4 冻结配置。