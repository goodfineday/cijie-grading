# 词阶 CiJie v1.78 升级说明

> 版本：1.78.0（2026-12-27）｜算法冻结：CGF-1.4 / GAI-1.2｜主词库冻结：15,753 词
> 本版本的主题：**把词阶从“词库与内容基础设施”推进到“可用的最小英语学习闭环”**，同时守住完全自有版权、科学分级、贴合中国学段与诚实 AI 标注四条底线。

## 1. 为什么要做 v1.78

v1.77 之前，项目已经具备 15,753 词主词库、15,753 条原创核心内容、4,535 条义项/短语、3,145 条用法、91 篇短文、11 档学段包、SDK、CLI 与本地 API，但离“学生真的拿起来就能学”还差最后一公里：用户拿到的是数据与工具，而不是一条被验证可运行的每日学习路径。v1.78 因此把重点放在**学习闭环**上，并且把“AI 可以模拟的部分”与“必须由真人完成的部分”严格分开。

## 2. 本版本新增内容

### 2.1 小升初英语衔接 300 词 A 级深度样板

- 选词范围：`junior_core` 学段成员中 `teaching_tiers_v177` 判定为教学 `depth` 的实词，排除 `content_flag` 为 `medium/high` 的词。
- 词性配额：**名词 140 / 动词 90 / 形容词 70**，共 300 词。
- 编辑排除项：**103 个仅用于学习端选词的排除词**，覆盖疑似屈折/同形词（如 thought / found / lay / felt / used / left / means / learned）、文学/历史/宗教或旧式称呼（如 sir / lord / fellow / frank / captain / king / wife / church / soul / spirit / chapter / master / lady / dear / queen / maid / folk / barn）与歧义/低优先级词（如 bill / chief / pride / vast / firm / pat / self / further）。排除项**不写回、不删除完整词库**，只在构建学习包时生效，并保留可审计清单。
- 学段带分布：G1 115 / G2 80 / G3 101 / G4 4。
- 深度口径：
  - `depth_basic_complete = 300`：核心释义、原创英文例句、中文译文、用法提示、词义与完形两类检索题、以及**义项或短语至少具备一层**，全部满足。
  - `depth_both_complete = 242`（80.67%）：**义项和短语两层都具备**。
  - 单层缺口：缺义项 **28 词**、缺短语 **30 词**、两层都缺 **0 词**。
  - 口径说明：`reports/v1.18/depth_a_300_v178.tsv` 的 `a_depth_complete` 仍按“义项与短语都有”口径，为 242 行；README 与 App 展示以 `depth_basic_complete=300`（基础完整）与 `depth_both_complete=242`（双层完整）并列解释，避免误读为“300 词双层全满”。

### 2.2 学习闭环引擎（`src/cijie/learning_loop_v178.py`）

- 300 词学习包 `build_launch_pack()`：逐词返回主词条、音标、中文释义、原创例句与中文译文、用法提示、义项/短语、两道四选一检索题。
- 12 题启发式定级 `build_diagnostic_items()` / `score_diagnostic()`：G2 / G3 / G4 各 4 题（词义 6 + 完形 6），得分比例 `<40% → G1 基础起步`、`<70% → G2 稳步衔接`、其余 `G3 加速提升`。界面明确写“启发式、不是标准化测试、不用于考试/分班/高利害决策”。
- 28 天透明计划 `build_launch_plan()`：每日新词 + 间隔复习，间隔为 **1 / 3 / 7 / 14 天**，不把算法说是“艾宾浩斯官方曲线”。
- 分级阅读 `select_reading_passages()`：只选 v1.77 可解码性审计中 own-band 覆盖率 ≥95% 的 G3/G4 短文，共 6 篇；G1/G2 低可解码篇目**不进入学习端**。
- 纸笔前测/后测 `render_pilot_form_items()` / `markdown_pilot_form()`：生成 A/B 两卷各 20 题，单词零重叠，供真人试点使用。
- 周报摘要 `build_learner_summary()`：只根据本机匿名学习记录输出结构化摘要，不采集个人信息。
- 选词编号：`LEARNING_LOOP_SCHEMA="cijie-learning-loop-1.0"`、`LAUNCH_PACK_SCHEMA="cijie-launch-pack-1.0"`、`LAUNCH_PLAN_SCHEMA="cijie-launch-plan-1.0"`、`DIAGNOSTIC_SCHEMA="cijie-diagnostic-1.0"`。

### 2.3 单文件离线学习应用（`dist/cijie-learning-loop-v1.78.html`）

- 生成方式：`python scripts/build_learning_app_v178.py`（模板 `src/cijie/templates/learning_loop_v178.html`，纯标准库）。
- 页面：首页 / 定级测 / 28 天计划 / 每日词卡与检测 / 分级阅读 / 周报 / 说明。
- 离线与隐私：单文件、无网络请求、无外链资源、无第三方脚本/字体/图片/音频、无登录；学习记录只写入浏览器 `localStorage`，可导出/导入 JSON，可打印周报。
- 交互保护：定级题选中态、跨天复习队列、导入数据清洗（拒绝坏结构）、打印样式均经过脚本冒烟。
- 语音：仅在“每日词卡”提供浏览器/系统原生 `speechSynthesis` 朗读按钮，界面明确标注为“系统语音，非项目原创音频”；项目自身**没有**录制任何音频。
- 分级阅读 6 篇：`g3_kite_afternoon`（A Kite in the Afternoon，100.0%）、`g3_bean_tent`（The Bean Tent，98.68%）、`g3_balcony_bird`（A Bird on the Balcony，98.65%）、`g4_corner_mirror`（The Corner Mirror，100.0%）、`g4_quiet_hour`（A Quiet Hour，98.67%）、`g4_weather_warning`（A Weather Warning，98.53%）。

### 2.4 音频边界与原创录音脚本

- `reports/v1.18/audio_recording_script_v178.tsv`：300 行（单词、音标、中文释义、原创例句、例句中文译文、建议停顿、文件名），`rights_status=pending_original_recording_or_buyout_tts_license`。
- 本版本**0 个音频文件**随包分发；项目不接入任何未授权的第三方 TTS 音频资产。
- 后续路径三选一：作者本人录制、雇佣配音并签买断协议、采购明确允许再分发的 TTS 并保存许可凭证。在完成前不宣称拥有原创音频。

### 2.5 空白真人试点工具包（`docs/REAL_PILOT_KIT_v1.78.md`、`dist/cijie-v1.78-real-pilot-kit.html`）

- 教师 20 分钟说明；表 A 前测 20 题与答案页；表 B 后测 20 题与答案页（A/B 单词零重叠）；家长/监护人知情同意；学生知情同意；4 周观察记录表；前后测汇总表；教师内容抽评表。
- 状态：`awaiting_human_data`，`real_human_data=false`，`real_student_count=0`，`real_teacher_count=0`。工具包只提供**空白模板**，没有编造任何真人姓名、分数或签名。

### 2.6 AI 模拟流程走查（`docs/AI_SIMULATED_WALKTHROUGH_v1.78.md`）

- 12 个确定性合成学习者画像，起点分布 G1 1 / G2 7 / G3 4；模拟走完“定级 → 28 天计划 → 每日词卡/复习 → 周报”；总模拟交互 8,865，合成正确率 63.0%，空白天数 0。
- 唯一用途是**软件流程压力测试**（检查状态机、复习排程、周报与导出在长周期下不崩）；不是学习效果证据，不能用于宣传“提分”“有效”，也不能替代真人教师或学生。

## 3. 质量审计与工程化

- `scripts/audit_learning_loop_v178.py`：17 项审计，覆盖 300 词完整度、配额、排除项生效、G3/G4 阅读可解码性 ≥95%、HTML 无外链/无第三方脚本/无内嵌音频、试点 A/B 无重叠、走查无空白天、音频脚本 300 行且 0 音频、文档数字一致与诚实标记。审计结果写入 `reports/v1.18/learning_loop_audit_v178.json`。
- `scripts/smoke_app_logic_v178.py`：用 Node 桩 DOM 在命令行运行应用主逻辑，模拟完成第 1 天与第 2 天学习（已验证 `pool=224, history=8, day2=16`），并运行 `node --check` 校验脚本语法。
- `scripts/build_learning_app_v178.py`：一次生成 HTML 应用、300 词学习包、300 词深度 TSV、音频脚本与构建摘要。
- `scripts/build_real_pilot_kit_v178.py`：生成空白真人试点工具包（Markdown / HTML / JSON）。
- `scripts/ai_sim_walkthrough_v178.py`：生成合成走查（JSON / Markdown）。
- 本版本新增 `scripts/rebuild_v178.py`、`scripts/project_health_v178.py`、`scripts/doc_consistency_v178.py` 与 `tests/test_v78.py`，并把数据契约/发布资产生成纳入统一重建入口。

## 4. 与 v1.77 的兼容性

- 主词库 15,753 词、CGF-1.4 / GAI-1.2、核心 15,753、用法 3,145、义项/短语 4,535、短文 91、话题索引 9,314 行**全部不变**；v1.78 只新增学习端派生模块与派生产物，不改冻结数据。
- 11 档学段学习包仍为 31,100 行，字段与 v1.77 一致。
- 旧测试保留 v1.75 历史数字守卫（4,419 / 3,115 / 23,378）和 v1.77 历史报告断言；只更新“当前版本/pyproject/CITATION/.zenodo/NOTICE/dist_data 路径”这类随版本滚动变化的断言。

## 5. 当前仍然存在的问题与不足（如实披露）

### 5.1 证据与真人数据（最高优先级）

1. **真实学生数据 0 条、真人教师评分 0 条**：`evidence_profile` 仍为 `synthetic_ai_assisted`，`calibrated=false`，`calibration_gate_eligible=false`。v1.78 的 12 画像走查是合成流程测试，不构成效度证据。
2. **真人试点尚未启动**：`docs/REAL_PILOT_KIT_v1.78.md` 是空白模板，`real_pilot_kit_v178.json` 状态 `awaiting_human_data`。需要伦理/学校审批、监护人同意与学生同意后才能收集数据。
3. **不能宣传提分或官方认证**：当前没有任何真实前后测结果；对外表述必须保持“原创分级词库 + 可用的学习闭环 + 待真人试点”。

### 5.2 内容覆盖与深度

4. **G1/G2 短文可解码性仍低于 95%**：v1.77 审计暴露的 31 篇修复队列本版本未直接改写；v1.78 学习端通过“只取 ≥95% 的 G3/G4 短文”规避，但小学低段阅读材料缺口仍在。
5. **300 词样板仍有 58 条单层缺口**：28 词缺义项、30 词缺短语；242/300（80.67%）双层完整，尚未达到 100%。
6. **全库 A 级深度仍集中在 300 词样板**：Top 2,000 / 3,000 的义项、短语与用法深度远未覆盖全库；G4–G7 学段深度短板仍在（G4 教学义项 8.11% / 短语 9.0%，G5 4.93% / 8.19%）。
7. **11 档预设不是官方课标**：学段档位是项目原创的可配置量级口径，不引用或复刻任何官方词表；300 词样板同样不是官方词表。
8. **选词排除项是学习端编辑策略**：103 个排除词只影响 300 词样板选词，不代表完整词库的词条有误；但这也意味着“小升初 300 词”不是任何官方词表，而是项目原创的可配置衔接包。

### 5.3 产品与内容资产

9. **没有项目原创音频**：300 行录音脚本已准备，但 0 音频；应用内朗读依赖设备系统语音，音色与可用性因设备而异。
10. **离线应用为单机 localStorage**：换设备/清缓存会丢失记录（需手动导出 JSON）；没有账号、云同步、家长端、教师端后台；不支持作为正式 SaaS 多用户使用。
11. **启发式定级不是心理测量**：12 题定级只做粗略起点建议，不能用于分班、考试或诊断；CAT 原型仍为模拟参数，不是真人校准 IRT。
12. **300 词学习包示例题可进一步丰富**：当前检索题为四选一（词义与完形各一），题型较单一；拼写、听辨、口语产出尚未纳入。
13. **无障碍与移动端体验**：仅做基础响应式与打印样式，尚未做屏幕阅读器、键盘全导航与真实低端机性能测试。

### 5.4 法律、合规与第三方

14. **IPA 非完全自有版权**：按用户决定暂不作为阻塞项；主词库 IPA 含 CMUdict（14,609）、Misaki（1,055）、人工校订（52）与拼写变体映射（37）。项目不宣称 IPA 完全原创。
15. **外部合规材料未办理**：无律师意见、软件著作权登记、商标注册、时间戳/公证、Zenodo DOI、伦理批准/监护人同意；不宣称绝对零法律风险。
16. **“完全自己的”边界**：词库、释义、例句、中文译文、义项、短语、用法、短文、话题、学习包、应用模板与录音脚本均为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`）；但“AI 辅助原创”不等于“真人逐条审校”，也不等于法律上自动排除所有争议可能。完全自有版权需要 OA 确认 → 建议律师复核材料；AI 生成内容本身的版权保护强度在部分法域仍有不确定性，须由律师评估。
17. **AI 辅助内容仍需真人抽检**：23,524 行逐条复核状态全部 `ai_simulated_pass_pending_human`；v1.78 新增内容同样 `synthetic=true / human_review=false`。AI 模拟教师意见、模拟走查、模拟审校均不冒充真人。

### 5.5 工程与数据

18. **v1.78 数据契约与发布资产**：主词库与内容数据不变，但 `dist_data/cijie-1.78.0/` 与 `dist/` 发布资产需在本次收口脚本中重新生成，之后才能作为正式发布版。
19. **性能基准未做**：HTML 应用体积约 486 KB，尚未在低端安卓机/旧浏览器做加载与存储上限测试；localStorage 配额、打印分页在部分浏览器可能差异。
20. **版本升级遗留**：旧测试中“当前版本”断言随 1.78.0 滚动更新，v1.75/v1.77 历史断言与历史文档块保持不变。

## 6. 下一步优先级（建议）

| 优先级 | 事项 | 完成标准 |
|---|---|---|
| P0 | 真人试点（0 → 1） | 完成学校/监护人同意，至少 1 位教师 + 1 个班使用 A/B 卷与内容抽评表；回收原始数据并保留同意记录；不满足则继续 `awaiting_human_data` |
| P1 | 补 300 词样板 58 条单层缺口 | 28 词补义项、30 词补短语，全部原创并标 `synthetic=true / human_review=false`；目标 300/300 双层完整 |
| P1 | 修复 G1/G2 低可解码短文 | 31 篇修复队列逐篇改写或降级替换，own-band 可解码率全部 ≥95% |
| P1 | Top 2,000 A 级深度补强 | 按 `priority_gap_queue_v177` 分批补义项/短语/用法，逐批审计与留痕 |
| P2 | 原创音频 | 300 词录音/合法买断 TTS，保存许可与授权链；完成后才在学习端提供项目音频 |
| P2 | 产品化 | PWA 可安装、导出/导入、无账号本地隐私模式；评估家长周报与教师批量管理 |
| P3 | 证据升级 | 完成真实试点与真人双评后，才更新 `evidence_profile` 与 `calibrated` 状态；任何对外宣传不得越过真实数据 |
| P3 | 法律合规 | 律师复核 AI 辅助创作与第三方音标许可，评估软著/商标/时间戳/DOI |

## 7. 复现命令（Windows PowerShell）

```powershell
cd 'F:\词汇分级'
$env:PYTHONUTF8='1'
$env:PYTHONPATH='F:\词汇分级\src'
python scripts\build_learning_app_v178.py
python scripts\audit_learning_loop_v178.py
python scripts\smoke_app_logic_v178.py
python scripts\build_real_pilot_kit_v178.py
python scripts\ai_sim_walkthrough_v178.py
python scripts\rebuild_v178.py
python scripts\doc_consistency_v178.py
python -m unittest discover -s tests -p "test_v78.py" -v
```

## 8. 一句话总结

v1.78 让词阶第一次拥有一条**学生可以离线打开、按天学习、当周复盘**的最小闭环，并用 300 词深度样板证明了“科学分级 + 学段衔接 + 原创例译 + 检索检测”的内容标准可以工程化复制；但真人效果证据、G1/G2 短文、全库深度、原创音频与法律登记仍是下一阶段必须如实推进的硬任务。