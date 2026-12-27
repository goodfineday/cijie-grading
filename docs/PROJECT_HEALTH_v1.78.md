# 词阶 CiJie 项目健康总览（v1.78）

> 版本 1.78.0；算法冻结 CGF-1.4 / CiJie-2.2；主词库 15,753 词；证据级别 `synthetic_ai_assisted`，`human_reviewed=False`，`calibrated=False`，`real_student_data=False`。

| 维度 | 状态 |
|---|---|
| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 |
| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；核心/译文/用法/词义题/完形题均 300/300 |
| A 级深度口径 | 基础完整 `depth_basic_complete=300`（至少义项或短语之一）；双层完整 `depth_both_complete=242`（80.67%）；缺义项 28 / 缺短语 30 / 两层都缺 0 |
| 离线学习应用 | `dist/cijie-learning-loop-v1.78.html`，496,809 字节；SHA-256 `ee27af897b73b38af26674c0eefb09284b7eb724922b54e2ca506ca0969fc9de`；无网络、无第三方资源、0 内嵌音频 |
| 学习闭环审计 | passed=True，[{'name': 'pack_counts', 'ok': True, 'detail': 'cards=300 diag=12 passages=6'}, {'name': 'unique_words', 'ok': True, 'detail': 'unique card words'}, {'name': 'pos_balance', 'ok': True, 'detail': "{'adj': 70, 'noun': 140, 'verb': 90}"}, {'name': 'core_fields_100pct', 'ok': True, 'detail': 'every card has zh/ex/ex_zh/ipa/usage'}, {'name': 'depth_basic_100pct', 'ok': True, 'detail': 'every card has >=1 sense/phrase and both quizzes'}, {'name': 'depth_both_reported', 'ok': True, 'detail': 'basic=300 both=242'}, {'name': 'quiz_options_valid', 'ok': True, 'detail': 'bad=[]'}, {'name': 'diagnostic_valid', 'ok': True, 'detail': 'bad=[]'}, {'name': 'diagnostic_balanced', 'ok': True, 'detail': "['G2', 'G3', 'G4']"}, {'name': 'passages_decodable', 'ok': True, 'detail': "n=6 bands=['G3', 'G4']"}, {'name': 'html_exists_and_size', 'ok': True, 'detail': 'bytes=496809'}, {'name': 'html_offline_no_external_urls', 'ok': True, 'detail': 'urls=[] placeholder=False'}, {'name': 'html_no_external_resources', 'ok': True, 'detail': 'refs=[]'}, {'name': 'html_has_honesty_markers', 'ok': True, 'detail': 'honesty markers present'}, {'name': 'embedded_json_matches', 'ok': True, 'detail': 'HTML embedded JSON matches build pack'}, {'name': 'javascript_syntax_node_check', 'ok': True, 'detail': 'node --check ok'}, {'name': 'audio_script_only_no_bundled_audio', 'ok': True, 'detail': 'audio_script_rows=300 bundled_mp3=0'}] 项检查，issues=[]，JS 语法检查通过=True |
| 分级阅读 | 6 篇 G3/G4 短文，全部 own-band 可解码性 ≥95%；G1/G2 的 31 篇低可解码修复队列仍未改写 |
| 原创音频 | 300 行录音脚本 / 0 个随包音频；本地朗读仅调用系统 speechSynthesis |
| 真人试点工具包 | status=`awaiting_human_data`；A 卷 20 题 / B 卷 20 题；词重叠 0；0 条真人数据 |
| 合成流程走查 | 12 个虚构画像、8,865 次模拟交互、0 空白天；仅为软件压力测试，不是学习效果证据 |
| 真人证据边界 | 真人教师评分 0 / 真实学生数据 0 / 伦理审批未办；`calibration_gate.eligible=false`；11 档预设不是官方课标 |
| 法律与权属边界 | IPA 暂不作为阻塞项；律师意见、软著、商标、时间戳/DOI 未办；不宣称绝对零法律风险 |

全部 AI 辅助内容与模拟审校仍为 `synthetic=true / human_review=false`；空白试点表不冒充真人数据。
