"""v1.70 文档、数据、报告与产物一致性检查。"""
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
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_70_0", ver == "1.70.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.70 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "2,805", "2,561", "9,314", "8,848", "3,295", "91 篇", "263 行",
              "95.00%", "80.50%", "50.76%", "4.9865", "18.185", "0.3457", "4.2978",
              "21,944", "1,411", "65.0%", "calibration_gate", "synthetic=true / human_review=false",
              "不是官方课标", "没有真实学生数据", "docs/UPGRADE_NOTES_v1.70.md", "tests/test_v70.py"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v170_current_block", bool(cur_lines) and not miss and "？%" not in cur,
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
        "docs/UPGRADE_NOTES_v1.70.md": ["1.70.0", "2,805", "2,561", "95.00%", "80.50%", "50.76%",
                                        "21,944", "4.9865", "18.185", "0.3457", "4.2978", "calibration_gate",
                                        "teacher-pack", "synthetic", "不能替代真人", "绝对零法律风险"],
        "docs/CONTENT_REVIEW_TRAIL_v1.70.md": ["21,944", "500 条", "4.9865", "synthetic=true", "human_review=false",
                                                "不是真人教师审校", "尚无任何真人填写数据"],
        "docs/COMPLIANCE_AND_CONTENT_v1.70.md": ["不是法律意见", "AI 辅助", "IPA", "软件著作权", "商标",
                                                 "未提交", "未检索", "不构成“绝对零风险”保证"],
        "docs/HUMAN_REVIEW_KIT_v1.70.md": ["500 行", "尚无任何真人填写数据", "盲评", "analyze_human_review_v170.py"],
        "docs/CONTENT_QUALITY_v1.70.md": ["1.70", "2,805", "2,561", "95.00%", "80.50%", "50.76%", "91 篇", "0.9958"],
        "docs/PROJECT_HEALTH_v1.70.md": ["1.70", "2,805", "3,295", "9,314", "91", "65.0%", "7993", "20572", "21,944"],
        "docs/PROVENANCE_v1.70.md": ["v1.70", "2,805", "2,561", "91 篇", "21,944", "human_review=false",
                                     "不构成法律意见", "synthetic=true"],
        "docs/PILOT_PROTOCOL_v1.70.md": ["待实施模板", "伦理", "监护人", "预注册", "尚未开展"],
        "docs/CALIBRATION_POLICY_v1.70.md": ["eligible=false", "真实", "人工审校", "禁止", "回滚", "尚无任何"],
        "docs/AI_EXPERT_PANEL_REVIEW_v1.70.md": ["synthetic=true", "human_review=false", "research_prototype_pre_pilot", "4.0"],
        "docs/GRADE_DEPTH_PROFILE_v1.70.md": ["junior_core", "87.56", "38.11", "34.94", "54.56"],
        "docs/legal/PILOT_CONSENT_TEMPLATES_v1.70.md": ["不是法律意见", "监护人", "assent", "未用于任何真人采集"],
        "docs/legal/REGISTRATION_MATERIALS_v1.70.md": ["未提交", "软件著作权", "商标", "时间戳", "AI 辅助"],
        "docs/legal/IP_COMPLIANCE_PACK_v1.70.md": ["不是法律意见", "律师", "软著", "商标", "未完成", "21,944"],
        "docs/legal/LAWYER_REVIEW_BRIEF_v1.70.md": ["可版权性", "商标", "未成年人", "AI 辅助", "500 条", "2,805"],
        "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.70.md": ["synthetic=true", "human_review=false",
                                                                   "AI 辅助", "不是作者身份", "法律结论", "21,944"],
        "CHANGELOG.md": ["## [1.70.0] — 2026-12-27", "2,805", "2,561", "91 篇", "21,944", "18.185", "calibration_gate"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = _json("reports/v1.18/quality_audit_v170.json")
    add("quality_audit_v170", q.get("version") == "1.70.0" and q.get("passed") is True,
        f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["entries"] == 15753 and cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0
        and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0, f"failed={cl['checks_failed']}")
    add("audit_usage", ul["notes"] == 2805 and ul["words_covered"] == 2561 and ul["with_example_zh"] == 2805
        and ul["checks_failed"] == 0 and ul["duplicate_examples_n"] == 0, f"notes={ul['notes']} words={ul['words_covered']}")
    add("audit_senses_phrases", sl["entries"] == 3295 and sl["with_example_zh"] == 3295 and sl["unique_zh"] == 3295
        and sl["checks_failed"] == 0, f"entries={sl['entries']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False,
        q["provenance"]["translator"][:60])

    rv = _json("reports/v1.18/ai_human_sim_review_v170.json")
    add("sim_review_500", rv.get("sample_size") == 500 and rv.get("synthetic") is True and rv.get("human_review") is False
        and rv.get("below_4_count") == 0 and rv.get("pass_rate_ge4") == 1.0
        and abs(rv.get("overall_mean", 0) - 4.9865) < 1e-6 and rv["by_type"]["passage"]["n"] == 91
        and abs(rv.get("exact_cell_agreement", 0) - 0.991) < 1e-6,
        f"n={rv.get('sample_size')} mean={rv.get('overall_mean')}")

    trail = _json("reports/v1.18/content_review_summary_v170.json")
    add("review_trail_summary", trail.get("total_items") == 21944 and trail.get("verdicts") == {"pass_rubric": 21944}
        and trail.get("synthetic") is True and trail.get("human_review") is False
        and trail.get("reviewer_type") == "ai_simulated_teacher", f"total={trail.get('total_items')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v170.tsv")
    add("review_trail_ledger", len(ledger) == 21944
        and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger),
        f"rows={len(ledger)}")

    cq = _json("reports/v1.18/content_quality_v170.json")
    add("content_quality_v170", cq.get("version") == "1.70.0"
        and cq["counts"] == {"lexicon": 15753, "core": 15753, "usage": 2805, "usage_words": 2561,
                             "senses": 1452, "phrases": 1843, "passages": 91}
        and abs(cq["usage_coverage"]["top2000"]["coverage_pct"] - 95.00) < 1e-6
        and abs(cq["usage_coverage"]["top3000"]["coverage_pct"] - 80.50) < 1e-6
        and abs(cq["usage_coverage"]["top5000"]["coverage_pct"] - 50.76) < 1e-6, f"counts={cq.get('counts')}")

    h = _json("reports/v1.18/project_health_v170.json")
    add("health_v170", h.get("version") == "1.70.0" and h["lexicon"]["n_words"] == 15753
        and h["usage"]["n_notes"] == 2805 and h["usage"]["words_covered"] == 2561
        and h["passages"]["n"] == 91 and h["senses_phrases"]["n_entries"] == 3295
        and h["topics"]["rows"] == 9314 and h["topics"]["words"] == 8848
        and h["stage_packs"].get("with_usage") == 20572
        and h["expanded_ai_sim_review_500"]["synthetic"] is True
        and h["expanded_ai_sim_review_500"]["human_review"] is False,
        f"version={h.get('version')} stage={h.get('stage_packs')}")

    ho = _json("reports/v1.18/holdout_eval_v170.json")
    sets = ho.get("sets", {})
    jc = sets.get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core", {})
    sc = sets.get("academic_holdout", {}).get("relevant_coverage", {}).get("senior_core", {})
    add("holdout_v170", ho.get("version") == "1.70.0" and ho.get("used_for_selection") is False
        and jc.get("covered") == 52 and sc.get("covered") == 101, f"junior_core={jc} senior_core={sc}")

    pq = _json("reports/v1.18/passage_quality_v170.json")
    add("passage_quality_v170", pq.get("passed") is True and pq.get("passages") == 91 and pq.get("problems") == []
        and pq.get("warnings") == [] and pq.get("lemma_known_ratio", 0) >= 0.99
        and all(v.get("n") == 13 for v in pq.get("by_band", {}).values()),
        f"passages={pq.get('passages')} known={pq.get('lemma_known_ratio')}")

    pre = _json("reports/v1.18/passage_preteach_v170.json")
    add("passage_preteach_v170", pre.get("version") == "1.70.0" and pre.get("passages") == 91
        and pre.get("tsv_rows") == 263 and pre.get("synthetic") is True and pre.get("human_review") is False
        and pre["by_band"]["G7"]["mean_preteach_types"] == 0.0, f"rows={pre.get('tsv_rows')}")

    rem = _json("reports/v1.18/content_remediation_queue_v170.json")
    add("remediation_queue_v170", rem.get("flagged_rows") == 1136 and rem.get("exported_rows") == 300
        and rem.get("priority_counts") == {"medium": 403, "low": 733}
        and rem.get("priority_counts", {}).get("high", 0) == 0, f"priority={rem.get('priority_counts')}")

    dp = _json("reports/v1.18/grade_depth_profile_v170.json")
    jcd = next((x for x in dp.get("presets", []) if x.get("preset") == "junior_core"), {})
    add("grade_depth_profile_v170", dp.get("version") == "1.70.0" and len(dp.get("presets", [])) == 11
        and jcd.get("usage_coverage_pct") == 87.56 and jcd.get("sense_coverage_pct") == 38.11
        and jcd.get("phrase_coverage_pct") == 34.94 and jcd.get("topic_coverage_pct") == 54.56, f"junior={jcd}")

    gap = _json("reports/v1.18/junior_gap_queue_v170.json")
    add("junior_gap_queue_v170", gap.get("version") == "1.70.0" and gap.get("preset_words") == 1800
        and gap.get("gap_words") == 1411 and gap.get("complete_words") == 389
        and gap.get("complete_coverage_pct") == 21.61 and gap.get("missing_usage_words") == 224
        and gap.get("missing_sense_words") == 1114 and gap.get("missing_phrase_words") == 1171
        and "not used" in gap.get("selection_basis", ""), f"gap={gap.get('gap_words')}")

    prov = _json("reports/v1.18/full_content_provenance_v170.json")
    add("full_content_provenance_v170", prov.get("version") == "1.70.0" and prov.get("total_rows") == 21944
        and prov.get("unattributed_core") == 0 and prov.get("unattributed_usage") == 0
        and all(prov.get("by_layer", {}).get(k, {}).get("n") == n for k, n in
                (("core", 15753), ("usage", 2805), ("senses_phrases", 3295), ("passages", 91))),
        f"rows={prov.get('total_rows')}")

    cat = _json("reports/v1.18/cat_eval_v170.json")
    cat_c, cat_f = cat["results"]["cat"], cat["results"]["fixed"]
    add("cat_eval_honesty", cat.get("synthetic") is True and cat.get("human_data") is False
        and cat.get("real_evidence") is False and cat.get("calibration_gate_demo", {}).get("eligible") is False,
        f"synthetic={cat.get('synthetic')} gate={cat.get('calibration_gate_demo', {}).get('eligible')}")
    add("cat_eval_results", cat["design"]["n_simulees"] == 600 and cat["bank"]["n_items"] == 120
        and cat_c["n"] == 600 and abs(cat_c["rmse"] - 0.3457) < 1e-4
        and abs(cat_f["rmse"] - 0.4067) < 1e-4 and abs(cat_c["empirical_reliability"] - 0.8789) < 1e-4
        and cat["results"]["exposure"]["max_item_share"] <= 0.25 + 1e-9,
        f"cat_mean_items={cat_c['mean_items']} rmse={cat_c['rmse']} exposure={cat['results']['exposure']['max_item_share']}")

    eff = _json("reports/v1.18/efficacy_trial_sim_v170.json")
    add("efficacy_sim_honesty", eff.get("synthetic") is True and eff.get("human_data") is False
        and eff.get("real_evidence") is False and eff.get("calibration_gate_demo", {}).get("eligible") is False,
        f"synthetic={eff.get('synthetic')} gate={eff.get('calibration_gate_demo', {}).get('eligible')}")
    add("efficacy_sim_results", eff["sample"]["n_treatment"] == 120 and eff["sample"]["n_control"] == 120
        and abs(eff["primary"]["gain_diff_treatment_minus_control"] - 4.2978) < 1e-4
        and abs(eff["primary"]["cohen_d_gain"] - 0.8104) < 1e-4
        and abs(eff["retention"]["retention_gain_diff"] - 2.7716) < 1e-4
        and eff.get("real_data_guard_check", {}).get("ok") is False,
        f"gain_diff={eff['primary']['gain_diff_treatment_minus_control']} guard={eff.get('real_data_guard_check', {}).get('ok')}")

    panel = _json("reports/v1.18/ai_expert_panel_v170.json")
    add("ai_expert_panel_honesty", panel.get("version") == "1.70.0" and panel.get("synthetic") is True
        and panel.get("human_review") is False and len(panel.get("experts", [])) == 5
        and panel.get("overall", {}).get("readiness_stage") == "research_prototype_pre_pilot"
        and panel.get("overall", {}).get("overall_score_1_to_5") == 4.0,
        f"experts={len(panel.get('experts', []))} stage={panel.get('overall', {}).get('readiness_stage')}")

    rs = _json("reports/v1.18/registration_stats_v170.json")
    da = rs.get("data_assets", {})
    add("registration_stats_v170", rs.get("version") == "1.70.0" and rs.get("submitted") is False
        and da.get("lexicon_rows") == 15753 and da.get("core_content_rows") == 15753
        and da.get("usage_rows") == 2805 and da.get("senses_phrases_rows") == 3295
        and da.get("word_topics_rows") == 9314 and da.get("passages") == 91 and da.get("semantic_gold_rows") == 80,
        f"assets={da}")

    ws = _tsv("reports/v1.18/human_review_worksheet_v170.tsv")
    score_cols = ("human_accuracy_1_5", "human_naturalness_1_5", "human_age_fit_1_5", "human_translation_1_5")
    add("human_review_worksheet_blank", len(ws) == 500
        and all(not (r.get(c) or "").strip() for r in ws for c in (*score_cols, "human_rater_id", "human_comment")),
        f"rows={len(ws)}")

    kit = _json("reports/v1.18/human_review_kit_v170.json")
    add("human_review_kit_meta", kit.get("version") == "1.70.0" and kit.get("rows") == 500 and kit.get("synthetic") is False,
        f"rows={kit.get('rows')}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core)
        and len({r["example_zh"] for r in core}) == 15753, f"rows={len(core)}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv_synced", len(usage) == 2805 and all((r.get("example_zh") or "").strip() for r in usage)
        and data_usage == pkg_usage, f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 3295 and all((r.get("example_zh") or "").strip() for r in sp)
        and len({r["example_zh"] for r in sp}) == 3295, f"rows={len(sp)}")

    manifest = _json("dist_data/cijie-1.70.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v170", manifest.get("lexicon_version") == "1.70.0" and counts.get("usage_notes") == 2805
        and counts.get("core_content") == 15753 and counts.get("word_topics") == 9314
        and counts.get("senses_phrases") == 3295, f"counts={counts}")
    st = _json("dist_data/cijie-1.70.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v170", st.get("version") == "1.70.0" and totals.get("rows") == 31100
        and totals.get("with_core") == totals.get("rows") and totals.get("with_sense") == 7993
        and totals.get("with_phrase") == 5828 and totals.get("with_usage") == 20572, f"totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.70.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.70.0", "2,805", "2,561", "3,295", "9,314", "8,848",
                                                "91 篇", "example_zh", "synthetic=true / human_review=false", "21,944",
                                                "20,572")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.70.0" in text and "1.69.0" not in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.70.0"' in py, "pyproject 1.70.0")

    src = ROOT / "sources" / "v1.70"
    ok_src = True
    detail_src = []
    for fn in ("usage_new_01.txt", "usage_new_02.txt"):
        fp = src / fn
        lines = [x for x in fp.read_text(encoding="utf-8").splitlines() if x.strip()] if fp.exists() else []
        detail_src.append(f"{fn}={len(lines)}")
        ok_src = ok_src and len(lines) == 80 and all(len(x.split("|")) == 8 for x in lines)
    ok_src = ok_src and all((src / f).exists() for f in ("review_sample.json", "review_rater_a.json", "review_rater_b.json"))
    add("sources_v170", ok_src, ", ".join(detail_src))

    from cijie import TEACHER_PACK_SCHEMA, export_teacher_pack
    add("teacher_pack_export", bool(TEACHER_PACK_SCHEMA) and callable(export_teacher_pack), str(TEACHER_PACK_SCHEMA)[:60])

    ip = _json("reports/v1.18/ip_asset_manifest_v170.json")
    ip_rows = _tsv("reports/v1.18/ip_asset_manifest_v170.tsv")
    add("ip_manifest_v170", ip.get("files") == len(ip_rows) and len(ip_rows) > 900
        and len(ip.get("combined_sha256", "")) == 64 and ip.get("version") == "1.70.0",
        f"files={ip.get('files')} rows={len(ip_rows)} sha={ip.get('combined_sha256','')[:12]}…")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)
