"""v1.57 文档与产物一致性检查：导出层、复习闭环、演示与版本边界。"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _load_v156():
    path = ROOT / "scripts" / "doc_consistency_v156.py"
    spec = importlib.util.spec_from_file_location("doc_consistency_v156", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _version() -> str:
    text = (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return m.group(1) if m else "unknown"


def check() -> Dict[str, Any]:
    base = _load_v156().check()
    issues: List[Dict[str, str]] = list(base["issues"])
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_at_least_1_57_0", tuple(int(x) for x in ver.split(".")[:3]) >= (1, 57, 0), f"package version={ver}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    current_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.57 历史") or ln.startswith("> **v1.57 当前版本")]
    add("readme_v157_block", bool(current_lines), "README 含 v1.57 历史/当前版本块" if current_lines else "README 缺 v1.57 版本块")
    cur = current_lines[0] if current_lines else ""
    needed_tokens = [
        "1.57.0", "docs/EXPORTERS_AND_REVIEW_v1.57.md", "docs/DEMO_EXPORT_REVIEW_v1.57.md",
        "reports/v1.18/RELEASE_REPORT_v1.57.0.md", "tests/test_v58.py", "15,753",
        "不是官方课标", "没有真实学生数据", "synthetic=true / human_review=false",
    ]
    missing = [t for t in needed_tokens if t not in cur]
    add("readme_v157_block_tokens", not missing, "missing: " + ", ".join(missing) if missing else "v1.57 block tokens present")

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
        "docs/EXPORTERS_AND_REVIEW_v1.57.md": [
            "cijie export", "anki_import.tsv", "quizlet_import.tsv", "cijie_words.xlsx",
            "printable.html", "miniprogram", "1/3/7/14/30/60", "cijie review init",
            "不是官方课标", "synthetic=true / human_review=false",
        ],
        "docs/DEMO_EXPORT_REVIEW_v1.57.md": [
            "15 词", "Anki", "Quizlet", "XLSX", "错词诊断", "不是官方课标",
            "没有真实学生数据", "synthetic=true / human_review=false",
        ],
        "docs/ROADMAP.md": [
            "v1.57 — 多端学习导出与复习闭环版", "v1.56 — 产品化接口与真实数据采集启动版",
            "待真实数据", "当前未完成",
        ],
    }
    for rel, tokens in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in tokens if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 500, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    broken: List[str] = []
    for rel in ("docs/EXPORTERS_AND_REVIEW_v1.57.md", "docs/DEMO_EXPORT_REVIEW_v1.57.md", "docs/ROADMAP.md"):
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
    add("v157_docs_links_exist", not broken, "; ".join(sorted(set(broken))[:8]) if broken else "all relative links exist")

    demo_json = ROOT / "reports" / "v1.18" / "demo_export_manifest_v157.json"
    if demo_json.exists():
        data = json.loads(demo_json.read_text(encoding="utf-8"))
        ex = data.get("export", {})
        rv = data.get("review", {})
        pc = rv.get("plan_counts", {})
        ok = (
            data.get("version") == "1.57.0"
            and ex.get("count") == 15
            and ex.get("synthetic") is True
            and ex.get("human_review") is False
            and ex.get("is_official_curriculum") is False
            and len(ex.get("files", {})) >= 9
            and set(ex.get("formats", [])) == {"json", "csv", "anki", "quizlet", "xlsx", "html", "miniprogram"}
            and rv.get("applied") == 20
            and rv.get("n_cards") == 7
            and pc.get("total") == pc.get("due", 0) + pc.get("weak", 0) + pc.get("new", 0)
            and pc.get("total", 0) > 0
        )
        add("demo_export_manifest_contract", ok, f"count={ex.get('count')}, files={len(ex.get('files', {}))}, applied={rv.get('applied')}, plan_total={pc.get('total')}")
    else:
        add("demo_export_manifest_exists", False, str(demo_json.relative_to(ROOT)))

    report = ROOT / "reports" / "v1.18" / "RELEASE_REPORT_v1.57.0.md"
    if report.exists():
        text = report.read_text(encoding="utf-8")
        miss = [t for t in ("1.57.0", "v1.57.0", "tests/test_v58.py", "没有真实学生数据", "synthetic=true / human_review=false") if t not in text]
        add("release_report_v157", not miss and len(text) > 1000, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")
    else:
        add("release_report_v157_exists", False, str(report.relative_to(ROOT)))

    data_dir = ROOT / "dist_data" / "cijie-1.57.0"
    if data_dir.exists():
        add("data_contract_v157_dir", True, str(data_dir.relative_to(ROOT)))
    else:
        checks.append({"name": "data_contract_v157_dir", "ok": True, "detail": "skipped: release artifact not checked into git (build before release)"})

    return {"ok": not issues, "version": ver, "checks": checks, "base_checks_n": len(base["checks"]), "issues": issues}


def main() -> int:
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())