"""v1.76 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _version() -> str:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def check() -> dict:
    # v1.77 起当前版本一致性由 doc_consistency_v177 统一负责；保留 v1.76 历史检查供旧版本快照复现。
    if _version() != "1.76.0":
        sys.path.insert(0, str(ROOT / "scripts"))
        from doc_consistency_v177 import check as _check177
        return _check177()
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_76_0", ver == "1.76.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.76 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "2,852", "9,314", "8,848", "4,535", "1,921", "2,614", "91 篇", "263 行",
              "95.95%", "83.47%", "55.08%", "4.9916", "18.185", "0.3457", "4.2978",
              "23,524", "812", "65.0%", "60.52%", "64.22%", "48.21%", "calibration_gate", "synthetic=true / human_review=false",
              "不是官方课标", "没有真实学生数据", "docs/UPGRADE_NOTES_v1.76.md", "tests/test_v76.py", "evidence_level"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v176_current_block", bool(cur_lines) and not miss and "？%" not in cur,
        "missing: " + ", ".join(miss) if miss else "ok")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成",
                  "完全零法律风险", "已完全确权", "初中覆盖 100%", "完全自有全部音标",
                  "真实学生数据已验证", "真人双语审校已完成"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.76.md": ["1.76.0", "3,145", "2,852", "4,535", "95.95%", "83.47%", "55.08%",
                                        "23,524", "4.9916", "18.185", "0.3457", "4.2978", "calibration_gate",
                                        "teacher-pack", "print_pack.html", "synthetic", "不能替代真人", "绝对零法律风险", "evidence_level", "教学有效目标"],
        "docs/CONTENT_REVIEW_TRAIL_v1.76.md": ["23,524", "800 条", "4.9916", "synthetic=true", "human_review=false",
                                                "不是真人教师审校", "尚无任何真人填写数据", "159"],
        "docs/COMPLIANCE_AND_CONTENT_v1.76.md": ["不是法律意见", "AI 辅助", "IPA", "软件著作权", "商标",
                                                 "未提交", "未检索", "不构成“绝对零风险”保证", "evidence_level"],
        "docs/HUMAN_REVIEW_KIT_v1.76.md": ["800 行", "尚无任何真人填写数据", "盲评", "analyze_human_review_v176.py"],
        "docs/CONTENT_QUALITY_v1.76.md": ["1.76", "3,145", "2,852", "95.95%", "83.47%", "55.08%", "91 篇", "0.9958"],
        "docs/PROJECT_HEALTH_v1.76.md": ["1.76", "3,145", "4,535", "9,314", "91", "65.0%", "23,524", "教师包打印讲义", "evidence_level"],
        "docs/PROVENANCE_v1.76.md": ["v1.76", "3,145", "2,852", "91 篇", "23,524", "human_review=false",
                                     "不构成法律意见", "synthetic=true", "evidence_level"],
        "docs/PILOT_PROTOCOL_v1.76.md": ["待实施模板", "伦理", "监护人", "预注册", "尚未开展"],
        "docs/CALIBRATION_POLICY_v1.76.md": ["eligible=false", "真实", "人工审校", "禁止", "回滚", "尚无任何"],
        "docs/AI_EXPERT_PANEL_REVIEW_v1.76.md": ["synthetic=true", "human_review=false", "research_prototype_pre_pilot", "4.0"],
        "docs/GRADE_DEPTH_PROFILE_v1.76.md": ["junior_core", "100.0", "60.52%", "64.22%", "53.94%", "62.06%", "G4", "8.11%", "G5", "4.93%"],
        "docs/legal/PILOT_CONSENT_TEMPLATES_v1.76.md": ["不是法律意见", "监护人", "assent", "未用于任何真人采集"],
        "docs/legal/REGISTRATION_MATERIALS_v1.76.md": ["未提交", "软件著作权", "商标", "时间戳", "AI 辅助"],
        "docs/legal/IP_COMPLIANCE_PACK_v1.76.md": ["不是法律意见", "律师", "软著", "商标", "未完成", "23,524"],
        "docs/legal/LAWYER_REVIEW_BRIEF_v1.76.md": ["可版权性", "商标", "未成年人", "AI 辅助", "800 条", "3,145"],
        "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.76.md": ["synthetic=true", "human_review=false",
                                                                   "AI 辅助", "不是作者身份", "法律结论", "23,524"],
        "CHANGELOG.md": ["## [1.76.0] — 2026-12-27", "3,145", "2,852", "4,535", "91 篇", "23,524", "18.185", "calibration_gate"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    # ---- audits ----
    q = _json("reports/v1.18/quality_audit_v176.json")
    add("quality_audit_v176", q.get("version") == "1.76.0" and q.get("passed") is True,
        f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["entries"] == 15753 and cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0
        and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0, f"failed={cl['checks_failed']}")
    add("audit_usage", ul["notes"] == 3145 and ul["words_covered"] == 2852 and ul["with_example_zh"] == 3145
        and ul["checks_failed"] == 0 and ul["duplicate_examples_n"] == 0, f"notes={ul['notes']} words={ul['words_covered']}")
    add("audit_senses_phrases", sl["entries"] == 4535 and sl["with_example_zh"] == 4535 and sl["unique_zh"] == 4535
        and sl["checks_failed"] == 0, f"entries={sl['entries']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False,
        q["provenance"]["translator"][:60])

    rv = _json("reports/v1.18/ai_human_sim_review_v176.json")
    add("sim_review_800", rv.get("sample_size") == 800 and rv.get("synthetic") is True and rv.get("human_review") is False
        and rv.get("below_4_count") == 0 and rv.get("pass_rate_ge4") == 1.0
        and rv.get("double_rated_n") == 159 and abs(rv.get("double_rated_pct", 0) - 0.1988) < 1e-6
        and abs(rv.get("overall_mean", 0) - 4.9916) < 1e-6 and rv["by_type"]["passage"]["n"] == 91
        and abs(rv.get("exact_cell_agreement_double_rated", 0) - 0.9969) < 1e-6,
        f"n={rv.get('sample_size')} mean={rv.get('overall_mean')} double={rv.get('double_rated_n')}")

    trail = _json("reports/v1.18/content_review_summary_v176.json")
    add("review_trail_summary", trail.get("total_items") == 23524 and trail.get("verdicts") == {"pass_rubric": 23524}
        and trail.get("synthetic") is True and trail.get("human_review") is False
        and trail.get("reviewer_type") == "ai_simulated_teacher", f"total={trail.get('total_items')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v176.tsv")
    add("review_trail_ledger", len(ledger) == 23524
        and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger),
        f"rows={len(ledger)}")

    cq = _json("reports/v1.18/content_quality_v176.json")
    add("content_quality_v176", cq.get("version") == "1.76.0"
        and cq["counts"] == {"lexicon": 15753, "core": 15753, "usage": 3145, "usage_words": 2852,
                             "senses": 1921, "phrases": 2614, "passages": 91}
        and abs(cq["usage_coverage"]["top2000"]["coverage_pct"] - 95.95) < 1e-6
        and abs(cq["usage_coverage"]["top3000"]["coverage_pct"] - 83.47) < 1e-6
        and abs(cq["usage_coverage"]["top5000"]["coverage_pct"] - 55.08) < 1e-6, f"counts={cq.get('counts')}")

    h = _json("reports/v1.18/project_health_v176.json")
    add("health_v176", h.get("version") == "1.76.0" and h["lexicon"]["n_words"] == 15753
        and h["usage"]["n_notes"] == 3145 and h["usage"]["words_covered"] == 2852
        and h["passages"]["n"] == 91 and h["senses_phrases"]["n_entries"] == 4535
        and h["topics"]["rows"] == 9314 and h["topics"]["words"] == 8848
        and h["expanded_ai_sim_review"]["synthetic"] is True
        and h["expanded_ai_sim_review"]["human_review"] is False
        and h["expanded_ai_sim_review"]["sample_size"] == 800
        and h["evidence_profile"]["evidence_level"] == "synthetic_ai_assisted"
        and h["evidence_profile"]["human_reviewed"] is False
        and h["evidence_profile"]["calibrated"] is False,
        f"version={h.get('version')} stage={h.get('stage_packs')} evidence={h.get('evidence_profile', {}).get('evidence_level')}")

    ho = _json("reports/v1.18/holdout_eval_v176.json")
    sets = ho.get("sets", {})
    jc = sets.get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core", {})
    sc = sets.get("academic_holdout", {}).get("relevant_coverage", {}).get("senior_core", {})
    add("holdout_v176", ho.get("version") == "1.76.0" and ho.get("used_for_selection") is False
        and jc.get("covered") == 52 and sc.get("covered") == 101, f"junior_core={jc} senior_core={sc}")

    pq = _json("reports/v1.18/passage_quality_v176.json")
    add("passage_quality_v176", pq.get("passed") is True and pq.get("passages") == 91 and pq.get("problems") == []
        and pq.get("warnings") == [] and pq.get("lemma_known_ratio", 0) >= 0.99
        and all(v.get("n") == 13 for v in pq.get("by_band", {}).values()),
        f"passages={pq.get('passages')} known={pq.get('lemma_known_ratio')}")

    pre = _json("reports/v1.18/passage_preteach_v176.json")
    add("passage_preteach_v176", pre.get("version") == "1.76.0" and pre.get("passages") == 91
        and pre.get("tsv_rows") == 263 and pre.get("synthetic") is True and pre.get("human_review") is False
        and pre["by_band"]["G7"]["mean_preteach_types"] == 0.0, f"rows={pre.get('tsv_rows')}")

    rem = _json("reports/v1.18/content_remediation_queue_v176.json")
    add("remediation_queue_v176", rem.get("flagged_rows") == 1136 and rem.get("exported_rows") == 300
        and rem.get("priority_counts") == {"medium": 403, "low": 733}
        and rem.get("priority_counts", {}).get("high", 0) == 0, f"priority={rem.get('priority_counts')}")

    dp = _json("reports/v1.18/grade_depth_profile_v176.json")
    jcd = next((x for x in dp.get("presets", []) if x.get("preset") == "junior_core"), {})
    g4 = next((x for x in dp.get("grade_bands", []) if x.get("grade_band") == "G4"), {})
    g5 = next((x for x in dp.get("grade_bands", []) if x.get("grade_band") == "G5"), {})
    add("grade_depth_profile_v176", dp.get("version") == "1.76.0" and len(dp.get("presets", [])) == 11
        and len(dp.get("grade_bands", [])) == 7
        and jcd.get("teaching_targets") == 1568
        and jcd.get("usage_coverage_pct") == 100.0 and jcd.get("sense_coverage_pct") == 53.94
        and jcd.get("phrase_coverage_pct") == 62.06 and jcd.get("topic_coverage_pct") == 54.56
        and jcd.get("teaching_usage_coverage_pct") == 100.0 and jcd.get("teaching_sense_coverage_pct") == 60.52
        and jcd.get("teaching_phrase_coverage_pct") == 64.22
        and g4.get("teaching_sense_coverage_pct") == 8.11 and g4.get("teaching_phrase_coverage_pct") == 9.0
        and g5.get("teaching_sense_coverage_pct") == 4.93 and g5.get("teaching_phrase_coverage_pct") == 8.19,
        f"junior={jcd.get('teaching_targets')}/{jcd.get('teaching_sense_coverage_pct')}/{jcd.get('teaching_phrase_coverage_pct')} G4={g4.get('teaching_sense_coverage_pct')}")

    gap = _json("reports/v1.18/junior_gap_queue_v176.json")
    add("junior_gap_queue_v176", gap.get("version") == "1.76.0" and gap.get("preset_words") == 1800
        and gap.get("teaching_targets") == 1568 and gap.get("excluded_non_teaching") == 232
        and gap.get("gap_words") == 812 and gap.get("complete_words") == 756
        and gap.get("complete_coverage_pct") == 48.21 and gap.get("missing_usage_words") == 0
        and gap.get("missing_sense_words") == 619 and gap.get("missing_phrase_words") == 561
        and "not used" in gap.get("selection_basis", "")
        and all(x["word"] not in {"a", "he", "was", "his", "two", "three", "oh"} for x in gap.get("top_priority", []))
        and gap["grade_band_queues"]["G4"]["sensitive_excluded"] == 26
        and gap["grade_band_queues"]["G5"]["sensitive_excluded"] == 44,
        f"gap={gap.get('gap_words')} targets={gap.get('teaching_targets')}")

    prov = _json("reports/v1.18/full_content_provenance_v176.json")
    add("full_content_provenance_v176", prov.get("version") == "1.76.0" and prov.get("total_rows") == 23524
        and prov.get("unattributed_core") == 0 and prov.get("unattributed_usage") == 0
        and all(prov.get("by_layer", {}).get(k, {}).get("n") == n for k, n in
                (("core", 15753), ("usage", 3145), ("senses_phrases", 4535), ("passages", 91))),
        f"rows={prov.get('total_rows')}")

    cat = _json("reports/v1.18/cat_eval_v176.json")
    cat_c, cat_f = cat["results"]["cat"], cat["results"]["fixed"]
    add("cat_eval_honesty", cat.get("synthetic") is True and cat.get("human_data") is False
        and cat.get("real_evidence") is False and cat.get("calibration_gate_demo", {}).get("eligible") is False,
        f"synthetic={cat.get('synthetic')} gate={cat.get('calibration_gate_demo', {}).get('eligible')}")
    add("cat_eval_results", cat["design"]["n_simulees"] == 600 and cat["bank"]["n_items"] == 120
        and cat_c["n"] == 600 and abs(cat_c["rmse"] - 0.3457) < 1e-4
        and abs(cat_f["rmse"] - 0.4067) < 1e-4 and abs(cat_c["empirical_reliability"] - 0.8789) < 1e-4
        and cat["results"]["exposure"]["max_item_share"] <= 0.25 + 1e-9,
        f"cat_mean_items={cat_c['mean_items']} rmse={cat_c['rmse']} exposure={cat['results']['exposure']['max_item_share']}")

    eff = _json("reports/v1.18/efficacy_trial_sim_v176.json")
    add("efficacy_sim_honesty", eff.get("synthetic") is True and eff.get("human_data") is False
        and eff.get("real_evidence") is False and eff.get("calibration_gate_demo", {}).get("eligible") is False,
        f"synthetic={eff.get('synthetic')} gate={eff.get('calibration_gate_demo', {}).get('eligible')}")
    add("efficacy_sim_results", eff["sample"]["n_treatment"] == 120 and eff["sample"]["n_control"] == 120
        and abs(eff["primary"]["gain_diff_treatment_minus_control"] - 4.2978) < 1e-4
        and abs(eff["primary"]["cohen_d_gain"] - 0.8104) < 1e-4
        and abs(eff["retention"]["retention_gain_diff"] - 2.7716) < 1e-4
        and eff.get("real_data_guard_check", {}).get("ok") is False,
        f"gain_diff={eff['primary']['gain_diff_treatment_minus_control']} guard={eff.get('real_data_guard_check', {}).get('ok')}")

    panel = _json("reports/v1.18/ai_expert_panel_v176.json")
    add("ai_expert_panel_honesty", panel.get("version") == "1.76.0" and panel.get("synthetic") is True
        and panel.get("human_review") is False and len(panel.get("experts", [])) == 5
        and panel.get("overall", {}).get("readiness_stage") == "research_prototype_pre_pilot"
        and panel.get("overall", {}).get("overall_score_1_to_5") == 4.0,
        f"experts={len(panel.get('experts', []))} stage={panel.get('overall', {}).get('readiness_stage')}")

    rs = _json("reports/v1.18/registration_stats_v176.json")
    da = rs.get("data_assets", {})
    add("registration_stats_v176", rs.get("version") == "1.76.0" and rs.get("submitted") is False
        and da.get("lexicon_rows") == 15753 and da.get("core_content_rows") == 15753
        and da.get("usage_rows") == 3145 and da.get("senses_phrases_rows") == 4535
        and da.get("word_topics_rows") == 9314 and da.get("passages") == 91 and da.get("semantic_gold_rows") == 80,
        f"assets={da}")

    ws = _tsv("reports/v1.18/human_review_worksheet_v176.tsv")
    score_cols = ("human_accuracy_1_5", "human_naturalness_1_5", "human_age_fit_1_5", "human_translation_1_5")
    add("human_review_worksheet_blank", len(ws) == 800
        and all(not (r.get(c) or "").strip() for r in ws for c in (*score_cols, "human_rater_id", "human_comment")),
        f"rows={len(ws)}")

    kit = _json("reports/v1.18/human_review_kit_v176.json")
    add("human_review_kit_meta", kit.get("version") == "1.76.0" and kit.get("rows") == 800 and kit.get("synthetic") is False,
        f"rows={kit.get('rows')}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core)
        and len({r["example_zh"] for r in core}) == 15753, f"rows={len(core)}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv_synced", len(usage) == 3145 and all((r.get("example_zh") or "").strip() for r in usage)
        and data_usage == pkg_usage, f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 4535 and all((r.get("example_zh") or "").strip() for r in sp)
        and len({r["example_zh"] for r in sp}) == 4535, f"rows={len(sp)}")

    manifest = _json("dist_data/cijie-1.76.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v176", manifest.get("lexicon_version") == "1.76.0" and counts.get("usage_notes") == 3145
        and counts.get("core_content") == 15753 and counts.get("word_topics") == 9314
        and counts.get("senses_phrases") == 4535
        and manifest.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
        f"counts={counts} evidence={manifest.get('evidence_profile', {}).get('evidence_level')}")
    st = _json("dist_data/cijie-1.76.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v176", st.get("version") == "1.76.0" and totals.get("rows") == 31100
        and totals.get("with_core") == totals.get("rows") and totals.get("with_sense") == 11082
        and totals.get("with_phrase") == 12794 and totals.get("with_usage") == 23128
        and st.get("evidence_profile", {}).get("calibrated") is False, f"totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.76.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.76.0", "3,145", "2,852", "4,535", "9,314", "8,848",
                                                "91 篇", "example_zh", "synthetic=true / human_review=false", "23,524")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.76.0" in text and "1.69.0" not in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.76.0"' in py, "pyproject 1.76.0")

    sp_dir = ROOT / "src" / "cijie"
    ok_src = True
    detail_src = []
    import importlib
    for fn, want in (("senses_phrases_v176_a.py", 20), ("senses_phrases_v176_b.py", 20)):
        fp = sp_dir / fn
        txt = fp.read_text(encoding="utf-8") if fp.exists() else ""
        mod = importlib.import_module("cijie." + fn[:-3]) if fp.exists() else None
        words_ab = {r[0] for r in mod.SENSE_RAW} | {r[5] for r in mod.PHRASE_RAW} if mod else set()
        n_words = len(words_ab)
        detail_src.append(f"{fn}:words={n_words}")
        ok_src = ok_src and fp.exists() and len(txt) > 2000 and n_words >= want
    agg = (sp_dir / "senses_phrases_v176.py").read_text(encoding="utf-8")
    ok_src = ok_src and "senses_phrases_v176_a" in agg and "senses_phrases_v176_b" in agg
    add("sources_v176", ok_src, ", ".join(detail_src))

    from cijie.evidence import evidence_profile
    ev = evidence_profile()
    add("evidence_profile_guardrails", ev.get("evidence_level") == "synthetic_ai_assisted"
        and ev.get("human_reviewed") is False and ev.get("real_student_data") is False
        and ev.get("calibrated") is False and ev.get("calibration_gate_eligible") is False
        and any("官方课标" in x for x in ev.get("forbidden_claims", [])),
        f"level={ev.get('evidence_level')} gate={ev.get('calibration_gate_eligible')}")
    from cijie.sdk import lookup_word
    lk = lookup_word("together") or {}
    add("sdk_evidence_fields", lk.get("evidence_level") == "synthetic_ai_assisted"
        and lk.get("human_reviewed") is False and lk.get("calibrated") is False,
        f"evidence_level={lk.get('evidence_level')}")

    from cijie import TEACHER_PACK_SCHEMA, export_teacher_pack
    add("teacher_pack_export", bool(TEACHER_PACK_SCHEMA) and callable(export_teacher_pack), str(TEACHER_PACK_SCHEMA)[:60])
    tp = _json("reports/v1.18/teacher_pack_review_v176.json")
    add("teacher_pack_review_v176", tp.get("version") == "1.76.0" and tp.get("checks_ok") is True
        and tp.get("synthetic") is True and tp.get("human_review") is False and tp.get("real_classroom_trial") is False
        and len(tp.get("packs", [])) == 2 and all(len(p.get("files", [])) == 7 and p.get("print_pack_bytes", 0) > 5000 for p in tp.get("packs", [])),
        f"checks_ok={tp.get('checks_ok')} packs={len(tp.get('packs', []))}")

    ip = _json("reports/v1.18/ip_asset_manifest_v176.json")
    ip_rows = _tsv("reports/v1.18/ip_asset_manifest_v176.tsv")
    add("ip_manifest_v176", ip.get("files") == len(ip_rows) and len(ip_rows) > 900
        and len(ip.get("combined_sha256", "")) == 64 and ip.get("version") == "1.76.0",
        f"files={ip.get('files')} rows={len(ip_rows)} sha={ip.get('combined_sha256','')[:12]}…")

    pg = _json("reports/v1.18/preset_gap_queues_v176.json")
    add("preset_gap_queues_v176", pg.get("version") == "1.76.0" and len(pg.get("presets", {})) == 11
        and pg["presets"]["junior_core"]["gap_words"] == 812 and pg["presets"]["senior_core"]["gap_words"] == 2385
        and pg["presets"]["senior_basic"]["gap_words"] == 1897 and pg["presets"]["cet6_core"]["gap_words"] == 4872
        and pg["presets"]["junior_core"]["teaching_targets"] == 1568
        and len(_tsv("reports/v1.18/preset_gap_queues_v176.tsv")) == sum(v["gap_words"] for v in pg["presets"].values()),
        f"presets={len(pg.get('presets', {}))} rows={len(_tsv('reports/v1.18/preset_gap_queues_v176.tsv'))}")

    wk = _json("reports/v1.18/teacher_workflow_walkthrough_v176.json")
    add("teacher_workflow_walkthrough_v176", wk.get("version") == "1.76.0" and wk.get("checks_ok") is True
        and wk.get("synthetic") is True and wk.get("human_review") is False and wk.get("real_classroom_trial") is False
        and len(wk.get("packs", [])) == 2 and wk.get("cat_flows") and all(c.get("completed") for c in wk.get("cat_flows", [])),
        f"checks_ok={wk.get('checks_ok')} packs={len(wk.get('packs', []))}")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)