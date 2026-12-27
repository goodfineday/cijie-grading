"""v1.77 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations
import csv, json, re, sys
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
    # v1.78 起当前版本一致性由 doc_consistency_v178 负责；旧版本快照仍运行本文件检查。
    if _version() != "1.77.0":
        import sys as _sys
        _sys.path.insert(0, str(ROOT / "scripts"))
        from doc_consistency_v178 import check as _check178
        return _check178()
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_77_0", ver == "1.77.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.77.0"'), ("CITATION.cff", "version: 1.77.0"),
                        (".zenodo.json", '"version": "1.77.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.77 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "23,524", "240", "24", "40", "33,938", "1,180",
              "62.86%", "64.86%", "81.81%", "100%", "blockers=0", "awaiting_human_data",
              "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据",
              "docs/UPGRADE_NOTES_v1.77.md", "tests/test_v77.py", "content_review_status", "synthetic_ai_assisted"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v177_current_block", len(cur_lines) == 1 and not miss and "？%" not in cur,
        "missing: " + ", ".join(miss) if miss else "ok")
    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险",
                  "已完全确权", "初中覆盖 100%", "完全自有全部音标", "真实学生数据已验证", "真人双语审校已完成"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.77.md": ["1.77.0", "15,753", "3,145", "4,535", "91", "teaching_tiers_v177", "lexical_overrides",
                                         "depth", "usage", "recognition", "33,938", "1,180", "blockers=0", "31 篇", "240", "24", "40",
                                         "awaiting_human_data", "23,524", "synthetic=true / human_review=false", "不是官方课标", "绝对零法律风险"],
        "docs/ENGINEERING_CONVERGENCE_v1.77.md": ["rebuild_v177.py", "历史冻结", "4,419", "3,115", "23,378", "history_guard_v177.py", "api.github.com"],
        "docs/PROJECT_HEALTH_v1.77.md": ["1.77", "15,753", "3,145", "4,535", "91", "G4", "G7", "awaiting_human_data", "23,524", "不是官方课标"],
        "docs/GRADE_DEPTH_PROFILE_v1.77.md": ["depth", "usage", "recognition", "junior_core", "62.86", "64.86", "40.37", "G4", "G7"],
        "docs/PRIORITY_GAP_QUEUE_v1.77.md": ["33,938", "1,180", "junior_core", "G4", "G7"],
        "docs/CONTENT_LINT_v1.77.md": ["15753", "3145", "1921", "2614", "522", "88"],
        "docs/DECODABILITY_AUDIT_v1.77.md": ["91", "G1", "81.81", "G7", "100"],
        "docs/TEACHER_EVIDENCE_KIT_v1.77.md": ["240", "24", "40", "awaiting_human_data", "0 条真人"],
        "docs/MODEL_CARD.md": ["> **v1.77 当前版本", "v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/DATA_CARD.md": ["> **v1.77 当前版本", "v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "CHANGELOG.md": ["## [1.77.0] — 2026-12-27", "teaching_tiers_v177", "23,524", "history_guard_v177.py"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    from cijie.evidence import evidence_profile
    ev = evidence_profile()
    add("evidence_profile_guardrails", ev.get("evidence_level") == "synthetic_ai_assisted"
        and ev.get("human_reviewed") is False and ev.get("real_student_data") is False
        and ev.get("calibrated") is False and ev.get("calibration_gate_eligible") is False
        and any("官方课标" in x for x in ev.get("forbidden_claims", [])),
        f"level={ev.get('evidence_level')} gate={ev.get('calibration_gate_eligible')}")

    la = _json("reports/v1.18/lexical_metadata_audit_v177.json")
    add("lexical_audit_v177", la.get("version") == "1.77.0" and la.get("synthetic") is True and la.get("human_review") is False
        and la.get("audited_headwords") == 16 and la.get("changed_by_override") == 5 and la.get("tier_moved_out_of_depth") == 3
        and la.get("override_profile", {}).get("count") == 6 and la.get("override_profile", {}).get("applied_to_core_lexicon") is False,
        f"audited={la.get('audited_headwords')} changed={la.get('changed_by_override')}")

    dp = _json("reports/v1.18/grade_depth_profile_v177.json")
    jc = next((x for x in dp.get("presets", []) if x.get("preset") == "junior_core"), {})
    gb = {x.get("grade_band"): x for x in dp.get("grade_bands", [])}
    add("grade_depth_profile_v177", dp.get("version") == "1.77.0" and dp.get("synthetic") is True and dp.get("human_review") is False
        and len(dp.get("presets", [])) == 11 and len(dp.get("grade_bands", [])) == 7
        and jc.get("n_words") == 1800 and jc.get("depth_targets") == 1454 and jc.get("usage_targets") == 314 and jc.get("recognition_targets") == 32
        and jc.get("depth_sense_coverage_pct") == 62.86 and jc.get("depth_phrase_coverage_pct") == 64.86
        and jc.get("depth_both_coverage_pct") == 49.66 and jc.get("depth_fully_adequate_pct") == 40.37
        and jc.get("usage_target_coverage_pct") == 100.0
        and gb["G4"]["depth_sense_coverage_pct"] == 7.93 and gb["G7"]["depth_sense_coverage_pct"] == 0.45
        and gb["G1"]["depth_targets"] == 256 and gb["G7"]["usage_targets"] == 519,
        f"junior={jc.get('depth_sense_coverage_pct')}/{jc.get('depth_phrase_coverage_pct')} G4={gb.get('G4', {}).get('depth_sense_coverage_pct')}")

    pq = _json("reports/v1.18/priority_gap_queues_v177.json")
    dq = _tsv("reports/v1.18/priority_depth_gap_queue_v177.tsv")
    uq = _tsv("reports/v1.18/priority_usage_gap_queue_v177.tsv")
    add("priority_gap_queues_v177", pq.get("version") == "1.77.0" and pq.get("synthetic") is True and pq.get("human_review") is False
        and pq.get("depth_queue_rows") == 33938 and pq.get("usage_queue_rows") == 1180
        and len(dq) == 33938 and len(uq) == 1180 and len(pq.get("presets", {})) == 11
        and pq["presets"]["junior_core"]["depth_gap_words"] == 867 and pq["presets"]["cet6_core"]["depth_gap_words"] == 4647,
        f"depth={len(dq)} usage={len(uq)}")

    cl = _json("reports/v1.18/content_lint_v177.json")
    add("content_lint_v177", cl.get("version") == "1.77.0" and cl.get("synthetic") is True and cl.get("human_review") is False
        and cl.get("passed") is True and len(cl.get("blockers", [])) == 0 and len(cl.get("advisories", [])) == 3
        and cl["layers"]["core"]["rows"] == 15753 and cl["layers"]["usage"]["rows"] == 3145
        and cl["layers"]["sense"]["rows"] == 1921 and cl["layers"]["phrase"]["rows"] == 2614
        and all(cl["layers"][k]["empty_zh"] == 0 and cl["layers"][k]["duplicate_example"] == 0
                and cl["layers"][k]["duplicate_zh_strict"] == 0 and cl["layers"][k]["zh_no_cjk"] == 0 for k in ("core", "usage", "sense", "phrase"))
        and cl.get("phrase_verbatim_missing") == 522 and cl.get("cross_layer_exact_shared") in (88, None),
        f"passed={cl.get('passed')} blockers={len(cl.get('blockers', []))} advisories={len(cl.get('advisories', []))}")

    dec = _json("reports/v1.18/passage_decodability_v177.json")
    rem = _tsv("reports/v1.18/decodability_remediation_v177.tsv")
    add("decodability_audit_v177", dec.get("version") == "1.77.0" and dec.get("total_passages") == 91
        and len(dec.get("by_grade", {})) == 7 and all(v["passages"] == 13 for v in dec["by_grade"].values())
        and dec["by_grade"]["G1"]["mean_own_coverage_pct"] == 81.81 and dec["by_grade"]["G1"]["decodable_95_pct"] == 7.69
        and dec["by_grade"]["G7"]["mean_own_coverage_pct"] == 100.0 and dec["by_grade"]["G7"]["decodable_95_pct"] == 100.0
        and dec.get("remediation_rows") == 31 and len(rem) == 31
        and all(float(r["own_band_coverage_pct"]) < 95.0 for r in rem),
        f"passages={dec.get('total_passages')} remediation={len(rem)} G1={dec['by_grade']['G1']['mean_own_coverage_pct']}")

    kit = _json("reports/v1.18/teacher_evidence_kit_v177.json")
    an = _json("reports/v1.18/teacher_review_analysis_v177.json")
    tw = _tsv("reports/v1.18/teacher_review_worksheet_v177.tsv")
    pw = _tsv("reports/v1.18/teacher_pairwise_difficulty_v177.tsv")
    score_cols = ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5", "teacher_id", "comment")
    add("teacher_evidence_kit_v177", kit.get("version") == "1.77.0" and kit.get("status") == "awaiting_human_data"
        and kit.get("real_human_data") is False and kit.get("human_review") is False
        and kit.get("teacher_review_assignments") == 264 and kit.get("primary_items") == 240 and kit.get("overlap_anchors") == 24
        and len(kit.get("teacher_slots", [])) == 3 and kit.get("pairwise_judgments") == 40
        and sum(kit.get("type_distribution", {}).values()) == 264
        and len(tw) == 264 and len(pw) == 40
        and all(not (r.get(c) or "").strip() for r in tw for c in score_cols),
        f"assignments={len(tw)} pairwise={len(pw)} status={kit.get('status')}")
    add("teacher_review_analysis_blank", an.get("status") == "awaiting_human_data" and an.get("teacher_review_completed") == 0
        and an.get("pairwise_completed") == 0 and an.get("human_review") is False,
        f"status={an.get('status')}")

    rs = _json("reports/v1.18/review_status_index_v177.json")
    rrows = _tsv("data/cijie_review_status_v177.tsv")
    pkg_rs = (ROOT / "src" / "cijie" / "data" / "cijie_review_status_v177.tsv").read_bytes().replace(b"\r\n", b"\n")
    data_rs = (ROOT / "data" / "cijie_review_status_v177.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("review_status_index_v177", rs.get("version") == "1.77.0" and rs.get("rows") == 23524 and rs.get("human_reviewed_rows") == 0
        and rs.get("layers") == {"core": 15753, "usage": 3145, "senses_phrases": 4535, "passage": 91}
        and len(rrows) == 23524 and all(r["human_reviewed"] == "false" and r["review_status"] == "ai_simulated_pass_pending_human" for r in rrows)
        and data_rs == pkg_rs, f"rows={len(rrows)} human={rs.get('human_reviewed_rows')}")

    from cijie.sdk import lookup_word
    lk = lookup_word("together") or {}
    add("sdk_v177_fields", lk.get("content_review_status") == "ai_simulated_pass_pending_human"
        and lk.get("content_human_reviewed") is False and lk.get("evidence_level") == "synthetic_ai_assisted"
        and lk.get("human_reviewed") is False and lk.get("calibrated") is False,
        f"content_status={lk.get('content_review_status')}")
    import cijie
    add("sdk_v177_exports", callable(getattr(cijie, "item_review_status", None)) and callable(getattr(cijie, "review_status_summary", None))
        and callable(getattr(cijie, "classify_teaching_tier", None)) and callable(getattr(cijie, "depth_adequacy", None))
        and cijie.review_status_summary().get("rows") == 23524 and cijie.review_status_summary().get("human_reviewed_rows") == 0,
        str(cijie.review_status_summary()))

    manifest = _json("dist_data/cijie-1.77.0/manifest.json")
    counts = manifest.get("counts", {})
    add("data_contract_v177", manifest.get("lexicon_version") == "1.77.0" and counts.get("core_content") == 15753
        and counts.get("usage_notes") == 3145 and counts.get("senses_phrases") == 4535 and counts.get("word_topics") == 9314
        and manifest.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
        f"counts={counts} evidence={manifest.get('evidence_profile', {}).get('evidence_level')}")
    st = _json("dist_data/cijie-1.77.0/stage_packs/manifest.json")
    totals = st.get("totals", {})
    add("stage_packs_v177", st.get("version") == "1.77.0" and totals.get("rows") == 31100 and totals.get("with_core") == 31100
        and totals.get("with_sense") == 11082 and totals.get("with_phrase") == 12794 and totals.get("with_usage") == 23128
        and st.get("evidence_profile", {}).get("calibrated") is False, f"totals={totals}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (ROOT / "dist_data" / "cijie-1.77.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current_v177", all(t in nt for t in ("v1.77.0", "3,145", "2,852", "4,535", "9,314", "8,848", "91 篇",
                                                     "synthetic=true / human_review=false", "23,524", "dist_data/cijie-1.77.0")), "NOTICE current tokens")

    hp = ROOT / "reports" / "v1.18" / "project_health_v177.json"
    h = _json("reports/v1.18/project_health_v177.json") if hp.exists() else {}
    add("project_health_v177", h.get("version") == "1.77.0" and h.get("package_version") == "1.77.0"
        and h.get("counts", {}).get("lexicon") == 15753 and h.get("counts", {}).get("usage") == 3145
        and h.get("counts", {}).get("core") == 15753 and h.get("counts", {}).get("senses") == 1921
        and h.get("counts", {}).get("phrases") == 2614 and h.get("counts", {}).get("passages") == 91,
        f"version={h.get('version')}")
    hg = _json("reports/v1.18/history_guard_v177.json")
    add("history_guard_v177", hg.get("ok") is True and hg.get("version") == "1.77.0", f"ok={hg.get('ok')}")
    q = _json("reports/v1.18/quality_audit_v176.json")
    add("quality_audit_baseline_intact", q.get("passed") is True and q["core_layer"]["checks_failed"] == 0
        and q["usage_layer"]["notes"] == 3145 and q["senses_phrases_layer"]["entries"] == 4535,
        f"passed={q.get('passed')}")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps({"version": out["version"], "ok": out["ok"], "total": len(out["checks"]), "issues": out["issues"]}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)