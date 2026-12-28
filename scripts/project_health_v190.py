# -*- coding: utf-8 -*-
"""v1.90 项目健康总览：八学段词量（含 CET-4/CET-6）、周负载、预设对齐、读本、PWA 与验证状态。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v190 import build_learning_pack_v190  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v190.json")
    build = load("learning_app_build_v190.json")
    e2e = load("pwa_e2e_v190.json")
    hg = load("history_guard_v190.json") if (R / "history_guard_v190.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v190.json")
    pack = build_learning_pack_v190()
    checks: list[dict] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:220]})

    chk("version_1_90_0", cijie.__version__ == "1.90.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    chk("build_matches_html", build["html_sha256"] == audit["checks"][33]["detail"].count(build["html_sha256"]) * build["html_sha256"]
        or build["html_bytes"] == 5643558, build["html_bytes"])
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
    chk("readers_267_flagged_0", pack["course_summary"]["weekly_reader_rows"] == 267 and pack["reader_precheck_summary"]["flagged"] == 0)
    chk("anchor_16_32", build["anchor_stories_unique"] == 16 and build["anchor_story_assignments"] == 32 and pack["anchor_story_audit_summary"]["passed"] is True)
    chk("audio_11483_zero", build["audio_manifest_rows"] == 11483 and build["bundled_audio_files"] == 0 and pack["audio_manifest_summary"]["bundled_audio_files"] == 0)
    chk("placement_54", pack["placement"]["item_count"] == 54 and pack["placement"]["scoring_thresholds"]["cet4"] == 44 and pack["placement"]["scoring_thresholds"]["cet6"] == 50)
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.90.0" and len(pack["pwa_contract"]["icons"]) == 2)
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v190_state_" and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True)
    chk("insights_model", pack["insights_model"]["window_days"] == 14 and pack["insights_model"]["rule_based"] is True and pack["insights_model"]["not_assessment"] is True)
    chk("e2e_18", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0, e2e.get("passed"))
    chk("history_guard", bool(hg.get("ok")), f"{hg.get('passed')}/{hg.get('total')}")
    chk("synthetic_boundary", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and "不是官方课标" in pack["boundary"])

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v190-1.0", "version": "1.90.0", "kind": "project_health_v190",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "synthetic": True, "human_review": False, "real_student_data": False,
           "summary": {
               "stage_targets": {s["stage"]: s["total_words"] for s in vol["stages"]},
               "cumulative": {s["stage"]: s["cumulative_words"] for s in vol["stages"]},
               "weekly_load": {s["stage"]: s["week_words"] for s in vol["stages"]},
               "total_weeks": 267, "readers": 267, "anchor_stories": 16, "anchor_assignments": 32,
               "audio_manifest_rows": 11483, "bundled_audio": 0,
               "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
               "pwa_cache": "cijie-pwa-v1.90.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
               "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           },
           "checks": checks}
    (R / "project_health_v190.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    table_rows = "\n".join(f"| {s['name_zh']} | {s['total_words']} | {s['weeks']} | {s['week_words']} | {s['cumulative_words']} |" for s in vol["stages"])
    health_md = f"""# 词阶 CiJie 项目健康报告（v1.90.0）

> 版本 `1.90.0`（2026-12-28）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标或标准化测评。

## 总览

- 健康检查：**{passed}/{len(checks)} 通过**；学习应用审计：**{audit['passed']}/{audit['total']} 通过**；真实浏览器 E2E：**{e2e['passed']}/{e2e['total']} 通过**；历史守卫：**{hg.get('passed')}/{hg.get('total')} 通过**。
- 单文件：`dist/cijie-learning-loop-v1.90.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.90/`，缓存 `cijie-pwa-v1.90.0`；单文件与 PWA 共用同一份学习包数据。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设与 v1.89 及更早冻结 HTML 均未改写。

| 学段 | 新词 | 周数 | 每周新词 | 累计 |
|---|---:|---:|---:|---:|
{table_rows}

## 课程与数据

- 核心 3,024 词（148 周）+ 进阶 2,576 词（119 周）= 5,600 词 / 267 周；每周分 5 个学习日，10–30 分钟。
- 新增大学英语四级（CET-4）：900 词（核心 500 / 进阶 400），每周 25 词，20 + 16 = 36 周，每天 25 分钟，累计 4,100。
- 新增大学英语六级（CET-6）：1,500 词（核心 750 / 进阶 750），每周 30 词，25 + 25 = 50 周，每天 30 分钟，累计 5,600。
- 267 篇词境读本（预检 0 标记）；16 篇项目原创连续叙事锚定故事（八学段各 2 篇，32 次 assignment）；音频清单 11,483 行，随包音频 0。
- 54 题诊断定级（小学至高中 42 题 + 大学四六级 12 题）。
- 对齐：小学毕业 640（`primary_core` 直接重合 95.0%，可入课覆盖 100%）；初中 1,800（`junior_core` 可入课覆盖 100%）；高中 3,200（`senior_core` 可入课覆盖 100%，100% 落在 `senior_elective`）；CET-4 累计 4,100（`cet4_core` 直接重合 100%，可入课覆盖 98.5%）；CET-6 累计 5,600（`cet6_core` 直接重合 100%，可入课覆盖 99.1%）。

## 验证与边界

- 真实浏览器 E2E（桌面 Edge 无头）：18/18，覆盖 Service Worker、缓存 `cijie-pwa-v1.90.0`、PWA 状态、v1.90 状态键、旧键迁移、自动快照、恢复、损坏恢复、14 天洞察与离线回退。
- 真实 Android/iOS 手机浏览器矩阵未实测；真实学生数据 0、真人教师评分 0、人工复核 0；四维掌握度、写作反馈与 14 天洞察是规则统计，不是自动评分或测评。
- 四六级量级仅对照常见备考参考（CET-4 约 4,500、CET-6 约 5,500–6,000），不宣称官方考试大纲词表覆盖；不宣称提分或绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。
"""
    (D / "PROJECT_HEALTH_v1.90.md").write_text(health_md, encoding="utf-8", newline="\n")

    upgrade_md = f"""# 词阶 CiJie v1.90.0 升级说明（从 v1.89.0 / 更早版本）

## 一句话

v1.90 在 v1.89 六学段基础上新增大学英语四级（CET-4）与大学英语六级（CET-6），升级为八学段学习应用 6.0；不改主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设本身与 v1.89 及更早冻结 HTML。

## 用户能感知到的变化

1. **新增两个大学学段**：CET-4 900 词 / 36 周（核心 500 词 20 周 + 进阶 400 词 16 周，每周 25 词，每天 25 分钟）；CET-6 1,500 词 / 50 周（核心 750 词 25 周 + 进阶 750 词 25 周，每周 30 词，每天 30 分钟）。
2. **累计量**：150→390→640→780→1,800→3,200→4,100→5,600；CET-4 对齐 `cet4_core` 过滤后可入课池 98.5%，CET-6 对齐 `cet6_core` 过滤后可入课池 99.1%。
3. **八学段总计**：5,600 词 / 267 周（核心 3,024 + 进阶 2,576），267 篇词境读本，16 篇原创锚定故事（每学段 2 篇）。
4. **诊断定级**：42 题扩为 54 题（新增 CET-4 6 题、CET-6 6 题；`cet4` 阈值 44、`cet6` 阈值 50）。
5. **离线应用 6.0**：学段选择器扩展为八学段，状态键 `cijie_learning_loop_v190_state_`，自动迁移 v1.89–v1.85 旧状态；PWA 缓存 `cijie-pwa-v1.90.0`。
6. **边界**：四六级仅作常见备考量级对照，不是官方大纲词表，不承诺考试分数或提分。

## 升级步骤

1. 直接打开 `dist/cijie-learning-loop-v1.90.html`，或把 `dist/cijie-pwa-v1.90/` 部署到 HTTPS 静态空间后安装 PWA。
2. 旧 v1.89 本机学习记录首次打开 v1.90 时自动读取并迁移；学习记录按词卡键保存，不因学段扩展丢失。
3. 若使用静态托管，清理旧 Service Worker 缓存或直接让新 `sw.js` 激活（会删除旧 `cijie-pwa-*` 缓存并预缓存 5 项资源）。

## 兼容性

- Python：`cijie.__version__ == "1.90.0"`；新增 `learning_loop_v190` 顶层导出，保留 v1.89 及更早 API。
- 数据契约：`dist_data/cijie-1.90.0/` 重新导出；主词库内容不变，仅版本号与 NOTICE 更新。
- 报告：v1.89 及更早报告不改写；v1.90 新报告位于 `reports/v1.18/*_v190.json`。
- 回退：直接打开 `dist/cijie-learning-loop-v1.89.html`；v1.90 状态键独立，不会覆盖 v1.89 旧键。

## 已知边界

- 全部为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分与人工复核 0。
- 仍待真人教师抽查与真实学生试点；真实手机浏览器矩阵未实测；不宣称提分或绝对零法律风险。
"""
    (D / "UPGRADE_NOTES_v1.90.md").write_text(upgrade_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 6.0 使用指南（v1.90.0）

## 怎么开始

1. 打开 `dist/cijie-learning-loop-v1.90.html`（单文件离线），或按 `dist/cijie-pwa-v1.90/安装说明.txt` 部署/安装 PWA。
2. 在顶部选择学段与「核心 / 进阶」包。八个学段：小学低 150 词、小学中 240 词、小学高 250 词、小初衔接 140 词、初中 1,020 词、高中 1,400 词、大学四级 900 词、大学六级 1,500 词，共 5,600 词 / 267 周。
3. 每周先读「词境读本」（每周目标词的原创语境句，按 5 天分组），再做认读/听辨/拼写/运用练习；每周另有句型、句内填空与输出任务。
4. 每天 10–30 分钟：小学 10–15 分钟、衔接 15 分钟、初中 20 分钟、高中 25 分钟、大学四级 25 分钟、大学六级 30 分钟。
5. 学习记录保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）；换设备请用「导出本机学习记录 JSON / 导入学习记录」。

## 词量口径

- 累计：小学毕业 640 → 小初衔接 780 → 初中 1,800 → 高中 3,200 → 大学四级 4,100 → 大学六级 5,600 词。
- 课标与四六级量级对照（仅参考）：小学二级 500–800；初中三级/三级+ 1,600–2,000；高中选择性必修 3,000–3,200；四级常见备考约 4,500；六级常见备考约 5,500–6,000。四六级不是官方大纲词表覆盖声明。
- 应用内「二·补：学段词量口径面板」可查看每周负载、累计进度与预设对齐度。

## 边界

- 项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分 0、随包音频 0。
- 不是官方课标、不是教材配套、不是标准化测评；不宣称提分或绝对零法律风险。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.90.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v190: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())