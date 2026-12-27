# 词阶 CiJie v1.79.0 升级说明（质量收口 + 学习机制 2.0 + 6 周衔接营）

> 版本：1.79.0（2026-12-27）；算法冻结 CGF-1.4 / CiJie-2.2 不变；主词库保持 15,753 词。
> 本版不修改冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题 9,314 行），只补齐 300 词学习样板的学习端深度、输出练习与营期机制。

## 一、上一轮分析遗留的问题与本版处理

| 上一轮指出的问题 | v1.79 处理 | 结果 |
|---|---|---|
| 300 词样板有 58 条单层缺口（28 词缺义项、30 词缺短语） | 新增独立补充层 `src/cijie/data/launch_depth_supplement_v179.tsv`：28 条原创义项 + 30 条原创短语，构建学习包时合并并写入卡片 `supplement_layers` | 义项 + 短语双层完整由 242/300 升至 **300/300（100%）** |
| 学习机制偏浅：只有四选一识别，缺输出练习 | 每词新增 `quiz_spell`（看中文+首字母+字母数拼写）与 `quiz_zh`（中译英句子，自评） | 拼写输出 300/300；中译英 300/300 |
| 缺少掌握度模型 | 新增 5 级透明掌握度（未接触/见过/能辨认/能拼写/已掌握），识别与输出分别推进，连续 3 次答对且能拼写升为已掌握，答错降级 | 学习应用与 Python 引擎同一规则 |
| 无错词加练 | 新增 `select_extra_review`：`lapses>0 && stage<4` 且不在当天计划中的词，每天最多 6 个 | 合成走查触发 2,810 次加练 |
| 28 天计划只覆盖部分词池 | 新增 `build_camp_plan`：6 周 42 天，36 个学习日覆盖全部 300 词（前 12 个学习日各 9 词、其余学习日各 8 词），每第 7 天复盘且不排新词，复盘日并入本周前 8 词 | 6 周 / 42 天 / 36 学习日 / 6 复盘日；总复习 1088 次 |
| 缺可打印营期材料 | 新增 `scripts/build_camp_kit_v179.py`：6 周主题、42 天日程、分周 300 词表、家长一页纸、教师说明、空白周复盘表 | `docs/SIX_WEEK_CAMP_v1.79.md` + `dist/cijie-v1.79-six-week-camp.html` |
| 内容质量缺规则门禁 | 新增 `scripts/content_quality_v179.py`：检查 1,670 条例句与译文、题面与答案一致性、选项合法、跨词重复例句等 | blockers=0；警告 1 类（同词跨层例句复用 8 组） |

## 二、关键数字

- 300 词结构：名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4。
- 核心字段、译文、用法、词义题、完形题：300/300。
- 义项层 300/300；短语层 300/300；双层完整 **300/300（100.0%）**，其中 **58** 词由 v1.79 补充层补齐（28 条义项 + 30 条短语，origin=`cijie_original_ai_assisted_v1.79`）。
- 输出练习：拼写 300/300；中译英 300/300。
- 离线应用：`dist/cijie-learning-loop-v1.79.html`，681,825 字节，SHA-256 `1fb550dddf37002315a349e552921ca03ef3f519481cb348e284895a304dc024`；无外链、无第三方资源、0 个音频文件。
- v1.79 离线产物审计：25 项全部通过，issues=[]；Node 语法与桩 DOM 逻辑冒烟通过（Day 1 9 新词识别+拼写+1 次中译英、Day 2 复习、Day 3 错词加练、Day 7 周复盘）。
- 内容质量 lint：blockers=0；warnings=1；检查 1,670 条例句/译文，义项 481 / 短语 507 / 用法 382。
- 合成 6 周营走查：12 个虚构画像，13,328 次模拟交互（识别 12,041 次、合成正确率 63.1%；拼写输出 1,287 次、合成正确率 48.3%），错词加练 2,810 次，0 空白天；**仅为软件流程压力测试，不是学习效果证据**。
- 空白真人试点工具包：`docs/REAL_PILOT_KIT_v1.79.md` 与 `dist/cijie-v1.79-real-pilot-kit.html`，A/B 各 20 题、单词零重叠，状态 `awaiting_human_data`，0 条真人数据。
- 6 周营打印包：`docs/SIX_WEEK_CAMP_v1.79.md`（28,919 字节）与 `dist/cijie-v1.79-six-week-camp.html`（45,355 字节）。

## 三、接口与兼容性

- 顶层 `cijie.build_launch_pack()` 等 v1.78 API 保持原有语义（242/300），避免破坏 v1.78 历史回归；v1.79 新能力通过命名 API 提供：`build_launch_pack_v179`、`build_launch_cards_v179`、`pack_stats_v179`、`build_depth_a_rows_v179`、`update_mastery`、`select_extra_review`、`build_camp_plan`、`build_camp_summary`、`supplement_stats` 等。
- 离线应用状态键升级为 `cijie_learning_loop_v179_state`，schema=`cijie-learning-app-state-1.1`，可导入兼容 v1.78 的 `cijie-learning-app-state-1.0` 记录（缺省字段自动补齐）。
- 版本元数据、README、MODEL_CARD、DATA_CARD、ROADMAP、CHANGELOG、NOTICE、CITATION、Zenodo、SDK/LEXICON/GRADE_ALIGNMENT 文档同步至 1.79.0。

## 四、仍然没有解决/没有证据的事（诚实边界）

- 仍是 `synthetic_ai_assisted`（`synthetic=true / human_review=false`）：0 条真人教师评分、0 条真实学生数据、未做真人校准、未做伦理审批/监护人同意；11 档预设与 6 周营主题/can-do 为项目原创口径，**不是官方课标**。
- 仍无项目原创音频（0 个随包音频，仅 300 行录音脚本）；应用内本地朗读调用系统 `speechSynthesis`。
- G1/G2 31 篇短文可解码性 <95% 的改写、G4–G7 与 Top 2,000/3,000 A 级深度仍未完成。
- 300 词样板仍有 8 组同词跨层例句复用（规则 lint 警告，不阻断、不构成侵权）；真人审校时可替换其中一处以增加输入多样性。
- IPA 按用户决定暂不作为完全自有版权阻塞项；律师意见、软著、商标、时间戳/DOI 未办；不宣称绝对零法律风险。
