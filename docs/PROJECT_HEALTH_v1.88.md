# 词阶 CiJie v1.88.0 项目健康总览

- 版本：1.88.0；健康检查 29/29 通过；应用审计 88/88；桌面 Edge 无头 E2E 18/18。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库未改写；v1.87 及更早冻结 HTML 与报告保持不变。

## 一、v1.88 交付摘要

- 存储韧性 3.0：状态新增 rev 与 updated_at；localStorage / IndexedDB 冲突按修订号→时间戳合并；档案列表镜像；最近 5 份自动快照与页面恢复；损坏 JSON 隔离后尝试从 IDB 恢复；修复 v1.85 旧键前缀缺尾随下划线的真实缺陷。
- 可安装 PWA 离线包：`dist/cijie-pwa-v1.88/`（index.html、manifest.webmanifest、sw.js、192/512 原创 PNG 图标、安装说明）；缓存 `cijie-pwa-v1.88.0`，5 项预缓存，同源缓存优先与离线回退；单文件 `dist/cijie-learning-loop-v1.88.html` 同时保留。
- 14 天学习洞察：活跃天数、连续/最长打卡、到期/过期、易错词（≥3 次且正确率 <60%）、稳定/掌握与 5 类下一步建议；全部为规则统计，不是测评。
- 质量提示校准：33 条 AI 模拟 revise_hint 全部归为 likely_false_positive（引号句末 4 / 子串或连字符 6 / 自然重复 3 / 短释义阈值 20），human_review=false。
- 真实浏览器验证：桌面 Microsoft Edge 无头 E2E 18/18，覆盖迁移、保存、快照、损坏恢复、洞察渲染、Service Worker 控制与离线回退。

## 二、诚实披露

- E2E 仅在桌面 Chromium 无头环境执行；真实 Android/iOS 手机矩阵、iOS Safari 安装与长期缓存淘汰策略未实测。
- PWA 解决可安装与离线壳缓存，不新增音频；随包音频 0 个，发音仍依赖设备本地语音。
- 存储韧性是本机浏览器级防丢，不是云同步；清理站点数据仍可能丢失，换设备请导出 JSON。
- 学习洞察与提示校准都是规则统计/规则复核，不是测评、不是人工复核；真实学生数据 0、真人教师评分 0、人工复核 0；不是官方课标；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。

## 三、检查明细

| 检查 | 结果 | 详情 |
|---|---|---|
| version_1_88_0 | 通过 | 1.88.0 |
| app_audit_all | 通过 | 88/88 |
| build_matches_audit | 通过 | 3613357 |
| core_1800_adv_1400 | 通过 |  |
| weeks_128 | 通过 |  |
| anchor_kept | 通过 |  |
| audio_6540_zero | 通过 |  |
| storage_contract | 通过 |  |
| storage_v185_fix | 通过 |  |
| pwa_contract | 通过 |  |
| insights_model | 通过 |  |
| quality_calibration | 通过 |  |
| e2e_18_18 | 通过 | 18/18 |
| e2e_desktop_only | 通过 |  |
| no_real_data_claims | 通过 |  |
| boundary_v188 | 通过 |  |
| sdk_boundary | 通过 |  |
| doc:LEARNING_LOOP_v1.88.md | 通过 | 4022 |
| doc:PWA_v1.88.md | 通过 | 1161 |
| doc:DATA_SAFETY_v1.88.md | 通过 | 1572 |
| doc:INSIGHTS_v1.88.md | 通过 | 1491 |
| doc:QUALITY_CALIBRATION_v1.88.md | 通过 | 1029 |
| doc:UPGRADE_NOTES_v1.88.md | 通过 | 3016 |
| doc:PROJECT_HEALTH_v1.88.md | 通过 | 3813 |
| dist_app_exists | 通过 |  |
| dist_guide_exists | 通过 |  |
| dist_pwa_exists | 通过 |  |
| v187_frozen | 通过 |  |
| history_guard | 通过 | 104/104 |

## 四、仍未解决

1. 真实手机浏览器矩阵（Android Chrome / iOS Safari）未实测；iOS 添加到主屏幕与离线缓存淘汰仍需真机验证。
2. 随包音频仍为 0；12 篇锚定故事仅覆盖 22 个周次，非 128 周连续故事。
3. 真人复核 0、真实试点 0、真实效度 0；学习洞察、写作/口语反馈均不能替代教师评价。
4. G7 核心包义项 15/300、进阶包深度不均衡，仍如实保留。
5. 云同步/账号体系未提供（本版明确 no_cloud，隐私优先）；跨设备仍靠 JSON 导出导入。
