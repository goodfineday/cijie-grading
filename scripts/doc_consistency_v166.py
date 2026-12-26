"""v1.66 文档、数据、报告与产物一致性检查。"""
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
    add("version_is_1_66_0", ver == "1.66.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.66 当前版本")]
    add("readme_v166_current_block", bool(cur_lines), "README 含 v1.66 当前版本块" if cur_lines else "README 缺 v1.66 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "15,753", "2,335", "2,103", "3,216", "1,412", "1,804", "8,830", "8,413", "53.41%",
        "82.0%", "66.1%", "41.62%", "63 篇", "99.57%", "120 条", "4.992", "99.17%", "PABAK",
        "21,367", "65.0%", "synthetic=true / human_review=false", "不是真人", "不是官方课标",
        "没有真实学生数据", "docs/UPGRADE_NOTES_v1.66.md", "reports/v1.18/RELEASE_REPORT_v1.66.0.md", "tests/test_v66.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v166_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.66 block tokens present")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险", "已完全确权", "初中覆盖 100%", "完全自有全部音标"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "no overclaims in current README")

    docs = {
        "docs/UPGRADE_NOTES_v1.66.md": ["1.66.0", "2,335", "3,216", "63 篇", "120 条", "4.992", "99.17%", "PABAK", "不是真人双盲", "不宣称绝对零法律风险"],
        "docs/CONTENT_REVIEW_TRAIL_v1.66.md": ["21,367", "120 条", "4.992", "synthetic=true", "human_review=false", "不是真人审校"],
        "docs/COMPLIANCE_AND_CONTENT_v1.66.md": ["不是法律意见", "AI 辅助", "IPA", "软件著作权", "商标", "均未提交或生效"],
        "docs/HUMAN_REVIEW_KIT_v1.66.md": ["120 条", "尚未采集任何真人数据", "不得查看 AI 评分", "analyze_human_review_v166.py"],
        "docs/CONTENT_QUALITY_v1.66.md": ["1.66", "2335", "3216", "8830", "63 篇", "66.10%", "41.62%"],
        "docs/PROJECT_HEALTH_v1.66.md": ["1.66", "2,335", "3,216", "8,830", "63 篇", "65.0%"],
        "docs/PROVENANCE_v1.66.md": ["v1.66", "2,335", "3,216", "63 篇", "human_review=false", "不宣称绝对零法律风险"],
        "docs/legal/IP_COMPLIANCE_PACK_v1.66.md": ["待办", "律师", "软件著作权", "商标", "均未提交或生效"],
        "docs/legal/LAWYER_REVIEW_BRIEF_v1.66.md": ["可版权性", "商标", "未成年人", "AI 辅助", "120 条"],
        "docs/legal/AI_ASSISTANCE_AND_AUTHORSHIP_RECORD_v1.66.md": ["synthetic=true", "human_review=false", "AI 辅助", "不是法律意见"],
        "reports/v1.18/RELEASE_REPORT_v1.66.0.md": ["1.66.0", "21,367", "2,335", "3,216", "63 篇", "4.992", "没有真实学生数据", "65.0%"],
        "docs/HUMAN_PILOT_PROTOCOL_v1.64.md": ["尚未执行", "知情同意", "ICC", "不得"],
        "CHANGELOG.md": ["## [1.66.0] — 2026-12-26", "2,335", "3,216", "8,830", "63 篇", "21,367", "65.0%"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = _json("reports/v1.18/quality_audit_v166.json")
    add("quality_audit_v166", q.get("version") == "1.66.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0 and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0,
        f"zh={cl['with_example_zh']} failed={cl['checks_failed']} dup_ex={cl['duplicate_examples_n']} dup_zh={cl['duplicate_zh_n']}")
    add("audit_usage", ul["notes"] == 2335 and ul["words_covered"] == 2103 and ul["with_example_zh"] == 2335 and ul["checks_failed"] == 0,
        f"notes={ul['notes']} words={ul['words_covered']} zh={ul['with_example_zh']} failed={ul['checks_failed']}")
    add("audit_senses_phrases", sl["entries"] == 3216 and sl["with_example_zh"] == 3216 and sl["unique_zh"] == 3216 and sl["checks_failed"] == 0,
        f"entries={sl['entries']} zh={sl['with_example_zh']} unique={sl['unique_zh']} failed={sl['checks_failed']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False, f"translator={q['provenance']['translator'][:60]}")

    rv = _json("reports/v1.18/ai_simulated_review_v166.json")
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("sample_size") == 21304
        and rv["core"]["failed"] == 0 and rv["usage"]["failed"] == 0 and rv["senses_phrases"]["failed"] == 0,
        f"sample={rv.get('sample_size')} core_fail={rv['core']['failed']} usage_fail={rv['usage']['failed']} sp_fail={rv['senses_phrases']['failed']}")

    trail = _json("reports/v1.18/content_review_summary_v166.json")
    add("review_trail_summary", trail.get("total_items") == 21367 and trail.get("verdicts") == {"pass_rubric": 21367}
        and trail.get("synthetic") is True and trail.get("human_review") is False and trail.get("reviewer_type") == "ai_simulated_teacher",
        f"total={trail.get('total_items')} verdicts={trail.get('verdicts')} reviewer={trail.get('reviewer_type')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v166.tsv")
    add("review_trail_ledger", len(ledger) == 21367 and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger),
        f"rows={len(ledger)}")

    cq = _json("reports/v1.18/content_quality_v166.json")
    tcov = cq.get("usage_topn_coverage", {})
    add("content_quality_v166", cq.get("version") == "1.66.0" and cq.get("usage_notes_entries") == 2335 and cq.get("usage_notes_words") == 2103
        and cq.get("usage_top2000_coverage", 0) >= 0.8 and tcov.get("3000", {}).get("coverage", 0) >= 0.66 and tcov.get("5000", {}).get("coverage", 0) >= 0.41
        and cq.get("topic_rows") == 8830 and cq.get("topic_words_tagged") == 8413
        and cq.get("passages_n") == 63 and cq.get("passages_with_zh") == 63 and cq.get("core_duplicate_examples") == 0,
        f"usage={cq.get('usage_notes_entries')} top={tcov} topics={cq.get('topic_rows')} passages={cq.get('passages_n')}")

    h = _json("reports/v1.18/project_health_v166.json")
    add("health_v166", h.get("version") == "1.66.0" and h["example_translations"]["core_with_example_zh"] == 15753
        and h["example_translations"]["usage_with_example_zh"] == 2335 and h["example_translations"]["audit_passed"] is True
        and h["topics"]["n_rows"] == 8830 and h["topics"]["n_words"] == 8413 and h["senses_phrases"]["n_entries"] == 3216,
        f"version={h.get('version')} topics={h['topics']['n_rows']}/{h['topics']['n_words']}")

    ho = _json("reports/v1.18/holdout_eval_v166.json")
    sets = ho.get("sets", {})
    jc = sets.get("junior_holdout", {}).get("relevant_coverage", {}).get("junior_core", {})
    sc = sets.get("academic_holdout", {}).get("relevant_coverage", {}).get("senior_core", {})
    add("holdout_v166", ho.get("used_for_selection") is False and ho.get("original_probe_overlap") == {"primary_holdout": 0, "junior_holdout": 0, "academic_holdout": 0}
        and jc.get("covered") == 52 and sc.get("covered") == 101,
        f"junior_core={jc} senior_core={sc}")

    tp = _json("reports/v1.18/topic_precision_v166.json")
    gs = tp.get("gold_sample", {})
    add("topic_precision_v166", tp.get("version") == "1.66.0" and gs.get("rows") == 98 and gs.get("primary_present_accuracy") == 1.0 and gs.get("negative_specificity") == 1.0
        and gs.get("override_exact_accuracy") == 1.0 and gs.get("synthetic") is True and gs.get("human_review") is False,
        f"gold={gs.get('rows')} metrics={gs.get('primary_present_accuracy')}/{gs.get('negative_specificity')}/{gs.get('override_exact_accuracy')}")

    sa = _json("reports/v1.18/semantic_audit_v166.json")
    dr = sa.get("dual_rater", {})
    add("semantic_audit_v166", sa.get("rows") == 120 and sa.get("mean_overall") == 4.992 and sa.get("below_5_count") == 4
        and dr.get("exact_agreement") == 0.9917 and dr.get("pabak_all_cells") == 0.9833
        and sa.get("synthetic") is True and sa.get("human_review") is False and sa.get("reviewer_type") == "ai_simulated_teacher_dual",
        f"rows={sa.get('rows')} mean={sa.get('mean_overall')} below5={sa.get('below_5_count')} exact={dr.get('exact_agreement')} pabak={dr.get('pabak_all_cells')}")

    pq = _json("reports/v1.18/passage_quality_v166.json")
    add("passage_quality_v166", pq.get("passed") is True and pq.get("passages") == 63 and pq.get("synthetic") is True
        and pq.get("lemma_known_ratio", 0) >= 0.99 and pq.get("problems") == [],
        f"passages={pq.get('passages')} known={pq.get('lemma_known_ratio')} warnings={pq.get('warnings')}")

    # 真人审校工作表必须为空且未冒充
    ws = _tsv("reports/v1.18/human_review_worksheet_v166.tsv")
    add("human_review_worksheet_blank", len(ws) == 120 and all(not (r.get("accuracy_1_5") or "").strip() for r in ws)
        and all(not (r.get("reviewer_id") or "").strip() for r in ws), f"rows={len(ws)} blank={all(not (r.get('accuracy_1_5') or '').strip() for r in ws)}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core) and len({r["example_zh"] for r in core}) == 15753,
        f"rows={len(core)} unique_zh={len({r['example_zh'] for r in core})}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv", len(usage) == 2335 and all((r.get("example_zh") or "").strip() for r in usage) and data_usage == pkg_usage,
        f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 3216 and all((r.get("example_zh") or "").strip() for r in sp) and len({r["example_zh"] for r in sp}) == 3216,
        f"rows={len(sp)} unique_zh={len({r['example_zh'] for r in sp})}")

    manifest = _json("dist_data/cijie-1.66.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v166", manifest.get("lexicon_version") == "1.66.0" and counts.get("usage_notes") == 2335
        and counts.get("core_content") == 15753 and counts.get("word_topics") == 8830 and counts.get("senses_phrases") == 3216,
        f"counts={counts}")
    st = _json("dist_data/cijie-1.66.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v166", st.get("version") == "1.66.0" and totals.get("rows", 0) >= 31100 and totals.get("with_core") == totals.get("rows")
        and totals.get("with_usage", 0) >= 16308,
        f"version={st.get('version')} totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.66.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.66.0", "2,335", "3,216", "8,830", "63 篇", "example_zh", "synthetic=true / human_review=false")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.66.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.66.0"' in py, "pyproject 1.66.0")

    src166 = ROOT / "sources" / "v1.66"
    files = sorted(src166.glob("usage_new_*.txt"))
    counts_lines = [len([x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]) for f in files]
    add("sources_v166", len(files) == 4 and counts_lines == [50, 50, 50, 50] and (src166 / "semantic_sample.json").exists()
        and (src166 / "rater_a.json").exists() and (src166 / "rater_b.json").exists(),
        f"files={[f.name for f in files]} lines={counts_lines}")

    ip = _json("reports/v1.18/ip_asset_manifest_v166.json")
    ip_rows = _tsv("reports/v1.18/ip_asset_manifest_v166.tsv")
    add("ip_manifest_v166", ip.get("files") == len(ip_rows) and len(ip_rows) > 300 and len(ip.get("combined_sha256", "")) == 64 and ip.get("version") == "1.66.0",
        f"files={ip.get('files')} rows={len(ip_rows)} sha={ip.get('combined_sha256','')[:12]}…")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)