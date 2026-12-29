# 词阶 CiJie v1.93.0 发布报告（学习应用 6.3）

> 发布日期：2026-12-29。`synthetic=true / human_review=false / real_student_data=false`。

## 交付物

- 单文件离线应用：`dist/cijie-learning-loop-v1.93.html`（5,885,010 字节，SHA-256 `c0d309545217d154efe41e95e343b6f3ef50b5560d9b39e51453a3a31988ae2c`）
- PWA 离线包：`dist/cijie-pwa-v1.93/`（缓存 `cijie-pwa-v1.93.0`）
- 学习包：`reports/v1.18/learning_pack_v193.json`、`reports/v1.18/curriculum_volume_v193.json`
- 审计与验证：`reports/v1.18/learning_app_audit_v193.json`（107/107）、`reports/v1.18/pwa_e2e_v193.json`（19/19）、`reports/v1.18/project_health_v193.json`（25/25）、`reports/v1.18/doc_consistency_v193.json`（54/54）、`reports/v1.18/history_guard_v193.json`
- AI 模拟教研面板：`reports/v1.18/SYNTHETIC_TEACHER_PANEL_v1.93.md`（6 角色，synthetic=true / human_review=false）
- 说明文档：`docs/LEARNING_LOOP_v1.93.md`、`docs/UPGRADE_NOTES_v1.93.md`、`docs/PROJECT_HEALTH_v1.93.md`、`dist/cijie-learning-loop-guide-v1.93.md`

## 核心口径

- 内容词目 5,600（150 / 240 / 250 / 140 / 1,020 / 1,400 / 900 / 1,500，267 周）；词族 5,088；内容词目等效累计 195→470→755→910→1,985→3,415→4,335→5,858；词族等效累计 195→467→747→897→1,914→3,196→4,029→5,346。
- 10 条动态参考线：义教二级 605/805 在小学高第 10/11 周与小初衔接第 4/5 周；三级 1,600 在初中第 32/34 周；三级+基础 1,800 在初中第 42/45 周；高中必修 2,100 在高中第 4/8 周；选择性必修 3,000/3,200 在高中第 40/48 周、48 周/四级第 1 周；CET-4 4,147 在四级第 29 周/六级第 4 周；CET-6 5,418 在六级第 36 周、词族口径课程末差 72。
- 功能词螺旋 45/35/35/15/55/30/20/23（累计 258）；短语必学配额 535 条（既有 1,031 条）；认读/产出双目标；每日封顶 15/20/25/25/30/35/35/40 分钟；年龄门控 5/8/10/11/12/15/16/18 岁；主题矩阵 general 68.1% 待办；路径估算器；6 角色 AI 模拟教研面板。

## 边界

全部内容为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据 0、真人教师评分 0、人工复核 0；四六级量级仅作常见备考参考，2016 大纲 5,418 词目未复制；不是官方课标或标准化测评；不宣称提分或绝对零法律风险；IPA 按用户要求暂不作为完全自有版权阻塞项。
