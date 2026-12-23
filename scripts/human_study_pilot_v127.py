"""真人研究工具箱 v1.27 扩大演练：3 名模拟评分者 × 300 条，45 名模拟学生 × 200 词，Bootstrap CI。

全部为 AI 模拟数据（synthetic），只验证「多评分者 + 置信区间」分析链路，不是真人研究。
用法：
    python scripts/human_study_pilot_v127.py
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

import human_study_real_analyze as real

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "reports" / "v1.18" / "human_study_kit"
DIMS = ["semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"]


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def _clip(x: float) -> int:
    return max(1, min(5, int(round(x))))


def main() -> None:
    template = list(csv.DictReader((KIT / "teacher_rating_template.csv").open("r", encoding="utf-8-sig", newline="")))
    rng = random.Random(20261227)
    rows: List[Dict[str, str]] = []
    for rater, severity in (("R1", 0.0), ("R2", -0.12), ("R3", 0.10)):
        for it in template:
            ex = it["example_original"].strip()
            words = len(ex.split())
            q = (int(hashlib.md5((it["word"] + "|" + ex).encode("utf-8")).hexdigest()[:8], 16) % 1000) / 1000.0
            base = 2.55 + 2.15 * q
            latent = {
                "semantic": base - (0.25 if words < 4 else 0.0),
                "collocation": base - abs(words - 8) * 0.10,
                "grammar": base,
                "grade_fit": base - (0.35 if it["grade_band"] in {"G6", "G7"} else 0.0),
                "neutrality": min(5.0, base + 0.15),
                "ip_safety": min(5.0, base + 0.20),
            }
            row = {"item_id": it["item_id"], "rater_id": rater}
            for d in DIMS:
                row[d] = str(_clip(latent[d] + severity + rng.gauss(0, 0.35)))
            rows.append(row)
    teacher_filled = KIT / "teacher_rating_pilot_v127_synthetic.csv"
    with teacher_filled.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["item_id", "rater_id"] + DIMS)
        w.writeheader()
        w.writerows(rows)

    lex = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    rng_np = np.random.default_rng(20261228)
    idx = rng_np.choice(len(lex), size=200, replace=False)
    words = [lex[i] for i in idx]
    difficulty = np.array([(float(w["cji"]) - 60.0) / 15.0 for w in words])
    ability = rng_np.normal(0, 1, 45)
    p1 = _sigmoid(ability[:, None] - difficulty[None, :])
    t1 = (rng_np.random(p1.shape) < p1).astype(int)
    t2 = (rng_np.random(p1.shape) < p1).astype(int)
    student_filled = KIT / "student_retest_pilot_v127_synthetic.csv"
    with student_filled.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["student_code", "word", "time1_0_1", "time2_0_1", "interval_weeks"])
        for s in range(45):
            for j, lr in enumerate(words):
                w.writerow([f"S{s+1:03d}", lr["word"], t1[s, j], t2[s, j], "4"])

    teacher = real.analyze_teacher(teacher_filled, n_boot=200, seed=20261229)
    student = real.analyze_student(student_filled, n_boot=200, seed=20261229)
    teacher["is_real_data"] = False
    teacher["synthetic_pilot"] = True
    student["is_real_data"] = False
    student["synthetic_pilot"] = True
    out: Dict[str, Any] = {
        "framework": "HumanStudyPilot-1.1",
        "synthetic_pilot": True,
        "is_real_data": False,
        "disclaimer": "本文件由 AI 模拟填写，只用于验证多评分者、重测与 Bootstrap CI 分析链路，不得作为真人研究结果。",
        "teacher": teacher,
        "student": student,
        "files": {
            "teacher_filled_synthetic": str(teacher_filled),
            "student_filled_synthetic": str(student_filled),
        },
    }
    out_path = ROOT / "reports" / "v1.18" / "human_study_pilot_v127.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"teacher_overall": teacher["overall"], "teacher_bootstrap": teacher.get("bootstrap"),
                      "student": {k: v for k, v in student.items() if k != "bootstrap"},
                      "student_bootstrap": student.get("bootstrap")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()