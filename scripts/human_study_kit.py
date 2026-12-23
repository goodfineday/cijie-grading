"""生成真人研究工具箱（v1.25）：空白评分表、重测记录表、知情同意模板与分析说明。

这些文件是给真实教师/学生采集数据用的；AI 模拟结果只用于预演，不能填入后冒充真人。
用法：
    python scripts/human_study_kit.py --out-dir reports/v1.18/human_study_kit
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path
from typing import Dict, List

from cijie.core_content import CORE_ENTRIES

DIMENSIONS = ["semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"]


def sample_items(n: int = 300, seed: int = 20261225) -> List[Dict[str, str]]:
    rng = random.Random(seed)
    by_grade: Dict[str, List[Dict[str, str]]] = {}
    for e in CORE_ENTRIES:
        by_grade.setdefault(e.get("grade_band", ""), []).append(e)
    grades = sorted(by_grade)
    per = n // len(grades)
    out: List[Dict[str, str]] = []
    for g in grades:
        out.extend(rng.sample(by_grade[g], min(per, len(by_grade[g]))))
    rest = [e for e in CORE_ENTRIES if e not in out]
    rng.shuffle(rest)
    if len(out) < n:
        out.extend(rest[: n - len(out)])
    return out[:n]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=Path("reports/v1.18/human_study_kit"))
    ap.add_argument("--n-items", type=int, default=300)
    args = ap.parse_args()
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    items = sample_items(args.n_items)
    with (out / "teacher_rating_template.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["item_id", "grade_band", "word", "meaning_zh", "example_original", "rater_id"] + DIMENSIONS
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for i, e in enumerate(items, 1):
            w.writerow({
                "item_id": f"item_{i:03d}",
                "grade_band": e.get("grade_band", ""),
                "word": e["word"],
                "meaning_zh": e["meaning_zh"],
                "example_original": e["example_original"],
                "rater_id": "R1_or_R2",
                **{d: "" for d in DIMENSIONS},
            })
    with (out / "student_retest_template.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["student_code", "word", "time1_0_1", "time2_0_1", "interval_weeks"])
        for i in range(1, 46):
            w.writerow([f"S{i:03d}", "", "", "", "4"])
    (out / "CONSENT_TEMPLATE.md").write_text(
        """# 知情同意与匿名化模板（需学校/律师按当地要求调整）

- 研究目的：检查英语词汇释义/例句的适龄性与学习稳定性，不评价个人能力。
- 参与内容：教师独立评分约 300 条；学生完成两次词义判断，间隔约 4 周。
- 自愿与退出：可随时退出，不影响成绩或教学安排。
- 数据最小化：只记录匿名编号、年级与作答结果；不收集姓名、手机号、身份证号、住址。
- 保存与销毁：原始表仅研究负责人可访问，研究结束后按约定时间删除。
- 联系人与投诉渠道：由实施学校/机构填写。

> 说明：本模板不是法律意见，正式使用前请由学校或律师审核。
""",
        encoding="utf-8",
    )
    (out / "README.md").write_text(
        """# 真人研究工具箱（v1.25）

1. `teacher_rating_template.csv`：把 `rater_id` 分别填 `R1`、`R2`，两位教师各自独立盲评；6 个维度填 1–5 整数。
2. `student_retest_template.csv`：每行一名学生的一个词，`time1_0_1`/`time2_0_1` 填 0 或 1，匿名编号配对。
3. 采集完成后运行：

```powershell
$env:PYTHONPATH='F:\\词汇分级\\src'
python scripts\\human_study_real_analyze.py `
  --teacher reports\\v1.18\\human_study_kit\\teacher_rating_filled.csv `
  --student reports\\v1.18\\human_study_kit\\student_retest_filled.csv `
  --out reports\\v1.18\\human_study_real_result.json
```

4. 分析脚本会拒绝含空值、非 1–5 分或没有两名评分者的文件，并输出 α/ICC、重测 ICC 与 SEM。
5. 请勿把 `ai_human_study_v124/v125` 的模拟结果当成真人结果提交。
""",
        encoding="utf-8",
    )
    print(f"kit written: {out} ({len(items)} items)")


if __name__ == "__main__":
    main()