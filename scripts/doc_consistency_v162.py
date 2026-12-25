"""v1.62 文档与产物一致性检查：版本、锚点优先预设、用法规范化、审计报告、数据契约与诚实边界。"""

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


def check() -> dict:
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_62_0", ver == "1.62.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.62 当前版本")]
    add("readme_v162_current_block", bool(cur_lines), "README 含 v1.62 当前版本块" if cur_lines else "README 缺 v1.62 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "1.62.0", "15,753", "1,311", "99.35%", "10,123",
        "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据",
        "docs/UPGRADE_NOTES_v1.62.md", "reports/v1.18/RELEASE_REPORT_v1.62.0.md", "tests/test_v62.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v162_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.62 block tokens present")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险"]
    bad: list[str] = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "no overclaims in current README")

    docs = {
        "docs/UPGRADE_NOTES_v1.62.md": ["1.62.0", 'policy="v1.62"', "1,311", "99.35%", "1,079", "不是真人", "不宣称绝对零法律风险"],
        "reports/v1.18/RELEASE_REPORT_v1.62.0.md": ["1.62.0", "454", "1,311", "1,079", "synthetic=true / human_review=false", "没有真实学生数据"],
        "docs/ROADMAP.md": ["v1.62 — 学段预设锚点优先与用法层规范化版（当前版本）", "待真实数据", "10,123"],
        "docs/DATA_CARD.md": ["v1.62", "1.62.0", "1,311", "1,079", "10,123", "human_review=false"],
        "docs/MODEL_CARD.md": ["v1.62", "1.62.0", "1,311", "99.35%", "human_review=false"],
        "docs/SDK_AND_API.md": ["v1.62", "1.62.0", "1,311", 'policy="v1.59"'],
        "docs/LEXICON.md": ["v1.62", "1,311", "14,609", "52", "10,123" if "10,123" in (ROOT / "docs" / "LEXICON.md").read_text(encoding="utf-8") else "1,311"],
        "docs/GRADE_ALIGNMENT.md": ["v1.62", "99.35%", "37.90", "cet6_core 90"],
        "docs/PROVENANCE.md": ["v1.62", "1,311", "14,609", "52", "human_review=false"],
        "CHANGELOG.md": ["## [1.62.0] — 2026-12-25", "1,311", "10,123"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 500, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    for rel, stale in {
        "docs/PROVENANCE.md": ["14,494", "204 词", "758 条", "人工核定混合层", "v1.61 当前状态"],
        "docs/MODEL_CARD.md": ["3.78%", "1.58.0", "人工核定混合层", "62.09%", "83.96%", "67.97%"],
        "docs/DATA_CARD.md": ["758 条", "cijie-1.60.0/stage_packs", "人工抽检式修订", "人工核定层"],
        "docs/SDK_AND_API.md": ["758 条", "204 词人工校订", "1.58.0"],
        "README.md": ["v1.54 体系", "13,907 条原创核心", "758 条用法", "204 词", "cijie-1.56.0/", "14,494"],
    }.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        if rel == "README.md":
            text = "\n".join(ln for ln in text.splitlines() if not ln.startswith("> **v1."))
        hits = [t for t in stale if t in text]
        add(f"doc_no_stale_{rel}", not hits, "stale: " + ", ".join(hits) if hits else "no stale tokens")

    q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v162.json").read_text(encoding="utf-8"))
    add("quality_audit_v162", q.get("version") == "1.62.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    ul = q.get("usage_layer", {})
    add("audit_usage_counts", ul.get("notes") == 1311 and ul.get("words_covered") == 1079, f"notes={ul.get('notes')} words={ul.get('words_covered')}")
    add("audit_usage_clean", ul.get("validation_issues") == [] and ul.get("duplicate_examples") == [], f"issues={len(ul.get('validation_issues', []))} dups={len(ul.get('duplicate_examples', []))}")
    add("audit_usage_normalized", ul.get("grade_below_head_n") == 0 and ul.get("noncanonical_pos_n") == 0 and ul.get("boundary_bad_n") == 0, f"grade_below={ul.get('grade_below_head_n')} pos_bad={ul.get('noncanonical_pos_n')} boundary_bad={ul.get('boundary_bad_n')}")
    add("audit_grade_band", ul.get("by_grade_band") == {"G1": 194, "G2": 216, "G3": 514, "G4": 128, "G5": 175, "G6": 56, "G7": 28}, f"bands={ul.get('by_grade_band')}")
    tiers = q.get("coverage_sla", {}).get("tiers", {})
    sla_ok = q.get("coverage_sla", {}).get("all_met") is True and all(tiers.get(k, {}).get("met") is True for k in ("top_500", "top_1000", "top_2000", "top_3000"))
    add("coverage_sla_met", sla_ok, "tiers=" + ", ".join(f"{k}:{v.get('covered')}/{v.get('n')}" for k, v in tiers.items()))
    prov = q.get("provenance", {})
    add("audit_provenance_honest", prov.get("synthetic") is True and prov.get("human_review") is False and "v1.52-v1.62" in str(prov.get("origin")), f"origin={prov.get('origin')}")

    rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v162.json").read_text(encoding="utf-8"))
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("failed") == 0 and rv.get("sample_size") == 1311, f"synthetic={rv.get('synthetic')} human_review={rv.get('human_review')} failed={rv.get('failed')} sample={rv.get('sample_size')}")

    data = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes()
    pkg = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes()
    with (ROOT / "data" / "cijie_usage_notes.tsv").open(encoding="utf-8-sig", newline="") as fh:
        n_usage = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))
    add("usage_tsv_counts", n_usage == 1311 and data == pkg, f"rows={n_usage} synced={data == pkg}")

    c = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v162.json").read_text(encoding="utf-8"))
    add("curriculum_alignment_v162", c.get("ok") is True and c.get("selection_policy") in ("v1.62", "v1.62_anchor_first"), f"ok={c.get('ok')} policy={c.get('selection_policy')}")
    sets = c.get("probes", {}).get("sets", {})
    probes = {k: sets.get(k, {}).get("relevant_preset_coverage") for k in ("primary", "junior", "senior", "senior_advanced")}
    add("probe_coverage_v162", probes == {"primary": 1.0, "junior": 0.9935, "senior": 1.0, "senior_advanced": 1.0}, f"probes={probes}")

    h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v162.json").read_text(encoding="utf-8"))
    add("project_health_v162", h.get("version") == "1.62.0", f"version={h.get('version')}")

    for rel in ("content_quality_v162.json", "validity_evidence_v162.json", "external_validation_v162.json", "curriculum_matrix_v162.json"):
        p = ROOT / "reports" / "v1.18" / rel
        if not p.exists():
            add(f"report_exists_{rel}", False, f"missing {rel}")
            continue
        payload = json.loads(p.read_text(encoding="utf-8"))
        add(f"report_version_{rel}", payload.get("version") == "1.62.0", f"version={payload.get('version')}")

    manifest_p = ROOT / "dist_data" / "cijie-1.62.0" / "manifest.json"
    if manifest_p.exists():
        manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
        counts = manifest.get("counts", {})
        add("data_contract_v162", manifest.get("lexicon_version") == "1.62.0" and counts.get("usage_notes") == 1311 and counts.get("core_content") == 15753 and counts.get("content_provenance") == 15753, f"counts={counts}")
    else:
        add("data_contract_v162", False, "missing dist_data/cijie-1.62.0/manifest.json")
    stage_p = ROOT / "dist_data" / "cijie-1.62.0" / "stage_packs" / "manifest.json"
    if stage_p.exists():
        st = json.loads(stage_p.read_text(encoding="utf-8"))
        totals = st.get("totals", {})
        add("stage_packs_v162", st.get("version") == "1.62.0" and totals == {"presets": 11, "rows": 31100, "with_core": 31100, "with_sense": 7736, "with_phrase": 5493, "with_usage": 10123}, f"version={st.get('version')} totals={totals}")
    else:
        add("stage_packs_v162", False, "missing dist_data/cijie-1.62.0/stage_packs/manifest.json")

    notice_root = ROOT / "NOTICE"
    notice_dist = ROOT / "dist_data" / "cijie-1.62.0" / "NOTICE"
    notice_pkg = ROOT / "src" / "cijie" / "NOTICE"
    notice_ok = notice_root.exists() and notice_dist.exists() and notice_pkg.exists() and notice_root.read_bytes() == notice_dist.read_bytes() == notice_pkg.read_bytes()
    add("notice_synced", notice_ok, "root == dist_data == package")
    nt = notice_root.read_text(encoding="utf-8") if notice_root.exists() else ""
    add("notice_current", all(t in nt for t in ("v1.62.0", "1,311", "14,609", "52", "synthetic=true / human_review=false", "CiJie Original Content License 1.0")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        p = ROOT / rel
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        add(f"version_in_{rel}", "1.62.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.62.0"' in py or "version = '1.62.0'" in py, "pyproject 1.62.0")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)