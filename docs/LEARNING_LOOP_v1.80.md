# v1.80 离线学习闭环说明（输出反馈 · 错词本 · 状态迁移）

## 1. 学习流程

3 分钟启发式定级 → 6 周 42 天计划（36 个学习日 + 6 个周复盘日）→ 新词词卡 → 检索检测（四选一）→ 拼写输出（错因诊断）→ 可选中译英（自动预检 + 对照参考自评）→ 分级阅读（6 篇 G3/G4，own-band 可解码性 ≥95%）→ 间隔复习（1/3/7/14 天）→ 错词加练（最多 6 个/天）→ 周报、错词本与打印。

## 2. 拼写错因诊断（透明规则）

`diagnose_spelling(user_answer, target_word)` 返回 `cijie-spelling-diagnosis-1.0`，8 类：

| error_type | 含义 | 例子（目标 man） | 学生看到的提示 |
|---|---|---|---|
| correct | 正确 | man | 拼写正确 |
| empty | 未作答 | 空 | 还没有输入拼写 + 首字母/字母数提示 |
| missing_letter | 少写字母 | mn | 少写了字母：a |
| extra_letter | 多写字母 | mann | 多写了字母：n |
| transposition | 相邻字母写反 | mna | 应该是 “an”，你写成了 “na” |
| vowel_confusion | 元音混淆 | men | 元音字母写错了（e→a） |
| letter_substitution | 字母替换 | mam | 字母写成了别的字母（m→n） |
| multiple_errors | 多处差异 | mxxx | 少 0、多 1、替换 2 处 |

- 算法：先判相邻换位，否则对编辑距离 DP 回溯得到缺失/多余/替换；只做学习提示，**不是自动评分或教师评分**。
- 历史记录写入 `error_type`；周报按错因统计次数与占比。

## 3. 中译英自动预检（只提示，不判语法）

`check_translation_answer(user_answer, quiz_zh)` 返回 `cijie-output-feedback-1.0` 预检结果：

- 先做规范化：小写、去标点、常见缩写展开（如 it's → it is）、cannot → can not。
- 目标词检测含常见变形：不规则动词/名词复数/形容词比较级、-s/-es/-ed/-ing/-er/-est、去 e 加 ing、双写辅音、辅音+y 变 ies/ied/ier/iest。
- 6 种判定：`exact`（与参考一致）、`likely_ok`（目标词命中且长度比例 ≥0.55）、`too_short`（命中目标词但过短）、`missing_target`（长度接近但没检测到目标词，提示同义表达以自评结果为准）、`partial`（既无目标词又偏短）、`empty`。
- 预检后仍展示参考答案，由学生点“写对了/没写对”自评；历史记录写入 `precheck`。

## 4. 错词本

- `build_mistake_book(cards, records, history, limit=60)` 按 `lapses` 降序、正确率升序、词名排序；每个词给出释义、音标、G 段、掌握度、错误次数、练习/正确次数与正确率、主要错因、复习提示、例句与译文。
- 离线应用“周报”页展示拼写错因分布与错词本（最多 12 词），支持“打印 / 另存 PDF（含错词本）”与“导出错词本 Markdown”；独立打印示例见 `dist/cijie-v1.80-mistake-book.html`。
- 真实使用时数据只来自本机匿名 localStorage；示例文件为 AI 构造（synthetic=true）。

## 5. 状态格式与迁移

- v1.80 状态 schema：`cijie-learning-app-state-1.2`；兼容 `cijie-learning-app-state-1.1`（v1.79）与 `cijie-learning-app-state-1.0`（v1.78）。
- 读取顺序：当前键 `cijie_learning_loop_v180_state` → 旧键 `cijie_learning_loop_v179_state` / `cijie_learning_loop_v178_state`；载入时迁移并补全缺省字段。
- 导入 JSON 同样接受 1.0/1.1/1.2，并提示“已兼容迁移到 v1.80 状态格式”。

## 6. 隐私与离线

- 单文件离线应用 `dist/cijie-learning-loop-v1.80.html`（702,902 字节，SHA-256 `c13ebdc4e0787563ed4480c0479cd79e0a047c1acc1653937ab518efdf21dbd5`），无网络、无 `http(s)://` 外链、无外部脚本/字体/图片/音频。
- 不需要登录、不联网、不上传；学习记录只存在本机浏览器 localStorage；可随时导出 JSON、导出错词本 Markdown、打印或清空。
- 本地朗读仅调用系统 `speechSynthesis`；不捆绑任何音频文件。

## 7. 证据边界

- 错因诊断与中译英预检为项目原创透明启发式，不是标准化测评、自动评分或教师评分。
- 规则 lint、离线审计、JS 冒烟与 AI 规则预审均为 `synthetic=true / human_review=false` 的软件/内容自检，不代表真人教学效度。
