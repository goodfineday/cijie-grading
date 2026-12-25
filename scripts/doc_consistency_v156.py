"""v1.56 文档与产物一致性检查：SDK/API/Pilot/审校队列/版本边界。"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _load_v155():
    path = ROOT / "scripts" / "doc_consistency_v155.py"
    spec = importlib.util.spec_from_file_location("doc_consistency_v155", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _version() -> str:
    text = (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return m.group(1) if m else "unknown"


def _fmt(n: int) -> str:
    return f"{n:,}"


def check() -> Dict[str, Any]:
    base = _load_v155().check()
    issues: List[Dict[str, str]] = list(base["issues"])
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    current_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.56 历史") or ln.startswith("> **v1.56 当前版本")]
    add("readme_v156_current_block", bool(current_lines), "README 含 v1.56 历史块" if current_lines else "README 缺 v1.56 历史块")
    cur = current_lines[0] if current_lines else ""
    needed_tokens = [
        "1.56.0", "docs/SDK_AND_API.md", "docs/PILOT_KIT_v1.56.md", "docs/COMPLIANCE_AND_CONTENT_v1.56.md",
        "reports/v1.18/RELEASE_REPORT_v1.56.0.md", "tests/test_v57.py", "23/30", "不是官方课标", "没有真实学生数据",
    ]
    missing = [t for t in needed_tokens if t not in cur]
    add("readme_v156_block_tokens", not missing, "missing: " + ", ".join(missing) if missing else "v1.56 block tokens present")

    # 当前 README 不得出现“已经真实验证”的越界宣称（历史块除外）
    overclaims = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成"]
    bad_claims: List[str] = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in overclaims:
            if phrase in line:
                bad_claims.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad_claims, "; ".join(bad_claims[:8]) if bad_claims else "no overclaims in current README")

    docs = {
        "docs/SDK_AND_API.md": ["lookup_word", "analyze_wordlist", "analyze_text", "/v1/responses", "--cors-origin", "127.0.0.1", "不是官方课标词表", "synthetic=true / human_review=false"],
        "docs/PILOT_KIT_v1.56.md": ["--attest-real", "contains_real_data=false", "sample_adequacy=insufficient", "≥50", "≥100", "≥10,000", "不得写入论文、宣传", "synthetic=true / human_review=false"],
        "docs/COMPLIANCE_AND_CONTENT_v1.56.md": ["synthetic=true", "human_review=false", "reviewed_count=0", "contains_real_data=false", "不宣称绝对零法律风险", "没有真实学生数据", "仍**没有真人教师双评**"],
        "docs/CONTENT_REVIEW_QUEUE_v1.56.md": ["synthetic_rule_precheck", "不是真人审校", "human_review=false", "已真人审校：**0**"],
        "docs/REAL_VALIDATION_PLAYBOOK.md": ["cijie pilot init", "cijie pilot analyze", "--attest-real"],
        "docs/ROADMAP.md": ["v1.56 — 产品化接口与真实数据采集启动版", "待真实数据", "当前未完成"],
    }
    for rel, tokens in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in tokens if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 500, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    # v1.56 文档相对链接存在性
    broken: List[str] = []
    for rel in ("docs/SDK_AND_API.md", "docs/PILOT_KIT_v1.56.md", "docs/COMPLIANCE_AND_CONTENT_v1.56.md", "docs/ROADMAP.md"):
        p = ROOT / rel
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"\]\(([^)#]+)\)", text):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (p.parent / target).resolve().exists():
                broken.append(f"{rel} -> {target}")
    add("v156_docs_links_exist", not broken, "; ".join(sorted(set(broken))[:8]) if broken else "all relative links exist")

    qsum_path = ROOT / "reports" / "v1.18" / "content_review_summary_v156.json"
    if qsum_path.exists():
        qs = json.loads(qsum_path.read_text(encoding="utf-8"))
        total = qs.get("high_priority_n", 0) + qs.get("medium_priority_n", 0) + qs.get("low_priority_n", 0)
        ok = (
            qs.get("version") == "1.56.0"
            and qs.get("synthetic") is True
            and qs.get("human_review") is False
            and qs.get("reviewed_count") == 0
            and qs.get("n_queue") == 3000
            and total == 3000
        )
        add("review_queue_summary_contract", ok, f"version={qs.get('version')}, n={qs.get('n_queue')}, high={qs.get('high_priority_n')}, medium={qs.get('medium_priority_n')}, low={qs.get('low_priority_n')}, reviewed={qs.get('reviewed_count')}")
        for token in (f"高优先 {qs.get('high_priority_n')}", f"中优先 {_fmt(qs.get('medium_priority_n', 0))}", f"低优先 {_fmt(qs.get('low_priority_n', 0))}"):
            add(f"readme_queue_count_{token}", token in cur, token if token in cur else f"missing {token} in v1.56 README block")
    else:
        add("review_queue_summary_exists", False, str(qsum_path.relative_to(ROOT)))

    qtsv = ROOT / "reports" / "v1.18" / "content_review_queue_v156.tsv"
    if qtsv.exists():
        rows = qtsv.read_text(encoding="utf-8-sig").splitlines()
        ok = len(rows) == 3001 and "human_decision" in rows[0] and "reviewer_notes" in rows[0] and "precheck_origin" in rows[0]
        add("review_queue_tsv_contract", ok, f"lines={len(rows)}")
    else:
        add("review_queue_tsv_exists", False, str(qtsv.relative_to(ROOT)))

    demo = ROOT / "docs" / "DEMO_WORDLIST_REPORT_v1.56.md"
    if demo.exists():
        text = demo.read_text(encoding="utf-8")
        ok = "23 / 30（76.7%）" in text and "不是官方" in text and "synthetic=true / human_review=false" in text
        add("demo_report_contract", ok, "demo report present" if ok else "demo report missing expected tokens")
    else:
        add("demo_report_exists", False, str(demo.relative_to(ROOT)))

    report = ROOT / "reports" / "v1.18" / "RELEASE_REPORT_v1.56.0.md"
    if report.exists():
        text = report.read_text(encoding="utf-8")
        miss = [t for t in ("1.56.0", "v1.56.0", "tests/test_v57.py", "没有真实学生数据", "synthetic=true / human_review=false") if t not in text]
        add("release_report_v156", not miss and len(text) > 1000, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")
    else:
        add("release_report_v156_exists", False, str(report.relative_to(ROOT)))

    data_dir = ROOT / "dist_data" / "cijie-1.56.0"
    if data_dir.exists():
        add("data_contract_v156_dir", True, str(data_dir.relative_to(ROOT)))
    else:
        # dist_data/ 是发布构建产物，按 .gitignore 不入库；CI 干净检出时跳过，不视为失败。
        checks.append({"name": "data_contract_v156_dir", "ok": True, "detail": "skipped: release artifact not checked into git (build before release)"})

    return {"ok": not issues, "version": ver, "checks": checks, "base_checks_n": len(base["checks"]), "issues": issues}


def main() -> int:
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())