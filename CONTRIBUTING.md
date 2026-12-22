# Contributing to CiJie Grading Framework

感谢你关注词阶 CiJie / CGF。项目坚持三条底线：原创、可复现、不过度声称效度。

## 开发流程

1. 使用 Python 3.9+；核心算法保持纯标准库（可选 `wordfreq==3.1.1` 仅用于频率维度与基准）。
2. 运行全部测试与基线检查：

   ```bash
   PYTHONPATH=src python -m unittest discover -s tests
   PYTHONPATH=src python scripts/check_baseline.py
   python -m compileall -q src tests scripts
   ```

3. 修改算法默认值、冻结边界、权重或自动标注规则时，必须同时更新：
   - `docs/ALGORITHM.md` / `docs/CALIBRATION.md`
   - `reports/<version>/` 下的可复现 JSON 报告
   - `tests/` 的回归测试与 `scripts/check_baseline.py` 阈值
   - `CHANGELOG.md`

## 版权与数据

- 禁止提交未获授权的教材词表、课文、例题、插图或角色名。
- 新增词表必须为原创、公有领域或已获合法授权，并在提交说明中写明来源与许可。
- 不得提交真实学习者/评分者的可识别个人信息；外部数据需去标识化并说明伦理流程。

## 提交规范

- 小步提交，提交信息建议使用 `feat:` / `fix:` / `docs:` / `test:` / `chore:` 前缀。
- PR 请说明：改了什么、为什么、如何验证、对冻结指标的影响。
- 新增依赖须说明必要性；核心运行路径不得引入重型依赖。

## 报告问题

请提供：复现命令、输入词条（或最小样例）、预期行为、实际输出、Python 版本与操作系统。