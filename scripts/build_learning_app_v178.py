"""构建 v1.78 离线学习应用、学习包快照、300 词深度样板表与录音脚本。

用法：python scripts/build_learning_app_v178.py
输出：
- dist/cijie-learning-loop-v1.78.html（单文件离线应用，无外链、无第三方脚本）
- reports/v1.18/launch_pack_v178.json
- reports/v1.18/depth_a_300_v178.tsv
- reports/v1.18/audio_recording_script_v178.tsv
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.learning_loop_v178 import (  # noqa: E402
    LAUNCH_EXCLUDE_WORDS,
    LAUNCH_POS_QUOTAS,
    build_depth_a_rows,
    build_launch_pack,
    pack_stats,
)


def main() -> int:
    pack = build_launch_pack()
    stats = pack_stats(pack)
    reports = ROOT / "reports" / "v1.18"
    dist = ROOT / "dist"
    reports.mkdir(parents=True, exist_ok=True)
    dist.mkdir(parents=True, exist_ok=True)

    # 1) 单文件离线 HTML：把 JSON 嵌入模板；转义 </ 防止提前结束 script 标签。
    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v178.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("模板缺少数据占位符")
    html = template.replace("/*__CIJIE_DATA__*/null", payload)
    out_html = dist / "cijie-learning-loop-v1.78.html"
    out_html.write_text(html, encoding="utf-8", newline="\n")

    # 2) 学习包快照（数据和 HTML 同源）
    (reports / "launch_pack_v178.json").write_text(
        json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )

    # 3) 300 词深度样板 TSV
    rows = build_depth_a_rows(pack)
    fields = ["rank", "word", "grade_band", "pos", "gai", "zipf", "has_core", "has_usage",
              "sense_n", "phrase_n", "has_topic", "has_cloze_quiz", "a_depth_complete", "missing_layers"]
    with (reports / "depth_a_300_v178.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

    # 4) 原创录音脚本：不附带任何来源不清的音频；供后续真人录制或买断授权 TTS 使用。
    audio_fields = ["seq", "word", "ipa", "pos", "grade_band", "example_original", "example_zh",
                    "suggested_audio_filename", "rights_status"]
    with (reports / "audio_recording_script_v178.tsv").open("w", encoding="utf-8", newline="") as fh:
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

    # 5) 产物摘要
    summary = {
        "version": pack["version"],
        "synthetic": True,
        "human_review": False,
        "html_path": "dist/cijie-learning-loop-v1.78.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": __import__("hashlib").sha256(out_html.read_bytes()).hexdigest(),
        "pack_stats": stats,
        "pos_quotas": LAUNCH_POS_QUOTAS,
        "excluded_words_count": len(LAUNCH_EXCLUDE_WORDS),
        "excluded_words": sorted(LAUNCH_EXCLUDE_WORDS),
        "depth_a_rows": len(rows),
        "depth_a_both_sense_and_phrase": sum(1 for r in rows if r["sense_n"] > 0 and r["phrase_n"] > 0),
        "depth_a_complete": sum(1 for r in rows if r["a_depth_complete"]),
        "audio_script_rows": len(pack["cards"]),
        "audio_bundled_files": 0,
        "note": "HTML 单文件离线运行；不引用任何外部脚本/字体/图片/音频；所有内容与规则均为项目原创或 AI 辅助原创，仍待真人复核。",
    }
    (reports / "learning_loop_build_v178.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"html_bytes": summary["html_bytes"], "stats": stats,
                      "both": summary["depth_a_both_sense_and_phrase"], "complete": summary["depth_a_complete"]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())