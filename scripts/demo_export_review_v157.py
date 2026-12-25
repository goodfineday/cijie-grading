"""v1.57 演示：生成多端导出包与复习计划，并写出可审计演示报告。

默认输出：
- dist/demo_v157_export/           实际导出文件与 ZIP（构建产物，不强制入库）
- docs/DEMO_EXPORT_REVIEW_v1.57.md 演示摘要（入库）
- reports/v1.18/demo_export_manifest_v157.json 机器可读摘要（入库）

用法：python scripts/demo_export_review_v157.py
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

from cijie.exporters import export_learning_pack
from cijie.review import apply_responses, build_daily_plan, diagnose_state, init_learner_state, render_plan_markdown

ROOT = Path(__file__).resolve().parent.parent
DEMO_DATE = "2026-12-25"
PLAN_DATE = "2026-12-22"
DEMO_WORDS = [
    "apple", "water", "family", "school", "library", "morning", "animal", "garden",
    "weather", "environment", "protect", "improve", "culture", "healthy", "tradition",
]
RESPONSES = [
    {"word": "apple", "correct": "1", "date": "2026-12-18"},
    {"word": "apple", "correct": "1", "date": "2026-12-19"},
    {"word": "apple", "correct": "1", "date": "2026-12-20"},
    {"word": "environment", "correct": "0", "error_type": "spelling", "date": "2026-12-18"},
    {"word": "environment", "correct": "1", "date": "2026-12-19"},
    {"word": "environment", "correct": "1", "date": "2026-12-20"},
    {"word": "environment", "correct": "1", "date": "2026-12-21"},
    {"word": "protect", "correct": "0", "error_type": "meaning", "date": "2026-12-18"},
    {"word": "protect", "correct": "0", "error_type": "meaning", "date": "2026-12-19"},
    {"word": "protect", "correct": "1", "date": "2026-12-20"},
    {"word": "improve", "correct": "1", "date": "2026-12-18"},
    {"word": "improve", "correct": "1", "date": "2026-12-19"},
    {"word": "improve", "correct": "0", "error_type": "spelling", "date": "2026-12-20"},
    {"word": "improve", "correct": "1", "date": "2026-12-21"},
    {"word": "culture", "correct": "1", "date": "2026-12-19"},
    {"word": "culture", "correct": "1", "date": "2026-12-20"},
    {"word": "healthy", "correct": "0", "error_type": "pronunciation", "date": "2026-12-20"},
    {"word": "healthy", "correct": "1", "date": "2026-12-21"},
    {"word": "tradition", "correct": "1", "date": "2026-12-20"},
    {"word": "tradition", "correct": "1", "date": "2026-12-21"},
]


def build_report() -> Dict[str, Any]:
    demo_dir = ROOT / "dist" / "demo_v157_export"
    if demo_dir.exists():
        shutil.rmtree(demo_dir)
    demo_dir.mkdir(parents=True, exist_ok=True)
    export_dir = demo_dir / "my_words"
    export_result = export_learning_pack(
        words=DEMO_WORDS,
        out_dir=export_dir,
        formats=("json", "csv", "anki", "quizlet", "xlsx", "html", "miniprogram"),
        bundle=True,
        generated_at=DEMO_DATE,
    )
    manifest = export_result["manifest"]

    state = init_learner_state("demo_student_01", preset="junior_core", created_at="2026-12-18")
    updated = apply_responses(state, RESPONSES, as_of="2026-12-21")
    state = updated["state"]
    diag = diagnose_state(state, top_n=10)
    plan = build_daily_plan(state, as_of=PLAN_DATE, new_limit=8, review_limit=20, weak_limit=5)
    plan_md = render_plan_markdown(plan)
    (demo_dir / "review_plan.md").write_text(plan_md, encoding="utf-8")
    (demo_dir / "learner_state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "version": export_result["manifest"]["version"],
        "demo_date": DEMO_DATE,
        "plan_date": PLAN_DATE,
        "export": {
            "count": export_result["count"],
            "unknown_words": export_result["unknown_words"],
            "formats": export_result["formats"],
            "files": {k: v for k, v in manifest["files"].items()},
            "bundle_bytes": Path(export_result["bundle"]).stat().st_size if export_result.get("bundle") else None,
            "synthetic": manifest["synthetic"],
            "human_review": manifest["human_review"],
            "is_official_curriculum": manifest["is_official_curriculum"],
        },
        "review": {
            "learner_id": state["learner_id"],
            "n_cards": len(state["cards"]),
            "applied": updated["summary"]["applied"],
            "error_counts": updated["summary"]["error_counts"],
            "diagnosis_summary": diag["summary"],
            "weak_words": [w["word"] for w in diag["weak_words"]],
            "plan_counts": plan["counts"],
            "due_words": [d["word"] for d in plan["due"]],
            "weak_plan_words": [w["word"] for w in plan["weak"]],
            "new_words": [w["word"] for w in plan["new"]],
        },
    }
    return {"summary": summary, "export_result": export_result, "state": state, "diag": diag, "plan": plan, "plan_md": plan_md}


def render_markdown(bundle: Dict[str, Any]) -> str:
    s = bundle["summary"]
    export = s["export"]
    rev = s["review"]
    plan = bundle["plan"]
    lines: List[str] = []
    lines.append("# 多端学习导出与复习闭环演示（v1.57）")
    lines.append("")
    lines.append("本报告由 `python scripts/demo_export_review_v157.py` 生成，使用 **15 词**样例与 20 条匿名模拟作答记录；所有内容为项目自有词库导出或合成演示，**没有真实学生数据**。")
    lines.append("")
    lines.append("## 一、多端导出演示（15 词）")
    lines.append("")
    lines.append(f"- 来源：自定义词表（15 词，未匹配 {len(export['unknown_words'])} 个）；生成日期：{s['demo_date']}。")
    lines.append(f"- 生成格式：{', '.join(export['formats'])}；共计 {len(export['files'])} 个文件；ZIP 大小 {export['bundle_bytes']} 字节。")
    lines.append("- 导出内容覆盖：Anki 可导入 TSV、Quizlet 两列 TSV、XLSX 工作簿、A4 打印 HTML、JSON、CSV 与小程序离线包。")
    lines.append("")
    lines.append("| 文件 | 字节数 | SHA-256（前 16 位） |")
    lines.append("|---|---:|---|")
    for name, meta in export["files"].items():
        lines.append(f"| `{name}` | {meta['bytes']} | `{meta['sha256'][:16]}` |")
    lines.append("")
    lines.append("## 二、间隔复习与错词诊断演示")
    lines.append("")
    lines.append(f"- 匿名学习者：`{rev['learner_id']}`；作答记录 {rev['applied']} 条；状态词卡 {rev['n_cards']} 张。")
    lines.append(f"- 错因计数：{json.dumps(rev['error_counts'], ensure_ascii=False)}；诊断汇总：{json.dumps(rev['diagnosis_summary'], ensure_ascii=False)}。")
    lines.append(f"- 薄弱词：{', '.join(rev['weak_words']) or '无'}。")
    lines.append("")
    lines.append(f"计划日期 `{s['plan_date']}`：总计 **{rev['plan_counts']['total']}**（到期复习 {rev['plan_counts']['due']} / 薄弱词 {rev['plan_counts']['weak']} / 新词 {rev['plan_counts']['new']}）。")
    lines.append("")
    lines.append("| 模块 | 单词 |")
    lines.append("|---|---|")
    lines.append(f"| 到期复习 | {', '.join(rev['due_words']) or '无'} |")
    lines.append(f"| 薄弱词 | {', '.join(rev['weak_plan_words']) or '无'} |")
    lines.append(f"| 今日新词 | {', '.join(rev['new_words']) or '无'} |")
    lines.append("")
    lines.append("复习规则为项目原创透明阶段表（1/3/7/14/30/60 天）：第一次答对从未掌握进入初识，之后逐级前进；答错降两级并次日重来。完整计划见演示运行目录 `dist/demo_v157_export/review_plan.md`。")
    lines.append("")
    lines.append("## 三、复现命令")
    lines.append("")
    lines.append("```bash")
    lines.append("PYTHONPATH=src python scripts/demo_export_review_v157.py")
    lines.append("# 或直接使用 CLI：")
    lines.append("cijie export --words \"apple, water, family\" --out exports/demo")
    lines.append("cijie review init --learner-id demo_student_01 --preset junior_core --state var/demo.json")
    lines.append("cijie review update --state var/demo.json --input responses.csv")
    lines.append("cijie review plan --state var/demo.json --out var/plan.md --json-out var/plan.json")
    lines.append("```")
    lines.append("")
    lines.append("## 四、边界声明")
    lines.append("")
    lines.append("- 11 档学段预设是项目原创可配置预设，**不是官方课标**、教材或考试范围。")
    lines.append("- 释义/例句/用法与导出内容为 AI 辅助原创内容，标注 `synthetic=true / human_review=false`；错因仅用于安排复习，不替代教师判断。")
    lines.append("- Anki/Quizlet/XLSX 文件是可导入的本地导出文件，不包含第三方模板、媒体或受版权保护内容。")
    lines.append("- 当前仍没有真实学生数据；真实效度、真人教师双评、律师意见、软著、商标与 Zenodo DOI 尚未完成，不宣称绝对零法律风险。")
    return "\n".join(lines) + "\n"


def main() -> int:
    bundle = build_report()
    md = render_markdown(bundle)
    docs_path = ROOT / "docs" / "DEMO_EXPORT_REVIEW_v1.57.md"
    docs_path.write_text(md, encoding="utf-8")
    json_path = ROOT / "reports" / "v1.18" / "demo_export_manifest_v157.json"
    json_path.write_text(json.dumps(bundle["summary"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {docs_path}")
    print(f"wrote {json_path}")
    print(f"demo dir: {ROOT / 'dist' / 'demo_v157_export'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())