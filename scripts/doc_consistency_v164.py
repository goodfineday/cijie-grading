"""v1.64 文档与产物一致性检查：版本、扩容计数、译文审计、逐条留痕、数据契约与诚实边界。"""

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


def check() -> dict:
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_64_0", ver == "1.64.0", f"package version={ver}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.64 当前版本")]
    add("readme_v164_current_block", bool(cur_lines), "README 含 v1.64 当前版本块" if cur_lines else "README 缺 v1.64 当前版本块")
    cur = cur_lines[0] if cur_lines else ""
    tokens = [
        "1.64.0", "15,753", "1,875", "1,643", "3,046", "8,767", "8,347", "52.99%", "80.0%",
        "35 篇", "example_zh", "100%", "99.35%", "synthetic=true / human_review=false",
        "不是官方课标", "没有真实学生数据", "docs/UPGRADE_NOTES_v1.64.md",
        "reports/v1.18/RELEASE_REPORT_v1.64.0.md", "tests/test_v64.py",
    ]
    miss = [t for t in tokens if t not in cur]
    add("readme_v164_block_tokens", not miss, "missing: " + ", ".join(miss) if miss else "v1.64 block tokens present")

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
        "docs/UPGRADE_NOTES_v1.64.md": ["1.64.0", "15,753", "1,875", "3,046", "52.99%", "35 篇", "不是真人", "不宣称绝对零法律风险"],
        "reports/v1.18/RELEASE_REPORT_v1.64.0.md": ["1.64.0", "20,709", "15,753", "1,875", "3,046", "synthetic=true / human_review=false", "没有真实学生数据"],
        "docs/ROADMAP.md": ["v1.64 — 内容深度、全量译文与逐条审校留痕版（当前版本）", "待真实数据", "52.99%"],
        "docs/DATA_CARD.md": ["v1.64", "1.64.0", "15,753", "1,875", "3,046", "52.99%", "human_review=false"],
        "docs/MODEL_CARD.md": ["v1.64", "1.64.0", "15,753", "1,875", "3,046", "52.99%", "human_review=false"],
        "docs/SDK_AND_API.md": ["v1.64", "1.64.0", "1,875", "3,046", "52.99%", "example_zh", 'policy="v1.59"'],
        "docs/LEXICON.md": ["v1.64", "15,753", "1,875", "3,046", "example_zh", "20,709"],
        "docs/GRADE_ALIGNMENT.md": ["v1.64", "99.35%", "37.90", "8,767"],
        "docs/PROVENANCE.md": ["v1.64", "15,753", "1,875", "3,046", "human_review=false", "不宣称绝对零法律风险"],
        "docs/HUMAN_PILOT_PROTOCOL_v1.64.md": ["尚未执行", "知情同意", "ICC", "不得"],
        "docs/COMPLIANCE_AND_CONTENT_v1.64.md": ["不是律师意见", "不宣称绝对零法律风险", "IPA", "版权存证", "软件著作权", "商标"],
        "docs/CONTENT_REVIEW_TRAIL_v1.64.md": ["20,709", "synthetic=true", "human_review=false", "不是真人审校"],
        "CHANGELOG.md": ["## [1.64.0] — 2026-12-26", "1,875", "3,046", "8,767", "35 篇", "20,709"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 300, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v164.json").read_text(encoding="utf-8"))
    add("quality_audit_v164", q.get("version") == "1.64.0" and q.get("passed") is True, f"version={q.get('version')} passed={q.get('passed')}")
    cl, ul, sl = q["core_layer"], q["usage_layer"], q["senses_phrases_layer"]
    add("audit_core", cl["with_example_zh"] == 15753 and cl["checks_failed"] == 0 and cl["duplicate_examples_n"] == 0 and cl["duplicate_zh_n"] == 0,
        f"zh={cl['with_example_zh']} failed={cl['checks_failed']} dup_ex={cl['duplicate_examples_n']} dup_zh={cl['duplicate_zh_n']}")
    add("audit_usage", ul["notes"] == 1875 and ul["words_covered"] == 1643 and ul["with_example_zh"] == 1875 and ul["checks_failed"] == 0,
        f"notes={ul['notes']} words={ul['words_covered']} zh={ul['with_example_zh']} failed={ul['checks_failed']}")
    add("audit_senses_phrases", sl["entries"] == 3046 and sl["with_example_zh"] == 3046 and sl["unique_zh"] == 3046 and sl["checks_failed"] == 0,
        f"entries={sl['entries']} zh={sl['with_example_zh']} unique={sl['unique_zh']} failed={sl['checks_failed']}")
    add("audit_provenance_honest", q["provenance"]["synthetic"] is True and q["provenance"]["human_review"] is False, f"translator={q['provenance']['translator'][:60]}")

    rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v164.json").read_text(encoding="utf-8"))
    add("ai_review_honest", rv.get("synthetic") is True and rv.get("human_review") is False and rv.get("sample_size") == 20674
        and rv["core"]["failed"] == 0 and rv["usage"]["failed"] == 0 and rv["senses_phrases"]["failed"] == 0,
        f"sample={rv.get('sample_size')} core_fail={rv['core']['failed']} usage_fail={rv['usage']['failed']} sp_fail={rv['senses_phrases']['failed']}")

    trail = json.loads((ROOT / "reports" / "v1.18" / "content_review_summary_v164.json").read_text(encoding="utf-8"))
    add("review_trail_summary", trail.get("total_items") == 20709 and trail.get("verdicts") == {"pass_rubric": 20709}
        and trail.get("synthetic") is True and trail.get("human_review") is False and trail.get("reviewer_type") == "ai_simulated_teacher",
        f"total={trail.get('total_items')} verdicts={trail.get('verdicts')} reviewer={trail.get('reviewer_type')}")
    ledger = _tsv("reports/v1.18/content_review_ledger_v164.tsv")
    add("review_trail_ledger", len(ledger) == 20709 and all(r["synthetic"] == "true" and r["human_review"] == "false" and r["verdict"] == "pass_rubric" for r in ledger),
        f"rows={len(ledger)}")

    cq = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v164.json").read_text(encoding="utf-8"))
    add("content_quality_v164", cq.get("version") == "1.64.0" and cq.get("usage_notes_entries") == 1875 and cq.get("usage_notes_words") == 1643
        and cq.get("usage_top2000_coverage", 0) >= 0.8 and cq.get("topic_rows") == 8767 and cq.get("topic_words_tagged") == 8347
        and cq.get("passages_n") == 35 and cq.get("passages_with_zh") == 35 and cq.get("core_duplicate_examples") == 0,
        f"usage={cq.get('usage_notes_entries')} top2000={cq.get('usage_top2000_coverage')} topics={cq.get('topic_rows')} passages={cq.get('passages_n')}")

    h = json.loads((ROOT / "reports" / "v1.18" / "project_health_v164.json").read_text(encoding="utf-8"))
    add("health_v164", h.get("version") == "1.64.0" and h["example_translations"]["core_with_example_zh"] == 15753
        and h["example_translations"]["usage_with_example_zh"] == 1875 and h["example_translations"]["audit_passed"] is True
        and h["topics"]["n_rows"] == 8767 and h["topics"]["n_words"] == 8347,
        f"version={h.get('version')} topics={h['topics']['n_rows']}/{h['topics']['n_words']}")

    core = _tsv("data/cijie_core_content.tsv")
    usage = _tsv("data/cijie_usage_notes.tsv")
    sp = _tsv("data/cijie_senses_phrases.tsv")
    add("core_tsv", len(core) == 15753 and all((r.get("example_zh") or "").strip() for r in core) and len({r["example_zh"] for r in core}) == 15753,
        f"rows={len(core)} unique_zh={len({r['example_zh'] for r in core})}")
    data_usage = (ROOT / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    pkg_usage = (ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv").read_bytes().replace(b"\r\n", b"\n")
    add("usage_tsv", len(usage) == 1875 and all((r.get("example_zh") or "").strip() for r in usage) and data_usage == pkg_usage,
        f"rows={len(usage)} synced={data_usage == pkg_usage}")
    add("senses_phrases_tsv", len(sp) == 3046 and all((r.get("example_zh") or "").strip() for r in sp) and len({r["example_zh"] for r in sp}) == 3046,
        f"rows={len(sp)} unique_zh={len({r['example_zh'] for r in sp})}")

    dist = ROOT / "dist_data" / "cijie-1.64.0"
    manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
    counts = manifest.get("counts", {})
    add("data_contract_v164", manifest.get("lexicon_version") == "1.64.0" and counts.get("usage_notes") == 1875
        and counts.get("core_content") == 15753 and counts.get("word_topics") == 8767 and counts.get("senses_phrases") == 3046,
        f"counts={counts}")
    st = json.loads((dist / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
    add("stage_packs_v164", st.get("version") == "1.64.0" and st["totals"]["rows"] == 31100 and st["totals"]["with_core"] == 31100
        and st["totals"]["with_sense"] == 7736 and st["totals"]["with_phrase"] == 5493 and st["totals"]["with_usage"] == 15002,
        f"version={st.get('version')} totals={st.get('totals')}")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nd = (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    np_ = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    add("notice_synced", nr == nd == np_, "root == dist_data == package")
    nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
    add("notice_current", all(t in nt for t in ("v1.64.0", "1,875", "3,046", "8,767", "35 篇", "example_zh", "synthetic=true / human_review=false")), "NOTICE current tokens")

    for rel in ("CITATION.cff", ".zenodo.json"):
        text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).exists() else ""
        add(f"version_in_{rel}", "1.64.0" in text, rel)
        add(f"license_in_{rel}", "other-open" in text, rel)
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("version_in_pyproject", 'version = "1.64.0"' in py, "pyproject 1.64.0")

    return {"version": ver, "checks": checks, "issues": issues, "ok": not issues}


if __name__ == "__main__":
    out = check()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)