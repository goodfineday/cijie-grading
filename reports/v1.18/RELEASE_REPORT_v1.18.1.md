# 词阶 CiJie v1.18.1 发布报告（内容与验证收口）

日期：2026-12-23　｜　算法：CGF-1.4 / GAI-1.2 / CiJie-2.2　｜　词库：15,753 词

## 1. 本次继续完成的内容

### 1.1 原创内容 QA 与修正
- 新增 `scripts/audit_core_content.py`：检查 1,100 条原创释义/例句的重复、空字段、例句过短、词头未出现、`a/an` 冠词搭配、敏感词示例；输出 `reports/v1.18/core_content_audit.json`。
- 修正三处：
  - `bake`：`Grandma will bake a apple cake for us.` → `... an apple cake ...`
  - `ok`：`Is it okay if I open the window?` → `Is it ok if I open the window?`
  - `beer`：改为中性成人限定例句 `This drink is called beer, and it is only for adults.`
- 审计结果：`n_entries=1100`，`issue_counts={}`，`ok=true`；3 条敏感词头作为复核提示单列（`attack`、`battle`、`beer`），不当作结构错误。

### 1.2 核心内容学段动态同步
- 发现历史 `CORE_ENTRIES` 中旧 G1 条目的 `grade_band` 与 v1.18 新学段不一致（478 条，如 `attack/battle→G4`、`beer→G5`）。
- `core_content.py` 启动时从随包词库同步 `grade_band`；`scripts/export_core_content.py` 导出时同样按词库覆盖；`data/cijie_core_content.tsv` 已重导出。
- 修复后核心内容学段与词库一致，避免旧 G1 标签被下游误用。

### 1.3 AI 模拟真人验证扩展
- `ai_validation.py` 新增 `simulate_child_review()`：模拟 3 位“儿童适龄审查员”，对全部 G1/G2 共 683 词做 1–5 分适龄性评分（≥4 视为适龄）。
- 评分特征独立于 CJI/GAI/child_tier：词频、具象度、词长、抽象后缀、成人主题；带个体偏差与噪声。
- 结果：共识均分 **4.522**，适龄率 **96.63%**（660/683），**23** 词进入复核清单（最低为 `supermarket`、`dangerous`、`expensive`、`important`、`work` 等）。
- 输出 `reports/v1.18/ai_validation/ai_child_review.csv` 与 `ai_validation.json` 的 `child_appropriateness_review` 字段。
- 明确边界：这是合成 AI 预验证，分数集中于高分区，不把 α/ICC 当信度证据；不是真人教师评审。

### 1.4 测试与发布
- 181 项测试通过（`python -m unittest discover -s tests -q`）。
- 版本升至 `1.18.1`；`pyproject.toml`、`CITATION.cff`、README、CHANGELOG、`__init__.py` 同步。
- 重新构建 wheel/sdist，提交、打 `v1.18.1` 标签并发布 GitHub Release。

## 2. 诚实边界

1. 内容审计只覆盖结构/冠词/敏感词/词头等可自动检查项，不替代真人语义审校；3 个敏感词头仍需按 `content_flag` 过滤。
2. AI 儿童适龄评审是规则化合成预验证，存在高分区集中与循环启发式局限；23 词复核清单应优先交给真实教师确认。
3. 词性 95.09%、语域 49.71%、具象度 94.82%，G3–G7 多数词仍无原创释义（G3 22.0%，G4–G7 接近 0），未逐词人工词典审校。
4. 外部效标仍为与 L2 AoA 的中等相关（0.4666）；不是课程效度、考试难度或专八能力证明。
5. 不能承诺“绝对零法律风险”；正式商发前仍建议律师复核第三方许可原文并抽样审阅原创内容。