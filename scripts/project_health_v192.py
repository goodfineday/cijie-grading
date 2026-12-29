# -*- coding: utf-8 -*-
"""v1.92 项目健康总览：三层词量口径、三线定位、学制路径、词性/词序治理、PWA 与验证状态。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v192 import build_learning_pack_v192  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"
checks: list[dict] = []


def chk(name: str, ok: bool, detail=None) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": "" if detail is None else str(detail)[:400]})


def load(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v192.json")
    build = load("learning_app_build_v192.json")
    e2e = load("pwa_e2e_v192.json")
    hg = load("history_guard_v192.json") if (R / "history_guard_v192.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v192.json")
    pack = build_learning_pack_v192()

    chk("version_1_92_0", cijie.__version__ == "1.92.0", cijie.__version__)
    html_file = ROOT / "dist" / "cijie-learning-loop-v1.92.html"
    chk("html_exists", html_file.is_file() and html_file.stat().st_size == build["html_bytes"], html_file.stat().st_size if html_file.is_file() else 0)
    chk("html_hash", hashlib.sha256(html_file.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 95 and audit["failed"] == 0, f"{audit['passed']}/{audit['total']}")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 18 and e2e["failed"] == 0, f"{e2e['passed']}/{e2e['total']}")
    chk("history_guard", hg.get("ok") is True and hg.get("passed", 0) == hg.get("total", 0), f"{hg.get('passed')}/{hg.get('total')}")
    chk("pack_version", pack["version"] == "1.92.0" and pack["schema"] == "cijie-learning-pack-v192-1.0", pack["version"])
    chk("eight_stages", list(pack["stage_course_packs"].keys()) == list(pack["stage_advanced_packs"].keys())
        and len(pack["stage_course_packs"]) == 8, list(pack["stage_course_packs"].keys()))
    chk("content_words_5600", pack["course_summary"]["total_course_words"] == 5600 and pack["course_summary"]["total_weeks"] == 267,
        pack["course_summary"]["total_course_words"])
    chk("equivalent_targets", vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in vol["stages"]] == [320, 560, 810, 1019, 2054, 3455, 4355, 5858],
        vol["total_equivalent_words"])
    chk("function_words_258", vol["function_word_inventory"]["total_unique_words"] == 258
        and vol["phrase_inventory"]["total_phrase_entries"] == 1031, vol["function_word_inventory"]["total_unique_words"])
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in vol["stages"]),
        {s["stage"]: s["position_label"] for s in vol["stages"]})
    chk("pathways_4", len(vol["grade_pathways"]) == 4, [p["code"] for p in vol["grade_pathways"]])
    chk("milestones_fixed", any(m["cumulative_words"] == 1360 and m["cumulative_total_equivalent_words"] == 1614 for m in vol["stages"][4]["milestones"])
        and any(m["cumulative_words"] == 2750 and m["cumulative_total_equivalent_words"] == 3005 for m in vol["stages"][5]["milestones"])
        and not any(m["cumulative_words"] == 2100 for m in vol["stages"][5]["milestones"]),
        vol["stages"][5]["milestones"])
    chk("mastery_adjusted", all(s.get("mastery_adjusted_target", {}).get("stable_content_words_target") == round(s["cumulative_words"] * 0.85) for s in vol["stages"]),
        [s["mastery_adjusted_target"]["stable_content_words_target"] for s in vol["stages"]])
    chk("pos_balanced", vol["stages"][0]["pos"].get("verb") == 28 and vol["stages"][0]["pos"].get("adj") == 28
        and vol["stages"][0]["pos"].get("noun") == 94 and vol["stages"][1]["pos"].get("verb") == 42
        and vol["stages"][2]["pos"].get("verb", 0) >= 30,
        [vol["stages"][i]["pos"] for i in range(3)])
    chk("first_week_pos_diverse", all(s.get("first_week_pos_count", 0) >= 3 for s in vol["stages"]),
        {s["stage"]: s["first_week_pos_count"] for s in vol["stages"]})
    chk("readers_precheck", pack["reader_precheck_summary"]["flagged"] == 0
        and pack["reader_precheck_summary"]["readers"] == 267 and pack["audio_manifest_summary"]["rows"] == 11483,
        pack["reader_precheck_summary"]["readers"])
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.92.0"
        and len(pack["pwa_contract"]["icons"]) == 2, pack["pwa_contract"]["cache_name"])
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v192_state_"
        and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True,
        pack["storage_contract"]["local_storage_prefix"])
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and vol.get("synthetic") is True,
        {"pack": pack.get("synthetic"), "vol": vol.get("synthetic")})

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v192-1.0", "version": "1.92.0", "kind": "project_health_v192",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "stages": list(pack["stage_course_packs"].keys()), "total_course_words": 5600, "total_weeks": 267,
           "total_equivalent_words": 5858, "function_words_total_unique": 258, "phrase_entries_total": 1031,
           "html": build["html_path"], "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
           "pwa_cache": "cijie-pwa-v1.92.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
           "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           "synthetic": True, "human_review": False, "real_student_data": False,
           "checks": checks}
    (R / "project_health_v192.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    health_md = f"""# 词阶 CiJie 项目健康报告（v1.92.0）

> 版本 `1.92.0`（2026-12-29）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标、官方考试大纲或标准化测评。

## 总览

- 主词库 15,753 词；八学段内容词 **5,600** / **267** 个加速自学周（150/240/250/140/1,020/1,400/900/1,500）。
- 内容词累计：150 / 390 / 640 / 780 / 1,800 / 3,200 / 4,100 / 5,600。
- 等效总词目（内容词 + 功能词/封闭类基础词，累计 258 个）：**320 / 560 / 810 / 1,019 / 2,054 / 3,455 / 4,355 / 5,858**。
- 稳定掌握目标（累计内容词 × 0.85，规划假设）：128 / 332 / 544 / 663 / 1,530 / 2,720 / 3,485 / 4,760。
- 短语单列：1,031 条。
- 单文件：`dist/cijie-learning-loop-v1.92.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.92/`，缓存 `cijie-pwa-v1.92.0`；单文件与 PWA 共用同一份学习包数据。

## 三线定位

- 小学高：内容词 640 ≈ 总词目 810，义教二级满配上限（约 +5，+0.6%）。
- 初中：内容词 1,800 ≈ 总词目 2,054，三级+满配略超（约 +54，+2.7%），中考拔高出口。
- 高中：内容词 3,200 ≈ 总词目 3,455，高于选择性必修上限约 8%，低于选修提高 4,000–4,200。
- CET-4：内容词 4,100 ≈ 总词目 4,355，位于常见 4,000–4,500 区间内。
- CET-6：内容词 5,600 ≈ 总词目 5,858，位于常见 5,500–6,000 区间上半。

## 里程碑与学制

- 初中：第 29/38 周末 1,360/1,540 内容词（≈1,614/1,794 总词目）对应三级/三级+参考；第 51 周末 1,800≈2,054 为中考拔高出口。
- 高中：删除“第 12 周末 2,100 内容词=必修”的误标；第 38/46 周末 2,750/2,950 内容词（≈3,005/3,205 总词目）作选择性必修下限/上限参考；第 56 周末 3,200≈3,455 为选择性必修+拔高出口；保留 665 词 / 27 周选修提高可选分支（累计约 3,865 内容词，不作 CET-4 前置）。
- 学制路径：六三制/五四制 × 一年级/三年级起点四条路径；三年级起点小学出口 490 内容词≈660 总词目；五四制同步周小学 60/60/60、初中 144 周；默认推荐学校同步节奏，267 周加速模式为可选；CET-6 可选 20–25 词/周、约 60–75 周。

## 词性、词序与读本

- 小学低 28 动词/28 形容词/94 名词（实际 62.7% 名词）；小学中 42/43/155（64.6% 名词）；小学高 39/33/168/10 副词（67.2% 名词）。
- 每周词性均匀交错；各学段首周词性至少 3 种（CET-4/6 为 4 种）；CET-4/6 高价值词优先，CET-6 保留预设梯度；CET-4 首周不再出现 sheriff/dashing/vanity。
- 语境可解码性启发式：例句含 2 个以上词库外词的词稍晚安排；267 篇读本预检 0 标记；平均/最低覆盖率见 `curriculum_volume_v192.json`。

## 验证

- 学习应用审计：**{audit['passed']}/{audit['total']}**。
- 项目健康检查：**{passed}/{len(checks)}**。
- 真实浏览器 E2E（桌面 Edge 无头）：**{e2e['passed']}/{e2e['total']}**，覆盖 Service Worker、缓存 `cijie-pwa-v1.92.0`、PWA 状态、v1.92 状态键、旧键迁移、自动快照、恢复、损坏恢复、14 天洞察与离线回退。
- 历史守卫：{hg.get('passed')}/{hg.get('total')}（v1.91–v1.83 冻结 HTML 与报告哈希固定）。

## 边界

全部内容为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据 0、真人教师评分 0、人工复核 0；仍需真人教师复核、真实学生试点与真实手机浏览器矩阵。四六级量级仅作常见备考参考；2016 年四六级大纲词表共 5,418 个词目、六级词加星，本项目未复制官方词表；`cet4_core` / `cet6_core` 为自有累计预设。IPA 按用户要求暂不作为完全自有版权阻塞项；不宣称提分或绝对零法律风险。
"""
    (D / "PROJECT_HEALTH_v1.92.md").write_text(health_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 6.2 使用指南（v1.92.0）

## 打开方式

1. 打开 `dist/cijie-learning-loop-v1.92.html`（单文件离线），或按 `dist/cijie-pwa-v1.92/安装说明.txt` 部署/安装 PWA。
2. 首次使用建议完成 54 题起点诊断；它只是起点建议，不是标准化考试、不是词汇量测量，也不验证前置学段全部词汇，可从任意学段开始并用第 1 周补漏。
3. 每学段分「基础段」「提升段」两包，学段达标 = 基础段 + 提升段；只完成基础段时应用会显示“仅基础段累计”与缺口。

## 词量口径怎么读

- 内容词：5,600 个可入课实词，累计 150→390→640→780→1,800→3,200→4,100→5,600。
- 等效总词目：内容词 + 功能词/封闭类基础词（累计 258 个），累计 320→560→810→1,019→2,054→3,455→4,355→5,858，用于与课标/四六级总词目量级对照，不等同官方词表。
- 稳定掌握目标：累计内容词 × 0.85（128/332/544/663/1,530/2,720/3,485/4,760，规划假设，不是测评常模）；应用同时显示累计覆盖与稳定掌握缺口。

## 学段定位与里程碑

- 小学高：640 内容词≈810 总词目，义教二级满配上限；六年级出口参考。
- 小初衔接：780 内容词≈1,019 总词目，初一先修，不计入小学达标。
- 初中：第 29/38 周末 1,360/1,540 内容词（≈1,614/1,794 总词目）对应三级/三级+参考；第 51 周末 1,800≈2,054 为中考拔高出口。
- 高中：第 38/46 周末 2,750/2,950 内容词（≈3,005/3,205 总词目）作选择性必修下限/上限参考；第 56 周末 3,200≈3,455 为选择性必修+拔高出口；选修提高约 4,000–4,200 总词目，项目提供 665 词 / 27 周可选分支，不插入八学段线性主路径，也不作为 CET-4 前置。
- CET-4：4,100 内容词≈4,355 总词目，位于常见 4,000–4,500 区间内；CET-6：5,600 内容词≈5,858 总词目，位于 5,500–6,000 区间上半（高分/冲刺）。

## 学制与节奏

- 六三制/五四制 × 一年级/三年级起点四条路径；三年级起点直接进入小学中（390）+小学高（250），出口 490 内容词≈660 总词目。
- 默认推荐学校同步节奏：小学每周约 2–4 个新词、初中约 9 个、高中约 13 个；267 周每周 10–30 词是加速自学/复习冲刺模式，不是默认作业负担。
- 小学低/中使用加速模式时，建议每日 10–12 分钟提高到 15–20 分钟，或把每周新词降到 6–8 个；低龄优先听读、认读与短句输出。
- CET-6 可改为 20–25 词/周、约 60–75 周，或拆为 1,100–1,300 词达标包 + 200–400 词冲刺包。

## 功能词、短语与练习

- 功能词 258 个与短语 1,031 条单列，不占内容词配额；每周句型、词境读本与短语承担功能词学习。
- 每周词性均匀交错；小学低/中/高首周均含名词、动词、形容词；CET-4/6 高频高价值词优先。
- 练习与复习：认读/听辨/拼写/运用四维间隔掌握；4 级需跨至少 3 个不同日期成功；四维均 ≥3 为稳定、均为 4 为掌握。
- 本机记录：localStorage + IndexedDB 镜像 + 最近 5 份快照；换设备用导出/导入 JSON。

## 边界

`dist/cijie-learning-loop-v1.92.html` 全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0；不是官方课标或标准化测评；不宣称提分或绝对零法律风险；随包音频 0，朗读仅调用设备本地 speechSynthesis。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.92.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v192: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())