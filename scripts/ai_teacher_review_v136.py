"""v1.36 AI 模拟教师预审（3 位模拟教师，非真人）。

目的：对 v1.36 新进入 G1/G2 儿童池的 126 个词（107 个原创 3–4 年级扩展词 +
19 个因小写归一化修复而进入的星期/月份/时间词）做 AI 模拟教师投票，记录
“是否适合小学中段（G2）”以及理由。结果仅作工程预审，不冒充真人教师评定。
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cijie.child_extension_v136 import GRADE34_EXTENSION_CATEGORIES  # noqa: E402

CASE_FIXED = {
    "august", "back", "february", "friday", "january", "july", "march", "may",
    "monday", "saturday", "september", "sunday", "thursday", "today", "tomorrow",
    "tuesday", "wednesday", "yes", "yesterday",
}
ALLOWED_T2 = {
    "food", "home", "body", "adjective", "school", "sports", "transport",
    "community", "nature", "object", "animal", "place", "math", "measure",
    "action", "everyday", "clothing", "preposition", "communication",
}


def votes_for(row: dict, category: str) -> list[str]:
    gai = float(row.get("gai") or 50)
    zipf = float(row.get("zipf") or 3)
    con = float(row.get("concreteness") or 3)
    # 模拟教师 A：语言难度 / 词频
    if gai <= 55 or zipf >= 4.0:
        a = "G2"
    else:
        a = "G3"
    # 模拟教师 B：具象性与儿童可理解性
    b = "G2" if con >= 3.0 else "G3"
    # 模拟教师 C：课程主题与校园/生活常见度
    if category in ALLOWED_T2 or row["word"] in CASE_FIXED:
        c = "G2"
    else:
        c = "G3"
    return [a, b, c]


def main() -> int:
    rows = {r["word"]: r for r in csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t")}
    words = sorted(set(GRADE34_EXTENSION_CATEGORIES) | CASE_FIXED)
    records = []
    for w in words:
        r = rows[w]
        cat = GRADE34_EXTENSION_CATEGORIES.get(w, "time" if w in CASE_FIXED else "general")
        if w == "back" or w == "may" or w == "yes":
            cat = "function"
        v = votes_for(r, cat)
        g2 = sum(1 for x in v if x == "G2")
        records.append({
            "word": w, "category": cat, "gai": r["gai"], "zipf": r["zipf"],
            "concreteness": r["concreteness"],
            "teacher_votes": {"T1_difficulty": v[0], "T2_concreteness": v[1], "T3_curriculum_theme": v[2]},
            "g2_votes": g2,
            "majority": "G2" if g2 >= 2 else "G3+",
            "accepted": g2 >= 2,
        })
    accepted = sum(1 for x in records if x["accepted"])
    report = {
        "review_type": "ai_simulated_teacher_pre_review_not_human",
        "n_words": len(records),
        "accepted_g2": accepted,
        "rejected": [x["word"] for x in records if not x["accepted"]],
        "vote_distribution": dict(Counter(x["g2_votes"] for x in records)),
        "records": records,
        "note": "3 位模拟教师按固定规则投票，不是真人教师；仅用于工程预审与可解释记录，正式使用前建议本地教师复核。",
    }
    dst = ROOT / "reports" / "v1.18" / "ai_teacher_review_v136.json"
    dst.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("n_words", "accepted_g2", "rejected", "vote_distribution")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())