# -*- coding: utf-8 -*-
"""构建 v1.86 学习闭环 3.0：词境读本、四维掌握、学段限时计划、写作规则反馈与离线应用。"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v186 import (  # noqa: E402
    audit_readability_v186,
    build_audio_manifest_v186,
    build_course_packs_v186,
    build_advanced_packs_v186,
    build_grammar_scope_v186,
    build_learning_pack_v186,
    build_speaking_rubric_v186,
    build_writing_rubric_v186,
    precheck_weekly_readers_v186,
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    write(path, buf.getvalue())


def main() -> int:
    pack = build_learning_pack_v186()
    if pack["version"] != cijie.__version__:
        raise SystemExit("learning pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v186.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v186.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-learning-loop-v1.86.html"
    write(out_html, html)

    core = build_course_packs_v186()
    adv = build_advanced_packs_v186()
    rd = audit_readability_v186(core, adv)
    pre = precheck_weekly_readers_v186(core, adv)
    am = build_audio_manifest_v186(core, adv)
    gs = build_grammar_scope_v186()

    write(reports / "readability_v186.json", json.dumps(rd, ensure_ascii=False, indent=1) + "\n")
    fields = ["stage", "track", "week", "passage_id", "title", "genre", "word_count", "unique_words", "sentence_count",
              "avg_sentence_len", "in_lexicon_token_ratio", "known_word_coverage", "out_of_lexicon_token_ratio",
              "target_word_count", "target_word_hits", "target_word_coverage", "target_token_count",
              "target_token_density", "low_target_coverage", "low_known_coverage"]
    write_csv(reports / "readability_v186.csv", rd["rows"], fields)
    write(reports / "reader_audit_v186.json", json.dumps(pre, ensure_ascii=False, indent=2) + "\n")
    write(reports / "audio_manifest_v186.json", json.dumps(am, ensure_ascii=False, indent=1) + "\n")
    write_csv(reports / "audio_manifest_v186.csv", am["items"],
              ["asset_id", "stage", "track", "kind", "week", "text", "meaning_zh", "planned_filename", "status", "bundled", "rights_required"])
    write(reports / "grammar_scope_v186.json", json.dumps(gs, ensure_ascii=False, indent=2) + "\n")
    rubrics = {
        "version": pack["version"],
        "writing_rubrics": pack["writing_rubrics"],
        "speaking_rubrics": pack["speaking_rubrics"],
        "stage_task_plan": pack["stage_task_plan"],
        "mastery_model": pack["mastery_model"],
        "boundary": "写作与口语量表用于自评/互评/教师抽评；规则反馈与四维掌握度均为规则统计，不是自动评分或测评。",
    }
    write(reports / "rubrics_v186.json", json.dumps(rubrics, ensure_ascii=False, indent=2) + "\n")

    cs = pack["course_summary"]
    cm = pack["course_map"]
    ams = pack["audio_manifest_summary"]
    rs = pack["readability_summary"]
    summary = {
        "version": pack["version"], "kind": "learning_app_build_v186",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.86.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "schema": pack["schema"], "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "core_words_total": cs["core_words_total"], "advanced_words_total": cs["advanced_words_total"],
        "total_course_words": cs["total_course_words"], "core_weeks_total": cs["core_weeks_total"],
        "advanced_weeks_total": cs["advanced_weeks_total"], "total_weeks": cs["total_weeks"],
        "unique_weekly_readers": rs["unique_passage_ids"],
        "avg_target_word_coverage": rs["avg_target_word_coverage"],
        "avg_known_word_coverage": rs["avg_known_word_coverage"],
        "avg_target_token_density": rs["avg_target_token_density"],
        "avg_word_count": rs["avg_word_count"],
        "reader_precheck_passed": pre["passed"], "reader_precheck_flagged": pre["flagged"],
        "audio_manifest_rows": ams["rows"], "audio_word_rows": ams["word_rows"],
        "audio_sentence_rows": ams["sentence_rows"], "audio_passage_rows": ams["passage_rows"],
        "bundled_audio_files": 0,
        "readability_summary": pack["readability_summary"],
        "audio_manifest_summary": ams,
        "mastery_model": pack["mastery_model"],
        "grammar_scope_blocks": gs["total_blocks"],
        "stage_task_plan": pack["stage_task_plan"],
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v186.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")

    md = [
        "# 词阶 CiJie v1.86 学习闭环 3.0 指南（离线打印版）", "",
        "> 本指南为项目原创学习路径与工具说明，**不是官方课标、不是教材目录**，不声称官方覆盖率；"
        "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评分 0、真实学生数据 0，"
        "仍待真人教师复核与真实试点。", "",
        f"- 版本：{pack['version']}；主词库 15,753 词；六学段核心包 1,800 词 + 进阶包 {cs['advanced_words_total']:,} 词 = {cs['total_course_words']:,} 词，"
        f"共 {cs['total_weeks']} 周（核心 {cs['core_weeks_total']} 周 + 进阶 {cs['advanced_weeks_total']} 周）。",
        "- 阅读对齐：128 周各配独立「词境读本」——本周 25 个目标词的原创语境句按 5 个学习日分组，"
        f"目标词覆盖 {rs['avg_target_word_coverage']:.3f}（最低 {rs['min_target_word_coverage']:.3f}），词形还原后的已知词覆盖 {rs['avg_known_word_coverage']:.3f}，"
        f"平均 {rs['avg_word_count']} 词；原分级故事保留为「拓展故事阅读」，不是连续叙事故事。",
        "- 四维掌握度：认读 / 听辨 / 拼写 / 运用；输出词与认读词分层（小学低/中年级每周 12 个输出词，其余学段 15 个）。",
        "- 学段限时每日计划：小学低年级约 10 分钟 4 项核心任务，小学中年级 12 分钟，小学高年级 15 分钟，小初衔接 18 分钟，初中 20 分钟，高中 25 分钟；其余任务列为选做。",
        "- 句型/语法主线：六学段 × 4 个板块共 24 个语法—功能板块，每周附句型任务。",
        "- 产出反馈：写作规则检查（词数/句子/目标词/连接词，不是评分）+ 写作四维量表；口语四维量表（不是发音测评）。",
        "- 音频：清单 6,528 行（单词 3,200 + 例句 3,200 + 读本朗读脚本 128），随包音频 0 个；应用仅调用设备本地 speechSynthesis。", "",
        "## 一、课程地图（核心 + 进阶 + 词境读本）", "",
        "| 学段 | 年级带 | 学段词库 | 核心 | 进阶 | 课程覆盖 | 剩余拓展 | 核心/进阶周数 | 词境读本 |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    for s, c in zip(cm["stages"], [pack["stage_course_packs"][k] for k in pack["stage_course_packs"]]):
        md.append(f"| {s['name_zh']} | {'/'.join(s['grade_bands'])} | {s['stage_lexicon_words']} | {s['core_words']} | {s['advanced_words']} | {s['course_covered_words']}（{s['coverage_pct']}%） | {s['remaining_after_advanced']} | {s['core_weeks']} / {s['advanced_weeks']} | {s['weekly_reader_rows']} |")
    md += ["", "> 课程地图是项目原创课程连续性设计，不是官方课标或教材目录；128 篇词境读本由原创例句组成，不是连续故事。", "",
           "## 二、阅读画像（v1.86 口径）", "",
           f"- 读本 {rs['passages']} 篇（核心 {rs['core_passages']} + 进阶 {rs['advanced_passages']}），唯一 ID {rs['unique_passage_ids']}；"
           f"目标词覆盖均值 {rs['avg_target_word_coverage']:.3f}、最低 {rs['min_target_word_coverage']:.3f}；目标词 token 密度 {rs['avg_target_token_density']:.3f}；"
           f"已知词覆盖均值 {rs['avg_known_word_coverage']:.3f}、最低 {rs['min_known_word_coverage']:.3f}；低目标覆盖 {rs['low_target_coverage_rows']} 行、低已知覆盖 {rs['low_known_coverage_rows']} 行。",
           f"- 读本审计：{pre['readers']} 篇，唯一 ID {pre['unique_ids']}，标记问题 {pre['flagged']}。",
           "- 边界：词境读本解决“本周目标词不在阅读中复现”的工程问题，不等于连续叙事阅读，也不代表真实学生可解码性；原分级故事作为拓展阅读保留。", "",
           "## 三、每日计划与学段限时", "",
           "| 学段 | 建议时长 | 核心任务 |", "|---|---:|---|"]
    for code, cfg in pack["stage_task_plan"].items():
        md.append(f"| {code} | {cfg['minutes']} 分钟 | {'、'.join(cfg['core'])} |")
    md += ["", "其余任务列为选做；四维掌握度与间隔复习均为规则统计，不是心理测量或能力认证。", "",
           "## 四、语法—功能板块（24 个）", ""]
    for code in pack["stage_course_packs"]:
        blocks = gs["stages"][code]
        md.append(f"- **{pack['stage_course_packs'][code]['name_zh']}**：" + "；".join(f"板块{b['function_zh']}（{' / '.join(b['patterns'])}；{b['grammar_zh']}）" for b in blocks))
    md += ["", "## 五、写作与口语反馈", "",
           "- 写作：规则检查统计词数、句子数、目标词使用数、连接词、最长句；附四维写作量表（任务/词汇/语法/连贯）。规则反馈不是自动评分。",
           "- 口语：发音清晰度/重音语调/流利度/内容四维 1–3 级量表，用于自评或教师抽评；不是发音测评。", "",
           "## 六、音频与边界", "",
           f"- 音频清单 {ams['rows']} 行（单词 {ams['word_rows']} + 例句 {ams['sentence_rows']} + 读本朗读脚本 {ams['passage_rows']}）；随包音频 {ams['bundled_audio_files']} 个，全部 `pending_own_recording_or_buyout_license`。",
           "- 全部内容为项目原创或 AI 辅助原创；AI 模拟不冒充真人；不宣称提分、不宣称绝对零法律风险；真实效度证据仍为 0。", ""]
    write(dist / "cijie-learning-loop-guide-v1.86.md", "\n".join(md))
    write(docs / "LEARNING_LOOP_v1.86.md", "\n".join(md))

    write(docs / "READABILITY_v1.86.md", "\n".join([
        "# v1.86 阅读画像与词境读本审计", "",
        f"- 128 周各 1 篇独立词境读本：目标词覆盖 {rs['avg_target_word_coverage']:.3f}（最低 {rs['min_target_word_coverage']:.3f}），"
        f"词形还原后已知词覆盖 {rs['avg_known_word_coverage']:.3f}，平均 {rs['avg_word_count']} 词，目标词 token 密度 {rs['avg_target_token_density']:.3f}。",
        f"- 低目标覆盖行 {rs['low_target_coverage_rows']}，低已知覆盖行 {rs['low_known_coverage_rows']}；审计标记 {pre['flagged']}。",
        "- 读本由本周 25 个目标词的原创例句按 5 个学习日分组组成，不是连续叙事故事；原分级故事保留为拓展故事阅读。",
        "- 指标是文本工程指标，不是真实学生可解码性测量。", ""]))

    write(docs / "AUDIO_MANIFEST_v1.86.md", "\n".join([
        "# v1.86 音频清单与权属", "",
        f"- 清单 {ams['rows']:,} 行：单词 {ams['word_rows']:,}、例句 {ams['sentence_rows']:,}、读本朗读脚本 {ams['passage_rows']:,}。",
        "- 随包音频 0 个；全部标记 `pending_own_recording_or_buyout_license`；应用仅调用设备本地 speechSynthesis。",
        "- 若制作音频，须使用自有录制或书面买断许可，逐文件登记权利人与校验和。",
        "- 边界：清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音，也不是发音测评。", ""]))

    write(docs / "GRAMMAR_SCOPE_v1.86.md", "\n".join([
        "# v1.86 语法—功能板块（24 个）", "",
        "> 项目原创学段功能梯度，不是官方课标语法条目；每周句型任务不自动评分。", ""] + [
        f"- **{pack['stage_course_packs'][code]['name_zh']}**：" + "；".join(
            f"板块{b['block']} {b['function_zh']}（{' / '.join(b['patterns'])}；{b['grammar_zh']}）" for b in gs["stages"][code])
        for code in pack["stage_course_packs"]] + [""]))

    write(docs / "MASTERY_v1.86.md", "\n".join([
        "# v1.86 四维掌握度与写作/口语反馈", "",
        "- 四维：认读 / 听辨 / 拼写 / 运用；0 未接触、1 见过、2 能辨认、3 能拼写、4 能运用（规则统计，不是测评）。",
        "- 每日计划按学段限时：10/12/15/18/20/25 分钟，核心任务之外列选做。",
        "- 写作规则反馈只检查词数、句子、目标词、连接词与最长句，不是自动评分。",
        "- 口语量表为 4 维 1–3 级自评/教师抽评工具，应用内录音不是发音测评。", ""]))

    print(json.dumps({"version": pack["version"], "html_bytes": summary["html_bytes"], "html_sha256": summary["html_sha256"],
                      "avg_target_word_coverage": rs["avg_target_word_coverage"], "avg_known_word_coverage": rs["avg_known_word_coverage"],
                      "audio_rows": ams["rows"], "reader_flagged": pre["flagged"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())