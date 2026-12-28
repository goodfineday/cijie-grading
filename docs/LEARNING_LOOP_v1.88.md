# 词阶 CiJie v1.88.0 学习应用 4.0（离线 / PWA）

> 本版是学习端增量升级：不改写 v1.87 及更早冻结模块、主词库（15,753 词）与冻结主内容库。全部新增内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、随包音频 0。

## 一、版本定位

- 保留 v1.87 全部学习闭环：3,200 词 / 128 周课程、128 篇词境读本、12 篇连续叙事锚定故事、6,540 行音频清单（0 随包音频）、四维分维度间隔掌握、三档学习强度、写作反馈 2.0、家长摘要与教师离线班级报告。
- 新增四类能力：
  1. **存储韧性 3.0**：`rev` + `updated_at`、IndexedDB 新旧状态合并、档案列表镜像、最近 5 份自动快照、损坏 JSON 隔离与 IDB 恢复、修复 v1.85 迁移键；
  2. **可安装 PWA 离线包**：`manifest.webmanifest` + `sw.js` + 192/512 原创图标，单文件 HTML 与 PWA 包同时交付；
  3. **14 天学习洞察**：活跃天数、连续打卡、到期/过期、易错词与下一步建议，全部为规则统计；
  4. **质量提示校准**：33 条 v1.86 AI 模拟 `revise_hint` 经确定性规则复核全部归为 `likely_false_positive`，但 `human_review` 仍为 `false`，不冒充人工。

## 二、存储契约

- localStorage 前缀：`cijie_learning_loop_v188_state_`；旧状态兼容 v1.87 / v1.86 / v1.85 前缀（含 `cijie_learning_loop_v185_state_`），并额外兜底精确旧键。
- IndexedDB：`cijie_learning_v188` / store `state`；同一 store 保存 `profile` 状态、`__profiles__`、`__current__` 与 `__snapshots__<profile>`。
- 冲突合并：先比 `rev`，再比 `updated_at`；若 localStorage 写入失败而 IDB 较新，重载时采用 IDB 并回写 localStorage。
- 快照：首次保存、切换档案、每 10 个修订号、导入前、重置前触发；最多保留 5 份；可在“本机数据与自动备份”中恢复最近一份早于当前修订号的快照。
- 边界：这是本机浏览器级防丢，不是云同步；清理浏览器站点数据仍可能丢失，换设备请导出 JSON。

## 三、PWA 离线包

- 路径：`dist/cijie-pwa-v1.88/`；入口 `index.html`，清单 `manifest.webmanifest`，Service Worker `sw.js`，图标 `icons/icon-192.png`、`icons/icon-512.png`。
- 缓存名：`cijie-pwa-v1.88.0`；同源资源缓存优先、网络回退；跨域请求不缓存、不引入第三方资源。
- 单文件 `dist/cijie-learning-loop-v1.88.html` 仍可直接双击离线打开（3,613,357 字节）；PWA 包用于 HTTPS/localhost 安装到桌面或主屏幕。
- 边界：只完成了桌面 Chromium（Edge 无头）真实浏览器 E2E；真实手机浏览器矩阵、iOS Safari 安装与长期缓存淘汰策略仍待实测。

## 四、14 天学习洞察

- 指标：`active_days_14`、`current_streak`、`longest_streak`、`overall_accuracy`、`due_today`、`overdue`、`leech_words`、`stable_words`、`mastered_words`。
- 建议码：`start_today` / `review_due` / `fix_leech` / `keep_streak` / `continue`。
- 易错词规则：练习 ≥3 次且正确率 <60%；按正确率、练习次数、字母序排序，最多展示 8 个。
- 边界：规则统计，不是测评、不是标准化测评、不预测成绩、不排名、不替代教师评价。

## 五、兼容与验证

- 保留 v1.87 冻结 HTML：`dist/cijie-learning-loop-v1.87.html`（3,591,254 字节）及更早 v1.86/v1.85/v1.84/v1.83 均不改写。
- v1.88 单文件：`3,613,357` 字节，SHA-256 `df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb`。
- 质量校准：33 条全部 `likely_false_positive`（其中引号句末 4 条、子串/连字符 6 条、自然重复 3 条、短释义阈值 20 条），`needs_human_spotcheck` 0 条；`human_review=false`。
- 真实边界：12/128 周锚定故事、0 随包音频、0 真实学生/真人教师/真实效度、真实手机矩阵 0、高学段深度不均衡，均未在本版改变。
