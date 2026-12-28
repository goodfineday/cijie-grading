# -*- coding: utf-8 -*-
"""构建 v1.84 学段课程学习应用、学习包、打印版指南与文档。

输出：
- dist/cijie-learning-loop-v1.84.html
- dist/cijie-learning-loop-guide-v1.84.md
- reports/v1.18/learning_pack_v184.json
- reports/v1.18/learning_app_build_v184.json
- docs/LEARNING_LOOP_v1.84.md
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v184 import build_learning_pack_v184  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    pack = build_learning_pack_v184()
    if pack["version"] != cijie.__version__:
        raise SystemExit("learning pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v184.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v184.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-learning-loop-v1.84.html"
    write(out_html, html)

    am = pack["audio_manifest_summary"]
    cs = pack["course_summary"]
    packs = pack["stage_course_packs"]
    summary = {
        "version": pack["version"],
        "kind": "learning_app_build_v184",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.84.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "schema": pack["schema"],
        "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "course_words_total": cs["total_course_words"],
        "words_per_stage": cs["words_per_stage"],
        "weeks_per_stage": cs["weeks_per_stage"],
        "total_reading_weeks": cs["total_reading_weeks"],
        "stage_word_counts": {k: v["word_count"] for k, v in packs.items()},
        "stage_week_counts": {k: len(v["weeks"]) for k, v in packs.items()},
        "capability_dimensions": len(pack["capability_map"][0]["dimensions"]),
        "entry_routes": len(pack["entry_routes"]),
        "placement_items": pack["placement"]["item_count"],
        "review_intervals": pack["review_policy"]["intervals_days"],
        "audio_manifest_rows": am["rows"],
        "bundled_audio_files": 0,
        "semantic_rubric_dimensions": len(pack["semantic_rubric"]),
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v184.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")

    md = [
        "# 词阶 CiJie v1.84 学段课程学习闭环指南（离线打印版）",
        "",
        "> 本指南为项目原创学习路径与工具说明，**不是官方课标、不是教材目录**，不声称官方覆盖率；"
        "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评分 0、真实学生数据 0，"
        "仍待真人教师复核与真实试点。",
        "",
        f"- 版本：{pack['version']}；覆盖主词库 15,753 词；六学段课程包各 300 词、共 {cs['total_course_words']:,} 词，每学段 12 周 × 25 词，12 周均绑定分级阅读、拼读专项、语言功能与输出任务。",
        "- 使用顺序：42 题诊断定级 → 选择学段 → 选择学习周 → 每日 10–20 分钟计划 → 练习（听音选义/看词选义/听写）→ 查看掌握度与家长摘要。",
        "- 复习节奏：答对间隔 3 / 7 / 14 天（连续答对依次延长），答错次日再测；到期词优先于新词。",
        "",
        "## 一、六学段课程包（每学段 300 词 / 12 周）",
        "",
    ]
    for code, sp in packs.items():
        st = sp["stats"]
        md += [f"### {sp['name_zh']}（{' / '.join(sp['grade_bands'])}）", "",
               f"- 目标词：{sp['word_count']} 个；周数：{sp['weeks_count']}；每周：{sp['week_words']} 词；每天约 {sp['daily_minutes']} 分钟。",
               f"- 深度覆盖：释义 {st['with_senses']}/300、短语 {st['with_phrases']}/300、用法 {st['with_usage']}/300、综合深度 {st['with_depth']}/300。",
               f"- 课程绑定：阅读周 {st['weeks_with_passage']}/12、拼读周 {st['weeks_with_phonics']}/12、语言功能周 {st['weeks_with_language_focus']}/12、输出任务周 {st['weeks_with_output_task']}/12。",
               "- 12 周主题：" + "；".join(f"第{w['week']}周 {w['theme']}（《{w['passage']['title']}》）" for w in sp["weeks"]), ""]
    md += ["## 二、六学段能力图谱（7 维度）", ""]
    dim_labels = {
        "listening": "听", "speaking": "说", "reading": "读", "writing": "写",
        "vocabulary": "词汇", "grammar_pragmatics": "语法语用", "learning_strategy": "学习策略",
    }
    for cap in pack["capability_map"]:
        md += [f"### {cap['name_zh']}（{' / '.join(cap['grade_bands'])}）", ""]
        for k, v in cap["dimensions"].items():
            md.append(f"- **{dim_labels.get(k, k)}**：{v}")
        md.append("")
    md += ["## 三、四条多入口路径", ""]
    for r in pack["entry_routes"]:
        md += [f"### {r['name_zh']} → {r['entry_stage']}", "", f"- 适用：{r['grade_note']}",
               f"- 诊断重点：{'、'.join(r['diagnostic_focus'])}", f"- 衔接方案：{r['bridge_plan']}", ""]
    md += ["## 四、42 题诊断定级", "",
           "- 题量：G1–G7 每带 6 题，共 42 题；题型为词义辨析、看义选词、句内填空。",
           "- 阈值：≥36 高中 / ≥30 初中 / ≥24 小初衔接 / ≥18 小学高年级 / ≥12 小学中年级 / <12 小学低年级。",
           "- 边界：定级只用于选择课程起点，不是标准化测评，不用于分班、排名或预测考试成绩。", "",
           "## 五、每日计划与输出任务", "",
           "1. 复习到期词；2. 错词回炉；3. 拼读/听音热身；4. 本周今日 5 个主题目标词；5. 听写/拼写；6. 本学段分级阅读；7. 语言功能输出；8. 本周输出任务。", "",
           "## 六、家长摘要与教师离线班级报告", "",
           "- 家长摘要只汇总本机练习记录：已接触、已掌握、正确率、到期复习与错词；不比较分数、不排名。",
           "- 教师班级报告在浏览器本地汇总匿名导出记录，呈现学生数、平均正确率、学段分布与到期复习量；不上传服务器。", "",
           "## 七、音频权属与生产计划", "",
           f"- 清单：{am['rows']} 行（单词 {am['word_rows']} + 例句 {am['sentence_rows']}）；随包音频文件：{am['bundled_audio_files']}。",
           "- 当前状态：pending_own_recording_or_buyout_license；应用只调用设备本地 speechSynthesis，无英文语音时显示文本降级。",
           "- 若需稳定音质，按原创录音或合法买断 TTS 推进并记录权属，不使用来源不明音频。", "",
           "## 八、边界", "",
           "- 全部内容为项目原创或 AI 辅助原创；AI 模拟不冒充真人教师或真实学生。",
           "- 不宣称提分、不宣称绝对零法律风险；真实效度证据仍为 0，待在真人教师复核与真实试点后更新。", ""]
    write(dist / "cijie-learning-loop-guide-v1.84.md", "\n".join(md))
    write(docs / "LEARNING_LOOP_v1.84.md", "\n".join(md))
    print(json.dumps({"version": pack["version"], "html_bytes": summary["html_bytes"],
                      "html_sha256": summary["html_sha256"], "placement_items": summary["placement_items"],
                      "course_words_total": summary["course_words_total"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())