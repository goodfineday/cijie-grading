# -*- coding: utf-8 -*-
"""构建 v2.3 学习应用 7.3：四层词量口径、动态参考线、双目标、螺旋/配额、负荷门控、主题矩阵与 AI 模拟教研面板。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import cijie  # noqa: E402
from build_learning_loop_v188 import make_icon, png_size  # noqa: E402
from cijie.learning_loop_v230 import (  # noqa: E402
    PWA_POLICY_v230,
    build_learning_pack_v230,
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def volume_panel_html(volume: dict) -> str:
    STAGE_KEYS = [x["stage"] for x in volume["stages"]]
    enc = lambda x: str(x if x is not None else "—")
    rows = []
    for s in volume["stages"]:
        rows.append(
            f"<tr><td>{s['name_zh']}</td><td>{s['total_words']}</td>"
            f"<td>{s.get('stage_new_word_families', '—')}</td>"
            f"<td>{s['cumulative_words']}</td><td>{s.get('word_families_cumulative', '—')}</td>"
            f"<td>{s['function_words_cumulative']}</td><td><b>{s['total_equivalent_words']}</b></td>"
            f"<td><b>{s.get('family_equivalent_total', '—')}</b></td>"
            f"<td>{s['mastery_adjusted_target']['stable_content_words_target']}</td>"
            f"<td>{s['week_words']}</td><td>{s['weeks']}</td><td>{s['school_weeks_reference']}</td>"
            f"<td>{s['daily_minutes']}</td>"
            f"<td>{s['school_grades_default'][0]}–{s['school_grades_default'][-1]}</td>"
            f"<td>{s['school_grades_third_grade_start'][0]}–{s['school_grades_third_grade_start'][-1]}</td>"
            f"<td>{s['position_label']}</td></tr>"
        )
    table = (
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>新内容词目</th><th>新词族</th><th>内容词目累计</th><th>词族累计</th>'
        '<th>功能词累计</th><th>内容词目等效</th><th>词族等效</th><th>稳定掌握目标</th>'
        '<th>每周</th><th>学习周</th><th>学校同步周</th><th>每天分钟</th>'
        '<th>默认年级</th><th>三年级起点</th><th align="left">定位</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></div>"
    )
    counting = "".join(f"<li>{x}</li>" for x in volume.get("counting_layers") or [])
    wfa = volume.get("word_family_accounting") or {}
    wf_pol = wfa.get("policy") or {}
    cum_wf = wfa.get("cumulative_word_families") or {}
    cum_fe = wfa.get("cumulative_family_equivalent") or {}
    wf_block = (
        f"<p class=\"muted\">{wf_pol.get('method', '')} {wf_pol.get('why', '')} {wf_pol.get('boundary', '')}</p>"
        f"<p class=\"muted\">5,600 内容词目 = <b>{wfa.get('total_word_families', '—')}</b> 个词族"
        f"（基础词目 {wfa.get('total_base_headwords', '—')}、派生词目 {wfa.get('total_derivation_headwords', '—')}，"
        f"归并减少 {wfa.get('derivation_reduction_vs_headwords', '—')} 个重复计数）；词族累计 "
        + " → ".join(str(cum_wf.get(k, "—")) for k in STAGE_KEYS)
        + "；词族等效累计 " + " → ".join(str(cum_fe.get(k, "—")) for k in STAGE_KEYS)
        + f"；词族等效总词目 <b>{wfa.get('total_family_equivalent_words', '—')}</b> vs 内容词目等效 {wfa.get('total_headword_equivalent_words', '—')}。</p>"
    )
    role_rows = []
    for s in volume["stages"]:
        rc = s.get("learning_role_counts_v230") or {}
        rp = s.get("learning_role_pct_v230") or {}
        role_rows.append(
            f"<tr><td>{s['name_zh']}</td><td>{s['total_words']}</td>"
            f"<td>{rc.get('first_time', 0)}（{rp.get('first_time', 0)}%）</td>"
            f"<td>{rc.get('enrichment', 0)}（{rp.get('enrichment', 0)}%）</td>"
            f"<td>{rc.get('gap_fill', 0)}（{rp.get('gap_fill', 0)}%）</td>"
            f"<td>{rc.get('review', 0)}（{rp.get('review', 0)}%）</td>"
            f"<td><b>{s.get('stage_band_purity_pct', '—')}%</b></td></tr>"
        )
    role_pol = (volume.get("learning_role_policy_v230") or {})
    low_purity = role_pol.get("low_purity_stages_below_50pct") or []
    role_block = (
        f"<p class=\"muted\">{(role_pol.get('policy') or {}).get('on_or_above_rule', '')} "
        f"带位纯度低于 50% 的学段：{'、'.join(low_purity) if low_purity else '无'}。"
        "这表示这些学段新增词中一半以上是前序常见词补漏/复习，需在学段定位中如实说明，不能按“全新难度带”宣传；词卡已带 learning_role_v230，应用层可按角色分层布置。</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>新增词</th><th>首次新学 first_time</th><th>高阶拓展 enrichment</th>'
        '<th>前序补漏 gap_fill</th><th>复现复习 review</th><th>带位纯度（本学段或更高带）</th></tr></thead><tbody>'
        + "".join(role_rows) + "</tbody></table></div>"
    )
    pacing = volume.get("pacing_modes_v230") or {}
    pmodes = pacing.get("modes") or {}
    pacing_rows = []
    for s in volume["stages"]:
        k = s["stage"]
        sy = (pmodes.get("school_sync", {}).get("by_stage") or {}).get(k, {})
        st = (pmodes.get("standard_sustainable", {}).get("by_stage") or {}).get(k, {})
        ac = (pmodes.get("accelerated_sprint", {}).get("by_stage") or {}).get(k, {})
        pacing_rows.append(
            f"<tr><td>{s['name_zh']}</td>"
            f"<td>{sy.get('weekly_new_words', '—')} 词/周 × {sy.get('weeks', '—')} 周</td>"
            f"<td><b>{st.get('weekly_new_words', '—')} 词/周 × {st.get('weeks', '—')} 周</b></td>"
            f"<td>{ac.get('weekly_new_words', '—')} 词/周 × {ac.get('weeks', '—')} 周</td>"
            f"<td>{'通过' if ac.get('fits_daily_cap_by_model') else '超出'}</td></tr>"
        )
    pacing_block = (
        f"<p class=\"muted\">{pacing.get('note', '')} 默认模式：{pacing.get('default_mode', '')}；自学默认：{pacing.get('self_study_default_mode', '')}；"
        f"加速模式默认开启：{'是' if pacing.get('accelerated_mode_default') else '否'}。三档总周数："
        f"学校同步 {pacing.get('total_weeks_by_mode', {}).get('school_sync', '—')} 周、"
        f"标准可持续 {pacing.get('total_weeks_by_mode', {}).get('standard_sustainable', '—')} 周、"
        f"加速冲刺 {pacing.get('total_weeks_by_mode', {}).get('accelerated_sprint', '—')} 周。</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>学校同步（默认）</th><th>标准可持续（自学默认）</th><th>加速冲刺（可选）</th><th>加速是否超每日封顶</th></tr></thead><tbody>'
        + "".join(pacing_rows) + "</tbody></table></div>"
    )
    ref = (volume.get("reference_attainment_v230") or {})
    ref_pol = ref.get("policy") or {}
    ref_rows = []
    for t in ref.get("targets") or []:
        rh = t.get("reached_headword_equivalent") or {}
        rf = t.get("reached_family_equivalent") or {}
        hs = f"{rh.get('stage_name_zh', rh.get('stage', '—'))} 第 {rh.get('stage_week', '—')} 周" if rh else "课程内未到达"
        fs = f"{rf.get('stage_name_zh', rf.get('stage', '—'))} 第 {rf.get('stage_week', '—')} 周" if rf else "课程内未到达"
        ref_rows.append(
            f"<tr><td>{t.get('label', '')}</td><td>{t.get('target', '')}</td>"
            f"<td>{t.get('target_stage_name_zh', t.get('stage', ''))}</td><td>{hs}</td><td>{fs}</td>"
            f"<td>{enc(t.get('headword_gap_at_target_stage_end'))}</td><td>{enc(t.get('family_gap_at_target_stage_end'))}</td>"
            f"<td>{enc(t.get('headword_gap_at_course_end'))} / {enc(t.get('family_gap_at_course_end'))}</td></tr>"
        )
    ref_block = (
        "<p class=\"muted\">" + " ".join(str(ref_pol.get(k, "")) for k in ("two_lines", "layer_warning", "default_report_basis", "dynamic_week_rule")) + "</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">参考线</th><th>目标词量</th><th>所属学段</th><th>内容词目等效首次到达</th><th>词族等效首次到达</th>'
        '<th>学段末缺口(内容词目)</th><th>学段末缺口(词族)</th><th>课程末缺口(内容/词族)</th></tr></thead><tbody>'
        + "".join(ref_rows) + "</tbody></table></div>"
    )
    dual = volume.get("dual_target_policy") or {}
    dual_rows = "".join(
        f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('recognition_cumulative', '—')}</td>"
        f"<td>{v.get('production_range', ['—', '—'])[0]}–{v.get('production_range', ['—', '—'])[1]}</td></tr>"
        for i, (k, v) in enumerate((dual.get("stage_targets") or {}).items())
    )
    dual_block = (
        f"<p class=\"muted\">{dual.get('definition_recognition', '')} {dual.get('definition_production', '')} {dual.get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>认读累计目标</th><th>产出目标区间（规划）</th></tr></thead><tbody>'
        + dual_rows + "</tbody></table>"
    )
    spiral = volume.get("function_word_spiral") or {}
    spr_pol = spiral.get("policy") or {}
    quota = spr_pol.get("introduce_quota_by_stage") or {}
    pquota = volume.get("phrase_quota_policy") or {}
    ph_by = pquota.get("by_stage") or {}
    spr_rows = []
    for s in volume["stages"]:
        k = s["stage"]
        pb = ph_by.get(k) or {}
        spr_rows.append(
            f"<tr><td>{s['name_zh']}</td><td>{quota.get(k, '—')}</td><td>{s['function_words_cumulative']}</td>"
            f"<td>{pb.get('required_target', '—')}</td><td>{pb.get('unique_phrases_in_cards', '—')}</td>"
            f"<td>{pb.get('supplement_phrases_added', 0)}</td><td><b>{pb.get('unique_phrases_total_available', '—')}</b></td>"
            f"<td>{pb.get('phrases_per_100_new_words', '—')}</td><td>{pb.get('weekly_required_avg', '—')}</td>"
            f"<td>{pb.get('weekly_required_minutes', '—')}</td></tr>"
        )
    align = spiral.get("grade_band_alignment") or {}
    supp = volume.get("phrase_supplement_v230") or {}
    supp_by = supp.get("by_stage") or {}
    supp_samples = "".join(
        f"<li><b>{volume['stages'][i]['name_zh']}</b>：补充 {v.get('supplement_added', 0)} 条；示例："
        + "、".join(f"{x.get('p', '')}（{x.get('zh', '')}）" for x in (v.get("items") or [])[:5]) + "</li>"
        for i, (k, v) in enumerate(supp_by.items())
    )
    spiral_block = (
        f"<p class=\"muted\">{spr_pol.get('review_rule', '')} {spr_pol.get('assignment_rule', '')} {spr_pol.get('note', '')}</p>"
        f"<p class=\"muted\"><b>功能词对齐核验：</b>超出 grade_band 窗口 {align.get('late_beyond_window_count', '—')} 个；"
        f"窗口映射 {align.get('expected_window_by_grade_band', {})}。小学低首选："
        + "、".join((spiral.get("by_stage", {}).get("primary_low", {}).get("word_list") or [])[:30]) + "。</p>"
        f"<p class=\"muted\">{(pquota.get('policy') or {}).get('note', '')} 短语必学配额合计 <b>{pquota.get('total_required_target', '—')}</b> 条，"
        f"既有短语条目 {pquota.get('total_actual_entries', '—')} 条，补充短语 {pquota.get('total_supplement_added', '—')} 条，"
        f"总可用去重短语 {pquota.get('total_unique_available', '—')} 条。</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>功能词首次引入配额</th><th>功能词累计</th>'
        '<th>短语必学配额</th><th>词卡去重短语</th><th>补充短语</th><th>总可用</th><th>每 100 新词短语</th><th>每周必学短语</th><th>每周短语分钟</th></tr></thead><tbody>'
        + "".join(spr_rows) + "</tbody></table></div>"
        + ("<ul>" + supp_samples + "</ul>" if supp_samples else "")
    )
    load = volume.get("learning_load_policy") or {}
    age = volume.get("age_gate_policy") or {}
    load_rows = []
    for s in volume["stages"]:
        k = s["stage"]
        load_rows.append(
            f"<tr><td>{s['name_zh']}</td><td>{s['daily_minutes']}</td>"
            f"<td>{(load.get('daily_minutes_cap_by_stage') or {}).get(k, '—')}</td>"
            f"<td>{(load.get('weekly_total_minutes_cap_by_stage') or {}).get(k, '—')}</td>"
            f"<td>{(load.get('accelerated_week_words_cap_by_stage') or {}).get(k, '—')}</td>"
            f"<td>{(age.get('recommended_min_age_by_stage') or {}).get(k, '—')}</td>"
            f"<td>{s['sync_week_words']}</td></tr>"
        )
    gate_block = (
        f"<p class=\"muted\">{load.get('note', '')} {age.get('gate_rule', '')} {age.get('abstract_warning_rule', '')} {age.get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>应用每日分钟</th><th>每日封顶分钟</th>'
        '<th>每周封顶分钟</th><th>加速周词量上限</th><th>建议最低年龄</th><th>学校同步每周词</th></tr></thead><tbody>'
        + "".join(load_rows) + "</tbody></table>"
    )
    lsim = volume.get("load_simulation_v230") or {}
    lsim_rows = "".join(
        f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('weekly_new_words', '—')}</td>"
        f"<td>{v.get('steady_avg_daily_minutes', '—')}</td><td><b>{v.get('steady_peak_daily_minutes', '—')}</b></td>"
        f"<td>{v.get('daily_minutes_cap', '—')}</td><td>{v.get('headroom_minutes', '—')}</td>"
        f"<td>{'通过' if v.get('fits_daily_cap') else '超出'}</td>"
        f"<td><b>{(v.get('full_learning') or {}).get('steady_peak_daily_minutes', '—')}</b></td>"
        f"<td>{(v.get('full_learning') or {}).get('headroom_minutes', '—')}</td>"
        f"<td>{'通过' if (v.get('full_learning') or {}).get('fits_daily_cap') else '超出'}</td>"
        f"<td>{(v.get('full_learning') or {}).get('recommended_weekly_new_words_for_full_cap', '—')}</td></tr>"
        for i, (k, v) in enumerate((lsim.get("by_stage") or {}).items())
    )
    lsim_block = (
        f"<p class=\"muted\">{lsim.get('note', '')} 假设：新词 {lsim.get('assumptions', {}).get('new_word_minutes', '—')} 分钟/词、"
        f"复习 {lsim.get('assumptions', {}).get('review_word_minutes', '—')} 分钟/次、间隔 {lsim.get('assumptions', {}).get('review_intervals_days', [])} 天；"
        f"简化场景全部学段日峰值是否通过：{'是' if lsim.get('all_fit_daily_cap') else '否'}；"
        f"完整学习日（含听说/拼写/错词/测评）是否通过：{'是' if lsim.get('all_fit_full_daily_cap') else '否'}。"
        "完整学习日超出封顶的学段，表中给出“按完整场景反推的建议每周新词”，用于调整节奏而不是隐藏负荷。</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>每周新词</th><th>简化日均</th><th>简化峰值</th>'
        '<th>每日封顶</th><th>简化余量</th><th>简化是否通过</th><th>完整峰值</th><th>完整余量</th><th>完整是否通过</th><th>建议每周新词</th></tr></thead><tbody>'
        + lsim_rows + "</tbody></table></div>"
    )
    tm = volume.get("theme_matrix_v230") or {}
    tm_pol = tm.get("policy") or {}
    tm_rows = "".join(
        f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('lexicon_general_share_pct', '—')}% → <b>{v.get('general_share_pct', '—')}%</b></td>"
        f"<td>{v.get('avg_syllables', '—')}</td><td>{v.get('avg_concreteness', '—')}</td>"
        f"<td>{v.get('academic_or_formal_pct', v.get('academic_or_formal_share_pct', '—'))}%</td>"
        f"<td>{v.get('child_eligible_pct', '—')}%</td>"
        f"<td>{'、'.join(str(x.get('theme', '')) for x in (v.get('top_themes_excluding_general') or [])[:5])}</td></tr>"
        for i, (k, v) in enumerate((tm.get("by_stage") or {}).items())
    )
    tm_block = (
        f"<p class=\"muted\">{tm_pol.get('matrix_fields', '')} {tm_pol.get('cultural_bridge', '')} <b>待办：</b>{tm_pol.get('backlog', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>general/未标注占比（词库原值 → 规则初筛后）</th><th>平均音节</th>'
        '<th>平均具体度</th><th>学术/正式语域占比</th><th>儿童适龄占比</th><th>Top 主题（不含 general）</th></tr></thead><tbody>'
        + tm_rows + "</tbody></table>"
    )
    # v2.3 新增：拼写变体归并、词族先后、可选出入口
    spell = volume.get("spelling_variant_accounting_v230") or {}
    famord = volume.get("family_ordering_v230") or {}
    spell_block = (
        f"<p class=\"muted\">{spell.get('note', '')} 已从课程选词池移除 <b>{spell.get('variants_removed_from_course_pools', '—')}</b> 个拼写变体，"
        f"涉及 {spell.get('groups_total', '—')} 组；移除清单：{'、'.join(spell.get('removed_words') or [])}。</p>"
        f"<p class=\"muted\">{famord.get('policy', '')} 已重排词族 <b>{famord.get('families_reordered', '—')}</b> 个，"
        f"剩余违规 <b>{famord.get('remaining_violations', '—')}</b> 个，段内校正 {famord.get('within_stage_position_fixes', '—')} 次；"
        f"仅含派生词、无课程内基础词的整词先学词族 <b>{famord.get('whole_word_first_only_family_count', '—')}</b> 个。</p>"
    )
    jdet = volume.get("junior_exit_dual_track_v230") or {}
    brpack = volume.get("primary_start_bridge_pack_v230") or {}
    exit_block = (
        f"<p class=\"muted\">{jdet.get('policy', {}).get('standard_exit', '')} {jdet.get('policy', {}).get('enriched_exit', '')}</p>"
        f"<p class=\"muted\">初中标准出口（默认）：内容词 {jdet.get('standard_exit', {}).get('content_words', '—')} / "
        f"词族 {jdet.get('standard_exit', {}).get('word_families', '—')} / "
        f"内容词目等效 {jdet.get('standard_exit', {}).get('headword_equivalent', '—')} / "
        f"词族等效 {jdet.get('standard_exit', {}).get('family_equivalent', '—')}；"
        f"{jdet.get('standard_exit', {}).get('note', '')}</p>"
        f"<p class=\"muted\">初中拔高出口（可选）：内容词目等效 {jdet.get('enriched_exit', {}).get('headword_equivalent', '—')} / "
        f"词族等效 {jdet.get('enriched_exit', {}).get('family_equivalent', '—')}；距高中必修 2,100 参考线："
        f"{jdet.get('junior_exit_vs_senior_compulsory_2100', {}).get('gap_headword_equivalent', '—')}（内容词目等效）/ "
        f"{jdet.get('junior_exit_vs_senior_compulsory_2100', {}).get('gap_family_equivalent', '—')}（词族等效）。</p>"
        f"<p class=\"muted\">{brpack.get('name_zh', '')}：{brpack.get('word_count', '—')} 词（{brpack.get('source', '')}）；"
        f"使用前小学出口 {brpack.get('before_bridge', {}).get('headword_equivalent', '—')} / {brpack.get('before_bridge', {}).get('family_equivalent', '—')}，"
        f"使用后 {brpack.get('after_bridge', {}).get('headword_equivalent', '—')} / {brpack.get('after_bridge', {}).get('family_equivalent', '—')}（内容词目等效 / 词族等效）。"
        f" {brpack.get('note', '')}</p>"
    )
    cetbp = volume.get("cet_bridge_packs_v230") or []
    cet_bridge_block = "".join(
        f"<div class=\"write-item\"><b>{b.get('name_zh', '')}</b>：官方参考 {b.get('official_reference', '—')}，当前严格词族等效 "
        f"{b.get('current_family_equivalent', '—')}（缺口 {b.get('strict_family_gap', '—')}）；"
        f"选词标准：{b.get('selection_criteria', '—')}；已剔除边角词 {b.get('edge_words_excluded_count', 0)} 个"
        f"（{'、'.join(b.get('edge_words_excluded') or [])}）；"
        f"新增可入课词 {b.get('new_word_count', 0)} 个，词族重点复习 {b.get('family_review_count', 0)} 个；"
        f"补强后严格词族等效 {b.get('after_bridge', {}).get('family_equivalent', '—')}，"
        f"剩余缺口 {b.get('after_bridge', {}).get('residual_family_gap', '—')}。{b.get('note', '')}</div>"
        for b in cetbp
    )
    pp = volume.get("pathway_planner") or {}
    plan_items = []
    for key, plan in (pp.get("sample_plans") or {}).items():
        plan_items.append(
            f"<li><b>{key}</b>：{plan.get('start_stage', '')} → {plan.get('target_stage', '')}，模式 {plan.get('mode', '')}，"
            f"已掌握抵扣 {plan.get('known_content_words_credit', 0)} 词，总周数 <b>{plan.get('total_weeks', '—')}</b>，"
            f"周新词约 {plan.get('weekly_new_words_avg', plan.get('avg_weekly_new_words', '—'))}；"
            f"年龄门控提醒 {len(plan.get('age_gate_warnings') or [])} 条。</li>"
        )
    pp_block = f"<p class=\"muted\">{pp.get('policy', '')}</p><ul>" + "".join(plan_items) + "</ul>"
    panel = volume.get("synthetic_teacher_panel") or {}
    panel_items = "".join(
        f"<div class=\"write-item\"><b>{r.get('role', '')}</b>（焦点：{r.get('focus', '')}）<p>{r.get('verdict', '')}</p>"
        f"<ul>" + "".join(f"<li>{x}</li>" for x in (r.get("recommendations") or [])) + "</ul></div>"
        for r in panel.get("reviewers") or []
    )
    panel_block = (
        f"<p class=\"muted\">AI 模拟教研面板：{panel.get('reviewer_count', 0)} 个角色，全部为 AI 模拟，synthetic=true / human_review=false，"
        "不代表真人教师意见；需真人复核的事项见下。</p>"
        + panel_items
        + ("<p class=\"muted\"><b>需真人复核：</b>" + "；".join(panel.get("open_items_requiring_human_review") or []) + "</p>" if panel.get("open_items_requiring_human_review") else "")
    )
    names = {x["stage"]: x["name_zh"] for x in volume["stages"]}
    school = "".join(
        f"<li><b>{v['name_zh']}</b>：{v['note']}（同步周参考："
        + "、".join(f"{names.get(k, k)} {n} 周" for k, n in v["school_weeks"].items())
        + "）</li>"
        for k, v in (volume.get("school_systems") or {}).items()
    )
    paths = "".join(
        f"<li><b>{p['name_zh']}</b>（{p['system']} / {p['start_stage']}）："
        f"小学出口内容词 {p.get('primary_exit_content_words', '—')} / 词族 {p.get('primary_exit_word_families', '—')} / "
        f"内容词目等效 {p.get('primary_exit_total_equivalent_words', '—')} / 词族等效 {p.get('primary_exit_family_equivalent_words', '—')}；"
        f"后续完整路径按初中→高中→大学四级→大学六级推进。{p.get('note', '')}</li>"
        for p in volume.get("grade_pathways") or []
    )
    positions = "".join(
        f"<li><b>{v.get('label', '')}</b>（{v.get('standard_reference', '')}）：项目 {v.get('project_content_words', '—')} 内容词目 / "
        f"{v.get('project_word_families', '—')} 词族 ≈ {v.get('project_total_equivalent_words', '—')} 内容词目等效 / "
        f"{v.get('project_family_equivalent_words', '—')} 词族等效，{v.get('position', '')}。</li>"
        for k, v in (volume.get("attainment_positions") or {}).items()
    )
    mastery = volume.get("mastery_policy") or {}
    pos_pol_raw = volume.get("pos_balance_policy") or {}
    pos_pol = {"note": pos_pol_raw.get("actual_note", "") + " " + (pos_pol_raw.get("primary_low") or {}).get("note", "")}
    order_pol = volume.get("ordering_policy") or {}
    wl = (volume.get("pace_policy") or {}).get("weekly_load_policy") or {}
    fn = volume.get("function_word_inventory") or {}
    ph = volume.get("phrase_inventory") or {}
    pos_rows = "".join(
        f"<tr><td>{s['name_zh']}</td><td>{s['total_words']}</td>"
        f"<td>{s.get('pos_pct', {}).get('noun', 0)}%</td><td>{s.get('pos_pct', {}).get('verb', 0)}%</td>"
        f"<td>{s.get('pos_pct', {}).get('adj', 0)}%</td><td>{s.get('pos_pct', {}).get('adv', 0)}%</td>"
        f"<td>{s.get('first_week_pos_count', 0)}（{', '.join(s.get('first_week_pos', []))}）</td>"
        f"<td>{s.get('phrases_in_stage', 0)}</td><td>{s.get('unique_phrases_in_stage', 0)}</td></tr>"
        for s in volume["stages"]
    )
    pos_table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>内容词</th><th>名词</th><th>动词</th><th>形容词</th><th>副词</th>'
        '<th>首周词性（种数）</th><th>本学段短语卡</th><th>去重短语</th></tr></thead><tbody>'
        + pos_rows + "</tbody></table>"
    )
    labels = "；".join(f"{k} → {v['name_zh']}（{v['role']}）" for k, v in volume["track_labels"].items())
    milestones = []
    for s in volume["stages"]:
        ms = "；".join(
            f"{m['label']}（第 {m['stage_week']} 周，累计 {m.get('cumulative_words', '')} 内容词 / {m.get('cumulative_word_families', '')} 词族 / ≈{m.get('cumulative_total_equivalent_words', '')} 内容词目等效 / ≈{m.get('cumulative_family_equivalent_words', '')} 词族等效）"
            for m in s.get("milestones") or []
        )
        milestones.append(f"<li><b>{s['name_zh']}</b>：{ms}</li>")
    opt = "".join(
        f"<li><b>{b['name_zh']}</b>：{b['note']}</li>" for b in volume.get("optional_branches") or []
    )
    presets = "".join(
        f"<tr><td>{p['preset']}</td><td>{p['preset_total_words']}</td>"
        f"<td>{p['eligible_content_words']}</td><td>{p.get('function_and_closed_words', 0)}</td>"
        f"<td>{p.get('other_filtered_words', 0)}</td><td><b>{p.get('total_equivalent_words', 0)}</b></td></tr>"
        for p in volume.get("preset_accounting") or []
    )
    preset_table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">累计预设</th><th>预设总词目</th><th>可入课内容词</th>'
        '<th>功能词/封闭类</th><th>其他被过滤词</th><th>等效总词目</th></tr></thead><tbody>'
        + presets + "</tbody></table>"
    )
    bench_items = []
    for b in volume["benchmarks"]:
        bench_items.append(
            f"<li><b>{b['label']}</b>：{b['range'][0]:,}–{b['range'][1]:,} 词量级。"
            f"{b.get('note', '')} {b.get('position', '')}</li>"
        )
    align = volume["preset_alignment"]
    c4 = align['cet4_vs_cet4_core']; c6 = align['cet6_vs_cet6_core']; c6c4 = align['cet6_vs_cet4_core']
    pa = (
        f"小学高阶段累计 {align['primary_high_vs_primary_core']['prefix_words']} 内容词中，"
        f"{align['primary_high_vs_primary_core']['overlap_all']} 词落在 primary_core 预设（{align['primary_high_vs_primary_core']['overlap_all_pct']}%）；"
        f"初中累计与 junior_core 直接重合 {align['junior_vs_junior_core']['overlap_all']}/{align['junior_vs_junior_core']['prefix_words']} 词"
        f"（该预设过滤后内容词被课程 100% 覆盖）；"
        f"高中累计与 senior_core 直接重合 {align['senior_vs_senior_core']['overlap_all']}/{align['senior_vs_senior_core']['prefix_words']} 词，"
        f"并且 100% 落在 senior_elective 预设内；"
        f"大学四级累计 {c4['prefix_words']} 内容词落在 cet4_core 预设（{c4['overlap_all_pct']}%），覆盖其过滤后可入课池 {c4['eligible_coverage_pct']}%；"
        f"大学六级累计 {c6['prefix_words']} 内容词落在 cet6_core 预设（{c6['overlap_all_pct']}%），覆盖其过滤后可入课池 {c6['eligible_coverage_pct']}%；"
        f"六级累计对 cet4_core 可入课池覆盖 {c6c4['eligible_coverage_pct']}%。"
    )
    filt = volume["filter_policy"]
    pace = volume["pace_policy"]
    ss = volume.get("stage_structure_report_v230") or {}
    ss_rows = []
    for st in volume["stages"]:
        r = st.get("stage_structure_v230") or {}
        ss_rows.append(
            f"<tr><td>{st['name_zh']}</td><td>{r.get('course_covered_words', '—')}</td>"
            f"<td><b>{r.get('band_new_words', '—')}</b></td><td>{r.get('band_new_pct', '—')}%</td>"
            f"<td>{r.get('counts', {}).get('gap_fill', '—')}</td><td>{r.get('counts', {}).get('review', '—')}</td>"
            f"<td>{r.get('kpi_target_band_purity_pct', '—')}%</td><td>{r.get('kpi_status', '—')}</td>"
            f"<td>{r.get('action', '')}</td></tr>"
        )
    ss_tot = ss.get("totals") or {}
    stage_structure_block = (
        f"<p class=\"muted\">{(ss.get('policy') or {}).get('note', '')} 全库合计：课程覆盖 {ss_tot.get('course_covered_words', '—')} 词，"
        f"带位新增 {ss_tot.get('band_new_words', '—')} 词（{ss_tot.get('band_new_pct', '—')}%），"
        f"前置补漏 {ss_tot.get('gap_fill_words', '—')} 词，循环复习 {ss_tot.get('review_words', '—')} 词；"
        f"低于 KPI 的学段：{'、'.join(ss_tot.get('stages_below_kpi') or []) or '无'}。</p>"
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>课程覆盖</th><th>带位新增</th><th>带位纯度</th><th>前置补漏</th><th>循环复习</th>'
        '<th>KPI 目标</th><th>状态</th><th>动作</th></tr></thead><tbody>'
        + "".join(ss_rows) + "</tbody></table></div>"
    )
    cal = volume.get("calendar_normalization_v230") or {}
    cal_rows = "".join(
        f"<tr><td>{k}</td><td>{v.get('total_weeks', '—')}</td><td>{v.get('years_by_base', {}).get('school_calendar_36', '—')}</td>"
        f"<td>{v.get('years_by_base', {}).get('self_study_48', '—')}</td><td>{v.get('years_by_base', {}).get('all_year_52', '—')}</td></tr>"
        for k, v in (cal.get("modes") or {}).items()
    )
    ca = cal.get("school_sync_calendar_audit") or {}
    calendar_block = (
        f"<p class=\"muted\">{ca.get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">节奏</th><th>总周数</th>'
        '<th>按 36 周学年</th><th>按 48 周自学</th><th>按 52 周全年</th></tr></thead><tbody>' + cal_rows + "</tbody></table>"
        f"<p class=\"muted\">现实学校+大学四六级参考 {ca.get('real_school_college_weeks_reference', '—')} 周；"
        f"v2.3 学校同步 {ca.get('school_sync_weeks', '—')} 周，超出参考 {ca.get('excess_weeks_vs_reference', '—')} 周；衔接段 {ca.get('bridge_optional_weeks', '—')} 周不占正式校历（嵌入初中前 18 周），大学段 {ca.get('college_weeks', '—')} 周（CET-4 36 + CET-6 54）。</p>"
    )
    tm7 = volume.get("topic_multilabel_v230") or {}
    tm7_rows = "".join(
        f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('multi_label_word_count', '—')}（{v.get('multi_label_share_pct', '—')}%）</td>"
        f"<td>{v.get('general_primary_share_pct', '—')}%</td><td>{v.get('general_target_status', '—')}</td></tr>"
        for i, (k, v) in enumerate((tm7.get("by_stage") or {}).items())
    )
    topic_multi_block = (
        f"<p class=\"muted\">{(tm7.get('policy') or {}).get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>多标签词数</th>'
        '<th>general 主标签占比</th><th>目标状态</th></tr></thead><tbody>' + tm7_rows + "</tbody></table>"
    )
    phc = volume.get("primary_high_cleanup_v230") or {}
    cleanup_words = "、".join(phc.get("words_for_review") or [])
    cleanup_block = (
        f"<p class=\"muted\">小学高 child-eligible {phc.get('child_eligible_pct', '—')}%（目标 {phc.get('child_eligible_target_pct', '—')}%），"
        f"至少需替换/后移 {phc.get('minimum_replacements_for_95pct', '—')} 词；学术/正式语体 {phc.get('academic_or_formal_pct', '—')}%（目标 ≤2%）。"
        f"{phc.get('action', '')}</p><p class=\"muted\"><b>待复核词（{len(phc.get('words_for_review') or [])}）：</b>{cleanup_words}</p>"
    )
    diag = volume.get("diagnostic_entry_plans_v230") or {}
    diag_rows = ""
    for i, (k, v) in enumerate((diag.get("by_stage") or {}).items()):
        b = (v.get("profiles") or {}).get("school_baseline") or {}
        z = (v.get("profiles") or {}).get("zero_prior") or {}
        diag_rows += (f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('words_total', '—')}</td>"
                      f"<td>{v.get('band_new_words', '—')}</td><td>{v.get('below_band_1_words', '—')}</td>"
                      f"<td>{v.get('below_band_2plus_words', '—')}</td><td>{b.get('effective_new_words', '—')}</td>"
                      f"<td>{b.get('known_skip_words', '—')}</td><td>{b.get('weekly_effective_new_words', '—')}</td></tr>")
    diag_block = (
        f"<p class=\"muted\">{diag.get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>课程覆盖</th>'
        '<th>带位新增</th><th>低1带</th><th>低2带+</th><th>基准诊断后新学</th><th>可跳过已会</th><th>周新学</th></tr></thead><tbody>'
        + diag_rows + "</tbody></table>"
    )
    bf = volume.get("band_purity_feasibility_v230") or {}
    bf_rows = ""
    for i, (k, v) in enumerate((bf.get("by_stage") or {}).items()):
        bf_rows += (f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('current_band_purity_pct', '—')}%</td>"
                    f"<td>{v.get('ceiling_band_purity_pct', '—')}%</td><td>{v.get('legacy_kpi_target_pct', '—')}%</td>"
                    f"<td>{'可达' if v.get('legacy_kpi_feasible_under_ceiling') else '不可达'}</td></tr>")
    bf_block = (
        f"<p class=\"muted\">{bf.get('conclusion', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>当前带位纯度</th>'
        '<th>数学上界</th><th>旧 KPI</th><th>可行性</th></tr></thead><tbody>' + bf_rows + "</tbody></table>"
    )
    tc = volume.get("text_coverage_v230") or {}
    tc_rows = ""
    for i, (k, v) in enumerate((tc.get("by_stage") or {}).items()):
        tc_rows += (f"<tr><td>{volume['stages'][i]['name_zh']}</td><td>{v.get('coverage_pct', '—')}%</td>"
                    f"<td>{v.get('target_pct', '—')}%</td><td>{'达标' if v.get('meets_target') else '低于裸目标'}</td>"
                    f"<td>{v.get('instructional_coverage_pct', '—')}%</td><td>{v.get('instructional_target_pct', '—')}%</td>"
                    f"<td>{'达标' if v.get('meets_instructional_target') else '待优化'}</td>"
                    f"<td>{v.get('avg_support_words_per_week', '—')}</td></tr>")
    tc_block = (
        f"<p class=\"muted\">{tc.get('note', '')}</p>"
        '<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">学段</th><th>裸覆盖率</th>'
        '<th>裸目标</th><th>裸覆盖判定</th><th>教学后覆盖</th><th>教学后目标</th><th>教学后判定</th><th>平均每周支撑词</th></tr></thead><tbody>' + tc_rows + "</tbody></table>"
    )
    pht = volume.get("primary_high_tier_v230") or {}
    tier_block = (
        f"<p class=\"muted\">v2.3 小学高 250 词三层处理：产出核心 {pht.get('productive_core_count', '—')} 词、"
        f"认读扩展 {pht.get('receptive_only_count', '—')} 词、后移衔接 {pht.get('defer_to_bridge_count', '—')} 词；"
        f"认读适龄率 {pht.get('recognition_age_appropriate_pct', '—')}%，产出适龄率 {pht.get('productive_age_eligible_pct', '—')}%，"
        f"register 误标覆写 {pht.get('register_override_count', '—')} 词后学术/正式语体 {pht.get('academic_or_formal_effective_pct', '—')}%。"
        f"{pht.get('action', '')}</p>"
    )
    return (
        "<h3>v2.3 诊断入口 / 校历校准 / 带位纯度天花板 / 文本覆盖率</h3>"
        + diag_block + bf_block + tc_block + tier_block
        + "<h3>四层词量口径</h3><ul>" + counting + "</ul>"
        "<p class=\"muted\"><b>计数说明：</b>" + volume.get("counting_note", "") + "</p>"
        + table
        + "<h3>学段新增词学习角色与带位纯度（v2.3 新增）</h3>" + role_block
        + "<h3>三档学习节奏：学校同步 / 标准可持续 / 加速冲刺（v2.3 新增）</h3>" + pacing_block
        + "<h3>词族归一（why 与边界）</h3>" + wf_block
        + "<h3>动态参考达标线（课程走完 ≠ 学段达标）</h3>" + ref_block
        + "<h3>认读 / 产出双目标（规划假设）</h3>" + dual_block
        + "<h3>功能词八学段螺旋与短语必学配额</h3>" + spiral_block
        + "<h3>每日总负荷封顶与年龄门控</h3>" + gate_block
        + "<h3>间隔重复负荷模拟（确定性规划模型，非真实测量）</h3>" + lsim_block
        + "<h3>学段结构四本账：覆盖 / 带位新增 / 前置补漏 / 循环复习（v2.3 新增）</h3>" + stage_structure_block
        + "<h3>学年口径折算与学校同步审计（v2.3 新增）</h3>" + calendar_block
        + "<h3>小学高适龄性清理清单（v2.3 新增）</h3>" + cleanup_block
        + "<h3>主题多标签初筛与 general 目标（v2.3 新增）</h3>" + topic_multi_block
        + "<h3>学段主题适龄矩阵（v2.3 审计）</h3>" + tm_block
        + "<h3>拼写变体归并与词族先后治理（v2.3 新增）</h3>" + spell_block
        + "<h3>初中双轨出口与三年级起点衔接补强包（v2.3 新增）</h3>" + exit_block
        + "<h3>CET-4 / CET-6 可选达标补强包（v2.3 新增）</h3>" + cet_bridge_block
        + "<h3>路径化动态里程碑估算器</h3>" + pp_block
        + "<h3>AI 模拟教研面板（6 角色，非真人）</h3>" + panel_block
        + "<h3>学段定位</h3><ul>" + positions + "</ul>"
        + "<h3>学制与起点路径（六三制 / 五四制 × 一年级 / 三年级起点）</h3><ul>" + paths + "</ul>"
        + "<h3>基础段 / 提升段口径</h3><p class=\"muted\">"
        + labels + "。" + volume["completion_note"] + " 完整累计是“基础段+提升段”都完成后的路径累计；课程走完不等于参考达标线达标。</p>"
        + "<h3>八学段词量、等效总词目与词性/短语结构</h3>" + pos_table
        + "<p class=\"muted\"><b>词性治理：</b>" + pos_pol.get("note", "") + " <b>排序治理：</b>" + order_pol.get("note", "") + "</p>"
        + "<h3>稳定掌握目标</h3><p class=\"muted\">" + mastery.get("note", "") + "</p>"
        + "<h3>学段里程碑</h3><ul>" + "".join(milestones) + "</ul>"
        + ('<h3>可选分支</h3><ul>' + opt + "</ul>" if opt else "")
        + "<h3>学校同步节奏与每周负荷</h3><p class=\"muted\">" + pace["note"] + " " + wl.get("note", "") + "</p><ul>" + school + "</ul>"
        + "<h3>11 档自有累计预设口径换算</h3>" + preset_table
        + '<p class="muted">预设总词目含功能词、数词、专名、屈折形式与高敏感词；可入课内容词才是课程选词池。等效总词目 = 可入课内容词目 + 功能词/封闭类基础词，用于与课标/四六级总词目量级对照，不等同官方词表。</p>'
        + "<h3>课标量级对照（仅作对照，不是官方词表覆盖声明）</h3><ul>" + "".join(bench_items) + "</ul>"
        + "<h3>课程包与累计预设对齐</h3><p class=\"muted\">" + pa + "</p>"
        + "<h3>功能词与短语清单</h3><p class=\"muted\">累计功能词/封闭类基础词 "
        + str(fn.get("total_unique_words", 0)) + " 个（含 a/I 等单字母；按学段螺旋首次引入并复习，不计入 5,600 内容词，但计入等效总词目）；累计短语卡 "
        + str(ph.get("total_phrase_entries", 0)) + " 条、去重短语 " + str(ph.get("unique_phrases", 0)) + " 条，单独计数。</p>"
        + "<p class=\"muted\">功能词示例（前 60 个）：" + "、".join(fn.get("sample_words", [])[:60]) + "。</p>"
        + '<h3>起点诊断边界</h3><p class="muted">' + volume["placement_policy"]["purpose"] + " " + volume["placement_policy"]["prerequisite_note"] + "</p>"
        + '<h3>四六级官方词表口径</h3><p class="muted">' + volume["official_cet_note"] + "</p>"
        + "<h3>新词配额过滤口径</h3><p class=\"muted\">"
        + f"不计入新词配额：功能词/数词/代词/限定词/介词/连词/助动词/缩写（{len(filt['excluded_pos'])} 类）、"
        + f"封闭类副词与应答词（{len(filt['excluded_closed_class_words'])} 个）、"
        + f"专名/缩写/屈折词条（{', '.join(filt['excluded_entry_types'])}）、"
        + f"不规则屈折形式（{filt['irregular_forms_blocked']} 个）与高/中敏感内容词。"
        + "功能词由每周句型、词境读本、功能词螺旋模块（function_words）与短语共同承担，不占新词配额；功能词清单已单列，计入等效总词目。v2.3 起补充短语也按周挂到 phrase_supplement 学习入口。</p>"
        + v230_governance_panel_html(volume)
        + "<p class=\"muted\">边界：词表来自项目自有词库与原创累计预设；全部为 synthetic=true / human_review=false，"
          "AI 模拟教研意见不代表真人教师；仍待真人教师复核与真实学生试点；不宣称提分或绝对零法律风险。</p>"
    )


def v230_governance_panel_html(volume: dict) -> str:
    """v2.3 学习效果与负荷治理面板。"""
    parts = ["<h3>条件化排课：名义校历 vs 诊断后实际负荷（v2.1 引入）</h3>"]
    cs = volume.get("conditional_schedule_v230") or {}
    rows = []
    for prof, v in (cs.get("by_profile") or {}).items():
        rows.append(f"<tr><td>{prof}</td><td>{v.get('week_schedule')}</td><td>{v.get('delta_vs_522_nominal'):+d}</td><td>{v.get('calendar_status')}</td><td>{'、'.join(v.get('stages_requiring_extension') or []) or '—'}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>诊断画像</th><th>所需周数</th><th>相对522周</th><th>状态</th><th>需延长学段</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    parts.append('<p class="muted">' + str(cs.get("note", "")) + "（synthetic=true / human_review=false）</p>")

    parts.append("<h3>高中 108 周 = 90 周新学 + 18 周高三复习（v2.1 引入）</h3>")
    sem = volume.get("senior_exam_mode_v230") or {}
    rows = []
    for prof, v in (sem.get("by_profile") or {}).items():
        rows.append(f"<tr><td>{prof}</td><td>{v.get('weekly_new_in_new_window')}</td><td>{v.get('weekly_engaged_in_new_window')}</td><td>{v.get('recommended_weekly_full_cap')}</td><td>{'达成' if v.get('fits_exam_mode') else '超限'}</td><td>{v.get('required_new_learning_weeks')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>画像</th><th>前90周新学/周</th><th>前90周总投入/周</th><th>满负荷上限</th><th>是否适配</th><th>建议新学周数</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    parts.append('<p class="muted">' + str(sem.get("note", "")) + "</p>")

    parts.append("<h3>小初衔接 4 种实施方式（v2.1 引入）</h3>")
    bd = volume.get("bridge_delivery_modes_v230") or {}
    rows = []
    for m in bd.get("modes") or []:
        weekly = m.get("weekly_engaged_words", m.get("combined_junior_weekly_engaged_words", "—"))
        extra = f"（并入初中后合计 {m.get('combined_junior_weekly_engaged_words')}）" if m.get("mode") == "embedded_spread_junior" else ""
        rows.append(f"<tr><td>{m.get('mode')}</td><td>{m.get('weeks')}</td><td>{weekly}{extra}</td><td>{m.get('ratio_vs_primary_high_school_weekly_new', '—')}</td><td>{m.get('status')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>方式</th><th>周数</th><th>周投入词</th><th>相对小学高倍率</th><th>状态</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    parts.append(f'<p class="muted">默认：独立自学 {bd.get("default_standalone_mode")}；学校统一安排 {bd.get("default_school_mode")}。</p>')

    parts.append("<h3>低龄读本支撑词分层：读前必看 vs 随文提示（v2.1 引入）</h3>")
    ep = volume.get("early_reader_pre_teach_v230") or {}
    rows = []
    for st, v in (ep.get("by_stage") or {}).items():
        rows.append(f"<tr><td>{st}</td><td>{v.get('pre_teach_cap')}</td><td>{v.get('avg_pre_teach_per_week')}</td><td>{v.get('avg_hover_gloss_per_week')}</td><td>{v.get('pre_teach_ratio_vs_course_weekly_new')}</td><td>{v.get('bare_coverage_pct')}%</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>读前必看上限</th><th>周均读前必看</th><th>周均随文提示</th><th>占课程周新词比例</th><th>裸覆盖率</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    parts.append('<p class="muted">' + str(ep.get("note", "")) + "</p>")

    parts.append("<h3>小学高 5 个后移词落地标记（v2.1 引入）</h3>")
    pa = volume.get("primary_high_tier_application_v230") or {}
    items = "".join(f"<li>{x.get('word')}：小学高周 {x.get('primary_high_weeks')}；衔接周 {x.get('bridge_weeks') or '—'}</li>" for x in pa.get("deferred_preview_assignments") or [])
    parts.append(f'<p class="muted">产出核心 {pa.get("productive_core_count")} 词（{pa.get("production_required_share_pct")}%）；认读/预学仅认读 {pa.get("recognition_only_total")} 词；周计划已标记 {pa.get("weeks_marked_deferred_preview")} 周。</p><ul>{items}</ul><p class="muted">{pa.get("action", "")}</p>')

    parts.append("<h3>CET-4 / CET-6 目标线词族复习包（可选，v2.3 新增）</h3>")
    cr = volume.get("cet_optional_review_packs_v230") or []
    rows = []
    for x in cr:
        rows.append(f"<tr><td>{x.get('name_zh')}</td><td>{x.get('review_family_count')}</td><td>{x.get('suggested_weeks')}</td><td>{x.get('families_per_week')}</td><td>{x.get('new_core_words_added')}</td><td>{x.get('target_line_gap_after_bridge')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>包名</th><th>复习词族数</th><th>建议周数</th><th>每周词族</th><th>新增核心词</th><th>严格词族缺口</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    parts.append('<p class="muted">只做复习巩固，不扩大 5,600 核心词量；严格词族缺口如实保留。</p>')

    parts.append("<h3>5,600 课程词内容深度覆盖审计（v2.1 引入）</h3>")
    cd = volume.get("course_depth_coverage_v230") or {}
    rows = []
    for st, v in (cd.get("by_stage") or {}).items():
        rows.append(f"<tr><td>{st}</td><td>{v.get('words')}</td><td>{v.get('basic_fields_complete_pct')}%</td><td>{v.get('senses_ge2_pct')}%</td><td>{v.get('phrases_ge2_pct')}%</td><td>{v.get('usage_present_pct')}%</td><td>{v.get('three_layer_complete_pct')}%</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>词数</th><th>基础八字段</th><th>双义项</th><th>双短语</th><th>用法</th><th>三层完整</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    sm = cd.get("summary") or {}
    parts.append(f'<p class="muted">总体：基础八字段 {sm.get("basic_fields_complete_pct")}%，双义项 {sm.get("senses_ge2_pct")}%，双短语 {sm.get("phrases_ge2_pct")}%，用法 {sm.get("usage_present_pct")}%，三层完整 {sm.get("three_layer_complete_pct")}%；优先补齐学段：{"、".join(cd.get("depth_priority_stages") or [])}。{cd.get("note", "")}</p>')

    # ===== v2.3.0 新增：三线目标 / 连续诊断 / 年级学期矩阵 / 补齐队列 / 成人路径 =====
    tl = volume.get("three_line_targets_v230") or {}
    parts.append("<h3>三线目标：保底 / 标准 / 拓展（词族等效，±2% 容差，v2.3 新增）</h3>")
    rows = []
    for code, v in (tl.get("by_stage") or {}).items():
        rows.append(
            f"<tr><td>{v.get('label', code)}</td><td>{v.get('current_family_equivalent')}</td>"
            f"<td>{v.get('floor')}</td><td><b>{v.get('standard')}</b></td><td>{v.get('extension')}</td>"
            f"<td>{v.get('level', '')}</td><td>{v.get('gap_to_standard'):+d}</td></tr>"
        )
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>当前词族等效</th><th>保底</th><th>标准</th><th>拓展</th><th>判定</th><th>距标准</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    tg = tl.get("third_grade_start") or {}
    parts.append(f'<p class="muted">三年级起点：默认出口 {tg.get("default_exit_family_equivalent")} 词族等效，距标准线 {tg.get("standard_line")} 差 {tg.get("gap_to_standard")}；精简衔接包 <b>{tg.get("compact_bridge_word_count")} 词</b>后达 {tg.get("after_compact_bridge_family_equivalent")}（达标：{tg.get("compact_bridge_reaches_standard")}）；完整衔接 {tg.get("full_bridge_word_count")} 词后达 {tg.get("after_full_bridge_family_equivalent")}。{tg.get("default_recommendation", "")}</p>')
    parts.append(f'<p class="muted">容差口径：{tl.get("tolerance_pct")}%。三线目标只用于学段定位与路径选择，不进入成绩预测。</p>')

    cdg = volume.get("continuous_diagnostic_v230") or {}
    parts.append("<h3>连续已会率诊断敏感性：60/80% 不再当硬分界（v2.1 引入）</h3>")
    rows = []
    for sc in cdg.get("scenarios") or []:
        rows.append(f"<tr><td>{sc.get('label')}</td><td>{sc.get('known_below_band_1_pct')}%</td><td>{sc.get('known_below_band_2plus_pct')}%</td><td><b>{sc.get('total_school_weeks')}</b></td><td>{sc.get('cet4_required_weeks')}</td><td>{sc.get('cet6_required_weeks')}</td><td>{'、'.join(sc.get('extended_stages') or []) or '—'}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>诊断画像</th><th>低于当前带已会率</th><th>低于更低带已会率</th><th>学校同步总周数</th><th>CET-4 需周</th><th>CET-6 需周</th><th>需延长学段</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    cs = cdg.get("summary") or {}
    parts.append(f'<p class="muted">零起点 {cs.get("zero_prior_weeks")} 周；学校基线 {cs.get("school_baseline_weeks")} 周；强自学/95% 已会率 {cs.get("rate_95_weeks")} 周；40% 已会率 {cs.get("weeks_at_40_pct")} 周。{cdg.get("note", "")}</p>')

    gm = volume.get("grade_term_load_matrix_v230") or {}
    parts.append("<h3>年级—学期负荷矩阵：按 18 教学周逐学期验算（v2.1 引入）</h3>")
    rows = []
    for prof, v in (gm.get("by_profile") or {}).items():
        rows.append(f"<tr><td>{prof}</td><td>{v.get('total_terms')}</td><td>{v.get('peak_weekly_engaged')}</td><td>{'全部适配' if v.get('all_school_terms_fit_cap') else '存在超限学期'}</td><td>{'、'.join(v.get('review_only_terms') or []) or '—'}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>画像</th><th>学期数</th><th>峰值词/周</th><th>是否全部适配</th><th>复习学期</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
    school_terms = ((gm.get("by_profile") or {}).get("school_baseline") or {}).get("rows") or []
    if school_terms:
        term_rows = "".join(f"<tr><td>{r.get('term')}</td><td>{r.get('stage')}</td><td>{r.get('new_words')}</td><td>{r.get('weekly_engaged')}</td><td>{r.get('recommended_weekly_cap')}</td><td>{'适配' if r.get('fits_cap') else '超限'}</td></tr>" for r in school_terms)
        parts.append('<details><summary>展开学校基线 29 个学期负荷明细</summary><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学期</th><th>学段</th><th>新词</th><th>周投入</th><th>周上限</th><th>判定</th></tr></thead><tbody>' + term_rows + "</tbody></table></div></details>")
    parts.append(f'<p class="muted">{gm.get("note", "")}</p>')

    dq = volume.get("depth_priority_queue_v230") or {}
    cur = dq.get("current") or {}
    bp = dq.get("batch_plan") or {}
    parts.append("<h3>高学段内容深度补齐队列：首批 200 词（v2.1 引入）</h3>")
    parts.append(f'<p class="muted">当前三层完整 {cur.get("three_layer_complete_count")} / {cur.get("words")} = {cur.get("three_layer_complete_pct")}%；优先学段 {"、".join((dq.get("by_stage") or {}).keys())}。首批 {bp.get("next_batch_size")} 词完成后预计 {bp.get("predicted_complete_after_batch")} 词 / {bp.get("predicted_pct_after_batch")}%；距 30% 目标还差 {bp.get("gap_to_30_pct_words")} 词，距 50% 还差 {bp.get("gap_to_50_pct_words")} 词。队列按词族基础词优先、Zipf 高频优先排序，不作为真人审核结论。</p>')
    batch_rows = []
    for st, words in (bp.get("batch_words_by_stage") or {}).items():
        batch_rows.append(f"<tr><td>{st}</td><td>{len(words)}</td><td>{'、'.join(words[:20])}{' …' if len(words) > 20 else ''}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>本批词数</th><th>前 20 词（完整名单见 JSON）</th></tr></thead><tbody>' + "".join(batch_rows) + "</tbody></table>")

    rq = volume.get("reader_rewrite_queue_v230") or {}
    parts.append("<h3>低龄读本改写队列：按 token 改写，不加总词量（v2.1 引入）</h3>")
    rows = []
    for st, v in (rq.get("queue") or {}).items():
        rows.append(f"<tr><td>{st}</td><td>{v.get('coverage_pct')}%</td><td>{v.get('target_pct')}%</td><td>{v.get('gap_to_target_pct_points')}</td><td>{v.get('tokens_to_convert_to_known')}</td><td>{'、'.join(v.get('top_out_of_scope_words') or [])}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>裸覆盖率</th><th>本学段裸目标</th><th>距目标百分点</th><th>需替换 token</th><th>高频超纲词</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    parts.append(f'<p class="muted">{rq.get("note", "")}</p>')

    ap = volume.get("adult_path_v230") or {}
    ac = ap.get("adult_cet_path") or {}
    parts.append("<h3>K-12 与成人 CET 路径分离（v2.1 引入）</h3>")
    parts.append(f'<p class="muted">K-12 全路径 {ap.get("k12_full_path_weeks")} 周；{ac.get("label", "")}：有高中基础按 CET-4 36 周 + CET-6 54 周 = <b>{ac.get("school_baseline_weeks")}</b> 周；完全零基础只考 CET 需 {ac.get("zero_prior_cet_only_weeks")} 周。{ac.get("note", "")}</p>')
    at = volume.get("ability_tiers_v230") or {}
    parts.append("<h3>五层词汇能力目标：认读 / 听读 / 拼读 / 拼写 / 运用（v2.1 引入）</h3>")
    rows = []
    for st, v in (at.get("by_stage") or {}).items():
        tiers = v.get("tiers") or {}
        def _cell(k):
            x = tiers.get(k) or {}
            return f"{x.get('target_words', '—')}<br><span class=\"muted\">{x.get('target_pct', '—')}%</span>"
        rows.append(f"<tr><td>{v.get('name_zh', st)}</td><td>{v.get('cumulative_content_words')}</td><td>{_cell('recognition')}</td><td>{_cell('listening')}</td><td>{_cell('phonics')}</td><td>{_cell('spelling')}</td><td>{_cell('production')}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>累计内容词目</th><th>认读</th><th>听读</th><th>拼读</th><th>拼写</th><th>运用</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    parts.append(f'<p class="muted">{at.get("note", "")}（evidence_status=planning_target_not_measured；synthetic=true / human_review=false）</p>')

    ex = volume.get("exam_extension_v230") or {}
    ec4 = ex.get("cet4_extension") or {}
    ec6 = ex.get("cet6_extension") or {}
    ai = ex.get("adult_induction") or {}
    parts.append("<h3>CET-4 / CET-6 考试拓展候选包与成人先导包（v2.1 引入）</h3>")
    parts.append(f'<p class="muted">核心 5,600 不增不减；CET-4 拓展候选 {ec4.get("candidate_count", 0)} 词（目标 {ec4.get("target_size", 0)}），CET-6 拓展候选 {ec6.get("candidate_count", 0)} 词（目标 {ec6.get("target_size", 0)}），均不计入核心与对照口径，状态：{ec4.get("status", "")}。成人零基础先导包设计为复用小学累计基础词（词族等效 {ai.get("family_equivalent_after_bridge", "—")}），需成人化例句改写，状态：{ai.get("status", "")}。</p>')
    parts.append(f'<p class="muted">CET-4 候选示例：{"、".join(ec4.get("sample_words") or [])}；CET-6 候选示例：{"、".join(ec6.get("sample_words") or [])}。候选池尚需逐词人工复核，不是官方四六级词表。</p>')

    ev = volume.get("evidence_status_v230") or {}
    parts.append("<h3>真实证据状态看板：0 真人复核、0 真实教师、0 真实学生（v2.1 引入）</h3>")
    parts.append(f'<p><b>当前事实：</b>synthetic={ev.get("synthetic_content")}；human_reviewed_content={ev.get("human_reviewed_content")}；real_teacher_reviewed={ev.get("real_teacher_reviewed")}；real_student_trials={ev.get("real_student_trials")}；real_mobile_browser_matrix={ev.get("real_mobile_browser_matrix")}；audio_production_completed={ev.get("audio_production_completed")}；audio_licensing_completed={ev.get("audio_licensing_completed")}；minor_data_compliance_completed={ev.get("minor_data_compliance_completed")}；trademark_copyright_registration_completed={ev.get("trademark_copyright_registration_completed")}。</p>')
    rows = "".join(f"<tr><td>{x.get('key')}</td><td>{x.get('label')}</td><td>{x.get('status')}{'：' + str(x.get('needed')) if x.get('needed') else ''}</td></tr>" for x in ev.get("levels") or [])
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>级别</th><th>证据类型</th><th>状态</th></tr></thead><tbody>' + rows + "</tbody></table>")
    parts.append('<ul>' + "".join(f"<li>{x}</li>" for x in ev.get("claim_boundaries") or []) + "</ul>")

    rv = volume.get("review_checklists_v230") or {}
    age = rv.get("age_appropriateness") or {}
    br = rv.get("primary_bridge") or {}
    dp = rv.get("depth_first_batch") or {}
    rw = rv.get("reader_rewrite") or {}
    parts.append("<h3>适龄、衔接与内容深度人工复核清单（v2.1 引入）</h3>")
    parts.append(f'<ul><li><b>小学适龄复核：</b>{age.get("primary_ineligible_word_count", 0)} 个词标记为 child_eligible=0，需逐词判断适龄提示或替换例句；状态：{age.get("status", "")}。</li>'
                 f'<li><b>三年级起点衔接：</b>精简衔接包 {br.get("compact_bridge_word_count", 0)} 词，需确认全部为起点必需基础词且不标注教材同步；状态：{br.get("status", "")}。</li>'
                 f'<li><b>内容深度首批：</b>{dp.get("planned_count", 0)} 词（{ "、".join(dp.get("stage_order") or []) }），需逐词原创补义项、短语、用法；状态：{dp.get("status", "")}。</li>'
                 f'<li><b>低龄读本改写：</b>{ "、".join(rw.get("stages_below_target") or []) } 裸覆盖率不足 95%，需改写 token {rw.get("tokens_to_convert", 0)} 个；状态：{rw.get("status", "")}。</li></ul>')
    parts.append(f'<p class="muted">适龄标记词示例：{"、".join(x.get("word", "") for x in (age.get("primary_ineligible_words") or [])[:20])}。</p>')

    vc = volume.get("volume_communication_v230") or {}
    fm = vc.get("four_layer_metrics") or {}
    parts.append("<h3>对外词汇量说明书：四层口径与禁用话术（v2.1 引入）</h3>")
    parts.append(f'<p class="muted">核心内容词目 <b>{fm.get("core_content_words")}</b>；词族 <b>{fm.get("word_families")}</b>；内容词目等效 <b>{fm.get("content_equivalent_words")}</b>；词族等效 <b>{fm.get("family_equivalent_words")}</b>；功能词 {fm.get("function_words")}。四层口径同时公开、不得混用。</p>')
    parts.append("<p class=\"muted\">建议对外表述：</p><ul>" + "".join(f"<li>{x}</li>" for x in vc.get("recommended_external_wording") or []) + "</ul>")
    parts.append("<p class=\"muted\">禁用表述：</p><ul>" + "".join(f"<li>{x}</li>" for x in vc.get("forbidden_wording") or []) + "</ul>")

    # ===== v2.3.0 优化：默认节奏 / 覆盖双口径 / CET 四本账与拓展清洗 / 深度样批与短语双账 / 衔接政策 / 试点协议 =====
    pg = volume.get("pacing_guard_v230") or {}
    parts.append("<h3>默认节奏与负荷护栏：522 周学校同步为默认，267 周仅加速冲刺（v2.3 新增）</h3>")
    parts.append(f'<p class="muted">{pg.get("note", "")}</p>')
    pg_rows = []
    for st, v in (pg.get("by_stage") or {}).items():
        pg_rows.append(f"<tr><td>{st}</td><td>{v.get('default_mode')}</td><td>{v.get('school_sync_weeks') or '—'}</td><td>{v.get('school_sync_weekly_new')}</td><td>{v.get('accelerated_sprint_weekly_new')}</td><td>{v.get('recommended_weekly_new_for_full_cap')}</td><td>{v.get('full_learning_daily_peak_minutes')}/{v.get('daily_cap_minutes')}</td><td>{'适配' if v.get('fits_full_learning_caps') else f'超限（建议 {v.get("recommended_mode")}）'}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>默认模式</th><th>学校同步周数</th><th>周新学</th><th>加速冲刺周新学</th><th>满负荷封顶建议周新学</th><th>完整学习日峰值/日封顶（分钟）</th><th>负荷判定</th></tr></thead><tbody>' + "".join(pg_rows) + "</tbody></table></div>")
    rc = pg.get("cet6_weekly_reconciliation") or {}
    parts.append(f'<p class="muted">CET-6 口径：真正新学 {rc.get("effective_new_words")} 词 ≈ {rc.get("effective_new_per_week")} 词/周；含低带复习检测总投入 {rc.get("effective_engaged_words")} 词 ≈ {rc.get("effective_engaged_per_week")} 词/周。高中为 6.8 新学 / 7.7 总投入。</p>')

    cr = volume.get("coverage_report_v230") or {}
    parts.append("<h3>读本覆盖双口径：裸覆盖看缺口，教学后覆盖看可读性（v2.3 新增）</h3>")
    cr_rows = []
    for st, v in (cr.get("by_stage") or {}).items():
        cr_rows.append(f"<tr><td>{st}</td><td>{v.get('coverage_pct')}%</td><td>{v.get('target_pct')}%</td><td>{'达标' if v.get('meets_target') else '低于目标'}</td><td>{v.get('instructional_coverage_pct')}%</td><td>{v.get('instructional_target_pct')}%</td><td>{'达标' if v.get('meets_instructional_target') else '低于目标'}</td><td>{v.get('support_tokens')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>裸覆盖</th><th>裸目标</th><th>裸判定</th><th>教学后覆盖</th><th>教学后目标</th><th>教学后判定</th><th>支撑词覆盖 token</th></tr></thead><tbody>' + "".join(cr_rows) + "</tbody></table>")
    parts.append(f'<p class="muted">{cr.get("note", "")}</p>')

    sia = volume.get("stage_increment_accounting_v230") or {}
    ex = volume.get("exam_extension_v230") or {}
    parts.append("<h3>CET 阶段四本账与考试拓展候选池清洗（v2.3 新增）</h3>")
    parts.append(f'<p class="muted">{sia.get("policy", "")}</p>')
    sia_rows = []
    for st in ("junior", "senior", "cet4", "cet6"):
        v = (sia.get("by_stage") or {}).get(st) or {}
        sia_rows.append(f"<tr><td>{st}</td><td>{v.get('cumulative_content_words')}</td><td>{v.get('stage_course_words')}</td><td>{v.get('band_new_words')}</td><td>{v.get('below_band_words')}</td><td>{v.get('effective_new_words_school_baseline')}</td><td>{v.get('effective_engaged_words_school_baseline')}</td><td>{v.get('weekly_effective_new_words_school_baseline')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>累计内容词目</th><th>本段课程词</th><th>带位新增</th><th>低带词</th><th>诊断后真正新学</th><th>含复习检测总投入</th><th>周新学（学校基线）</th></tr></thead><tbody>' + "".join(sia_rows) + "</tbody></table>")
    clean = ex.get("cleaning_summary_v230") or {}
    parts.append(f'<p class="muted">拓展候选池清洗：清洗前 {clean.get("pool_before_cleaning")} 词 → 清洗后 {clean.get("pool_after_cleaning")} 词；剔除 {clean.get("rejected", {})}。{((ex.get("extensions") or {}).get("cet4") or {}).get("note", "")}</p>')

    dpr = volume.get("depth_phrase_report_v230") or {}
    parts.append("<h3>高学段深度样批 60 词与短语双账（v2.3 新增）</h3>")
    parts.append(f'<p class="muted">{dpr.get("note", "")}</p>')
    dpr_rows = []
    for st, v in (dpr.get("by_stage") or {}).items():
        dpr_rows.append(f"<tr><td>{st}</td><td>{v.get('three_layer_complete_count')}/{v.get('words')}（{v.get('three_layer_complete_pct')}%）</td><td>{v.get('usage_present_pct')}%</td><td>{v.get('card_phrase_entries')}</td><td>{v.get('phrase_supplement_added')}</td><td>{v.get('total_phrase_exposure')}</td><td>{v.get('phrase_quota_target')}</td><td>{'达标' if v.get('meets_phrase_quota') else '缺口'}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>三层完整</th><th>用法覆盖</th><th>词卡短语</th><th>短语补充包</th><th>短语总供给</th><th>短语配额</th><th>短语配额判定</th></tr></thead><tbody>' + "".join(dpr_rows) + "</tbody></table></div>")

    bp = volume.get("bridge_pack_policy_v230") or {}
    parts.append("<h3>三年级起点衔接包 84 / 150 选用规则（v2.3 新增）</h3>")
    parts.append(f'<p class="muted">{bp.get("rule", "")}{bp.get("note", "")}</p>')

    pp = volume.get("pilot_protocol_v230") or {}
    parts.append("<h3>真实证据试点协议：定义方案，不伪造结果（v2.2 引入）</h3>")
    parts.append(f'<p class="muted">状态：{pp.get("status")}；真实教师复核 {pp.get("real_teacher_reviewed")}、真实学生试点 {pp.get("real_student_trials")}。设计：{pp.get("design", {})}。{pp.get("claim_boundary", "")}</p>')
    parts.append('<ul>' + "".join(f"<li>{x}</li>" for x in pp.get("required_human_reviews_before_claim") or []) + "</ul>")

    # ===== v2.3 新增：全学段诊断精简路径 / 一页词量卡 / 拓展展示结构 / 深度两批汇总 =====
    dcp = volume.get("diagnostic_compact_policy_v230") or {}
    parts.append("<h3>全学段诊断后跳过/精简路径（v2.3 新增，规划模型）</h3>")
    parts.append(f'<p class="muted">{dcp.get("rule", "")} 状态：{dcp.get("status", "")}。{dcp.get("note", "")}</p>')
    dcp_rows = []
    for st, v in (dcp.get("by_stage") or {}).items():
        paths = v.get("paths") or []
        def _p(label):
            x = next((z for z in paths if z.get("path") == label), {}) or {}
            return f"{x.get('remaining_words', '—')}词 / {x.get('estimated_weeks', '—')}周"
        dcp_rows.append(f"<tr><td>{st}</td><td>{v.get('stage_course_words')}</td><td>{v.get('baseline_weeks')}</td><td>{v.get('baseline_weekly_words')}</td><td>{_p('standard')}</td><td>{_p('compact_30')}</td><td>{_p('compact_50')}</td><td>{_p('accelerated_70')}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>课程词</th><th>基准周</th><th>周新学</th><th>标准（0%已会）</th><th>精简（30%已会）</th><th>精简（50%已会）</th><th>强化（70%已会）</th></tr></thead><tbody>' + "".join(dcp_rows) + "</tbody></table></div>")

    vcard = volume.get("volume_card_v230") or {}
    parts.append("<h3>一页式八学段词量卡（v2.3 新增）</h3>")
    vc_rows = []
    for r in vcard.get("rows") or []:
        vc_rows.append(f"<tr><td>{r.get('name_zh', r.get('stage'))}</td><td>{r.get('school_grades', '—')}</td><td>{r.get('cumulative_content_words')}</td><td>{r.get('stage_course_words')}</td><td>{r.get('cumulative_word_families')}</td><td>{r.get('cumulative_family_equivalent_words')}</td><td>{r.get('cumulative_equivalent_words')}</td><td>{r.get('weeks')}</td><td>{r.get('daily_words')}</td></tr>")
    parts.append('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>适用年级</th><th>累计内容词目</th><th>本段课程词</th><th>累计词族</th><th>累计词族等效</th><th>累计等效总词目</th><th>参考周数</th><th>日均新词</th></tr></thead><tbody>' + "".join(vc_rows) + "</tbody></table></div>")
    parts.append(f'<p class="muted">{vcard.get("counting_note", "")}</p><ul>' + "".join(f"<li>{x}</li>" for x in vcard.get("wording_rules") or []) + "</ul>")

    extd = volume.get("extension_display_v230") or {}
    parts.append("<h3>CET-4 / CET-6 核心 + 拓展候选展示结构（v2.3 新增）</h3>")
    ext_rows = []
    for st, r in (extd.get("rows") or {}).items():
        ext_rows.append(f"<tr><td>{st}</td><td>{r.get('core_cumulative_words')}</td><td>{r.get('extension_candidates')}</td><td>{r.get('combined_display_words')}</td><td>{r.get('extension_authored_words')}</td><td>{r.get('extension_status')}</td></tr>")
    parts.append('<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th>学段</th><th>核心累计</th><th>拓展候选</th><th>展示合计</th><th>已产品化拓展</th><th>状态</th></tr></thead><tbody>' + "".join(ext_rows) + "</tbody></table>")
    parts.append(f'<p class="muted">{extd.get("rule", "")}</p>')

    db = dpr.get("authored_depth_batches_v230") or {}
    if db:
        parts.append(f'<p class="muted"><b>深度原创批次：</b>v2.2 首批 {((db.get("v220_batch") or {}).get("size"))} 词 + v2.3 第二批 {((db.get("v230_batch") or {}).get("size"))} 词 = 合计 {db.get("total_authored_words")} 词（senior / CET-4 / CET-6 各 {((db.get("by_stage_total") or {}).get("senior"))} 词）；{db.get("note", "")}</p>')
    return "".join(parts)


def build_pwa(built_html: str, pwa_dir: Path) -> dict:
    inject = ('<link rel="manifest" href="manifest.webmanifest">\n'
              '<meta name="theme-color" content="#0f5c5c">\n'
              '<link rel="apple-touch-icon" href="icons/icon-192.png">\n')
    if "</head>" not in built_html:
        raise SystemExit("html missing </head>")
    index_html = built_html.replace("</head>", inject + "</head>", 1)
    write(pwa_dir / "index.html", index_html)

    manifest = {
        "name": PWA_POLICY_v230["name"],
        "short_name": PWA_POLICY_v230["short_name"],
        "description": "词阶 CiJie 原创英语分级学习离线应用（synthetic=true / human_review=false；不是官方课标或标准化测评）",
        "id": "./",
        "start_url": PWA_POLICY_v230["start_url"],
        "scope": PWA_POLICY_v230["scope"],
        "display": PWA_POLICY_v230["display"],
        "orientation": PWA_POLICY_v230["orientation"],
        "theme_color": PWA_POLICY_v230["theme_color"],
        "background_color": PWA_POLICY_v230["background_color"],
        "lang": PWA_POLICY_v230["lang"],
        "icons": PWA_POLICY_v230["icons"],
    }
    write(pwa_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    cache_name = PWA_POLICY_v230["cache_name"]
    sw = f'''/* 词阶 CiJie PWA Service Worker v{cijie.__version__}（项目原创，无第三方脚本） */
const CACHE_NAME = "{cache_name}";
const ASSETS = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"];

self.addEventListener("install", (event) => {{
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener("activate", (event) => {{
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(
      keys.filter((k) => k.startsWith("cijie-pwa-") && k !== CACHE_NAME).map((k) => caches.delete(k))
    )).then(() => self.clients.claim())
  );
}});

self.addEventListener("fetch", (event) => {{
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(
    caches.match(req).then((hit) => {{
      if (hit) return hit;
      return fetch(req).then((res) => {{
        if (res && res.ok && url.origin === self.location.origin) {{
          const copy = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {{}});
        }}
        return res;
      }}).catch(() => {{
        if (req.mode === "navigate") return caches.match("./index.html");
        return new Response("离线状态下该资源不可用。", {{ status: 503, headers: {{ "Content-Type": "text/plain; charset=utf-8" }} }});
      }});
    }})
  );
}});
'''
    write(pwa_dir / "sw.js", sw)
    icon192 = pwa_dir / "icons" / "icon-192.png"
    icon512 = pwa_dir / "icons" / "icon-512.png"
    make_icon(icon192, 192)
    make_icon(icon512, 512)
    write(pwa_dir / "安装说明.txt", (
        "词阶 CiJie 学习应用 7.3（PWA 离线包）\n"
        "====================================\n"
        "1. 把整个 cijie-pwa-v2.3 文件夹放到任意 HTTPS 静态空间（或本机 localhost 静态服务器）。\n"
        "2. 用 Chrome / Edge 打开 index.html；地址栏出现“安装”图标，或菜单 → 安装应用。\n"
        "3. iPhone / iPad Safari：分享 → 添加到主屏幕。\n"
        "4. 安装后离线可用；学习记录只保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）。\n"
        "5. 换设备请在应用内“导出本机学习记录 JSON”，在新设备“导入学习记录”。\n\n"
        "边界：三层词量口径（内容词/等效总词目/稳定掌握）；synthetic=true / human_review=false；真实学生数据 0；随包音频 0；不是官方课标或标准化测评。\n"
    ))
    return {
        "dir": str(pwa_dir.relative_to(ROOT)).replace("\\", "/"),
        "index": str((pwa_dir / "index.html").relative_to(ROOT)).replace("\\", "/"),
        "index_sha256": sha256(pwa_dir / "index.html"),
        "index_bytes": (pwa_dir / "index.html").stat().st_size,
        "manifest_sha256": sha256(pwa_dir / "manifest.webmanifest"),
        "sw_sha256": sha256(pwa_dir / "sw.js"),
        "icons": {"192": {"sha256": sha256(icon192), "bytes": icon192.stat().st_size, "size": png_size(icon192)},
                  "512": {"sha256": sha256(icon512), "bytes": icon512.stat().st_size, "size": png_size(icon512)}},
        "manifest": manifest,
        "cache_name": cache_name,
        "precache": PWA_POLICY_v230["precache"],
    }


def main() -> int:
    pack = build_learning_pack_v230()
    if pack["version"] != cijie.__version__:
        raise SystemExit(f"learning pack version mismatch: {pack['version']} != {cijie.__version__}")
    reports = ROOT / "reports" / "v1.18"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v230.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")
    write(reports / "curriculum_volume_v230.json", json.dumps(pack["curriculum_volume_v230"], ensure_ascii=False, indent=2) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v230.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    if "<!--__VOLUME_PANEL__-->" not in html:
        raise SystemExit("template missing volume panel placeholder")
    volume = pack["curriculum_volume_v230"]
    html = html.replace("<!--__VOLUME_PANEL__-->", volume_panel_html(volume), 1)
    out_html = dist / "cijie-learning-loop-v2.3.html"
    write(out_html, html)

    pwa_dir = dist / "cijie-pwa-v2.3"
    pwa = build_pwa(html, pwa_dir)

    build = {
        "version": cijie.__version__,
        "kind": "learning_app_build_v230",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v2.3.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": sha256(out_html),
        "schema": pack["schema"], "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "core_words_total": pack["course_summary"]["core_words_total"],
        "advanced_words_total": pack["course_summary"]["advanced_words_total"],
        "total_course_words": pack["course_summary"]["total_course_words"],
        "core_weeks_total": pack["course_summary"]["core_weeks_total"],
        "advanced_weeks_total": pack["course_summary"]["advanced_weeks_total"],
        "total_weeks": pack["course_summary"]["total_weeks"],
        "weekly_reader_rows": pack["course_summary"]["weekly_reader_rows"],
        "anchor_stories_unique": pack["course_summary"]["anchor_stories_unique"],
        "anchor_story_assignments": pack["course_summary"]["anchor_story_assignments"],
        "audio_manifest_rows": pack["audio_manifest_summary"]["rows"],
        "bundled_audio_files": 0,
        "storage_contract": pack["storage_contract"],
        "pwa_contract": pack["pwa_contract"],
        "pwa": pwa,
        "curriculum_volume": {
            "total_words": volume["total_words"],
            "total_word_families": volume["total_word_families"],
            "total_equivalent_words": volume["total_equivalent_words"],
            "total_family_equivalent_words": volume["total_family_equivalent_words"],
            "function_words_total_unique": volume["function_word_inventory"]["total_unique_words"],
            "phrase_entries_total": volume["phrase_inventory"]["total_phrase_entries"],
            "phrase_required_total": volume["phrase_quota_policy"]["total_required_target"],
            "total_weeks": volume["total_weeks"],
            "preset_alignment": volume["preset_alignment"],
            "cumulative": volume["cumulative"],
            "cumulative_targets": [x["cumulative_words"] for x in volume["cumulative"]],
            "cumulative_word_family_targets": [x["cumulative_word_families"] for x in volume["cumulative"]],
            "cumulative_total_equivalent_targets": [x["cumulative_total_equivalent_words"] for x in volume["cumulative"]],
            "cumulative_family_equivalent_targets": [x["cumulative_family_equivalent_words"] for x in volume["cumulative"]],
            "stage_word_targets": {s["stage"]: s["total_words"] for s in volume["stages"]},
            "stage_word_family_targets": {s["stage"]: s.get("stage_new_word_families") for s in volume["stages"]},
            "stage_equivalent_targets": {s["stage"]: s["total_equivalent_words"] for s in volume["stages"]},
            "stage_family_equivalent_targets": {s["stage"]: s.get("family_equivalent_total") for s in volume["stages"]},
            "word_family_accounting": volume["word_family_accounting"],
            "family_ordering_v230": volume.get("family_ordering_v230"),
            "spelling_variant_accounting_v230": volume.get("spelling_variant_accounting_v230"),
            "load_simulation_v230": volume.get("load_simulation_v230"),
            "phrase_supplement_v230": {"schema": volume.get("phrase_supplement_v230", {}).get("schema"),
                                       "total_supplement_added": volume.get("phrase_supplement_v230", {}).get("total_supplement_added"),
                                       "all_required_targets_fit": volume.get("phrase_supplement_v230", {}).get("all_required_targets_fit")},
            "learning_role_policy_v230": volume.get("learning_role_policy_v230"),
            "pacing_modes_v230": volume.get("pacing_modes_v230"),
            "optional_branches": volume.get("optional_branches"),
            "cet_bridge_packs_v230": volume.get("cet_bridge_packs_v230"),
            "junior_exit_dual_track_v230": volume.get("junior_exit_dual_track_v230"),
            "primary_start_bridge_pack_v230": {"word_count": volume.get("primary_start_bridge_pack_v230", {}).get("word_count"),
                                               "before_bridge": volume.get("primary_start_bridge_pack_v230", {}).get("before_bridge"),
                                               "after_bridge": volume.get("primary_start_bridge_pack_v230", {}).get("after_bridge")},
            "reference_attainment_v230": volume["reference_attainment_v230"],
            "dual_target_policy": volume["dual_target_policy"],
            "function_word_spiral": {"policy": volume["function_word_spiral"]["policy"], "total_unique_words": volume["function_word_spiral"]["total_unique_words"]},
            "phrase_quota_policy": volume["phrase_quota_policy"],
            "learning_load_policy": volume["learning_load_policy"],
            "age_gate_policy": volume["age_gate_policy"],
            "theme_matrix_v230": volume["theme_matrix_v230"],
            "stage_structure_report_v230": volume.get("stage_structure_report_v230"),
            "calendar_normalization_v230": volume.get("calendar_normalization_v230"),
            "topic_multilabel_v230": volume.get("topic_multilabel_v230"),
            "primary_high_cleanup_v230": volume.get("primary_high_cleanup_v230"),
            "primary_high_tier_v230": volume.get("primary_high_tier_v230"),
            "diagnostic_entry_plans_v230": volume.get("diagnostic_entry_plans_v230"),
            "band_purity_feasibility_v230": volume.get("band_purity_feasibility_v230"),
            "text_coverage_v230": volume.get("text_coverage_v230"),
            "conditional_schedule_v230": volume.get("conditional_schedule_v230"),
            "senior_exam_mode_v230": volume.get("senior_exam_mode_v230"),
            "bridge_delivery_modes_v230": volume.get("bridge_delivery_modes_v230"),
            "early_reader_pre_teach_v230": volume.get("early_reader_pre_teach_v230"),
            "primary_high_tier_application_v230": volume.get("primary_high_tier_application_v230"),
            "cet_optional_review_packs_v230": volume.get("cet_optional_review_packs_v230"),
            "course_depth_coverage_v230": volume.get("course_depth_coverage_v230"),
            "three_line_targets_v230": volume.get("three_line_targets_v230"),
            "continuous_diagnostic_v230": volume.get("continuous_diagnostic_v230"),
            "grade_term_load_matrix_v230": volume.get("grade_term_load_matrix_v230"),
            "depth_priority_queue_v230": volume.get("depth_priority_queue_v230"),
            "reader_rewrite_queue_v230": volume.get("reader_rewrite_queue_v230"),
            "adult_path_v230": volume.get("adult_path_v230"),
            "ability_tiers_v230": volume.get("ability_tiers_v230"),
            "exam_extension_v230": volume.get("exam_extension_v230"),
            "stage_increment_accounting_v230": volume.get("stage_increment_accounting_v230"),
            "coverage_report_v230": volume.get("coverage_report_v230"),
            "pacing_guard_v230": volume.get("pacing_guard_v230"),
            "depth_phrase_report_v230": volume.get("depth_phrase_report_v230"),
            "bridge_pack_policy_v230": volume.get("bridge_pack_policy_v230"),
            "pilot_protocol_v230": volume.get("pilot_protocol_v230"),
            "evidence_status_v230": volume.get("evidence_status_v230"),
            "review_checklists_v230": volume.get("review_checklists_v230"),
            "volume_communication_v230": volume.get("volume_communication_v230"),
            "pathway_planner": volume["pathway_planner"],
            "synthetic_teacher_panel": volume["synthetic_teacher_panel"],
            "grade_pathways": volume["grade_pathways"],
            "attainment_positions": volume["attainment_positions"],
            "mastery_policy": volume["mastery_policy"],
            "pos_balance_policy": volume["pos_balance_policy"],
            "ordering_policy": volume["ordering_policy"],
            "weekly_load_policy": volume["pace_policy"]["weekly_load_policy"],
            "weekly_load": volume["weekly_load"],
        },
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v230.json", json.dumps(build, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "version": cijie.__version__,
        "html": build["html_path"], "bytes": build["html_bytes"], "sha256": build["html_sha256"],
        "pwa_index_sha256": pwa["index_sha256"], "pwa_dir": pwa["dir"],
        "total_words": build["total_course_words"], "total_equivalent_words": volume["total_equivalent_words"],
        "total_weeks": build["total_weeks"], "readers": build["weekly_reader_rows"],
        "audio_rows": build["audio_manifest_rows"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
