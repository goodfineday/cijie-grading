"""v1.68 文档、数据、报告与产物一致性检查。"""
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
    add("version_is_1_68_0", ver == "1.68.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.68 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "2,581", "2,337", "3,295", "91 篇", "93.55%", "73.87%", "46.28%", "500 条", "4.9825", "1,000", "120 题", "α=0.94", "0.9607", "0.9929", "calibration_gate", "21,720", "65.0%", "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据", "docs/UPGRADE_NOTES_v1.68.md", "tests/test_v68.py"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v168_current_block", bool(cur_lines) and not miss, "missing: " + ", ".join(miss) if miss else "ok")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险", "已完全确权", "初中覆盖 100%", "完全自有全部音标", "真实学生数据已验证", "真人双语审校已完成"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.68.md": ["1.68.0", "2,581", "2,337", "91 篇", "500 条", "4.9825", "1,000", "120 题", "0.9929", "0.9607", "calibration_gate", "synthetic_demo", "不能替代真人", "不宣称绝对零法律风险"],
        "docs/CONTENT_REVIEW_TRAIL_v1.68.md": ["21,720", "500 条", "4.9825", "synthetic=true", "human_review=false", "不是真人教师审校", "尚未有真人填写"],
        "docs/COMPLIANCE_AND_CONTENT_v1.68.md": ["不是法律意见", "AI 辅助", "IPA", "软件著作权", "商标", "尚未完成/未提交", "synthetic_demo", "不构成“绝对零风险”保证"],
        "docs/HUMAN_REVIEW_KIT_v1.68.md": ["500 行", "尚无任何真人填写数据", "不看", "analyze_human_review_v168.py"],
        "docs/CONTENT_QUALITY_v1.68.md": ["1.68", "2,581", "2,337", "93.55%", "73.87%", "46.28%", "91 篇", "99.58%"],
        "docs/PROJECT_HEALTH_v1.68.md": ["1.68", "2,581", "3,295", "9,166", "91", "65.0%", "7993", "19302"],
        "docs/PROVENANCE_v1.68.md": ["v1.68", "2,581", "2,337", "91 篇", "human_review=false", "不构成法律意见", "synthetic_demo"],
        "docs/PILOT_PROTOCOL_v1.68.md": ["待实施模板", "伦理", "监护人", "预注册", "尚未"],
        "docs/CALIBRATION_POLICY_v1.68.md": ["eligible=false", "real / human / field", "禁止", "回滚", "尚无任何"],
        "docs/legal/PILOT_CONSENT_TEMPLATES_v1.68.md": ["不是法律意见", "监护人", "assent", "未用于任何真人采集"],
        "docs/legal/REGISTRATION_MATERIALS_v1.68.md": ["未提交", "软件著作权", "商标", "时间戳", "AI 辅助"],
        "docs/legal/IP_COMPLIANCE_PACK_v1.68.md": ["不是法律意见", "律师", "软著", "商标", "未完成"],
        "docs/legal/LAWYER_REVIEW_BRIEF_v1.68.md": ["可版权性", "商标", "未成年人", "AI 辅助", "500 条"],
        "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.68.md": ["synthetic=true", "human_review=false", "AI 辅助", "不是作者身份的法律结论"],
        "CHANGELOG.md": ["## [1.68.0] — 2026-12-26", "2,581", "2,337", "91 篇", "21,720", "1,000×120", "calibration_gate"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = _json("reports/v1.18/quality_audit_v168.json")
    add("quality_audit_v168", q.get("version") == "1.68.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["entries"] == 15753 and cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0 and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0, f"failed={cl['checks_failed']}")
    add("audit_usage", ul["notes"] == 2581 and ul["words_covered"] == 2337 and ul["with_example_zh"] == 2581 and ul["checks_failed"] == 0 and ul["duplicate_examples_n"] == 0, f"notes={ul['notes']} words={ul['words_covered']} failed={ul['checks_failed']}")
    add("audit_senses_phrases", sl["entries"] == 3295 and sl["with_example_zh"] == 3295 and sl["unique_zh"] == 3295 and sl["checks_failed"] == 0, f"entries={sl['entries']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False, q["provenance"]["translator"][:60])

    rv = _json("reports/v1.18/ai_human_sim_review_v168.json")
    add("sim_review_500", rv.get("sample_size") == 500 and rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("below_4_count") == 0 and rv.get("pass_rate_ge4") == 1.0 and abs(rv.get("overall_mean", 0) - 4.9825) < 1e-6 and rv["by_type"]["passage"]["n"] == 91, f"n={rv.get('sample_size')} mean={rv.get('overall_mean')}")

    trail = _json("reports/v1.18/content_review_summary_v168.json")
    add("review_trail_summary", trail.get("total_items") == 21720 and trail.get("verdicts") == {"pass_rubric": 21720} and trail.get("synthetic") is True and trail.get("human_review") is False and trail.get("reviewer_type") == "ai_simulated_teacher", f"total={trail.get('total_items')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v168.tsv")
    add("review_trail_ledger", len(ledger) == 21720 and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger), f"rows={len(ledger)}")

    cq = _json("reports/v1.18/content_quality_v168.json")
    add("content_quality_v168", cq.get("version") == "1.68.0" and cq["counts"] == {"lexicon": 15753, "core": 15753, "usage": 2581, "usage_words": 2337, "senses": 1452, "phrases": 1843, "passages": 91}
        and abs(cq["usage_coverage"]["top2000"]["coverage_pct"] - 93.55) < 1e-6 and abs(cq["usage_coverage"]["top3000"]["coverage_pct"] - 73.87) < 1e-6 and abs(cq["usage_coverage"]["top5000"]["coverage_pct"] - 46.28) < 1e-6, f"counts={cq.get('counts')}")

    h = _json("reports/v1.18/project_health_v168.json")
    add("health_v168", h.get("version") == "1.68.0" and h["lexicon"]["n_words"] == 15753 and h["usage"]["n_notes"] == 2581 and h["usage"]["words_covered"] == 2337 and h["passages"]["n"] == 91 and h["senses_phrases"]["n_entries"] == 3295 and h["stage_packs"].get("with_usage") == 19302 and h["expanded_ai_sim_review_500"]["synthetic"] is True and h["expanded_ai_sim_review_500"]["human_review"] is False, f"version={h.get('version')} stage={h.get('stage_packs')}")

    ho = _json("reports/v1.18/holdout_eval_v168.json")
    sets = ho.get("sets", {})
    jc = sets.get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core", {})
    sc = sets.get("academic_holdout", {}).get("relevant_coverage", {}).get("senior_core", {})
    add("holdout_v168", ho.get("version") == "1.68.0" and ho.get("used_for_selection") is False and jc.get("covered") == 52 and sc.get("covered") == 101, f"junior_core={jc} senior_core={sc}")

    pq = _json("reports/v1.18/passage_quality_v168.json")
    add("passage_quality_v168", pq.get("passed") is True and pq.get("passages") == 91 and pq.get("problems") == [] and pq.get("warnings") == [] and pq.get("lemma_known_ratio", 0) >= 0.99 and all(v.get("n") == 13 for v in pq.get("by_band", {}).values()), f"passages={pq.get('passages')} known={pq.get('lemma_known_ratio')}")

    vs = _json("reports/v1.18/validity_stress_v168.json")
    add("validity_stress_honesty", vs.get("version") == "1.68.0" and vs.get("data_origin") == "synthetic_demo" and vs.get("synthetic") is True and vs.get("human_data") is False and vs.get("real_evidence") is False, f"origin={vs.get('data_origin')}")
    d = vs["design"]
    add("validity_stress_design", d.get("n_persons") == 1000 and d.get("n_items") == 120 and d.get("n_responses_planned") == 120000 and d.get("injected_dif_shift_logit_group_B") == 1.0, f"persons={d.get('n_persons')} items={d.get('n_items')}")
    add("validity_stress_2pl", vs["irt_2pl"].get("converged") is True and vs["irt_2pl"].get("iterations") == 30 and abs(vs["irt_2pl"]["recovery"]["difficulty_spearman"] - 0.9929) < 1e-4 and abs(vs["irt_2pl"]["recovery"]["discrimination_spearman"] - 0.8957) < 1e-4 and abs(vs["irt_2pl"]["marginal_reliability"]["marginal_reliability"] - 0.9607) < 1e-4 and vs["irt_2pl"].get("misfit_items_count") == 0, f"conv={vs['irt_2pl'].get('converged')} recovery={vs['irt_2pl'].get('recovery')}")
    add("validity_stress_reliability_dif", abs(vs["reliability"]["cronbach_alpha_complete_cases"] - 0.94) < 1e-6 and vs["dif"].get("flagged_count") == 4 and vs["dif"].get("true_positive_count") == 4 and vs["dif"].get("false_positive_count") == 0, f"alpha={vs['reliability']} dif={vs['dif'].get('flagged_count')}/{vs['dif'].get('true_positive_count')}/{vs['dif'].get('false_positive_count')}")
    gate = vs["calibration_gate_demo"]
    add("calibration_gate_refuses_synthetic", gate.get("eligible") is False and {"data_origin_not_real", "ethics_not_approved", "guardian_consent_missing", "human_review_missing", "analysis_not_pre_registered"} <= set(gate.get("reasons", [])), f"eligible={gate.get('eligible')} reasons={gate.get('reasons')}")

    rs = _json("reports/v1.18/registration_stats_v168.json")
    da = rs.get("data_assets", {})
    add("registration_stats_v168", rs.get("version") == "1.68.0" and rs.get("submitted") is False and da.get("lexicon_rows") == 15753 and da.get("core_content_rows") == 15753 and da.get("usage_rows") == 2581 and da.get("senses_phrases_rows") == 3295 and da.get("word_topics_rows") == 9166 and da.get("passages") == 91 and da.get("semantic_gold_rows") == 80, f"assets={da}")

    ws = _tsv("reports/v1.18/human_review_worksheet_v168.tsv")
    score_cols = ("human_accuracy_1_5", "human_naturalness_1_5", "human_age_fit_1_5", "human_translation_1_5")
    add("human_review_worksheet_blank", len(ws) == 500 and all(not (r.get(c) or "").strip() for r in ws for c in (*score_cols, "human_rater_id", "human_comment")), f"rows={len(ws)}")

    kit = _json("reports/v1.18/human_review_kit_v168.json")
    add("human_review_kit_meta", kit.get("version") == "1.68.0" and kit.get("rows") == 500 and kit.get("synthetic") is False, f"rows={kit.get('rows')}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core) and len({r["example_zh"] for r in core}) == 15753, f"rows={len(core)}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv_synced", len(usage) == 2581 and all((r.get("example_zh") or "").strip() for r in usage) and data_usage == pkg_usage, f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 3295 and all((r.get("example_zh") or "").strip() for r in sp) and len({r["example_zh"] for r in sp}) == 3295, f"rows={len(sp)}")

    manifest = _json("dist_data/cijie-1.68.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v168", manifest.get("lexicon_version") == "1.68.0" and counts.get("usage_notes") == 2581 and counts.get("core_content") == 15753 and counts.get("word_topics") == 9166 and counts.get("senses_phrases") == 3295, f"counts={counts}")
    st = _json("dist_data/cijie-1.68.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v168", st.get("version") == "1.68.0" and totals.get("rows") == 31100 and totals.get("with_core") == totals.get("rows") and totals.get("with_sense") == 7993 and totals.get("with_phrase") == 5828 and totals.get("with_usage") == 19302, f"totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.68.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.68.0", "2,581", "2,337", "3,295", "9,166", "91 篇", "example_zh", "synthetic=true / human_review=false")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.68.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.68.0"' in py, "pyproject 1.68.0")

    src = ROOT / "sources" / "v1.68"
    usage_file = src / "usage_new_01.txt"
    lines = [x for x in usage_file.read_text(encoding="utf-8").splitlines() if x.strip()] if usage_file.exists() else []
    add("sources_v168", len(lines) == 54 and all(len(x.split("|")) == 8 for x in lines) and all((src / f).exists() for f in ("review_sample.json", "review_rater_a.json", "review_rater_b.json")), f"usage_lines={len(lines)}")

    ip = _json("reports/v1.18/ip_asset_manifest_v168.json")
    ip_rows = _tsv("reports/v1.18/ip_asset_manifest_v168.tsv")
    add("ip_manifest_v168", ip.get("files") == len(ip_rows) and len(ip_rows) > 900 and len(ip.get("combined_sha256", "")) == 64 and ip.get("version") == "1.68.0", f"files={ip.get('files')} rows={len(ip_rows)} sha={ip.get('combined_sha256','')[:12]}…")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)