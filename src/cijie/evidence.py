"""v1.76 证据分级与对外表述护栏。

当前项目全部内容为 AI 辅助原创 + 规则校验 + AI 模拟审校，尚未经过真人抽检或真实学生试点。
本模块把“证据到了哪一级、能说什么、不能说什么”变成可被 SDK/API/数据契约读取的结构化字段，
避免下游把合成证据误当真实效度证据。
"""
from __future__ import annotations

from typing import Any, Dict

CURRENT_EVIDENCE_LEVEL = "synthetic_ai_assisted"
EVIDENCE_LEVELS: Dict[str, Dict[str, Any]] = {
    "synthetic_ai_assisted": {
        "rank": 0,
        "label_zh": "AI 辅助原创 + 规则校验 + AI 模拟审校",
        "human_reviewed": False,
        "real_student_data": False,
        "calibrated": False,
        "allowed_claims": [
            "内容结构与规则审计可复现",
            "覆盖度与缺口队列可用于内部内容建设",
            "可作为教学材料的候选稿与打印讲义",
        ],
        "forbidden_claims": [
            "官方课标或教材配套",
            "真人教师审校通过",
            "真实学生验证有效",
            "精准测评或提分保证",
            "绝对零法律风险",
        ],
    },
    "human_spot_checked": {
        "rank": 1,
        "label_zh": "真人分层抽检与分歧裁决（尚未取得）",
        "human_reviewed": True,
        "real_student_data": False,
        "calibrated": False,
        "allowed_claims": ["真人抽检范围内的质量证据", "仍需披露抽样框与未抽检范围"],
        "forbidden_claims": ["真实学生效度", "精准测评或提分保证", "绝对零法律风险"],
    },
    "pilot_validated": {
        "rank": 2,
        "label_zh": "合规真实试点与心理测量校准（尚未取得）",
        "human_reviewed": True,
        "real_student_data": True,
        "calibrated": True,
        "allowed_claims": ["在批准的研究设计与样本范围内报告效度与信度"],
        "forbidden_claims": ["超出试点范围的外推", "高利害决策", "绝对零法律风险"],
    },
}


def evidence_profile() -> Dict[str, Any]:
    """当前版本的机读证据画像（不要把它误用为真实效度声明）。"""
    cur = EVIDENCE_LEVELS[CURRENT_EVIDENCE_LEVEL]
    return {
        "evidence_level": CURRENT_EVIDENCE_LEVEL,
        "evidence_label_zh": cur["label_zh"],
        "human_reviewed": cur["human_reviewed"],
        "real_student_data": cur["real_student_data"],
        "calibrated": cur["calibrated"],
        "calibration_gate_eligible": False,
        "allowed_claims": list(cur["allowed_claims"]),
        "forbidden_claims": list(cur["forbidden_claims"]),
        "next_required_evidence": [
            "真人教师分层抽检与双评（100% 可追溯记录）",
            "伦理/学校审批、监护人同意、学生 assent 与 DPIA",
            "合规匿名真实试点与 ≥300 人校准（2PL 正式样本建议 500+）",
            "真人律师对 AI 辅助作者身份与第三方 IPA 字段的书面意见",
        ],
        "note": "synthetic=true / human_review=false；本画像不构成法律意见或真实效度证据。",
    }