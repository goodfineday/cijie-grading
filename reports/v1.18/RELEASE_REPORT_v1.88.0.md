# 词阶 CiJie v1.88.0 发布报告

- 发布日期：2026-12-28
- 版本：1.88.0；算法冻结 CGF-1.4 / GAI-1.2；主词库 15,753 词与冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行）均未改写。
- 证据边界：全部新增内容为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`；真实学生数据 0、真人教师评分 0、人工复核 0、随包音频 0；不是官方课标、不是教材；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。

## 一、学习应用 4.0：从“能离线用”到“可安装、防丢、看得见进步”

新增 `src/cijie/learning_loop_v188.py`、`src/cijie/templates/learning_loop_v188.html` 与 `scripts/build_learning_loop_v188.py`，在不改写 v1.87 及更早模块、主词库与冻结主内容库的前提下交付四项增量能力与一项真实浏览器验证。

### 1. 存储韧性 3.0（数据防丢）

- **修订号与时间戳**：状态新增 `rev` 与 `updated_at`；每次保存先递增 `rev` 再写入；旧状态迁移时从 `updated` 补齐 `T00:00:00`，保证新旧状态可比。
- **冲突合并**：`stateNewer(a,b)` 先比 `rev`，再比 `updated_at`；当 localStorage 写入失败而 IndexedDB 较新时，重载采用 IDB 并回写 localStorage，解决“本地旧状态覆盖新状态”的丢数据风险。
- **档案镜像**：`__profiles__` 与 `__current__` 同步镜像到 IDB；本地档案列表损坏或丢失时可从 IDB 合并恢复。
- **自动快照**：`__snapshots__<profile>` 最多保留 5 份；首次保存、切换档案、每 10 个修订号、导入前、重置前触发；页面新增“恢复最近自动备份”，恢复前先把当前状态追加进快照列表，恢复后修订号继续递增；恢复逻辑深拷贝快照并捕获原始修订号，避免恢复消息与快照对象被后续递增污染。
- **损坏隔离**：localStorage JSON 解析失败时把原始字符串写入 `cijie_quarantine_*`，随后尝试从 IDB 恢复；IDB 也没有时回到干净状态。
- **真实缺陷修复**：v1.87 的 `LEGACY_KEYS` 中 `cijie_learning_loop_v185_state_` 漏写尾随下划线，导致 v1.85 状态迁移实际失效；v1.88 修复前缀并保留 `cijie_learning_loop_v185_state` / `cijie_learning_loop_v184_state` 精确旧键兜底。E2E 用引导页真实验证 v1.85 状态 `stage=primary_mid` 成功迁移。
- **边界**：这是本机浏览器级防丢，不是云同步；清理站点数据或更换设备仍可能丢失，换设备请导出 JSON。

### 2. 可安装 PWA 离线包

- 新增 `dist/cijie-pwa-v1.88/`：`index.html`（3,613,507 字节）、`manifest.webmanifest`（720 字节）、`sw.js`（1,483 字节）、`icons/icon-192.png`（743 字节）、`icons/icon-512.png`（3,073 字节）、`安装说明.txt`。
- manifest：名称「词阶 CiJie 学习闭环 4.0（离线 PWA）」、短名「词阶 CiJie」、`display=standalone`、`start_url=./index.html`、`scope=./`、`theme_color=#0f5c5c`、`background_color=#f7f2e7`；图标为 Python 标准库生成的原创 PNG，不依赖外部图片或字体。
- Service Worker：缓存 `cijie-pwa-v1.88.0`，预缓存 5 项（`./`、`./index.html`、`./manifest.webmanifest`、两个图标）；同源缓存优先、网络回退；`install` 预缓存并 `skipWaiting`，`activate` 清理旧缓存并 `clients.claim`；跨域请求不缓存。
- 页面：新增安装按钮（监听 `beforeinstallprompt` / `appinstalled`）、PWA 状态提示与 Service Worker 注册；`file://` 直接双击时自动退回单文件模式；不引入任何第三方脚本或外链。
- 边界：PWA 解决可安装与离线壳缓存，不新增音频、不替代真人复核；真实 Android/iOS 手机浏览器矩阵与长期缓存淘汰策略仍待实测；PWA 不是原生 App，不提供应用商店分发。

### 3. 14 天学习洞察（规则统计）

- 数据源仅为本机 `state.history`、`state.cards`、`state.skill_mastery`；14 天窗口以本地日期为最后一天向前 13 天。
- 指标：`active_days_14`、`current_streak`、`longest_streak`、`total_attempts`、`overall_accuracy`、`due_today`、`overdue`、`leech_words`、`stable_words`、`mastered_words`；今日未练时连续打卡允许从昨天起算，当天尚未开始不打断连续。
- 易错词：练习 ≥3 次且正确率 <60%，按正确率升序、练习次数降序、字母序排序，最多展示 8 个。
- 下一步建议码：`start_today` / `review_due` / `fix_leech` / `keep_streak` / `continue`；页面渲染 14 根日练习柱状图（灰柱为未练习）与建议文字。
- 边界：全部为规则统计，不是测评、不是标准化测评、不预测成绩、不排名、不替代教师评价。

### 4. 33 条 AI 模拟评审提示确定性校准

- 来源：`reports/v1.18/review_calibration_v187.json` 中 33 条 v1.86 AI 模拟 `revise_hint`。
- v1.87 分类：26 条 `likely_false_positive` + 7 条 `needs_human_spotcheck`；v1.88 确定性复核：33 条全部为 `likely_false_positive`，`needs_human_spotcheck 0 条`。
- 规则改进与计数：引号/括号句末标点 4 条；子串/连字符误报 6 条（含 `first-aid ... aid` 固定短语例外）；自然重复 3 条（如 `paper boat`、`zero to zero`）；短中文释义与译文长度比阈值误报 20 条。
- 重要边界：这是规则校准，不是人工复核；原提示全部保留，`human_review=false`、`synthetic=true`、`real_student_data=false` 不变。

## 二、真实浏览器端到端验证（Microsoft Edge 无头）

- 脚本：`scripts/e2e_pwa_v188.py`，本机 `ThreadingHTTPServer` + 同源 iframe + 被服务端挂起的 `/__hold.png` 强制 `msedge --dump-dom` 等待异步完成；`/index.html?offline=1` 直接断开连接模拟断网，验证 Service Worker 缓存回退。
- 结果：**18/18 通过**，覆盖页面标题、manifest 字段、图标可访问、Service Worker 激活与缓存 5 项、PWA 状态提示、首次练习保存 `rev=1`、自动快照 1/5、状态栏、v1.85 旧键迁移 `primary_mid`、换一题完成第二次练习后恢复自动备份（rev 2 → 恢复 rev 1 → 新修订号 rev 3）、恢复前当前状态进入备份列表、损坏 JSON 从 IDB 恢复且隔离 ≥1 条、洞察渲染、14 根日柱、Service Worker 控制页面、断网离线回退。
- 工程记录：先尝试 Node CDP，发现本机 Edge 144 页面级 WebSocket 对 `Runtime.enable` / `Runtime.evaluate` 超时；改用同源 iframe 与挂起资源方案，无需 CDP 即可稳定产出 18 项检查。测试记录不是真实学生数据。

## 三、构建产物与审计

- 单文件：`dist/cijie-learning-loop-v1.88.html`，**3,613,357 字节**，SHA-256 `df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb`。
- PWA：`dist/cijie-pwa-v1.88/index.html` 3,613,507 字节，SHA-256 `0709c60b11cc65c3b38c4db4864d822b4b227f1bf99eba9f7a06e0a9d197fc08`；`manifest.webmanifest` SHA-256 `ad744ce35b0f904090d9ea9d7504ac601b85a198c876d0d9c75ac9fbe964cd81`；`sw.js` SHA-256 `7d3bd671853cd267245427f2acd514742beb4ceabda095b2d11fc90ca4d44a64`。
- 重建：`python scripts/rebuild_v188.py` 全部通过——应用构建、真实浏览器 E2E 18/18、应用审计 **88/88**、数据契约导出 `dist_data/cijie-1.88.0`（15,753 / 3,145 / 4,535）、阶段包 11 档 31,100 行、历史守卫 **104/104**、健康总览 **29/29**、文档一致性 **95/95**。
- 冻结历史保持不变：v1.87 HTML 3,591,254 字节 SHA `fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94`；v1.86 / v1.85 / v1.84 / v1.83 逐字节校验通过。
- 元数据与文档：pyproject、CITATION.cff、.zenodo.json、NOTICE、README、CHANGELOG、ROADMAP、MODEL_CARD、DATA_CARD、SDK_AND_API、LEXICON、GRADE_ALIGNMENT 与 `docs/*_v1.88.md` 已同步；CI 新增 `v188_learning_app_pwa` job（恢复 v1.87 发布证据后重建 v1.88 并运行守卫与 `tests.test_v88`），v1.86 job 继续作为冻结产物回归。
- 全量单元测试：`Ran 808 tests ... OK (skipped=2)`；新增 `tests/test_v88.py` 13 项全部通过。

## 四、已知不足与下一阶段

1. 真实手机浏览器矩阵（Android Chrome / iOS Safari）未实测；iOS 添加到主屏幕、Safari 对 Service Worker 缓存与存储配额的行为需真机验证。
2. 随包音频仍为 0；6,540 行只是生产与权属台账；12 篇锚定故事仅覆盖 22 个周次，非 128 周连续故事。
3. 真实学生数据 0、真人教师评分 0、人工复核 0、真实效度 0；AI 模拟评审、合成班级样例与规则洞察只验证流程，不能替代真人证据。
4. G7 核心包义项 15/300、进阶包深度不均衡；写作/口语仍为规则反馈与自评量表。
5. 本版明确 `no_cloud`，不提供账号/云同步；跨设备依赖 JSON 导出导入；伦理审批、监护人同意、律师意见、软著/商标/DOI 仍未办理。