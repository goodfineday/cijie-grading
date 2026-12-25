"""v1.63 文档与产物一致性检查：版本、译文全覆盖、报告、数据契约、学习包与诚实边界。"""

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
    add("version_is_1_63_0", ver == "1.63.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.63 当前版本")]
    add("readme_v163_current_block", bool(cur_lines), "README 含 v1.63 当前版本块" if cur_lines else "README 缺 v1.63 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "1.63.0", "15,753", "1,311", "1,079", "example_zh", "100%", "99.35%",
        "synthetic=true / human_review=false", "不是官方课标", "没有真实学生数据",
        "docs/UPGRADE_NOTES_v1.63.md", "reports/v1.18/RELEASE_REPORT_v1.63.0.md", "tests/test_v63.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v163_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.63 block tokens present")

    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险"]
    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "no overclaims in current README")

    docs = {
        "docs/UPGRADE_NOTES_v1.63.md": ["1.63.0", "15,753", "1,311", "example_zh", "不是真人", "不宣称绝对零法律风险"],
        "reports/v1.18/RELEASE_REPORT_v1.63.0.md": ["1.63.0", "17,064", "15,753", "1,311", "synthetic=true / human_review=false", "没有真实学生数据"],
        "docs/ROADMAP.md": ["v1.63 — 原创例句中文译文全覆盖与例句质量优化版（当前版本）", "待真实数据", "example_zh"],
        "docs/DATA_CARD.md": ["v1.63", "1.63.0", "15,753", "1,311", "example_zh", "human_review=false"],
        "docs/MODEL_CARD.md": ["v1.63", "1.63.0", "15,753", "1,311", "example_zh", "human_review=false"],
        "docs/SDK_AND_API.md": ["v1.63", "1.63.0", "1,311", "example_zh", 'policy="v1.59"'],
        "docs/LEXICON.md": ["v1.63", "15,753", "1,311", "example_zh"],
        "docs/GRADE_ALIGNMENT.md": ["v1.63", "99.35%", "37.90"],
        "docs/PROVENANCE.md": ["v1.63", "15,753", "1,311", "example_zh", "human_review=false"],
        "CHANGELOG.md": ["## [1.63.0] — 2026-12-26", "1,311", "15,753", "example_zh"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 500, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v163.json").read_text(encoding="utf-8"))
    add("quality_audit_v163", q.get("version") == "1.63.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    add("audit_core_coverage", q["core_layer"]["with_example_zh"] == 15753 and q["core_layer"]["checks_failed"] == 0 and q["core_layer"]["translation_coverage"] == 1.0, f"with_zh={q['core_layer']['with_example_zh']} failed={q['core_layer']['checks_failed']}")
    add("audit_usage_coverage", q["usage_layer"]["with_example_zh"] == 1311 and q["usage_layer"]["checks_failed"] == 0 and q["usage_layer"]["translation_coverage"] == 1.0, f"with_zh={q['usage_layer']['with_example_zh']} failed={q['usage_layer']['checks_failed']}")
    add("audit_duplicates", q["core_layer"]["duplicate_examples_n"] == 0 and q["usage_layer"]["duplicate_examples_n"] == 0, f"core_dup_ex={q['core_layer']['duplicate_examples_n']} usage_dup_ex={q['usage_layer']['duplicate_examples_n']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False, f"translator={q['provenance']['translator'][:40]}")

    rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v163.json").read_text(encoding="utf-8"))
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv["core"]["failed"] == 0 and rv["usage"]["failed"] == 0 and rv["sample_size"] == 17064, f"sample={rv.get('sample_size')} core_fail={rv['core']['failed']} usage_fail={rv['usage']['failed']}")

    with (ROOT / "data" / "cijie_core_content.tsv").open(encoding="utf-8-sig", newline="") as fh:
        core = list(csv.DictReader(fh, delimiter="\t"))
    with (ROOT / "data" / "cijie_usage_notes.tsv").open(encoding="utf-8-sig", newline="") as fh:
        usage = list(csv.DictReader(fh, delimiter="\t"))
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes()
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes()
    add("core_tsv_translations", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core), f"rows={len(core)}")
    add("usage_tsv_translations", len(usage) == 1311 and all((r.get("example_zh") or "").strip() for r in usage) and data_usage == pkg_usage, f"rows={len(usage)} synced={data_usage == pkg_usage}")

    dist = ROOT / "dist_data" / "cijie-1.63.0"
    manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
    counts = manifest.get("counts", {})
    add("data_contract_v163", manifest.get("lexicon_version") == "1.63.0" and counts.get("usage_notes") == 1311 and counts.get("core_content") == 15753 and counts.get("content_provenance") == 15753, f"counts={counts}")
    lex_ok = True
    for line in (dist / "lexicon.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        if not (d.get("content") or {}).get("example_zh"):
            lex_ok = False
            break
    add("contract_example_zh", lex_ok, "all lexicon content.example_zh present")
    st = json.loads((dist / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
    add("stage_packs_v163", st.get("version") == "1.63.0" and st.get("totals") == {"presets": 11, "rows": 31100, "with_core": 31100, "with_sense": 7736, "with_phrase": 5493, "with_usage": 10123}, f"version={st.get('version')} totals={st.get('totals')}")
    tsv_head = (dist / "stage_packs" / "primary_basic.tsv").read_text(encoding="utf-8-sig").splitlines()[0]
    add("stage_packs_example_zh_column", "\texample_zh\t" in tsv_head, tsv_head)

    notice_root = ROOT / "NOTICE"
    notice_dist = dist / "NOTICE"
    notice_pkg = ROOT / "src" / "cijie" / "NOTICE"
    notice_ok = notice_root.exists() and notice_dist.exists() and notice_pkg.exists() and notice_root.read_bytes() == notice_dist.read_bytes() == notice_pkg.read_bytes()
    add("notice_synced", notice_ok, "root == dist_data == package")
    nt = notice_root.read_text(encoding="utf-8") if notice_root.exists() else ""
    add("notice_current", all(t in nt for t in ("v1.63.0", "example_zh", "synthetic=true / human_review=false", "CiJie Original Content License 1.0")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        p = ROOT / rel
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        add(f"version_in_{rel}", "1.63.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.63.0"' in py or "version = '1.63.0'" in py, "pyproject 1.63.0")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)