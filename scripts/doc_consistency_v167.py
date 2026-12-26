"""v1.67 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _version() -> str:
    text = (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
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
    add("version_is_1_67_0", ver == "1.67.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.67 当前版本")]
    add("readme_v167_current_block", bool(cur_lines), "README 含 v1.67 当前版本块" if cur_lines else "README 缺 v1.67 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "15,753", "2,535", "2,303", "3,295", "1,452", "1,843", "9,166", "8,744", "55.51%",
        "92.00%", "72.77%", "45.62%", "77 篇", "99.59%", "80 条", "4.994", "99.38%", "PABAK",
        "2PL", "α=0.9384", "21,660", "65.0%", "synthetic=true / human_review=false", "不是真人",
        "不是官方课标", "没有真实学生数据", "synthetic_demo", "human_data=false", "real_evidence=false",
        "docs/UPGRADE_NOTES_v1.67.md", "reports/v1.18/RELEASE_REPORT_v1.67.0.md", "tests/test_v67.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v167_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.67 block tokens present")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险", "已完全确权", "初中覆盖 100%", "完全自有全部音标", "真实学生数据已验证"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "no overclaims in current README")

    docs = {
        "docs/UPGRADE_NOTES_v1.67.md": ["1.67.0", "2,535", "3,295", "77 篇", "80 条", "4.994", "99.38%", "PABAK", "2PL", "synthetic_demo", "不能冒充真人", "不宣称绝对零法律风险"],
        "docs/CONTENT_REVIEW_TRAIL_v1.67.md": ["21,660", "80 条", "4.994", "99.38%", "synthetic=true", "human_review=false", "不是真人审校", "不是真人数据"],
        "docs/COMPLIANCE_AND_CONTENT_v1.67.md": ["不是法律意见", "AI 辅助", "IPA", "软件著作权", "商标", "均未提交、未生效", "synthetic_demo"],
        "docs/HUMAN_REVIEW_KIT_v1.67.md": ["80 条", "尚未采集任何真人数据", "不得查看 AI 评分", "analyze_human_review_v167.py"],
        "docs/CONTENT_QUALITY_v1.67.md": ["1.67", "2535", "3295", "9166", "77 篇", "72.77%", "45.62%"],
        "docs/PROJECT_HEALTH_v1.67.md": ["1.67", "2,535", "3,295", "9,166", "77", "65.0%", "7,993", "19,071"],
        "docs/PROVENANCE_v1.67.md": ["v1.67", "2,535", "3,295", "77 篇", "human_review=false", "不宣称绝对零法律风险", "synthetic_demo"],
        "docs/legal/REGISTRATION_MATERIALS_v1.67.md": ["未提交", "软件著作权", "商标", "时间戳"],
        "docs/legal/IP_COMPLIANCE_PACK_v1.67.md": ["不构成法律意见", "律师", "软件著作权", "商标", "未提交"],
        "docs/legal/LAWYER_REVIEW_BRIEF_v1.67.md": ["可版权性", "商标", "未成年人", "AI 辅助", "80 条"],
        "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.67.md": ["synthetic=true", "human_review=false", "AI 辅助", "不构成法律意见"],
        "reports/v1.18/RELEASE_REPORT_v1.67.0.md": ["1.67.0", "21,660", "2,535", "3,295", "77 篇", "4.994", "没有真实学生数据", "65.0%", "synthetic_demo"],
        "reports/v1.18/validity_study_v167.md": ["synthetic_demo", "2PL", "DIF", "不是真人"],
        "CHANGELOG.md": ["## [1.67.0] — 2026-12-26", "2,535", "3,295", "9,166", "77 篇", "21,660", "65.0%", "synthetic_demo"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = _json("reports/v1.18/quality_audit_v167.json")
    add("quality_audit_v167", q.get("version") == "1.67.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0 and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0,
        f"zh={cl['with_example_zh']} failed={cl['checks_failed']} dup_ex={cl['duplicate_examples_n']} dup_zh={cl['duplicate_zh_n']}")
    add("audit_usage", ul["notes"] == 2535 and ul["words_covered"] == 2303 and ul["with_example_zh"] == 2535 and ul["checks_failed"] == 0,
        f"notes={ul['notes']} words={ul['words_covered']} zh={ul['with_example_zh']} failed={ul['checks_failed']}")
    add("audit_senses_phrases", sl["entries"] == 3295 and sl["with_example_zh"] == 3295 and sl["unique_zh"] == 3295 and sl["checks_failed"] == 0,
        f"entries={sl['entries']} zh={sl['with_example_zh']} unique={sl['unique_zh']} failed={sl['checks_failed']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False, f"translator={q['provenance']['translator'][:60]}")

    rv = _json("reports/v1.18/ai_simulated_review_v167.json")
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("sample_size") == 21583
        and rv.get("version") == "1.67.0" and rv["core"]["failed"] == 0 and rv["usage"]["failed"] == 0 and rv["senses_phrases"]["failed"] == 0,
        f"sample={rv.get('sample_size')} core_fail={rv['core']['failed']} usage_fail={rv['usage']['failed']} sp_fail={rv['senses_phrases']['failed']}")

    trail = _json("reports/v1.18/content_review_summary_v167.json")
    add("review_trail_summary", trail.get("total_items") == 21660 and trail.get("verdicts") == {"pass_rubric": 21660}
        and trail.get("synthetic") is True and trail.get("human_review") is False and trail.get("reviewer_type") == "ai_simulated_teacher",
        f"total={trail.get('total_items')} verdicts={trail.get('verdicts')} reviewer={trail.get('reviewer_type')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v167.tsv")
    add("review_trail_ledger", len(ledger) == 21660 and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger),
        f"rows={len(ledger)}")

    cq = _json("reports/v1.18/content_quality_v167.json")
    tcov = cq.get("usage_topn_coverage", {})
    add("content_quality_v167", cq.get("version") == "1.67.0" and cq.get("usage_notes_entries") == 2535 and cq.get("usage_notes_words") == 2303
        and abs(cq.get("usage_top2000_coverage", 0) - 0.92) < 1e-6 and tcov.get("3000", {}).get("coverage", 0) >= 0.72 and tcov.get("5000", {}).get("coverage", 0) >= 0.45
        and cq.get("topic_rows") == 9166 and cq.get("topic_words_tagged") == 8744
        and cq.get("passages_n") == 77 and cq.get("passages_with_zh") == 77 and cq.get("core_duplicate_examples") == 0
        and cq.get("senses_phrases_entries") == 3295 and cq.get("exact_duplicate_examples_all") == 0,
        f"usage={cq.get('usage_notes_entries')} top={tcov} topics={cq.get('topic_rows')} passages={cq.get('passages_n')}")

    h = _json("reports/v1.18/project_health_v167.json")
    add("health_v167", h.get("version") == "1.67.0" and h["example_translations"]["core_with_example_zh"] == 15753
        and h["example_translations"]["usage_with_example_zh"] == 2535 and h["example_translations"]["audit_passed"] is True
        and h["topics"]["n_rows"] == 9166 and h["topics"]["n_words"] == 8744 and h["senses_phrases"]["n_entries"] == 3295
        and h["stage_packs"]["with_sense"] == 7993 and h["stage_packs"]["with_phrase"] == 5828 and h["stage_packs"]["with_usage"] == 19071
        and h["validity_simulation_v167"]["human_data"] is False and h["validity_simulation_v167"]["real_evidence"] is False,
        f"version={h.get('version')} topics={h['topics']['n_rows']}/{h['topics']['n_words']} stage={h.get('stage_packs')}")

    ho = _json("reports/v1.18/holdout_eval_v167.json")
    sets = ho.get("sets", {})
    jc = sets.get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core", {})
    sc = sets.get("academic_holdout", {}).get("relevant_coverage", {}).get("senior_core", {})
    add("holdout_v167", ho.get("version") == "1.67.0" and ho.get("used_for_selection") is False and ho.get("original_probe_overlap") == {"primary_holdout": 0, "junior_holdout": 0, "academic_holdout": 0}
        and jc.get("covered") == 52 and sc.get("covered") == 101,
        f"junior_core={jc} senior_core={sc}")

    tp = _json("reports/v1.18/topic_precision_v167.json")
    gs = tp.get("gold_sample", {})
    add("topic_precision_v167", tp.get("version") == "1.67.0" and gs.get("rows") == 119 and gs.get("primary_present_accuracy") == 1.0 and gs.get("negative_specificity") == 1.0
        and gs.get("override_exact_accuracy") == 1.0 and gs.get("synthetic") is True and gs.get("human_review") is False
        and tp.get("tagged_words") == 8744 and tp.get("word_topic_rows") == 9166 and tp.get("content_words_tagged") == 8720,
        f"gold={gs.get('rows')} metrics={gs.get('primary_present_accuracy')}/{gs.get('negative_specificity')}/{gs.get('override_exact_accuracy')}")

    sa = _json("reports/v1.18/semantic_audit_v167.json")
    dr = sa.get("dual_rater", {})
    add("semantic_audit_v167", sa.get("version") == "1.67.0" and sa.get("rows") == 80 and sa.get("mean_overall") == 4.994 and sa.get("below_5_count") == 2
        and dr.get("cells") == 320 and dr.get("exact_agreement") == 0.9938 and dr.get("pabak_all_cells") == 0.9875
        and sa.get("synthetic") is True and sa.get("human_review") is False and sa.get("reviewer_type") == "ai_simulated_teacher_dual",
        f"rows={sa.get('rows')} mean={sa.get('mean_overall')} below5={sa.get('below_5_count')} exact={dr.get('exact_agreement')} pabak={dr.get('pabak_all_cells')}")

    pq = _json("reports/v1.18/passage_quality_v167.json")
    add("passage_quality_v167", pq.get("passed") is True and pq.get("passages") == 77 and pq.get("synthetic") is True
        and pq.get("lemma_known_ratio", 0) >= 0.99 and pq.get("problems") == [] and pq.get("warnings") == [],
        f"passages={pq.get('passages')} known={pq.get('lemma_known_ratio')} warnings={pq.get('warnings')}")

    vs = _json("reports/v1.18/validity_study_v167.json")
    add("validity_honesty", vs.get("version") == "1.67.0" and vs.get("data_origin") == "synthetic_demo" and vs.get("synthetic") is True
        and vs.get("human_data") is False and vs.get("real_evidence") is False,
        f"origin={vs.get('data_origin')} synthetic={vs.get('synthetic')} human_data={vs.get('human_data')} real_evidence={vs.get('real_evidence')}")
    add("validity_sample", vs["sample"].get("n_participants") == 300 and vs["sample"].get("n_items") == 100 and vs["sample"].get("n_responses") == 30000,
        f"sample={vs.get('sample')}")
    add("validity_rasch_reliability", vs["rasch"].get("converged") is True and vs["rasch"].get("active_items") == 100
        and abs(vs["rasch"].get("spearman_rasch_vs_cji", 0) - 0.9752) < 1e-4
        and abs(vs["reliability"].get("cronbach_alpha", 0) - 0.9384) < 1e-4
        and abs(vs["reliability"]["split_half"].get("spearman_brown", 0) - 0.9412) < 1e-4,
        f"rho={vs['rasch'].get('spearman_rasch_vs_cji')} alpha={vs['reliability'].get('cronbach_alpha')} sb={vs['reliability']['split_half'].get('spearman_brown')}")
    irt = vs["irt_2pl"]
    add("validity_2pl", irt.get("converged") is True and irt.get("iterations") == 23 and irt.get("model") == "2PL_MML_EM_normal_prior"
        and abs(irt["recovery_vs_simulation_truth"]["difficulty_spearman"] - 0.9771) < 1e-4
        and abs(irt["recovery_vs_simulation_truth"]["discrimination_spearman"] - 0.7828) < 1e-4
        and abs(irt["discrimination_summary"]["mean"] - 1.317) < 1e-3,
        f"conv={irt.get('converged')} iters={irt.get('iterations')} recovery={irt.get('recovery_vs_simulation_truth')}")
    dif = vs["dif"]
    sens = dif["sensitivity_check"]
    add("validity_dif", dif.get("flagged_count") == 4 and sens.get("true_positive_count") == 3 and sens.get("false_positive_count") == 1
        and sens.get("true_positive_injected_detected") == ["frost", "hope", "labor"] and sens.get("injected_shift_logit_group_B") == 1.0
        and "0.9 logit" not in sens.get("note", ""),
        f"flagged={dif.get('flagged_count')} tp={sens.get('true_positive_count')} fp={sens.get('false_positive_count')} shift={sens.get('injected_shift_logit_group_B')}")

    rs = _json("reports/v1.18/registration_stats_v167.json")
    da = rs.get("data_assets", {})
    add("registration_stats_v167", rs.get("version") == "1.67.0" and rs.get("submitted") is False and da.get("lexicon_rows") == 15753
        and da.get("core_content_rows") == 15753 and da.get("usage_rows") == 2535 and da.get("senses_phrases_rows") == 3295
        and da.get("word_topics_rows") == 9166 and da.get("passages") == 77 and da.get("semantic_gold_rows") == 80
        and rs.get("source_code", {}).get("files", 0) >= 200,
        f"submitted={rs.get('submitted')} assets={da}")

    # 真人审校工作表必须为空且未冒充
    ws = _tsv("reports/v1.18/human_review_worksheet_v167.tsv")
    add("human_review_worksheet_blank", len(ws) == 80 and all(not (r.get("accuracy_1_5") or "").strip() for r in ws)
        and all(not (r.get("reviewer_id") or "").strip() for r in ws), f"rows={len(ws)} blank={all(not (r.get('accuracy_1_5') or '').strip() for r in ws)}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core) and len({r["example_zh"] for r in core}) == 15753,
        f"rows={len(core)} unique_zh={len({r['example_zh'] for r in core})}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv", len(usage) == 2535 and all((r.get("example_zh") or "").strip() for r in usage) and data_usage == pkg_usage,
        f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 3295 and all((r.get("example_zh") or "").strip() for r in sp) and len({r["example_zh"] for r in sp}) == 3295,
        f"rows={len(sp)} unique_zh={len({r['example_zh'] for r in sp})}")

    manifest = _json("dist_data/cijie-1.67.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v167", manifest.get("lexicon_version") == "1.67.0" and counts.get("usage_notes") == 2535
        and counts.get("core_content") == 15753 and counts.get("word_topics") == 9166 and counts.get("senses_phrases") == 3295,
        f"counts={counts}")
    st = _json("dist_data/cijie-1.67.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v167", st.get("version") == "1.67.0" and totals.get("rows") == 31100 and totals.get("with_core") == totals.get("rows")
        and totals.get("with_sense") == 7993 and totals.get("with_phrase") == 5828 and totals.get("with_usage") == 19071,
        f"version={st.get('version')} totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.67.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.67.0", "2,535", "3,295", "9,166", "77 篇", "example_zh", "synthetic=true / human_review=false")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.67.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.67.0"' in py, "pyproject 1.67.0")

    src167 = ROOT / "sources" / "v1.67"
    files = sorted(src167.glob("usage_new_*.txt"))
    counts_lines = [len([x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]) for f in files]
    add("sources_v167", len(files) == 4 and counts_lines == [50, 50, 50, 50] and (src167 / "semantic_sample.json").exists()
        and (src167 / "rater_a.json").exists() and (src167 / "rater_b.json").exists(),
        f"files={[f.name for f in files]} lines={counts_lines}")

    ip = _json("reports/v1.18/ip_asset_manifest_v167.json")
    ip_rows = _tsv("reports/v1.18/ip_asset_manifest_v167.tsv")
    add("ip_manifest_v167", ip.get("files") == len(ip_rows) and len(ip_rows) > 800 and len(ip.get("combined_sha256", "")) == 64 and ip.get("version") == "1.67.0",
        f"files={ip.get('files')} rows={len(ip_rows)} sha={ip.get('combined_sha256','')[:12]}…")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)