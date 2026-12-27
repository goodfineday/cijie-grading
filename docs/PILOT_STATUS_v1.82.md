# v1.82 真实试点状态

- 状态：**awaiting_human_data**；真实学生记录：0 行；无效行：0。
- 空白台账：`reports/v1.18/pilot_data_template_v182.csv`（只有表头，0 条数据）。
- 若完成真人采集，把填写后的文件另存为 `reports/v1.18/pilot_data_v182.csv`，重新运行 `python scripts/pilot_status_v182.py` 即可得到描述性汇总。

## 当前含义
- 在 `pilot_data_v182.csv` 出现真实数据前，项目只能声称“工具链已就绪、真实试点待开展”，不能声称“已验证学习效果”或“提分”。
- 真实数据必须满足 `docs/REAL_PILOT_PROTOCOL_v1.82.md` 的知情同意、匿名编码与伦理边界；模板不含学生姓名或可识别信息。
- 合成班级走查与 AI 模拟教师评审均 `synthetic=true / human_review=false`，不属于真实试点数据。
