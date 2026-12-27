# -*- coding: utf-8 -*-
"""v1.82 真实试点状态与空白台账：0 行时明确返回 awaiting_human_data，绝不伪造真实数据。"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402

REPORTS = ROOT / "reports" / "v1.18"
TEMPLATE = REPORTS / "pilot_data_template_v182.csv"
FIELD_NAMES = ["record_id", "class_code", "stage_code", "week", "pre_score", "post_score", "days_completed",
               "teacher_review_min", "student_feedback", "consent_on_file", "collected_on", "collector_role", "notes"]


def main() -> int:
    if not TEMPLATE.exists():
        with TEMPLATE.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELD_NAMES)
            w.writeheader()
    data_file = REPORTS / "pilot_data_v182.csv"
    rows, invalid = [], []
    if data_file.exists():
        with data_file.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for i, r in enumerate(reader, 1):
                if not any(str(v or "").strip() for v in r.values()):
                    continue
                code = str(r.get("stage_code", "") or "").strip()
                pre, post = r.get("pre_score"), r.get("post_score")
                try:
                    pre_v = float(pre) if str(pre or "").strip() != "" else None
                    post_v = float(post) if str(post or "").strip() != "" else None
                    if code not in {p["code"] for p in cijie.stage_paths()}:
                        raise ValueError("unknown stage_code")
                    if pre_v is None or post_v is None:
                        raise ValueError("missing pre/post score")
                    rows.append({"record_id": r.get("record_id", ""), "stage_code": code, "pre": pre_v, "post": post_v,
                                 "days": float(r.get("days_completed") or 0),
                                 "consent": str(r.get("consent_on_file", "")).strip().lower() in {"yes", "y", "true", "1", "是"}})
                except Exception as e:
                    invalid.append({"row": i, "error": str(e)})

    n = len(rows)
    summary = {
        "version": cijie.__version__, "kind": "pilot_status_v182", "status": "awaiting_human_data" if n == 0 else "has_real_rows",
        "real_student_data": n > 0, "rows": n, "invalid_rows": len(invalid), "invalid_samples": invalid[:10],
        "template_path": "reports/v1.18/pilot_data_template_v182.csv", "data_path": "reports/v1.18/pilot_data_v182.csv",
        "template_rows": 0, "boundary": "真实学生/教师数据只能由具备知情同意与伦理审查的真人采集；本项目当前为 0 行，任何报告不得把模拟数据写成真实试点。",
    }
    if n:
        pre = [r["pre"] for r in rows]
        post = [r["post"] for r in rows]
        gain = [b - a for a, b in zip(pre, post)]
        summary.update({
            "by_stage": dict(Counter(r["stage_code"] for r in rows)),
            "consent_on_file_rows": sum(1 for r in rows if r["consent"]),
            "mean_pre": round(sum(pre) / n, 2), "mean_post": round(sum(post) / n, 2),
            "mean_gain": round(sum(gain) / n, 2),
            "mean_days_completed": round(sum(r["days"] for r in rows) / n, 2),
            "note": "小样本前后测均值差仅作描述，不构成因果或提分结论。",
        })
    (REPORTS / "pilot_status_v182.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # 同步 API：供 project_health 使用
    lines = [
        "# v1.82 真实试点状态",
        "",
        f"- 状态：**{summary['status']}**；真实学生记录：{n} 行；无效行：{len(invalid)}。",
        "- 空白台账：`reports/v1.18/pilot_data_template_v182.csv`（只有表头，0 条数据）。",
        "- 若完成真人采集，把填写后的文件另存为 `reports/v1.18/pilot_data_v182.csv`，重新运行 `python scripts/pilot_status_v182.py` 即可得到描述性汇总。",
        "",
        "## 当前含义",
        "- 在 `pilot_data_v182.csv` 出现真实数据前，项目只能声称“工具链已就绪、真实试点待开展”，不能声称“已验证学习效果”或“提分”。",
        "- 真实数据必须满足 `docs/REAL_PILOT_PROTOCOL_v1.82.md` 的知情同意、匿名编码与伦理边界；模板不含学生姓名或可识别信息。",
        "- 合成班级走查与 AI 模拟教师评审均 `synthetic=true / human_review=false`，不属于真实试点数据。",
        "",
    ]
    (ROOT / "docs" / "PILOT_STATUS_v1.82.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"status": summary["status"], "rows": n, "invalid": len(invalid)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())