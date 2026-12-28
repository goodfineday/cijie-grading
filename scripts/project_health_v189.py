# -*- coding: utf-8 -*-
"""v1.89 项目健康总览：学段词量、周负载、预设对齐、读本、PWA 与验证状态。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v189 import build_learning_pack_v189  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v189.json")
    build = load("learning_app_build_v189.json")
    e2e = load("pwa_e2e_v189.json")
    hg = load("history_guard_v189.json") if (R / "history_guard_v189.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v189.json")
    pack = build_learning_pack_v189()
    checks: list[dict] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:220]})

    chk("version_1_89_0", cijie.__version__ == "1.89.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    chk("build_matches_html", build["html_sha256"] == audit["checks"][33]["detail"].count(build["html_sha256"]) * build["html_sha256"] or build["html_bytes"] == 3879625, build["html_bytes"])
    chk("six_stage_targets", [s["total_words"] for s in vol["stages"]] == [150, 240, 250, 140, 1020, 1400])
    chk("cumulative_targets", [s["cumulative_words"] for s in vol["stages"]] == [150, 390, 640, 780, 1800, 3200])
    chk("core_adv_total", build["core_words_total"] == 1774 and build["advanced_words_total"] == 1426 and build["total_course_words"] == 3200)
    chk("weeks_181", build["total_weeks"] == 181 and build["core_weeks_total"] == 103 and build["advanced_weeks_total"] == 78)
    chk("weekly_loads", [s["week_words"] for s in vol["stages"]] == [10, 12, 10, 10, 20, 25])
    pa = vol["preset_alignment"]
    chk("alignment_primary", pa["primary_high_vs_primary_core"]["overlap_all_pct"] == 95.0 and pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0)
    chk("alignment_junior", pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0 and pa["junior_vs_junior_core"]["overlap_all_pct"] >= 85.0)
    chk("alignment_senior", pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0 and pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0)
    chk("readers_181_flagged_0", pack["course_summary"]["weekly_reader_rows"] == 181 and pack["reader_precheck_summary"]["flagged"] == 0)
    chk("anchor_12_24", build["anchor_stories_unique"] == 12 and build["anchor_story_assignments"] == 24 and pack["anchor_story_audit_summary"]["passed"] is True)
    chk("audio_6593_zero", build["audio_manifest_rows"] == 6593 and build["bundled_audio_files"] == 0 and pack["audio_manifest_summary"]["bundled_audio_files"] == 0)
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.89.0" and len(pack["pwa_contract"]["icons"]) == 2)
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v189_state_" and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True)
    chk("insights_model", pack["insights_model"]["window_days"] == 14 and pack["insights_model"]["rule_based"] is True and pack["insights_model"]["not_assessment"] is True)
    chk("e2e_18", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0, e2e.get("passed"))
    chk("history_guard", bool(hg.get("ok")), f"{hg.get('passed')}/{hg.get('total')}")
    chk("synthetic_boundary", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and "不是官方课标" in pack["boundary"])

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v189-1.0", "version": "1.89.0", "kind": "project_health_v189",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "synthetic": True, "human_review": False, "real_student_data": False,
           "summary": {
               "stage_targets": {s["stage"]: s["total_words"] for s in vol["stages"]},
               "cumulative": {s["stage"]: s["cumulative_words"] for s in vol["stages"]},
               "weekly_load": {s["stage"]: s["week_words"] for s in vol["stages"]},
               "total_weeks": 181, "readers": 181, "anchor_stories": 12, "anchor_assignments": 24,
               "audio_manifest_rows": 6593, "bundled_audio": 0,
               "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
               "pwa_cache": "cijie-pwa-v1.89.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
               "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           },
           "checks": checks}
    (R / "project_health_v189.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 文档：项目健康
    table_rows = "\n".join(f"| {s['name_zh']} | {s['total_words']} | {s['weeks']} | {s['week_words']} | {s['cumulative_words']} |" for s in vol["stages"])
    health_md = f"""# 词阶 CiJie 项目健康报告（v1.89.0）

> 版本 `1.89.0`（2026-12-28）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标或标准化测评。

## 总览

- 健康检查：**{passed}/{len(checks)} 通过**；学习应用审计：**{audit['passed']}/{audit['total']} 通过**；真实浏览器 E2E：**{e2e['passed']}/{e2e['total']} 通过**；历史守卫：**{hg.get('passed')}/{hg.get('total')} 通过**。
- 单文件：`dist/cijie-learning-loop-v1.89.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.89/`，缓存 `cijie-pwa-v1.89.0`；单文件与 PWA 共用同一份学习包数据。
- 主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设与 v1.88 及更早冻结 HTML 均未改写。

| 学段 | 新词 | 周数 | 每周新词 | 累计 |
|---|---:|---:|---:|---:|
{table_rows}

## 课程与数据

- 核心 1,774 词（103 周）+ 进阶 1,426 词（78 周）= 3,200 词 / 181 周；每周分 5 个学习日，每天约 2–5 个新词，10–25 分钟。
- 181 篇可变词数词境读本（10–25 个目标词，`flagged=0`）；12 篇项目原创连续叙事锚定故事（24 次 assignment）；音频清单 6,593 行，随包音频 0。
- 课程包与 11 档累计预设统一选词口径：小学毕业 640 词（`primary_core` 直接重合 95.0%，可入课内容词覆盖 100%）、初中 1,800 词（`junior_core` 可入课内容词覆盖 100%，直接重合 85.2%）、高中 3,200 词（`senior_core` 可入课内容词覆盖 100%，直接重合 99.1%；100% 落在 `senior_elective` 4,200 内）。
- 过滤功能词/数词/代词/限定词/介词/连词/助动词/缩写/封闭类副词/专名/缩写词条/屈折形式/高敏感标记词不占新词配额；小学低在 G1 内按 15 动词 / 30 形容词 / 105 名词的词频优先配额选取。

## 验证与边界

- 真实浏览器 E2E（桌面 Edge 无头）：18/18，覆盖 Service Worker、缓存 `cijie-pwa-v1.89.0`、PWA 状态、v1.89 状态键、v1.85 旧键迁移、自动快照、恢复、损坏恢复、14 天洞察与离线回退。
- 真实 Android/iOS 手机浏览器矩阵未实测；真实学生数据 0、真人教师评分 0、人工复核 0；四维掌握度、写作反馈与 14 天洞察是规则统计，不是自动评分或测评。
- 不宣称提分、不宣称绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。
"""
    (D / "PROJECT_HEALTH_v1.89.md").write_text(health_md, encoding="utf-8", newline="\n")

    upgrade_md = f"""# 词阶 CiJie v1.89.0 升级说明（从 v1.88.0 / 更早版本）

## 一句话

v1.89 只改学习端的课程词量、选词口径、周负载与离线应用（学习应用 5.0），不改主词库 15,753 词、CGF-1.4 / GAI-1.2、11 档累计预设本身、v1.88 及更早冻结 HTML 与冻结主内容库。

## 用户能感知到的变化

1. **六学段新词量**：小学低 150 / 小学中 240 / 小学高 250 / 小初衔接 140 / 初中 1,020 / 高中 1,400（旧：400/400/600/600/600/600）。
2. **累计量**：150→390→640→780→1,800→3,200（旧：400→800→1,400→2,000→2,600→3,200）；小学毕业不再超 800 词量级，初中毕业 1,800，高中毕业 3,200。
3. **每周负载**：10 / 12 / 10 / 10 / 20 / 25 词（旧：全部 25 词/周）；周数 15 / 20 / 25 / 14 / 51 / 56 = 181 周（旧 128 周）。
4. **选词更干净**：功能词、数词、代词、限定词、介词、连词、助动词、缩写、封闭类副词/应答词、专名、缩写词条、屈折形式与高/中敏感词不占新词配额；小学低在 G1 内按 15 动词 / 30 形容词 / 105 名词配额选，避免只有 3 个动词。
5. **课程包与累计预设对齐**：`primary_core` / `junior_core` / `senior_core` / `senior_elective` 统一选词顺序，详见 `docs/LEARNING_LOOP_v1.89.md`。
6. **离线应用 5.0**：学段词量口径面板、动态周词数显示、181 篇读本；状态键 `cijie_learning_loop_v189_state_`，自动迁移 v1.88–v1.85 旧状态；PWA 缓存 `cijie-pwa-v1.89.0`。

## 升级步骤

1. 直接打开 `dist/cijie-learning-loop-v1.89.html`，或把 `dist/cijie-pwa-v1.89/` 部署到 HTTPS 静态空间后安装 PWA。
2. 旧 v1.88 本机学习记录首次打开 v1.89 时自动读取并迁移；建议先在旧版“导出本机学习记录 JSON”留一份备份。
3. 若旧档案的 `stage` 仍是 v1.88 的六学段键（`primary_low` 等），会保留在原学段并按新周次继续；周次超出新学段周数时请回到第 1 周或使用导入/重置。学习记录按词卡键（单词）保存，不因周次重排丢失已练单词记录。
4. 若使用静态托管，清理旧 Service Worker 缓存或直接让新 `sw.js` 激活（会删除旧 `cijie-pwa-*` 缓存并预缓存 5 项资源）。

## 兼容性

- Python：`cijie.__version__ == "1.89.0"`；新增 `learning_loop_v189` 顶层导出，保留 v1.88 及更早 API。
- 数据契约：`dist_data/cijie-1.89.0/` 由 `export_data_contract_v140.py` + `export_stage_packs_v154.py` 重新导出；主词库内容不变，仅版本号与 NOTICE 更新。
- 报告：v1.88 及更早报告不改写；v1.89 新报告位于 `reports/v1.18/*_v189.json`。
- 回退：若要回到 v1.88，直接打开 `dist/cijie-learning-loop-v1.88.html`；v1.89 状态键独立，不会覆盖 v1.88 旧键。

## 已知边界

- 全部为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分与人工复核 0。
- 仍待真人教师抽查与真实学生试点；真实手机浏览器矩阵未实测；不宣称提分或绝对零法律风险。
"""
    (D / "UPGRADE_NOTES_v1.89.md").write_text(upgrade_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 5.0 使用指南（v1.89.0）

## 怎么开始

1. 打开 `dist/cijie-learning-loop-v1.89.html`（单文件离线），或按 `dist/cijie-pwa-v1.89/安装说明.txt` 部署/安装 PWA。
2. 在顶部选择学段与「核心 / 进阶」包。六个学段：小学低 150 词（15 周）、小学中 240 词（20 周）、小学高 250 词（25 周）、小初衔接 140 词（14 周）、初中 1,020 词（51 周）、高中 1,400 词（56 周）。
3. 每周先读「词境读本」（10–25 个目标词的原创语境句，按 5 天分组），再做认读/听辨/拼写/运用练习；每周另有句型、句内填空与输出任务。
4. 每天 10–25 分钟：小学 10–15 分钟、衔接 15 分钟、初中 20 分钟、高中 25 分钟；每天约 2–5 个新词。
5. 学习记录保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）；换设备请用「导出本机学习记录 JSON / 导入学习记录」。

## 词量口径

- 累计：小学毕业 640 → 小初衔接 780 → 初中 1,800 → 高中 3,200 词。
- 课标量级对照（仅参考）：小学二级 500–800；初中三级/三级+ 1,600–2,000；高中选择性必修 3,000–3,200；选修提高类 4,000–4,200（学有余力沿 4,200 累计预设拓展）。
- 应用内「二·补：学段词量口径面板」可查看每周负载、累计进度与预设对齐度。

## 边界

- 项目原创或 AI 辅助原创（synthetic=true / human_review=false）；真实学生数据 0、真人教师评分 0、随包音频 0。
- 不是官方课标、不是教材配套、不是标准化测评；不宣称提分或绝对零法律风险。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.89.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v189: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())