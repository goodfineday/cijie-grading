# -*- coding: utf-8 -*-
"""构建 v1.82 学段成长与听说训练离线应用、学段包、打印版指南与文档。

输出：
- dist/cijie-stage-paths-v1.82.html（单文件离线，无外链、无第三方脚本）
- dist/cijie-stage-path-guide-v1.82.md
- reports/v1.18/stage_pack_v182.json
- reports/v1.18/stage_app_build_v182.json
- docs/STAGE_PATHS_v1.82.md
- docs/LISTENING_LAB_v1.82.md
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v182 import (  # noqa: E402
    PHONICS_SUPPORT,
    STAGE_PATHS,
    WRITING_PROGRESSION,
    build_stage_pack_v182,
    stage_paths,
)


def main() -> int:
    pack = build_stage_pack_v182()
    if pack["version"] != cijie.__version__:
        raise SystemExit("stage pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    for d in (reports, docs, dist):
        d.mkdir(parents=True, exist_ok=True)

    (reports / "stage_pack_v182.json").write_text(
        json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )

    template = (ROOT / "src" / "cijie" / "templates" / "stage_paths_v182.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-stage-paths-v1.82.html"
    out_html.write_text(html, encoding="utf-8", newline="\n")

    lab = pack["listening_lab"]
    summary = {
        "version": pack["version"],
        "kind": "stage_app_build_v182",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "html_path": "dist/cijie-stage-paths-v1.82.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "stage_count": len(pack["stage_paths"]),
        "stages": [s["code"] for s in pack["stage_paths"]],
        "stage_plan_weeks": {k: v["weeks"] for k, v in pack["stage_plans"].items()},
        "lexicon_words_by_stage": {s["code"]: s["lexicon_words"] for s in pack["stage_paths"]},
        "lexicon_words_total": sum(s["lexicon_words"] for s in pack["stage_paths"]),
        "listening_item_count": lab["item_count"],
        "listening_modes": lab["modes"],
        "phonics_support_count": len(pack["phonics_support"]),
        "writing_levels": len(pack["writing_progression"]),
        "bundled_audio_files": 0,
        "audio_policy": lab["audio_policy"],
        "source_pack_version": pack["source_pack_version"],
        "boundary": pack["boundary"],
    }
    (reports / "stage_app_build_v182.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    # 打印版学段指南
    md = [
        "# 词阶 CiJie v1.82 学段成长路径指南（离线打印版）",
        "",
        "> 本指南为项目原创学段能力梯度设计，**不是官方课标、不是教材目录**，不声称官方覆盖率；"
        "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），仍待真人教师复核与真实试点。",
        "",
        f"- 版本：{pack['version']}；学段路径：{len(pack['stage_paths'])} 条；覆盖主词库 {summary['lexicon_words_total']:,} 词（按 G 段不重叠划分）。",
        "- 使用方式：先用 12 题定级确定起点，再选对应学段路径；每天 10–20 分钟，每周 5 天，12 周为完整周期。",
        "- 12 题定级结果映射：G1 小学低年级 / G2 小学中年级 / G3 小学高年级 / G4 小初衔接 / G5–G6 初中 / G7 高中。",
        "",
        "## 一、六条学段路径",
        "",
        "| 学段 | 对应 G 段 | 词量 | 建议时长 | 核心重点 |",
        "|---|---|---:|---|---|",
    ]
    for s in stage_paths():
        md.append(f"| {s['name_zh']} | {' / '.join(s['grade_bands'])} | {s['lexicon_words']:,} | "
                  f"每周 {s['weekly_days']} 天 · 每天约 {s['daily_minutes']} 分钟 | {'、'.join(s['focus'])} |")
    md += ["", "## 二、每条路径的 can-do 与出口证据", ""]
    for s in stage_paths():
        md += [f"### {s['name_zh']}（{s['code']}）", "",
               f"- 参考定位：{s['cefr_hint']}（仅参考，不构成官方对应）",
               "- 学完能做到：", *[f"  - {x}" for x in s["can_do"]],
               "- 阶段出口证据：", *[f"  - {x}" for x in s["exit_criteria"]],
               f"- 定级建议：{s['placement_rule']}",
               f"- 教学提示：{s['notes']}", ""]
    md += ["## 三、12 周主题顺序（原创主题，不是教材单元）", ""]
    for s in stage_paths():
        md.append(f"- **{s['name_zh']}**：" + " → ".join(s["sample_topics"]))
    md += [
        "", "## 四、每日 10–20 分钟五步循环", "",
        "1. 复习到期词；2. 听音/拼读热身；3. 学习少量新词；4. 拼写或听写；5. 读/说/写输出。",
        "",
        "## 五、边界", "",
        "- 学段路径是原创能力梯度，不是官方课标或教材配套；不用于分班、排名或预测考试成绩。",
        "- 真实学生数据 0、真人教师评分 0；待按 `docs/REAL_PILOT_PROTOCOL_v1.82.md` 开展真实试点。",
        "",
    ]
    (dist / "cijie-stage-path-guide-v1.82.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    (docs / "STAGE_PATHS_v1.82.md").write_text("\n".join(md), encoding="utf-8", newline="\n")

    lab_md = [
        "# v1.82 离线听说训练（Listening Lab）说明",
        "",
        f"- 版本：{pack['version']}；数据来源：v1.81 300 词学习包（{pack['source_cards']} 张词卡）。",
        f"- 题量：{lab['item_count']} 组 × 3 种模式 = {lab['item_count'] * 3} 道离线练习数据。",
        "- 三种模式：",
        "  1. **听音选词**：播放英文单词，从 4 个英文词中选出听到的词；",
        "  2. **听句选义**：播放原创意例句，从 4 个中文译文中选出最接近的意思；",
        "  3. **听写**：播放英文单词，输入正确拼写，显示字母数与首字母提示。",
        "",
        "## 音频与权利边界",
        "",
        "- `bundled_audio_files=0`：不随包分发任何 `.mp3/.wav/.m4a/.ogg/.opus/.aac` 文件。",
        "- 应用只调用浏览器/设备本地 `speechSynthesis`；不同设备、浏览器或系统是否提供英文语音及音质不同。",
        "- 若设备没有可用英文语音，应用会显示文本作为降级，并明确提示。",
        "- 本功能不做语音识别、不评分发音、不宣称口语流利度或听说能力已提升。",
        "- 后续若要交付稳定音质，需按 `docs/AUDIO_PLAN_v1.81.md` 推进原创录音或合法买断 TTS，并另行记录权利状态。",
        "",
        "## 与 300 词包 / 6 周课程的关系",
        "",
        "- 听力训练直接复用 v1.81 的 300 词、原创意例句与中文译文，不新增外部语料。",
        "- 可作为 6 周旗舰课程的每日热身，也可配合 v1.82 学段 12 周路径使用。",
        "- 练习记录只保存在本机浏览器 localStorage，可导出 JSON；不含真实身份信息。",
        "",
    ]
    (docs / "LISTENING_LAB_v1.82.md").write_text("\n".join(lab_md), encoding="utf-8", newline="\n")

    print(json.dumps({"html_bytes": summary["html_bytes"], "sha": summary["html_sha256"][:16],
                      "stages": summary["stage_count"], "listening_items": summary["listening_item_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())