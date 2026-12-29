# -*- coding: utf-8 -*-
"""v1.93 项目健康总览：四层词量口径、词族归一、动态参考线、双目标、螺旋/配额、负荷门控、主题矩阵与验证状态。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v193 import build_learning_pack_v193  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"
checks: list[dict] = []


def chk(name: str, ok: bool, detail=None) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": "" if detail is None else str(detail)[:400]})


def load(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    audit = load("learning_app_audit_v193.json")
    build = load("learning_app_build_v193.json")
    e2e = load("pwa_e2e_v193.json")
    hg = load("history_guard_v193.json") if (R / "history_guard_v193.json").is_file() else {"ok": False, "total": 0, "passed": 0}
    vol = load("curriculum_volume_v193.json")
    pack = build_learning_pack_v193()

    chk("version_1_93_0", cijie.__version__ == "1.93.0", cijie.__version__)
    html_file = ROOT / "dist" / "cijie-learning-loop-v1.93.html"
    chk("html_exists", html_file.is_file() and html_file.stat().st_size == build["html_bytes"], html_file.stat().st_size if html_file.is_file() else 0)
    chk("html_hash", hashlib.sha256(html_file.read_bytes()).hexdigest() == build["html_sha256"], build["html_sha256"])
    chk("audit_all", audit["all_passed"] and audit["passed"] == 107 and audit["failed"] == 0, f"{audit['passed']}/{audit['total']}")
    chk("e2e_all", e2e["all_passed"] and e2e["passed"] == 19 and e2e["failed"] == 0, f"{e2e['passed']}/{e2e['total']}")
    chk("history_guard", hg.get("ok") is True and hg.get("passed", 0) == hg.get("total", 0), f"{hg.get('passed')}/{hg.get('total')}")
    chk("pack_version", pack["version"] == "1.93.0" and pack["schema"] == "cijie-learning-pack-v193-1.0", pack["version"])
    chk("eight_stages", list(pack["stage_course_packs"].keys()) == list(pack["stage_advanced_packs"].keys())
        and len(pack["stage_course_packs"]) == 8, list(pack["stage_course_packs"].keys()))
    chk("content_words_5600", pack["course_summary"]["total_course_words"] == 5600 and pack["course_summary"]["total_weeks"] == 267,
        pack["course_summary"]["total_course_words"])
    chk("four_layer_targets", vol["total_words"] == 5600 and vol["total_word_families"] == 5088
        and vol["total_family_equivalent_words"] == 5346 and vol["total_equivalent_words"] == 5858
        and [s["total_equivalent_words"] for s in vol["stages"]] == [195, 470, 755, 910, 1985, 3415, 4335, 5858]
        and [s["family_equivalent_total"] for s in vol["stages"]] == [195, 467, 747, 897, 1914, 3196, 4029, 5346]
        and [s["word_families_cumulative"] for s in vol["stages"]] == [150, 387, 632, 767, 1729, 2981, 3794, 5088],
        {"words": vol["total_words"], "families": vol["total_word_families"]})
    chk("function_spiral_258", vol["function_word_spiral"]["policy"]["introduce_quota_by_stage"] ==
        {"primary_low": 45, "primary_mid": 35, "primary_high": 35, "bridge": 15, "junior": 55, "senior": 30, "cet4": 20, "cet6": 23}
        and [s["function_words_cumulative"] for s in vol["stages"]] == [45, 80, 115, 130, 185, 215, 235, 258]
        and vol["function_word_inventory"]["total_unique_words"] == 258, vol["function_word_inventory"]["total_unique_words"])
    chk("phrase_quota_535", vol["phrase_quota_policy"]["total_required_target"] == 535
        and vol["phrase_inventory"]["total_phrase_entries"] == 1031, vol["phrase_quota_policy"]["total_required_target"])
    refs = {t["key"]: t for t in vol["reference_attainment_v193"]["targets"]}
    chk("reference_lines_10", len(refs) == 10
        and refs["cet4_official"]["reached_headword_equivalent"]["stage_week"] == 29
        and refs["cet6_official"]["reached_headword_equivalent"]["stage_week"] == 36
        and refs["cet6_official"]["family_reached_within_course"] is False, list(refs))
    chk("dual_targets_and_load", vol["dual_target_policy"]["stage_targets"]["cet6"]["production_range"] == [2800, 3200]
        and vol["learning_load_policy"]["accelerated_mode_default"] is False
        and vol["age_gate_policy"]["recommended_min_age_by_stage"]["cet4"] == 16,
        vol["dual_target_policy"]["stage_targets"]["cet6"])
    chk("theme_matrix_audit", abs(sum(x["general_or_unlabeled"] for x in vol["theme_matrix_v193"]["by_stage"].values()) / 5600 * 100 - 68.1) <= 0.2,
        sum(x["general_or_unlabeled"] for x in vol["theme_matrix_v193"]["by_stage"].values()))
    chk("synthetic_panel_6", vol["synthetic_teacher_panel"]["reviewer_count"] == 6
        and vol["synthetic_teacher_panel"]["synthetic"] is True and vol["synthetic_teacher_panel"]["human_review"] is False,
        vol["synthetic_teacher_panel"]["reviewer_count"])
    chk("positions_5", len(vol["attainment_positions"]) == 5 and all(s.get("position_label") for s in vol["stages"]),
        {s["stage"]: s["position_label"] for s in vol["stages"]})
    chk("pathways_4", len(vol["grade_pathways"]) == 4, [p["code"] for p in vol["grade_pathways"]])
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
    chk("pwa_contract", pack["pwa_contract"]["display"] == "standalone" and pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.93.0"
        and len(pack["pwa_contract"]["icons"]) == 2, pack["pwa_contract"]["cache_name"])
    chk("storage_contract", pack["storage_contract"]["local_storage_prefix"] == "cijie_learning_loop_v193_state_"
        and pack["storage_contract"]["profiles_key"] == "cijie_learning_loop_v192_profiles"
        and pack["storage_contract"]["snapshots_keep"] == 5 and pack["storage_contract"]["no_cloud"] is True,
        pack["storage_contract"]["local_storage_prefix"])
    chk("synthetic_boundary", pack.get("synthetic") is True and pack.get("human_review") is False
        and pack.get("real_student_data") is False and vol.get("synthetic") is True,
        {"pack": pack.get("synthetic"), "vol": vol.get("synthetic")})

    passed = sum(1 for c in checks if c["ok"])
    out = {"schema": "cijie-project-health-v193-1.0", "version": "1.93.0", "kind": "project_health_v193",
           "ok": passed == len(checks), "total": len(checks), "passed": passed, "failed": len(checks) - passed,
           "stages": list(pack["stage_course_packs"].keys()), "total_course_words": 5600, "total_weeks": 267,
           "total_word_families": 5088, "total_equivalent_words": 5858, "total_family_equivalent_words": 5346,
           "function_words_total_unique": 258, "phrase_entries_total": 1031, "phrase_required_total": 535,
           "html": build["html_path"], "html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
           "pwa_cache": "cijie-pwa-v1.93.0", "audit": f"{audit['passed']}/{audit['total']}", "e2e": f"{e2e['passed']}/{e2e['total']}",
           "history_guard": f"{hg.get('passed')}/{hg.get('total')}",
           "synthetic": True, "human_review": False, "real_student_data": False,
           "checks": checks}
    (R / "project_health_v193.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    health_md = f"""# 词阶 CiJie 项目健康报告（v1.93.0）

> 版本 `1.93.0`（2026-12-29）。`synthetic=true / human_review=false / real_student_data=false`；不是官方课标、官方考试大纲或标准化测评。

## 总览

- 主词库 15,753 词；八学段课程仍为 **5,600 内容词目 / 267 个加速自学周**（150/240/250/140/1,020/1,400/900/1,500），课程词集与顺序未改。
- **四层词量口径**：
  - 内容词目累计：150 / 390 / 640 / 780 / 1,800 / 3,200 / 4,100 / 5,600；
  - 词族累计：150 / 387 / 632 / 767 / 1,729 / 2,981 / 3,794 / 5,088（5,600 内容词目 = 5,088 词族；512 个派生词目并入基础词）；
  - 内容词目等效（内容词目 + 功能词/封闭类）：**195 / 470 / 755 / 910 / 1,985 / 3,415 / 4,335 / 5,858**；
  - 词族等效（词族 + 功能词）：**195 / 467 / 747 / 897 / 1,914 / 3,196 / 4,029 / 5,346**，最接近官方“派生词不单列”统计。
- 功能词按学段螺旋首次引入 45/35/35/15/55/30/20/23（累计 45→80→115→130→185→215→235→258），后续学段复习。
- 短语必学配额 535 条（30/40/50/30/150/140/50/45），既有短语 1,031 条中其余保留为认读/拓展。
- 稳定掌握目标（累计内容词 × 0.85，规划假设）：128 / 332 / 544 / 663 / 1,530 / 2,720 / 3,485 / 4,760。
- 单文件：`dist/cijie-learning-loop-v1.93.html`（{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`）。
- PWA：`dist/cijie-pwa-v1.93/`，缓存 `cijie-pwa-v1.93.0`；单文件与 PWA 共用同一份学习包数据。

## 动态参考达标线（首次到达周次：内容词目等效 / 词族等效）

| 参考线 | 目标 | 内容词目等效 | 词族等效 |
|---|---:|---|---|
| 义教二级下限 605 | 605 | 小学高 第 10 周 | 小学高 第 11 周 |
| 义教二级上限 805 | 805 | 小初衔接 第 4 周 | 小初衔接 第 5 周 |
| 三级 1,600 | 1,600 | 初中 第 32 周 | 初中 第 34 周 |
| 三级+基础 1,800 | 1,800 | 初中 第 42 周 | 初中 第 45 周 |
| 三级+满配 2,000 | 2,000 | 高中 第 1 周 | 高中 第 3 周 |
| 高中必修 2,100 | 2,100 | 高中 第 4 周 | 高中 第 8 周 |
| 选择性必修下限 3,000 | 3,000 | 高中 第 40 周 | 高中 第 48 周 |
| 选择性必修上限 3,200 | 3,200 | 高中 第 48 周 | 四级 第 1 周 |
| CET-4 4,147 | 4,147 | 四级 第 29 周 | 六级 第 4 周 |
| CET-6 5,418 | 5,418 | 六级 第 36 周 | 课程末未到达（差 72） |

- **课程走完 ≠ 学段达标**：课程走完指基础段+提升段学完；参考线由逐周累计动态计算，家长报告默认先显示词族等效，再并列内容词目等效。
- 定位：小学出口 755/747 位于义教二级 605–805 约 75%/71% 中上部（不是满配上限）；初中 1,985/1,914 接近三级+满配 2,000；高中 3,415/3,196 词族口径对齐选择性必修上限；CET-4 4,335/4,029；CET-6 5,858/5,346（词族口径相对 5,418 差 -72 / -1.3%）。

## 双目标、负荷封顶与年龄门控

- 认读/产出双目标（规划假设）：150/[60,90]、390/[150,220]、640/[300,400]、780/[400,500]、1,800/[900,1,100]、3,200/[1,600,1,900]、4,100/[2,200,2,500]、5,600/[2,800,3,200]。
- 每日总时长封顶：15/20/25/25/30/35/35/40 分钟；每周总分钟封顶：75/100/125/125/150/175/175/200；加速模式默认不开启；小学低/中加速需监护人确认。
- 年龄门控建议：5/8/10/11/12/15/16/18 岁；低于建议或跳前置时提示并由家长/教师确认，不做永久硬封锁。

## 主题适龄矩阵与待办

- 课程词中 theme 为 general/未标注的占比 **68.1%**（小学低 32.0% → 六级 78.2%）；全库约七成。v1.93 只审计披露，后续版本对高频词补主题多标签与中文文化表达标签并做真人抽检。
- 中国文化表达不另造封闭词表，优先在既有主题（food/nature/arts/family/history/society/festival 等）中通过原创例句、读本与输出任务承载。

## 路径估算与 AI 模拟教研面板

- `compute_pathway_plan_v193()` 支持起始学段、目标学段、已掌握词抵扣、加速/学校同步与年龄门控；示例：初中→CET-6 抵扣 300 词、加速模式总周数 178。
- AI 模拟教研面板 6 个角色（小学/初中/高中/四六级/儿童发展与负荷/语言测量与证据），全部标注 AI 模拟（synthetic=true / human_review=false），附共识与需真人复核清单。

## 验证

- 学习应用审计：**{audit['passed']}/{audit['total']}**。
- 项目健康检查：**{passed}/{len(checks)}**。
- 真实浏览器 E2E（桌面 Edge 无头）：**{e2e['passed']}/{e2e['total']}**，覆盖 Service Worker、缓存 `cijie-pwa-v1.93.0`、v1.93 状态键、v1.85 旧键迁移、自动快照/恢复、损坏恢复、14 天洞察、离线回退与 v1.93 面板渲染。
- 历史守卫：{hg.get('passed')}/{hg.get('total')}（v1.92–v1.83 冻结 HTML 与报告哈希固定）。

## 边界

全部内容为项目原创或 AI 辅助原创（`synthetic=true / human_review=false`），真实学生数据 0、真人教师评分 0、人工复核 0；仍需真人教师复核、真实学生试点与真实手机浏览器矩阵。四六级量级仅作常见备考参考；2016 年四六级大纲词表共 5,418 个词目、六级词加星，本项目未复制官方词表；`cet4_core` / `cet6_core` 为自有累计预设。IPA 按用户要求暂不作为完全自有版权阻塞项；不宣称提分或绝对零法律风险。
"""
    (D / "PROJECT_HEALTH_v1.93.md").write_text(health_md, encoding="utf-8", newline="\n")

    guide = f"""# 词阶 CiJie 学段课程学习应用 6.3 使用指南（v1.93.0）

## 打开方式

1. 打开 `dist/cijie-learning-loop-v1.93.html`（单文件离线），或按 `dist/cijie-pwa-v1.93/安装说明.txt` 部署/安装 PWA。
2. 首次使用建议完成 54 题起点诊断；它只是起点建议，不是标准化考试、不是词汇量测量，也不验证前置学段全部词汇，可从任意学段开始并用第 1 周补漏。
3. 每学段分「基础段」「提升段」两包。**课程走完 = 基础段 + 提升段，但课程走完 ≠ 学段达标**；参考达标线与缺口由动态参考线按周单列。

## 四层词量口径怎么读

- 内容词目：5,600 个可入课实词，累计 150→390→640→780→1,800→3,200→4,100→5,600。
- 词族：按自有 word_family_id 归并派生词，累计 150→387→632→767→1,729→2,981→3,794→5,088。
- 内容词目等效：内容词目 + 按学段螺旋首次引入的功能词，累计 195→470→755→910→1,985→3,415→4,335→5,858。
- 词族等效：词族 + 功能词，累计 195→467→747→897→1,914→3,196→4,029→5,346；对外报告默认先显示词族等效，再并列内容词目等效。
- 稳定掌握目标：累计内容词 × 0.85（128/332/544/663/1,530/2,720/3,485/4,760，规划假设，不是测评常模）。

## 学段定位、动态参考线与双目标

- 小学高：755/747 位于义教二级 605–805 约 75%/71% 中上部，不是满配上限；义教二级下限 605 在小学高第 10/11 周到达，上限 805 在小初衔接第 4/5 周到达。
- 初中：第 32/34 周到达三级 1,600，第 42/45 周到达三级+基础 1,800；出口 1,985/1,914 接近三级+满配 2,000。
- 高中：第 4/8 周到达必修 2,100，第 40/48 周到达选择性必修下限 3,000，第 48 周/四级第 1 周到达上限 3,200；选修提高 665 词 / 27 周为独立可选分支。
- CET-4：4,335/4,029（参考 4,147，四级第 29 周 / 六级第 4 周到达）；CET-6：5,858/5,346（参考 5,418，六级第 36 周到达内容词目等效，词族口径课程末差 72）。
- 认读/产出双目标为规划假设（约为认读的 40%–55%，低龄更低），用于家长/教师设定要求，不是心理测量常模。

## 学制、节奏与负荷封顶

- 六三制/五四制 × 一年级/三年级起点四条路径；三年级起点出口 490 内容词目 / 484 词族 / 605 内容词目等效 / 599 词族等效。
- 默认推荐学校同步节奏；267 周每周 10–30 词是加速自学/复习冲刺模式，不是默认作业负担。
- 每日总时长封顶 15/20/25/25/30/35/35/40 分钟，每周总时长封顶 75/100/125/125/150/175/175/200 分钟；小学低/中不默认加速，需监护人确认。
- 年龄门控建议 5/8/10/11/12/15/16/18 岁；低于建议或跳前置只提示并要求家长/教师确认，不永久硬封锁。
- 路径估算器支持已掌握词抵扣：如初中→CET-6 抵扣 300 词、加速模式总周数 178。

## 功能词螺旋、短语配额与练习

- 功能词 258 个按学段螺旋首次引入 45/35/35/15/55/30/20/23，后续两个学段 + 所在学段出口复习；低龄以听读/句型跟读为主，不要求孤立拼写。
- 短语必学配额 535 条（30/40/50/30/150/140/50/45），其余既有短语保留为认读/拓展；每周词性均匀交错，小学低/中/高首周均含名词、动词、形容词。
- 练习与复习：认读/听辨/拼写/运用四维间隔掌握；4 级需跨至少 3 个不同日期成功；四维均 ≥3 为稳定、均为 4 为掌握。
- 本机记录：localStorage + IndexedDB 镜像 + 最近 5 份快照；状态键升级到 v1.93，档案/当前档案键保留 v1.92 名称，旧状态前缀自动迁移；换设备用导出/导入 JSON。

## 边界

`dist/cijie-learning-loop-v1.93.html` 全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟教研面板 6 角色不代表真人教师意见；不是官方课标或标准化测评；不宣称提分或绝对零法律风险；随包音频 0，朗读仅调用设备本地 speechSynthesis。
"""
    (ROOT / "dist" / "cijie-learning-loop-guide-v1.93.md").write_text(guide, encoding="utf-8", newline="\n")

    print(f"project_health_v193: {passed}/{len(checks)} passed")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:200])
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())