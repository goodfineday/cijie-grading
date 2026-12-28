# -*- coding: utf-8 -*-
"""v1.88 项目健康总览：学习应用 4.0（存储韧性、PWA、14 天洞察、提示校准、真实浏览器 E2E）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v188 import build_learning_pack_v188  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v188.json")
    build = load("learning_app_build_v188.json")
    cal = load("review_calibration_v188.json")
    e2e = load("pwa_e2e_v188.json")
    hg = load("history_guard_v188.json") if (R / "history_guard_v188.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    pack = build_learning_pack_v188()
    checks: list[dict] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:200]})

    chk("version_1_88_0", cijie.__version__ == "1.88.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    chk("build_matches_audit", build["html_sha256"] == audit["summary"]["html_sha256"] and build["html_bytes"] == audit["summary"]["html_bytes"], build["html_bytes"])
    chk("core_1800_adv_1400", build["core_words_total"] == 1800 and build["advanced_words_total"] == 1400 and build["total_course_words"] == 3200)
    chk("weeks_128", build["total_weeks"] == 128 and build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56)
    chk("anchor_kept", build["anchor_stories_unique"] == 12 and build["anchor_story_assignments"] == 22 and pack["anchor_story_audit_summary"]["passed"] is True)
    chk("audio_6540_zero", build["audio_manifest_rows"] == 6540 and build["bundled_audio_files"] == 0 and pack["audio_manifest_summary"]["bundled_audio_files"] == 0)
    chk("storage_contract", pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["snapshot_every_revisions"] == 10 and pack["storage_contract"]["no_cloud"] is True)
    chk("storage_v185_fix", "cijie_learning_loop_v185_state_" in pack["storage_contract"]["legacy_prefixes"] and "cijie_learning_loop_v185_state" in pack["storage_contract"]["legacy_exact_fallbacks"])
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.88.0" and len(pack["pwa_contract"]["icons"]) == 2)
    chk("insights_model", pack["insights_model"]["window_days"] == 14 and pack["insights_model"]["rule_based"] is True and pack["insights_model"]["not_assessment"] is True)
    chk("quality_calibration", cal["reviewed_hint_rows"] == 33 and cal["classification_counts"] == {"likely_false_positive": 33} and cal["human_review"] is False)
    chk("e2e_18_18", e2e["all_passed"] is True and e2e["passed"] == 18 and e2e["total"] == 18 and e2e["failed"] == 0, f"{e2e['passed']}/{e2e['total']}")
    chk("e2e_desktop_only", "Chromium" in e2e["browser"]["engine"] and e2e["real_student_data"] is False and e2e["human_review"] is False)
    chk("no_real_data_claims", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and pack["calibrated"] is False)
    chk("boundary_v188", all(t in pack["boundary"] for t in ["synthetic=true / human_review=false", "6,540", "随包音频 0 个", "真实学生数据 0", "不是官方课标", "不是测评"]))
    chk("sdk_boundary", all(t in cijie.learning_pack_v188_public()["boundary"] for t in ["真实学生数据 0", "不是测评"]))
    for name in ["LEARNING_LOOP_v1.88.md", "PWA_v1.88.md", "DATA_SAFETY_v1.88.md", "INSIGHTS_v1.88.md",
                 "QUALITY_CALIBRATION_v1.88.md", "UPGRADE_NOTES_v1.88.md", "PROJECT_HEALTH_v1.88.md"]:
        p = D / name
        chk("doc:" + name, p.is_file() and p.stat().st_size > 100, p.stat().st_size if p.is_file() else 0)
    chk("dist_app_exists", (ROOT / "dist" / "cijie-learning-loop-v1.88.html").is_file())
    chk("dist_guide_exists", (ROOT / "dist" / "cijie-learning-loop-guide-v1.88.md").is_file())
    chk("dist_pwa_exists", (ROOT / "dist" / "cijie-pwa-v1.88" / "manifest.webmanifest").is_file() and (ROOT / "dist" / "cijie-pwa-v1.88" / "sw.js").is_file())
    chk("v187_frozen", (ROOT / "dist" / "cijie-learning-loop-v1.87.html").is_file() and (ROOT / "dist" / "cijie-learning-loop-v1.87.html").stat().st_size == 3591254)
    chk("history_guard", hg.get("ok") is True and hg.get("passed") == hg.get("total") and hg.get("total", 0) >= 55, f"{hg.get('passed')}/{hg.get('total')}")

    failed = [c for c in checks if not c["ok"]]
    out = {
        "kind": "project_health_v188", "version": cijie.__version__, "ok": not failed,
        "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": checks,
        "summary": {"html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
                    "pwa_index_bytes": build["pwa"]["index_bytes"], "e2e": f"{e2e['passed']}/{e2e['total']}",
                    "audit": f"{audit['passed']}/{audit['total']}", "calibration": cal["classification_counts"],
                    "snapshots_keep": 5, "insights_days": 14, "course_words": 3200, "weeks": 128,
                    "anchor_stories": 12, "audio_rows": 6540, "bundled_audio": 0},
    }
    (R / "project_health_v188.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 词阶 CiJie v1.88.0 项目健康总览", "",
        f"- 版本：{cijie.__version__}；健康检查 {out['passed']}/{out['total']} 通过；应用审计 {audit['passed']}/{audit['total']}；桌面 Edge 无头 E2E {e2e['passed']}/{e2e['total']}。",
        "- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库未改写；v1.87 及更早冻结 HTML 与报告保持不变。", "",
        "## 一、v1.88 交付摘要", "",
        "- 存储韧性 3.0：状态新增 rev 与 updated_at；localStorage / IndexedDB 冲突按修订号→时间戳合并；档案列表镜像；最近 5 份自动快照与页面恢复；损坏 JSON 隔离后尝试从 IDB 恢复；修复 v1.85 旧键前缀缺尾随下划线的真实缺陷。",
        "- 可安装 PWA 离线包：`dist/cijie-pwa-v1.88/`（index.html、manifest.webmanifest、sw.js、192/512 原创 PNG 图标、安装说明）；缓存 `cijie-pwa-v1.88.0`，5 项预缓存，同源缓存优先与离线回退；单文件 `dist/cijie-learning-loop-v1.88.html` 同时保留。",
        "- 14 天学习洞察：活跃天数、连续/最长打卡、到期/过期、易错词（≥3 次且正确率 <60%）、稳定/掌握与 5 类下一步建议；全部为规则统计，不是测评。",
        "- 质量提示校准：33 条 AI 模拟 revise_hint 全部归为 likely_false_positive（引号句末 4 / 子串或连字符 6 / 自然重复 3 / 短释义阈值 20），human_review=false。",
        f"- 真实浏览器验证：桌面 Microsoft Edge 无头 E2E 18/18，覆盖迁移、保存、快照、损坏恢复、洞察渲染、Service Worker 控制与离线回退。", "",
        "## 二、诚实披露", "",
        "- E2E 仅在桌面 Chromium 无头环境执行；真实 Android/iOS 手机矩阵、iOS Safari 安装与长期缓存淘汰策略未实测。",
        "- PWA 解决可安装与离线壳缓存，不新增音频；随包音频 0 个，发音仍依赖设备本地语音。",
        "- 存储韧性是本机浏览器级防丢，不是云同步；清理站点数据仍可能丢失，换设备请导出 JSON。",
        "- 学习洞察与提示校准都是规则统计/规则复核，不是测评、不是人工复核；真实学生数据 0、真人教师评分 0、人工复核 0；不是官方课标；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
        "## 三、检查明细", "",
        "| 检查 | 结果 | 详情 |", "|---|---|---|",
    ]
    for c in checks:
        md.append(f"| {c['name']} | {'通过' if c['ok'] else '失败'} | {c['detail'][:120].replace('|', '/')} |")
    md += ["", "## 四、仍未解决", "",
           "1. 真实手机浏览器矩阵（Android Chrome / iOS Safari）未实测；iOS 添加到主屏幕与离线缓存淘汰仍需真机验证。",
           "2. 随包音频仍为 0；12 篇锚定故事仅覆盖 22 个周次，非 128 周连续故事。",
           "3. 真人复核 0、真实试点 0、真实效度 0；学习洞察、写作/口语反馈均不能替代教师评价。",
           "4. G7 核心包义项 15/300、进阶包深度不均衡，仍如实保留。",
           "5. 云同步/账号体系未提供（本版明确 no_cloud，隐私优先）；跨设备仍靠 JSON 导出导入。", ""]
    (D / "PROJECT_HEALTH_v1.88.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"project_health_v188: {out['passed']}/{out['total']} passed, failed={out['failed']}")
    for c in failed:
        print("FAIL", c["name"], c["detail"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())