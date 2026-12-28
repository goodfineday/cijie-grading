# -*- coding: utf-8 -*-
"""构建 v1.85 学习闭环 2.0 离线应用、学习包、指南与文档。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v185 import build_learning_pack_v185  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    pack = build_learning_pack_v185()
    if pack["version"] != cijie.__version__:
        raise SystemExit("learning pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v185.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v185.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-learning-loop-v1.85.html"
    write(out_html, html)

    cs = pack["course_summary"]
    cm = pack["course_map"]
    am = pack["audio_manifest_summary"]
    summary = {
        "version": pack["version"], "kind": "learning_app_build_v185",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.85.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "schema": pack["schema"], "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "core_words_total": cs["core_words_total"], "advanced_words_total": cs["advanced_words_total"],
        "total_course_words": cs["total_course_words"], "core_weeks_total": cs["core_weeks_total"],
        "advanced_weeks_total": cs["advanced_weeks_total"], "total_weeks": cs["total_weeks"],
        "stage_core_word_counts": {k: v["word_count"] for k, v in pack["stage_course_packs"].items()},
        "stage_advanced_word_counts": {k: v["word_count"] for k, v in pack["stage_advanced_packs"].items()},
        "placement_items": pack["placement"]["item_count"],
        "audio_manifest_rows": am["rows"], "bundled_audio_files": 0,
        "depth_supplement_rows": pack["depth_supplement_summary"]["rows"],
        "senior_core_stats": pack["depth_supplement_summary"]["senior_core_stats"],
        "readability_summary": pack["readability_summary"],
        "ai_panel_summary": pack["ai_panel_summary"],
        "course_map_totals": cm["totals"],
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v185.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")

    md = [
        "# 词阶 CiJie v1.85 学习闭环 2.0 指南（离线打印版）", "",
        "> 本指南为项目原创学习路径与工具说明，**不是官方课标、不是教材目录**，不声称官方覆盖率；"
        "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评分 0、真实学生数据 0，"
        "仍待真人教师复核与真实试点。", "",
        f"- 版本：{pack['version']}；主词库 15,753 词；六学段核心包 1,800 词 + 进阶包 {cs['advanced_words_total']:,} 词 = {cs['total_course_words']:,} 词，"
        f"共 {cs['total_weeks']} 周（核心 {cs['core_weeks_total']} 周 + 进阶 {cs['advanced_weeks_total']} 周）。",
        "- 课程连续性：每学段「核心 300 词 / 12 周 → 进阶包（G1/G2 100 词；G3–G7 300 词）→ 课程地图标出的拓展阅读」。",
        "- 每日闭环：42 题定级 → 选学段/课程包/周 → 每日 10–20 分钟计划（复习、错词、拼读、新词、听写、阅读、语言功能、输出、阅读问答、句内填空、跟读自评）。",
        "- 练习模式：听音选义、看词选义、听写、句内填空、看中文写英文；答对后可自选轻松/一般/吃力调整复习间隔。",
        "- 写作与跟读：写作草稿 + 自评清单；跟读可调用本机录音回放并自评（均为自评，不是自动评分或发音测评）。",
        "- 数据：支持导出/导入学习记录、多档案（多孩子/多班级）、打印学习单、离线教师班级报告。", "",
        "## 一、课程地图（核心 + 进阶）", "",
        "| 学段 | 年级带 | 学段词库 | 核心 | 进阶 | 课程覆盖 | 剩余拓展 | 核心/进阶周数 |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for s, c in zip(cm["stages"], [pack["stage_course_packs"][k] for k in pack["stage_course_packs"]]):
        md.append(f"| {s['name_zh']} | {'/'.join(s['grade_bands'])} | {s['stage_lexicon_words']} | {s['core_words']} | {s['advanced_words']} | {s['course_covered_words']}（{s['coverage_pct']}%） | {s['remaining_after_advanced']} | {s['core_weeks']} / {s['advanced_weeks']} |")
    md += ["", "> 课程地图是项目原创课程连续性设计，不是官方课标或教材目录；进阶包的分级阅读为核心包回看阅读。", "",
           "## 二、核心包深度与 G7 补充", ""]
    for code, sp in pack["stage_course_packs"].items():
        st = sp["stats"]
        md.append(f"- **{sp['name_zh']}（{'/'.join(sp['grade_bands'])}）**：核心 {sp['word_count']} 词，释义 {st['with_senses']}/{sp['word_count']}、短语 {st['with_phrases']}/{sp['word_count']}、用法 {st['with_usage']}/{sp['word_count']}、综合深度 {st['with_depth']}/{sp['word_count']}；进阶包 {pack['stage_advanced_packs'][code]['word_count']} 词（进阶深度 {pack['stage_advanced_packs'][code]['stats']['with_depth']}/{pack['stage_advanced_packs'][code]['word_count']}，如实披露）。")
    ds = pack["depth_supplement_summary"]
    md += ["", f"- G7 核心包补充：独立补充层 `{ds['source_layer']}` 共 {ds['rows']} 词，为 206 个缺综合深度词 + 4 个缺用法词补原创搭配短语与用法；高中核心包综合深度 {ds['senior_core_stats']['with_depth']}/300、用法 {ds['senior_core_stats']['with_usage']}/300、短语 {ds['senior_core_stats']['with_phrases']}/300、义项 {ds['senior_core_stats']['with_senses']}/300（义项仍为已知缺口，不冒充全覆盖）。", "",
           "## 三、42 题诊断与置信提示", "",
           "- 42 题（G1–G7 每带 6 题，三种题型各 2 题）；结果附粗略置信提示（临界/低/中/高，按与最近阈值距离计算，不是统计置信区间）。",
           "- 允许学生、家长或教师手动切换学段/课程包；定级只用于选择起点，不是标准化测评、不排名、不预测成绩。", "",
           "## 四、每日计划与学习闭环", "",
           "1. 复习到期词；2. 错词回炉；3. 拼读/听音热身；4. 今日目标词；5. 听写/拼写；6. 分级阅读；7. 语言功能输出；8. 本周输出任务；9. 阅读问答；10. 句内填空；11. 跟读自评。",
           "- 复习自评：答对后自选轻松（7–14 天）/一般（默认 3/7/14 天）/吃力（3 天）；答错次日再测。",
           "- 错因诊断：拼写、听辨、词义、语境、产出、语法、发音、其他；家长摘要显示规则统计与补救建议，不冒充诊断测评。", "",
           "## 五、读写说与产品化", "",
           "- 阅读问答：每周 2 个原创问答题，先写/说再展开参考答案，并可记录阅读自评（1–3）。",
           "- 句内填空：每周 5 题，从本周目标词例句挖空，四选一，计入练习记录与错因。",
           "- 写作工作台：按学段写作阶梯给出目标、任务、自评清单；草稿存本机，可打印学习单；不冒充自动评分。",
           "- 跟读自评：播放设备本地语音；浏览器支持时可录音回放并自评；录音不离开本机。",
           "- 多档案与备份：可新建多个学习档案、导出/导入学习记录 JSON；教师可粘贴/导入学生记录生成离线班级摘要。", "",
           "## 六、可解码性画像与 AI 模拟评审团", "",
           f"- 阅读画像：{pack['readability_summary']['passages']} 个周阅读行（核心 72 + 进阶回看 56）；平均目标词覆盖 {pack['readability_summary']['avg_target_word_coverage']}，平均词表内 token 比例 {pack['readability_summary']['avg_in_lexicon_token_ratio']}；目标词覆盖低于 20% 的周次 {pack['readability_summary']['low_target_coverage_rows']} 行——说明阅读与本周目标词重合偏低，已如实披露，建议先预教本周词卡再读。",
           f"- AI 模拟评审团（规则多视角，非真人、非大模型）：课程卡 {pack['ai_panel_summary']['cards']} 张，处置分布 {json.dumps(pack['ai_panel_summary']['action_counts'], ensure_ascii=False)}；375 行工作台建议 {json.dumps(pack['ai_panel_summary']['workbench_action_counts'], ensure_ascii=False)}，全部仅为建议，人工复核仍为 0。", "",
           "## 七、音频权属与边界", "",
           f"- 音频清单：{am['rows']} 行（单词 {am['word_rows']} + 例句 {am['sentence_rows']}，覆盖核心与进阶包）；随包音频 {am['bundled_audio_files']} 个。",
           "- 音频仍为 `pending_own_recording_or_buyout_license`；应用仅调用设备本地 speechSynthesis。",
           "- 全部内容为项目原创或 AI 辅助原创；AI 模拟不冒充真人；不宣称提分、不宣称绝对零法律风险；真实效度证据仍为 0。", ""]
    write(dist / "cijie-learning-loop-guide-v1.85.md", "\n".join(md))
    write(docs / "LEARNING_LOOP_v1.85.md", "\n".join(md))
    print(json.dumps({"version": pack["version"], "html_bytes": summary["html_bytes"], "html_sha256": summary["html_sha256"],
                      "total_course_words": summary["total_course_words"], "total_weeks": summary["total_weeks"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())