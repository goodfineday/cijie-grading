# -*- coding: utf-8 -*-
"""v1.91 项目健康总览：八学段词量（含 CET-4/CET-6）、周负载、预设对齐、读本、PWA 与验证状态。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v191 import build_learning_pack_v191  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v191.json")
    build = load("learning_app_build_v191.json")
    e2e = load("pwa_e2e_v191.json")
    hg = load("history_guard_v191.json") if (R / "history_guard_v191.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v191.json")
    pack = build_learning_pack_v191()
    checks: list[dict] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:220]})

    chk("version_1_91_0", cijie.__version__ == "1.91.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    html_file = ROOT / "dist" / "cijie-learning-loop-v1.91.html"
    chk("build_matches_html", html_file.is_file() and html_file.stat().st_size == build["html_bytes"]
        and hashlib.sha256(html_file.read_bytes()).hexdigest() == build["html_sha256"], build["html_bytes"])
    chk("eight_stage_targets", [s["total_words"] for s in vol["stages"]] == [150, 240, 250, 140, 1020, 1400, 900, 1500])
    chk("cumulative_targets", [s["cumulative_words"] for s in vol["stages"]] == [150, 390, 640, 780, 1800, 3200, 4100, 5600])
    chk("core_adv_total", build["core_words_total"] == 3024 and build["advanced_words_total"] == 2576 and build["total_course_words"] == 5600)
    chk("weeks_267", build["total_weeks"] == 267 and build["core_weeks_total"] == 148 and build["advanced_weeks_total"] == 119)
    chk("weekly_loads", [s["week_words"] for s in vol["stages"]] == [10, 12, 10, 10, 20, 25, 25, 30])
    pa = vol["preset_alignment"]
    chk("alignment_primary", pa["primary_high_vs_primary_core"]["overlap_all_pct"] == 95.0 and pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0)
    chk("alignment_junior", pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0 and pa["junior_vs_junior_core"]["overlap_all_pct"] >= 85.0)
    chk("alignment_senior", pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0 and pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0)
    chk("alignment_cet4", pa["cet4_vs_cet4_core"]["overlap_all_pct"] == 100.0 and pa["cet4_vs_cet4_core"]["eligible_coverage_pct"] >= 98.0)
    chk("alignment_cet6", pa["cet6_vs_cet6_core"]["overlap_all_pct"] == 100.0 and pa["cet6_vs_cet6_core"]["eligible_coverage_pct"] >= 99.0)
    chk("cet6_nests_cet4", pa["cet6_vs_cet4_core"]["eligible_coverage_pct"] == 100.0 and pa["cet6_vs_cet4_core"]["overlap_all"] == 4163)
    chk("core_only_cumulative", [x["cumulative_words_if_core_only"] for x in vol["cumulative"]] == [100, 244, 394, 474, 1074, 1774, 2274, 3024])
    chk("track_labels", vol["track_labels"]["core"]["name_zh"] == "基础段" and vol["track_labels"]["advanced"]["name_zh"] == "提升段")
    chk("senior_milestones", any(m["cumulative_words"] == 2100 for m in vol["stages"][5]["milestones"])
        and any(m["cumulative_words"] == 3200 for m in vol["stages"][5]["milestones"]))
    chk("optional_branch", len(vol["optional_branches"]) == 1 and vol["optional_branches"][0]["additional_words"] == 665
        and vol["optional_branches"][0]["weeks"] == 27 and vol["optional_branches"][0]["target_cumulative_words"] == 3865)
    chk("preset_accounting", len(vol["preset_accounting"]) == 11 and vol["preset_accounting"][-2]["eligible_content_words"] == 4163
        and vol["preset_accounting"][-1]["eligible_content_words"] == 5651)
    chk("readers_267_flagged_0", pack["course_summary"]["weekly_reader_rows"] == 267 and pack["reader_precheck_summary"]["flagged"] == 0)
    chk("anchor_16_32", build["anchor_stories_unique"] == 16 and build["anchor_story_assignments"] == 32 and pack["anchor_story_audit_summary"]["passed"] is True)
    chk("audio_11483_zero", build["audio_manifest_rows"] == 11483 and build["bundled_audio_files"] == 0 and pack["audio_manifest_summary"]["bundled_audio_files"] == 0)
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"]["cet4"] == 44 and pack["placement"]["scoring_thresholds"]["cet6"] == 50)
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.91.0" and len(pack["pwa_contract"]["icons"]) == 2)
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v191_state_" and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True)
    chk("insights_model", pack["insights_model"]["window_days"] == 14 and pack["insights_model"]["rule_based"] is True and pack["insights_model"]["not_assessment"] is True)
    chk("e2e_18", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0, e2e.get("passed"))
    chk("history_guard", bool(hg.get("ok")), f"{hg.get('passed')}/{hg.get('total')}")
    chk("synthetic_boundary", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and "不是官方课标" in pack["boundary"])

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v191-1.0", "version": "1.91.0", "kind": "project_health_v191",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "synthetic": True, "human_review": False, "real_student_data": False,
           "summary": {
               "stage_targets": {s["stage"]: s["total_words"] for s in vol["stages"]},
               "cumulative": {s["stage"]: s["cumulative_words"] for s in vol["stages"]},
               "weekly_load": {s["stage"]: s["week_words"] for s in vol["stages"]},
               "total_weeks": 267, "readers": 267, "anchor_stories": 16, "anchor_assignments": 32,
               "audio_manifest_rows": 11483, "bundled_audio": 0,
               "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
               "pwa_cache": "cijie-pwa-v1.91.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
               "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           },
           "checks": checks}
    (R / "project_health_v191.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    table_rows = "\n".join(f"| {s['name_zh']} | {s['total_words']} | {s['weeks']} | {s['week_words']} | {s['sync_week_words']} | {s['cumulative_words']} | {s['cumulative_words_if_core_only']} |" for s in vol["stages"])
    health_md = f"""# 词阶 CiJie 项目健康报告（v1.91.0）

> 版本 `1.91.0`（2026-12-28）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标或标准化测评。

## 总览

- 健康检查：**{passed}/{len(checks)} 通过**；学习应用审计：**{audit['passed']}/{audit['total']} 通过**；真实浏览器 E2E：**{e2e['passed']}/{e2e['total']} 通过**；历史守卫：**{hg.get('passed')}/{hg.get('total')} 通过**。
- 单文件：`dist/cijie-learning-loop-v1.91.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.91/`，缓存 `cijie-pwa-v1.91.0`；单文件与 PWA 共用同一份学习包数据。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设与 v1.90 及更早冻结 HTML 均未改写。

| 学段 | 新词 | 周数 | 每周新词 | 同步周词量 | 累计 | 仅基础段累计 |
|---|---:|---:|---:|---:|---:|---:|
{table_rows}

## 课程与数据

- 八学段共 5,600 词 / 267 个加速自学周（每周 5 个学习日，10–30 分钟）；「基础段 3,024 词（148 周）+ 提升段 2,576 词（119 周）」，**学段达标 = 基础段 + 提升段**。
- **关键口径修正**：只完成基础段的累计为 100 / 244 / 394 / 474 / 1,074 / 1,774 / 2,274 / 3,024，不等于学段目标；学习应用中并列展示“仅基础段累计”与“完整累计”。
- **高中里程碑**：第 12 周末约 2,100 词（必修参考量级）、第 56 周末 3,200 词（选择性必修参考量级）；另设 **665 词 / 27 周的高中选修提高可选分支**（累计 3,865 个可入课内容词，对应约 4,200 累计预设），不插入八学段线性主路径，也不作为 CET-4 前置。
- **节奏折算**：“267 周”是每周 5 天的加速自学周，不是学校学年周；学校同步周参考为 72 / 72 / 72 / 18 / 108 / 108 / 36 / 50 周，对应每周约 2.1 / 3.3 / 3.5 / 7.8 / 9.4 / 13.0 / 25.0 / 30.0 词。
- 267 篇词境读本（预检 0 标记）；16 篇项目原创连续叙事锚定故事（八学段各 2 篇，32 次 assignment）；音频清单 11,483 行，随包音频 0。
- **54 题起点诊断**（G1–G7 42 题 + 大学四六级 12 题）：只给课程起点建议，不是标准化考试，也不是词汇量测量，不验证前置学段全部词汇；结果附前置路径累计与第 1 周补漏提示。
- 对齐：小学毕业 640（`primary_core` 直接重合 95.0%，可入课覆盖 100%）；初中 1,800（`junior_core` 可入课覆盖 100%）；高中 3,200（`senior_core` 可入课覆盖 100%，100% 落在 `senior_elective`）；CET-4 累计 4,100（`cet4_core` 直接重合 100%，可入课覆盖 98.5%）；CET-6 累计 5,600（`cet6_core` 直接重合 100%，可入课覆盖 99.1%），并 **100% 覆盖 `cet4_core` 的 4,163 个可入课内容词**（v1.90 曾为 98.8%，缺 51 词，v1.91 已修复）。
- 11 档累计预设口径换算：`cet4_core` 4,500 总词目中 4,163 个可入课内容词（337 个被功能词/专名/敏感词等规则过滤）；`cet6_core` 6,000 总词目中 5,651 个可入课内容词（349 个被过滤）；课程词表不声称覆盖官方大纲全部词目。

## 验证与边界

- 真实浏览器 E2E（桌面 Edge 无头）：18/18，覆盖 Service Worker、缓存 `cijie-pwa-v1.91.0`、PWA 状态、v1.91 状态键、旧键迁移、自动快照、恢复、损坏恢复、14 天洞察与离线回退。
- 真实 Android/iOS 手机浏览器矩阵未实测；真实学生数据 0、真人教师评分 0、人工复核 0；四维掌握度、写作反馈与 14 天洞察是规则统计，不是自动评分或测评。
- 四六级量级仅对照常见备考参考（CET-4 约 4,500、CET-6 约 5,500–6,000）；2016 年四六级大纲词表共 5,418 个词目、六级词加星，本项目未复制官方词表，`cet4_core` / `cet6_core` 为自有累计预设，不代表官方大纲覆盖率；不宣称提分或绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。
"""
    (D / "PROJECT_HEALTH_v1.91.md").write_text(health_md, encoding="utf-8", newline="\n")

    upgrade_md = f"""# 词阶 CiJie v1.91.0 升级说明（从 v1.90.0 / 更早版本）

## 一句话

v1.91 不改变八学段词量与 5,600 词总量，重点修正“学段达标口径”和词量治理：把易误解的「核心 / 进阶」改为「基础段 / 提升段」，明确“学段达标 = 基础段 + 提升段”；补齐高中必修 / 选择性必修 / 选修提高里程碑与 665 词可选分支；修复 CET-6 未完全覆盖 CET-4 词池的问题；新增学校同步周折算、起点诊断边界、五口径词量看板与四六级官方词表精确表述。不改主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设与 v1.90 及更早冻结 HTML。

## 用户能感知到的变化

1. **口径更清楚**：界面的「核心 / 进阶」统一改为「基础段 / 提升段」，每个学段、课程包和路径卡都提示“学段达标 = 基础段 + 提升段”；看板同时展示“仅基础段累计”和“完整累计”，避免把 3,024 误读为八学段目标。
2. **高中里程碑更完整**：高中路径新增第 12 周末约 2,100 词（必修参考量级）、第 56 周末 3,200 词（选择性必修参考量级）；新增 665 词 / 27 周的高中选修提高可选分支（累计 3,865 个可入课内容词，对应约 4,200 累计预设），明确不插入八学段线性主路径，也不作为 CET-4 前置。
3. **CET-6 覆盖修复**：CET-6 选词改为先从 `cet4_core` 取剩余 63 个可入课内容词，再从 `cet6_core` 取 1,437 词；CET-6 累计对 `cet4_core` 可入课池覆盖率由 98.8% 提升到 **100.0%**，同时仍保持 CET-6 累计对 `cet6_core` 的 99.1% 覆盖与 5,600 词总量不变。
4. **节奏更透明**：明确 267 周是“每周 5 天的加速自学周”，新增学校同步周参考（72 / 72 / 72 / 18 / 108 / 108 / 36 / 50 周）及对应每周词量折算（如初中约 9.4 词/周）。
5. **起点诊断边界更严谨**：原“54 题诊断定级”改称“54 题起点诊断”，明确不是标准化考试、不是词汇量测量、不验证前置学段全部词汇；每条入口路径新增前置路径累计与第 1 周补漏提示。
6. **词量看板升级**：新增五口径看板（新词 / 仅基础段累计 / 完整累计 / 同步周词量 / 学校同步周）、11 档预设总词目与可入课内容词换算、四六级官方词表口径说明。
7. **离线应用 6.1**：状态键 `cijie_learning_loop_v191_state_`，自动迁移 v1.90 及更早旧状态；PWA 缓存 `cijie-pwa-v1.91.0`。

## 升级步骤

1. 直接打开 `dist/cijie-learning-loop-v1.91.html`，或把 `dist/cijie-pwa-v1.91/` 部署到 HTTPS 静态空间后安装 PWA。
2. 旧 v1.90 本机学习记录首次打开 v1.91 时自动读取并迁移；学习记录按词卡键保存，不因口径改名或学段扩展丢失。
3. 若使用静态托管，清理旧 Service Worker 缓存或直接让新 `sw.js` 激活（会删除旧 `cijie-pwa-*` 缓存并预缓存 5 项资源）。

## 兼容性

- Python：`cijie.__version__ == "1.91.0"`；新增 `learning_loop_v191` 顶层导出，保留 v1.90 及更早 API。
- 数据契约：`dist_data/cijie-1.91.0/` 重新导出；主词库内容不变，仅版本号与 NOTICE 更新。
- 报告：v1.90 及更早报告不改写；v1.91 新报告位于 `reports/v1.18/*_v191.json`。
- 回退：直接打开 `dist/cijie-learning-loop-v1.90.html`；v1.91 状态键独立，不会覆盖 v1.90 旧键。

## 已知边界

- 全部为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分与人工复核 0。
- 仍待真人教师抽查与真实学生试点；真实手机浏览器矩阵未实测；不宣称提分或绝对零法律风险。
- 四六级官方表述：2016 年四六级大纲词表共 5,418 个词目、六级词加星；本项目未复制官方词表，`cet4_core` / `cet6_core` 为自有累计预设，不代表官方大纲覆盖率。
"""
    (D / "UPGRADE_NOTES_v1.91.md").write_text(upgrade_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 6.1 使用指南（v1.91.0）

## 怎么开始

1. 打开 `dist/cijie-learning-loop-v1.91.html`（单文件离线），或按 `dist/cijie-pwa-v1.91/安装说明.txt` 部署/安装 PWA。
2. 在顶部选择学段与「基础段 / 提升段」包。八个学段：小学低 150 词、小学中 240 词、小学高 250 词、小初衔接 140 词、初中 1,020 词、高中 1,400 词、大学四级 900 词、大学六级 1,500 词，共 5,600 词 / 267 个加速自学周。**学段达标 = 基础段 + 提升段**，只完成基础段不等于达到学段目标。
3. 每周先读「词境读本」（每周目标词的原创语境句，按 5 天分组），再做认读/听辨/拼写/运用练习；每周另有句型、句内填空与输出任务。
4. 每天 10–30 分钟：小学 10–15 分钟、衔接 15 分钟、初中 20 分钟、高中 25 分钟、大学四级 25 分钟、大学六级 30 分钟。
5. 学习记录保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）；换设备请用「导出本机学习记录 JSON / 导入学习记录」。
6. 先做「54 题起点诊断」获取起点建议（不是标准化考试、不是词汇量测量、不验证前置学段全部词汇）；直接进入高学段的用户，请按提示用第 1 周复习前置高频词或由教师补漏。

## 词量口径

- 累计：小学毕业 640 → 小初衔接 780 → 初中 1,800 → 高中 3,200 → 大学四级 4,100 → 大学六级 5,600 词。
- 高中里程碑：必修参考约 2,100 词（第 12 周末）；选择性必修参考 3,200 词（第 56 周末）；选修提高约 4,000–4,200 词，项目提供 665 词 / 27 周可选分支（累计 3,865 个可入课内容词，对应约 4,200 预设），不插入八学段线性主路径，也不作为 CET-4 前置。
- 课标与四六级量级对照（仅参考）：小学二级 500–800；初中三级/三级+ 1,600–2,000；高中选择性必修 3,000–3,200；四级常见备考约 4,500；六级常见备考约 5,500–6,000。2016 年四六级大纲词表共 5,418 个词目、六级词加星；本项目未复制官方词表，`cet4_core` / `cet6_core` 为自有累计预设，不代表官方大纲覆盖率。
- 267 周是每周 5 天的加速自学周，不是学校学年周；学校同步周参考为 72 / 72 / 72 / 18 / 108 / 108 / 36 / 50 周。
- 应用内「二·补：学段词量口径面板」可查看新词、仅基础段累计、完整累计、同步周词量、预设对齐度与过滤口径。

## 边界

- 项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分 0、随包音频 0。
- 不是官方课标、不是教材配套、不是标准化测评；不宣称提分或绝对零法律风险。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.91.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v191: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())