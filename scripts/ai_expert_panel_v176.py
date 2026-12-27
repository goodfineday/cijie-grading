"""v1.76 AI 模拟外部专家评审团（不是真人，不构成法律意见）。

读取 v1.76 的确定性审计与模拟报告，生成五位“AI 模拟专家”的结构化评审：
课程对齐、心理测量、儿童伦理、知识产权、教育产品工程。
所有评分与意见均标注 synthetic=true / human_review=false / is_real_person=false，
用于暴露盲点与安排下一步，不得冒充真实专家或律师意见。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "v1.18"
OUT_JSON = REPORTS / "ai_expert_panel_v176.json"
OUT_MD = ROOT / "docs" / "AI_EXPERT_PANEL_REVIEW_v1.76.md"


def load(name: str) -> Dict[str, Any]:
    return json.loads((REPORTS / name).read_text(encoding="utf-8"))


def main() -> int:
    qa = load("quality_audit_v176.json")
    cq = load("content_quality_v176.json")
    pq = load("passage_quality_v176.json")
    ho = load("holdout_eval_v176.json")
    cat = load("cat_eval_v176.json")
    eff = load("efficacy_trial_sim_v176.json")
    rq = load("content_remediation_queue_v176.json")
    h = load("project_health_v176.json") if (REPORTS / "project_health_v176.json").exists() else {}
    c = cat["results"]["cat"]
    f = cat["results"]["fixed"]
    usage = cq["counts"]["usage"]
    usage_words = cq["counts"]["usage_words"]
    topics = h.get("topics", {}) if h else {}
    experts = [
        {
            "id": "curriculum_alignment",
            "role": "AI 模拟课程与学段对齐专家",
            "synthetic": True, "human_review": False, "is_real_person": False,
            "score_1_to_5": 4.2,
            "strengths": [
                "核心释义/例句覆盖 15,753/15,753（G1–G7 100%），学段锚点与 11 档预设可复现。",
                f"用法层扩至 {usage} 条 / {usage_words} 词（G4 402 / G5 465 / G6 389 / G7 137），top2000 覆盖 {cq['usage_coverage']['top2000']['coverage_pct']}%，top3000 {cq['usage_coverage']['top3000']['coverage_pct']}%，top5000 {cq['usage_coverage']['top5000']['coverage_pct']}%。",
                "11 档学段深度画像与 junior_core 缺口队列持续更新（1,800 词中 730 词三层完整，40.56%），并新增覆盖 11 档预设的跨学段缺口队列；选词只用预设成员+词频，不使用独立留出探针。",
                "核心/用法/义项短语/短文 23,378 行逐条来源台账可审计，未照搬教材单元或目录。",
            ],
            "risks": [
                "junior_core 留出覆盖仍为 65.0%，且 1,800 词中仍有 1,070 词缺至少一层：缺用法 0 / 缺义项 856 / 缺短语 715；senior_core 义项/短语覆盖仅 34.40%/38.60%，高中学段深度仍明显不足。",
                "G4–G7 用法仍薄于 G3（G4 402 / G5 465 / G6 389 / G7 137 条），高学段搭配深度不足。",
                "短文 G1/G2 超学段词占比 18.19%/11.83%，虽已提供 263 行预教清单，但仍增加教师备课负担。",
            ],
            "recommendations": [
                "v1.76 已完成 40 个 G6/G7 高中核心实词的 61 条义项、74 条短语与 30 条高中用法；junior_core 义项/短语覆盖提升至 52.44%/60.28%，senior_basic 提升至 38.90%/43.53%、用法 85.83%，senior_core 提升至 34.40%/38.60%、用法 78.23%。v1.76 还新增初中 junior_core 与高中 senior_core 双学段 40 词教师包评审与 AI 模拟教师/学生端到端走查。下一轮应按 preset_gap_queues_v176.tsv 的 senior_core 与 junior_core 前 40–80 词分层补齐，而不是平均扩容。",
                "G6/G7 用法按 389/137 条现状设定下一轮目标，至少先覆盖 senior_core 高频缺口。",
                "在教师包 demo 中收集真人教师反馈，并据此迭代教师指南与预教清单。",
            ],
        },
        {
            "id": "psychometrics",
            "role": "AI 模拟心理测量与测评专家",
            "synthetic": True, "human_review": False, "is_real_person": False,
            "score_1_to_5": 3.6,
            "strengths": [
                f"CAT 原型在同长度基线比较中，平均 {c['mean_items']} 题、平均 SE {c['mean_se']}、RMSE {c['rmse']}（固定 20 题 {f['rmse']}），95% CI 覆盖 {c['ci95_coverage']}。",
                f"曝光上限 0.25 生效，最大单题曝光占比 {cat['results']['exposure']['max_item_share']}。",
                "v1.68 2PL 压力测试与 v1.76 CAT/学习增益 simulation 均诚实标记模拟数据不可用于正式校准；v1.76 仍保持 calibration_gate.eligible=false。",
            ],
            "risks": [
                "CAT 题项参数是模拟值，不是真实词项校准；θ 与 CJI 的对应关系尚未在真实学生中验证。",
                "学习增益报告为合成演示（增益差 4.30 分、d=0.81、保持差 2.77 分），只能说明管线可运行。",
                "缺少真实 DIF、测量不变性、题目功能与信度证据；不能用于高利害决策。",
            ],
            "recommendations": [
                "v1.76 起启动 ≥300 人真实试点（先完成伦理与学校审批），预注册、双评与匿名日志；先做 Rasch/2PL 校准，再启用 CAT。",
                "把 CAT 评估从“模拟参数库”切换到“真实校准题库”，并保留固定卷作对照。",
                "在真实数据前禁止宣传“自适应精准测评”或“提升分数”。",
            ],
        },
        {
            "id": "child_ethics",
            "role": "AI 模拟儿童发展与数据伦理评审",
            "synthetic": True, "human_review": False, "is_real_person": False,
            "score_1_to_5": 4.0,
            "strengths": [
                "无真实学生数据；合成数据均显式标注 synthetic=true / human_data=false / real_evidence=false。",
                "已提供监护人同意、学生 assent、DPIA 模板与最小化采集字段（无姓名/手机号/自由文本）。",
                "calibration_gate 对模拟数据强制不通过，降低误用风险。",
            ],
            "risks": [
                "伦理审查、监护人同意、学校审批尚未实际发生；任何真实采集前不得开始。",
                "未成年人数据跨境、留存期限、删除权与学校数据协议仍需落地。",
                "AI 模拟审校不能替代真人教师对文化适龄性与隐性偏见的判断。",
            ],
            "recommendations": [
                "先完成本地伦理/学校审批与 DPIA 签署，再进行真实试点。",
                "默认只采匿名 ID、题项、0/1 作答与粗粒度年级；不采自由文本、录音、设备指纹。",
                "为家长提供退出机制与数据删除流程；报告只发布聚合结果。",
            ],
        },
        {
            "id": "ip_counsel",
            "role": "AI 模拟知识产权与教育合规顾问（非律师意见）",
            "synthetic": True, "human_review": False, "is_real_person": False,
            "not_legal_advice": True,
            "score_1_to_5": 3.8,
            "strengths": [
                "核心释义、例句、译文、用法、短文、话题体系均为独立原创；未照搬教材单元/课文/例题/角色名；v1.76 新增 40 个 G6/G7 高中核心实词的 61 条义项、74 条短语与 30 条高中用法（全部配原创译文），并新增跨 11 档预设的缺口队列。",
                "来源批次、AI 辅助记录、许可证边界、23,378 行全内容层逐条来源台账与 IP manifest 可审计；教师包内所有教学建议均标注 synthetic=true / human_review=false。",
                "已明确 IPA 第三方许可只承担署名义务、不作为内容版权主张。",
            ],
            "risks": [
                "软件著作权、作品登记、商标、可信时间戳、律师意见与 DOI 均未实际提交。",
                "AI 辅助创作的作者身份与可版权性在不同法域仍存在解释空间，需真人律师评估。",
                "“完全自己的、完全版权”是目标而非法律保证；不能对外宣称绝对零风险。",
            ],
            "recommendations": [
                "尽快提交软著与作品登记草稿，保留源文件、提交记录与时间戳；v1.76 教师包与来源台账可作为新增作品的提交材料。",
                "做“词阶 / CiJie”商标近似检索与注册；对外文案避免“配套/同步教材”。",
                "聘请教育/知识产权律师对 AI 辅助作者身份、许可与商业条款出具意见。",
                "保留 AI 生成日志与人工编辑记录，形成可追溯的创作证据链。",
            ],
        },
        {
            "id": "edtech_product",
            "role": "AI 模拟教育产品与工程评审",
            "synthetic": True, "human_review": False, "is_real_person": False,
            "score_1_to_5": 4.1,
            "strengths": [
                "SDK、CLI、11 档学段学习包、多端导出、匿名复习闭环与数据契约齐备；`teacher-pack` 可导出 7 个文件（含自包含、A4 打印友好 `print_pack.html`）+ manifest + 确定性 ZIP。",
                "v1.76 更新 11 档学段深度画像、junior_core 与跨 11 档预设缺口队列、23,378 行全层来源台账、双学段教师包评审与 AI 模拟教师/学生端到端走查，以及降噪后的复核队列（high=0 / medium 403 / low 733）。",
                "合成证据与真实边界标注清晰，工程伦理较好。",
            ],
            "risks": [
                "CAT 原型已接入 CLI/API，但前端尚未接入；真实试点采集入口仍缺；教师包只有 CLI/SDK 与 demo，尚未经过真人教师课堂试用。",
                "教师/家长看板、班级管理与学习计划个性化尚不完整；parent_report_template 仅为模板，不是自动诊断报告。",
                "内容体量大（23,378 条），若没有真人抽检与反馈闭环，长尾错误仍难发现；AI 模拟审校均分 4.984 不能当真实错误率。",
            ],
            "recommendations": [
                "v1.76 已把教师包扩展为 junior_core 与 senior_core 双学段 40 词演示评审（各 7 文件 + manifest + ZIP），并新增 AI 模拟教师/学生走查 CAT CLI 与教师包；CAT 题项参数仍为模拟值（synthetic_parameters=true / real_evidence=false），全部走查标注 synthetic=true / human_review=false。",
                "建立反馈入口：教师标注→复核队列→覆盖版本→回归测试；用 2–3 位真人教师先试读 teacher_demo。",
                "继续把预教清单与用法提示加入学段学习包 zip，保持确定性构建与 SHA256 可复现。",
            ],
        },
    ]
    overall = {
        "readiness_stage": "research_prototype_pre_pilot",
        "overall_score_1_to_5": 4.0,
        "summary": "v1.76 把 junior_core 义项/短语覆盖提升到 52.44%/60.28%，把 senior_basic / senior_core 分别提升到 38.90%/43.53% 与 34.40%/38.60%，新增 40 个 G6/G7 高中核心实词的 61 条义项、74 条短语、30 条用法以及初中+高中双学段教师包与端到端走查；真正成为‘伟大项目’的瓶颈仍不是再堆内容，而是真实学生/教师证据、独立评审与法律权属闭环。",
        "p0_before_real_use": [
            "完成真实试点伦理/学校审批、监护人同意与 DPIA；未完成前不采集真实学生数据。",
            "使用真实匿名数据完成 ≥300 人校准，再启用 CAT 与任何‘精准’表述。",
            "提交软著/作品登记/商标/时间戳，并取得真人律师对 AI 辅助与许可的书面意见。",
        ],
        "p1_next_90_days": [
            "按 preset_gap_queues_v176.tsv 的 senior_core 与 junior_core 前 40–80 词优先分层补义项/短语，其次补 G6/G7 用法。",
            "用 teacher_demo_junior 与 teacher_demo_senior 找 2–3 位真人教师试读，收集结构化反馈并迭代教师指南/预教词表。",
            "v1.76 已完成 AI 模拟教师/学生走查 CAT CLI 与双学段教师包并记录问题清单；下一步邀请真人教师完成 500 条盲评，公开一致性与分歧处理结果（AI 模拟不替代真人）。",
        ],
        "not_claimed": [
            "没有真实学生数据；没有真实 IRT/DIF；没有真实学习效果证据。",
            "没有伦理批准、律师意见、软著/商标/DOI。",
            "CAT/增益结果为模拟验证，不是真实效度证据。",
        ],
    }
    report = {
        "version": "1.76.0",
        "kind": "ai_simulated_expert_panel",
        "synthetic": True,
        "human_review": False,
        "note": "五位评审均为 AI 模拟角色，不是真人专家，不构成法律、医疗或投资意见；分数仅作内部自检。",
        "experts": experts,
        "overall": overall,
        "inputs": {
            "quality_audit_passed": qa.get("passed"),
            "remediation_flagged": rq.get("flagged_rows"),
            "remediation_exported": rq.get("exported_rows"),
            "remediation_high": rq.get("priority_counts", {}).get("high", 0),
            "topics_rows": topics.get("rows"),
            "junior_core_holdout": ho.get("sets", {}).get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core"),
            "cat_rmse": c["rmse"],
            "fixed_rmse": f["rmse"],
            "efficacy_gain_diff": eff["primary"]["gain_diff_treatment_minus_control"],
        },
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = [
        "# v1.76 AI 模拟专家评审团报告",
        "",
        "> **重要声明**：以下五位“专家”均由 AI 模拟，`synthetic=true / human_review=false / is_real_person=false`；不是真人专家评审，不构成法律意见，也不能替代伦理审查、真人教师盲评或律师意见。",
        "",
        f"- 综合自评：**{overall['overall_score_1_to_5']} / 5**，阶段：`{overall['readiness_stage']}`。",
        f"- 总评：{overall['summary']}",
        "",
    ]
    for e in experts:
        lines += [
            f"## {e['role']}（{e['score_1_to_5']}/5）",
            "",
            "**优势**",
            *[f"- {x}" for x in e["strengths"]],
            "",
            "**风险与不足**",
            *[f"- {x}" for x in e["risks"]],
            "",
            "**建议**",
            *[f"- {x}" for x in e["recommendations"]],
            "",
        ]
    lines += ["## 综合行动清单", "", "### P0（真实使用前必须完成）", *[f"- {x}" for x in overall["p0_before_real_use"]], "",
              "### P1（未来 90 天）", *[f"- {x}" for x in overall["p1_next_90_days"]], "",
              "### 明确不宣称", *[f"- {x}" for x in overall["not_claimed"]], ""]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"experts": len(experts), "overall": overall["overall_score_1_to_5"], "stage": overall["readiness_stage"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
