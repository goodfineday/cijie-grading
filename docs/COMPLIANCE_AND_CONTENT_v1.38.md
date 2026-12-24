# v1.38 版权、来源与内容治理说明

## 1. 本轮变更

- **G5 核心内容补齐 219 条**：`src/cijie/core_content_v138.py`，全部为本项目独立撰写的中文释义与英文例句，未抄用任何教材、词典、教辅或第三方内容。核心内容合计 **9,511 条**，G1–G5 覆盖率均为 100%。
- **8 档原创可配置学段量级预设实现 100% 核心内容覆盖**：`primary_basic 500`、`primary_core 800`、`junior_basic 1,600`、`junior_core 1,800`、`senior_basic 3,000`、`senior_core 3,500`、`cet4_core 4,500`、`cet6_core 6,000`。这些是产品配置，不是官方课标原文，也不复制任何官方词表、教材目录或单元词表。
- **预设排序修正**：`grade_alignment.py` 同一学段内按「非敏感优先 → level → GAI 从易到难」排序；`grade_rank=1` 表示该带内最应先学的词。修正了此前同带内按高 GAI 优先截取的问题。
- **内容安全**：8 档预设全部排除 `high` 与 `medium` 内容敏感词；`cet4_core`/`cet6_core` 由不排除改为排除两类标记，预设输出全部为 `content_flag_counts={"none": target}`。
- **再修正 15 个明显词性误判**（`src/cijie/pos_extra.py`）：accurate、adequate、delicate、desolate、desperate、fortunate、immediate、ultimate、intimate、moderate、dual、oral→adj；climate、frigate→noun；heal→verb。
- 许可结构不变：代码 MIT；原创词库/标注/释义/例句/义项/短语/文档 `CiJie-Original-Content-1.0`；默认版 IPA 仍来自 CMUdict/Misaki 构建期转换（`NOTICE` 已声明）；clean-room 版不含第三方 IPA 字符串。

## 2. 可验证断言

- `scripts/verify_provenance_v133.py`：**8/8 PASS**。
- `scripts/audit_core_content.py`：**9,511 条核心内容 0 问题**。
- `scripts/ai_editorial_review_v133.py`：核心 9,511 条 0 问题；义项/短语 649 条 41 条启发式提示（多为短语词头未逐字出现/不规则屈折）；`human_review=false`。
- `scripts/curriculum_alignment_v138.py`：8 档全部达到目标、核心覆盖 100%、无 `high/medium` 标记；G1–G5 核心覆盖 100%；G3–G5 中无 `supplemental_corpus` 词（除儿童池豁免 sunroom）。
- 测试：**283 项通过（skipped 2）**，含 `tests/test_v41.py`（G5 核心 100%、8 档预设核心 100% 且无敏感标记、同带由易到难、15 个词性修正、迁移 6 词）。

## 3. 诚实边界

1. 词库与内容为**自动辅助预标注 + AI 模拟预审**，未做全库真人复核；AI 模拟不是真人验证。
2. 1,010 个现代补充词是短文本实测 + 强收缩（medium）；抬至 G6 是保守默认，不等于真实难度已被实测。
3. 现代语料仅 53 篇 / 9,295 token；公版文本仍占词频主体。
4. 核心内容 G6/G7 覆盖为 45.01% / 23.41%，仍不是全库词典；义项 280 条、短语 369 条。G1–G5 与 8 档预设已 100%，但 G6/G7 未追求全量硬铺。
5. G1→G2→G3 学段均值梯度非严格递增（G3 吸收 the/of/man 等高频功能词）；G3→G7 严格递增。
6. GAI 切点 ±2 内 6,143 词（39.00%），低确定 36.53%；高级词占比内控线 94.96%（below_min 6）。
7. 本轮为排序口径与词性表修正，未改 CGF-1.4 / GAI-1.2 公式与切点，也不是重新训练模型。
8. 默认版 IPA 来自 CMUdict/Misaki 构建期转换，使用默认版须保留 `NOTICE` 致谢；clean-room 版无第三方 IPA 但 P 维精度略低。
9. 外部效标仅 Wang & Chen (2020) 一个；未做律师正式法律意见、软件著作权登记或商标注册。
10. “完全零法律风险”无法由技术或文档绝对保证；商用上线前建议法务复核并完成软著登记（见 `docs/IP_REGISTRATION_PACK_v1.38.md`）。