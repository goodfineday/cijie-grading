# -*- coding: utf-8 -*-
"""构建 v1.87 学习闭环 3.1：四维间隔掌握、学习强度、12 篇连续叙事锚定故事、写作反馈 2.0 与离线应用。"""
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
from cijie.learning_loop_v187 import (  # noqa: E402
    MASTERY_RULES_V187,
    audit_anchor_stories_v187,
    build_advanced_packs_v187,
    build_audio_manifest_v187,
    build_audio_production_plan_v187,
    build_course_map_v187,
    build_course_packs_v187,
    build_learning_pack_v187,
    load_anchor_stories_v187,
)
from cijie import learning_loop_v186 as v186  # noqa: E402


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
    pack = build_learning_pack_v187()
    if pack["version"] != cijie.__version__:
        raise SystemExit("learning pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v187.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v187.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-learning-loop-v1.87.html"
    write(out_html, html)

    core = build_course_packs_v187()
    adv = build_advanced_packs_v187()
    stories = load_anchor_stories_v187()
    aa = audit_anchor_stories_v187(stories)
    rd = v186.audit_readability_v186(core, adv)
    pre = v186.precheck_weekly_readers_v186(core, adv)
    am = build_audio_manifest_v187(core, adv)
    ap = build_audio_production_plan_v187(am)
    gs = v186.build_grammar_scope_v186()
    cm = build_course_map_v187(core, adv)

    write(reports / "anchor_story_audit_v187.json", json.dumps(aa, ensure_ascii=False, indent=2) + "\n")
    write(reports / "readability_v187.json", json.dumps(rd, ensure_ascii=False, indent=1) + "\n")
    fields = ["stage", "track", "week", "passage_id", "title", "genre", "word_count", "unique_words", "sentence_count",
              "avg_sentence_len", "in_lexicon_token_ratio", "known_word_coverage", "out_of_lexicon_token_ratio",
              "target_word_count", "target_word_hits", "target_word_coverage", "target_token_count",
              "target_token_density", "low_target_coverage", "low_known_coverage"]
    write_csv(reports / "readability_v187.csv", rd["rows"], fields)
    write(reports / "reader_audit_v187.json", json.dumps(pre, ensure_ascii=False, indent=2) + "\n")
    write(reports / "audio_manifest_v187.json", json.dumps(am, ensure_ascii=False, indent=1) + "\n")
    write_csv(reports / "audio_manifest_v187.csv", am["items"],
              ["asset_id", "stage", "track", "kind", "week", "text", "meaning_zh", "planned_filename", "status", "bundled", "rights_required"])
    write(reports / "audio_production_plan_v187.json", json.dumps(ap, ensure_ascii=False, indent=2) + "\n")
    write(reports / "grammar_scope_v187.json", json.dumps(gs, ensure_ascii=False, indent=2) + "\n")
    rubrics = {
        "version": pack["version"],
        "writing_rubrics": pack["writing_rubrics"],
        "speaking_rubrics": pack["speaking_rubrics"],
        "stage_task_plan": pack["stage_task_plan"],
        "load_level_policy": pack["load_level_policy"],
        "mastery_model": pack["mastery_model"],
        "boundary": "写作与口语量表用于自评/互评/教师抽评；规则反馈、四维间隔掌握度与学习强度均为规则统计，不是自动评分或测评。",
    }
    write(reports / "rubrics_v187.json", json.dumps(rubrics, ensure_ascii=False, indent=2) + "\n")

    cs = pack["course_summary"]
    ams = pack["audio_manifest_summary"]
    rs = pack["readability_summary"]
    summary = {
        "version": pack["version"], "kind": "learning_app_build_v187",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.87.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": hashlib.sha256(out_html.read_bytes()).hexdigest(),
        "schema": pack["schema"], "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "core_words_total": cs["core_words_total"], "advanced_words_total": cs["advanced_words_total"],
        "total_course_words": cs["total_course_words"], "core_weeks_total": cs["core_weeks_total"],
        "advanced_weeks_total": cs["advanced_weeks_total"], "total_weeks": cs["total_weeks"],
        "unique_weekly_readers": rs["unique_passage_ids"],
        "anchor_stories_unique": aa["stories"], "anchor_story_assignments": cm["anchor_story_assignments"],
        "anchor_story_audit_passed": aa["passed"], "anchor_story_flagged": aa["flagged"],
        "anchor_story_avg_word_count": aa["avg_word_count"], "anchor_story_avg_known_coverage": aa["avg_known_word_coverage"],
        "avg_target_word_coverage": rs["avg_target_word_coverage"],
        "avg_known_word_coverage": rs["avg_known_word_coverage"],
        "avg_target_token_density": rs["avg_target_token_density"],
        "avg_word_count": rs["avg_word_count"],
        "reader_precheck_passed": pre["passed"], "reader_precheck_flagged": pre["flagged"],
        "audio_manifest_rows": ams["rows"], "audio_word_rows": ams["word_rows"],
        "audio_sentence_rows": ams["sentence_rows"], "audio_passage_rows": ams["passage_rows"],
        "audio_anchor_story_rows": ams["anchor_story_rows"], "bundled_audio_files": 0,
        "audio_production_tiers": {k: v["items"] for k, v in ap["tiers"].items()},
        "audio_production_minutes": ap["total_estimated_minutes"],
        "readability_summary": pack["readability_summary"],
        "audio_manifest_summary": ams,
        "mastery_model": pack["mastery_model"],
        "load_level_policy": pack["load_level_policy"],
        "grammar_scope_blocks": gs["total_blocks"],
        "stage_task_plan": pack["stage_task_plan"],
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v187.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")

    md = [
        "# 词阶 CiJie v1.87 学习闭环 3.1 指南（离线打印版）", "",
        "> 本指南为项目原创学习路径与工具说明，**不是官方课标、不是教材目录**，不声称官方覆盖率；"
        "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实教师评分 0、真实学生数据 0，"
        "仍待真人教师复核与真实试点。", "",
        f"- 版本：{pack['version']}；主词库 15,753 词；六学段核心包 1,800 词 + 进阶包 {cs['advanced_words_total']:,} 词 = {cs['total_course_words']:,} 词，"
        f"共 {cs['total_weeks']} 周（核心 {cs['core_weeks_total']} 周 + 进阶 {cs['advanced_weeks_total']} 周）。",
        "- 三层阅读：128 周各配独立「词境读本」（25 个目标词原创语境句）；另配 12 篇原创「连续叙事锚定故事」（六学段各 2 篇，"
        f"平均 {aa['avg_word_count']} 词，已知词覆盖均值 {aa['avg_known_word_coverage']:.3f}，共挂载 {cm['anchor_story_assignments']} 个周次）；原分级故事保留为「拓展故事阅读」。",
        "- 四维间隔掌握度：认读 / 听辨 / 拼写 / 运用；4 级要求至少 4 次练习、正确率 ≥90%、连续答对 ≥3 次，并在至少 3 个不同日期成功；"
        "四维均 ≥3 为「稳定」，四维均为 4 为「掌握」；按维度计算下次到期日（1/3/7/14 天）。",
        "- 学习强度：支持（选做最多 2 项）/ 标准（最多 3 项）/ 挑战（加 5 分钟并增加连续叙事锚定故事拓展）。",
        "- 学段限时每日计划：小学低年级约 10 分钟，小学中年级 12 分钟，小学高年级 15 分钟，小初衔接 18 分钟，初中 20 分钟，高中 25 分钟；核心与选做分开。",
        "- 句型/语法主线：六学段 × 4 个板块共 24 个语法—功能板块，每周附句型任务。",
        "- 产出反馈：写作反馈 2.0（词数、句子、目标词、连接词 + 句末标点、小写 i、句首变化、重复实词、修订清单；不是评分）+ 写作四维量表；口语四维量表（不是发音测评）。",
        f"- 音频：清单 {ams['rows']:,} 行（单词 {ams['word_rows']:,} + 例句 {ams['sentence_rows']:,} + 读本 {ams['passage_rows']:,} + 锚定故事 {ams['anchor_story_rows']}），"
        f"随包音频 0 个；分层生产计划估算约 {ap['total_estimated_minutes']} 分钟；应用仅调用设备本地 speechSynthesis。", "",
        "## 一、课程地图（核心 + 进阶 + 锚定故事）", "",
        "| 学段 | 年级带 | 学段词库 | 核心 | 进阶 | 课程覆盖 | 剩余拓展 | 核心/进阶周数 | 锚定故事 |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    for s, c in zip(cm["stages"], [pack["stage_course_packs"][k] for k in pack["stage_course_packs"]]):
        md.append(f"| {s['name_zh']} | {'/'.join(s['grade_bands'])} | {s['stage_lexicon_words']} | {s['core_words']} | {s['advanced_words']} | {s['course_covered_words']}（{s['coverage_pct']}%） | {s['remaining_after_advanced']} | {s['core_weeks']} / {s['advanced_weeks']} | {s['anchor_stories']} |")
    md += ["", "> 课程地图是项目原创课程连续性设计，不是官方课标或教材目录；12 篇锚定故事只覆盖六学段各 2 篇，不等同 128 周连续故事全覆盖。", "",
           "## 二、连续叙事锚定故事（12 篇，首批）", "",
           "| 学段 | 故事 ID | 标题 | 体裁 | 词数 | 已知词覆盖 | 目标词命中 | 题数 |", "|---|---|---|---|---:|---:|---:|---:|"]
    for s in stories:
        md.append(f"| {s['stage']} | {s['id']} | {s['title']} | {s['genre']} | {s['word_count']} | {s['known_word_coverage']:.3f} | {s['focus_word_count']} | {s['question_count']} |")
    md += ["", f"- 审计：{aa['stories']} 篇，唯一 ID {aa['unique_ids']}，标记问题 {aa['flagged']}，通过 {aa['passed']}；全部 synthetic=true / human_review=false，AI 辅助原创，非真人教师复核。", "",
           "## 三、每日计划、学习强度与四维间隔复习", "",
           "| 学段 | 建议时长 | 核心任务 |", "|---|---:|---|"]
    for code, cfg in pack["stage_task_plan"].items():
        md.append(f"| {code} | {cfg['minutes']} 分钟 | {'、'.join(cfg['core'])} |")
    md += ["", "| 强度 | 时长调整 | 选做上限 | 挑战拓展 |", "|---|---:|---:|---|"]
    for k, cfg in pack["load_level_policy"].items():
        md.append(f"| {cfg['name_zh']} | +{cfg['minutes_delta']} 分钟 | {cfg['optional_limit']} 项 | {'连续叙事锚定故事' if cfg['challenge_extension'] else '—'} |")
    md += ["", "四维等级规则（均为本机规则统计，不是测评）：", "",
           f"- 4 级：{MASTERY_RULES_V187['level_4_requirement']}",
           f"- 3 级：{MASTERY_RULES_V187['level_3_requirement']}",
           f"- 2 级：{MASTERY_RULES_V187['level_2_requirement']}",
           f"- 稳定词：{MASTERY_RULES_V187['word_stable_requirement']}；掌握词：{MASTERY_RULES_V187['word_mastered_requirement']}。", "",
           "## 四、写作反馈 2.0", "",
           "- 保留词数、句子数、目标词使用数、连接词与最长句统计；",
           "- 新增句末标点检查、小写 i 检查、句首变化统计、重复实词（排除停用词，≥3 次）与最多 3 条可执行修订建议/修订清单；",
           "- 规则反馈不是自动评分，不能替代教师或同伴评价。", "",
           "## 五、音频生产计划与边界", "",
           f"- 清单 {ams['rows']:,} 行：单词 {ams['word_rows']:,}、例句 {ams['sentence_rows']:,}、读本 {ams['passage_rows']:,}、锚定故事 {ams['anchor_story_rows']}；随包音频 {ams['bundled_audio_files']} 个。",
           f"- 分层：Tier1 {ap['tiers']['tier1_reader_and_primary_words']['items']} 行（读本/锚定故事 + 小学低中单词）、Tier2 {ap['tiers']['tier2_words_and_primary_sentences']['items']} 行、Tier3 {ap['tiers']['tier3_other_sentences']['items']} 行；共估算 {ap['total_estimated_minutes']} 分钟。",
           "- 本机双存储：localStorage 为主，IndexedDB 镜像自动回退；不上传云端；仍建议定期导出 JSON 备份。",
           "- 全部内容为项目原创或 AI 辅助原创；AI 模拟不冒充真人；不宣称提分、不宣称绝对零法律风险；真实效度证据仍为 0。", ""]
    write(dist / "cijie-learning-loop-guide-v1.87.md", "\n".join(md))
    write(docs / "LEARNING_LOOP_v1.87.md", "\n".join(md))

    # 锚定故事打印册
    story_md = ["# 词阶 CiJie v1.87 原创连续叙事锚定故事（12 篇）", "",
                "> 项目原创 / AI 辅助原创（synthetic=true / human_review=false）；非真人教师复核；可打印作阅读与复述材料。", ""]
    for stage in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"):
        story_md += [f"## {pack['stage_course_packs'][stage]['name_zh']}（{stage}）", ""]
        for s in [x for x in stories if x["stage"] == stage]:
            story_md += [f"### {s['title']}（{s['id']} · {s['genre']} · {s['word_count']} 词）", "", s["text"], "", f"**参考译文：** {s['zh']}", "", "**读后问题：**", ""]
            for i, q in enumerate(s["questions"], 1):
                story_md += [f"{i}. {q['q']}", f"   - 参考答案：{q['answer']}", ""]
    write(dist / "cijie-anchor-stories-v1.87.md", "\n".join(story_md))
    write(docs / "ANCHOR_STORIES_v1.87.md", "\n".join([
        "# v1.87 连续叙事锚定故事（12 篇）", "",
        f"- 12 篇，六学段各 2 篇；平均 {aa['avg_word_count']} 词（{aa['min_word_count']}–{aa['max_word_count']}）；"
        f"已知词覆盖均值 {aa['avg_known_word_coverage']:.3f}（最低 {aa['min_known_word_coverage']:.3f}）；审计通过 {aa['passed']}。",
        f"- 挂载：核心包第 1/9 周各 1 篇；进阶包 4 周包第 1 周 1 篇、12 周包第 1/9 周各 1 篇；共 {cm['anchor_story_assignments']} 个周次。",
        "- 全部为项目原创 / AI 辅助原创，synthetic=true / human_review=false；仅覆盖首批 12 篇，不等同 128 周连续故事全覆盖。", ""]))

    write(docs / "AUDIO_PRODUCTION_v1.87.md", "\n".join([
        "# v1.87 音频生产计划与权属模板", "",
        f"- 清单 {am['rows']:,} 行：单词 {am['word_rows']:,}、例句 {am['sentence_rows']:,}、读本 {am['passage_rows']:,}、锚定故事 {am['anchor_story_rows']}；随包音频 0 个。",
        f"- 分层：Tier1 {ap['tiers']['tier1_reader_and_primary_words']['items']} 行 / {ap['tiers']['tier1_reader_and_primary_words']['estimated_minutes']} 分钟；"
        f"Tier2 {ap['tiers']['tier2_words_and_primary_sentences']['items']} 行 / {ap['tiers']['tier2_words_and_primary_sentences']['estimated_minutes']} 分钟；"
        f"Tier3 {ap['tiers']['tier3_other_sentences']['items']} 行 / {ap['tiers']['tier3_other_sentences']['estimated_minutes']} 分钟；合计约 {ap['total_estimated_minutes']} 分钟。",
        "- QC：GA 口音、44.1 kHz / 16-bit / 单声道母版、约 -16 LUFS、真峰值 ≤ -1 dBFS、无削波、脚本逐字核对、SHA-256、权利记录。",
        "- 本计划只是排期与模板，不是已制作音频；未完成权属登记与 QC 前不得标记 bundled=true。", ""]))

    write(docs / "MASTERY_v1.87.md", "\n".join([
        "# v1.87 四维间隔掌握度与学习强度", "",
        "- 四维：认读 / 听辨 / 拼写 / 运用；每维记录 attempts、correct、streak、best_streak、success_dates（最多 30 个）、spaced_success、distinct_days、modes、last_success_date、next_due、level。",
        f"- 4 级：{MASTERY_RULES_V187['level_4_requirement']}。",
        f"- 3 级：{MASTERY_RULES_V187['level_3_requirement']}。",
        f"- 2 级：{MASTERY_RULES_V187['level_2_requirement']}。",
        "- 下次到期：4 级 14 天、3 级 7 天、2 级 3 天、1 级 1 天；答错次日；到期维度挂入每日计划 review_due，不额外加时。",
        "- 稳定词：四维均 ≥3；掌握词：四维均为 4。均为规则统计，不是测评。",
        "- 学习强度：支持 / 标准 / 挑战；支持与标准不改变学段基础时长，仅调整选做上限；挑战加 5 分钟并增加锚定故事拓展。", ""]))

    write(docs / "WRITING_FEEDBACK_v1.87.md", "\n".join([
        "# v1.87 写作反馈 2.0", "",
        "- 基础统计：词数、句子数、目标词使用数、连接词、最长句。",
        "- 新增检查：句末标点缺失（missing_end_punctuation）、小写 i 次数、句首变化（sentence_starters / variety）、重复实词（排除停用词，≥3 次）、修订清单（revision_checklist）与最多 3 条 next_steps。",
        "- 仍标记 rule_feedback_only=true、not_a_grade=true；不是自动评分，不替代教师/同伴评价。", ""]))

    write(docs / "LOAD_LEVEL_v1.87.md", "\n".join([
        "# v1.87 学习强度（支持 / 标准 / 挑战）", "",
        "| 强度 | 键 | 时长调整 | 选做上限 | 挑战拓展 |", "|---|---|---:|---:|---|",
        *[f"| {v['name_zh']} | {k} | +{v['minutes_delta']} 分钟 | {v['optional_limit']} 项 | {'连续叙事锚定故事' if v['challenge_extension'] else '—'} |" for k, v in pack["load_level_policy"].items()],
        "", "- 支持与标准不改变学段基础时长；挑战档增加 5 分钟，并在选做首位加入“连续叙事锚定故事”拓展。",
        "- 学习强度只影响任务展示数量与挑战拓展，不改变核心任务与学段时长上限。",
        "- 规则工具，不是测评，不用于排名或分班。", ""]))

    write(docs / "READABILITY_v1.87.md", "\n".join([
        "# v1.87 阅读画像与锚定故事审计", "",
        f"- 128 周词境读本：目标词覆盖 {rs['avg_target_word_coverage']:.3f}（最低 {rs['min_target_word_coverage']:.3f}），"
        f"词形还原后已知词覆盖 {rs['avg_known_word_coverage']:.3f}，平均 {rs['avg_word_count']} 词，低目标覆盖 {rs['low_target_coverage_rows']} 行、低已知覆盖 {rs['low_known_coverage_rows']} 行。",
        f"- 锚定故事 12 篇：平均 {aa['avg_word_count']} 词（{aa['min_word_count']}–{aa['max_word_count']}），已知词覆盖均值 {aa['avg_known_word_coverage']:.3f}（最低 {aa['min_known_word_coverage']:.3f}），审计标记 {aa['flagged']}。",
        "- 词境读本由 25 个目标词原创例句组成，锚定故事是独立连续叙事短文，两者文体不同；锚定故事仅首批 12 篇。",
        "- 指标是文本工程指标，不是真实学生可解码性测量。", ""]))

    write(docs / "AUDIO_MANIFEST_v1.87.md", "\n".join([
        "# v1.87 音频清单与权属", "",
        f"- 清单 {am['rows']:,} 行：单词 {am['word_rows']:,}、例句 {am['sentence_rows']:,}、读本朗读脚本 {am['passage_rows']:,}、锚定故事朗读脚本 {am['anchor_story_rows']}。",
        "- 随包音频 0 个；全部标记 `pending_own_recording_or_buyout_license`；应用仅调用设备本地 speechSynthesis。",
        "- 若制作音频，须使用自有录制或书面买断许可，逐文件登记权利人与校验和；分层生产计划见 AUDIO_PRODUCTION_v1.87.md。",
        "- 边界：清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音，也不是发音测评。", ""]))

    write(docs / "GRAMMAR_SCOPE_v1.87.md", "\n".join([
        "# v1.87 语法—功能板块（24 个）", "",
        "> 项目原创学段功能梯度，不是官方课标语法条目；每周句型任务不自动评分。", ""] + [
        f"- **{pack['stage_course_packs'][code]['name_zh']}**：" + "；".join(
            f"板块{b['block']} {b['function_zh']}（{' / '.join(b['patterns'])}；{b['grammar_zh']}）" for b in gs["stages"][code])
        for code in pack["stage_course_packs"]] + [""]))

    print(json.dumps({"version": pack["version"], "html_bytes": summary["html_bytes"], "html_sha256": summary["html_sha256"],
                      "anchor_stories": aa["stories"], "anchor_flagged": aa["flagged"],
                      "audio_rows": am["rows"], "audio_anchor_rows": am["anchor_story_rows"],
                      "reader_flagged": pre["flagged"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())