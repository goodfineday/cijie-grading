# -*- coding: utf-8 -*-
"""v1.87 内容质量复核与 v1.86 AI 模拟评审 revise_hint 校准（不冒充人工复核）。"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie import learning_loop_v186 as v186  # noqa: E402
from cijie.learning_loop_v187 import build_advanced_packs_v187, build_course_packs_v187  # noqa: E402

REPORTS = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"
CJK = re.compile(r"[\u4e00-\u9fff]")


def count_target_occurrences_v187(ex: str, word: str) -> int:
    toks = v186._tokens(ex)
    w = str(word).lower()
    return sum(1 for t in toks if v186._matches_target(t, {w}))


def content_quality_v187() -> Dict[str, Any]:
    core = build_course_packs_v187()
    adv = build_advanced_packs_v187()
    issues: List[Dict[str, Any]] = []
    seen_ex: Dict[str, str] = {}
    seen_ex_zh: Dict[str, str] = {}
    cards = 0
    with_depth = 0
    by_stage: Dict[str, Dict[str, int]] = {}
    for track, coll in (("core", core), ("advanced", adv)):
        for stage in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"):
            pack = coll[stage]
            b = by_stage.setdefault(f"{stage}:{track}", {"cards": 0, "issues": 0})
            for c in pack.get("cards") or []:
                cards += 1
                b["cards"] += 1
                w = str(c.get("w") or "")
                ex = str(c.get("ex") or "")
                zh = str(c.get("zh") or "")
                ex_zh = str(c.get("ex_zh") or "")
                if c.get("has_depth"):
                    with_depth += 1
                local: List[str] = []
                for f in ("w", "ipa", "pos", "pos_zh", "zh", "ex", "ex_zh", "band"):
                    if not str(c.get(f) or "").strip():
                        local.append(f"missing_{f}")
                ntok = len(v186._tokens(ex))
                if ex and ntok < 3:
                    local.append("example_too_short")
                if ex and not ex.strip().endswith((".", "!", "?", '"', "'")):
                    local.append("example_no_end_punctuation")
                if ex and count_target_occurrences_v187(ex, w) < 1:
                    local.append("example_missing_target")
                if zh and ex_zh and zh.strip() == ex_zh.strip():
                    local.append("zh_equals_ex_zh")
                if ex_zh and not CJK.search(ex_zh):
                    local.append("ex_zh_no_chinese")
                exk = ex.strip().lower()
                if exk:
                    if exk in seen_ex and seen_ex[exk] != w:
                        local.append("duplicate_example_across_words")
                    seen_ex.setdefault(exk, w)
                zhk = ex_zh.strip()
                if zhk:
                    if zhk in seen_ex_zh and seen_ex_zh[zhk] != w:
                        local.append("duplicate_ex_zh_across_words")
                    seen_ex_zh.setdefault(zhk, w)
                if local:
                    b["issues"] += 1
                    issues.append({"stage": stage, "track": track, "word": w, "codes": sorted(set(local)), "ex": ex[:120]})
    code_counts: Dict[str, int] = {}
    for it in issues:
        for c0 in it["codes"]:
            code_counts[c0] = code_counts.get(c0, 0) + 1
    blockers = {k: v for k, v in code_counts.items() if k in ("missing_w", "missing_zh", "missing_ex", "example_missing_target", "zh_equals_ex_zh", "ex_zh_no_chinese")}
    return {
        "schema": "cijie-content-quality-v187-1.0", "version": cijie.__version__,
        "cards": cards, "with_depth": with_depth, "by_stage": by_stage,
        "issue_cards": len(issues), "code_counts": code_counts, "blocker_codes": blockers,
        "blockers": sum(blockers.values()), "passed": not blockers, "sample_issues": issues[:30],
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本报告为规则扫描：不修改冻结主内容库与课程包；规则通过不等于人工质检完成，真实内容复核仍为 0。",
    }


def calibrate_ai_panel_v187() -> Dict[str, Any]:
    p = json.loads((REPORTS / "ai_panel_review_v186.json").read_text(encoding="utf-8"))
    rows = p.get("flagged_rows") or []
    out_rows: List[Dict[str, Any]] = []
    class_counts: Dict[str, int] = {}
    flag_counts: Dict[str, int] = {}
    for r in rows:
        flags = list(r.get("flags") or [])
        w = str(r.get("word") or "")
        ex = str(r.get("ex") or "")
        zh = str(r.get("zh") or "")
        ex_zh = str(r.get("ex_zh") or "")
        occ = count_target_occurrences_v187(ex, w)
        reasons: List[str] = []
        classification = "needs_human_spotcheck"
        for f in flags:
            flag_counts[f] = flag_counts.get(f, 0) + 1
            if f == "word_repeated":
                # 2 次以上同词出现才可能值得提示；0/1 次多为子串误报（如 how/show、wind/window）
                if occ <= 1:
                    reasons.append(f"word_repeated: 目标词按词形还原仅出现 {occ} 次，疑似子串误报（如 show/how、window/wind）")
                else:
                    classification = "needs_human_spotcheck"
                    reasons.append(f"word_repeated: 目标词实际出现 {occ} 次，需人工抽检是否影响例句自然度")
            elif f == "translation_ratio":
                ratio = (len(ex_zh) / len(ex)) if ex else 0.0
                if len(zh) <= 8 or ratio < 0.45:
                    reasons.append(f"translation_ratio: 中文释义较短（{len(zh)} 字）或译文/英文长度比 {ratio:.2f}，对短释义偏严，疑似阈值误报")
                else:
                    classification = "needs_human_spotcheck"
                    reasons.append(f"translation_ratio: 译文/英文长度比 {ratio:.2f}，需人工抽检译文是否完整")
            elif f == "example_punctuation":
                if ex.strip().endswith((".", "!", "?")):
                    reasons.append("example_punctuation: 例句以句末标点结尾，疑似规则误报")
                else:
                    classification = "needs_human_spotcheck"
                    reasons.append("example_punctuation: 例句未以 . ! ? 结尾，需人工确认是否引语/残缺")
            else:
                classification = "needs_human_spotcheck"
                reasons.append(f"{f}: 未覆盖的规则提示，需人工抽检")
        if any("疑似" in x for x in reasons) and not any("需人工" in x for x in reasons):
            classification = "likely_false_positive"
        elif any("疑似" in x for x in reasons) and not any("需人工" in x for x in reasons):
            classification = "likely_false_positive"
        if any("需人工" in x for x in reasons):
            classification = "needs_human_spotcheck"
        class_counts[classification] = class_counts.get(classification, 0) + 1
        out_rows.append({
            "stage": r.get("stage"), "track": r.get("track"), "word": w, "flags": flags,
            "ex": ex, "ex_zh": ex_zh, "zh": zh, "target_token_occurrences": occ,
            "classification": classification, "reasons": reasons,
            "suggested_action": "keep_with_note_and_spotcheck" if classification == "likely_false_positive" else "human_spotcheck_required",
            "human_review": False,
        })
    return {
        "schema": "cijie-review-calibration-v187-1.0", "version": cijie.__version__,
        "source": "reports/v1.18/ai_panel_review_v186.json",
        "reviewed_hint_rows": len(rows), "flag_counts": flag_counts, "classification_counts": class_counts,
        "rows": out_rows, "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本校准只对 v1.86 AI 模拟评审的 33 条 revise_hint 做规则复核分类，不删除原提示、不冒充人工复核、不改变 human_review=false。",
    }


def main() -> int:
    cq = content_quality_v187()
    cal = calibrate_ai_panel_v187()
    (REPORTS / "content_quality_v187.json").write_text(json.dumps(cq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "review_calibration_v187.json").write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# v1.87 内容质量复核与 AI 模拟评审校准", "",
        f"- 课程卡扫描：{cq['cards']} 张（含深度字段 {cq['with_depth']} 张）；问题卡 {cq['issue_cards']} 张；阻断项 {cq['blockers']}；通过 {cq['passed']}。",
        f"- 问题码：`{json.dumps(cq['code_counts'], ensure_ascii=False)}`。",
        f"- v1.86 面板 33 条 revise_hint 校准：`{json.dumps(cal['classification_counts'], ensure_ascii=False)}`；flag 分布 `{json.dumps(cal['flag_counts'], ensure_ascii=False)}`。",
        "- 所有校准行 `human_review=false`，保留原提示，仅标注 likely_false_positive / needs_human_spotcheck；不冒充人工复核。",
        "- 规则扫描发现的问题与校准结果仅作抽检线索，不修改冻结主内容库；真实人工复核与真实学生证据仍为 0。", ""]
    (DOCS / "CONTENT_QUALITY_v1.87.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(json.dumps({"cards": cq["cards"], "issue_cards": cq["issue_cards"], "blockers": cq["blockers"],
                      "code_counts": cq["code_counts"], "calibration": cal["classification_counts"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())