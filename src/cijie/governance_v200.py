# -*- coding: utf-8 -*-
"""词阶 CiJie v2.0.0 治理层：三线目标、连续诊断敏感性、年级学期负荷矩阵、深度补齐队列与读本简化队列。

本模块只读取 v2.0 课程包与词量报告，不修改主词库、不虚构新词或新内容；
所有新增指标均标注 synthetic=true / human_review=false。
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Any, Dict, Mapping, Optional, Sequence

THREE_LINE_POLICY_v200: Dict[str, Any] = {
    "schema": "cijie-three-line-targets-v200-1.0",
    "unit": "family_equivalent",
    "tolerance_pct": 2.0,
    "note": "三线目标以最接近官方不单列派生词口径的「词族等效（词族+功能词）」比较；标准线允许 ±2% 容差，但报告必须显示原始差额与所处区间。",
    "lines": [
        {"stage": "primary_high", "label": "小学高年级（二级参考 505+100～300）", "floor": 605, "standard": 705, "extension": 805,
         "source": "义务教育英语课程标准（2022年版）二级 505 词 + 100～300 拓展，折算为 605～805 区间；705 为本项目三线中点。"},
        {"stage": "junior", "label": "初中（三级/三级+ 参考）", "floor": 1600, "standard": 1800, "extension": 2000,
         "source": "义教三级约 1600 词、可拓展 100～300；三级+ 约 1800 词 + 约 200 拓展。"},
        {"stage": "senior", "label": "高中（必修/选择性必修/选修提高参考）", "floor": 2100, "standard": 3100, "extension": 4000,
         "source": "高中必修约 2100、选择性必修约 3100～3200、选修提高约 4000～4200；标准线取 3100 下沿。"},
        {"stage": "cet4", "label": "CET-4（常见备考 4000～4500）", "floor": 4000, "standard": 4100, "extension": 4300,
         "source": "2016 四六级大纲总词目 5418；官方未单独发布四级硬分界，四级常见拆分约 4100～4200，标准线取 4100。"},
        {"stage": "cet6", "label": "CET-6（大纲总词目 5418 参考）", "floor": 5300, "standard": 5418, "extension": 5600,
         "source": "2016 四六级大纲总词目 5418；项目总量 5341 词族等效，允许 ±2% 容差判定。"},
    ],
    "standards_version_note": "义教 2022 版、高中 2017 年版 2020 年修订、四六级 2016 年修订版为当前项目对照口径；高中 2025 年日常修订版公开解读显示新增词汇总量保持 1500 词不变，后续文档需同步核对版本表述。",
    "synthetic": True,
    "human_review": False,
}

TERM_SCHEDULE_v200: Dict[str, Sequence[tuple]] = {
    "primary_low": (("小学一年级上", 18), ("小学一年级下", 18), ("小学二年级上", 18), ("小学二年级下", 18)),
    "primary_mid": (("小学三年级上", 18), ("小学三年级下", 18), ("小学四年级上", 18), ("小学四年级下", 18)),
    "primary_high": (("小学五年级上", 18), ("小学五年级下", 18), ("小学六年级上", 18), ("小学六年级下", 18)),
    "junior": (("初一上", 18), ("初一下", 18), ("初二上", 18), ("初二下", 18), ("初三上", 18), ("初三下", 18)),
    "senior": (("高一上", 18), ("高一下", 18), ("高二上", 18), ("高二下", 18), ("高三上", 18), ("高三下", 18)),
    "cet4": (("大学第一学期", 18), ("大学第二学期", 18)),
    "cet6": (("CET-6 第一学期", 18), ("CET-6 第二学期", 18), ("CET-6 第三学期", 18)),
}

STAGE_WEIGHT_v200 = {
    "cet4": 5, "cet6": 5, "senior": 4, "junior": 3,
    "primary_high": 2, "bridge": 2, "primary_mid": 1, "primary_low": 1,
}


def _family_key(lex: Mapping[str, Mapping[str, Any]], word: str) -> str:
    return str((lex.get(word) or {}).get("word_family_id") or word)


def three_line_targets_v200(volume: Mapping[str, Any], core: Mapping[str, Mapping[str, Any]],
                           adv: Mapping[str, Mapping[str, Any]],
                           lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """按词族等效口径，给出各关键学段三条出口线、当前位置与差额。"""
    stage_rows = {row["stage"]: row for row in volume.get("stages") or []}
    tol = float(THREE_LINE_POLICY_v200["tolerance_pct"]) / 100.0
    by_stage: Dict[str, Any] = {}
    for spec in THREE_LINE_POLICY_v200["lines"]:
        code = spec["stage"]
        cur = int((stage_rows.get(code) or {}).get("family_equivalent_total") or 0)
        floor, standard, extension = int(spec["floor"]), int(spec["standard"]), int(spec["extension"])
        if cur >= extension:
            level = "extension_line"
        elif cur >= standard:
            level = "standard_line"
        elif cur >= standard * (1.0 - tol):
            level = "within_tolerance_of_standard"
        elif cur >= floor:
            level = "floor_line"
        else:
            level = "below_floor"
        by_stage[code] = {
            "label": spec["label"],
            "current_family_equivalent": cur,
            "floor": floor,
            "standard": standard,
            "extension": extension,
            "gap_to_floor": cur - floor,
            "gap_to_standard": standard - cur,
            "gap_to_extension": extension - cur,
            "meets_floor": cur >= floor,
            "meets_standard": cur >= standard,
            "meets_standard_within_tolerance": cur >= standard * (1.0 - tol),
            "meets_extension": cur >= extension,
            "level": level,
            "source": spec["source"],
            "synthetic": True,
            "human_review": False,
        }

    # 三年级起点：默认出口仅略高于 605 下沿；把 150 词可选包中的前 80 词设为精简默认衔接，使出口越过标准线 705。
    bridge_pack = volume.get("primary_start_bridge_pack_v200") or {}
    pack_words = list(bridge_pack.get("words") or [])
    base_words = [c["w"] for c in list(core["primary_mid"]["cards"]) + list(adv["primary_mid"]["cards"]) +
                  list(core["primary_high"]["cards"]) + list(adv["primary_high"]["cards"])]
    base_fams = {_family_key(lex, w) for w in base_words}
    func_high = int((stage_rows.get("primary_high") or {}).get("function_words_cumulative") or 0)
    before_fe = int((bridge_pack.get("before_bridge") or {}).get("family_equivalent") or
                    (len(base_fams) + func_high))
    compact_words = list(pack_words)
    compact_added = 0
    compact_fe = before_fe
    for n in range(1, len(pack_words) + 1):
        cand = pack_words[:n]
        fams = {_family_key(lex, w) for w in cand}
        fe = len(base_fams | fams) + func_high
        if fe >= 705:
            compact_words = cand
            compact_added = len(fams - base_fams)
            compact_fe = fe
            break
    after144_fe = int((bridge_pack.get("after_bridge") or {}).get("family_equivalent") or 0)
    third_grade = {
        "default_exit_family_equivalent": before_fe,
        "standard_line": 705,
        "gap_to_standard": max(0, 705 - before_fe),
        "compact_bridge_word_count": len(compact_words),
        "compact_bridge_words": compact_words,
        "compact_bridge_added_families": compact_added,
        "after_compact_bridge_family_equivalent": compact_fe,
        "compact_bridge_reaches_standard": compact_fe >= 705,
        "full_bridge_word_count": len(pack_words),
        "after_full_bridge_family_equivalent": after144_fe,
        "default_recommendation": "三年级起点默认推荐先学精简衔接包（达到标准线 705）；其余词作为诊断补漏/拓展，不再把全部 150 词只做成可选隐藏包。",
        "synthetic": True,
        "human_review": False,
    }

    senior_ext = by_stage.get("senior", {})
    senior_extension = {
        "current_family_equivalent": senior_ext.get("current_family_equivalent", 0),
        "target_family_equivalent": 4000,
        "gap": max(0, 4000 - int(senior_ext.get("current_family_equivalent") or 0)),
        "note": "高中选修提高分支按内容词目等效进入 4000～4200，但词族等效仅 3791，距 4000 仍差 209；不得单独用内容词目口径宣称完整达标。",
    }
    return {
        "schema": "cijie-three-line-targets-v200-1.0",
        "policy": dict(THREE_LINE_POLICY_v200),
        "by_stage": by_stage,
        "third_grade_start": third_grade,
        "senior_extension_branch": senior_extension,
        "summary": {
            "stages": len(by_stage),
            "meets_standard": [c for c, r in by_stage.items() if r["meets_standard"]],
            "within_tolerance_of_standard": [c for c, r in by_stage.items() if r["level"] == "within_tolerance_of_standard"],
            "meets_extension": [c for c, r in by_stage.items() if r["meets_extension"]],
        },
        "note": "三线目标不改变 5600 内容词总量与冻结词库；只把单一『学完即达标』改为保底/标准/拓展三条可解释出口。",
        "synthetic": True,
        "human_review": False,
    }


def continuous_diagnostic_v200(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """把 60%/80% 三画像扩展为连续已会率敏感性曲线：输入实际诊断已会率，重算所需周数。"""
    diag = volume.get("diagnostic_entry_plans_v200") or {}
    load_sim = volume.get("load_simulation_v200") or {}
    by_stage_diag = diag.get("by_stage") or {}
    schedules: list = []
    scenarios = [
        ("zero_prior", 0, 0, "零起点"),
        ("rate_40", 40, 60, "低已会率（低带 40%/高带 60%）"),
        ("rate_50", 50, 70, "中低已会率（50%/70%）"),
        ("school_baseline", 60, 80, "学校基线（60%/80%）"),
        ("rate_70", 70, 85, "中高已会率（70%/85%）"),
        ("rate_80", 80, 90, "较高已会率（80%/90%）"),
        ("strong_self_learner", 85, 95, "强自学（85%/95%）"),
        ("rate_95", 95, 100, "接近掌握（95%/100%）"),
    ]
    for sid, k1, k2, label in scenarios:
        stage_rows: Dict[str, Any] = {}
        total_weeks = 0
        for code, d in by_stage_diag.items():
            sw = int(d.get("school_sync_weeks") or 0)
            if sw <= 0:
                continue
            band_new = int(d.get("band_new_words") or 0)
            below1 = int(d.get("below_band_1_words") or 0)
            below2 = int(d.get("below_band_2plus_words") or 0)
            remediation = int(round(below1 * (1 - k1 / 100.0)))
            review_check = int(round(below2 * (1 - k2 / 100.0)))
            eff_new = band_new + remediation
            eff_eng = eff_new + review_check
            cap = float(((load_sim.get("by_stage") or {}).get(code) or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
            weekly_eng = eff_eng / max(1, sw)
            fits = cap <= 0 or weekly_eng <= cap + 1e-9
            req = sw if fits else int(math.ceil(eff_eng / cap - 1e-9))
            total_weeks += req
            stage_rows[code] = {
                "nominal_weeks": sw,
                "effective_new_words": eff_new,
                "effective_engaged_words": eff_eng,
                "weekly_engaged": round(weekly_eng, 2),
                "recommended_weekly_cap": round(cap, 1),
                "fits_nominal": bool(fits),
                "required_weeks": req,
                "extra_weeks": max(0, req - sw),
            }
        schedules.append({
            "scenario_id": sid,
            "label": label,
            "known_below_band_1_pct": k1,
            "known_below_band_2plus_pct": k2,
            "total_school_weeks": total_weeks,
            "extended_stages": [c for c, r in stage_rows.items() if not r["fits_nominal"]],
            "cet4_required_weeks": (stage_rows.get("cet4") or {}).get("required_weeks"),
            "cet6_required_weeks": (stage_rows.get("cet6") or {}).get("required_weeks"),
            "by_stage": stage_rows,
            "synthetic": True,
            "human_review": False,
        })
    by_id = {s["scenario_id"]: s for s in schedules}
    return {
        "schema": "cijie-continuous-diagnostic-v200-1.0",
        "policy": {
            "rule": "用起点诊断实际 known/unknown 比例替换 60%/80% 假设：带位新增词全部新学；低 1 带未知词补漏学习；低 2 带及以上未知词进入复习检测；超过学段满负荷推荐上限时自动延长周数。",
            "assumption_note": "本表为敏感性模拟，不是真实学生常模；正式产品必须用自适应起点诊断实测值填入。",
            "synthetic": True,
            "human_review": False,
        },
        "scenarios": schedules,
        "summary": {
            "zero_prior_weeks": by_id["zero_prior"]["total_school_weeks"],
            "school_baseline_weeks": by_id["school_baseline"]["total_school_weeks"],
            "strong_self_weeks": by_id["strong_self_learner"]["total_school_weeks"],
            "rate_95_weeks": by_id["rate_95"]["total_school_weeks"],
            "weeks_at_40_pct": by_id["rate_40"]["total_school_weeks"],
        },
        "note": "连续敏感性表用于替换『用户自猜属于哪个画像』；诊断越准，周数与周新词越可靠。",
        "synthetic": True,
        "human_review": False,
    }


def grade_term_load_matrix_v200(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """把学段总量拆到年级—学期—18 教学周，检查单学期峰值并标记高三下复习学期。"""
    diag = volume.get("diagnostic_entry_plans_v200") or {}
    load_sim = volume.get("load_simulation_v200") or {}
    schedules = volume.get("conditional_schedule_v200") or {}
    by_profile: Dict[str, Any] = {}
    for pname in ("school_baseline", "strong_self_learner", "zero_prior"):
        rows: list = []
        peak = 0.0
        all_fit = True
        for code, terms in TERM_SCHEDULE_v200.items():
            pr = ((diag.get("by_stage") or {}).get(code) or {}).get("profiles", {}).get(pname) or {}
            eff_new = int(pr.get("effective_new_words") or 0)
            eff_eng = int(pr.get("effective_engaged_words") or 0)
            cap = float(((load_sim.get("by_stage") or {}).get(code) or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
            if code == "senior" and terms:
                new_terms = list(terms[:5])
                review_terms = list(terms[5:])
            else:
                new_terms = list(terms)
                review_terms = []
            per_new = eff_new / max(1, len(new_terms))
            per_eng = eff_eng / max(1, len(new_terms))
            for term, weeks in new_terms:
                weekly_new = per_new / 18.0
                weekly_eng = per_eng / 18.0
                fits = cap <= 0 or weekly_eng <= cap + 1e-9
                all_fit = all_fit and fits
                peak = max(peak, weekly_eng)
                rows.append({
                    "stage": code,
                    "term": term,
                    "teaching_weeks": weeks,
                    "new_words": int(round(per_new)),
                    "engaged_words": int(round(per_eng)),
                    "weekly_new": round(weekly_new, 2),
                    "weekly_engaged": round(weekly_eng, 2),
                    "recommended_weekly_cap": round(cap, 1),
                    "fits_cap": bool(fits),
                    "review_only": False,
                })
            for term, weeks in review_terms:
                rows.append({
                    "stage": code,
                    "term": term,
                    "teaching_weeks": weeks,
                    "new_words": 0,
                    "engaged_words": 0,
                    "weekly_new": 0.0,
                    "weekly_engaged": 0.0,
                    "recommended_weekly_cap": round(cap, 1),
                    "fits_cap": True,
                    "review_only": True,
                    "note": "高三下不排新词，用于复习、整卷模拟与查漏。",
                })
        bridge = {
            "stage": "bridge", "term": "初一前暑期/初一前段（可选）", "teaching_weeks": 24,
            "new_words": 140, "engaged_words": 140, "weekly_new": 5.83, "weekly_engaged": 5.83,
            "recommended_weekly_cap": 10.0, "fits_cap": True, "review_only": False,
            "note": "不占 522 周正式校历；默认独立自学 24 周，学校可采用嵌入初中分散模式。",
        }
        by_profile[pname] = {
            "rows": rows,
            "optional_bridge": bridge,
            "peak_weekly_engaged": round(peak, 2),
            "all_school_terms_fit_cap": bool(all_fit),
            "total_terms": len(rows),
            "review_only_terms": [r["term"] for r in rows if r["review_only"]],
            "synthetic": True,
            "human_review": False,
        }
    return {
        "schema": "cijie-grade-term-load-matrix-v200-1.0",
        "policy": {
            "rule": "按六三制 36 教学周/学年、每学期 18 教学周，将学段诊断后新学与复习检测词数均摊到学期；高中前 5 学期新学、高三下 18 周复习；小学每学段 72 周拆 4 学期、初中 108 周拆 6 学期、CET-4 36 周拆 2 学期、CET-6 54 周拆 3 学期。",
            "blackout_note": "18 教学周沿用现有校历口径，不含期中/期末/模考周；真实排期应每学期另留 2～3 周考试黑窗，不得把黑窗周计入新词负荷。",
            "boundary": "均摊是规划基线，不是学校实际校历；学校可把学期词量前移或后移，但任一学期峰值不得超过满负荷推荐上限。",
            "synthetic": True,
            "human_review": False,
        },
        "by_profile": by_profile,
        "summary": {
            p: {
                "peak_weekly_engaged": v["peak_weekly_engaged"],
                "all_school_terms_fit_cap": v["all_school_terms_fit_cap"],
                "failing_terms": [r["term"] for r in v["rows"] if not r["fits_cap"]],
                "review_only_terms": v["review_only_terms"],
            }
            for p, v in by_profile.items()
        },
        "synthetic": True,
        "human_review": False,
    }


def depth_priority_queue_v200(volume: Mapping[str, Any], core: Mapping[str, Mapping[str, Any]],
                              adv: Mapping[str, Mapping[str, Any]],
                              lex: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    """冻结总量，按学段缺口与词频生成三层深度补齐队列与批次目标（不伪造内容）。"""
    coverage = volume.get("course_depth_coverage_v200") or {}
    priority_stages = list(coverage.get("depth_priority_stages") or ["cet4", "cet6", "senior", "junior"])
    stage_summaries: Dict[str, Any] = {}
    queue: Dict[str, Any] = {}
    batch_words: Dict[str, list] = {}
    predicted_additional = 0
    for code in priority_stages:
        cards = list(core[code]["cards"]) + list(adv[code]["cards"])
        incomplete = []
        missing_counter = Counter()
        for card in cards:
            missing = []
            if len(card.get("senses") or []) < 1:
                missing.append("senses")
            if len(card.get("phrases") or []) < 1:
                missing.append("phrases")
            if not bool(card.get("usage")):
                missing.append("usage")
            if not missing:
                continue
            for m in missing:
                missing_counter[m] += 1
            score = STAGE_WEIGHT_v200.get(code, 1) * 10.0 + float(card.get("zipf") or 0.0) + 0.5 * len(missing)
            incomplete.append({
                "w": card.get("w"),
                "pos": card.get("pos"),
                "zipf": round(float(card.get("zipf") or 0.0), 2),
                "missing_layers": missing,
                "priority_score": round(score, 2),
            })
        for item in incomplete:
            fam = (lex.get(item["w"]) or {}) if lex else {}
            if fam and fam.get("family_method") != "derivation":
                item["priority_score"] = round(item["priority_score"] + 2.0, 2)
        incomplete.sort(key=lambda x: (-x["priority_score"], str(x["w"])))
        stage_summaries[code] = {
            "words": len(cards),
            "three_layer_incomplete": len(incomplete),
            "missing_layer_counts": dict(missing_counter),
            "top_priority_count": min(20, len(incomplete)),
            "next_batch_size": min(50, len(incomplete)),
        }
        queue[code] = incomplete[:20]
        batch_words[code] = [r["w"] for r in incomplete[:50]]
        predicted_additional += min(50, len(incomplete))
    current_complete = int(((coverage.get("summary") or {}).get("three_layer_complete_count")) or 0)
    total_words = int(((coverage.get("summary") or {}).get("words")) or 5600)
    target_30 = int(math.ceil(total_words * 0.30))
    target_50 = int(math.ceil(total_words * 0.50))
    return {
        "schema": "cijie-depth-priority-queue-v200-1.0",
        "policy": {
            "rule": "冻结 5600 词总量；按学段优先级、zipf 与缺失层数排序，先生成可执行补齐队列，再由原创编辑流程逐词补充义项/短语/用法；不由程序自动编造内容。",
            "target_three_layer_pct_phase1": 30.0,
            "target_three_layer_pct_phase2": 50.0,
            "synthetic": True,
            "human_review": False,
        },
        "current": {
            "three_layer_complete_count": current_complete,
            "three_layer_complete_pct": round(current_complete / max(1, total_words) * 100, 1),
            "words": total_words,
        },
        "batch_plan": {
            "next_batch_size": predicted_additional,
            "predicted_complete_after_batch": current_complete + predicted_additional,
            "predicted_pct_after_batch": round((current_complete + predicted_additional) / max(1, total_words) * 100, 1),
            "gap_to_30_pct_words": max(0, target_30 - current_complete),
            "gap_to_50_pct_words": max(0, target_50 - current_complete),
            "batch_words_by_stage": batch_words,
            "note": "第一批每优先学段 50 词，共 %d 词；即使全部完成，三层完整率预计仅 %.1f%%，说明必须把它当作持续内容工程而非一次性报告。" % (
                predicted_additional, (current_complete + predicted_additional) / max(1, total_words) * 100),
        },
        "by_stage": stage_summaries,
        "priority_queue": queue,
        "synthetic": True,
        "human_review": False,
    }


def reader_rewrite_queue_v200(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """低龄读本覆盖率未达 95% 时，计算需替换的越级词 token 缺口与优先改写词。"""
    coverage = volume.get("text_coverage_v200") or {}
    by_stage = coverage.get("by_stage") or {}
    queue: Dict[str, Any] = {}
    for code, row in by_stage.items():
        if code not in ("primary_low", "primary_mid", "primary_high", "bridge"):
            continue
        cov = float(row.get("coverage_pct") or 0.0)
        target = 95.0
        tokens = int(row.get("tokens") or 0)
        hits = int(row.get("known_tokens") or 0)
        required_hits = int(math.ceil(tokens * target / 100.0))
        gap_tokens = max(0, required_hits - hits)
        if cov < target:
            queue[code] = {
                "coverage_pct": cov,
                "gap_to_95_pct_points": round(target - cov, 1),
                "tokens_total": tokens,
                "known_tokens": hits,
                "tokens_to_convert_to_known": gap_tokens,
                "top_out_of_scope_words": list(row.get("top_out_of_scope_words") or []),
                "action": "用累计已知词集改写读本或替换超纲词；不通过增加 5600 词总量来抬覆盖率。",
            }
    return {
        "schema": "cijie-reader-rewrite-queue-v200-1.0",
        "policy": {
            "target_pct": 95.0,
            "rule": "低龄与衔接阶段读本裸覆盖率低于 95% 时进入改写队列；优先用累计已知词改写，不增加课程总量；听力文本与阅读文本分开统计。",
            "synthetic": True,
            "human_review": False,
        },
        "stages_below_target": [c for c in (coverage.get("stages_below_target") or []) if c in ("primary_low", "primary_mid", "primary_high", "bridge")],
        "queue": queue,
        "summary": {
            "below_target_count": len(queue),
            "min_coverage_pct": min([v["coverage_pct"] for v in queue.values()], default=100.0),
            "total_tokens_to_convert": sum(v["tokens_to_convert_to_known"] for v in queue.values()),
        },
        "note": "v2.0 给出精确改写队列与 token 缺口，但不伪称已完成 267 周读本全部改写；后续需逐周原创改写并重新审计。",
        "synthetic": True,
        "human_review": False,
    }


def adult_path_v200(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """分离 K-12 学术路径与成人/大学 CET 路径，避免把成人学习者硬塞进 604 周零起点长路径。"""
    cond = volume.get("conditional_schedule_v200") or {}
    school = ((cond.get("by_profile") or {}).get("school_baseline") or {}).get("by_stage") or {}
    zero = ((cond.get("by_profile") or {}).get("zero_prior") or {}).get("by_stage") or {}
    cet4_s = int((school.get("cet4") or {}).get("required_weeks") or 36)
    cet6_s = int((school.get("cet6") or {}).get("required_weeks") or 54)
    cet4_z = int((zero.get("cet4") or {}).get("required_weeks") or 70)
    cet6_z = int((zero.get("cet6") or {}).get("required_weeks") or 102)
    return {
        "schema": "cijie-adult-path-v200-1.0",
        "k12_full_path_weeks": 604,
        "adult_cet_path": {
            "label": "成人/大学生 CET 起点路径（只从 CET-4 进入，不要求先走小学到高中 420 周）",
            "school_baseline_weeks": cet4_s + cet6_s,
            "zero_prior_cet_only_weeks": cet4_z + cet6_z,
            "note": "有高中基础者按 CET-4 36 周 + CET-6 54 周 = 90 周学校同步；完全零基础且只考 CET 者需 172 周，但仍不做小学低龄内容。",
        },
        "k12_path_note": "604 周仅指从小学低年级零起点走到 CET-6 的全路径，不作为成人学习或学校校历宣传口径。",
        "synthetic": True,
        "human_review": False,
    }


def build_v200_governance(volume: Mapping[str, Any], core: Mapping[str, Mapping[str, Any]],
                          adv: Mapping[str, Mapping[str, Any]],
                          lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """汇总 v2.0 六项治理输出；供课程包/面板/审计直接引用。"""
    three = three_line_targets_v200(volume, core, adv, lex)
    continuous = continuous_diagnostic_v200(volume)
    grade_term = grade_term_load_matrix_v200(volume)
    depth = depth_priority_queue_v200(volume, core, adv, lex)
    reader = reader_rewrite_queue_v200(volume)
    adult = adult_path_v200(volume)
    return {
        "three_line_targets_v200": three,
        "continuous_diagnostic_v200": continuous,
        "grade_term_load_matrix_v200": grade_term,
        "depth_priority_queue_v200": depth,
        "reader_rewrite_queue_v200": reader,
        "adult_path_v200": adult,
    }
