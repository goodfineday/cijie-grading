# 词阶 CiJie v1.48.0 发布报告

- 发布日期：2026-12-25
- 版本：1.48.0（算法 CGF-1.4 / GAI-1.2 / 词频 CiJie-Original-Frequency-1.4）
- 主题：重复例句清零、G6/G7 原创核心再扩充（12,507 条）、内部重复度与覆盖台账刷新

## 核心结果

| 指标 | v1.47.0 | v1.48.0 |
|---|---:|---:|
| 词库词数 | 15,753 | 15,753 |
| 原创核心释义/例句 | 12,057 | **12,507**（+450：G6 +150 / G7 +300） |
| 核心唯一例句 | 12,051 | **12,507**（重复 0） |
| 全库精确重复例句（核心+义项/短语） | 20 | **0** |
| 义项 / 短语 / 合计 | 1,071 / 1,294 / 2,365 | 1,071 / 1,294 / 2,365 |
| G6 核心覆盖 | 79.17% | **83.14%**（3,145/3,783） |
| G7 核心覆盖 | 47.00% | **52.47%**（2,879/5,487） |
| G1–G5 核心覆盖 | 100% | 100% |
| G1–G7 词频前 1,750 覆盖 | 100% | **100%** |
| G6 / G7 词频前 2,000 覆盖 | 98.65% / 99.70% | **99.00% / 99.70%** |
| 内部 8-gram 重复实例占比 | 0.41% | **0.21%** |
| 四套探针核心缺失 | 0 | 0 |
| 来源核验 | 8/8 PASS | 8/8 PASS |

## 审计与测试

- `audit_core_content.py`：12,507 条，0 问题，`ok=true`。
- `ai_editorial_review_v133.py`：核心 12,507 条 0 问题；义项/短语 2,365 条 0 问题（synthetic / human_review=false，非真人）。
- `verify_provenance_v133.py`：8/8 PASS；默认词频 `own_profile 14,743 / own_modern_supplement 1,010`；IPA `cmudict_ipa 14,494 / misaki_lexicon_ipa 1,055 / cijie_manual_ipa 204`；无 wordfreq runtime import。
- `content_quality_audit_v148.py`：核心词学段与词库不一致 0 条；义项 ID 重复 0 条；短语文本重复 0 条；全库精确重复例句 0 条；内部 8-gram 重复实例占比 0.21%。
- `curriculum_alignment_v148.py`：`ok=true`；11 档预设核心覆盖全部 100%；四套原创探针覆盖保持小学 100% / 初中 57.52% / 高中 77.83% / 高中进阶 54.98%。
- 单元测试：**329 tests OK（skipped=2）**（含新增 `tests/test_v49.py`）。
- wheel venv 冒烟：`1.48.0 12507 1071 1294 55.4`（全新虚拟环境安装 `.whl` 后导入验证）。
- 数据契约：`dist_data/cijie-1.48.0/`（lexicon 15,753 / lexicon_clean 15,753 / core_content 12,507 / senses_phrases 2,365 / word_topics 6,595 / words_tagged 6,333）。

## 产物

- `dist/cijie_grading-1.48.0-py3-none-any.whl`
- `dist/cijie_grading-1.48.0.tar.gz`
- `dist/cijie-1.48.0-data-contract.zip`

## 版权与诚实边界

- 未使用 wordfreq，也未引入任何新的第三方词频、词典或词表；新增 450 条核心内容均为独立撰写。
- 主词库标准 IPA 100%（CMUdict 14,494 / Misaki 1,055 / 手工校订 204）；本轮按要求暂不追求 IPA 完全自有版权，项目不宣称“完全从零原创 IPA”或绝对零法律风险。
- G6/G7 整体核心仍未 100%，剩余以低频/高阶词为主；8-gram 仅为内部重复检查，不等同外部查重；探针与 AI 复审为方向性自检/模拟，不是官方课标词表或真人研究。