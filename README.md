> **v1.76 当前版本（真实学段优先 + 教学有效目标口径 + G4/G5 40 个实词 / 49 条义项 / 68 条短语 / 30 条用法 + 证据分级 + 800 条模拟审校）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **真实学段补强**：从真实 G4/G5 学段带精选 40 个高频教学实词，新增 49 条义项 + 68 条短语，义项/短语层达 **4,535 条（1,921 义项 + 2,614 短语）**，全部含唯一原创中文译文；新增 30 条 G4/G5 用法，用法层达 **3,145 条 / 2,852 词**，高频前 2,000 / 3,000 / 5,000 词覆盖 **95.95% / 83.47% / 55.08%**。② **口径升级**：新增教学有效目标定义（排除功能词/数词/感叹词/屈折/专名/缩写，不强制其义项短语）；`junior_core` 1,568 个教学实词：教学用法 **100.0%**、教学义项 **60.52%**、教学短语 **64.22%**（全词口径义项 53.94% / 短语 62.06%）；教学有效目标缺口队列 **812 词**，三层完整 **756 词（48.21%；缺用法 0 / 缺义项 619 / 缺短语 561；排除非教学目标 232 词）**；新增 G1–G7 原始学段带画像：G4 教学义项 8.11% / 短语 9.0%，G5 教学义项 4.93% / 短语 8.19%，明确真实学段深度短板。③ **证据分级**：新增 `evidence_level=synthetic_ai_assisted`、`human_reviewed=false`、`calibrated=false`，SDK `lookup_word` 输出 `evidence_level / human_reviewed / calibrated`，数据契约、阶段包、项目健康总览透传证据画像与表述护栏。④ **模拟审校与台账**：800 条分层规则 AI 模拟审校均分 **4.9916**，其中 159 条（19.88%）双评分一致率 0.9969；全层来源/审校台账 **23,524 行**（核心 15,753 + 用法 3,145 + 义项短语 4,535 + 短文 91）；全部 `synthetic=true / human_review=false`，不是真人教师审校。⑤ **效度与诚实边界**：CAT 模拟平均 18.185 题、RMSE 0.3457，学习增益模拟组间差 4.2978，均保持模拟且 `calibration_gate.eligible=false`；独立留出 `junior_core` **65.0%** 短板未变；11 档预设是项目原创量级锚点，**不是官方课标**；**没有真实学生数据**、无真人双评、无伦理批准/监护人同意、无律师意见/软著/商标/时间戳/DOI；IPA 按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。⑥ **产品与文档**：91 篇原创分级短文、263 行预教清单、话题索引 9,314 行 / 8,848 词（56.17%）、11 档学习包 31,100 行、双学段教师包与走查、`docs/UPGRADE_NOTES_v1.76.md`、`tests/test_v76.py` 同步；预教清单只作教师课前提示，不是官方分级。
> **v1.75 历史（高中学段深度再补 + 40 个 G6/G7 核心实词 / 61 条义项 / 74 条短语 / 30 条高中用法 + 初中/高中双学段教师包与端到端走查 + 23,378 条全层台账）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **高中学段缺口再补**：从 `senior_core` 跨预设缺口队列精选 40 个 G6/G7 高中核心学术与多义实词（28 个 G6 + 12 个 G7，含 experience / conversation / influence / educational / association / extraordinary / consequently / significance / significant 等），新增 `src/cijie/senses_phrases_v175.py`、`senses_phrases_v175_a.py`（27 义项 + 34 短语）与 `senses_phrases_v175_b.py`（34 义项 + 40 短语），共 **61 条义项 + 74 条短语**（全部配唯一原创中文译文，`duplicate_zh=0`、缺译文 0、跨层重复例句 0、校验失败 0）；义项/短语总量升至 **4,419 条（1,873 义项 + 2,546 短语）**。② **高中用法补强**：新增 `sources/v1.75/usage_new_a.txt` **30 条 G6/G7 原创用法易错提示**，用法层升至 **3,115 条 / 2,852 词**（G6 389 / G7 137；top2000/top3000/top5000 覆盖 **95.95% / 83.47% / 55.08%**）。③ **学段深度提升**：`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **52.44%** / 短语 **60.28%** / 话题 54.56%；初中缺口队列降至 **1,070 词**，三层完整 **730 词（40.56%）**，缺用法 0 / 缺义项 856 / 缺短语 715；高中 **`senior_basic` 用法 85.83% / 义项 38.90% / 短语 43.53%**、**`senior_core` 用法 78.23% / 义项 34.40% / 短语 38.60%**；只用预设成员+词频，**不使用 holdout 选词**，独立留出 `junior_core` **65.0%（52/80）** 短板如实保留。④ **双学段教师闭环**：`teacher_pack_review_v175` 扩展为 `junior_core` 与 `senior_core` 两个 40 词演示包（高中包直接选用 v1.75 新增 40 词，40/40 词均有用法、义项与短语），每包 7 文件 + manifest + 同名 ZIP，22/22 项自动检查通过；新增 `teacher_workflow_walkthrough_v175`，由 AI 模拟教师/学生走查双学段教师包、SDK 检索与 CAT CLI 流程（均 `synthetic=true / human_review=false`）。⑤ **全层来源台账**：`full_content_provenance_v175.tsv` **23,378 行** = 核心 15,753 + 用法 3,115 + 义项短语 4,419 + 短文 91，未归因 0；`ip_asset_manifest_v175` 最终文件数与 combined_sha256 以 `reports/v1.18/ip_asset_manifest_v175.json` 为准。⑥ **审计与模拟审校**：`quality_audit_v175.json` 通过；逐条 AI 模拟台账 **23,378 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.984**、below4=0（**不是真人**）；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）保持 `calibration_gate.eligible=false`；学段学习包 31,100 行同步更新（含义项 10,839 行、含短语 12,475 行、含用法 23,128 行）。⑦ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/走查/专家意见不冒充真人；11 档预设**不是官方课标**；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 未办理，不宣称绝对零法律风险。⑧ **口径沿用**：话题索引 9,314 行 / 8,848 词；原创分级短文 91 篇与预教清单 263 行；全部新增内容与审核记录均标注 `synthetic=true / human_review=false`，不能替代真人审校。详见 `docs/UPGRADE_NOTES_v1.75.md` 与 `tests/test_v75.py`。

> **v1.74 历史（高中学段深度补齐 + 40 个 G6 学术/多义实词 / 51 条义项 / 80 条短语 + 跨预设多学段缺口队列 + 23,213 条全层台账 + 教师包与模拟证据同步重建）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **面向高中学段扩层**：新增 `src/cijie/senses_phrases_v174.py` 与 A/B 两组原创数据，围绕 `senior_core` 缺口队列新增 **51 条义项 + 80 条短语**（覆盖 40 个 G6 高中核心学术与多义实词：especially / development / frequently / nevertheless / explanation / intelligence / examination / expedition / protection / possibility 等；全部配唯一原创中文译文）；义项/短语总量由 4,153 条增至 **4,284 条（1,812 义项 + 2,472 短语）**，`duplicate_zh=0`、缺译文 0、跨层重复例句 0、校验失败 0。② **学段深度提升**：`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **52.00%** / 短语 **59.44%** / 话题 54.56%；初中缺口队列降至 **1,084 词**，三层完整 **716 词（39.78%）**，缺用法 0 / 缺义项 864 / 缺短语 730；高中 **`senior_basic` 义项 37.87% / 短语 42.13%**、**`senior_core` 义项 33.31% / 短语 37.17%**（用法 77.37%）；只用预设成员+词频，**不使用 holdout 选词**。③ **跨预设多学段缺口队列**：新增 `preset_gap_queues_v174.tsv/json`，覆盖全部 11 档预设，逐档输出缺口词数与按“缺失层数→词频”排序的优先队列（`junior_core` 1,084、`senior_basic` 2,210、`senior_core` 2,705、`cet6_core` 5,197），并生成 `docs/GRADE_GAP_QUEUES_v1.74.md`。④ **全层来源台账**：`full_content_provenance_v174.tsv` **23,213 行** = 核心 15,753 + 用法 3,085 + 义项短语 4,284 + 短文 91，未归因 0；`ip_asset_manifest_v174` 最终文件数、字节数与 combined_sha256 以 `reports/v1.18/ip_asset_manifest_v174.json` 为准。⑤ **审计与模拟审校**：`quality_audit_v174.json` 通过（译文 100%、重复英文例句 0、重复译文 0）；逐条 AI 模拟台账 **23,213 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.984**、below4=0、精确一致率 0.9885（**不是真人**）；复核队列 high 0 / medium 403 / low 733。⑥ **产品与证据同步**：教师包 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，自动检查 11/11 通过、AI 模拟教师评分 4.5/5；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）保持 `calibration_gate.eligible=false`；独立留出 `junior_core` **65.0%（52/80）** 短板未变；学段学习包 31,100 行同步更新（含义项 10,599 行、含短语 12,128 行）。⑦ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/专家意见不冒充真人；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 未办理，不宣称绝对零法律风险。⑧ **口径沿用**：用法层 **3,085 条 / 2,822 词**（top2000/top3000/top5000 覆盖 **95.90% / 82.90% / 54.56%**）；话题索引 9,314 行 / 8,848 词；原创分级短文 91 篇与预教清单 263 行；全部新增内容与审核记录均标注 `synthetic=true / human_review=false`，不能替代真人审校。详见 `docs/UPGRADE_NOTES_v1.74.md` 与 `tests/test_v74.py`。

> **v1.73 历史（junior_core 义项与短语再扩容 + 85 个实词 / 99 条义项 / 170 条短语 + 可交互 CAT 原型 + 23,082 条全层台账 + 元数据文案修复）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **义项与短语再扩容**：新增 `src/cijie/senses_phrases_v173.py` 与 A/B/C/D 四组原创数据，围绕 `junior_core` 缺口队列新增 **99 条义项 + 170 条短语**（覆盖 85 个高频实词，全部配唯一原创中文译文）；义项/短语总量由 3,884 条增至 **4,153 条（1,761 义项 + 2,392 短语）**，`duplicate_zh=0`、缺译文 0、跨层重复例句 0、校验失败 0。② **学段深度提升**：`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **51.22%** / 短语 **58.28%** / 话题 54.56%；缺口队列由 1,207 词降至 **1,102 词**，三层完整由 593 词升至 **698 词（38.78%）**，缺用法 0 / 缺义项 878 / 缺短语 751；只用预设成员+词频，**不使用 holdout 选词**；`primary_basic`/`primary_core`/`junior_basic` 的义项/短语覆盖同步提升。③ **可交互 CAT 原型**：新增 `cijie cat start/answer/status` CLI 与本地 API `/v1/cat/session`、`/v1/cat/answer`、`/v1/cat/session/<id>`，基于核心原创词义生成 4 选 1 题；题项参数由 CJI 确定性映射为**模拟参数**（`synthetic_parameters=true / real_evidence=false`），不是真实 IRT 标定，**不作高利害决策**。④ **全层来源台账**：`full_content_provenance_v173.tsv` **23,082 行** = 核心 15,753 + 用法 3,085 + 义项短语 4,153 + 短文 91，未归因 0；`ip_asset_manifest_v173` 最终文件数、字节数与 combined_sha256 以 `reports/v1.18/ip_asset_manifest_v173.json` 为准。⑤ **审计与模拟审校**：`quality_audit_v173.json` 通过（译文 100%、重复英文例句 0、重复译文 0）；逐条 AI 模拟台账 **23,082 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.9835**、below4=0、精确一致率 0.988（**不是真人**）；复核队列 high 0 / medium 403 / low 733。⑥ **产品与证据沿用**：教师包 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，自动检查 11/11 通过、AI 模拟教师评分 4.5/5；CAT 模拟（600×120，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）保持 `calibration_gate.eligible=false`；独立留出 `junior_core` **65.0%（52/80）** 短板未变。⑦ **元数据修复**：修正 v1.72 模块/聚合注释“120 个实词”应为 121，并同步刷新 `pyproject.toml`、`CITATION.cff`、`.zenodo.json`、`NOTICE` 的旧版摘要。⑧ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/专家意见不冒充真人；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 未办理，不宣称绝对零法律风险。⑨ **口径沿用**：用法层 **3,085 条 / 2,822 词**（top2000/top3000/top5000 覆盖 **95.90% / 82.90% / 54.56%**）；话题索引 9,314 行 / 8,848 词；原创分级短文 91 篇与预教清单 263 行；全部新增内容与审核记录均标注 `synthetic=true / human_review=false`，不能替代真人审校。详见 `docs/UPGRADE_NOTES_v1.73.md` 与 `tests/test_v73.py`。

> **v1.72 历史（junior_core 义项与短语双扩容 + 144 条义项 / 242 条短语 + 121 个高频实词原创例译 + 22,813 条全层台账）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **义项与短语双扩容**：新增 `senses_phrases_v172.py` 及 A/B/C 三组原创数据，围绕 `junior_core` 缺口队列新增 **144 条义项 + 242 条短语**（覆盖 121 个高频实词，全部配唯一原创中文译文）；义项/短语总量由 3,498 条增至 **3,884 条（1,662 义项 + 2,222 短语）**，`duplicate_zh=0`、缺译文 0、校验失败 0。② **学段深度提升**：`junior_core` 1,800 词覆盖为用法 **100.0%** / 义项 **46.50%** / 短语 **51.83%** / 话题 54.56%；缺口队列由 1,354 词降至 **1,207 词**，三层完整由 446 词升至 **593 词（32.94%）**，缺用法 0 / 缺义项 963 / 缺短语 867；只用预设成员+词频，**不使用 holdout 选词**。③ **全层来源台账**：`full_content_provenance_v172.tsv` **22,813 行** = 核心 15,753 + 用法 3,085 + 义项短语 3,884 + 短文 91，未归因 0；`ip_asset_manifest_v172` 覆盖源码、脚本、来源、测试、文档与核心数据，最终文件数、字节数与 combined_sha256 以 `reports/v1.18/ip_asset_manifest_v172.json` 为准。④ **审计与模拟审校**：`quality_audit_v172.json` 通过（译文 100%、重复英文例句 0、重复译文 0）；逐条 AI 模拟台账 **22,813 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.9835**、below4=0、精确一致率 0.988（**不是真人**）；复核队列 high 0 / medium 403 / low 733。⑤ **产品与证据沿用**：教师包 7 文件（含自包含 A4 `print_pack.html`）+ ZIP，自动检查 11/11 通过、AI 模拟教师评分 4.5/5；CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）保持 `calibration_gate.eligible=false`；独立留出 `junior_core` **65.0%（52/80）** 短板未变。⑥ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/专家意见不冒充真人；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 未办理，不宣称绝对零法律风险。⑦ **口径沿用**：用法层仍为 **3,085 条 / 2,822 词**（top2000/top3000/top5000 覆盖 **95.90% / 82.90% / 54.56%**）；话题索引 9,314 行 / 8,848 词；原创分级短文 91 篇与预教清单 263 行不变；全部新增内容与审核记录均标注 `synthetic=true / human_review=false`，不能替代真人审校。详见 `docs/UPGRADE_NOTES_v1.72.md` 与 `tests/test_v72.py`。

> **v1.71 历史（junior_core 用法缺口清零 + G6/G7 用法补强 + 义项短语扩容 + A4 打印教师讲义 + 22,427 条全层来源/审校台账）**：⓪ **主词库 15,753 词与 CGF-1.4 / GAI-1.2 冻结不变**。① **用法层**：`sources/v1.71/usage_new_01..05.txt` 提交 284 条原创用法（224 条补齐 `junior_core` 全部缺用法词 + 60 条 G6/G7），经全量幂等去重后合计 **3,085 条 / 2,822 词**（G1 251 / G2 414 / G3 1,057 / G4 402 / G5 465 / G6 362 / G7 134）；top2000/top3000/top5000 覆盖 **95.90% / 82.90% / 54.56%**。② **义项与短语**：新增 `senses_phrases_v171.py`，66 条义项 + 129 条净增短语，合计 **3,498 条（1,518 义项 + 1,980 短语）**，全部有唯一中文译文；修复 `PHRASE_BY_TEXT` 大写短语查找失效 bug。③ **教师产品包**：`teacher-pack` 输出 7 个文件（新增自包含、离线 A4 打印的 `print_pack.html`：预教词表、用法卡片、原创短文与译文、理解题答案、造句任务），另加 manifest 与确定性 ZIP；教学建议均为 AI 模拟教研建议（`synthetic=true / human_review=false`）。④ **学段深度与缺口**：11 档画像中 `junior_core` 用法 **100.0%** / 义项 39.78% / 短语 42.61% / 话题 54.56%；缺口队列 1,354/1,800 词至少缺一层（三层完整 446 词 / 24.78%；缺用法 0 / 缺义项 1,084 / 缺短语 1,033），只用预设成员+词频排序，**不使用 holdout 选词**；学段学习包短语挂载与 SDK 统一（`with_usage=22,973`、`with_phrase=8,901`）。⑤ **话题与短文**：话题索引 9,314 行 / 8,848 词（56.17%）；91 篇原创短文与 263 行预教清单保持。⑥ **全层来源台账**：`full_content_provenance_v171.tsv` **22,427 行** = 核心 15,753 + 用法 3,085 + 义项短语 3,498 + 短文 91，未归因 0。⑦ **审计与模拟审校**：`quality_audit_v171.json` 通过（缺译文 0、重复例句 0、重复译文 0）；逐条 AI 模拟台账 **22,427 条**全部 `pass_rubric`；500 条分层模拟双评均分 **4.9855**、below4=0、精确一致率 0.99（**不是真人**）；复核队列 high 0 / medium 403 / low 733。⑧ **效度边界**：独立留出 `junior_core` **65.0%（52/80）** 短板未变；CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）沿用并保持 `calibration_gate.eligible=false`。⑨ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/专家意见不冒充真人；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 未办理，不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.71.md` 与 `tests/test_v71.py`。

> **v1.70 历史（教师产品包 + G4/G5 用法扩容至 2,805 条 + 11 档学段深度画像 + junior_core 缺口队列 + 21,944 条全层来源台账）**：⓪ **主词库 15,753 词与算法冻结不变**；① **G4/G5 用法扩容**：`sources/v1.70/usage_new_01..02.txt` 新增 160 条原创用法（G4/G5 词头各 80），合并后 **2,805 条 / 2,561 词**（G1 215 / G2 289 / G3 1,033 / G4 393 / G5 447 / G6 321 / G7 107）；top2000/top3000/top5000 覆盖 **95.00% / 80.50% / 50.76%**（内容词 95.16% / 79.77% / 49.08%）。② **教师产品包**：新增 `teacher-pack` CLI/SDK，一键输出 `teacher_guide.md`、`preteach_list.tsv`、`usage_focus.md`、`review_checklist.md`、`passage_lesson.md`（含原创短文、译文、理解题与 3 篇自动匹配）、`parent_report_template.md`、manifest 与确定性 ZIP；默认按键位均匀抽取 40 词，最多 200 词，教学建议均为 AI 模拟教研建议（`synthetic=true / human_review=false`），不是真人课堂实践。③ **学段深度画像**：`grade_depth_profile_v170.json` 覆盖 11 档预设；`junior_core` 用法/义项/短语/话题覆盖 87.56%/38.11%/34.94%/54.56%，并输出 `junior_gap_queue_v170.tsv`：1,800 词中 1,411 词仍有缺口（三层全有 389 词，21.61%；缺用法 224、缺义项 1,114、缺短语 1,171），只用预设成员+词频排序，**不使用 holdout 选词**。③bis **话题与短文**：话题索引 9,314 行 / 8,848 词（56.17%）；91 篇原创短文，预教清单 263 行。 ④ **全层来源台账**：`full_content_provenance_v170.tsv` **21,944 行** = 核心 15,753 + 用法 2,805 + 义项短语 3,295 + 短文 91，全部 `origin=cijie_original_authorship`、`license=CiJie-Original-Content-1.0`、`synthetic=true / human_review=false`，未归因 0。⑤ **复核队列降噪**：把译文长度比阈值由 0.85–3.2 调整为 0.60–3.8，5 条简洁自然译文（limit/very/edge/focus/salty）不再被误报为 high；队列标记 1,136、导出 300（high 0 / medium 403 / low 733）。⑥ **审计与留痕**：`quality_audit_v170.json` 通过（核心 15,753 + 用法 2,805 + 义项短语 3,295 译文全覆盖、0 重复例句）；逐条 AI 模拟审校台账 **21,944 条**全部 `pass_rubric`；500 条分层 AI 模拟审校均分 **4.9865**、below4=0、精确一致率 0.991（**不是真人**）。⑦ **独立留出未变**：`junior_core` **65.0%（52/80）**、`senior_core` 98.06%（101/103）、`primary_core`/`cet4_core`/`cet6_core` 100%；CAT（600×120 模拟，平均 18.185 题，RMSE 0.3457）与学习增益模拟（240 人，增益差 4.2978、d=0.8104）沿用并保持 `calibration_gate.eligible=false` / `synthetic=true`。⑧ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；AI 模拟审校/教研/专家意见不冒充真人；11 档预设与本画像不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 均未办理，不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.70.md` 与 `tests/test_v70.py`。

> **v1.69 历史（用法 2,645 条 + 义项/短语 3,295 条 + 话题 9,314 行 + CAT 自适应原型 + 学习增益模拟 + 预教清单/复核队列 + AI 模拟专家评审 + v1.69 法律治理材料）**：⓪ **主词库 15,753 词与算法冻结不变**；① **用法层扩容**：`sources/v1.69/usage_new_01.txt` 新增 64 条原创用法，合并后 **2,645 条 / 2,401 词**（G1 215 / G2 289 / G3 1,033 / G4 322 / G5 362 / G6 318 / G7 106）；top2000/top3000/top5000 覆盖 **94.20% / 75.43% / 47.56%**。② **核心定点修复 11 条**：`src/cijie/content_overrides_v169.py` 修复 `batik` 人称错误并改写 10 条模板化开头（模板占比 6.10%→6.04%）；核心仍 15,753 条、中文译文 100%。③ **话题索引扩容**：`curriculum_topics_v169.py` 新增 104 个精选词标签，**9,314 行 / 8,848 词（56.17%）**（v1.68 为 9,166 / 8,744 / 55.51%）。④ **短文预教清单 263 行**：对 91 篇短文导出超学段词，G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0；只作教师课前参考，不是官方分级。⑤ **复核优先队列**：标记 1,181 行、导出 300 条（high 5 / medium 447 / low 729），见 `content_remediation_queue_v169.tsv`。⑥ **CAT 原型（模拟自检）**：600 名模拟受测者 × 120 道模拟题；平均 **18.185 题**、RMSE **0.3457**（固定 20 题 0.4067）、平均 SE 0.3392、经验信度 0.8789、95% CI 覆盖 0.9467；单题曝光上限 25%，使用 103 题；`calibration_gate.eligible=false`。⑦ **学习增益模拟与真实分析接口**：240 名模拟学生（120/120）；增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104），延时保持差 2.7716（d=0.5219）；真实数据未 attest 时被拒绝（`ok=false`）；`synthetic=true / human_data=false / real_evidence=false`。⑧ **审计与留痕**：`quality_audit_v169.json` 通过；规则台账 **21,784 条**全部 `pass_rubric`；500 条扩展 AI 模拟审校均分 **4.9835**、below4=0、精确一致率 0.9885；**不是真人**。⑨ **独立留出**：junior_core **65.0%（52/80）** 短板未变；senior_core 98.06%；primary_core/cet4/cet6 100%。⑩ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；CAT/增益/审校/专家评审均为模拟（`synthetic=true / human_review=false`）；11 档预设不是官方课标；IPA 按用户决定暂不作完全自有版权阻塞项；软著/商标/律师意见/DOI 均未办理，不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.69.md` 与 `tests/test_v69.py`。
> **v1.67 历史（高频用法 92% + 义项短语 3,295 + 短文 77 篇 + 话题精度补标 + 2PL/信度/DIF 效度管线 + 登记材料准备包）**：① **高频用法层 +200 条**：`sources/v1.67/usage_new_01..04.txt` 补齐 top2000 缺口词，`scripts/export_usage_v167.py` 合并后 **2,535 条 / 2,303 词**（G1 215 / G2 288 / G3 1,001 / G4 302 / G5 338 / G6 301 / G7 90），词频前 2,000 / 3,000 / 5,000 词覆盖 **92.00% / 72.77% / 45.62%**；修正 `pen` 1 条与既有例句重复。② **义项/短语扩容**：`src/cijie/senses_phrases_v167.py` 新增 40 条义项 + 40 条短语源条目，去重后合计 **3,295 条（1,452 义项 + 1,843 短语）**，全部含唯一中文译文。③ **分级短文扩至 77 篇**：`passages_v167.py` 新增 14 篇，**G1–G7 每学段 11 篇**；`passage_quality_v167.json` 通过，77 篇共 6,696 词，专名单列后词表可识别率 **99.59%**，无 warning/problem，每篇附超学段词预教清单。④ **话题索引第三轮高精度补标**：`curriculum_topics_v167.py` 用人工整理多字专业线索补标 331 词，索引 **9,166 行 / 8,744 词（55.51%）**，内容词覆盖 56.22%；`topic_precision_v167.json` 119 条 AI 模拟回归样本三项 100%。⑤ **语义双评增量样本 80 条**：usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6，两位 AI 模拟评分员独立评分后取保守共识，均分 **4.994**，2 条 G7 篇幅适龄性 4 分如实保留；320 个评分单元精确一致率 **99.38%**、PABAK **0.9875**。⑥ **效度管线补齐（模拟自检，非真人）**：`psychometrics_v167.py` 实现 2PL MML-EM、Cronbach α、分半信度、MH-DIF；`validity_sim_v167.py` 用 300 名 AI 模拟学生 × 100 词 = 30,000 条作答跑通，`data_origin=synthetic_demo / human_data=false / real_evidence=false`；2PL 收敛（23 次迭代），α=0.9384，奇偶分半 Spearman-Brown 0.9412，模拟真值难度恢复 ρ=0.9771，DIF 注入 3 题检出 3/3、非注入误报 1 个（`marriage`），不能冒充真实学生证据。⑦ **审计与留痕**：`quality_audit_v167.json` 通过（核心 15,753 + 用法 2,535 + 义项短语 3,295 译文全覆盖、0 重复例句）；`content_review_ledger_v167.tsv` 逐条 AI 模拟审校 **21,660 条**全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。⑧ **登记材料准备包**：`docs/legal/REGISTRATION_MATERIALS_v1.67.md`、`AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md`、`IP_COMPLIANCE_PACK_v1.67.md`、`LAWYER_REVIEW_BRIEF_v1.67.md`、`registration_stats_v167.json`、`ip_asset_manifest_v167`（最终文件数与摘要以 JSON 为准）；软著、作品登记、商标、时间戳/公证、律师意见均**未提交/未生效**。⑨ **诚实边界**：仍**没有真实学生数据、没有真人教师双评**；`junior_core` 留出覆盖 65.0%（52/80）短板未粉饰；11 档预设与探针**不是官方课标**；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.67.md`、`reports/v1.18/RELEASE_REPORT_v1.67.0.md` 与 `tests/test_v67.py`。
> **v1.66 历史（中高频用法与高学段深度再扩容 + AI 模拟双评与真人审校工具包）**：① **用法层再扩容**：`sources/v1.66/usage_new_01..04.txt` 新增 200 条 top3000–5000 中高频用法，`scripts/export_usage_v166.py` 合并后 **2,335 条 / 2,103 词**（G1 211 / G2 273 / G3 898 / G4 263 / G5 306 / G6 295 / G7 89），词频前 2,000 / 3,000 / 5,000 词覆盖 **82.0% / 66.1% / 41.62%**；同时定点修复 `sharp` 1 条搭配标签。② **义项/短语扩容**：`src/cijie/senses_phrases_v166.py` 新增 41 条义项 + 40 条短语源条目，去重后净增 41 义项 + 29 短语，合计 **3,216 条（1,412 义项 + 1,804 短语）**，全部含唯一中文译文。③ **语义/适龄性定点修复 8 条**：`content_overrides_v166.py` 修复 `ostler/cistern/excellently/lapidary/cobble/federally/mocha/pueblo`，并重导出核心 15,753 条。④ **分级短文扩至 63 篇**：`passages_v166.py` 新增 14 篇，**G1–G7 每学段 9 篇**；`passage_quality_v166.json` 通过，专名单列后可识别率 **99.57%**，每篇输出超学段词中文预教清单，无 warning/problem。⑤ **AI 模拟双评与真人工具包**：`data/cijie_semantic_gold_v166.tsv` **120 条**（core 38 / usage 38 / sense 16 / phrase 16 / passage 12），两位 AI 模拟评分员独立评分后取保守共识，均分 **4.992**，4 条适龄性 4 分如实保留；480 个评分单元精确一致率 **99.17%**、PABAK **0.9833**（普通 kappa 因高分偏斜出现病程率悖论，报告同时给出 PABAK）；新增空白真人审校工作表与汇总脚本，**尚未采集真人数据**。⑥ **审计与留痕**：`quality_audit_v166.json` 通过（核心 15,753 + 用法 2,335 + 义项短语 3,216 译文全覆盖、0 重复例句）；`content_review_ledger_v166.tsv` 逐条 AI 模拟审校 **21,367 条**全部 `pass_rubric`，`synthetic=true / human_review=false`（**不是真人审校**）。⑦ **独立留出与话题**：沿用未参与选词的独立探针，`junior_core` 仍为 **65.0%**（52/80）、`senior_core` 98.06%（101/103），不粉饰短板；话题索引 8,830 行 / 8,413 词（53.41%）与 98 条 AI 模拟话题金标准不变。⑧ **法律与诚实边界**：更新 `docs/legal/` AI 辅助创作记录、律师尽调简报与 IP 合规包，`ip_asset_manifest_v166` 哈希清单与 evidence pack 可核验；软著、商标、时间戳/公证、律师意见均未提交或生效；**没有真实学生数据**；AI 模拟金标准不是真人双标；11 档预设与探针**不是官方课标**；IPA 按用户决定暂不作完全自有版权阻塞项；不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.66.md`、`reports/v1.18/RELEASE_REPORT_v1.66.0.md` 与 `tests/test_v66.py`。
> **v1.65 历史（可复现性、高学段深度与独立验证：用法 2,135 条 + 义项短语 3,146 条 + 短文 49 篇 + 话题精度 + 法律权属材料包）**：① **可复现性修复**：把 v1.64 的用法/义项源批次复制进版本控制 `sources/v1.64/`，新增 `sources/v1.65/` 四批 260 条学术与高阶用法源文件，`scripts/export_usage_v165.py` 从基线 1,311 条 + v1.64 批次 + v1.65 批次合并并校验，`scripts/export_senses_phrases_v165.py` 与 `scripts/rebuild_v165.py` 支持干净克隆一键重建。② **高学段学习深度扩容**：用法层由 1,875 条 / 1,643 词扩至 **2,135 条 / 1,903 词**（G6 283 / G7 86），词频前 2,000 词覆盖率 80.0% → **82.0%**；新增 `src/cijie/senses_phrases_v165.py`，义项/短语由 3,046 条扩至 **3,146 条（1,371 义项 + 1,775 短语）**，**3,146 条全部含原创中文译文且译文唯一**，G6 573 / G7 100 条。③ **话题索引精度**：新增 `src/cijie/curriculum_topics_v165.py`，修复 `badminton/cellist/costal/bonnet` 等明确误标，补充高学段学术词 `academic_inquiry` 与 nature 复合标签；索引 **8,829 行 / 8,412 词（53.40%）**；新增 `data/cijie_topic_gold_v165.tsv`（98 条 AI 模拟教师金标准：72 主话题 / 12 负例 / 14 纠错）与 `topic_precision_v165.json`，样本内三项 100%（不是全库精确率估计）。④ **分级短文与语义审计**：`src/cijie/passages_v165.py` 新增 14 篇原创短文，**G1–G7 每学段 7 篇、共 49 篇**，全部含原创中文译文与 2 道以上理解题；新增 `data/cijie_semantic_gold_v165.tsv`（42 条 AI 模拟教师分层样本，均分 4.982，3 条非满分已如实记录）与 `passage_quality_v165.json`。⑤ **独立留出探针**：新增 `src/cijie/holdout_probes_v165.py`（primary 60 / junior 80 / academic 103，与原探针 0 重叠、`used_for_selection=false`），`holdout_eval_v165.json` 如实显示 `primary_core` 100%、`junior_core` **65.0%（52/80）**、`senior_core` **98.06%（101/103）**、`cet4_core`/`cet6_core` 100%；不粉饰短板。⑥ **全量审计与留痕**：`quality_audit_v165.json` 通过（核心 15,753 + 用法 2,135 + 义项短语 3,146 译文全覆盖、0 失败）；`content_review_ledger_v165.tsv` 逐条 AI 模拟审校 **21,083 条**全部 `pass_rubric`，标注 `synthetic=true / human_review=false`（**不是真人审校**）。⑦ **法律权属与合规材料包**：`reports/v1.18/ip_asset_manifest_v165.tsv`（283+ 文件 SHA-256 清单）与 `docs/legal/` 下律师尽调清单、软著登记草稿、商标备忘、隐私与未成年人合规模板、家长知情同意书、AI 辅助创作与作者贡献记录；软著/商标/时间戳/律师意见尚未提交或生效。⑧ **诚实边界**：没有真实学生数据；真人教师双评、律师意见、软著、商标与 DOI 尚未完成；AI 模拟金标准不是真人双人标注；11 档预设仍是原创可配置累计档，**不是官方课标词表**；IPA 按用户决定暂不把完全自有版权作为阻塞项；不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.65.md`、`reports/v1.18/RELEASE_REPORT_v1.65.0.md` 与 `tests/test_v65.py`。
> **v1.64 历史（内容深度、全量译文与逐条审校留痕：用法层扩容 + 话题索引扩容 + 分级短文 35 篇）**：① **用法层扩容**：新增 564 条原创用法易错提示，用法层由 1,311 条 / 1,079 词扩至 **1,875 条 / 1,643 词**，词频前 2,000 词覆盖率由 51.8% 提升至 **80.0%**；564 条全部含 `example_zh` 并完成词头强校验、译文去重与不规则形式校验。② **义项/短语译文全覆盖**：`data/cijie_senses_phrases.tsv` 的 **3,046 条（1,331 义项 + 1,715 短语）全部含原创中文译文**，唯一译文 3,046、0 空、0 重复。③ **话题索引扩容**：新增 `src/cijie/curriculum_topics_v164.py`，用自有中文释义高精度线索 + 学术后缀规则补标，话题索引由 6,595 行 / 6,333 词（40.20%）扩至 **8,767 行 / 8,347 词（52.99%）**。④ **分级短文扩充**：`src/cijie/passages_v164.py` 新增 17 篇原创短文，**G1–G7 每学段 5 篇、共 35 篇**，并为原有 18 篇补齐原创中文译文 `zh`；全部 35 篇含理解题。⑤ **全量审计与逐条留痕**：`quality_audit_v164.json` 通过（核心 15,753 + 用法 1,875 + 义项短语 3,046 译文全覆盖、核心英文例句与中文译文重复 0）；新增 `content_review_ledger_v164.tsv` 逐条 AI 模拟教师审校 **20,709 条**，全部 `pass_rubric`，仍如实标注 `synthetic=true / human_review=false`（**不是真人审校**）。⑥ **算法与学段对齐保持不变**：CGF-1.4 / GAI-1.2 与 11 档预设沿用 v1.62；G1–G7 核心内容覆盖 **100%**，四套原创学段探针方向性覆盖 **100% / 99.35% / 100% / 100%**（探针不是官方课标，也不是独立效度金标准）。⑦ **诚实边界**：没有真实学生数据；真人教师双评、律师意见、软著、商标与 DOI 尚未完成；11 档预设是原创可配置累计档，**不是官方课标词表**；IPA 按用户决定暂不把完全自有版权作为阻塞项；不宣称绝对零法律风险。详见 `docs/UPGRADE_NOTES_v1.64.md`、`reports/v1.18/RELEASE_REPORT_v1.64.0.md` 与 `tests/test_v64.py`。
> **v1.63 历史（原创例句中文译文全量补齐 + 例句质量定点优化 + 多端导出同步）**：① **译文全覆盖**：新增 `src/cijie/data/cijie_example_zh.tsv`（15,753 条核心例句中文译文）与用法层第 9 列 `example_zh`（1,311 条），全部为本项目 AI 原创撰写、未接外部机翻接口（`synthetic=true / human_review=false`）；核心例句译文覆盖 **15,753/15,753 = 100%**，用法例句译文覆盖 **1,311/1,311 = 100%**，`quality_audit_v163.json` 全量审计 **0 失败**。② **例句质量定点优化**：新增 `src/cijie/content_overrides_v163.py` 修正 `buff/dislike/maroon/cubit/clatter` 的释义或例句；修正 `hard/mother/serious` 三条历史用法例句及译文；全库英文例句精确重复 **0**，核心译文唯一 **15,720** 条（33 条长句同译均为同义/拼写变体条目共用句意，已披露）。③ **全链路接入**：`core_content.py` 合并 `example_zh`；`usage_notes.py` 列定义与校验同步；SDK `lookup_word` / `batch_grade` 返回 `example_zh`（含用法与缺失内容标记）；`exporters.py` 的 XLSX / Anki / Quizlet / 打印 HTML / 小程序离线包全部带例句译文；数据契约 `lexicon.jsonl` / `core_content.jsonl` / `usage_notes.jsonl` 与 11 档学习包（31,100 行）同步新字段。④ **数据与报告**：刷新 `quality_audit_v163.json`、`ai_simulated_review_v163.json`（全量 17,064 条规则审校 0 失败，AI 模拟非真人）、`content_quality_v163.json`、`project_health_v163.json` 与 `docs/*_v1.63.md`；`CITATION.cff`、`.zenodo.json`、`NOTICE`、README 同步 1.63.0；数据契约与学习包重建至 `dist_data/cijie-1.63.0/`。⑤ **诚实边界**：全部内容 `synthetic=true / human_review=false`；**没有真实学生数据**，真人教师双评、律师复核、软著、商标与 DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权，不宣称绝对零法律风险；11 档是原创可配置预设，不是官方课标词表。主词库保持 15,753 词、核心释义/例句/译文 15,753 条、IPA 100%、用法 1,311 条 / 1,079 词（含译文）；学段预设与探针沿用 v1.62：11 档核心覆盖 100%，四套探针 小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%；新增 `tests/test_v63.py` 与 `scripts/doc_consistency_v163.py`。详见 [`reports/v1.18/RELEASE_REPORT_v1.63.0.md`](reports/v1.18/RELEASE_REPORT_v1.63.0.md) 与 [`docs/UPGRADE_NOTES_v1.63.md`](docs/UPGRADE_NOTES_v1.63.md)。
> **v1.62 历史（学段预设锚点优先 + 用法层全量规范化 + 对外口径收口）**：① **学段预设重构**：新增默认 `policy="v1.62"` 的锚点优先选词——锁定 G1/G2 → 纳入受 CJI 上限约束的学段锚点 → 剩余席位按词频与词类（base/derived 优先，屈折/专名/缩写降权）排序，彻底移除旧版 22 话题统一 +0.65 与种子 +10 偏置；11 档仍全部 `selected == target`、核心覆盖 100%，四套原创探针提升至 **小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%**（初中唯一缺口 `fear` 因 `content_flag=medium` 按设计排除）。② **用法层修复与规范化**：修正 `hard/hardly ever`、`spend time doing`、`Mother's Day`、`serious + noun` 源头错误；1,311 条用法全量统一受控词性、严格词头校验（非子串）、学段带重算为 ≥ 词头学段；`quality_audit_v162.json` **0 问题**。③ **证据与文档**：刷新内容质量、学段对齐、效度证据、外部方向性、课程矩阵与项目健康报告至 `*_v162.json` / `docs/*_v1.62.md`；`CITATION.cff`、`.zenodo.json`、`NOTICE`、Data Card、Model Card、SDK 与 README 同步到 1.62.0；数据契约与 11 档学习包重建至 `dist_data/cijie-1.62.0/`（31,100 行，含用法 **10,123** 行）。④ **诚实边界**：全部内容 `synthetic=true / human_review=false`；例句中文译文仍为 0 条；**没有真实学生数据**，真人教师双评、律师复核、软著、商标与 DOI 尚未完成；IPA 按用户要求暂不追求完全自有版权，不宣称绝对零法律风险；11 档是原创可配置预设，不是官方课标词表。主词库保持 15,753 词、核心释义/例句 15,753 条、IPA 100%、用法 1,311 条 / 1,079 词；新增 `tests/test_v62.py`（8 项）与 `scripts/doc_consistency_v162.py`。详见 [`reports/v1.18/RELEASE_REPORT_v1.62.0.md`](reports/v1.18/RELEASE_REPORT_v1.62.0.md) 与 [`docs/UPGRADE_NOTES_v1.62.md`](docs/UPGRADE_NOTES_v1.62.md)。
> **v1.61 历史（用法易错层深度补齐：1,311 条 / 1,079 词，高频 SLA 全部达标）**：面向词频前 1,000 名中全部 **553 个**尚无用法提示的高频缺口词（词频 rank 3–998），新增 553 条原创用法易错提示（`usage_notes_v161_a…e.py` 五批 112/110/110/110/111 条 + 聚合 `usage_notes_v161.py`），用法层由 758 条 / 526 词扩至 **1,311 条 / 1,079 词**；每条含词性、搭配、中文搭配释义、中文 L1 负迁移提示、语域与独立原创英文例句。① **高频覆盖 SLA**：top500 **500/500 = 100%**、top1000 **998/1000 = 99.8%**、top2000 **1,036/2000 = 51.8%**、top3000 **1,050/3000 = 35.0%**（v1.70 路线图目标 90%/70%/50%/35%，全部达到或超过）；学段分布 G1 201 / G2 212 / G3 503 / G4 129 / G5 178 / G6 57 / G7 31，语域 academic 93 / formal 183 / informal 17 / neutral 1,018。② **质量与台账**：`validate_usage_notes` 0 问题；全部 1,311 条例句精确重复 0、最长 13 词；来源 `origin=cijie_original_synthetic_v1.52-v1.61`、`synthetic=true / human_review=false`。③ **AI 模拟审校**：确定性 SHA-256 抽样 240/553 条做规则审校，0 条失败；这是 AI 模拟审校，不是真人审校。④ **审计与数据**：`scripts/export_usage_v161.py` 幂等同步 `data/cijie_usage_notes.tsv` 与包内副本；新增 `scripts/quality_audit_v161.py` → `reports/v1.18/quality_audit_v161.json`（`passed=true`）与 `reports/v1.18/ai_simulated_review_v161.json`；数据契约与 11 档学习包重建至 `dist_data/cijie-1.61.0/`（31,100 行，含用法行由 4,935 增至 **10,172**）。⑤ **测试**：新增 `tests/test_v61.py`（7 项），全量 **446 项测试通过（skipped=2）**。⑥ **诚实边界**：例句中文译文仍为 0 条；全部内容 `synthetic=true / human_review=false`；**没有真实学生数据**，真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权，不宣称绝对零法律风险；11 档是原创可配置预设，不是官方课标词表。详见 [`reports/v1.18/RELEASE_REPORT_v1.61.0.md`](reports/v1.18/RELEASE_REPORT_v1.61.0.md)、[`docs/UPGRADE_NOTES_v1.61.md`](docs/UPGRADE_NOTES_v1.61.md) 与 `tests/test_v61.py`。
> **v1.60 历史（G7 全量补齐：核心释义/原创英文例句 15,753 条，G1–G7 全部 100%）**：v1.59 遗留的最后 **1,846 个 G7 缺内容词**已全部补齐，新增 `core_content_v160_g7a…g7j.py` 十个原创内容模块与聚合模块 `core_content_v160.py`；全部释义与英文例句为独立原创撰写，未接任何外部词典、机器翻译或版权词表。① **内容覆盖**：核心内容由 13,907 增至 **15,753/15,753**，G1–G7 每个学段覆盖率 **100%**（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487）；新条目 1,846 条，每条中文释义纯中文、例句包含词头且 5–12 词。② **质量与台账**：全库 **15,753 条例句精确重复 0**、每条均含词头、长度 4–15 词；逐条来源台账 `data/cijie_core_provenance.tsv` 覆盖 **15,753/15,753**，其中新 1,846 条为 `batch_version=1.60`、`origin=cijie_original_authorship`、`ai_assisted=true`、`human_review=false`、`license=CiJie-Original-Content-1.0`。③ **AI 模拟审校**：按确定性抽样 384 条新条目（约 95% 置信度、±5% 边际误差）做规则审校，**0 条失败**；这是 AI 模拟教师审校，**不是真人审校**。④ **审计**：新增 `scripts/quality_audit_v160.py` → `reports/v1.18/quality_audit_v160.json`（`passed=true`）与 `reports/v1.18/ai_simulated_review_v160.json`；刷新内容质量、学段对齐、效度与项目健康报告（`content_quality_v154.json` 核心覆盖 G1–G7 100%；学段对齐报告明确 `content_flag` 只在配置排除的 4 个小学/初中预设中强制排除，高中/CET 7 档按 v1.59 设计保留敏感词并逐档披露数量）。⑤ **数据契约与测试**：`dist_data/cijie-1.60.0/` 数据契约与 11 档学习包重建（31,100 行、核心覆盖 100%；11 档仍是原创可配置预设，不是官方课标词表）；新增 `tests/test_v60.py`（7 项），全量 **439 项测试通过（skipped=2）**。⑥ **诚实边界**：例句中文译文仍为 0 条；全部内容 `synthetic=true / human_review=false`；**没有真实学生数据**，真人教师双评、律师复核、软著、商标与 DOI 未完成；IPA 按用户要求暂不追求完全自有版权；不宣称绝对零法律风险。详见 [`reports/v1.18/RELEASE_REPORT_v1.60.0.md`](reports/v1.18/RELEASE_REPORT_v1.60.0.md)、[`docs/UPGRADE_NOTES_v1.60.md`](docs/UPGRADE_NOTES_v1.60.md) 与 `tests/test_v60.py`。

**CiJie Grading Framework（CGF-1.4）** 是一套独立原创的英文词汇难度分级算法：输入单词（可选附带音标、词频、词性、语域、具象度），输出 0–100 的**词阶指数 CJI**、六阶认知阶段（S1–S6）、可逐项审计的六维分解，以及可选的每词不确定性区间、校准后阶别概率与双轴画像。

它的目标很明确：**让词库/单词表分级不再依赖任何教材目录、词典释义或商业词表**——算法、规范、锚点词表与示例文本全部原创，版权清晰；处理你自己的合法词表时，只做数学计算，不复制不分发输入数据。

> **v1.59 历史（正确性总收口：标准 IPA 重建 + 复习闭环 + 学段梯度 + 词元/短语 SDK + 原子导出）**：① **标准 IPA**：新增 `src/cijie/ipa.py`，以 CMUdict 首读音批量生成标准美式 IPA（重读 `ʌ`、`ɜr/ər`、唯一主重音），全库 **15,753 词、IPA 100%**，缺失/坏字符/多主重音/多音节无主重音/重读开头 `ə` 全部为 0；来源 `cmudict_ipa` 14,609 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 52 / `cmudict_spelling_variant` 37。音标按用户要求暂不追求完全自有版权，如实披露。② **复习闭环**：任一阶段答错统一次日复习；状态日期顺序校验；可选 `attempt_id` 使同日多次作答可顺序导入且重复导入幂等。③ **学段预设**：小学/初中继续排除 `medium/high`，高中与 CET 7 档不再整类排除（`death/fight/fear/crime` 可按学段进入）；新增种子 CJI 上限、学段配额与 `0.60` 种子占比上限；`junior_core` 现代关键词 11/13，高中/CET 13/13；11 档数量 100% 达标、平均 CJI 严格递增。**11 档是原创可配置预设，不是官方课标词表**。④ **词元与 SDK**：13 个屈折形（`is/am/are/were/been/being/does/did/has/broken/hidden/driven/lost`）归并到基础词元；`pos_secondary` 回落填充 307 词；SDK 返回 `lemma/entry_type/word_family_id/family_method/pos_secondary`，`lookup_word("was")→be`、`"does"→do`、`"broken"→break`；短语挂到全部实词中心词（`care` 可见 `take care of/care about/care for`，`decision` 可见 `make a decision`）；缺失核心内容显式 `content_status=missing`（1,846 个 G7 词，未编造释义）。⑤ **导出可靠性**：小程序 7 天计划每日新词上限 20，只安排 140 词并给出 `remaining_count/truncated/next_plan_day`（schema 1.1）；CSV 为 UTF-8 BOM + LF；Anki/Quizlet/小程序/XLSX 原子写出；学习包 staging + 备份整体替换、失败回滚保留旧包；XLSX 增 `content_status` 列。⑥ **数据与验证**：核心 13,907 条、义项 1,331 / 短语 1,715（合计 3,046）、用法 758；数据契约与 11 档学习包重建至 `dist_data/cijie-1.59.0/`（31,100 行）；新增 `tests/test_v59.py`（12 项），全量 **432 项测试通过（skipped=2）**；`reports/v1.18/quality_audit_v159.json` `passed=true`。**诚实边界**：例句中文译文仍为 0 条（`pending_original_translation_no_external_mt`，未接外部机翻）；所有内容 `synthetic=true / human_review=false`；**没有真实学生数据**，真人教师双评、律师复核、软著、商标与 DOI 未完成，不宣称绝对零法律风险。详见 [`reports/v1.18/RELEASE_REPORT_v1.59.0.md`](reports/v1.18/RELEASE_REPORT_v1.59.0.md)、[`docs/UPGRADE_NOTES_v1.59.md`](docs/UPGRADE_NOTES_v1.59.md) 与 `tests/test_v59.py`。

> **v1.58 历史（正确性修复 + 现代主题学段覆盖 + 同形词原创内容）**：① **复习闭环修复**：作答记录先按日期稳定排序，乱序 CSV 不再把新阶段回滚；同一 `(日期, 单词)` 重复导入幂等、内容冲突报错；拒绝早于创建日期或早于该词上次复习日期的记录；`attempts` 封顶时 `correct` 同步封顶保证 `accuracy` 不越界；状态校验覆盖 cards/history 结构、stage 0–6、计数非负、正确率一致性、严格 `YYYY-MM-DD` 日期；每日计划的薄弱词上限不再因诊断截断而返回 0。② **导出确定性**：JSON/HTML/计划/清单统一 LF 换行与原子写入；XLSX 使用固定时间戳与排序条目，重复导出字节一致；小程序 7 天计划按 `divmod` 均分（15 词为 3/2/2/2/2/2/2）；导出前清理旧生成产物但保留用户自定义文件。③ **学段预设现代主题覆盖**：初高中及以上 9 档预设改为“学段配额 + 原创现代种子/主题优先 + 核心内容覆盖过滤”，`technology / data / software / climate / pollution / volunteer / stress / sustainable / innovation / globalization / assessment / algorithm / digital` 全部进入 `junior_core` 及高中各档、CET4、CET6；旧词频尾部词不再挤占 `senior_core`；总词数与既有学段配额口径保持，11 档仍是**原创可配置预设，不是官方课标词表**。④ **17 个同形词修正**：`found / may / march / august / polish / china / saw / lay / rose / shot / spoke / thought / bit / felt / drunk / had / was` 的 `entry_type / lemma / word_family_id / pos` 与原创核心释义/例句同步修正（如 found 增“建立；创办”，may 增“五月”，march 增“三月”，china 增“瓷器”，lay 修“放置；下蛋”，had/was 归入 have/be 屈折），来源台账标记 `content_overrides_v158`。⑤ **数据与验证**：主词库保持 **15,753 词**、IPA **100%**、原创核心释义/例句 **13,907 条**（例句全库精确重复 0）、义项 **1,331 条** / 短语 **1,715 条**（合计 **3,046 条**）、用法 **758 条**、11 档学段学习包 **31,100 行**；新增 `tests/test_v58.py` 回归测试，覆盖乱序/幂等/冲突/日期校验、状态校验与计数封顶、薄弱词上限、导出 LF/清理/7 天均分/XLSX 字节确定性、同形词与现代词预设覆盖；`synthetic=true / human_review=false`，当前仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 仍未完成，不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。详见 [`reports/v1.18/RELEASE_REPORT_v1.58.0.md`](reports/v1.18/RELEASE_REPORT_v1.58.0.md)、[`docs/UPGRADE_NOTES_v1.58.md`](docs/UPGRADE_NOTES_v1.58.md) 与 `tests/test_v58.py`。

> **v1.57 历史（多端学习导出与复习闭环：Anki / Quizlet / XLSX / 打印 HTML / 小程序离线包 / 间隔复习 / 错词诊断）**：① **多端导出层**：新增 `src/cijie/exporters.py` 与 CLI `cijie export`，把 11 档原创学段预设或自定义词表导出为 `words.json`、`words.csv`、`anki_import.tsv`（正面=单词+音标，背面=词性+释义+原创例句+易错提示，标签 `CiJie::G3` 等）、`quizlet_import.tsv`、`cijie_words.xlsx`（最小 OOXML，词表+说明两页，冻结首行/筛选/表头样式/自动换行）、`printable.html`（自包含 A4 打印页，可浏览器另存 PDF）、`miniprogram/` 离线包（`manifest.json` + `words.jsonl` + 7 天 `plan.json`），并生成确定性 ZIP 与 SHA-256 清单；全部由标准库生成，不新增依赖、不复制外部模板。② **复习闭环层**：新增 `src/cijie/review.py` 与 CLI `cijie review init/update/plan/diagnose`；本地匿名 JSON 状态记录作答，按项目原创透明阶段表 **1/3/7/14/30/60 天**排程（答对升一级，答错降两级并次日重来），输出到期复习、薄弱词诊断（正确率/遗忘次数/阶段风险分）与每日新词计划，支持 Markdown 与 JSON 导出；`learner_id` 只允许匿名编号，拒绝邮箱/手机号。③ **验证与边界**：新增 `tests/test_v58.py`，测试覆盖全部导出格式、XLSX/XML 合法性、确定性 ZIP、复习阶段转换、错因诊断、每日计划与 CLI 全流程；主词库仍为 **15,753 词**、IPA **100%**、原创核心释义/例句 **13,907 条**、义项 **1,331 条** / 短语 **1,715 条**（义项/短语合计 **3,046 条**）、用法易错提示 **758 条**、11 档学段学习包 **31,100 行**；11 档预设仍是原创可配置预设，**不是官方课标词表**；释义/例句/用法与导出内容标注 `synthetic=true / human_review=false`；当前仍**没有真实学生数据**，真人教师双评、律师意见、软著、商标与 Zenodo DOI 仍未完成，不宣称绝对零法律风险；IPA 按用户要求暂不追求完全自有版权。详见 [`docs/EXPORTERS_AND_REVIEW_v1.57.md`](docs/EXPORTERS_AND_REVIEW_v1.57.md)、[`docs/DEMO_EXPORT_REVIEW_v1.57.md`](docs/DEMO_EXPORT_REVIEW_v1.57.md)、[`reports/v1.18/RELEASE_REPORT_v1.57.0.md`](reports/v1.18/RELEASE_REPORT_v1.57.0.md) 与 `tests/test_v58.py`。

> **v1.56 历史（产品化接口与真实数据采集启动：Python SDK / 本地 API / Pilot Kit / 规则预检审校队列）**：① **高层 SDK**：新增 `src/cijie/sdk.py`，提供 `lookup_word`（含常见屈折还原，返回标准 IPA、CJI 与 95% 区间、GAI、学段、释义/例句/义项/短语/易错提示）、`batch_grade`、`list_presets`（11 档原创学段预设）、`analyze_wordlist`（词表画像、11 档覆盖、目标预设外需补学词与 7 天学习路径）、`analyze_text`（文本画像）与 Markdown 报告；新增 CLI 子命令 `cijie lookup`、`cijie analyze`。30 词演示样例 `docs/DEMO_WORDLIST_REPORT_v1.56.md` 显示推荐 `senior_basic`，目标 `junior_core` 覆盖 **23/30（76.7%）**、需补学 7 词（`culture / healthy / decide / protect / improve / environment / tradition`）；11 档预设是原创可配置累计预设，**不是官方课标词表**。② **本地 HTTP API**：新增 `src/cijie/api_server.py`，`cijie serve` 默认只监听 `127.0.0.1:8787`，提供 `GET /health`、`GET /v1/presets`、`GET /v1/word/<word>`、`POST /v1/grade`、`POST /v1/analyze`、`POST /v1/profile-text`、`POST /v1/responses`、`GET /v1/responses/summary`；仅标准库，无新增依赖；默认不记录访问日志，CORS 需显式开启，请求体上限 2 MB、单词上限 2,000、记录上限 2,000。③ **匿名作答采集与隐私**：`ResponseStore` 只接受 `participant_id,item_id,correct,group,grade` 五个字段；拒绝邮箱/手机号等疑似 PII 的 `participant_id`、拒绝额外字段（如 `name`）、拒绝非词库题项与非法 `correct`、按 `(participant_id,item_id)` 去重；摘要端点只返回聚合计数，不返回任何个体记录；原始 CSV 仅保存在本地 `data_dir`。④ **Pilot Kit 与真实效度分析**：新增 `src/cijie/pilot.py`、`src/cijie/efficacy.py` 与 CLI `cijie pilot init` / `cijie pilot analyze`；`pilot init` 默认生成 50 人 × 100 词 = 5,000 行**空白**采集模板（按 CJI 四分位分层抽样）、协议与预注册模板，`contains_real_data=false`；`pilot analyze --cohort real` 必须带 `--attest-real`，未达 pilot ≥50 人 / ≥100 词 / ≥1,000 作答或 formal ≥100 人 / ≥300 词 / ≥10,000 作答门槛时 `sample_adequacy=insufficient`、`real_evidence=false`；`--cohort synthetic_demo` 仅用于工具自检，强制 `synthetic=true / real_evidence=false`。⑤ **规则预检审校队列**：新增 `scripts/content_review_queue_v156.py`，对词频前 3,000 词生成 `reports/v1.18/content_review_queue_v156.tsv`、`reports/v1.18/content_review_summary_v156.json` 与 `docs/CONTENT_REVIEW_QUEUE_v1.56.md`；风险分排序为**高优先 33 / 中优先 371 / 低优先 2,596**；24 条 `content_flag_high` 与 20 条 `content_flag_medium` 全部进入前部复核；G1/G2 例句敏感词规则在剔除 `love` 误报后命中 0 例（规则仍会持续校准）；`human_review=false`、`reviewed_count=0`，真人复核列留空；**不修改词库、核心内容或 `review_status`**，只是合成规则预检，不是真人审校。⑥ **版本与文档**：包版本、`CITATION.cff`、`.zenodo.json` 统一为 `1.56.0`；新增 [`docs/SDK_AND_API.md`](docs/SDK_AND_API.md)、[`docs/PILOT_KIT_v1.56.md`](docs/PILOT_KIT_v1.56.md)、[`docs/COMPLIANCE_AND_CONTENT_v1.56.md`](docs/COMPLIANCE_AND_CONTENT_v1.56.md)、[`reports/v1.18/RELEASE_REPORT_v1.56.0.md`](reports/v1.18/RELEASE_REPORT_v1.56.0.md) 与 `tests/test_v57.py`；数据契约重建为 `dist_data/cijie-1.56.0/`（7 个 JSONL + schema + manifest + 11 档学习包 31,100 行）。⑦ **诚实边界**：项目仍**没有真实学生数据**，真实效度、真人教师双评、律师复核、软著、商标与 Zenodo DOI 仍未完成；新增代码为 MIT，文档不引入任何新的第三方词频、语料或词典；AI 辅助内容与规则预检一律标注 `synthetic=true / human_review=false`；IPA 仍为 CMUdict / Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险。详见 `docs/SDK_AND_API.md`、`docs/PILOT_KIT_v1.56.md`、`docs/COMPLIANCE_AND_CONTENT_v1.56.md` 与 `reports/v1.18/RELEASE_REPORT_v1.56.0.md`。

> **v1.55 历史（可信度收口：文档真实性清洗、Model Card / Data Card、真实效度分析工具与路线图）**：① **文档与来源清洗**：重写 README 当前状态章节，修正 `LICENSE-DOCS.md` 与 `docs/PROVENANCE.md` 中已废弃的 `wordfreq` / `eSpeak` 表述，保留历史声明存档；新增 `scripts/doc_consistency_v155.py` 自动校验计数、版本、链接、第三方声明与诚实边界，并接入 CI。② **可信度资产**：新增 `docs/MODEL_CARD.md`（用途/不适用、因素与公平性、35.8% 低置信、高利害边界）、`docs/DATA_CARD.md`（规模、来源、标注、隐私、许可）、`docs/REAL_VALIDATION_PLAYBOOK.md`（真实作答采集协议、隐私要求、指标解读与结论写法）、`docs/ROADMAP.md`（v1.55 → v2.0，列明当前未完成事项）与 `.zenodo.json`（1.55.0 归档元数据，DOI 尚未生成）。③ **真实效度工具**：新增 `scripts/real_efficacy_v155.py`，将匿名作答日志（`participant_id,item_id,correct`）转为 Rasch 词项难度、CJI/GAI/zipf 相关、2,000 次 bootstrap 95% CI、题项拟合与样本充分性报告；`--cohort real` 必须带 `--attest-real`，否则拒绝运行；`--cohort synthetic_demo` 强制标记 `synthetic=true / real_evidence=false`，合成演示（60 人×30 词）仅用于工具自检，不构成真实验证。④ **版本与数据契约**：包版本、`CITATION.cff`、`.zenodo.json` 统一为 `1.55.0`；数据契约 `dist_data/cijie-1.55.0/`（7 个 JSONL + schema + manifest + 11 档学习包 31,100 行，文献计数与 v1.54 一致）。⑤ **测试与诚实边界**：新增 `tests/test_v56.py`，全量 **379 项测试通过（skipped=2）**；项目当前仍**没有真实学生数据**，AI 辅助内容一律标注 `synthetic=true / human_review=false`；IPA 为 CMUdict / Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险；11 档学习包是原创可配置预设，不是官方课标词表；真实学生试测、真人教师双评、律师复核、软著、商标与 Zenodo DOI 仍未完成。

> **v1.54 历史（学习深度再扩容 + 11 档中国学段学习包落地：义项/短语 3,046 条 / 用法 758 条 / 核心 13,907 条）**：① 用法易错层新增 **240 条**（`usage_notes_v154.py`，`origin=cijie_original_synthetic_v1.54`），累计 **758 条**、覆盖 **526 词**（+240 条 / +186 词）；学段分布 G1 145 / G2 126 / G3 299 / G4 74 / G5 66 / G6 28 / G7 20（G4–G7 合计 **188 条**）；语域 neutral 504 / formal 170 / academic 67 / informal 17；新增内容聚焦高频多义动词、抽象名词与学术搭配。② 义项新增 **80 条**（`senses_v154.py`，know / think / find / want / use / miss / story / air / nature / business / reason / chance / power / trouble / interest / company / doubt / sense / law / spirit / truth / human / sort / try / learn / carry / course / moment / voice / report / offer / serve / direct / support / value / process / wonder / experience / control / trade 等 40 个高频多义/多词性词各 2 条），义项累计 **1,331 条**。③ 短语新增 **100 条**（`phrases_v154.py`，含 advocate for / attach importance to / have an impact on / be conducive to / be consistent with / be susceptible to / in conjunction with / shed light on / take account of / be aware that / set the pace / make a point of 等学术与固定表达），短语累计 **1,715 条**；义项/短语合计 **3,046 条**（+180），3,046 条英文例句全部唯一。④ 高频分层深度：top500 词有义项 **48.0%** / 多义 **36.2%** / 短语 **56.8%** / 用法 **72.4%**；top1000 为 46.4% / 24.9% / 44.6% / 44.5%；top2000 为 36.25% / 15.4% / 31.95% / 24.15%；top3000 为 27.33% / 10.67% / 24.03% / 16.57%；核心全库摊薄为有义项 914（6.57%）/ 多义 330（2.37%）/ 有短语 910（6.54%）/ 有用法 526（3.78%）/ 三者兼备 219（1.57%）。⑤ **11 档中国学段学习包**：新增 `scripts/export_stage_packs_v154.py`，把 `primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_compulsory` 2,100、`senior_basic` 3,000、`senior_selective` 3,100、`senior_core` 3,500、`senior_elective` 4,200、`cet4_core` 4,500、`cet6_core` 6,000 导出为每档一份完整 `.jsonl` + 一份扁平 `.tsv` + `manifest.json`，共 **31,100 行**，核心释义/例句 100%、IPA 100%，其中含义项 7,550 行、含短语 5,379 行、含用法 4,883 行；随数据契约与独立压缩包发布。⑥ 质量与边界：核心 13,907 条审计 0 问题；义项/短语 3,046 条与用法 758 条规则校验 0 问题，AI 编辑复审 0 问题（synthetic）；全库精确重复例句 **0 条**、内部 8-gram 重复实例占比 **0.17%**；G1–G6 核心覆盖 100%、G7 66.36%，11 档预设全部达标且核心覆盖 100%、难度均值与中位数严格递增，四套原创探针保持 100% / 58.17% / 81.13% / 72.29%；新增 `tests/test_v55.py`，全量 **373 项测试通过（skipped=2）**。⑦ 全部新增内容为原创撰写并经规则校验（`synthetic=true / human_review=false`），**未使用 wordfreq，未引入任何新的第三方词频、词典、词表或语料**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险）。**诚实保留**：G7 仍余 1,846 词未覆盖核心；全库摊薄深度仍低，深度资源优先覆盖高频段；学习包是原创可配置学段预设的导出，不是官方课标词表；真实逐词增量效度仍不可得。

> **v1.53 历史（学习效用深度扩容与学段均衡：用法 518 条 / 义项+短语 2,866 条 / 核心 13,907 条）**：① 用法易错层由 216 条扩至 **518 条**（覆盖 340 个高频词，+302 条 / +243 词），重点补齐冠词、介词、情态动词、代词、连词、限定词等高频功能词与 23 条学术搭配；G4–G7 用法由 52 条增至 **141 条**（G1 122 / G2 83 / G3 172 / G4 47 / G5 51 / G6 23 / G7 20），语域 neutral 338 / formal 135 / academic 32 / informal 13。② 高频义项新增 **80 条**（40 个高频多义词各 2 条，`senses_v153.py`），义项 **1,251 条**；补齐 **106 条**缺失固定表达与学术短语（`phrases_v153.py`，含 a pair of / on the way / be used to / compared with / be committed to / in no way 等），短语 **1,615 条**，义项/短语合计 **2,866 条**（+186）。③ 高频分层深度显著提升：top500 词用法覆盖由 8.20% 升至 **51.20%**、义项覆盖 41.80%→**48.00%**、多义 23.00%→**30.80%**、短语 53.80%→**56.60%**；top1000 用法 6.00%→**27.60%**，top2000 3.95%→**15.15%**，top3000 2.87%→**10.53%**。④ 质量与边界：核心 13,907 条审计 0 问题；义项/短语 2,866 条与用法 518 条规则校验 0 问题；全库精确重复例句 **0 条**、内部 8-gram 重复实例占比 **0.17%**；核心来源台账 13,907/13,907；G1–G6 核心覆盖 100%、G7 66.36%，11 档预设与四套原创探针保持稳定（100% / 58.17% / 81.13% / 72.29%）；新增 `tests/test_v54.py`，全量 **363 项测试通过（skipped=2）**。⑤ 全部新增内容为原创撰写并经规则校验（`synthetic=true / human_review=false`），**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险）。
>
> **v1.52 历史（效度证据、用法易错层与逐条来源台账：义项/短语 2,680 条、用法 216 条、核心 13,907 条）**：① 内容深度从“覆盖率”转向“学习效用”：新增 **100 条**原创多义义项（`senses_v152.py`，覆盖 see/come/go/put/give/take/get/make 等高频多义词）与 **215 条**原创短语/搭配（`phrases_v152.py`，覆盖 G1–G3 日常搭配与 G4–G6 学术搭配），义项 **1,171 条** / 短语 **1,509 条** / 合计 **2,680 条**（v1.51 为 2,365）。② 新增 **216 条用法易错层**（`usage_notes.py`、`data/cijie_usage_notes.tsv`，覆盖 97 个高频词，含搭配、中文 L1 负迁移提示、语域 neutral/formal/informal/academic 与学段标注），并导出到数据契约；全部标注 `synthetic=true / human_review=false`。③ 新增 **13,907 条核心内容逐条来源台账**（`data/cijie_core_provenance.tsv`，13,907/13,907 = 100%，记录来源模块、批次、AI 辅助标记、人工审读状态与许可）；新增 `LICENSE-CONTENT.md` 明确代码 MIT 与原创内容 CiJie Original Content License 1.0 分界。④ 新增 **科学效度证据报告**（`scripts/validity_evidence_v152.py` → `reports/v1.18/validity_evidence_v152.json`、`docs/VALIDITY_EVIDENCE_v1.52.md`）：学段 CJI 均值/中位数、G2−G3 均值差 0.7558（2,000 次 bootstrap 95% CI [-0.1425, 1.7274] 跨 0，中位数 35.3 < 37.4 方向正常）、GAI 后验低置信 35.8%、高频分层深度（top500 义项 41.80% / 多义 23.00% / 短语 53.80% / 用法 8.20%）、低频尾部（核心 zipf<2.5 占 9.22%）、真实外部 AoA ρ=0.469（n=1,740）、AI 模拟教师面板 ΔR²=0.0439（**仅为模拟诊断，存在循环性**）；真实逐词增量效度因缺少外部原始表明确标记不可得，不伪造。⑤ 质量与边界：全库精确重复例句 **0 条**、内部 8-gram 重复实例占比 **0.17%**、义项/短语与新增用法校验 0 问题、核心审计 0 问题、AI 编辑复审 0 问题（synthetic）、来源矩阵 8/8 PASS、11 档预设与四套原创探针维持 v1.51 水平；新增 `tests/test_v53.py`，全量 **354 项测试通过（skipped=2）**。⑥ 全部新增释义、例句、短语与用法提示为 AI 辅助独立撰写并经规则校验，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，按用户要求暂不追求 IPA 完全自有版权，不宣称绝对零法律风险）。
>
> **v1.51 历史（G6 全部补齐、G7 高频缺口再补 112 条、核心 13,907 条、G1–G6 覆盖 100%）**（G6 全部补齐、G7 高频缺口再补 112 条、核心 13,907 条、G1–G6 覆盖 100%）**：① 面向中国学段学生，新增 **500 条** G6/G7 原创中文释义与英文例句（`core_content_v151_g6a/b/c/d.py` 共 388 条 G6 + `core_content_v151_g7a/b.py` 共 112 条 G7），G6 剩余全部缺口一次补齐；核心内容由 13,407 增至 **13,907 条**，**G1–G6 六个学段原创核心覆盖全部达到 100%**（G6 3,783/3,783），G7 覆盖 **66.36%**（3,641/5,487）。② 高频分层覆盖再进一步：**G6/G7 词频前 1,750、2,000、2,250、2,500、2,750 与 3,000 覆盖率全部 100%**。③ 质量台账：全库精确重复例句 **0 条**（核心唯一例句 13,907/13,907），内部 8-gram 重复实例占比降至 **0.17%**，核心词学段与词库不一致 0 条。④ 核心 13,907 条、义项/短语 2,365 条审计与 AI 编辑复审均 0 问题（synthetic / human_review=false，非真人）；11 档学段预设保持全部达标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖保持小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%；新增 `scripts/content_quality_audit_v151.py`、`curriculum_alignment_v151.py`、`external_validation_v151.py`、`export_curriculum_matrix_v151.py`、`project_health_v151.py` 与 `tests/test_v52.py`；**344 项测试通过（skipped=2）**。⑤ 全部新增内容独立撰写，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，本轮按用户要求暂不追求 IPA 完全自有版权）。**诚实保留**：G7 仍余 1,846 词未覆盖核心，剩余以中低频/高阶词为主；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究。
>
> **v1.50 历史（G6/G7 高频缺口各补 250 条、核心 13,407 条、词频前 2,750 覆盖率 100%）**：① 面向中国学段学生，新增 **500 条** G6/G7 高频缺口原创中文释义与英文例句（`core_content_v150_g6a/b/c.py` 250 条 + `core_content_v150_g7a/b/c.py` 250 条），全部取自各自学段尚未覆盖的核心词并按词频从高到低补齐；核心内容由 12,907 增至 **13,407 条**，G6 覆盖 **89.74%**（3,396/3,783）、G7 覆盖 **64.32%**（3,529/5,487），G1–G5 保持 100%。② 高频分层覆盖再进一步：**G6/G7 词频前 1,750、2,000、2,250、2,500 与 2,750 覆盖率全部 100%**；前 3,000 覆盖率为 **G6 95.43% / G7 100%**。③ 质量台账：全库精确重复例句 **0 条**（核心唯一例句 13,407/13,407），内部 8-gram 重复实例占比降至 **0.18%**，核心词学段与词库不一致 0 条。④ 核心 13,407 条、义项/短语 2,365 条审计与 AI 编辑复审均 0 问题（synthetic / human_review=false，非真人）；11 档学段预设保持全部达标、核心覆盖 100%、难度均值与中位数严格递增；四套原创探针覆盖保持小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%；新增 `scripts/content_quality_audit_v150.py`、`curriculum_alignment_v150.py`、`external_validation_v150.py`、`export_curriculum_matrix_v150.py`、`project_health_v150.py` 与 `tests/test_v51.py`；**339 项测试通过（skipped=2）**。⑤ 全部新增内容独立撰写，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，本轮按用户要求暂不追求 IPA 完全自有版权）。**诚实保留**：G6 仍余 388 词、G7 仍余 1,958 词未覆盖核心，剩余以低频/高阶词为主；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究。
>
> **v1.49 历史（G7 原创核心再扩充 400 条、核心 12,907 条、学段预设候选池扩至 G3–G7）**：① 面向中国学段学生与高阶学习者，新增 **400 条** G7 学术与专业拓展原创中文释义与英文例句（`core_content_v149_g7a/b/c/d.py` 各 100 条），核心内容由 12,507 增至 **12,907 条**；G7 覆盖 **59.76%**（3,279/5,487），G6 保持 **83.14%**（3,145/3,783），G1–G5 保持 100%。② **学段对齐改进**：初中及以上 9 档累计预设的候选池由 G3–G5 扩展为 **G3–G7**，按词频优先（α=0，GAI 仅同频排序）选词，使 `especially / experience / environment / challenge` 等高频常用词不再因绝对难度学段标签被挡在学段累计词表之外；四套原创探针覆盖由小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98% 提升为 **小学 100% / 初中 58.17% / 高中 81.13% / 高中进阶 72.29%**，11 档预设仍全部达到目标、核心覆盖 100%、难度均值与中位数严格递增。③ 质量台账：全库精确重复例句 **0 条**（核心唯一例句 12,907/12,907），内部 8-gram 重复实例占比 **0.20%**；G6/G7 词频前 1,750 覆盖率保持 **100%**，前 2,000 覆盖率为 **99.00% / 99.75%**。④ 核心 12,907 条、义项/短语 2,365 条审计与 AI 编辑复审均 0 问题（synthetic / human_review=false，非真人）；新增 `scripts/content_quality_audit_v149.py`、`curriculum_alignment_v149.py`、`external_validation_v149.py`、`export_curriculum_matrix_v149.py`、`project_health_v149.py` 与 `tests/test_v50.py`；**335 项测试通过（skipped=2）**。⑤ 全部新增内容独立撰写，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，本轮按用户要求暂不追求 IPA 完全自有版权）。**诚实保留**：G6/G7 整体核心仍未 100%，剩余为低频/高阶词；11 档预设与四套探针均为原创可配置预设/方向性自检，不是官方课标词表或真人研究。
>
> **v1.48 历史（内容深度与文本质量收口：核心释义/例句 12,507 条、重复例句清零、G6 83.14% / G7 52.47%）**：① 面向中国学段学生，新增 **450 条**原创核心中文释义与英文例句（G6 +150、G7 +300），核心内容由 12,057 增至 **12,507 条**；G6 覆盖 **83.14%**（3,145/3,783）、G7 **52.47%**（2,879/5,487），G1–G5 保持 100%。② 逐条排查并改写 **20 条**历史跨条目重复例句，核心与义项/短语全库精确重复例句 **0 条**（核心唯一例句 12,507/12,507）；内部 8-gram 重复实例占比由 0.41% 降至 **0.21%**。③ G6/G7 分学段词频前 1,750 覆盖率保持 **100%**，前 2,000 覆盖率为 **99.00% / 99.70%**；11 档预设核心覆盖保持 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。④ 核心 12,507 条、义项/短语 2,365 条审计与 AI 编辑复审均 0 问题（synthetic / human_review=false，非真人）；新增 `scripts/content_quality_audit_v148.py` 及 v1.48 对齐、外部方向性验证、话题矩阵与健康看板。⑤ 全部新增内容独立撰写，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 15,753 词与 IPA 100% 不变（CMUdict/Misaki + 204 词人工校订，本轮按用户要求暂不追求 IPA 完全自有版权）。
>
> **v1.47 历史（内容深度扩展：核心释义/例句 12,057 条、义项/短语 2,365 条；学段缺口与内部原创性台账）**：① 面向中国学段学生，新增 **670 条**原创核心中文释义与英文例句（G6 +313、G7 +357），核心内容由 11,387 增至 **12,057 条**；G6 覆盖 **79.17%**（2,995/3,783）、G7 **47.00%**（2,579/5,487），G1–G5 保持 100%。② 新增 **625 条**原创多义义项与 **140 条**高频短语/搭配/习语，义项由 446 增至 **1,071 条**、短语由 1,154 增至 **1,294 条**，合计 **2,365 条**；义项/短语按 `sense_id`、词性+释义、短语文本三重去重后并入。③ 新增 `scripts/content_quality_audit_v147.py`，输出学段覆盖缺口、G6/G7 词频分层缺口、内部 8-gram 重复度（0.41%）与词性/学段待复判清单；全部 12,057 条核心与 2,365 条义项/短语通过审计与 AI 编辑复审（0 问题，synthetic / human_review=false）。④ 新增 v1.47 对齐、外部方向性验证、话题矩阵与项目健康看板；11 档预设核心覆盖保持 100%，四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。⑤ 全部新增内容独立撰写，**未使用 wordfreq，未引入任何新的第三方词频、词典或词表**；主词库 IPA 仍为 CMUdict/Misaki + 204 词人工校订（本轮按用户要求暂不追求 IPA 完全自有版权），并如实披露。

> **v1.45 历史（G6/G7 词频前 1,500 核心补齐、义项/短语 1,400 条）**：① 面向中国学段学生，补齐 G6/G7 词频第 1251–1500 名核心缺口 **405 条**（G6 203 + G7 202），原创核心释义/例句由 10,597 增至 **11,002 条**；G6 **65.98%**（2,496/3,783）、G7 **36.87%**（2,023/5,487），G1–G5 保持 100%。② **G1–G7 词频前 1,500 覆盖率全部 100%**（前 1,250、前 1,000 亦 100%），四套原创探针核心缺失 **0**。③ 新增 **200 条**高频短语/搭配/习语，义项/短语合计 **1,400 条**（义项 446 / 短语 954）；核心内容审计 11,002 条 0 问题，AI 编辑复审核心与义项/短语均 0 问题（synthetic，非真人）。④ 词库结构与学段分布不变：默认词库 **15,753 词**（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487），标准 IPA **100%**（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）；11 档预设核心覆盖 100%，四套探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。⑤ 新增 `scripts/project_health_v145.py`、`docs/PROJECT_HEALTH_v1.45.md`、`docs/COMPLIANCE_AND_CONTENT_v1.45.md`、`docs/CURRICULUM_MATRIX_v1.45.md` 与数据契约 `dist_data/cijie-1.45.0/`；全部新增内容独立撰写，**未引入 wordfreq 或任何新的第三方词频、词典、词表**。**诚实保留**：G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,400 条仍可继续扩充；四套探针与 AI 面板为方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权），不能宣称“完全从零原创 IPA”或绝对零法律风险；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考。版本 1.45.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.44 历史（G6/G7 词频前 1,250 核心补齐、探针缺口清零与义项/短语 1,200 条）**：① 面向中国学段学生，继续补齐 G6/G7 词频第 1001–1250 名核心缺口 **449 条**（G6 247 + G7 202），并补齐四套原创学段探针最后 **14 个**无核心内容词（`accumulate / hypothesis / integrate / restrict …`），原创核心释义/例句由 10,134 增至 **10,597 条**；G6 **60.61%**（2,293/3,783）、G7 **33.19%**（1,821/5,487），G1–G5 保持 100%。② G1–G7 **词频前 1,250 覆盖率均 100%**（前 1,000 亦 100%），四套原创探针核心缺失 **0**。③ 新增 **200 条**高频短语/搭配/习语，义项/短语合计 **1,200 条**（义项 446 / 短语 754）；核心内容审计 10,597 条 0 问题，AI 编辑复审核心与义项/短语均 0 问题（synthetic，非真人）。④ 词库结构与学段分布不变：默认词库 **15,753 词**（G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487），标准 IPA **100%**（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）；11 档预设核心覆盖 100%，四套探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。⑤ 新增 `scripts/project_health_v144.py`、`docs/PROJECT_HEALTH_v1.44.md`、`docs/COMPLIANCE_AND_CONTENT_v1.44.md`、`docs/CURRICULUM_MATRIX_v1.44.md` 与数据契约 `dist_data/cijie-1.44.0/`；全部新增内容独立撰写，**未引入 wordfreq 或任何新的第三方词频、词典、词表**。**诚实保留**：G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,200 条仍可继续扩充；四套探针与 AI 面板为方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权），不能宣称“完全从零原创 IPA”或绝对零法律风险；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考。版本 1.44.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.43 历史（G6/G7 高频核心补齐、义项/短语 1,000 条与学术探究话题）**：① 面向中国学段学生，优先补齐 G6/G7 词频前 1,000 的高频核心缺口 **263 条**（G6 95 + G7 168），原创核心释义/例句扩至 **10,134 条**；G6 **53.95%**（2,041/3,783）、G7 **29.34%**（1,610/5,487），G6/G7 **词频前 1,000 覆盖率均 100%**，G1–G5 保持 100%。② 新增 **166 条**原创多义义项与 **185 条**学术/抽象搭配短语，义项/短语合计 **1,000 条**（义项 446 / 短语 554）；核心内容审计 0 问题，AI 编辑复审核心与义项/短语均 0 问题（synthetic）。③ 新增第 **18** 个原创话题 **学术探究（academic_inquiry）**，以保守形态后缀规则仅补充 G6/G7 中尚无话题的词；话题索引 **6,595 行 / 6,333 词 / 40.20%**（学术探究 1,858 词）。④ 默认词库 **15,753 词**与 IPA **100%** 不变（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）；11 档预设、四套原创探针与 clean-room 对照保持稳定。⑤ 新增 `scripts/project_health_v143.py`、`docs/PROJECT_HEALTH_v1.43.md`、`docs/COMPLIANCE_AND_CONTENT_v1.43.md` 与 v1.43 数据契约 `dist_data/cijie-1.43.0/`。**诚实保留**：G6/G7 整体核心仍未 100%，剩余主要是低频/高阶词；义项/短语 1,000 条仍可继续增加；学术探究话题使用保守形态规则，不等同完整语义分类；四套探针与 AI 面板为方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订（本轮明确暂不追求 IPA 完全自有版权），不能宣称“完全从零原创 IPA”或绝对零法律风险；clean-room 按设计无 IPA，仅作敏感性对照；课标数字仅作量级参考。版本 1.43.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.42 历史（系统化词性审计、基础数词补全、原创核心内容 9,871 条与项目健康看板）**：① 新增 `pos_review_v142.py`，系统性复核 **1,155 个词**的词性，修复 `-y / -ed / -ing / -al` 与短词默认名词误标；同时保持既有逐词人工归类优先，避免覆盖 `loose / narrow / please / rally / clean / face` 等已确认词性。② `FOUNDATIONAL_SETS` 扩至 **25 词**（含 `sixth…nineteenth`、`twentieth`、`thirtieth`），`pork` 纳入儿童扩展池；G1–G2 保持 **400 / 400**，小学原创探针在 `primary_core` 800 中覆盖 **100%**（225/225）。③ 初中及以上筛选改为 **α=0 词频优先**（GAI 仅同频排序）；11 档预设核心覆盖全部 **100%**；四套原创探针覆盖：小学 **100%** / 初中 **57.52%** / 高中 **77.83%** / 高中进阶 **54.98%**。④ 话题索引增加一词族回溯，重建为 **4,738 条 word-topic / 4,476 词 / 28.41%**。⑤ 原创核心释义/例句扩至 **9,871 条**（G1–G5 100%，G6 **51.44%**，G7 **26.28%**）；义项/短语 **649 条**；核心内容审计 0 问题，AI 编辑复审 0 问题（synthetic）。⑥ 默认词库 **15,753 词**：G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,496 / G6 3,783 / G7 5,487；标准 IPA **100%**（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）；clean-room 对照 `r=0.9991 / MAD 0.69 / 学段一致 96.79%`，但 clean-room 按设计不含 IPA。⑦ 新增 `scripts/project_health_v142.py` 与 `docs/PROJECT_HEALTH_v1.42.md` 项目健康看板；数据契约 `dist_data/cijie-1.42.0/`（lexicon 15,753 / core 9,871 / senses_phrases 649 / word_topics 4,738）；**298 项测试通过（skipped 2）**，来源自检 8/8 PASS。**诚实保留**：G6/G7 核心仍未满；话题覆盖约 28%；四套探针与 AI 面板均为方向性自检/模拟，不是官方课标词表或真人研究；主词库 IPA 仍为 CMUdict/Misaki 开放许可 + 204 词人工校订，不能宣称“完全从零原创 IPA”或绝对零法律风险；clean-room 不是学习词库；课标数字仅作量级参考。版本 1.42.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.41 历史（主词库 100% 标准 IPA、G6/G7 原始扩充与学段×话题矩阵）**：主词库 15,753 词 IPA 覆盖率 100%，新增 `manual_ipa.py` 对 204 词人工校订（`cmudict_ipa` 14,494 / `misaki_lexicon_ipa` 1,055 / `cijie_manual_ipa` 204）；核心内容扩至 9,625 条；新增 `scripts/export_curriculum_matrix_v141.py`、`scripts/external_validation_v141.py` 与 `docs/IP_AND_IPA_POLICY_v1.41.md`；298 项测试通过。**诚实保留**：IPA 来源为开放许可 + 人工校订；G6/G7 核心未满；AI 模拟非真人。

> **v1.40 历史（基础语义集、课程优先选词、17 话题索引与 K12 原创探针）**：① `child_language.py` 新增 `FOUNDATIONAL_SETS` **9 词**（`zero / first / second / third / fourth / fifth / colour / color / number`），以 tier 2 进入 **G2**；G1 400 / G2 400 不变，小学原创探针 225 词中 **212（94.22%）** 进入 `primary_core` 800。② 初中及以上 8 档预设改为「锁定全部非敏感 G1+G2，再从 G3–G5 按 `zipf − 0.012×GAI` 补足」：`junior_core` 现含 G3 825 / G4 105 / G5 70，`senior_core` 含 G3 1,591 / G4 627 / G5 482；**11 档预设 CJI 均值与中位数均严格递增**（34.56 → 35.58 → 36.69 → 37.03 → 37.49 → 39.29 → 39.46 → 40.22 → 41.42 → 41.86 → 43.81），全部目标达成、核心 100%、内容标记全 `none`。③ 再修正 **53 个**高频动词/形容词词性（`admit / advise / manage / mention / reduce / invite / invent / solve / calm / honest / wise …`）。④ 新增 **17 个原创课程话题**多标签索引（`data/cijie_word_topics.tsv`，4,589 条 word-topic、4,328 词有标签，27.47%），支持 `water → food_health + nature_weather` 等多标签。⑤ 新增 4 套原创 K12 探针（primary 225 / junior 153 / senior 212 / senior_advanced 231；仅为方向性自检、非官方词表）：`primary_core` 94.22%、`junior_core` 53.59%、`senior_core` 78.77%、`cet6_core` 对 senior_advanced 57.58%。⑥ 学段分布 **G1 400 / G2 400 / G3 1,624 / G4 1,750 / G5 2,377 / G6 3,702 / G7 5,500**；CJI 均值 59.43、GAI 均值 60.05；clean-room CJI 60.00，r=0.9991 / MAD 0.69 / 阶段一致 94.39% / 学段一致 96.92%。⑦ 核心内容 **9,511 条**（G1–G5 100%，G6 45.06%、G7 23.49%）；义项 280 / 短语 369；核心审计 0 问题、AI 预审 0 标记、来源 8/8 PASS；GAI 边界 ±1 3,053 / ±2 6,132 / ±3 8,973，低确定 5,749（36.49%）。⑧ 数据契约 `dist_data/cijie-1.40.0/`（新增 `word_topics.jsonl` 与每词 `topics` 字段）；测试 **298 项通过**（skipped 2）。**诚实保留**：G6/G7 核心未满；学段层 CJI 均值 G2 37.31 仍略高于 G3 37.02（中位数 34.5 < 37.2 严格递增）；话题索引只覆盖 27.47% 词条；四套探针为原创方向性自检，不能宣称官方课标覆盖率；`primary_core` 仍有 13 个基础词（teens/ordinals 与 pork）在 G3–G5，`junior_core`/`senior_core` 探针覆盖中等，高阶学术词多在 G6/G7；课标数字仅作量级参考，不是官方词表；AI 模拟/规则预审非真人；本轮未改 CGF-1.4 / GAI-1.2 公式与切点；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`reports/v1.18/curriculum_alignment_v140.json`、`docs/CURRICULUM_ALIGNMENT_v1.40.md` 与 `docs/COMPLIANCE_AND_CONTENT_v1.40.md`。版本 1.40.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.39 历史（11 档课标量级预设、G1/G2 儿童词库重排、低龄词性再修正）**：① 新增 `child_extension_v139.py` **229 个**原创小学中段主题词；`child_language.py` 新增 `EARLY_FUNCTION_WORDS` **122 个**高频功能词（tier -1），并把自动主题猜测降为 tier 3 诊断层、不再参与 G1/G2 选词，修复 `alight / ballad / breadth / boiler` 等误入 G2。② `SCHOOL_PRESETS` 扩至 **11 档**：新增 `senior_compulsory` 2,100、`senior_selective` 3,100、`senior_elective` 4,200；全部 11 档达目标、核心内容 **100%**、内容标记全部 `none`。③ 修正 **37 个**词性误判（`only / talk / watch / play / please / study / bare / brave / bright / cruel / polite / pretty / quiet / rough / sharp / dry / boil / blow / climb / dirty / loud` 等，以及 `alight / thence / incline`），`POS_OVERRIDES` 改为最高优先。④ 学段分布 **G1 400 / G2 400 / G3 1,630 / G4 1,758 / G5 2,365 / G6 3,701 / G7 5,499**；CJI 均值 59.41、GAI 均值 60.03；clean-room r=0.9991 / MAD 0.69 / 阶段一致 94.40% / 学段一致 96.93%。⑤ 核心内容 **9,511 条**：G1–G5 100%，G6 45.04%、G7 23.48%；义项 280 / 短语 369。⑥ 迁移 436 词（2.77%）；核心审计 0 问题、AI 编辑预审 core 0 问题、来源 8/8 PASS；数据契约 `dist_data/cijie-1.39.0/`；测试 **291 项通过**（skipped 2）。**诚实保留**：G6/G7 核心未满；G1→G2→G3 均值非严格递增（G2 37.40 > G3 36.96，中位数 34.4 < 37.1 严格递增）；11 档是原创可配置预设，课标量级仅作参考、不是官方词表；122 个功能词与 229 个扩展词经 AI 模拟审校，非真人教师；本轮未改 CGF-1.4 / GAI-1.2 公式与切点；AI 模拟非真人；未做律师意见/软著/商标；不能绝对保证零法律风险；默认版 IPA 来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`reports/v1.18/curriculum_alignment_v139.json`、`docs/CURRICULUM_ALIGNMENT_v1.39.md` 与 `docs/COMPLIANCE_AND_CONTENT_v1.39.md`。版本 1.39.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.38 历史（G5 核心内容 100%、8 档预设核心 100%、同带由易到难与词性再修正）**：① 新增 `core_content_v138.py` 原创 G5 释义/例句 **219 条**，核心内容合计 **9,511 条**；**G1/G2/G3/G4/G5 均 100%**，G6 45.01%、G7 23.41%，总覆盖 60.38%；`audit_core_content.py` 0 问题、AI 编辑预审 9,511 条 0 问题。② **8 档原创可配置预设全部 100% 核心覆盖且无 `high/medium` 内容标记**：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_basic` 3,000、`senior_core` 3,500、`cet4_core` 4,500、`cet6_core` 6,000。③ 修正 `grade_rank` 同带排序：由「高 GAI 优先」改为「非敏感 → level → GAI 从易到难」，`senior_core` 的 G4 增量改为 explain / laughter / damage / outfit 等低 GAI 词，不再优先 hovel 等生僻词。④ `cet4_core`/`cet6_core` 也排除 `medium`，8 档预设输出全部 `content_flag_counts={"none": target}`。⑤ 再修正 15 个明显词性误判（accurate/adequate/delicate/desperate/immediate/ultimate/climate/frigate/heal 等）。⑥ 学段分布 **G1 400 / G2 400 / G3 1,689 / G4 1,712 / G5 2,359 / G6 3,699 / G7 5,494**；迁移仅 **6 词**；CJI 均值 59.4、GAI 均值 60.02；clean-room r=0.9991 / MAD 0.69 / 阶段一致 94.38% / 学段一致 96.95%。⑦ 数据契约 `dist_data/cijie-1.38.0/`；测试 **283 项通过**。**诚实保留**：G6/G7 核心覆盖仍为 45.01%/23.41%，未追求全量 100%；G1→G2→G3 的 CJI 均值梯度仍非严格递增（G3 吸收 the/of/man 等高频功能词，G3–G7 严格递增）；本次是排序口径与词性表修正，未改 CGF-1.4 / GAI-1.2 公式与切点；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`reports/v1.18/curriculum_alignment_v138.json`、`docs/CURRICULUM_ALIGNMENT_v1.38.md` 与 `docs/COMPLIANCE_AND_CONTENT_v1.38.md`。版本 1.38.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.37 历史（学段证据地板、8 档课标量级预设、G1–G4 核心内容 100% 与词性修正）**：① 新增 `evidence_band_floor()`：1,010 个 `supplemental_corpus` 短文本强收缩词（zipf 3.46–3.75，medium）默认最低进入 **G6（大学基础）**，把 `quasar / zygote / gluon / alkene` 等 41 词移出初中、124 词移出高中；唯一儿童池豁免词为 `sunroom`（G2）。② 学段再校准：**G1 400 / G2 400 / G3 1,689 / G4 1,712 / G5 2,360 / G6 3,698 / G7 5,494**；迁移 **171 词（1.09%）**（G4→G6 42、G5→G6 124、G4→G5 3、G3↔G4 各 1）。③ 新增 **8 档原创可配置学段量级预设**：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_basic` 3,000、`senior_core` 3,500、`cet4_core` 4,500、`cet6_core` 6,000，全部达到目标。④ 新增原创核心内容 51 条（`core_content_v137.py`，G3 3 条 + G4 48 条），核心释义例句 **9,292 条**；**G1/G2/G3/G4 均 100%**，G5 90.72%、G6 45.00%、G7 23.41%，总覆盖 58.99%；`audit_core_content.py` 0 问题。⑤ 修正 14 个明显词性误判（furnish→verb、cunning→adj、aglow→adj 等）。⑥ clean-room r=0.9991 / MAD 0.69 / 阶段一致 94.36% / 学段一致 96.95%；数据契约 `dist_data/cijie-1.37.0/`；测试 **275 项通过**。**诚实保留**：补充词抬至 G6 是保守默认，不等于真实难度已实测；未重训 CGF/GAI 权重；G1→G2→G3 均值梯度非严格递增（G3 吸收 the/of/man 等高频功能词，均值 36.53 低于 G2 39.52；G3–G7 梯度严格递增）；G5–G7 核心覆盖仍为 90.72%/45.00%/23.41%；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`reports/v1.18/curriculum_alignment_v137.json` 与 `docs/COMPLIANCE_AND_CONTENT_v1.37.md`。版本 1.37.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.36 历史（G1/G2 均衡 400/400、儿童池 800、学段校准与课标阶段适配）**：① 修复 `Monday…Sunday`、`January…December` 大小写匹配；新增 **107 个原创小学中段 3–4 年级扩展词**（`child_extension_v136.py`，按食物/家居/学校/运动/交通/自然等原创主题分组），儿童池从 674 扩至 **800**（tier 0 246 / tier 1 273 / tier 2 281）。② `_child_selection` 改为均衡分配：**G1 400 / G2 400**（v1.35 为 400/274）；tier 3 通用高频词仍不进低龄带；AI 模拟教师对 126 个新入池词预审 **126/126 通过**（首轮 `cycling/skiing/subway` 被替换为 `shell/mail/lip`；synthetic，非真人）。③ 词库分布 **G1 400 / G2 400 / G3 1,689 / G4 1,757 / G5 2,481 / G6 3,532 / G7 5,494**，CJI 均值 59.4；clean-room 同结构，r=0.9991 / MAD 0.69 / 阶段一致 94.36% / 学段一致 96.78%；迁移仅 **143 词（0.91%）**变化。④ 核心原创内容 **9,241 条**（+5 条 G2 原创新词：badminton / hamburger / toothbrush / toothpaste / volleyball），**G1 400/400=100%、G2 400/400=100%**，总覆盖 **58.66%**；审计 0 问题；多词性词 123 个全部≥2 义项。⑤ 学段/课标阶段适配：`primary_core` **800=G1+G2**（核心覆盖 100%）、`junior_core` 1,800（99.83%）、`senior_core` 3,500（97.63%）、`cet4_core` 4,500（96.89%）、`cet6_core` 6,000（94.62%）；均为原创可配置预设，非官方课标词表。⑥ 数据契约 `dist_data/cijie-1.36.0/`；新增 `tests/test_v39.py`，**269 项测试通过**。**诚实保留**：107 个扩展词为 AI 辅助整理 + AI 模拟教师预审，不是真人教师评定或官方课标；G3–G7 核心内容覆盖仍为 99.82%/94.93%/86.18%/47.08%/23.41%；1,010 个现代补充词为短文本+强收缩（medium）；现代语料仅 53 篇/9,295 token；GAI ±2 内 39.04%；高级词内控线 94.96%；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`reports/v1.18/curriculum_alignment_v136.json` 与 `docs/COMPLIANCE_AND_CONTENT_v1.36.md`。版本 1.36.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.35 历史（形态回退归零、65 篇原创语料、原创内容与义项短语扩容）**：① 新增 21 篇原创现代说明文（`mod_033`–`mod_053`），逐词覆盖 v1.34 全部 **484 个形态回退词**；原创语料扩至 **65 篇、10,700 词**（12 短文 + 53 现代说明文），清单审计 65/65 eligible=true。② 词频升级为 **CiJie-Original-Frequency-1.4**：覆盖 **15,753/15,753=100%**，`own_profile 14,743 / own_modern_supplement 1,010`，**`morphological_backoff=0`、`missing=0`**，全库仅有 high/medium 置信；补充词 zipf 3.46–3.75（先验 2.0、K=10,000 经验贝叶斯收缩）。③ 双词库重建：默认 CJI 均值 **59.4**，学段 **G1 400 / G2 274 / G3 1,783 / G4 1,770 / G5 2,493 / G6 3,533 / G7 5,500**；clean-room 均值 59.97，r=0.9991 / MAD 0.69 / 阶段一致 94.36% / 学段一致 96.81%；迁移阶段变化 1.40%。④ 原创核心释义/例句 **9,236 条**（+263，总覆盖 58.62%；G6 47.10% / G7 23.40%，G1/G2 100%）；义项 **280 条**、短语 **369 条**（+104）；核心审计 0 问题。⑤ GAI ±2 内 6,150 词（39.04%），低确定 5,763（36.58%）；来源自检 8/8 PASS；数据契约 `dist_data/cijie-1.35.0/`；新增 `tests/test_v38.py`，**263 项测试通过**。**诚实保留**：1,010 个现代补充词是短文本多为单次出现+强收缩（medium），不等同于大池实测；现代语料仅 53 篇/9,295 token；G6/G7 内容覆盖仍低；义项/短语仍少；高级词内控线 94.96%（below_min 6）；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.35.md`、`docs/IP_REGISTRATION_PACK_v1.35.md` 与 `reports/v1.18/RELEASE_REPORT_v1.35.0.md`。版本 1.35.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.34 历史（零缺失词频 1.3、44 篇原创语料与全链路重估）**：① 新增 9 篇原创现代说明文，精准覆盖旧版全部 262 个 `missing` 词；`data/own_corpus/manifest.tsv` 扩至 **44 篇、7,935 词**，清单审计 `eligible=true`。② 自有词频升级为 **CiJie-Original-Frequency-1.3**：现代独有词改用经验贝叶斯收缩（先验 zipf=2.0、K=10,000），不再压到 zipf<1；全库覆盖 **15,753/15,753=100%**，`corpus_measured 14,743 / supplemental_corpus 526（zipf 3.26–3.50）/ morphological_backoff 484 / missing 0`。③ 默认词库与 clean-room 词库全链路重建：默认 CJI 均值 **59.63**，学段 **G1 400 / G2 273 / G3 1,783 / G4 1,736 / G5 2,485 / G6 3,488 / G7 5,588**；clean-room 均值 60.2，r=0.9992 / MAD 0.693 / 阶段一致 94.64% / 学段一致 96.96%。④ 迁移审计：全库阶段变化 **2.03%**（319 词），主要 G7→G6 128、G6→G5 77；526 个实测补充词为中等证据（相对 1.0 阶段敏感度 55.13%），484 个形态回退仍为低置信（29.34%）。⑤ 核心原创释义例句 8,973 条随新学段重算（总覆盖 56.96%，G6 43.72% / G7 20.83%）；AI 编辑预审核心 0 问题；义项 236 条、短语 309 条；学习计划与审校队列同步重跑；导出数据契约 `dist_data/cijie-1.34.0/`（`cijie-data-contract-1.1`）；新增 `tests/test_v37.py`，**257 项测试通过**。**诚实保留**：484 个 morph 回退仍是弱先验；526 个 modern supplement 是短文本实测+收缩、不等同于大池实测；现代语料仅 32 篇/6,530 词；G6/G7 内容覆盖仍低；GAI 边界 ±2 内 5,990 词（38.0%）；高级词内控线 94.96%（below_min 6）略低于 95%；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标；不能绝对保证零法律风险；默认版 IPA 仍来自 CMUdict/Misaki（clean 版无 IPA）。详见 `docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.34.md`、`docs/IP_REGISTRATION_PACK_v1.34.md` 与 `reports/v1.18/RELEASE_REPORT_v1.34.0.md`。版本 1.34.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.33 历史（双版本词库、彻底移除 wordfreq、收缩先验与学习计划）**：① 新增 **clean-room 词库** `data/cijie_lexicon_clean.tsv`（15,753 词，与默认版同词表但 `ipa` 全空、`ipa_source=clean_room_none`），完全不包含 CMU/Misaki 派生字符串；P 维改用本项目拼写估计，CJI 相关 r=0.9992、平均绝对差 0.70、阶段一致率 94.64%、学段一致率 96.96%。② **wordfreq 兼容路径彻底删除**（benchmark/cli/reliability/audit 脚本不再有 wordfreq 导入），默认与唯一词频来源为 **CiJie-Original-Frequency-1.2**：526 个形态回退词向占位下限收缩 50%，阶段性敏感度由 50.95% 降至 **29.28%**、中位 |ΔCJI| 11.55→**6.80**；学段 G1 400 / G2 273 / G3 1,783 / G4 1,728 / G5 2,378 / G6 3,445 / G7 5,746。③ 新增 `gai_level_posterior`（L1–L7 软概率）、`cijie.study_plan`（原创 1/3/7/14/30 天间隔排程）与 `data/provenance_matrix.json` + `verify_provenance_v133.py`（8 项 PASS）。④ 核心原创释义/例句 8,855→**8,973 条**（覆盖率 56.96%，修正 `euphoria` 释义），`ai_editorial_review_v133.py` 核心内容 0 问题；数据契约升级为 `cijie-data-contract-1.1`（新增 clean-room JSONL 与软概率字段）。**诚实保留**：526 个形态回退仍是弱先验、262 个 missing 仍占位；现代原创语料仅 23 篇；G6/G7 内容覆盖仍低（44.24%/20.27%）；GAI 边界 ±2 内 5,950 词（37.8%）；clean-room 精度略低；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标。详见 `docs/LEXICON.md`、`docs/COMPLIANCE_AND_CONTENT_v1.33.md`、`docs/IP_REGISTRATION_PACK_v1.33.md` 与 `reports/v1.18/RELEASE_REPORT_v1.33.0.md`。版本 1.33.0，算法冻结 CGF-1.4 / GAI-1.2。

> **v1.32 历史（证据分层、现代原创语料、内容扩容与数据契约）**：词频画像升级为 **CiJie-Original-Frequency-1.1**：新增 23 篇原创现代说明文（约 2,835 词元，manifest 35 篇全部通过许可/哈希审计），原 1,010 个回退词降至 **262 个 missing**（G6 60 / G7 202）；新增 60 列中的 `frequency_evidence` 与 `zipf_confidence`，原回退词现为 `corpus_measured 14,743 / supplemental_corpus 222 / morphological_backoff 526 / missing 262`。GAI-1.2 新增 `gai_margin`；核心原创释义/例句由 8,435 扩至 **8,855 条**（G5 87.69%、G6 44.03%、G7 18.73%，总 56.21%），义项 **236 条**（105 个多词性词 100% 至少 2 义项）、短语 **309 条**。新增风险分层审校队列（P0 4,314 / P1 1,001 / P2 484）、规则化 AI 预审（0 标记，明确非真人）与 `dist_data/cijie-1.32.0/` 数据契约（JSONL + schema + manifest）。CI 已彻底移除 wordfreq 安装与旧路径，基线全部走自有词频。**诚实保留**：526 个形态回退是弱先验（敏感性：268/526 阶段相对 `zipf=1.0` 改变，最大 |ΔCJI| 26.1）；262 个 missing 仍为占位；6,033 词（38.3%）GAI 在切点 ±2 分内；G6/G7 原创内容仍低；IPA 仍为 CMUdict/Misaki 转换（NOTICE 已声明）；外部效标仅 1 个；AI 模拟非真人；未做律师复核/软著/商标。详见 `docs/COMPLIANCE_AND_CONTENT_v1.32.md`、`docs/DATA_CONTRACT_v1.32.md` 与 `reports/v1.18/RELEASE_REPORT_v1.32.0.md`。版本 1.32.0，算法继续冻结 CGF-1.4。

> **v1.31 历史（完全自有版权的合规与内容收口）**：新增 `NOTICE`（随发行包分发）与 `license-audit` NOTICE 检查；默认词库新增逐词 `zipf_source` 列（`own_profile` 14,743 / `fallback_1` 1,010）；新增 v1.29→v1.30 学段迁移对照表（5,176 词）；新增公版语料复现脚本与 419 个儿童池来源编号；原创核心释义/例句扩至 **8,435 条**（G5 82.32%、G6 41.66%、G7 16.25%，总 53.55%），义项 **132 条**、短语 **200 条**；重跑嵌套验证、AI 模拟稳定性（教师 ICC 0.9383、重测 ICC 0.9678，均为合成数据）、学段预设 5 套与 G5/G7 资料样例。同时重写 Git 历史清理旧词库/MIT 派生 blob，并下架旧 Release 资产。1,010 个专业/现代词仍为回退值，公版语料时代偏差、IPA 第三方转换来源、单一外部效标、无真人/无律师复核等边界如实保留。详见 `docs/COMPLIANCE_AND_CONTENT_v1.31.md` 与 `reports/v1.18/RELEASE_REPORT_v1.31.0.md`。版本 1.31.0，算法继续冻结 CGF-1.4。

> **v1.30 历史（默认词库已切换为完全自有词频 · 摆脱 wordfreq）**：`data/cijie_lexicon.tsv` 的 `zipf` 全部来自 **CiJie-Original-Frequency-1.0**（Project Gutenberg 公版文本 977 本 + 儿童题材加权 + 原创语料，自建词频画像；覆盖 93.59%，1,010 词回退 1.0）；默认构建/评测/诊断**不再导入或自动启用 wordfreq**，`pyproject.toml` 移除 wordfreq 依赖。核心原创内容扩至 **8,315 条**（G1/G2 100%，按新学段 G5 79.79%、G6 40.77%、G7 15.73%）。代价如实披露：外部 L2 AoA **0.4382**（旧基线 0.4678，Δ −0.0296）、5,176 词学段变化、5 个罕见高阶词落回 S4。音标仍来自 CMUdict/Misaki 转换（保留声明）。详见 `docs/OWN_FREQUENCY_v1.30.md` 与 `reports/v1.18/RELEASE_REPORT_v1.30.0.md`。版本 1.30.0，算法继续冻结 CGF-1.4。

> **v1.29 历史（自有公版词频 profile 候选）**：用 **Project Gutenberg 版权到期文本（977 本）+ 原创语料**自行统计词频，覆盖 93.59%、外部 L2 AoA 0.4382（默认 0.4678，Δ −0.0296）；因未达采用门槛，**默认词库不切换**，干净候选 `data/cijie_lexicon_pd.tsv` 入库，可用 `--zipf-map data/own_corpus/own_pd_zipf_v129.tsv` 显式采用（详见 `docs/OWN_PD_FREQUENCY_v1.29.md`）。同时新增词库分布审计、义项/短语缺口量化、G2/G6 资料样例包与 `tests/test_v32.py`。版本 1.29.0，算法继续冻结 CGF-1.4。

> **v1.28 记录（已撤回，不采用）**：MIT FrequencyWords 干净词频 profile 经评估覆盖 99.87%、外部 L2 AoA 0.5214（高于默认 0.4678），但出于“不引入任何新增第三方许可风险”的决策，**v1.28.1 起不切换默认词库，并从仓库移出 MIT 派生数据**（`data/cijie_lexicon_mit.tsv`、`data/external/frequencywords_en_zipf.tsv`）；默认词库 `data/cijie_lexicon.tsv` 保持不变。评估代码与报告保留作审计记录，详见 `docs/DECISION_v1.28.1_MIT_PROFILE_NOT_ADOPTED.md`。版本 1.28.1，算法继续冻结 CGF-1.4。

> **v1.27 历史（wordfreq 退出实验、多评分者 Bootstrap、G6/G7 主题包第二批）**：① 新增 `scripts/clean_frequency_experiment_v127.py` 与 `docs/WORDFREQ_EXIT_PLAN_v1.27.md`：用自有语料 + 本地 6 本公版小说（782,016 词次、27,791 词形，文本未入库）替换 wordfreq 做敏感性实验，覆盖 69.95%，外部 L2 AoA 从 0.4678 降到 **0.3532**，判定 **不采用**；主词库 `zipf` 未替换，wordfreq 许可仍待律师复核。② `human_study_real_analyze.py` 支持 ≥2 名评分者与 `--bootstrap` 95% CI；新增 3 评分者 × 300 条 + 45 人 × 200 词模拟演练（教师 ICC 0.8928 [0.8743, 0.9058]、重测 ICC 0.9763 [0.9549, 0.9867]；全部 `synthetic_pilot`，**非真人**）。③ G6/G7 主题包各 +40 条，核心原创内容 **8,313 条**（G6 560/3,431=16.32%、G7 560/5,129=10.92%、总 52.77%），审计 0 问题。④ **213 项测试通过**；版本 1.27.0，算法继续冻结 CGF-1.4。

> **v1.26 历史（原创语料包落地、真人工具箱演练、G6/G7 主题迷你包）**：① 新增 12 篇独立原创英文短文（1,405 词），写入 `data/own_corpus/texts/` 与 `manifest.tsv`（`ORIGINAL`）；清单审计 **12/12 合规、eligible=true**，`build_own_corpus_zipf.py` 支持按清单纳入文本。② 自有语料重建为 **68,920 词次、10,526 词形、覆盖 53.27%**；`own_corpus_gate.py` 仍 `passed=false`，**未替换** wordfreq（详见 `docs/OWN_CORPUS_ZIPF.md`）。③ 真人研究工具箱完成 AI 模拟端到端演练：同样 CSV 字段、45 人×100 词重测，真实校验/统计函数跑通，输出明确 `synthetic_pilot=true / is_real_data=false`（教师 ICC 0.9029、重测 ICC 0.9602、SEM 3.66；**非真人**，详见 `docs/HUMAN_STUDY_KIT_v1.25.md`）。④ G6/G7 学科主题迷你包各 +20 条，核心原创内容 **8,233 条**（G6 520/3,431=15.16%、G7 520/5,129=10.14%、总 52.26%），审计 0 问题。⑤ **209 项测试通过**；版本 1.26.0，算法继续冻结 CGF-1.4；诚实保留：真人研究未实施、语料规模远不足、wordfreq 许可未清零、G6/G7 仍稀疏。

> **v1.25 历史（G5 100%、G6/G7 各 500、语料清单审计、真人研究工具箱与多种子模拟）**：① 原创释义/例句从 7,240 扩至 **8,193 条**（+953）：G5 **2,773/2,773 = 100%**、G6 **500/3,431 = 14.57%**、G7 **500/5,129 = 9.75%**，G1–G5 全部 100%，总覆盖率 **52.01%**；`audit_core_content.py` 8,193 条 0 问题（详见 `docs/RELEASE_REPORT_v1.25.0.md`）。② G6/G7 达到建议区间上沿 500 条后做成本—收益评估：频率加权覆盖 G6 **70.48%**、G7 **47.90%**，剩余全量覆盖成本过高，暂以 500 条为阶段上限（详见 `docs/G6_G7_EXPANSION_EVAL_v1.25.md`）。③ 新增 `scripts/corpus_manifest_audit.py` 与 `data/own_corpus/manifest.tsv`：逐篇核验许可白名单、来源类型、SHA-256 与词数，拒绝教材/词典/试题/不明抓取；当前清单 0 篇，`eligible=false`（详见 `docs/CORPUS_PACK_PROTOCOL.md`）。④ 新增真人研究工具箱（空白六维评分表、45 人重测模板、知情同意模板、`human_study_real_analyze.py` 真实数据校验分析）与 `ai_human_study_v125.py` 5 种子稳定性复核：教师 ICC 0.930–0.948、重测 ICC 0.960–0.979，全部 `synthetic=true`（详见 `docs/HUMAN_STUDY_KIT_v1.25.md`）。⑤ 自有语料重建为 66,796 词次、10,444 词形、覆盖 8,381/15,753 = **53.20%**；`own_corpus_gate.py` 仍 `passed=false`，**未替换** wordfreq（详见 `docs/OWN_CORPUS_ZIPF.md`）。⑥ 新增 `docs/LICENSE_REVIEW_v1.25.md` 律师复核问题单；诚实保留：G6/G7 仍为稀疏覆盖、wordfreq 许可未清零、模拟非真人、软著/商标/律师复核未提交。⑦ 205 项测试通过；版本 1.25.0，算法继续冻结 CGF-1.4。

> **v1.24 历史（G5 80% 覆盖、G6/G7 各 300 条、模拟真人研究 v2 与语料门槛）**：① 原创释义/例句从 6,435 扩至 **7,240 条**（+805）：G5 2,220/2,773（**80.06%**）、G6 300/3,431（8.74%）、G7 300/5,129（5.85%），G1–G4 保持 100%，总覆盖率 **45.96%**；`audit_core_content.py` 7,240 条 0 问题（详见 `docs/RELEASE_REPORT_v1.24.0.md`）。② 新增 `scripts/ai_human_study_v124.py`：2 名 AI 模拟教师 × 300 条 × 6 维 rubric 双盲（总分 α 0.9300、ICC 0.9305，各维度 ICC 0.751–0.802）；45 人模拟班 × 200 词 4 周重测（总分 Pearson 0.9566、ICC 0.9570、SEM 7.16）；**全部 synthetic，不是真人研究**（详见 `docs/AI_STUDY_v1.24.md`）。③ 自有语料用新内容重建为 59,771 词次、9,357 词形、覆盖 7,463/15,753（47.38%）；新增 `scripts/own_corpus_gate.py`，门槛检查 `passed=false`，**未替换** wordfreq（详见 `docs/OWN_CORPUS_ZIPF.md`）。④ 诚实保留：G6/G7 仍是稀疏覆盖、自有语料规模不足、wordfreq 许可待复核、CGF-1.4 继续冻结、软著/商标/律师复核未提交。⑤ 测试全通过；版本 1.24.0。

> **v1.23 历史（G5 60% 覆盖、G6/G7 试点、影子模型与模拟真人验证）**：① 原创释义/例句从 5,424 扩至 **6,435 条**：G5 1,665/2,773（**60.04%**），新增 G6 200 条、G7 150 条学术词试点；`audit_core_content.py` 6,435 条 0 问题。② 新增 `scoring_v15.py` 与 `scripts/cgf15_shadow.py`：把 P/O 合并、M 移出总分、X 权重提高，形成 **CGF-1.5 影子分**；全库与 CGF-1.4 Spearman 0.984，但外部 L2 AoA 效标从 0.468 **降到 0.422**，因此**不切换正式算法**，CGF-1.4 继续冻结（详见 `docs/CGF_1.5_SHADOW.md`）。③ 新增 `scripts/build_own_corpus_zipf.py`：以项目原创例句、短文/对话/文档构建 53,522 词次自有语料，词库覆盖 6,662/15,753（42.29%），证明「自有语料 → zipf → `--zipf-map`」链路可用，但规模不足，**未替换**主词库 wordfreq 数值（详见 `docs/OWN_CORPUS_ZIPF.md`）。④ 新增 `scripts/ai_human_sim_v123.py`：2 名 AI 模拟教师 × 300 条双盲（α 0.5319、ICC 0.5469）、200 词 × 80 人 4 周重测（总分 ICC 0.9792）、1200 人 × 60 题 2PL（b 恢复 r 0.9844）与 MH-DIF（3/3 检出、0 假阳性）；全部标注 `synthetic`，**不是真人数据**。⑤ 新增 `docs/IP_FILING_PACK_v1.23.md`（软著素材、商标 9/41/42 类、律师复核清单，均**未提交**）。⑥ 198 项测试通过；版本 1.23.0。

> **v1.22 历史（词族口径、G4 全量原创、G5 高频、元数据补强与效度诊断）**：① 新增 `entry_structure.py`，区分 `entry_type`（base 13,200 / derived 2,324 / inflected 139 / proper_name 85 / abbreviation 5）与 `word_family_id`，重建后 **15,753 个词条归并为 13,482 个保守词族**（平均 1.168 条/族，最大 7；未识别派生词各自成族，所以这是偏保守的上限口径）；`lemma` 链接由 31 扩至 **160**。② 原创释义/例句扩至 **5,424 条**：G1 400/400、G2 292/292、G3 1,864/1,864、**G4 1,864/1,864（100%）**、G5 1,004/2,773（36.2%，新增 Zipf 高频 800 条）；`audit_core_content.py` 5,424 条 0 问题；G6/G7 仍无原创释义，诚实保留。③ 新增 `metadata_v122.py`：`register_est` 100%（Curated 49.71% 保持不变）、`opacity_est` 100%（Curated 1.98% 保持不变）、`themes` 多标签 top 5,000 非 general 39.0%；估计值带 method/confidence，不进入 CGF-1.4 校准。④ 新增 `docs/CEFR_CSE_CROSSWALK.md`（原创参考，非官方对标）、`docs/IP_AND_LICENSING_v1.22.md`、`docs/ALGORITHM_DIAGNOSTICS_v1.22.md`、`docs/CONTENT_PROVENANCE_LOG.md`；`build_lexicon.py` 新增 `--zipf-map`，可用自有语料词频替换 wordfreq 数值，降低 wordfreq 数据许可（数据含 CC BY-SA 4.0 来源）的商发风险。⑤ 诊断：六维 VIF 均 <5，但 P–O 0.849、C–X 0.822 偏高；消融显示 C（−0.333）、X（−0.207）、F（−0.120）为主力，M 无增量；原始阶段概率 ECE 0.180 → 校准 0.074；CJI vs zipf −0.666、GAI vs zipf −0.704（设计性共线）；外部 L2 AoA 仍呈 G4 14.24 > G5 14.12 的 0.12 年轻微倒挂，已披露。⑥ 195 项测试通过；AI 模拟教师盲评（350 词，3 评审）α=0.8457、ICC=0.8828、相邻命中 97.14%、与 CJI Spearman 0.9586；儿童适龄均分 4.524/适龄率 97.11%；Rasch vs CJI 0.9485（合成预验证，非真人）；版本 1.22.0。

> **v1.21 历史（词性根治、原创内容扩容、义项/短语与屈折词族）**：① 新增 `pos_review_v121.py`，追加 122 个词性修正，覆盖 `-y/-ery/-ent/-ant/-ing` 名词化与残余误标（`assembly/butterfly/jelly/scenery/sergeant/eggplant/component/prevent/represent/setting/funding/wrestling/offspring/rally/accent` 等），并接入自动标注；重建后词性覆盖 100%、空值 0，`pos_secondary` 由 72 扩至 **100**（由原创义项补全）。② 原创释义/例句扩至 **3,300 条**（+1,705）：G1 400/400、G2 292/292、G3 **1,864/1,864（100%）**全覆盖，G4 540/1,864（29.0%）、G5 204/2,773（7.4%）；`audit_core_content.py` 3,300 条 0 问题。③ 义项/短语扩展：义项 **112 条**、短语 **180 条**（`senses_v121.py` / `phrases_v121.py`）。④ 新增 `word_family.py` 屈折词族层：以规则+例外表生成名词复数、动词三单/分词/过去式、形容词比较级/最高级，不自动编造派生词。⑤ 词库 15,753 词，G1 400 / G2 292 / G3 1,864 / G4 1,864 / G5 2,773 / G6 3,431 / G7 5,129；191 项测试通过。AI 模拟教师盲评 α=0.8457、ICC=0.8828、相邻命中 97.14%；儿童适龄均分 4.524/适龄率 97.11%；Rasch vs CJI 0.9485；真实 L2 AoA 外部效标 Spearman 0.4678（95% CI 0.4277–0.5053）。**仍诚实保留**：G4 29.0%、G5 7.4%、G6–G7 仍无原创释义；register 49.71%、theme 非 general 27.47%；派生词族未自动生成；AI 验证为合成预验证，不承诺绝对零法律风险。

> **v1.20 历史（词性误标修复、原创内容与义项短语扩展）**：① 新增 `pos_review_v120.py`，修复 `-y/-ent/-ant/-ing` 形态规则造成的高频误标：`president/attorney/valley/writing/learning/content` 等改回名词，`gay` 改回形容词，`according` 改为介词，覆盖 `parent/elephant/comedy/honey/jersey/jury/ministry/penny/puppy` 等 140 余词。② 原创释义/例句扩至 **1,595 条**：新增 G3 220 条、G4 140 条与 G2 `tenant`；G1 400/400、G2 291/291 全覆盖，G3 760/1,864（40.8%），G4 140/1,859（7.5%）；`audit_core_content.py` 1,595 条 0 问题。③ 多义词与短语扩展：义项 32→**52 条**、短语 30→**80 条**（`senses_v120.py` / `phrases_v120.py`）。④ 词库 15,753 词，G1 400 / G2 291 / G3 1,864 / G4 1,859 / G5 2,758 / G6 3,448 / G7 5,133；186 项测试通过；AI 模拟教师盲评 α=0.8320、儿童适龄率 97.11%、Rasch vs CJI 0.9536，真实 L2 AoA 外部效标 Spearman 0.4677。

> **v1.19 历史（词性/安全标记/原创释义边界补齐）**：① 词性覆盖达到 **100%**：新增 `pos_g7_curated.py` 为 773 个原词性空值（G7 715 / G6 24 / G3 20 / G4 12 / G5 2）补单一主词性，深度审计 `pos_blank_count=0`；受词性影响的自动具象度覆盖由 94.82% 升至 **99.71%**。② 扩展高/中敏感词：high 新增 `champagne/holocaust/genocide/massacre/pornography/brothel/intercourse` 等，medium 新增 `cannonade/chloroform/crucifixion/cutthroat/guillotine/molest/blunderbuss/concubine/nightshade` 等；内容标记 none 15,660 / medium 50 / high 43。③ 原创释义/例句扩至 **1,234 条**（新增 G3 高频 120 词 + G1/G2 缺口 7 词）：G1 400/400、G2 290/290 全覆盖，G3 539/1,871（28.8%）；`audit_core_content.py` 1,234 条 0 问题。④ 词库 15,753 词，G1 400 / G2 290 / G3 1,871 / G4 1,870 / G5 2,743 / G6 3,448 / G7 5,131；181 项测试通过。仍诚实保留：G4–G7 原创释义近乎 0、G7 为单一主词性、register 49.71%、AI 验证为合成预验证。

> **v1.18 历史（儿童适龄、全库纠错与稳定学段）**：① 新增原创儿童语义场 `child_language.py`（CLS-1.0）：G1 400 词只从早阶核心/儿童核心中选，修正 v1.17 中颜色、家庭、食物、动作动词缺失及 `beer/attack/debt/evil` 混入的问题；G2 改为儿童主题池至多 400 词（本版 283 词），不再用通用高频词凑数，也不再兜底塞入成人词。② 新增 `pos_review_v118.py`：修复 `children/moment/awful/naive/pious/waive/lily` 等词性误标与 `-en` 结尾伪动词；补 72 个高频多词性词的 `pos_secondary` 与 31 条高置信 `lemma` 映射（`children→child`、`better→good` 等），并接入构建与深度审计。③ 重写 `maturity.py`：扩展高/中敏感词并支持屈折/派生匹配（`cigarettes/smoking/killers/deaths/guns/wars/drugs` 等），G1/G2 100% `content_flag=none`；敏感词设最低学段地板（medium→G4、high→G5），不再全部堆入 G7。④ 学段框架升级为 **GAI-1.2**：新增固定切点 L1–L7 绝对难度层（`level`）与五套累计预设 `primary_core 800 / junior_core 1800 / senior_core 3500 / cet4_core 4500 / cet6_core 6000`，新增 CLI `school-presets`；词库扩至 **15,753 词**（补 `cent/eraser/glasses/grandma/noodles/rainy/snowy/windy`）。⑤ 原创核心释义/例句扩至 **1,100 条**：G1 400/400、G2 283/283 全覆盖，其余为种子层；G2 缺词不编造释义。⑥ 重建并重跑：真实 L2 AoA 效标匹配 1,743 词，CJI Spearman 0.4666、GAI 0.4734；AI 模拟教师盲评同步重跑（明确标注 `synthetic_ai_validation`，非真人）；新增 `tests/test_v22.py`，181 项测试通过。**v1.18.1**：新增 `scripts/audit_core_content.py`（1,100 条原创内容词头/冠词/敏感词审计，0 问题）；修复 `bake/ok/beer` 三处例句；核心内容学段随词库动态同步；AI 验证新增 683 词 G1/G2 儿童适龄模拟评审（均分 4.522、适龄率 96.63%，23 词复核清单）。

> **v1.17 历史（词库深审与质量收口）**：① 词库扩至 **15,745 词**：补齐 339 个原缺失的基础/现代常用词（数字 10–90、序数、常用动词与现代生活词），并新增 94 个事实性名称与礼貌/感叹词（星期、月份、国籍/语言、国家/城市、节日、称谓、thanks/oh 等）；② 修复词形还原：补充大量不规则动词/过去分词/`lying/laid` 等，并支持规则比较级/最高级（`higher/longer/earlier/bigger`）；③ 重建 G1 全量 400 词人工复核词性层，修正 `ago/ahead/far/clean/cut/go` 等被误标为名词的问题；G1 400/400 全部拥有原创中文释义+原创英文例句，原创核心内容扩至 **678 条**；④ 新增 `pos_supplement.py` 对 132 个补词/原低置信词做显式词性核定，低置信且无词性样本清零；⑤ 音标人工校正 `cod`（/kɑd/）与 `tv`（/ˌtiˈvi/），新增 `syllable_count`/`phoneme_count` 两列，IPA 覆盖仍 100%（CMU 14,601 + Misaki 1,055 + 本项目 52）；⑥ 新增 `scripts/audit_lexicon_deep.py` 深度审计：G1 核心覆盖/词性一致、`lemma_id` 一致性、不规则词形探针、高频 5k/10k 还原覆盖率、多主重音与音标异常透明披露；⑦ 主题覆盖 4,321/15,745（27.44%），gai/cji/阶段随新词重算；170 项测试全部通过。

> **v1.16 历史（诚实边界收口：真实外部效标 + 原创内容 + 自研 G2P）**：① 新增 `external_validation.py` / CLI `external-validation`，用 Wang & Chen (2020) 中国英语学习者 L2 AoA 常模（CC BY 4.0，1,835 词）做真实人类外部效标验证：匹配 1,714 词，L2 AoA 与 CJI Spearman ≈ 0.49（95% CI 约 0.45–0.52），AoA 与熟悉度 −0.82 方向自检通过；报告明确这是**方向性外部效标验证**，不是课程效度或直接难度评分。② eSpeak/piper 已从构建链与词库数据中移除；新增 `g2p.py`，以 Misaki 词典（Apache-2.0，构建期参考）加本项目原创拼写变体/词缀/复合/例外规则重建 IPA：CMU 14,208 词、Misaki 1,054 词、本项目规则 50 词，IPA 仍 100%，eSpeak 0 词。③ G1 400/400 词全部补齐原创中文释义与原创例句（共 501 条原创核心内容），新增 `core_content_g1.py`；④ 主题扩至 **41 个**，词库主题覆盖 4,140/15,312（27.04%）；⑤ 新增 `passages.py` / CLI `make-passages`：18 篇 G1–G6 原创短文、对话与听力脚本（含理解题、词数、词库覆盖率与平均 CJI）；⑥ 新增 G1–G4 定向人工复核队列 `reports/v1.16/review_queue_g1_g4.tsv`；⑦ 文档、来源台账与许可声明同步；测试全部通过。

> **v1.15 新增（AI 模拟预验证 + 内容种子 + 数据闭环）**：框架 **CiJie-2.1** = CGF-1.4 + **GAI-1.1** + **CGM-1.1** + AI 模拟预验证层。① 新增 `ai_validation.py` / CLI `ai-validation`：用**明确标注为合成数据**的 3 位 AI 模拟教师盲评（350 词，Krippendorff α 0.84、ICC 0.89、相邻学段命中 96.6%）与 210 名 AI 模拟学生 × 42 题 Rasch 试测（收敛，难度与 CJI 排序相关 0.95）；**不是真人外部效度**，报告保留 `synthetic_ai_validation` 与 `external_validity=false`。② 新增 `lemmatize.py` 轻量词形还原（`likes/running/children/went`），文本画像不再把常见屈折当未登录；新增 `maturity.py`，medium/high 内容敏感词默认后置到较高学段。③ 新增原创种子内容 `core_content.py`（157 个高频词中文释义+原创例句）与 `senses_phrases.py`（32 条多义项 + 30 条高频短语），并导出 `data/cijie_core_content.tsv`、`data/cijie_senses_phrases.tsv`；`materials.py` 自动填入原创释义/例句并支持 `--exclude-flagged`、`--exclude-espeak`。④ 主题标签扩到 22 个并加屈折/派生/复合词启发式，覆盖从 216 词增至 2,194 词（仍非完整语义分类）。⑤ 新增 `feedback.py` / CLI `feedback-report`：把小程序匿名作答日志（`participant_id,item_id,correct`）校验、拟合 Rasch 词项难度并与 CJI 比较，不复制原始日志、拒绝疑似手机号/邮箱 ID。156 项测试通过。

> **v1.14 新增（自有版权 + 学段对齐 + 原创资料）**：整体框架升级为 **CiJie-2.0** = 冻结的核心测量层 CGF-1.4 + 新增学段对齐层 **GAI-1.0** + 学习资料生成层 **CGM-1.0**。新增 `grade_alignment.py`：按 `GAI = 100 × (0.60×CJI/100 + 0.40×(1−ease))` 与 G1–G7 原创默认配额（400/800/1100/1800/2400/3500/5312）生成可配置学段词表；新增 `l2_profile.py` 中文母语迁移负荷、`themes.py` 原创主题标签、`text_profile.py` 文本级阶段画像、`materials.py` 原创词卡/练习纸/答案页/manifest 生成与质检、`provenance.py` 来源与许可审计。**原创内容许可改为可商用的 CiJie Original Content License 1.0**（作者保留版权，允许含商业用途的使用并须署名；第三方组件另见 `docs/PROVENANCE.md`）。新增 CLI：`grade-map`、`make-materials`、`profile-text`、`license-audit`。
>
> **v1.13 新增（诚实局限再收口）**：修复 eSpeak NG 音标归一化中丢失成音节辅音/喉塞音还原的缺陷（如 *glutton* → `glˈətən`、*button* → `bˈətən`），1,104 个 eSpeak 音标全部重新生成。新增高阶词语义标注层 `semantics_extra.py`：为 312 个高阶词补齐具象度与语义不透明性，并将 curated 字段按 annotation 证据计、用 `review_status=curated_overrides_unreviewed` 透明标注；修正 X 维度把缺失 opacity 当成 0 的模型偏差，改为按已提供分项归一化。高阶检查集达标率 **99.16%**（118/119，仅 *pariah* 仍在 S4），S5/S6 占比 **94.96%**，平均 CJI 71.4；熟词僻义集 100% ≤ S3。阶段分布 S1 288 / S2 1,941 / S3 4,903 / S4 2,438 / S5 1,871 / S6 3,871；IPA 100%、词性 95.13%、语域 49.83%、具象度 95.01%、不透明性 2.04%（312 个高阶词）；133 项测试通过。
>
> **v1.12 历史（剩余局限收口）**：IPA 覆盖达到 **100%**——CMUdict 14,171 词 + 英式拼写归一化复用 CMU 37 词 + eSpeak NG 1,104 词，全部在 `ipa_source` 透明标注；词缀近似回退归零。复查并修正 `part35/36` 75 个高阶词词性误判，为 312 个高阶词补 formal/academic 语域。高阶检查集达标率 **88.24%**，S5/S6 占比 **68.07%**，熟词僻义集 100% 不超过 S3。阶段分布 S1 320 / S2 1,741 / S3 4,949 / S4 3,014 / S5 2,565 / S6 2,723；词性 95.13%、语域 49.83%、具象度 95.00%；128 项测试通过。全部词条仍为自动辅助未复核版。
>
> **v1.11 历史（P0–P2 质量收口）**：新增 `pos_extra.py` 原创词性表，低置信度词从 1,481 降至 0；新增 `part36.txt` 36 个高阶学术/文学词，词库达到 15,312 词；建立 119 词高阶检查集与 50 词熟词僻义/搭配检查集，并写入自动验收。
>
> **v1.10 历史**：针对专八/GRE 级高阶人文与抽象词补漏，新增 `data/lexicon_src/part35.txt` 276 词，词库达到 15,276 词；内部 509 个高阶人文词抽样命中率从 46% 提升到 100%。这不是官方专八词表，专八能力仍需另做题型与词义深度验证。
>
> **v1.9 新增**：词库扩充到 **15,001 词**（基础 3,036 + 增补 11,965，新增派生词与分领域学术/专业词；S6 从 663 词增至 2,760 词），复核队列保持 800 条。经评估，**15,000 词条是“英语学习基石词库”的合理目标**（约对应 7,000–9,000 个词族，覆盖 C1–C2/书面英语 98% 的核心范围；1.8 万–2 万更适合作为后续扩展包）。覆盖率：IPA 92.67%、词性 85.26%、语域 48.79%、具象度 85.17%；1,099 个词缺 IPA、1,448 个低置信度词，全部词条仍未人工复核。
>
> **v1.8 新增**：词库扩充到 **8,276 词**（3,036 基础 + 5,240 增补，新增职业、地理、科学、医学、法律、艺术、体育、军事与高阶学术词；S6 从 361 词增至 663 词），复核队列扩展到 800 条。IPA 覆盖 98.3%、词性 87.2%、语域 47.6%、具象度 87.0%，143 个词缺 IPA、732 个低置信度词，全部词条仍未人工复核。
>
> **v1.7 新增**：词库扩充到 **6,021 词**（基础 3,036 + 增补 2,985，新增日常主题词与进阶学术/科学/社会词汇；S6 从 8 词增至 361 词），复核队列扩展到 600 条。新增增补词使 IPA 覆盖 98.0%、词性 88.9%、语域 51.5%、具象度 88.5%，仍有 118 个词缺 IPA、463 个低置信度词，全部词条仍未人工复核。
>
> **v1.6 新增**：词库 v1.1 质量完善——加入原创常见词词性白名单（修正 `bed/garden/family/red/get` 等形态规则误判，词性覆盖 87.1%→100%，具象度覆盖 87.1%→99.4%），并生成 400 条优先人工复核队列 `reports/lexicon_v1/review_queue.tsv`。语域仍保守弃权、`opacity` 仍留空，全部词条仍未人工复核。
>
> **v1.5 新增**：原创轻量分级词库 v1——从自拟的 3,036 个候选词生成 `data/cijie_lexicon.tsv`（附 IPA、自动词性/语域/具象度、CGF-1.4 阶段、CJI、Monte Carlo 区间、校准阶别概率与复核状态），并新增 `python -m cijie check-graded-lexicon` 质检入口。词库为**自动辅助未复核版**（`review_status=auto_assisted_unreviewed`），不是人工词典，也不是教材同步词表；详见 [`docs/LEXICON.md`](docs/LEXICON.md)。

> **v1.4 升级要点**：阶别概率校准产品化（`score/batch --calibrate-probabilities`，默认仍保留原始 MC 概率并同时输出 `stage_probability_raw`）；新增影子结构实验（去 M 五维、P/O 合并、四维核心均与完整六维在同一冻结边界下对比，不自动改默认模型）；新增不确定性来源分解（输入测量误差 vs 权重/λ，边界翻转率单独报告）；新增分组公平性诊断（阶段/词长/词频段）；新增外部验证工具包（匿名评分表生成、预注册模板、Rasch/IRR 导入样例）；补充 `CITATION.cff` / `CONTRIBUTING.md`，110 项测试与 v1.4 诊断报告。

> **v1.3 升级要点**：用 150 词锚点经验校准代理测量可靠性（P 拼写 0.76、C 自动 0.46、X 自动 0.47，M 仍保守 0.40）；自动语域改为**保守弃权规则**（覆盖 62%、覆盖内准确率 69.9%，不再硬猜 100%）；不确定性支持传播 Bootstrap 边界；嵌套 CV 增配对 Bootstrap 与重复验证；新增维度相关/VIF/消融显著性诊断、阶段概率折外校准（Brier .393→.356、ECE .195→.080）、Rasch/DIF/BT/IRR 的蒙特卡洛自证；词表数据随包内置（异地 `cijie benchmark` 可用）；104 项测试与 v1.3 全量报告。

> 历史 v1.2：修复瓶颈项可靠性漏洞（收缩瓶颈）、嵌套交叉验证与配对 Bootstrap、每词 Monte Carlo 不确定性区间、形式/意义双轴与 `lemma/sense` 粒度、评分者一致性工具（Krippendorff α / 加权 κ / ICC(2,1)）、Rasch 标准误与拟合/分离信度、Mantel–Haenszel DIF、Bradley–Terry 置信区间、词表数据校验、固定 `wordfreq==3.1.1`、CI 基线断言与打包验证、`docs/VALIDATION_PROTOCOL.md`。

## 为什么是「六维六阶」

- **不是单看词频**：*happy* 很常见，但对初学者并不比 *rabbit* 更容易拼读和理解；*environment* 与 *ambiguous* 长度相近，难度却不在一个层面。
- **六维证据**：频率与接触度、语音负荷、正字法负荷、形态负荷、语义抽象度、句法-语用负荷。
- **证据可插拔，可靠性有折扣**：有 IPA/标注/词频就用；没有 IPA 时拼写估计的语音负荷、没有标注时的自动标注，都按较低可靠性折减有效权重，并在可用维度上重新归一化。输出「证据充分度」与「置信度」，不假装确定。
- **收缩瓶颈修正**：最吃力的维度通过「木桶项」抬高整体难度，但先按可靠性 \(s=0.5+q(d-0.5)\) 向中性点收缩，避免低可靠性代理（如自动语域）凭噪声成为瓶颈。
- **可验证、不夸大**：150 词原创锚点用于开发校准，60 词留出集在 v1.1 首次评估、v1.2 复评；提供分层 CV、嵌套 CV、Bootstrap 区间、不确定性区间与心理测量工具。外部独立评分者与真实学习者数据尚未收集，方案见验证协议。

## 六阶体系（默认 balanced 画像）

| 词阶 | 名称 | CJI 区间 | 认知特征 | 参考学段（非官方对应） |
|---|---|---|---|---|
| S1 | 萌发阶 Emergent | 0 – 29.6 | 高频、具象、口语直指 | 启蒙与小学低段 |
| S2 | 具象阶 Concrete | 29.6 – 42.2 | 生活场景、具体名词与常用形容词 | 小学中段 |
| S3 | 情境阶 Situational | 42.2 – 56.0 | 校园与日常情境、多音节词增多 | 小学高段至初一 |
| S4 | 结构阶 Structural | 56.0 – 64.8 | 派生词干活跃、需要句法结构意识 | 初中至高一 |
| S5 | 概念阶 Conceptual | 64.8 – 72.7 | 抽象概念、学术语域、低频 | 高中至大学四级 |
| S6 | 学术阶 Academic | 72.7 – 100 | 高形态负荷、高度抽象、学术书面 | 大学进阶与学术阅读 |

## 六维模型、权重与可靠性

| 维度 | 名称 | 依赖输入 | 默认权重 \(w_k\) | 测量方式 | 可靠性 \(q_k\) | 说明 |
|---|---|---|---|---|---|---|
| F | 频率与接触度 | `zipf` | 0.30 | 词频 | 1.00 | 词频越低分越高 |
| P | 语音负荷 | `ipa`（缺失时拼写估计） | 0.08 | IPA / 拼写估计 | 1.00 / 0.76 | 音节数、辅音丛、标记音素、重音后移；拼写代理经锚点 r² 校准 |
| O | 正字法负荷 | 单词拼写 | 0.10 | 拼写 | 1.00 | 长度、稀有字母、叠字母、不发音模式、标点 |
| M | 形态负荷 | 单词拼写 | 0.06 | 词缀启发式 | 0.40 | 后缀优先切分 + 词干词首合法性校验 + 不透明词保护；缺独立参照，保留保守先验 |
| C | 语义抽象度 | `concreteness` | 0.15 | 人工 / 自动标注 | 1.00 / 0.46 | 具象度 1–5 反向换算；自动可靠性由锚点 r² 校准 |
| X | 句法-语用负荷 | `pos` / `register` / `opacity` | 0.31 | 人工 / 自动标注 | 1.00 / 子字段合成 | 词性、语域、语义不透明性；自动时按已提供子字段权重合成（语域 .69×.60 / 词性 .70×.25 / 不透明性 .47×.15） |

在可用维度集合 \(\mathcal{A}\) 上，**有效权重**为 \(w_k q_k\)：

\[
A=\frac{\sum_{k\in\mathcal{A}} w_k q_k d_k}{\sum_{k\in\mathcal{A}} w_k q_k},\qquad
B=\max_{k\in\mathcal{A}}\left[0.5+q_k\,(d_k-0.5)\right],\qquad
\text{CJI}=100\cdot\left[(1-\lambda)A+\lambda B\right],\quad \lambda=0.25
\]

证据充分度 \(=\sum_{k\in\mathcal{A}} w_k q_k / \sum_k w_k\)：≥0.85 为高、≥0.55 为中、否则为低。

**附加输出**：

- `axes`：形式负荷（P/O/M）/ 意义负荷（C/X）与差值；零标注时意义轴为 `None`。
- `uncertainty`（可选 `--interval`）：Monte Carlo 误差传播，给定 `low / high / stage_probability / median_stage`；默认 2000 次、seed=42，`n_samples < 100` 报错。加 `--calibrate-probabilities` 时 `stage_probability` 为温度缩放+均匀混合校准值（锚点默认温度 2.0、均匀混合 0.15），同时保留 `stage_probability_raw` 与 `probability_model`。
- `uncertainty_decomposition`（`score --decompose-uncertainty`）：把连续 CJI 方差顺序分解为输入测量误差与权重/λ 两项；边界误差不影响连续 CJI，单独报告 bootstrap 边界下阶段翻转率。
- `lemma` / `sense`：可选回显，便于多义词按义项、词形按词元管理。

### 学习画像（专家先验，尚未经真实任务验证）

| 画像 | F | P | O | M | C | X | 冻结边界 | 适用场景 |
|---|---|---|---|---|---|---|---|---|
| balanced | 0.30 | 0.08 | 0.10 | 0.06 | 0.15 | 0.31 | 29.6 / 42.2 / 56.0 / 64.8 / 72.7 | 默认均衡 |
| receptive | 0.34 | 0.07 | 0.08 | 0.05 | 0.16 | 0.30 | 30.4 / 42.7 / 56.2 / 65.2 / 73.0 | 听读理解 |
| productive | 0.24 | 0.10 | 0.14 | 0.09 | 0.13 | 0.30 | 28.5 / 41.6 / 55.7 / 63.9 / 71.6 | 说写输出 |

不同画像的 CJI 与边界不可直接混比；画像权重是教学经验假设，用于同一画像内的排序与相对分层。

完整公式、规则边界与设计论证见 [`docs/ALGORITHM.md`](docs/ALGORITHM.md)。

## 当前实测表现（v1.69 体系）

> 以下数字来自 `reports/v1.18/*_v169.json` 与 `docs/*_v1.69.md`，可用 `scripts/rebuild_v169.py` 复现。算法自 v1.4 起冻结为 CGF-1.4，学段框架为 GAI-1.2；词频为项目自建画像 CiJie-Original-Frequency-1.4；学段预设默认策略为 v1.62 锚点优先。CAT 与学习增益均为合成模拟自检，不是真实效度证据。

### 词库与内容规模

| 项目 | 数值 |
|---|---:|
| 主词库词条 | 15,753（60 列） |
| 学段分布 | G1 400 / G2 400 / G3 1,579 / G4 1,608 / G5 2,491 / G6 3,788 / G7 5,487 |
| 标准 IPA 覆盖 | **100%**（CMUdict 14,609 / 拼写变体 37 / Misaki 1,055 / 本项目校订 52） |
| 词频来源 | 100% 自有（`own_profile` 14,743 / `own_modern_supplement` 1,010） |
| 原创核心释义/例句/中文译文 | **15,753 条**（G1–G7 全部 100%，译文 100%；v1.69 修复 11 条） |
| 义项 / 短语 / 合计 | **1,452 / 1,843 / 3,295 条**（全部含原创中文译文） |
| 用法易错提示 | **2,645 条**，覆盖 2,401 词（含中文译文；v1.69 新增 64 条） |
| 话题索引 | 9,314 行 / 8,848 词（56.17%） |
| 分级短文 | **91 篇**（G1–G7 每学段 13 篇，全部含原创中文译文与 2–4 道题） |
| 短文预教清单 | **263 行**（超学段词提示；G1–G7 篇均 7.23/5.92/2.38/2.62/1.15/0.92/0） |
| 逐条来源台账 | 15,753 / 15,753（100%） |
| 学段学习包 | **11 档 / 31,100 行**（核心与 IPA 100%，含义项 7,993 行 / 短语 5,828 行 / 用法 19,656 行） |

- **核心覆盖**：G1–G7 全部 100%，全库例句精确重复 0、每条均含词头；每条核心内容均有逐条来源台账，`synthetic=true / human_review=false`。
- **高频深度**：top500 / top1000 / top2000 / top3000 / top5000 用法覆盖为 **100% / 100% / 94.20% / 75.43% / 47.56%**（以 `content_quality_v169.json` 为准）；top2000/top3000/top5000 内容词覆盖 94.44% / 74.49% / 45.83%。
- **用法层质量**：2,645 条例句精确重复 0；词性全部为受控简写；搭配必须包含词头；学段带全部 ≥ 词头学段；`quality_audit_v169.json` 0 问题。
- **学段预设**：`primary_basic` 500、`primary_core` 800、`junior_basic` 1,600、`junior_core` 1,800、`senior_compulsory` 2,100、`senior_basic` 3,000、`senior_selective` 3,100、`senior_core` 3,500、`senior_elective` 4,200、`cet4_core` 4,500、`cet6_core` 6,000；全部达到目标、核心覆盖 100%，中位数严格递增。
- **四套原创探针**（方向性自检，非官方词表）：小学 100% / 初中 99.35% / 高中 100% / 高中进阶 100%；独立留出探针（未参与选词）：primary_core 100%、junior_core 65.0%（52/80）、senior_core 98.06%（101/103）、cet4_core/cet6_core 100%。
- **内容质量**：G1–G7 核心 100%，义项/短语例句唯一且译文唯一；v1.69 500 条分层 AI 模拟规则审校均分 4.9835、below4=0，仍是规则代理，不是真人；短文专名排除后可识别率 99.58%；复核队列 high 5 / medium 447 / low 729。

### 效度证据（含诚实边界）

| 证据 | 结果 | 说明 |
|---|---|---|
| 真实人类 L2 AoA 外部效标 | n=1,740，ρ(CJI, AoA)=**0.469**（95% CI [0.4286, 0.5033]）；ρ(GAI, AoA)=0.4758 | Wang & Chen (2020)，CC BY 4.0，仅聚合统计 |
| 真实逐词增量效度 | **不可得** | 缺少外部逐词原始表；未伪造 |
| AI 模拟教师面板增量 | R² 0.6529 → 0.6968，ΔR²=0.0439 | `synthetic=true / human_review=false`，存在循环性，不能替代真人研究 |
| 学段 CJI 均值 | G1 33.86 / G2 37.90 / G3 37.14 / G4 45.53 / G5 51.69 / G6 60.34 / G7 76.63 | G2−G3 均值差约 0.76，bootstrap 95% CI 跨 0；中位数方向正常（35.35 < 37.4） |
| GAI 后验低置信（<0.8） | 5,634 / 15,753 = 35.76% | 低置信词不宜单独用于高 stakes 分班 |
| 效度压力测试（v1.68，模拟） | 1,000 模拟学生 × 120 题；α=0.94；边际信度 0.9607；难度恢复 ρ=0.9929；区分度恢复 ρ=0.8957；DIF 注入 4/4、非注入误报 0；`calibration_gate=false` | `synthetic_demo / synthetic=true / human_data=false / real_evidence=false`；模拟数据被拒绝进入正式校准 |
| CAT 原型（v1.69，模拟） | 600×120；平均 18.185 题；RMSE 0.3457（固定 20 题 0.4067）；平均 SE 0.3392；信度 0.8789；95% CI 覆盖 0.9467；单题曝光上限 25% | `synthetic=true / real_evidence=false`；`calibration_gate.eligible=false`；仅工程自检 |
| 学习增益模拟（v1.69，模拟） | 240 人（120/120）；增益差 4.2978（95% CI 2.9301–5.5047，d=0.8104）；延时保持差 2.7716（d=0.5219） | `synthetic=true / human_data=false / real_evidence=false`；真实数据未 attest 被拒绝；不是提分证据 |
| 真实学生作答 / 教师双评 | **尚未实施** | 真人审校空白工具包见 `docs/HUMAN_REVIEW_KIT_v1.69.md`；学生试测见 `docs/PILOT_PROTOCOL_v1.69.md` |

### 算法开发期冻结实验（v1.3 / v1.4，历史基线）

以下实验在 150 词原创锚点与 60 词留出集上完成，权重与边界自 v1.4 起冻结；历史版本早期实验使用过 `wordfreq` 适配路径，v1.30 起默认已切换为自有词频画像，旧 JSON 保留在 `reports/v1.3/`、`reports/v1.4/` 供复核。

- 六维完整证据：锚点 Spearman ρ 0.967、精确命中 78.7%、相邻阶以内 99.3%；分层 5 折 CV 精确 78.0% ± 3.8%。
- 留出集复评：ρ 0.953、精确 63.3%、相邻阶以内 100%；属于同一作者体系的“伪留出集”，不是预注册盲测。
- 阶段概率校准：5 折折外 ECE 0.190 → 0.074；默认仍输出原始 MC 概率，需显式 `--calibrate-probabilities`。
- 维度诊断：P–O、C–X 相关较高；M 维度在锚点上无显著独立增量（影子实验），但默认六维模型不变。
- 统计工具自证（`simulate`，合成数据）：Rasch 难度恢复 ρ=0.970、DIF 误报 2.5%、ICC(2,1)=0.819；只验证实现，不代表真实效度。

## 快速开始

要求 Python 3.9+，**核心功能零第三方依赖**（仅标准库）。默认路径不依赖 `wordfreq`；`--use-wordfreq` 仅为历史兼容选项，需自行安装，不在默认依赖中。

```powershell
# 在仓库根目录直接运行（无需安装）
$env:PYTHONPATH = "src"

# 1) 单词语法解释（零标注基线）与不确定性区间
python -m cijie score cat
python -m cijie score ambiguous --ipa "æmˈbɪɡjuəs" --pos adj --register formal --concreteness 1 --zipf 3.57 --interval --calibrate-probabilities --decompose-uncertainty

# 2) 带完整证据打分（含画像切换、自动标注、词元/义项回显）
python -m cijie score ambiguous --auto-annotate --zipf 3.57 --profile productive
python -m cijie score record --pos noun --lemma record --sense document --interval

# 3) 锚点基准、自动模式与自动标注器评估
python -m cijie benchmark
python -m cijie benchmark --auto
python -m cijie autolabel-eval

# 4) 交叉验证 + Bootstrap；嵌套交叉验证（使用随包自有词频画像）
python -m cijie validate
python -m cijie validate --data data/holdout_lexicon.tsv
python -m cijie validate --nested --repeats 5 --bootstrap 1000

# 5) 可靠性校准 / 维度诊断 / 统计工具自检
python -m cijie calibrate-reliability
python -m cijie diagnostics
python -m cijie simulate --reps 20 --persons 80 --items 12

# 6) 学段对齐、原创学习资料、文本画像、学段预设与许可审计
python -m cijie grade-map --input data/cijie_lexicon.tsv --out data/cijie_grade_aligned.tsv --summary reports/v1.14/grade_alignment.json --json
python -m cijie make-materials --input data/cijie_lexicon.tsv --out reports/materials/G1 --band G1 --limit 12
python -m cijie profile-text examples/sample_corpus.txt --lexicon data/cijie_lexicon.tsv --known-band G3 --json
python -m cijie school-presets --input data/cijie_lexicon.tsv --out reports/school_presets
python -m cijie license-audit data/cijie_lexicon.tsv --json

# 7) 外部验证工具包、词表校验、演示与测试
python scripts/make_rating_sheets.py --input data/anchor_lexicon.tsv --out reports/external_kit --raters 3 --seed 42
python -m cijie check-lexicon data/anchor_lexicon.tsv
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv
python -m cijie demo
python -m unittest discover -s tests
python scripts/check_baseline.py
```

也可安装为命令行工具（可选）：

```powershell
pip install -e .
cijie score cat
```

## 批量给你的词库打分

输入支持 `.txt`（每行一个单词）、`.csv` 与 `.tsv`。除 `word` 外，下列列均为可选且能自动识别：`ipa, zipf, pos, register, concreteness, opacity, lemma, sense`。

```powershell
# 仅有单词的清单：零标注基线（置信度「低」，适合初筛/排序）
python -m cijie batch words.txt --out scored.csv

# 用自有合法语料生成 zipf 列，再合并进词表
python -m cijie corpus my_texts/*.txt --out freq.tsv

# 有词频但没有任何标注：自动标注器补齐（低可靠性）+ 不确定性区间
python -m cijie batch words_with_zipf.csv --out scored.csv --auto-annotate --interval --calibrate-probabilities --samples 500
```

输出在原始列后追加：

`cji, stage_code, stage_name_zh, profile, evidence_ratio, confidence, auto_annotated, cji_low, cji_high, stage_probability, stage_probability_raw, probability_model, lemma, sense, score_F, score_P, score_O, score_M, score_C, score_X, error`。其中 `cji_low / cji_high / stage_probability*` 仅在 `--interval` 时填充；启用 `--calibrate-probabilities` 时 `stage_probability` 为校准值、`stage_probability_raw` 为原始 MC 值。

**没有标注数据怎么办？**

1. 词频：默认使用词库自带的自有 `zipf`；自有文本可用 `python -m cijie corpus` 生成；`--use-wordfreq` 仅为旧工作流兼容，不建议作为默认来源。
2. 语义/语域：可批量补充 `pos / register / concreteness` 三列，或使用 `--auto-annotate`；也可只补充部分词、其余自动降级。
3. IPA：有最好；没有则由拼写规则估计，输出中 `score_P` 仍可用但可靠性按经验校准折减为 0.76。

## 分级词库（v1.62，60 列）

仓库内置一份**原创选词**的分级词库：`data/cijie_lexicon.tsv`（**15,753 词**，`src/cijie/data/` 有随包副本），字段包括 `word, ipa, ipa_source, pos, register, concreteness, opacity, zipf, zipf_source, frequency_evidence, zipf_confidence, stage_code, cji, gai, gai_margin, grade_band, topics, lemma_id, review_status` 等。

- **选词与编排**：由项目自拟候选并独立整理，未复制教材词表、词典释义、考纲或商业词库。
- **IPA**：CMUdict 14,609 词 + CMUdict 拼写变体 37 词 + Misaki 1,055 词（构建期参考，Apache-2.0）+ 本项目校订 52 词（`cijie_manual_ipa`）；无 eSpeak；覆盖 100%。按项目当前决策，暂不追求 IPA 完全自有版权。
- **词频**：`CiJie-Original-Frequency-1.4`，由 Project Gutenberg 版权到期英文文本（977 本，文本未随库分发）与 65 篇项目原创语料统计；`own_profile` 14,743 + `own_modern_supplement` 1,010；无第三方频率表。
- **标注状态**：`review_status` 为 `auto_assisted_unreviewed` 15,441 / `curated_overrides_unreviewed` 312；`pos` 覆盖 100%，但均为规则自动生成、尚未经真人复核（`human_review=false`），不是纸质词典级精校。

```powershell
# 质检（列、重复、字符、阶段、置信度、数值范围）
python -m cijie check-graded-lexicon data/cijie_lexicon.tsv --json

# 用固定随机种子复现构建（依赖见 pyproject.toml 可选组）
python scripts/build_lexicon.py --src-dir data/lexicon_src --out data/cijie_lexicon.tsv --summary reports/lexicon_v1/summary.json --samples 300 --seed 42
```

完整字段、覆盖与许可见 [`docs/LEXICON.md`](docs/LEXICON.md)、[`docs/DATA_CARD.md`](docs/DATA_CARD.md) 与 [`docs/PROVENANCE.md`](docs/PROVENANCE.md)。

## 学段学习包（v1.62）

`dist_data/cijie-1.62.0/stage_packs/` 提供 11 档学段学习包，每档包含完整 `.jsonl`（含 ipa / topics / meaning_zh / example_original / senses / phrases / usage_notes）与扁平 `.tsv`，另有 `manifest.json`。生成脚本：

```powershell
python scripts/export_stage_packs_v154.py
```

学习包是原创可配置学段预设的导出，不是官方课标词表；各档目标词量与覆盖见 [`docs/CURRICULUM_MATRIX_v1.62.md`](docs/CURRICULUM_MATRIX_v1.62.md)，选词策略见 [`docs/GRADE_ALIGNMENT.md`](docs/GRADE_ALIGNMENT.md)。

## 校准、验证与心理测量工具

```powershell
# 用自有标签重算边界（锚点应复现 [29.6, 42.2, 56.0, 64.8, 72.7]）
python -m cijie calibrate data/anchor_lexicon.tsv

# 分层 K 折交叉验证 + Bootstrap / 嵌套交叉验证
python -m cijie validate --folds 5 --bootstrap 1000 --out validation.json
python -m cijie validate --nested --bootstrap 1000 --out nested.json

# 岭回归学习维度权重（研究/对照）
python -m cijie fit-weights data/anchor_lexicon.tsv --ridge 0.1

# 对 0/1 作答矩阵拟合 Rasch 1PL（表头为词项，每行一名学习者）
python -m cijie rasch responses.csv --json

# 匿名作答日志 → Rasch/CJI 真实效度分析（需真实数据，详见 docs/REAL_VALIDATION_PLAYBOOK.md）
python scripts/real_efficacy_v155.py --input responses.csv --out reports/real_efficacy

# 独立评分者一致性（Krippendorff α / 加权 κ / ICC(2,1)）
python -m cijie irr ratings.csv --level ordinal

# 分组 DIF（第一列 group=0/1，其余列为 0/1 题项）
python -m cijie dif responses.csv

# 词表结构校验
python -m cijie check-lexicon data/holdout_lexicon.tsv --json
```

Python 库还提供：`cijie.irr`、`cijie.psychometrics`、`cijie.calibration`、`cijie.validation`、`cijie.reliability`、`cijie.diagnostics`、`cijie.simulation`、`cijie.feedback`、`cijie.estimate_uncertainty` 等，详见 [`docs/ALGORITHM.md`](docs/ALGORITHM.md)、[`docs/CALIBRATION.md`](docs/CALIBRATION.md) 与 [`docs/VALIDATION_PROTOCOL.md`](docs/VALIDATION_PROTOCOL.md)。

## 作为 Python 库使用

```python
from cijie import analyze, analyze_with_uncertainty

res = analyze(
    "ambiguous",
    ipa="æmˈbɪɡjuəs",
    zipf=3.57,
    pos="adj",
    register="formal",
    concreteness=1,
    opacity=0.3,
)
print(res["cji"], res["stage"]["name_zh"])          # 74.6 学术阶
print(res["dimensions"]["C"]["score"])              # 1.0
print(res["evidence_ratio"], res["confidence"])     # 0.964 高
print(res["aggregation"]["bottleneck_dimension"])   # C
print(res["axes"])                                  # 形式/意义负荷与差值

full = analyze_with_uncertainty(
    "cat", n_samples=1000, seed=42, calibrate_probabilities=True
)
print(full["uncertainty"]["low"], full["uncertainty"]["high"])
print(full["uncertainty"]["stage_probability"])       # 校准后各阶概率
print(full["uncertainty"]["stage_probability_raw"])   # 原始 MC 概率
```

## 仓库结构（当前主干）

```text
cijie-grading/
├── README.md                    本文件
├── LICENSE                      MIT（代码）
├── LICENSE-DOCS.md              CiJie Original Content License 1.0（原创文档/词表/数据/学习包）
├── CHANGELOG.md                 版本记录
├── CITATION.cff / .zenodo.json  引用与归档元数据
├── CONTRIBUTING.md              贡献与版权规范
├── pyproject.toml               打包与 cijie 命令行入口
├── src/cijie/
│   ├── scoring.py               六维、可靠性折减、收缩瓶颈、双轴、不确定性、聚合
│   ├── stages.py                六阶与冻结边界
│   ├── grade_alignment.py       GAI-1.2 学段对齐、G1–G7、11 档学段预设
│   ├── grade_alignment / child_language / lexicon.py  词库加载、儿童适龄池与预设
│   ├── core_content*.py         15,753 条原创核心释义/例句
│   ├── senses_*.py / phrases_*.py / senses_phrases.py  3,046 条义项/短语（v1.52–v1.54）
│   ├── usage_notes*.py          1,311 条用法易错提示（v1.52–v1.61，v1.62 全量规范化）
│   ├── curriculum_topics.py / themes.py  话题索引与主题标签
│   ├── materials.py / passages.py / study_plan.py  原创学习资料生成
│   ├── feedback.py              匿名作答日志 → Rasch 词项校准
│   ├── external_validation.py   Wang & Chen (2020) 外部效标
│   ├── g2p.py / manual_ipa.py   IPA 规则与人工校订层
│   ├── provenance.py / lexicon_review.py  来源与复核工具
│   ├── sdk.py / api_server.py   高层 SDK 与本地 HTTP API（v1.56）
│   ├── pilot.py / efficacy.py   Pilot Kit 与真实效度分析（v1.56）
│   ├── cli.py                   命令行入口（lookup / analyze / serve / pilot）
│   └── data/                    随包内置的词库、核心内容、义项/短语、用法、NOTICE
├── data/                        词库、原创核心内容、义项/短语、用法、话题、来源台账
├── scripts/                     构建、导出、审计、报告与发布脚本（v1.62 新增 *_v162.py、doc_consistency_v162.py）
├── reports/v1.18/               当前版本诊断与发布报告
├── docs/                        算法、合规、Model Card、Data Card、路线图与各版本报告
├── dist_data/cijie-1.62.0/      数据契约（8 JSONL + schema + manifest + NOTICE + stage_packs）
├── examples/                    原创示例文本与外部验证模板
├── tests/                       单元与回归测试（纯标准库；v1.62 新增 test_v62.py）
└── .github/workflows/ci.yml     GitHub Actions
```

## 版权与合规

- **算法、代码、规范、锚点词表、留出词表、分级词库选词、GAI 学段对齐、原创释义/例句/短文/对话/听力脚本、义项/短语/用法提示与学段学习包均为项目原创或由原创数据派生**；仓库不含任何教材词表/目录/课文/角色名、词典释义或考纲原文。
- **IPA**：由 CMU Pronouncing Dictionary 转写（14,609 词）+ CMUdict 拼写变体（37 词）+ 构建期参考 Misaki 发音词典（Apache-2.0，1,055 词）+ 本项目校订（52 词）；无 eSpeak。按当前项目决策，暂不追求 IPA 完全自有版权，项目不宣称 IPA 从零原创或绝对零法律风险。
- **词频**：`CiJie-Original-Frequency-1.4`，自建公版 + 原创语料画像，无 `wordfreq`，无第三方频率表。
- **外部效标**：仅保留 Wang & Chen (2020) 聚合统计与 CC BY 4.0 署名，不再分发原始数据。
- **许可分层**：代码 MIT；原创文档、词表、标注、学段配额、原创内容与学习包为 **CiJie Original Content License 1.0**（见 `LICENSE-DOCS.md`）——作者保留版权，允许含商业用途的使用并须署名；作者本人可不受限制地用于自己的小程序与商业产品。第三方组件条款见 `docs/PROVENANCE.md`。
- 你输入词表的权利状态不因使用本算法而改变；请自行确保其来源合法。详见 [`docs/COPYRIGHT.md`](docs/COPYRIGHT.md) 与 [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md)。

## 局限与诚实的边界

- **词库是规则自动生成、尚未经真人复核的层，不是精校词典**：`review_status` 15,441 词为 `auto_assisted_unreviewed`、312 词为 `curated_overrides_unreviewed`，全部 `human_review=false`；不应未经真人抽审直接作为权威词典发布。
- **原创内容覆盖全库但深度不均**：核心释义/例句/中文译文 15,753 条、G1–G7 全部 100%；义项/短语 3,146 条（全部含译文）、用法 2,135 条（1,903 词，全部含译文）、分级短文 49 篇；全库摊薄深度仍低，深度资源优先覆盖高频段与 G6/G7 学术表达；全部内容标注 `synthetic=true / human_review=false`，从未冒充真人审校。
- **真实效度证据仍有限**：真实人类 L2 AoA 外部效标 ρ=0.469（n=1,740），是方向性相关而非中国课程标准效度；真实逐词增量效度因缺少外部原始表不可得；v1.65 独立留出探针是 AI 辅助挑选、未参与选词的事后检查，`junior_core` 仅 65.0% 是真实短板；真人教师双评、学生试测与 IRT 尚未实施。AI 模拟结果一律标注 `synthetic=true / human_review=false`，不得宣传为真人研究。
- **学段预设与探针是原创可配置工具**：11 档预设与四套探针不是官方课标词表，不能对外表述为“官方覆盖率”或“同步课标”；v1.62 探针覆盖（100%/99.35%/100%/100%）是方向性自检，不是效度证明。v1.65 话题精度与语义金标准 100% 仅代表样本内 AI 模拟审计，不是全库精确率或真人双人标注。
- **模型结构局限**：P–O、C–X 相关较高；M 维度在锚点上无显著独立增量；G2–G3 均值轻微倒挂（中位数方向正常）；GAI 后验低置信 35.8%，低置信词不宜单独用于高 stakes 分班。
- **词频与语料局限**：公版文本存在时代偏差，现代补充词 1,010 个多为短文本单次出现 + 经验贝叶斯收缩（`zipf_confidence=medium`），不等同大池实测。
- **学段均值倒挂**：G2 均值 37.90 略高于 G3 37.14，bootstrap 95% CI 跨 0；中位数方向正常，未为指标好看而调分。
- **音标是机器/规则 + 人工校订混合层**：未逐词由母语者听审，不能宣称达到纸质词典精校等级。
- **不确定性区间只传播输入测量误差**（独立、正态、由可靠性近似），不包含词频领域偏差、标签体系或模型结构偏差。
- 六阶的「参考学段」只是阅读体感参考，不是任何教材或课标的官方对应。完整边界见 [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) 与 [`docs/DATA_CARD.md`](docs/DATA_CARD.md)。

## 引用

```bibtex
@software{cijie2026,
  title  = {词阶 CiJie: 六维六阶词汇难度分级算法 (CGF-1.4)},
  author = {goodfineday},
  year   = {2026},
  version = {1.62.0},
  url    = {https://github.com/goodfineday/cijie-grading}
}
```

归档 DOI 待 Zenodo 首次归档后写入 `CITATION.cff`；`CITATION.cff` 与 `.zenodo.json` 已准备好归档元数据。

## 联系与商业授权

GitHub：[@goodfineday](https://github.com/goodfineday) · 商业使用或合作请通过 GitHub Issue / 主页联系方式取得书面授权。

