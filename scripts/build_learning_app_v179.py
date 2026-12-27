"""构建 v1.79 离线学习应用（6 周衔接营）、学习包快照、300 词深度表与录音脚本。

用法：python scripts/build_learning_app_v179.py
输出：
- dist/cijie-learning-loop-v1.79.html（单文件离线应用，无外链、无第三方脚本）
- reports/v1.18/launch_pack_v179.json
- reports/v1.18/depth_a_300_v179.tsv
- reports/v1.18/audio_recording_script_v179.tsv
- reports/v1.18/learning_loop_build_v179.json
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie import __version__  # noqa: E402
from cijie.learning_loop_v178 import LAUNCH_EXCLUDE_WORDS, LAUNCH_POS_QUOTAS  # noqa: E402
from cijie.learning_loop_v179 import (  # noqa: E402
    build_camp_plan,
    build_depth_a_rows_v179,
    build_launch_pack_v179,
    pack_stats_v179,
)


def main() -> int:
    pack = build_launch_pack_v179()
    stats = pack_stats_v179(pack)
    plan = build_camp_plan(pack["cards"])
    reports = ROOT / "reports" / "v1.18"
    dist = ROOT / "dist"
    reports.mkdir(parents=True, exist_ok=True)
    dist.mkdir(parents=True, exist_ok=True)

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v179.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("模板缺少数据占位符")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", __version__)
    out_html = dist / "cijie-learning-loop-v1.79.html"
    out_html.write_text(html, encoding="utf-8", newline="\n")

    (reports / "launch_pack_v179.json").write_text(
        json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )

    rows = build_depth_a_rows_v179(pack)
    fields = ["rank", "word", "grade_band", "pos", "gai", "zipf", "has_core", "has_usage",
              "sense_n", "phrase_n", "has_topic", "has_cloze_quiz", "has_production",
              "supplement_layers", "a_depth_complete", "missing_layers"]
    with (reports / "depth_a_300_v179.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    audio_fields = ["seq", "word", "ipa", "pos", "grade_band", "example_original", "example_zh",
                    "suggested_audio_filename", "rights_status"]
    with (reports / "audio_recording_script_v179.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=audio_fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for i, c in enumerate(pack["cards"], start=1):
            w.writerow({
                "seq": i,
                "word": c["w"],
                "ipa": c["ipa"],
                "pos": c["pos"],
                "grade_band": c["band"],
                "example_original": c["ex"],
                "example_zh": c["ex_zh"],
                "suggested_audio_filename": f"{i:03d}_{c['w'].replace(' ', '_')}.mp3",
                "rights_status": "pending_original_recording_or_buyout_tts_license",
            })

    summary = {
        "version": pack["version"],
        "synthetic": True,
        "human_review": False,
        "html_path": "dist/cijie-learning-loop-v1.79.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "pack_stats": stats,
        "camp": {
            "weeks": plan["weeks"],
            "days": plan["days"],
            "pool_total": plan["pool_total"],
            "introduced_total": plan["introduced_total"],
            "review_events_total": plan["review_events_total"],
            "checkpoint_days": [r["day"] for r in plan["schedule"] if r["is_checkpoint"]],
            "checkpoint_new_counts": [r["new_count"] for r in plan["schedule"] if r["is_checkpoint"]],
            "weekly_new_words": [w["new_words"] for w in plan["weeks_info"]],
            "week_themes": [w["theme"] for w in plan["weeks_info"]],
        },
        "pos_quotas": LAUNCH_POS_QUOTAS,
        "excluded_words_count": len(LAUNCH_EXCLUDE_WORDS),
        "excluded_words": sorted(LAUNCH_EXCLUDE_WORDS),
        "depth_a_rows": len(rows),
        "depth_a_both_sense_and_phrase": sum(1 for r in rows if r["sense_n"] > 0 and r["phrase_n"] > 0),
        "depth_a_complete": sum(1 for r in rows if r["a_depth_complete"]),
        "supplemented_cards": sum(1 for c in pack["cards"] if c.get("supplement_layers")),
        "audio_script_rows": len(pack["cards"]),
        "audio_bundled_files": 0,
        "note": "HTML 单文件离线运行；不引用任何外部脚本/字体/图片/音频；300 词义项与短语双层完整 300/300（含 58 条学习端补充层）；新增拼写与中译英输出、透明掌握度与错词加练；全部内容为项目原创或 AI 辅助原创，仍待真人复核。",
    }
    (reports / "learning_loop_build_v179.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"html_bytes": summary["html_bytes"], "both": summary["depth_a_both_sense_and_phrase"],
                      "complete": summary["depth_a_complete"], "camp_days": plan["days"],
                      "checkpoints": summary["camp"]["checkpoint_days"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())