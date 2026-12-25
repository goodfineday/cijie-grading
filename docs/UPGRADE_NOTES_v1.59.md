# 词阶 CiJie v1.59.0 升级说明

**主题：正确性总收口——标准 IPA 重建、复习闭环、学段内容梯度、词元/短语/SDK 与导出可靠性**

版本：`1.59.0`（算法仍为 CGF-1.4 / GAI-1.2，分数公式与本轮不改动）；发布日期：2026-12-25。

## 1. 标准美式 IPA 重建（P0）

- 新增 `src/cijie/ipa.py`：CMUdict 批量首读音 → 标准美式 IPA；重读 `AH → ʌ`、重读 `ER → ɜr / ər`、多音节唯一主重音、多读音取 citation 首变体；`normalize_ipa_style` 新增 `single_primary_stress` 并把多余主重音降为次重音。
- `src/cijie/phonology.py` 保留 `ʌ / ɜr`，修复旧归一化把 `ʌ` 压成 `ə`、把 `ɜr` 变成 `ərr` 的系统性问题。
- 重建 `data/cijie_lexicon.tsv`（15,753 行，LF），同步 `src/cijie/data/cijie_lexicon.tsv`。来源分布：`cmudict_ipa` 14,609、`misaki_lexicon_ipa` 1,055、`cijie_manual_ipa` 52、`cmudict_spelling_variant` 37；IPA 缺失 0、非法字符 0、多主重音 0、多音节无主重音 0、重读音节以 `ə` 开头 0。
- 抽检：`but bʌt`、`does dʌz`、`just ʤʌst`、`spring sprɪŋ`、`hurry ˈhɜri`、`worry ˈwɜri`、`sustainable səˈsteɪnəbəl`、`tv ˌtiˈvi`。审计结果：`reports/v1.18/ipa_audit_v159.json`、`reports/v1.18/lexicon_v159_build.json`。
- **版权口径（用户确认）**：音标暂不要求完全自有版权；主词库来自 CMUdict / Misaki 开放许可与少量项目校订，不宣称 IPA 完全原创或绝对零法律风险。clean-room 版按设计仍不含第三方 IPA，仅作敏感性对照。

## 2. 间隔复习闭环（P0/P2）

- `review.py`：任何阶段答错统一次日复习（不再只对低阶段生效）；`validate_state` 增加 `created_at / updated_at / history / cards` 的日期顺序约束。
- `apply_responses` 支持可选 `attempt_id`：同一日期多次独立作答可顺序应用；重复导入同一 `attempt_id` 幂等跳过。

## 3. 学段预设：内容标记与现代种子梯度（P0/P1）

- 小学/初中 4 档继续 `exclude_flags={"high","medium"}`；高中与 CET 共 7 档改为 `exclude_flags=set()`，让 `death / fight / fear / crime` 等有教学价值的词不再被“整类排除”，改由排序与配额约束。
- 新增 `PRESET_SEED_CJI_CEILING_V159`、`PRESET_BAND_QUOTAS_V159`、`PRESET_SEED_SHARE_CAP_V159=0.60`、`curriculum_priority_v159`、`_is_seed_for_preset`：现代种子词不再全局硬优先，按档位设 CJI 上限与配额；`junior_core` 命中现代关键词 11/13（缺 `globalization / sustainable`），高中与 CET 各档命中 13/13；11 档数量仍为 500/800/1,600/1,800/2,100/3,000/3,100/3,500/4,200/4,500/6,000，平均 CJI 严格递增。
- 学段预设仍是**原创可配置预设，不是官方课标词表，也不承诺逐词对齐**；课标数字仅作量级参考。

## 4. 词形、短语与 SDK（P1）

- `content_overrides_v158.py` 增补 `is / am / are / were / been / being / does / did / has / broken / hidden / driven / lost` 为屈折形，`lemma` 归并到 `be / do / have / break / hide / drive / lose`。
- `grade_alignment.enrich_rows` 对 `base` 但 `lemma` 指向他词的元数据兜底改 `inflected`；同形词 `pos_secondary` 为空时回落到 `secondary_pos_for`，当前 `pos_secondary` 填充 307 词。
- `sdk.py` 输出 `lemma / entry_type / word_family_id / family_method / pos_secondary`；`lookup_word("was") → be`、`"is" → be`、`"has" → have`、`"does" → do`、`"went/gone" → go`、`"seen" → see`、`"risen" → rise`、`"done" → do`、`"broken" → break`。
- 短语索引挂到全部实词中心词：`care` 可见 `take care of / care about / care for`，`decision` 可见 `make a decision`。
- 缺失核心内容不再伪装完整：SDK 返回 `content_status="missing"`、`missing_content=["meaning_zh","example_original"]`、`meaning_zh=None`。当前 1,846 个缺内容词全部位于 G7，未编造释义。

## 5. 导出可靠性与 7 天计划（P1/P2）

- 小程序计划 `MINIPROGRAM_PLAN_DAYS=7`、`MINIPROGRAM_DAILY_NEW_LIMIT=20`；`plan.json` 升为 `cijie-miniprogram-plan-1.1`，新增 `daily_new_limit / total_words / introduced_total / remaining_count / truncated / next_plan_day`。500 词预设 7 天只安排前 140 词，剩余 360 词由下一轮计划承接，不再把 500 词不可执行地塞进 7 天。
- `words.csv` 统一 UTF-8 BOM + LF；Anki / Quizlet / 小程序 / XLSX 均原子写出。
- `export_learning_pack` 改为同级 staging 目录生成后整体替换；失败回滚并保留旧成功包与用户自定义文件。
- XLSX 与扁平记录新增 `content_status`（内容状态）列。

## 6. 数据与验证

- 重新导出 `data/cijie_core_content.tsv`（13,907 条）、`data/cijie_senses_phrases.tsv`（3,046 条：1,331 义项 + 1,715 短语，短语具确定性 `phrase.0001…` ID）。
- 新增 `scripts/quality_audit_v159.py` → `reports/v1.18/quality_audit_v159.json`（`passed=true`：IPA 全零错、元数据不变量零错、11 档数量 100% 匹配、单日上限合规）。
- 数据契约与 11 档学习包重建至 `dist_data/cijie-1.59.0/`（lexicon 15,753 / core 13,907 / senses_phrases 3,046 / stage packs 31,100 行，有义项 7,556 / 有短语 5,319 / 有用法 4,935）。
- 新增 `tests/test_v59.py`（12 项）；全量测试 **432 项通过（skipped=2）**。

## 7. 诚实边界与未完成事项

- 所有原创释义、例句、用法与导出内容均为 AI 辅助撰写/规则校验（`synthetic=true / human_review=false`），本轮“AI 模拟真人审校”不是真人审校。
- 1,846 个 G7 词仍缺核心内容；13,907 条核心例句尚无原创中文译文（`example_zh_present=0`，状态 `pending_original_translation_no_external_mt`），本轮**未接入任何外部机器翻译**以免来源污染。
- 当前**没有真实学生数据**；真人教师双评、律师复核、软件著作权、商标与 Zenodo DOI 均未完成；不宣称绝对零法律风险。
- 派生 `clean` 词库本轮未全量重建，保持 clean-room 敏感性对照用途；正式学习以主词库为准。