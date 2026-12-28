# 词阶 CiJie v1.87 语义质检、锚定故事审计与证据边界

- 版本 1.87.0；`synthetic=true / human_review=false / real_student_data=false / calibrated=false`。
- 本文件只报告规则检查与 AI 模拟评审，不代表真人复核，也不代表真实效度。

## 一、3,200 张课程卡规则预审

- 覆盖：六学段核心包 1,800 词 + 进阶包 1,400 词 = 3200 张卡；`flagged_cards=0`，问题码 `{}`。
- 规则召回能力有限，真人复核仍为 0；不得把规则通过当作人工质检完成。

## 二、128 篇词境读本 + 12 篇锚定故事审计

- 读本 128 行；目标词覆盖均值 1.0（最低 1.0），词形还原后已知词覆盖 0.996（最低 0.983），平均 175.6 词。
- 锚定故事 12 篇（六学段各 2 篇）；平均 123.8 词，已知词覆盖均值 0.995（最低 0.971），`flagged=0`，`passed=True`。
- 词境读本由本周 25 个目标词原创例句组成；锚定故事是 12 篇连续叙事短文（AI 辅助原创），两者文体不同，且不等同 128 周连续故事全覆盖。

## 三、AI 模拟评审团与校准

- 3,200 卡处置：`{"accept_ai_simulated": 3167, "revise_hint": 33}`；reviewer_type=`ai_simulated_panel_rules_v185`。
- 33 条 revise_hint 经规则校准为 26 条 likely_false_positive（多为子串/短释义阈值误报）与 7 条 needs_human_spotcheck；详见 `review_calibration_v187.json`，不冒充人工复核。

## 四、音频权属

- 清单 6,540 行（单词 3,200 + 例句 3,200 + 读本 128 + 锚定故事 12）；随包音频 0 个，全部 `pending_own_recording_or_buyout_license`。
- 应用只调用设备本地 speechSynthesis，不下载任何音频；稳定音质仍需原创录音或书面买断许可。

## 五、边界

- 真实学生数据 0、真人教师评分 0、人工复核 0；不宣称提分、不宣称绝对零法律风险。
- IPA 按用户意见暂不作为完全自有版权阻塞项。
