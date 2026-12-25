# 词阶 CiJie v1.58.0 发布报告

- 发布日期：2026-12-25
- 软件版本：`1.58.0`
- 算法版本：`CGF-1.4`（核心六维分级，冻结）+ `GAI-1.2`（学段对齐层，冻结）
- 版本主题：**正确性修复 + 现代主题学段覆盖 + 同形词原创内容**
- 版权边界：代码 MIT；原创内容按 `LICENSE-CONTENT.md`；本轮未新增词条、义项、短语、用法或 IPA 来源；17 条同形词覆盖释义/例句为项目原创或 AI 辅助原创，标注 `synthetic=true / human_review=false`；11 档预设是原创可配置预设，**不是官方课标、教材或考试范围**；项目仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成，不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。

## 一、本次升级

### 1. 复习闭环与状态安全（`src/cijie/review.py`、`src/cijie/cli.py`）

- 作答记录先按 `(date, 原始下标)` 稳定排序后再应用，乱序 CSV 不再把新日期阶段回滚；
- 以历史 `(date, word)` 为幂等键：重复导入相同结果跳过并输出 `skipped_duplicates`，同键不同结果报错；
- 拒绝早于学习者创建日期、或早于该词上次复习日期的作答；
- `attempts` 达 1000 上限时 `correct` 同步封顶，`accuracy` 保持 0–1；
- `validate_state` 校验 cards/history 结构、stage 0–6、计数非负、`correct <= attempts`、accuracy 与 `correct/attempts` 偏差 ≤ 0.02、日期严格 `YYYY-MM-DD`、历史字段与正确结果一致；
- 每日计划先取全部薄弱词再应用 `weak_limit`，修复上限场景返回 0；
- 初高中及以上预设新词优先 G3+，用尽后再回退 G1/G2；小学预设保持原顺序；
- 状态与计划文件强制 LF、结尾换行、原子替换。

### 2. 导出确定性（`src/cijie/exporters.py`）

- JSON / HTML / manifest / 计划 / 小程序 manifest 统一原子写入、LF 与结尾换行；
- XLSX 固定 1980-01-01 时间戳并排序条目，重复导出字节一致；
- 小程序 7 天计划改为 `divmod` 均分余数（15 词：`3/2/2/2/2/2/2`）；
- 导出前清理旧生成产物（`words.json` 等与 `miniprogram/`），保留用户自定义文件；
- `preset` 参数统一小写归一；ZIP 写入临时文件后原子替换。

### 3. 学段预设现代主题覆盖（`src/cijie/grade_alignment.py`）

- 新增 `CURRICULUM_MODERN_SEED_TERMS`（110 词，项目编辑顺序）、`_CURRICULUM_SEED_INDEX`、`MODERN_TOPIC_THEMES`、`PRESET_BAND_QUOTAS_V158` 与 `curriculum_priority_v158`；
- 初高中及以上 9 档预设采用“固定学段配额 + 原创现代种子/主题加权（现代主题 +0.65、base +0.20、屈折/专名 −0.50、学术 +0.10）+ 核心内容覆盖过滤”；
- 保留 11 档目标总量与 G1/G2 400/400 锁定口径、核心覆盖 1.0，以及 G1/G2 在前、其余按旧 `curriculum_priority` 降序的输出排序契约；
- 审计点名的 13 个现代词 `technology / data / software / climate / pollution / volunteer / stress / sustainable / innovation / globalization / assessment / algorithm / digital` 全部进入 `junior_basic`、`junior_core`、`senior_compulsory`、`senior_basic`、`senior_selective`、`senior_core`、`senior_elective`、`cet4_core`、`cet6_core`；旧词频尾部词 `goodly / wistful / approbation / hovel` 不再进入 `senior_core`。

### 4. 同形词元数据与原创内容（`src/cijie/content_overrides_v158.py`）

对 17 个词条做原地覆盖，不新增词条、不改变词频与学段带：

| 单词 | entry_type | lemma | 修正后核心释义（原创） |
|---|---|---|---|
| found | base | found | 建立；创办；find 的过去式 |
| may | base | may | 可以；可能；五月（May） |
| march | base | march | 行进；游行；三月（March） |
| august | base | august | 八月（August）；威严的 |
| polish | base | polish | 擦亮；抛光；波兰的；波兰语 |
| china | base | china | 中国；瓷器 |
| saw | base | saw | 锯子；看见（see 的过去式） |
| lay | base | lay | 放置；下蛋；lie 的过去式 |
| rose | base | rose | 玫瑰；rise 的过去式 |
| shot | base | shot | 射击；投篮；镜头；shoot 的过去式 |
| spoke | base | spoke | 辐条；说话（speak 的过去式） |
| thought | base | thought | 想法；思考；think 的过去式 |
| bit | base | bit | 一点；少量；咬（bite 的过去式） |
| felt | base | felt | 感觉（feel 的过去式）；毛毡 |
| drunk | base | drunk | 喝醉的；喝（drink 的过去分词） |
| had | inflected | have | 有；吃（have 的过去式/过去分词） |
| was | inflected | be | 是（be 的过去式） |

- `entry_structure.classify_word` 与 `grade_alignment.enrich_rows` 已接入覆盖表，未来重建词库时结构字段保持一致；
- 两份主词库 TSV 同步结构、词性、`pos_secondary` 与 `family_size`；
- `data/cijie_core_provenance.tsv` 中 17 条来源标记 `source_module=content_overrides_v158`、`batch_version=1.58`、`ai_assisted=true`、`human_review=false`；
- `pos_secondary` 保持原有 123 个多词性词口径，不新增多词性标记，多义信息写入核心释义；核心例句全库精确重复 0。

## 二、数据快照

| 数据 | 规模 |
|---|---:|
| 主词库 | 15,753 词 × 60 列 |
| IPA 覆盖 | 100%（`ipa_missing=[]`） |
| 原创核心释义/例句 | 13,907 条（G1–G6 100%，G7 66.36%） |
| 核心内容来源台账 | 13,907 条（其中 17 条 v1.58 覆盖） |
| 义项 / 短语 | 1,331 / 1,715（合计 3,046 条） |
| 用法易错提示 | 758 条 |
| 11 档学段学习包 | 31,100 行；with_sense 7,531 / with_phrase 5,320 / with_usage 4,915 |
| 数据契约 | `dist_data/cijie-1.58.0/`（7 个 JSONL + schema + manifest + NOTICE + stage_packs） |

11 档预设总量保持：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_compulsory` 2,100、`senior_basic` 3,000、`senior_selective` 3,100、`senior_core` 3,500、`senior_elective` 4,200、`cet4_core` 4,500、`cet6_core` 6,000；全部 `core_coverage=1.0`、`is_official_curriculum=False`。

## 三、验证

- `tests/test_v58.py` 共 24 项（v1.57 14 项 + v1.58 10 项）：乱序作答不回滚、重复导入幂等、冲突/早日期拒绝、状态校验与计数封顶、薄弱词上限、导出清理/LF、7 天均分、XLSX 字节确定性、同形词字段与内容、13 个现代词覆盖初高中/CET 预设、旧尾部词退出 `senior_core`、来源台账覆盖。
- 新增 `scripts/quality_audit_v158.py` → `reports/v1.18/upgrade_audit_v158.json`：`homographs.passed=17/17`、`modern_all_covered=true`、`duplicate_core_examples=0`、`duplicates_all=0`、`override_rows=17`。
- 全量测试：`python -m unittest discover -s tests` → **Ran 420 tests in 92.532s，OK（skipped=2）**。
- 文档一致性：`doc_consistency_v155/v156/v157/v158.py` 均返回 `issues: []`（v1.58 脚本 11 项新增检查 + v1.55–v1.57 历史检查全部通过）；`compileall` 退出码 0。
- 数据契约重建：`dist_data/cijie-1.58.0/`（`manifest.lexicon_version=1.58.0`，stage manifest `version=1.58.0`）。
- 干净 venv 安装 wheel 冒烟：`pip install --no-deps cijie_grading-1.58.0-py3-none-any.whl` 后 `cijie --version` 输出 `cijie 1.58.0 (CGF-1.4)`；`cijie export --preset junior_core --format json --no-zip` 得到 1800 词、13 个现代词缺失 0；`cijie review init/update/plan` 成功应用 2 条作答并生成计划（total=5, due=2, weak=0, new=3）；SDK `lookup_word("found")` 返回“建立；创办；find 的过去式”，`lookup_word("was")` 返回“是（be 的过去式）”。

## 四、复现命令

```bash
export PYTHONUTF8=1
export PYTHONPATH=src

python scripts/export_stage_packs_v154.py --out-dir dist_data/cijie-1.58.0/stage_packs
python scripts/export_data_contract_v140.py --out-dir dist_data/cijie-1.58.0
python scripts/quality_audit_v158.py
python scripts/doc_consistency_v158.py
python -m unittest discover -s tests
python -m build --wheel --sdist
```

## 五、发布资产

| 资产 | 字节数 | SHA-256 |
|---|---:|---|
| `cijie_grading-1.58.0-py3-none-any.whl` | 3,380,892 | `56d473a77cc46095d63c1365131168a60023ce0cee6ac1b3c8912a964946b590` |
| `cijie_grading-1.58.0.tar.gz` | 3,316,515 | `41d0aa9b337f45140314e5daae7672d42291a32608e09267eed6c99cf98446a0` |
| `cijie-1.58.0-data-contract.zip` | 10,382,794 | `948cedd7eda288d9d02bbacef947678aec69e4d6af8b154d6c2d731e9afc5f47` |
| `cijie-1.58.0-stage-packs.zip` | 4,630,150 | `68068fcbcb42aa0d07ff06f5501f5e1978818131dc12771ddecd483db94f6c8f` |

## 六、发布记录

- GitHub 主分支提交：`664757ad86551e01a9a7df73f934e5ca275f170b`（与本地提交 `f0c30933c603d1c99f56e87402b6327e08c88403` 同 tree `e7e6e20ef0b1595f385031bf438f469fb5bab300`）；本报告回读记录提交后主分支前进一提交（仅文档更新）。
- 标签：`v1.58.0`（附注标签对象 `ddd5628ee1bd9b3aba9b296d9e01ac898b204e45`，指向上述提交）。
- GitHub Release：`https://github.com/goodfineday/cijie-grading/releases/tag/v1.58.0`（release id `497310465`）；本机访问 `github.com:443` 不稳定，发布通过 GitHub REST API 完成。
- 资产上传状态（API 回读核验）：`cijie_grading-1.58.0-py3-none-any.whl` 3,380,892 字节 / `uploaded` / digest `sha256:56d473a77cc46095d63c1365131168a60023ce0cee6ac1b3c8912a964946b590`；`cijie_grading-1.58.0.tar.gz` 3,316,515 字节 / `uploaded` / digest `sha256:41d0aa9b337f45140314e5daae7672d42291a32608e09267eed6c99cf98446a0`；`cijie-1.58.0-data-contract.zip` 10,382,794 字节 / `uploaded` / digest `sha256:948cedd7eda288d9d02bbacef947678aec69e4d6af8b154d6c2d731e9afc5f47`；`cijie-1.58.0-stage-packs.zip` 4,630,150 字节 / `uploaded` / digest `sha256:68068fcbcb42aa0d07ff06f5501f5e1978818131dc12771ddecd483db94f6c8f`（四者均与本地 SHA-256 一致）。
- 说明：本机直连下载域 `objects.githubusercontent.com` 校验超时，资产完整性以 GitHub API 回读的 `state=uploaded`、字节数与服务端 `digest` 为准；发布后 GitHub Actions CI 结果尚待运行完成，不在本报告中预先宣称通过。
- 说明：本机 `git fetch` 访问 `github.com:443` 不稳定，发布通过 GitHub REST API 完成；发布后 CI 结果尚待 GitHub Actions 运行完成，不在本报告中预先宣称通过。

## 七、诚实边界

- 本版本是工程正确性、预设覆盖与原创内容修订，不是真实学生学习效果验证；项目仍**没有真实学生数据**，复习相关演示/测试均不是真实学习记录；
- 错因诊断仅根据填写的 `error_type` 给出学习建议，不是临床或教学诊断结论，也不替代教师判断；
- 11 档预设是原创可配置累计预设，不是官方课标、教材或考试范围；
- 本轮未新增词条、义项、短语、用法或 IPA 来源，未引入任何新的第三方词频、语料、词典、词表或模板；
- 17 条同形词覆盖释义/例句为项目原创或 AI 辅助原创，`synthetic=true / human_review=false`，未经真人逐条审读；
- G7 核心内容覆盖仍为 66.36%（3,641/5,487），未覆盖词不编造释义；
- 真人教师双评、律师意见、软著、商标与 Zenodo DOI 仍未完成；不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。
