# 词阶 CiJie v1.88.0 本机数据安全与恢复

## 一、保存链路

1. 每次 `saveState()`：先递增 `rev`、写入 `updated_at`，再同步写 localStorage，异步镜像到 IndexedDB。
2. 每次保存同时镜像 `__profiles__` 与 `__current__`，localStorage 档案列表损坏或丢失时可从 IDB 合并恢复。
3. 快照写入 `__snapshots__<profile>`，最多 5 份；每 10 个修订号、首次保存、切换档案、导入前、重置前触发。

## 二、迁移与冲突

- v1.85 旧键修复：v1.87 误写为 `cijie_learning_loop_v185_state`（缺尾随下划线），v1.88 改为 `cijie_learning_loop_v185_state_`，并保留精确旧键兜底。
- 冲突合并：`stateNewer(a,b)` 先比 `rev`，再比 `updated_at`；IDB 更新时采用 IDB 并回写 localStorage，否则用本地覆盖 IDB。
- 坏 JSON：解析失败时把原始字符串存入 `cijie_quarantine_*`，随后尝试从 IDB 恢复；IDB 也没有时回到干净状态。

## 三、恢复入口

- 学习档案区 → “本机数据与自动备份” → “恢复最近自动备份”。
- 恢复前会把当前状态追加到快照列表（不覆盖历史），恢复后修订号继续递增，避免被旧备份反向覆盖。
- 换设备：导出学习记录 JSON → 新设备导入；导入/重置前会自动保留当前快照。

## 四、边界

- 不是云同步：没有云同步、没有账号系统、没有服务端；清理浏览器站点数据或更换设备仍可能丢失，请定期导出 JSON。
- 自动快照最多 5 份，不是无限版本历史。
