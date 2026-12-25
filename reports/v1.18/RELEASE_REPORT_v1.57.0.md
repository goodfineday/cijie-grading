# 词阶 CiJie v1.57.0 发布报告

- 发布日期：2026-12-25
- 软件版本：`1.57.0`
- 算法版本：`CGF-1.4`（核心六维分级，冻结）+ `GAI-1.2`（学段对齐层，冻结）
- 版本主题：**多端学习导出与复习闭环版**（Anki / Quizlet / XLSX / 打印 HTML / JSON / CSV / 小程序离线包 / 间隔复习 / 错词诊断）
- 版权边界：代码 MIT；原创内容按 `LICENSE-CONTENT.md`；本轮未新增词条、释义、例句、义项、短语、用法或 IPA 来源；AI 辅助内容与导出内容标注 `synthetic=true / human_review=false`；11 档预设是原创可配置预设，**不是官方课标**；项目仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成，不宣称绝对零法律风险。IPA 按用户要求暂不追求完全自有版权。

## 一、本次新增

### 1. 多端学习导出层（`src/cijie/exporters.py`）

- 输入：11 档原创学段预设之一，或自定义词表（TXT / CSV / TSV / 逗号分隔）；
- 输出：
  - `words.json`：结构化词表与边界声明；
  - `words.csv`：UTF-8 BOM，Excel/WPS 可直接打开；
  - `anki_import.tsv`：Anki 可导入 TSV（`#separator:tab` / `#html:true` / `#columns:Front\tBack\tTags`），正面=单词+音标，背面=词性+释义+原创例句+易错提示，标签 `CiJie::G3` 等；
  - `quizlet_import.tsv`：Quizlet 两列导入；
  - `cijie_words.xlsx`：最小 OOXML 工作簿（词表 + 说明两页，冻结首行、筛选、表头样式、列宽、自动换行）；
  - `printable.html`：自包含 A4 打印页，可浏览器打印或另存 PDF；
  - `miniprogram/`：`manifest.json` + `words.jsonl` + 7 天 `plan.json` 离线包；
  - `manifest.json`：来源、词数、未匹配词、文件大小与 SHA-256、边界；
  - 确定性 ZIP：固定时间戳与排序，同样输入产生同样 ZIP。
- CLI：`cijie export --preset ... | --words ... | --input ... --out DIR [--format ...] [--no-zip] [--json]`。
- 全部使用 Python 标准库，无新增依赖、无外部模板；单次最多 6,000 个匹配词；未收录词写入 `unknown_words`；一个都匹配不到时报错。

### 2. 间隔复习与错词诊断层（`src/cijie/review.py`）

- 本地匿名 JSON 状态 `cijie-learner-state-1.0`：`learner_id` 仅允许 1–64 位匿名编号，拒绝邮箱/手机号；`history` 只保留 `date/word/correct/error_type`，最多 10,000 条；
- 作答记录：CSV/TSV `word,correct[,error_type,date]`；支持 `0/1`、`true/false`、`对/错`、`正确/错误` 与常见中文错因别名；
- 原创透明阶段表（不是 SM2/FSRS 实现）：

| 阶段 | 标签 | 答对后间隔 | 答错处理 |
|---:|---|---:|---|
| 0 | 未掌握 | 1 天 | 保持 0，次日重来 |
| 1 | 初识 | 1 天 | 降到 0，次日重来 |
| 2 | 再认 | 3 天 | 降到 0，次日重来 |
| 3 | 不稳定 | 7 天 | 降到 1，次日重来 |
| 4 | 熟悉 | 14 天 | 降到 2，次日重来 |
| 5 | 稳固 | 30 天 | 降到 3，次日重来 |
| 6 | 掌握 | 60 天 | 降到 4，次日重来 |

- 错因诊断：`meaning`（词义）、`spelling`（拼写）、`pronunciation`（发音/音标）、`usage`（用法/搭配）、`listening`（听辨）、`form`（词形变化）、`other`（其他）；
- 每日计划：到期复习（按逾期天数、阶段、遗忘次数排序）+ 薄弱词（正确率 < 0.8 或有过遗忘）+ 新词（预设中未学过的词）；输出 Markdown 与 JSON；
- CLI：`cijie review init/update/plan/diagnose`。

## 二、演示结果

脚本 `scripts/demo_export_review_v157.py` 使用 **15 词**样例与 20 条匿名模拟作答记录（不是真实学生数据）：

- 导出 9 个文件（`words.json`、`words.csv`、`anki_import.tsv`、`quizlet_import.tsv`、`cijie_words.xlsx`、`printable.html`、`miniprogram/manifest.json`、`miniprogram/words.jsonl`、`miniprogram/plan.json`），ZIP 大小 21,093 字节；
- 复习状态 7 张词卡；错因计数：`meaning=2`、`spelling=2`、`pronunciation=1`；薄弱词：`protect`、`healthy`、`improve`、`environment`；
- 计划日期 2026-12-22：总计 12（到期复习 3 / 薄弱词 1 / 新词 8）；到期复习：`protect`、`healthy`、`improve`；薄弱词：`environment`。

详见 `docs/DEMO_EXPORT_REVIEW_v1.57.md` 与 `reports/v1.18/demo_export_manifest_v157.json`。

## 三、数据快照（未变）

| 数据 | 规模 |
|---|---:|
| 主词库 | 15,753 词 × 60 列 |
| IPA 覆盖 | 100%（CMUdict 14,494 / Misaki 1,055 / 手工校订 204） |
| 原创核心释义/例句 | 13,907 条（G1–G6 100%，G7 66.36%） |
| 义项 / 短语 | 1,331 / 1,715（合计 3,046 条） |
| 用法易错提示 | 758 条 / 526 词 |
| 话题索引 | 6,595 行 / 6,333 词 / 40.20% |
| 来源台账 | 13,907 条 |
| 11 档学段学习包 | 31,100 行（核心覆盖 100%） |

11 档预设：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_compulsory` 2,100、`senior_basic` 3,000、`senior_selective` 3,100、`senior_core` 3,500、`senior_elective` 4,200、`cet4_core` 4,500、`cet6_core` 6,000；全部 `core_coverage=1.0`、`is_official_curriculum=False`。

## 四、验证

- 新增 `tests/test_v58.py` 14 项：版本与导出、预设词表、全部导出格式与清单哈希、确定性 ZIP、Anki/Quizlet/CSV/HTML/小程序内容、XLSX ZIP/XML 合法性、错误与子集导出、预设 JSON 导出、匿名 ID 校验、状态往返、复习阶段转换、作答校验、错因诊断与每日计划、CLI 全流程。
- 全量测试：`python -m unittest discover -s tests` → **410 项通过（skipped=2）**。
- 文档一致性：`python scripts/doc_consistency_v157.py` → `issues=[]`；`scripts/doc_consistency_v156.py` 与 `scripts/doc_consistency_v155.py` 继续通过。
- 数据契约重建：`dist_data/cijie-1.57.0/`（7 个 JSONL + `schema.json` + `manifest.json` + `NOTICE` + `stage_packs/`）；`manifest.lexicon_version=1.57.0`，学段包 `version=1.57.0`。
- 干净 venv 安装 wheel 冒烟：`cijie 1.57.0 (CGF-1.4)`；`cijie export --preset primary_basic --format json --no-zip` 返回 500 词 / 0 未匹配；`cijie export --words "environment, protect, improve"` 返回 3 词并生成 ZIP；`cijie review init/update/plan` 正常输出计划。

## 五、复现命令

```bash
export PYTHONUTF8=1
export PYTHONPATH=src

python scripts/export_stage_packs_v154.py --out-dir dist_data/cijie-1.57.0/stage_packs
python scripts/export_data_contract_v140.py --out-dir dist_data/cijie-1.57.0
python scripts/demo_export_review_v157.py
python scripts/doc_consistency_v157.py
python -m unittest discover -s tests
python -m build --wheel --sdist
```

## 六、发布资产

| 资产 | 字节数 | SHA-256 |
|---|---:|---|
| `cijie_grading-1.57.0-py3-none-any.whl` | 3,372,286 | `439db1ab465af009710a7e2f9a624c668e006cd5ebe96d23b5ca70bc0cb4b195` |
| `cijie_grading-1.57.0.tar.gz` | 3,303,452 | `f857f5b2a69c1c60da4239764a95fdfae88de8455de902e0ead03df94a7f2021` |
| `cijie-1.57.0-data-contract.zip` | 10,365,448 | `c7ddc42f4ff6c970ac17d7d973850b132e1f984c8ad0b8e47949f5ef45f66846` |
| `cijie-1.57.0-stage-packs.zip` | 4,613,465 | `dd566fb7092c6dd696f9f08cec624abe355e6fa5f632022e0f6a8402c059b460` |

## 七、发布记录

- GitHub 主分支提交：`a92140cef3c82bede8365272a9374940d0800248`（与本地提交 `d41ad39cdae0075de8cb328c9f00883555e9414e` 同 tree `5e8edb210fb52d5f729965ed78e28f8e6e42ef08`）
- 标签：`v1.57.0`（标签对象 `5fae3abfd7b2b3afc23917cc04c5f1e288956ac7`）
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.57.0`（release id `497250233`）
- 资产上传状态（API 回读核验）：`cijie_grading-1.57.0-py3-none-any.whl` 3,372,286 字节 / `uploaded`；`cijie_grading-1.57.0.tar.gz` 3,303,452 字节 / `uploaded`；`cijie-1.57.0-data-contract.zip` 10,365,448 字节 / `uploaded`；`cijie-1.57.0-stage-packs.zip` 4,613,465 字节 / `uploaded`。
- 说明：本机 `git fetch` 访问 `github.com:443` 不稳定，发布通过 GitHub REST API 完成；本地提交哈希与远端不同但 tree 一致。发布后 CI 结果尚待 GitHub Actions 运行完成，不在本报告中预先宣称通过。

## 八、诚实边界

- 当前仍没有真实学生数据；本版本的复习演示为合成模拟记录，`synthetic=true / human_review=false`，不是真实学习效果证据；
- 错因诊断只根据填写的 `error_type` 给出学习建议，不是临床或教学诊断结论，也不替代教师判断；
- 复习排程是项目原创透明规则，不是 Anki/FSRS/SM2 实现，未做真实学习者的长期留存比较；
- 11 档预设只是按中国学段累计词汇量量级设计的原创可配置预设，不是官方课标、教材或考试范围；
- 本轮没有新增或修改词库、释义、例句、义项、短语、用法或 IPA 来源，也没有引入任何新的第三方词频、语料、词典或模板；
- 真实学生试测、真人教师双评、律师意见、软著、商标与 Zenodo DOI 仍未完成；不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。