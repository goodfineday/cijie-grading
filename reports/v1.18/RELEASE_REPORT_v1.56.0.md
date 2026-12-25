# 词阶 CiJie v1.56.0 发布报告

- 版本：`1.56.0`（CGF-1.4 / GAI-1.2；CiJie-Original-Frequency-1.4）
- 发布日期：2026-12-25
- 分支 / 标签：`main` / `v1.56.0`（提交与远端信息见文末“发布记录”）
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.56.0`
- 定位：**产品化接口与真实数据采集启动版**——把“能分级”推进到“能被老师、家长、开发者直接调用，并能开始规范采集真实数据”。

> 诚实边界：本版本**没有真实学生数据**，没有真人教师双评、律师意见、软著、商标或 Zenodo DOI；AI 辅助内容与规则预检一律 `synthetic=true / human_review=false`；IPA 仍为 CMUdict / Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险。

---

## 1. 版本目标与完成情况

对照 v1.55 路线图，v1.56 聚焦四件事，均已落地：

| 目标 | 状态 | 交付 |
|---|---|---|
| 让外部能以最小成本调用分级能力 | 已完成 | 高层 SDK `cijie.sdk` + CLI `lookup` / `analyze` |
| 让“闪念单词”等宿主有稳定本地接口 | 已完成 | 标准库 HTTP API `cijie serve`（默认 `127.0.0.1`） |
| 让真实效度采集可执行、可预注册、可审计 | 已完成（采集工具） | Pilot Kit `cijie pilot init` + `cijie pilot analyze` + `cijie.efficacy` |
| 让内容审校有优先级、不冒充真人 | 已完成（规则预检） | 3,000 词审校队列：高 33 / 中 371 / 低 2,596；`reviewed_count=0` |

仍待真实数据：真实学生试测、真人教师双评、实证校准 CGF/GAI、Zenodo DOI、律师复核、软著与商标。

---

## 2. 新增与变更清单

### 2.1 高层 SDK（`src/cijie/sdk.py`）

- `lookup_word(word, include_content=True)`：常见屈折还原（`environments → environment`），返回 IPA、CJI 与 95% 区间、GAI 与后验、学段、释义/例句/义项/短语/易错搭配、难度提示、`review_status` 与 `synthetic / human_review` 标记。
- `batch_grade(words, include_content=False, target_preset=None)`：去重、未收录词单列、学段/阶段分布与 GAI 低置信计数。
- `list_presets()`：11 档原创学段预设元数据，明确 `is_official_curriculum=False`。
- `analyze_wordlist(...)`：推荐预设（首个 ≥90% 覆盖）、11 档覆盖、目标预设外需补学词、按 GAI/词频排序的 1–30 天学习路径（短计划复习间隔 1/3/7 天）、可选 Markdown 报告。
- `analyze_text(...)`：文本 tokenize + 词形还原 + 学段画像 + 难词列表 + 学习路径。
- 边界：所有结果均为相对难度与原创预设，不是官方课标或精确测量。

### 2.2 本地 HTTP API（`src/cijie/api_server.py`）

- 纯标准库 `ThreadingHTTPServer`，无新增依赖；默认监听 `127.0.0.1:8787`，无鉴权，不面向公网。
- 端点：`GET /health`、`GET /v1/presets`、`GET /v1/word/<word>`、`POST /v1/grade`、`POST /v1/analyze`、`POST /v1/profile-text`、`POST /v1/responses`、`GET /v1/responses/summary`。
- 采集隐私：仅接受 `participant_id,item_id,correct,group,grade`；拒绝额外字段、疑似手机号/邮箱、非词库题项、非法 `correct`；按 `(participant_id,item_id)` 去重；原始 CSV 仅写本地 `--data-dir`；摘要只返回聚合计数。
- 限额：请求体 ≤2 MB；每请求 ≤2,000 词、≤2,000 条记录；CORS 默认关闭，需显式 `--cors-origin`；默认不打访问日志（`CIJIE_API_LOG` 才开启）。

### 2.3 Pilot Kit 与真实效度入口（`src/cijie/pilot.py`、`src/cijie/efficacy.py`）

- `pilot init` 默认生成 50 人 × 100 词 = 5,000 行空白模板、题项表、采集协议、预注册模板、manifest；按 CJI 四分位分层抽样，`seed` 可复现；`contains_real_data=false`。
- `pilot analyze` 复用 `efficacy.py`：Rasch 词项难度、CJI/GAI/zipf 相关、bootstrap 95% CI、样本充分性；`--cohort real` 必须 `--attest-real`；`--cohort synthetic_demo` 强制 `synthetic=true / real_evidence=false`。
- 样本门槛：pilot ≥50 人 / ≥100 词 / ≥1,000 作答；formal ≥100 人 / ≥300 词 / ≥10,000 作答；未达门槛不标记 `real_evidence=true`。
- `scripts/real_efficacy_v155.py` 保留为兼容入口，调用新模块。

### 2.4 内容审校队列（`scripts/content_review_queue_v156.py`）

- 产物：`reports/v1.18/content_review_queue_v156.tsv`、`reports/v1.18/content_review_summary_v156.json`、`docs/CONTENT_REVIEW_QUEUE_v1.56.md`。
- 范围：按自有词频 zipf 降序前 3,000 词；输出风险分、标记、释义/例句与空白真人复核列。
- 分布：高优先 **33**、中优先 **371**、低优先 **2,596**；24 条 `content_flag_high` 与 20 条 `content_flag_medium` 全部进入高/中优先；规则调整后 G1/G2 例句敏感词命中为 0（移除 `love` 误报）。
- **不修改**词库、核心内容、义项/短语、用法或 `review_status`；`synthetic=true / human_review=false / reviewed_count=0`。

### 2.5 演示报告

- `docs/DEMO_WORDLIST_REPORT_v1.56.md` 与 `reports/v1.18/demo_wordlist_v156.json`：30 个常用词，目标 `junior_core`，推荐 `senior_basic`，覆盖 **23/30（76.7%）**，需补学 7 词（`culture / healthy / decide / protect / improve / environment / tradition`）。
- 该词表为维护者临时选取的演示用词，不是任何教材单元词表，也不含教材专有角色或课文。

### 2.6 版本、元数据与文档

- 包版本、`pyproject.toml`、`CITATION.cff`、`.zenodo.json` 统一 `1.56.0`。
- 新增 `docs/SDK_AND_API.md`、`docs/PILOT_KIT_v1.56.md`、`docs/COMPLIANCE_AND_CONTENT_v1.56.md`、`reports/v1.18/RELEASE_REPORT_v1.56.0.md`、`scripts/doc_consistency_v156.py`、`tests/test_v57.py`。
- 更新 `README.md` 当前版本块、`CHANGELOG.md`、`docs/ROADMAP.md`、`docs/REAL_VALIDATION_PLAYBOOK.md` 与 CI 检查。
- 数据内容与 v1.55 一致，无新增第三方词频、语料、词典、词表或 IPA 来源。

---

## 3. 数据快照（与 v1.55 一致）

| 指标 | 数值 |
|---|---:|
| 主词库 | 15,753 词 / 60 列 |
| 标准 IPA 覆盖 | 100%（CMUdict 14,494 / Misaki 1,055 / manual 204） |
| 原创核心释义/例句 | 13,907 条（G1–G6 100%，G7 66.36%） |
| 义项 / 短语 | 1,331 / 1,715，合计 3,046 |
| 用法易错层 | 758 条（526 词） |
| 话题索引 | 6,595 行 / 6,333 词 / 40.20% |
| 核心来源台账 | 13,907 / 13,907 |
| 11 档学习包 | 31,100 行 |
| 数据契约 | `dist_data/cijie-1.56.0/`（7 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`） |

既有局限不变：G7 仍余 1,846 词无原创核心；GAI 低置信 35.8%；G2−G3 均值差 95% CI 跨 0；真实逐词增量效度不可得；AI 模拟 ΔR²=0.0439 仅为 synthetic 诊断。

---

## 4. 验证记录

### 4.1 自动化测试

- `python -m unittest discover -s tests`：**396 项通过（skipped=2）**，包含新增 `tests/test_v57.py` 17 项：SDK、API（含并发线程、PII 拒绝、去重、限额、坏 JSON）、Pilot 抽样与空白模板、合成/真实队列边界、CLI 与审校队列产物。
- 文档一致性：`python scripts/doc_consistency_v156.py` 与 `doc_consistency_v155.py` 均 `ok=true / issues=[]`。

### 4.2 关键冒烟

| 检查 | 结果 |
|---|---|
| `cijie lookup environment` | `CJI 63.7`（区间 `[55.0, 75.4]`）、IPA、释义、例句与易错搭配正常 |
| 30 词 `analyze` | `matched=30 unknown=0 target=junior_core coverage=0.7667 need=7` |
| `pilot init` 默认规模 | 5,000 条作答行（50 人 × 100 词），模板 `correct/group/grade` 为空，`contains_real_data=false` |
| `GET /health`（干净 venv） | 返回 `version=1.56.0`、`algorithm_version=CGF-1.4` |
| 隐私拒收 | 手机号、邮箱、额外字段 `name`、非词库题项、非法 `correct`、含中文年级均被拒绝且不落盘 |
| 合成演示 | `synthetic=true / real_evidence=false / sample_adequacy=insufficient` |
| 真实队列未签认 | 退出码 2，`ok=false / real_evidence=false` |

### 4.3 构建与干净环境验证

- 构建产物（`dist/`）：

| 资产 | 字节数 | SHA256 |
|---|---:|---|
| `cijie_grading-1.56.0-py3-none-any.whl` | 3,352,337 | `a6e918f2b669237c3b47619918eb2ac5b3f9b330476d08af919ccb0db8fdfee4` |
| `cijie_grading-1.56.0.tar.gz` | 3,278,887 | `1155820ce1cde99f8e2b7c44c2d62e321deae10ba0c35f224ff7cf375cb9c4bd` |
| `cijie-1.56.0-data-contract.zip` | 9,956,866 | `e4a4efcc550fe4e1f23a23a671f9ab8eb7104f04a6e5db0d27946522546cbda5` |
| `cijie-1.56.0-stage-packs.zip` | 4,525,613 | `ffa0cfc052f2bd66d9704b6995c074cc28e054172b008dafd7f40fdffda15392` |
- 干净 venv 安装 wheel（`pip install --no-deps`，Python 3.13）后实测：`cijie --version` 输出 `cijie 1.56.0 (CGF-1.4)`；`lookup environment` 返回 IPA/CJI；`analyze` 返回 `matched=3 unknown=0 ...`；`pilot init` 输出 `schema=cijie-pilot-kit-1.0 / version=1.56.0`；SDK 返回 `match_form=environment / CJI 63.7`；进程内启动 API 后 `/health` 返回 `1.56.0 / CGF-1.4`，`/v1/word/environments` 返回 `environment 63.7`，`POST /v1/responses` 返回 `accepted=1`。

---

## 5. 复现命令

```powershell
cd F:\词汇分级
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "F:\词汇分级\src"

# 规则预检队列
python scripts\content_review_queue_v156.py

# 演示词表报告
python -m cijie analyze --words "apple, library, friend, family, water, school, morning, animal, teacher, garden, weather, holiday, environment, protect, improve, decide, make, problem, future, culture, habit, explain, opinion, experience, travel, healthy, respect, courage, ancient, tradition" --preset junior_core --days 7 --out docs\DEMO_WORDLIST_REPORT_v1.56.md --json-out reports\v1.18\demo_wordlist_v156.json --quiet

# 数据契约与学习包
python scripts\export_stage_packs_v154.py --out-dir dist_data\cijie-1.56.0\stage_packs
python scripts\export_data_contract_v140.py --out-dir dist_data\cijie-1.56.0

# 测试与一致性
python -m unittest discover -s tests
python scripts\doc_consistency_v156.py
```

---

## 6. 已知问题与后续

- `analyze_wordlist(include_content=True)` 为了补齐内容层会二次调用 `batch_grade`，功能正确但大词表下可优化为单次遍历（不影响本版本正确性）。
- 规则预检仅覆盖词频前 3,000 词，且属于确定性规则；33 条高优先条目需要真人逐条判断，规则仍可能误报/漏报。
- 本地 API 无鉴权、无 TLS、无限流；不可直接暴露公网。
- 真实学生数据仍为空白；下一步按 `docs/PILOT_KIT_v1.56.md` 启动试点，优先取得 ≥50 人 × ≥100 词 × ≥1,000 作答的预注册 pilot。
- 真人教师双评、律师复核、软著、商标与 Zenodo DOI 仍待外部资源；正式商用前建议完成。

---

## 7. 发布记录

- 发布提交：`v1.56.0` 标签所指向的提交（本地 `git log -1 v1.56.0` 可查）
- 远端 `main`：与 `v1.56.0` 标签指向同一提交
- 标签：`v1.56.0`
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.56.0`
- 资产上传核验：4 个资产均为 `uploaded`（wheel / sdist / data-contract zip / stage-packs zip），SHA256 见上表