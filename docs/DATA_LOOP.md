# 小程序匿名作答数据闭环（CJI-FEEDBACK-1.0）

## 1. 目标

把小程序里**用户自愿产生的匿名作答记录**变成可解释的词项校准输入，用于：

- 检查本项目 CJI 难度排序与真实作答难度的相关；
- 发现过难/过易题项；
- 为后续间隔重复、个性化复习和 GAI 学段校准积累数据。

## 2. 最小字段

CSV 或 TSV，必须有：

| 字段 | 说明 |
|---|---|
| `participant_id` | 随机匿名 ID（如 `anon_7f3a`）；**禁止**姓名、手机号、邮箱、学号 |
| `item_id` | 词库中的单词或义项 ID（如 `apple` / `bank.2`） |
| `correct` | `1/0` 或 `true/false` |

可选：`grade_band`、`timestamp`、`attempt_no`。不要上传作文原文、语音、自由文本答案。

## 3. 运行

```powershell
$env:PYTHONPATH='F:\词汇分级\src'
python -m cijie feedback-report --input responses.csv --out reports\feedback --lexicon data\cijie_lexicon.tsv
```

输出：

- `feedback_report.json`：样本量、Rasch 收敛、题项统计、Rasch 难度与 CJI 的 Spearman；
- `item_calibration.tsv`：`item_id / n_attempts / accuracy / rasch_difficulty`。

**不会复制原始日志**；报告只含去标识化汇总。

## 4. 隐私与合规默认

- 匿名 ID 不得可逆映射到个人；业务端如需防止重复作答，用随机 token 而不是手机号；
- 拒绝疑似 11 位以上手机号或邮箱格式的 `participant_id`（`validate_response_log` 会报错）；
- 未成年人数据须由业务方按当地法律取得监护人同意，并遵循最小必要、可删除、可撤回；
- 建议只保留聚合结果，原始日志设置短保留期；不训练/不发布可识别个人的数据。

## 5. 统计边界

- 少于 10 人、少于 5 题时只作流程演示，Rasch 估计不稳定；
- 全对/全错被试与题项会被 Rasch 自动剔除（见 `dropped_items`）；
- 作答难度受题型、提示、练习效应与抽样偏差影响，不等于「纯词汇知识」；
- 相关高只说明排序一致，不证明因果或效度；仍需与教师评语、真实考试表现联合解读。

## 6. 推荐闭环

1. 小程序上线前用合成数据跑通 `feedback-report`（回归测试）；
2. 上线后按周导出匿名聚合；
3. 达到每学段 ≥100 名独立参与者、每题 ≥30 次作答后，再评估是否调整 GAI 配额或词项难度；
4. 任何自动调权都保留版本号、变更记录与回滚点，避免「模型追着用户数据跑」。