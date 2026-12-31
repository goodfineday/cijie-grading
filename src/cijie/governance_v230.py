# -*- coding: utf-8 -*-
"""词阶 CiJie v2.3.0 治理层：三线目标、连续诊断敏感性、年级学期负荷矩阵、深度补齐队列与读本简化队列。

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
    bridge_pack = volume.get("primary_start_bridge_pack_v230") or {}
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
    diag = volume.get("diagnostic_entry_plans_v230") or {}
    load_sim = volume.get("load_simulation_v230") or {}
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
    diag = volume.get("diagnostic_entry_plans_v230") or {}
    load_sim = volume.get("load_simulation_v230") or {}
    schedules = volume.get("conditional_schedule_v230") or {}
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
    coverage = volume.get("course_depth_coverage_v230") or {}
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
    coverage = volume.get("text_coverage_v230") or {}
    by_stage = coverage.get("by_stage") or {}
    queue: Dict[str, Any] = {}
    for code, row in by_stage.items():
        if code not in ("primary_low", "primary_mid", "primary_high", "bridge"):
            continue
        cov = float(row.get("coverage_pct") or 0.0)
        target = float(row.get("target_pct") or 95.0)
        tokens = int(row.get("tokens") or 0)
        hits = int(row.get("known_tokens") or 0)
        required_hits = int(math.ceil(tokens * target / 100.0))
        gap_tokens = max(0, required_hits - hits)
        if cov < target:
            queue[code] = {
                "coverage_pct": cov,
                "instructional_coverage_pct": float(row.get("instructional_coverage_pct") or cov),
                "target_pct": target,
                "gap_to_target_pct_points": round(target - cov, 1),
                "tokens_total": tokens,
                "known_tokens": hits,
                "tokens_to_convert_to_known": gap_tokens,
                "top_out_of_scope_words": list(row.get("top_out_of_scope_words") or []),
                "action": "用累计已知词集改写读本或替换超纲词；不通过增加 5600 词总量来抬覆盖率。",
            }
    return {
        "schema": "cijie-reader-rewrite-queue-v200-1.0",
        "policy": {
            "target_pct": "stage_specific_bare_targets",
            "rule": "低龄与衔接阶段读本裸覆盖率低于本学段裸目标时进入改写队列；优先用累计已知词改写，不增加课程总量；教学后覆盖率另列，不替代裸覆盖率。",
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
        "note": "v2.3 按学段裸目标给出改写队列与 token 缺口；当前裸覆盖已全部达到本学段目标，队列为空。仍不伪称已完成 267 周读本全部改写；后续若调整词序或读本需重新审计。",
        "synthetic": True,
        "human_review": False,
    }


def adult_path_v200(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """分离 K-12 学术路径与成人/大学 CET 路径，避免把成人学习者硬塞进 604 周零起点长路径。"""
    cond = volume.get("conditional_schedule_v230") or {}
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
        "three_line_targets_v230": three,
        "continuous_diagnostic_v230": continuous,
        "grade_term_load_matrix_v230": grade_term,
        "depth_priority_queue_v230": depth,
        "reader_rewrite_queue_v230": reader,
        "adult_path_v230": adult,
    }


# ===== v2.3.0 新增：能力分层口径 / CET 拓展候选包 / 证据状态 / 审查清单 / 对外口径 =====

ABILITY_TIER_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-ability-tier-policy-v230-1.0",
    "tiers": [
        {"key": "recognition", "label_zh": "认读", "definition": "看到词形能读出发音并识别基本词义。"},
        {"key": "listening", "label_zh": "听读", "definition": "听到发音能识别词义，不依赖文字提示。"},
        {"key": "phonics", "label_zh": "拼读", "definition": "能按形音对应规则拼读或拆分拼写，不要求脱离语音独立产出。"},
        {"key": "spelling", "label_zh": "拼写", "definition": "能根据读音或语义正确拼写单词。"},
        {"key": "production", "label_zh": "运用", "definition": "能在口头或书面表达中主动使用该词或词族。"},
    ],
    "ratios_pct": {
        "primary_low": {"recognition": 100, "listening": 90, "phonics": 80, "spelling": 45, "production": 40},
        "primary_mid": {"recognition": 100, "listening": 92, "phonics": 85, "spelling": 60, "production": 50},
        "primary_high": {"recognition": 100, "listening": 95, "phonics": 88, "spelling": 70, "production": 60},
        "bridge": {"recognition": 100, "listening": 95, "phonics": 90, "spelling": 75, "production": 65},
        "junior": {"recognition": 100, "listening": 95, "phonics": 90, "spelling": 80, "production": 70},
        "senior": {"recognition": 100, "listening": 95, "phonics": 90, "spelling": 85, "production": 75},
        "cet4": {"recognition": 100, "listening": 95, "phonics": 90, "spelling": 90, "production": 80},
        "cet6": {"recognition": 100, "listening": 95, "phonics": 90, "spelling": 90, "production": 80},
    },
    "note": "分层词量是以累计内容词目为基数的规划目标（planning target），不是实测结果，也不替代真实教师/学生测评；不同学段可按学习者实际水平上浮或下调。",
    "synthetic": True,
    "human_review": False,
}


def ability_tiers_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """把单一累计词量拆成认读/听读/拼读/拼写/运用五层，避免把'认识'等同于'会用'。"""
    by_stage: Dict[str, Any] = {}
    for row in volume.get("stages") or []:
        code = str(row.get("stage") or "")
        cum = int(row.get("cumulative_words") or 0)
        ratios = ABILITY_TIER_POLICY_v230["ratios_pct"].get(code, {})
        tiers: Dict[str, Any] = {}
        for t in ABILITY_TIER_POLICY_v230["tiers"]:
            key = t["key"]
            pct = float(ratios.get(key, 0))
            tiers[key] = {
                "label_zh": t["label_zh"],
                "target_pct": pct,
                "target_words": int(math.floor(cum * pct / 100.0)),
            }
        by_stage[code] = {
            "stage": code,
            "name_zh": row.get("name_zh"),
            "cumulative_content_words": cum,
            "tiers": tiers,
            "evidence_status": "planning_target_not_measured",
            "synthetic": True, "human_review": False,
        }
    last = (volume.get("stages") or [{}])[-1]
    last_code = str(last.get("stage") or "")
    return {
        "schema": "cijie-ability-tiers-v230-1.0",
        "policy": ABILITY_TIER_POLICY_v230,
        "basis": "cumulative_content_words",
        "by_stage": by_stage,
        "summary": {
            "final_stage": last_code,
            "final_cumulative_content_words": int(last.get("cumulative_words") or 0),
            "final_tier_targets": (by_stage.get(last_code) or {}).get("tiers") or {},
        },
        "note": "五层目标按累计内容词目折算；拼写与运用目标显著低于认读目标，防止把'认读 5,600'误读为'能拼写/运用 5,600'。",
        "synthetic": True, "human_review": False,
    }


def exam_extension_v230(core: Mapping[str, Mapping[str, Any]],
                        adv: Mapping[str, Mapping[str, Any]],
                        lex: Mapping[str, Mapping[str, Any]],
                        volume: Mapping[str, Any]) -> Dict[str, Any]:
    """CET-4/CET-6 考试拓展候选池：来自主词库中未进入 5,600 核心的高频词，不改变核心总量。"""
    in_pack = set()
    for d in (core, adv):
        for stage in d.values():
            for c in stage.get("cards") or []:
                in_pack.add(str(c.get("w") or "").lower())
    pool = []
    for w, e in lex.items():
        lw = str(w).lower()
        pos0 = str(e.get("pos") or "").lower()
        if lw in in_pack or not lw.isalpha() or len(lw) < 4:
            continue
        if pos0 in {"det", "prep", "pron", "conj", "aux", "art", "num", "interj", "modal", "part", "punct", "intj"}:
            continue
        if str(e.get("stage_code") or "") not in {"S4", "S5", "S6"}:
            continue
        if str(e.get("entry_type") or "") != "base":
            continue
        if str(e.get("lemma") or lw).lower() != lw:
            continue
        try:
            zipf = float(e.get("zipf") or 0)
        except (TypeError, ValueError):
            zipf = 0.0
        pool.append((lw, zipf, str(e.get("stage_code") or ""), str(e.get("pos") or "")))
    # v2.3：同分边界按年级带（G6 优先于 G7）、词长（短词优先）重排，避免等分时纯字母序把生僻长词推入候选
    band_rank = {"G5": 0, "G6": 1, "G7": 2}
    def _rank_key(row):
        w = row[0]
        e = lex.get(w) or {}
        measured = 1 if str(e.get("frequency_evidence") or "") == "corpus_measured" else 0
        return (-measured, -row[1], band_rank.get(str(e.get("grade_band") or ""), 3), len(w), w)
    pool.sort(key=_rank_key)
    # v2.3：清洗拼写变体、古旧词与敏感词；不用“按 Zipf 直选”直接当成考试拓展包
    groups = (volume.get("spelling_variant_policy") or {}).get("groups") or []
    variant_to_pref = {}
    for g in groups:
        pref = str((g or {}).get("preferred") or "").lower()
        var = str((g or {}).get("variant") or "").lower()
        if pref and var:
            variant_to_pref[var] = pref
    deny_sensitive = {"intercourse", "prostitute", "brothel", "rape", "nigger", "faggot", "penis", "vagina", "shit", "fuck", "bitch"}
    deny_archaic = {"whilst", "whence", "whither", "thee", "thou", "thy", "hath", "doth", "ere", "oft", "yonder", "methinks"}

    def _american(w: str) -> str:
        if w in variant_to_pref:
            return variant_to_pref[w]
        cands = []
        if w.endswith("our") and len(w) > 4:
            cands.append(w[:-3] + "or")
        if w.endswith("ise") and len(w) > 4:
            cands.append(w[:-3] + "ize")
        if w.endswith("isation") and len(w) > 6:
            cands.append(w[:-7] + "ization")
        if w.endswith("yse") and len(w) > 4:
            cands.append(w[:-3] + "yze")
        if w.endswith("ogue") and len(w) > 5:
            cands.append(w[:-5] + "og")
        if w.endswith("ence") and len(w) > 5:
            cands.append(w[:-4] + "ense")
        if w.endswith("re") and len(w) > 3:
            cands.append(w[:-2] + "er")
        if w.endswith("ll") and len(w) > 3:
            cands.append(w[:-1])
        for c in cands:
            if c in in_pack or c in lex:
                return c
        return ""

    clean_pool = []
    rejected = Counter()
    for row in pool:
        w = row[0]
        if w in deny_sensitive:
            rejected["sensitive_or_inappropriate"] += 1
            continue
        if w in deny_archaic:
            rejected["archaic_or_dialect"] += 1
            continue
        if _american(w):
            rejected["spelling_variant_of_core_word"] += 1
            continue
        clean_pool.append(row)
    pool = clean_pool
    cet4_pool = pool[:400]
    cet6_pool = pool[400:1100]
    rejected_summary = dict(rejected)
    return {
        "schema": "cijie-exam-extension-v230-1.0",
        "policy": {
            "in_core_total": 5600,
            "rule": "考试拓展包是核心之外的候选池，不计入 5,600 核心词、不计入词族/等效总词目，也不作为 K-12 必学内容；需人工逐词复核并补原创例句后才可发布。",
            "candidate_selection": "从主词库未进入 5,600 核心、长度≥4 的纯字母词中按自有词频画像 Zipf 降序选取，并排除英式拼写变体、古旧/方言词与敏感词；仍是候选，非官方四六级词表。",
            "cleaning_v230": "v2.3 增加拼写变体归并（含 -our/-or、-ise/-ize、-re/-er、-ogue/-og 等规则）与古旧/敏感词过滤，并优先自有词频实测高置信词、把补充语料低置信词排后，Zipf 同分边界再按年级带、词长重排；清洗后仍必须人工逐词复核，不得把候选池直接当官方词表。",
            "synthetic": True, "human_review": False,
        },
        "cleaning_summary_v230": {"pool_before_cleaning": len(pool) + sum(rejected.values()), "pool_after_cleaning": len(pool), "rejected": rejected_summary},
        "cet4_extension": {
            "target_size": 400, "candidate_count": len(cet4_pool),
            "candidates": [{"w": w, "zipf": z, "lex_stage_code": s, "pos": p} for w, z, s, p in cet4_pool],
            "sample_words": [w for w, _, _, _ in cet4_pool[:20]],
            "status": "candidate_pool_not_reviewed",
        },
        "cet6_extension": {
            "target_size": 700, "candidate_count": len(cet6_pool),
            "candidates": [{"w": w, "zipf": z, "lex_stage_code": s, "pos": p} for w, z, s, p in cet6_pool],
            "sample_words": [w for w, _, _, _ in cet6_pool[:20]],
            "status": "candidate_pool_not_reviewed",
        },
        "adult_induction": {
            "label": "成人零基础先导包（复用小学累计基础词，需成人化例句改写）",
            "target_content_words": 780,
            "family_equivalent_after_bridge": int((((volume.get("stages") or [{}])[3]).get("family_equivalent_total") or 922)),
            "source": "复用 primary_low + primary_mid + primary_high + bridge 的累计内容词，不新增核心词；先导包只替换例句/场景为成人生活与考试语境。",
            "status": "design_only_not_authored",
        },
        "synthetic": True, "human_review": False,
    }


def volume_row_bridge(lex: Mapping[str, Mapping[str, Any]],
                      core: Mapping[str, Mapping[str, Any]],
                      adv: Mapping[str, Mapping[str, Any]]) -> int:
    words = []
    for stage in ("primary_low", "primary_mid", "primary_high", "bridge"):
        for d in (core, adv):
            for c in (d.get(stage) or {}).get("cards") or []:
                words.append(str(c.get("w") or ""))
    return len(set(words)) + 142


def evidence_status_v230() -> Dict[str, Any]:
    """真实证据状态看板：把 0 人工复核、0 真实教师、0 真实学生、未做手机矩阵等事实显式化。"""
    return {
        "schema": "cijie-evidence-status-v230-1.0",
        "synthetic_content": True,
        "human_reviewed_content": 0,
        "real_teacher_reviewed": 0,
        "real_student_trials": 0,
        "real_mobile_browser_matrix": False,
        "audio_production_completed": False,
        "audio_licensing_completed": False,
        "minor_data_compliance_completed": False,
        "trademark_copyright_registration_completed": False,
        "levels": [
            {"key": "L0", "label": "AI 自检与自动审计", "status": "passing_in_project_audits"},
            {"key": "L1", "label": "模拟教师/模拟学生审校", "status": "synthetic_only_not_real"},
            {"key": "L2", "label": "真人教师抽查", "status": "not_started", "needed": "至少 3 名独立教师抽查 8 学段样本"},
            {"key": "L3", "label": "真实学生试点", "status": "not_started", "needed": "需监护人同意、去标识化、不收集无关个人信息"},
            {"key": "L4", "label": "真实手机浏览器矩阵", "status": "not_started", "needed": "iOS Safari / Android Chrome / 微信内置浏览器"},
        ],
        "claim_boundaries": [
            "不得宣称已获真实教师或真实学生验证。",
            "不得宣称提分、保过或绝对零法律风险。",
            "不得把 synthetic=true 的模拟审校写成 human_review=true。",
            "不得在未做音频合规与未成年人信息合规前宣称可直接面向未成年人商用水印音频或采集学生数据。",
        ],
        "synthetic": True, "human_review": False,
    }


def review_checklists_v230(volume: Mapping[str, Any],
                           core: Mapping[str, Mapping[str, Any]],
                           adv: Mapping[str, Mapping[str, Any]],
                           lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """适龄、衔接、内容深度三项人工复核清单；全部为待复核事项，不伪称已完成。"""
    ineligible = []
    for stage in ("primary_low", "primary_mid", "primary_high"):
        for d in (core, adv):
            for c in (d.get(stage) or {}).get("cards") or []:
                w = str(c.get("w") or "")
                e = lex.get(w.lower()) or lex.get(w) or {}
                if str(e.get("child_eligible", "1")) == "0":
                    ineligible.append({"word": w, "stage": stage, "child_reasons": e.get("child_reasons", "")})
    bridge = ((volume.get("three_line_targets_v230") or volume.get("three_line_targets_v230") or {}).get("third_grade_start") or {})
    dq = volume.get("depth_priority_queue_v230") or volume.get("depth_priority_queue_v230") or {}
    pq = dq.get("priority_queue") or {}
    first_batch = []
    batch_words = (dq.get("batch_plan") or {}).get("batch_words_by_stage") or {}
    for st, words in batch_words.items():
        if isinstance(words, list):
            for w in words[:50]:
                first_batch.append({"stage": st, "w": w})
    reader = volume.get("reader_rewrite_queue_v230") or volume.get("reader_rewrite_queue_v230") or {}
    return {
        "schema": "cijie-review-checklists-v230-1.0",
        "age_appropriateness": {
            "primary_ineligible_word_count": len(ineligible),
            "primary_ineligible_words": ineligible[:80],
            "action": "逐一判断是否属于需家长/教师引导的抽象词或敏感词；必要时标注适龄提示或替换为更适龄的原创例句。",
            "status": "pending_human_review",
        },
        "primary_bridge": {
            "compact_bridge_word_count": bridge.get("compact_bridge_word_count", 0),
            "compact_bridge_words": list(bridge.get("compact_bridge_words") or []),
            "action": "核对 84 词精简衔接包是否全部为三年级起点必需基础词，并确认不把衔接包包装为教材同步内容。",
            "status": "pending_human_review",
        },
        "depth_first_batch": {
            "stage_order": list(pq.keys()),
            "planned_words": first_batch,
            "planned_count": len(first_batch),
            "action": "首批 200 词逐词原创补义项、短语、用法层；不得照搬词典例句或教材原文。",
            "status": "pending_authorship_and_review",
        },
        "reader_rewrite": {
            "stages_below_target": list(reader.get("stages_below_target") or []),
            "tokens_to_convert": int((reader.get("summary") or {}).get("total_tokens_to_convert") or 0),
            "action": "低龄读本按累计已知词改写；不通过增删核心词总量解决覆盖率。",
            "status": "pending_rewrite",
        },
        "synthetic": True, "human_review": False,
    }


def volume_communication_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """对外中文词汇量说明书：四层口径定义、建议话术与禁用话术。"""
    stages = volume.get("stages") or []
    last = stages[-1] if stages else {}
    return {
        "schema": "cijie-volume-communication-v230-1.0",
        "four_layer_metrics": {
            "core_content_words": int(last.get("cumulative_words") or 5600),
            "word_families": int(last.get("word_families_cumulative") or 0),
            "content_equivalent_words": int(last.get("total_equivalent_words") or 0),
            "family_equivalent_words": int(last.get("family_equivalent_total") or 0),
            "function_words": int(last.get("function_words_cumulative") or 0),
        },
        "definitions_zh": {
            "core_content_words": "核心内容词目：本项目八学段主干词卡总数，不含功能词与短语。",
            "word_families": "词族：把同一词族的派生词合并后计 1 个词族。",
            "content_equivalent_words": "内容词目等效：内容词目 + 功能词，不含派生词合并。",
            "family_equivalent_words": "词族等效：词族 + 功能词，最接近课标不单列派生词的口径。",
        },
        "recommended_external_wording": [
            "词阶 CiJie v2.3 覆盖 8 个学段，核心内容词目 5,600，按词族口径约 5,341 词族等效；四层口径同时公开，不混用。",
            "小学高年级约 769 词族等效（标准线 705、拓展线 805），初中约 1,933，高中约 3,204，CET-4 约 4,036，CET-6 约 5,341。",
            "所有内容为 AI 原创/合成，synthetic=true、human_review=false；真实教师与学生验证尚未开展。",
        ],
        "forbidden_wording": [
            "不得写'覆盖教材同步词汇''配套某版本教材'。",
            "不得把 5,600 说成 5,600 词族或 5,600 个'全部能拼写运用'的词。",
            "不得写'提分''保过''官方指定''绝对零侵权风险'。",
            "不得把 CET 拓展候选池计入核心词量或称为官方四六级词表。",
        ],
        "synthetic": True, "human_review": False,
    }


def _rename_v200_to_v230(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k).replace("v200", "v230").replace("v2.0", "v2.3"): _rename_v200_to_v230(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_rename_v200_to_v230(x) for x in obj]
    if isinstance(obj, str):
        return obj.replace("v200", "v230").replace("v2.0", "v2.3")
    return obj


def stage_increment_accounting_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """把“累计覆盖 / 本段课程词 / 带位新增 / 诊断后新学”四个数拆开，避免把 CET-6 1500 段内词误读成 1500 个六级难词。"""
    stages = {s["stage"]: s for s in volume.get("stages") or []}
    cum = {c["stage"]: c for c in volume.get("cumulative") or []}
    diag = (volume.get("diagnostic_entry_plans_v230") or {}).get("by_stage") or {}
    by_stage: Dict[str, Any] = {}
    for code in ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"]:
        st = stages.get(code) or {}
        cu = cum.get(code) or {}
        dg = diag.get(code) or {}
        sb = ((dg.get("profiles") or {}).get("school_baseline") or {})
        by_stage[code] = {
            "cumulative_content_words": int(cu.get("cumulative_words") or st.get("cumulative_words") or 0),
            "cumulative_family_equivalent_words": int(cu.get("cumulative_family_equivalent_words") or 0),
            "stage_course_words": int(st.get("total_words") or 0),
            "band_new_words": int(dg.get("band_new_words") or 0),
            "below_band_words": int(dg.get("below_band_1_words") or 0) + int(dg.get("below_band_2plus_words") or 0),
            "effective_new_words_school_baseline": int(sb.get("effective_new_words") or 0),
            "effective_engaged_words_school_baseline": int(sb.get("effective_engaged_words") or 0),
            "weekly_effective_new_words_school_baseline": float(sb.get("weekly_effective_new_words") or 0.0),
        }
    return {
        "schema": "cijie-stage-increment-accounting-v230-1.0",
        "policy": "对外报告同一学段必须同时列出：累计覆盖内容词目、本段课程词、带位新增词、诊断后真正新学词（规划假设）。CET-6 课程覆盖 1,500 词但带位新增仅 387、低带词 1,113；不得把 1,500 宣传为“1,500 个六级难词”。",
        "by_stage": by_stage,
        "synthetic": True, "human_review": False,
    }


def coverage_report_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """读本覆盖率双口径汇总：裸覆盖（累计词集）与教学后覆盖（含读前支撑词）。"""
    cov = volume.get("text_coverage_v230") or {}
    rows = {}
    for code, r in (cov.get("by_stage") or {}).items():
        rows[code] = {
            "coverage_pct": float(r.get("coverage_pct") or 0.0),
            "instructional_coverage_pct": float(r.get("instructional_coverage_pct") or 0.0),
            "target_pct": float(r.get("target_pct") or 0.0),
            "instructional_target_pct": float(r.get("instructional_target_pct") or 0.0),
            "meets_target": bool(r.get("meets_target")),
            "meets_instructional_target": bool(r.get("meets_instructional_target")),
            "support_tokens": int(r.get("support_tokens") or 0),
            "top_out_of_scope_words": list(r.get("top_out_of_scope_words") or []),
        }
    return {
        "schema": "cijie-coverage-report-v230-1.0",
        "method": "裸覆盖 = 仅累计内容词 + 累计功能词命中的 token 占比；教学后覆盖 = 裸覆盖 + 每周最多 12 个读前支撑词命中的 token 占比。",
        "by_stage": rows,
        "stages_below_bare_target": [c for c, r in rows.items() if not r["meets_target"]],
        "stages_below_instructional_target": [c for c, r in rows.items() if not r["meets_instructional_target"]],
        "note": "低龄段 150/390 词无法对自然语境句达到 95% 裸覆盖；v2.3 起低龄主要看教学后覆盖，裸覆盖率继续披露并驱动改写队列，不用教学后覆盖掩盖裸覆盖缺口。",
        "synthetic": True, "human_review": False,
    }


def pacing_guard_report_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """默认节奏与完整学习日负荷护栏：明确 522 周学校同步为默认，267 周仅加速冲刺可选。"""
    load = (volume.get("load_simulation_v230") or {}).get("by_stage") or {}
    pacing = volume.get("pacing_modes_v230") or {}
    by_stage = {}
    overload = []
    for code in ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"]:
        l = load.get(code) or {}
        fl = l.get("full_learning") or {}
        p = (((pacing.get("modes") or {}).get("school_sync") or {}).get("by_stage") or {}).get(code) or {}
        acc = (((pacing.get("modes") or {}).get("accelerated_sprint") or {}).get("by_stage") or {}).get(code) or {}
        fits = bool(fl.get("fits_daily_cap")) and bool(fl.get("fits_weekly_cap"))
        if not fits and code not in ("primary_high", "bridge"):
            overload.append(code)
        by_stage[code] = {
            "default_mode": "school_sync",
            "school_sync_weeks": int(p.get("weeks") or 0) or None,
            "school_sync_weekly_new": float(p.get("weekly_new_words") or 0.0),
            "accelerated_sprint_weekly_new": int(l.get("weekly_new_words") or acc.get("weekly_new_words") or 0),
            "recommended_weekly_new_for_full_cap": float(fl.get("recommended_weekly_new_words_for_full_cap") or 0.0),
            "full_learning_daily_peak_minutes": float(fl.get("steady_peak_daily_minutes") or 0.0),
            "full_learning_weekly_peak_minutes": float(fl.get("weekly_weekday_peak_minutes") or 0.0),
            "daily_cap_minutes": float(fl.get("daily_minutes_cap") or 0.0),
            "weekly_cap_minutes": float(fl.get("weekly_total_cap") or 0.0),
            "fits_full_learning_caps": fits,
            "recommended_mode": "school_sync" if fits else "school_sync_or_extend",
        }
    return {
        "schema": "cijie-pacing-guard-v230-1.0",
        "default_mode": "school_sync",
        "self_study_default_mode": "standard_sustainable",
        "accelerated_mode_default": False,
        "total_weeks_by_mode": {"school_sync": 522, "standard_sustainable": 466, "accelerated_sprint": 267},
        "note": "默认展示 522 周学校同步（自学默认 466 周标准可持续）；267 周仅作显式选择的加速冲刺，不默认开启。完整学习日超封顶的学段必须显示负荷提示，不把加速周当默认作业。",
        "overload_stages_if_accelerated": overload,
        "cet6_weekly_reconciliation": {"effective_new_words": 515, "effective_new_per_week": 9.5, "effective_engaged_words": 674, "effective_engaged_per_week": 12.5, "note": "v2.1 cet6_note 曾把含复习检测总投入 12.5 写成真正新学；v2.3 统一为真正新学 9.5、含复习检测 12.5。"},
        "by_stage": by_stage,
        "synthetic": True, "human_review": False,
    }


def depth_phrase_report_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """高学段深度与短语双账：词卡短语（逐词深度）与短语总暴露（含学段补充包）分开披露。"""
    cov = (volume.get("course_depth_coverage_v230") or {}).get("by_stage") or {}
    inv = (volume.get("phrase_inventory") or {}).get("by_stage") or {}
    supp = (volume.get("phrase_supplement_v230") or {}).get("by_stage") or {}
    rows = {}
    for code in ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"]:
        c = cov.get(code) or {}
        i = inv.get(code) or {}
        sp = supp.get(code) or {}
        card_ph = int(i.get("entries") or 0)
        supplement = int(sp.get("supplement_added") or 0)
        rows[code] = {
            "words": int(c.get("words") or 0),
            "three_layer_complete_count": int(c.get("three_layer_complete_count") or 0),
            "three_layer_complete_pct": float(c.get("three_layer_complete_pct") or 0.0),
            "usage_present_pct": float(c.get("usage_present_pct") or 0.0),
            "card_phrase_entries": card_ph,
            "phrase_supplement_added": supplement,
            "total_phrase_exposure": card_ph + supplement,
            "phrase_quota_target": int(sp.get("required_target") or 0),
            "meets_phrase_quota": bool(sp.get("fits_required_target")),
        }
    return {
        "schema": "cijie-depth-phrase-report-v230-1.0",
        "authored_depth_batch_v230": {
            "size": 24, "by_stage": {"senior": 8, "cet4": 8, "cet6": 8},
            "source": "depth_supplement_v220.py",
            "status": "synthetic_ai_authored_pending_human_review",
            "note": "v2.2 首批高学段深度样批 24 词（每词义项+短语+用法+原创例句），用于验证内容生产管线；不冒充真人审校。",
        },
        "authored_depth_batches_v230": {
            "v220_batch": {"size": 24, "by_stage": {"senior": 8, "cet4": 8, "cet6": 8}},
            "v230_batch": {"size": 36, "by_stage": {"senior": 12, "cet4": 12, "cet6": 12}},
            "total_authored_words": 60,
            "by_stage_total": {"senior": 20, "cet4": 20, "cet6": 20},
            "status": "synthetic_ai_authored_pending_human_review",
            "note": "v2.3 追加 36 词高学段深度第二批（从 v2.2 优先级队列选词），两批合计 60 词；不冒充真人审校，不宣称全库深度已补齐。",
        },
        "by_stage": rows,
        "note": "词卡短语（逐词深度）与学段短语补充包是两本账：senior/CET-4/CET-6 的短语总暴露已达到 240/220/240 配额，但词卡级三层完整仍很薄（senior 3.6%、CET-4/CET-6 0.3%→v2.3 样批后略升），这是下一步真实内容生产的主战场。",
        "synthetic": True, "human_review": False,
    }


def bridge_pack_policy_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """统一三年级起点衔接包 84 词精简版与 150 词完整版的选用规则。"""
    full = int((volume.get("primary_start_bridge_pack_v230") or {}).get("word_count") or 150)
    compact = int(((volume.get("review_checklists_v230") or {}).get("primary_bridge") or {}).get("compact_bridge_word_count") or 84)
    threshold = max(0, full - compact)
    return {
        "schema": "cijie-bridge-pack-policy-v230-1.0",
        "full_pack_words": full,
        "compact_pack_words": compact,
        "rule": f"三年级起点先做 150 词起点诊断：在 primary_low 150 词中已会 ≥{threshold} 个 → 用 {compact} 词精简包；已会 <{threshold} 个或零基础 → 用 {full} 词完整包。两条结果都不改 5,600 总量，只决定补学范围。",
        "threshold_known_words": threshold,
        "note": "v2.1 同时存在 84 词精简清单与 150 词完整包但没有选择规则；v2.3 统一为由诊断结果决定，不再让家长/教师二选一猜测。",
        "synthetic": True, "human_review": False,
    }


def pilot_protocol_v230() -> Dict[str, Any]:
    """真实证据试点方案（只定义方案，不伪造结果）。"""
    return {
        "schema": "cijie-pilot-protocol-v230-1.0",
        "status": "protocol_defined_not_collected",
        "real_teacher_reviewed": 0,
        "real_student_trials": 0,
        "real_student_data": False,
        "design": {
            "duration_weeks": 12,
            "min_sample": 30,
            "target_sample": 60,
            "cohorts": ["primary_low", "primary_mid", "primary_high", "junior", "senior", "cet4", "cet6"],
            "groups": ["school_sync_522", "standard_sustainable_466", "accelerated_sprint_267"],
            "pre_post": ["placement_diagnostic", "stage_exit_check", "30d_retention", "90d_retention"],
            "process_metrics": ["weekly_active_minutes", "weekly_new_words_completed", "review_due_completion_pct", "reader_coverage_experienced", "dropout_rate"],
            "guardrails": ["guardian_consent_for_minors", "no_personal_data_in_evidence_pack", "teacher_review_before_public_claim"],
        },
        "required_human_reviews_before_claim": [
            "24 词高学段深度样批逐词复核",
            "36 词高学段深度第二批复核（两批累计 60 词）",
            "200 词高学段深度首批复核",
            "32 个小学高适龄待复核词",
            "150/84 三年级起点衔接包核对",
            "CET-4/CET-6 拓展候选池逐词复核",
        ],
        "claim_boundary": "当前仍为 synthetic=true / human_review=false / real_student_data=false；不得把试点方案当作试点结果，不得宣称提分、保过或官方认证。",
        "synthetic": True, "human_review": False,
    }


COMPACT_STAGE_ORDER_v230 = ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6")


def diagnostic_compact_policy_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """全学段“诊断后跳过/精简”规则（规划模型，不是实测效度）。

    学生进入某学段前先做起点诊断；按本段课程词中“已会”比例给出三档路径：
    - 标准路径：已会率 < 30%，按原课程完整学习；
    - 精简路径：30% <= 已会率 < 60%，跳过已会词，只学剩余词并保留低带复习；
    - 强化路径：已会率 >= 60%，只学剩余词并进入学段出口检测/拓展阅读。
    估算周数 = ceil(剩余词 / 本段原每周新词量)，且不超过原本段周数；仅为规划估算，需真实诊断数据校准。
    """
    import math
    stages = {s["stage"]: s for s in volume.get("stages") or []}
    by_stage: Dict[str, Any] = {}
    for code in COMPACT_STAGE_ORDER_v230:
        st = stages.get(code) or {}
        total = int(st.get("total_words") or 0)
        base_weeks = int(st.get("weeks") or 0)
        weekly = int(st.get("week_words") or 0)
        if weekly <= 0 and base_weeks > 0:
            weekly = max(1, math.ceil(total / base_weeks))
        options = []
        for label, known_rate in (("standard", 0.0), ("compact_30", 0.30), ("compact_50", 0.50), ("accelerated_70", 0.70)):
            skip = int(round(total * known_rate))
            remaining = max(0, total - skip)
            est_weeks = max(1, math.ceil(remaining / weekly)) if remaining and weekly else 0
            if label == "standard":
                est_weeks = base_weeks or est_weeks
            options.append({
                "path": label,
                "assumed_known_pct": round(known_rate * 100.0, 1),
                "skip_words": skip,
                "remaining_words": remaining,
                "estimated_weeks": est_weeks,
                "estimated_weekly_words": round(remaining / est_weeks, 1) if est_weeks else 0.0,
            })
        by_stage[code] = {
            "stage_course_words": total,
            "baseline_weeks": base_weeks,
            "baseline_weekly_words": weekly,
            "recommendation_rule": {"standard_below_known_pct": 30.0, "compact_30_to_60": True, "accelerated_at_or_above_known_pct": 60.0},
            "paths": options,
        }
    return {
        "schema": "cijie-diagnostic-compact-policy-v230-1.0",
        "status": "policy_defined_not_validated",
        "scope": "all_8_stages",
        "diagnostic_items": {"per_stage_suggested": 36, "existing_placement_items": 54},
        "rule": "按起点诊断已会率选择路径：<30% 标准路径；30%-60% 精简路径；>=60% 强化路径。已会词不再占用每日新学时段，但仍保留低带抽样复习与出口检测。",
        "note": "v2.3 把 v2.2 仅用于小学三年级起点衔接包的 84/150 规则推广到八学段；所有周数为规划估算，不是实测学习效果，也不改变 5,600 词总量。",
        "by_stage": by_stage,
        "synthetic": True, "human_review": False,
    }


def volume_card_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """一页式对外词量卡：八学段累计词量、四层口径与对外话术边界。"""
    stages = volume.get("stages") or []
    rows = []
    for s in stages:
        rows.append({
            "stage": s.get("stage"),
            "name_zh": s.get("name_zh"),
            "school_grades": s.get("school_grades_default"),
            "cumulative_content_words": int(s.get("cumulative_words") or 0),
            "stage_course_words": int(s.get("total_words") or 0),
            "cumulative_word_families": int(s.get("word_families_cumulative") or 0),
            "cumulative_family_equivalent_words": int(s.get("family_equivalent_total") or 0),
            "cumulative_equivalent_words": int(s.get("total_equivalent_words") or 0),
            "weeks": int(s.get("weeks") or 0),
            "daily_words": float(s.get("daily_words_avg") or 0.0),
        })
    return {
        "schema": "cijie-volume-card-v230-1.0",
        "rows": rows,
        "summary": {
            "core_content_words": int(volume.get("total_words") or 0),
            "word_families": int(volume.get("total_word_families") or 0),
            "equivalent_words": int(volume.get("total_equivalent_words") or 0),
            "family_equivalent_words": int(volume.get("total_family_equivalent_words") or 0),
            "weeks_accelerated": int(volume.get("total_weeks") or 0),
            "weeks_school_sync_default": 522,
            "weeks_self_study_default": 466,
        },
        "counting_note": "四层口径同时披露：核心内容词目、词族、内容词目等效、词族等效；不得用单一口径宣称超纲或达标，也不得与官方词表逐词等同。",
        "wording_rules": [
            "对外先说学段目标与累计词量，再说明四层口径。",
            "不写“同步教材”“官方词表”“覆盖课标词汇”。",
            "不写“提分”“保过”“绝对零侵权风险”。",
            "5,600 为核心内容词目，不等于 5,600 个全部能拼写或产出的词。",
        ],
        "synthetic": True, "human_review": False,
    }


def extension_display_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """CET-4/CET-6 核心 + 拓展候选的对外展示结构；明确拓展尚未产品化。"""
    ex = volume.get("exam_extension_v230") or volume.get("exam_extension_v220") or {}
    stages = {s["stage"]: s for s in volume.get("stages") or []}
    cet4_core = int((stages.get("cet4") or {}).get("cumulative_words") or 0)
    cet6_core = int((stages.get("cet6") or {}).get("cumulative_words") or 0)
    c4 = int(((ex.get("cet4_extension") or {}).get("candidate_count")) or 0)
    c6 = int(((ex.get("cet6_extension") or {}).get("candidate_count")) or 0)
    rows = {
        "cet4": {"core_cumulative_words": cet4_core, "extension_candidates": c4, "combined_display_words": cet4_core + c4,
                 "extension_authored_words": 0, "extension_status": "candidate_pool_not_authored"},
        "cet6": {"core_cumulative_words": cet6_core, "extension_candidates": c6, "combined_display_words": cet6_core + c6,
                 "extension_authored_words": 0, "extension_status": "candidate_pool_not_authored"},
    }
    return {
        "schema": "cijie-extension-display-v230-1.0",
        "rows": rows,
        "rule": "学习端只把核心 5,600 计入必学进度；CET-4 400 / CET-6 700 仅作“拓展候选”展示，不计入核心、不作为官方四六级词表，需先完成逐词原创释义/短语/用法与人工复核后才能变为可用拓展包。",
        "candidate_cleaning": dict(ex.get("cleaning_summary_v230") or ex.get("cleaning_summary_v220") or {}),
        "synthetic": True, "human_review": False,
    }


def build_v230_governance(volume: Mapping[str, Any], core: Mapping[str, Mapping[str, Any]],
                          adv: Mapping[str, Mapping[str, Any]],
                          lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """汇总 v2.3 治理：继承 v2.0 六项，并新增能力分层、考试拓展、证据看板、审查清单、对外口径。"""
    out = _rename_v200_to_v230(build_v200_governance(volume, core, adv, lex))
    out["ability_tiers_v230"] = ability_tiers_v230(volume)
    out["exam_extension_v230"] = exam_extension_v230(core, adv, lex, volume)
    out["evidence_status_v230"] = evidence_status_v230()
    merged = dict(volume)
    merged.update(out)
    out["review_checklists_v230"] = review_checklists_v230(merged, core, adv, lex)
    out["volume_communication_v230"] = volume_communication_v230(volume)
    out["stage_increment_accounting_v230"] = stage_increment_accounting_v230(merged)
    out["coverage_report_v230"] = coverage_report_v230(merged)
    out["pacing_guard_v230"] = pacing_guard_report_v230(merged)
    out["depth_phrase_report_v230"] = depth_phrase_report_v230(merged)
    out["bridge_pack_policy_v230"] = bridge_pack_policy_v230(merged)
    out["pilot_protocol_v230"] = pilot_protocol_v230()
    out["diagnostic_compact_policy_v230"] = diagnostic_compact_policy_v230(merged)
    out["volume_card_v230"] = volume_card_v230(merged)
    out["extension_display_v230"] = extension_display_v230(merged)
    return out
