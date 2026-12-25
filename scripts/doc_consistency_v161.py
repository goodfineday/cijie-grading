"""v1.61 文档与产物一致性检查：用法层 1,311、高频 SLA、审计、数据契约与诚实边界。"""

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
    add("version_is_1_61_0", ver == "1.61.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.61 当前版本")]
    add("readme_v161_current_block", bool(cur_lines), "README 含 v1.61 当前版本块" if cur_lines else "README 缺 v1.61 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "1.61.0", "1,311", "1,079", "100%", "99.8%", "51.8%", "35.0%",
        "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据",
        "docs/UPGRADE_NOTES_v1.61.md", "reports/v1.18/RELEASE_REPORT_v1.61.0.md", "tests/test_v61.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v161_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.61 block tokens present")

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
        "docs/UPGRADE_NOTES_v1.61.md": ["1.61.0", "1,311", "1,079", "553", "synthetic=true / human_review=false", "不是真人", "不宣称绝对零法律风险"],
        "reports/v1.18/RELEASE_REPORT_v1.61.0.md": ["1.61.0", "1,311", "1,079", "446", "synthetic=true / human_review=false", "没有真实学生数据"],
        "docs/ROADMAP.md": ["v1.61 — 高频用法深度 SLA 版（当前版本）", "100%", "99.8%", "待真实数据"],
        "docs/DATA_CARD.md": ["v1.61", "1,311", "1,079", "10,172"],
        "docs/MODEL_CARD.md": ["v1.61", "1.61.0", "1,311", "1,079"],
        "docs/PROVENANCE.md": ["v1.61", "1,311", "1,079", "14,609", "cmudict_spelling_variant"],
        "CHANGELOG.md": ["## [1.61.0] — 2026-12-25", "1,311", "1,079", "446"],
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
        "docs/PROVENANCE.md": ["14,494", "204 词", "758 条"],
        "docs/MODEL_CARD.md": ["3.78%", "1.58.0"],
        "docs/DATA_CARD.md": ["758 条", "cijie-1.60.0/stage_packs"],
    }.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        hits = [t for t in stale if t in text]
        add(f"doc_no_stale_{rel}", not hits, "stale: " + ", ".join(hits) if hits else "no stale tokens")

    q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v161.json").read_text(encoding="utf-8"))
    add("quality_audit_v161", q.get("version") == "1.61.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    ul = q.get("usage_layer", {})
    add("audit_usage_counts", ul.get("notes") == 1311 and ul.get("words_covered") == 1079 and ul.get("new_notes") == 553, f"notes={ul.get('notes')} words={ul.get('words_covered')}")
    add("audit_usage_clean", ul.get("validation_issues") == [] and ul.get("duplicate_examples") == [], f"issues={len(ul.get('validation_issues', []))} dups={len(ul.get('duplicate_examples', []))}")
    tiers = q.get("coverage_sla", {}).get("tiers", {})
    sla_ok = q.get("coverage_sla", {}).get("all_met") is True and all(tiers.get(k, {}).get("met") is True for k in ("top_500", "top_1000", "top_2000", "top_3000"))
    add("coverage_sla_met", sla_ok, "tiers=" + ", ".join(f"{k}:{v.get('covered')}/{v.get('n')}" for k, v in tiers.items()))
    prov = q.get("provenance", {})
    add("audit_provenance_honest", prov.get("synthetic") is True and prov.get("human_review") is False and "v1.52-v1.61" in str(prov.get("origin")), f"origin={prov.get('origin')}")

    rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v161.json").read_text(encoding="utf-8"))
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("failed") == 0 and rv.get("sample_size") == 240, f"synthetic={rv.get('synthetic')} human_review={rv.get('human_review')} failed={rv.get('failed')}")

    data = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes()
    pkg = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes()
    with (ROOT / "data" / "cijie_usage_notes.tsv").open(encoding="utf-8-sig", newline="") as fh:
        n_usage = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))
    add("usage_tsv_counts", n_usage == 1311 and data == pkg, f"rows={n_usage} synced={data == pkg}")

    manifest_p = ROOT / "dist_data" / "cijie-1.61.0" / "manifest.json"
    if manifest_p.exists():
        manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
        counts = manifest.get("counts", {})
        add("data_contract_v161", manifest.get("lexicon_version") == "1.61.0" and counts.get("usage_notes") == 1311 and counts.get("core_content") == 15753 and counts.get("content_provenance") == 15753, f"counts={counts}")
    else:
        add("data_contract_v161", False, "missing dist_data/cijie-1.61.0/manifest.json")
    stage_p = ROOT / "dist_data" / "cijie-1.61.0" / "stage_packs" / "manifest.json"
    if stage_p.exists():
        st = json.loads(stage_p.read_text(encoding="utf-8"))
        totals = st.get("totals", {})
        add("stage_packs_v161", st.get("version") == "1.61.0" and totals.get("rows") == 31100 and totals.get("with_core") == 31100 and totals.get("with_usage") == 10172, f"version={st.get('version')} totals={totals}")
    else:
        add("stage_packs_v161", False, "missing dist_data/cijie-1.61.0/stage_packs/manifest.json")

    for rel in ("CITATION.cff", ".zenodo.json"):
        p = ROOT / rel
        add(f"version_in_{rel}", p.exists() and "1.61.0" in p.read_text(encoding="utf-8"), rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.61.0"' in py or "version = '1.61.0'" in py, "pyproject 1.61.0")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)
