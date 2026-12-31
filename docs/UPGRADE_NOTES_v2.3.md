# v2.3 升级说明（学习应用 7.3）

## 升级要点
1. 高学段内容深度第二批 36 词（senior / CET-4 / CET-6 各 12），两批累计 60 词；全部为 AI 原创、synthetic=true / human_review=false，仍待真人复核。
2. 新增全学段诊断后跳过/精简/强化路径（`diagnostic_compact_policy_v230`，8 学段规划模型，不改变 5,600 总量）。
3. 新增一页式八学段词量卡（`volume_card_v230`）与 CET-4/CET-6 核心+拓展候选展示结构（`extension_display_v230`；400/700 候选未产品化、不计入核心）。
4. 旧版 doc_consistency 包装器统一委派 v2.3，`check()` 默认只读，只有脚本入口写当前报告，避免测试写回历史报告。
5. 四层口径保持 5,600 内容词目 / 5,083 词族 / 5,858 内容词目等效 / 5,341 词族等效；258 个功能词、1,000 条必学短语配额与 267 周不变。

## 兼容性
- 状态键 `cijie_learning_loop_v230_state_`，读取并迁移 v2.2 及更早本机记录；旧 HTML/PWA 与历史报告均保留。
- 数据契约与阶段包输出到 `dist_data/cijie-2.3.0/`，不覆盖旧版本目录。

## 验证
- 学习应用审计 144/144、真实浏览器 E2E 20/20、项目健康 39/39、历史守卫 187/187。
- 单文件 `dist/cijie-learning-loop-v2.3.html`（7,242,234 字节，SHA-256 `a86d2f2d1a58b464f837d073f69e349e4450d381b7013be55dc0c52eba8e8c98`）；PWA `dist/cijie-pwa-v2.3/`（缓存 `cijie-pwa-v2.3.0`）。
- 全部仍为 synthetic=true / human_review=false / real_student_data=false；不宣称提分或绝对零法律风险。
