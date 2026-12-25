"""v1.60 文档与产物一致性检查：G7 内容全量补齐、审计报告、数据契约与诚实边界。"""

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
    add("version_is_1_60_0", ver == "1.60.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.60 当前版本")]
    add("readme_v160_current_block", bool(cur_lines), "README 含 v1.60 当前版本块" if cur_lines else "README 缺 v1.60 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "1.60.0", "1,846", "15,753", "100%", "synthetic=true / human_review=false",
        "不是官方课标", "没有真实学生数据", "docs/UPGRADE_NOTES_v1.60.md",
        "reports/v1.18/RELEASE_REPORT_v1.60.0.md", "tests/test_v60.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v160_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.60 block tokens present")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "no overclaims in current README")

    docs = {
        "docs/UPGRADE_NOTES_v1.60.md": ["1.60.0", "15,753", "1,846", "synthetic=true / human_review=false", "不是真人", "不宣称绝对零法律风险"],
        "reports/v1.18/RELEASE_REPORT_v1.60.0.md": ["1.60.0", "15,753", "439", "synthetic=true / human_review=false", "没有真实学生数据"],
        "docs/ROADMAP.md": ["v1.60 — G7 核心内容全量补齐版（当前版本）", "待真实数据", "当前版本"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 300, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    add("changelog_v160", "## [1.60.0] — 2026-12-25" in changelog, "CHANGELOG 含 1.60.0 条目")

    q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v160.json").read_text(encoding="utf-8"))
    add("quality_audit_v160", q.get("version") == "1.60.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    core = q.get("core", {})
    add("audit_core_full", core.get("entries") == 15753 and core.get("missing") == 0 and set(core.get("coverage_by_band", {}).values()) == {1.0}, f"entries={core.get('entries')} missing={core.get('missing')}")
    add("audit_no_dup_examples", core.get("duplicate_examples") == [], f"dups={len(core.get('duplicate_examples', []))}")
    rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v160.json").read_text(encoding="utf-8"))
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("failed") == 0 and rv.get("sample_size") == 384, f"synthetic={rv.get('synthetic')} human_review={rv.get('human_review')} failed={rv.get('failed')}")

    with (ROOT / "data" / "cijie_core_content.tsv").open(encoding="utf-8-sig", newline="") as fh:
        n_core = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))
    with (ROOT / "data" / "cijie_core_provenance.tsv").open(encoding="utf-8-sig", newline="") as fh:
        n_prov = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))
    add("tsv_counts", n_core == 15753 and n_prov == 15753, f"core={n_core} provenance={n_prov}")

    manifest_p = ROOT / "dist_data" / "cijie-1.60.0" / "manifest.json"
    if manifest_p.exists():
        manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
        counts = manifest.get("counts", {})
        add("data_contract_v160", counts.get("lexicon") == 15753 and counts.get("core_content") == 15753 and counts.get("content_provenance") == 15753, f"counts={counts}")
    else:
        add("data_contract_v160", False, "missing dist_data/cijie-1.60.0/manifest.json")
    stage_p = ROOT / "dist_data" / "cijie-1.60.0" / "stage_packs" / "manifest.json"
    if stage_p.exists():
        st = json.loads(stage_p.read_text(encoding="utf-8"))
        add("stage_packs_v160", st.get("version") == "1.60.0" and st.get("totals", {}).get("rows") == 31100 and st.get("totals", {}).get("with_core") == 31100, f"version={st.get('version')} totals={st.get('totals')}")
    else:
        add("stage_packs_v160", False, "missing dist_data/cijie-1.60.0/stage_packs/manifest.json")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)