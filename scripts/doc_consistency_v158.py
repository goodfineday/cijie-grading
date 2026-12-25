"""v1.58 文档与产物一致性检查：复习/导出修复、现代主题预设、同形词与发布边界。"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _load_v157():
    path = ROOT / "scripts" / "doc_consistency_v157.py"
    spec = importlib.util.spec_from_file_location("doc_consistency_v157", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _version() -> str:
    text = (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return m.group(1) if m else "unknown"


def check() -> Dict[str, Any]:
    base = _load_v157().check()
    issues: List[Dict[str, str]] = list(base["issues"])
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_58_0", ver == "1.58.0", f"package version={ver}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    current_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.58 当前版本")]
    add("readme_v158_current_block", bool(current_lines), "README 含 v1.58 当前版本块" if current_lines else "README 缺 v1.58 当前版本块")
    cur = current_lines[0] if current_lines else ""
    needed_tokens = [
        "1.58.0", "docs/UPGRADE_NOTES_v1.58.md", "reports/v1.18/RELEASE_REPORT_v1.58.0.md",
        "tests/test_v58.py", "15,753", "13,907", "不是官方课标", "没有真实学生数据",
        "synthetic=true / human_review=false",
    ]
    missing = [t for t in needed_tokens if t not in cur]
    add("readme_v158_block_tokens", not missing, "missing: " + ", ".join(missing) if missing else "v1.58 block tokens present")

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
        "docs/UPGRADE_NOTES_v1.58.md": [
            "PRESET_BAND_QUOTAS_V158", "content_overrides_v158", "modern_all_covered=true",
            "不是官方课标", "synthetic=true / human_review=false", "没有真实学生数据",
        ],
        "docs/ROADMAP.md": [
            "v1.58 — 正确性修复、现代主题学段覆盖与同形词原创内容（当前版本）",
            "v1.57 — 多端学习导出与复习闭环版", "待真实数据", "当前未完成",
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
    for rel in ("docs/UPGRADE_NOTES_v1.58.md", "docs/ROADMAP.md"):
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
    add("v158_docs_links_exist", not broken, "; ".join(sorted(set(broken))[:8]) if broken else "all relative links exist")

    audit_path = ROOT / "reports" / "v1.18" / "upgrade_audit_v158.json"
    if audit_path.exists():
        data = json.loads(audit_path.read_text(encoding="utf-8"))
        ok = (
            data.get("version") == "1.58.0"
            and data.get("synthetic") is True
            and data.get("human_review") is False
            and data.get("is_official_curriculum") is False
            and data.get("lexicon", {}).get("rows") == 15753
            and data.get("lexicon", {}).get("ipa_missing") == []
            and data.get("core_content", {}).get("entries") == 13907
            and data.get("core_content", {}).get("duplicate_core_examples") == 0
            and data.get("core_content", {}).get("duplicates_all") == 0
            and data.get("homographs", {}).get("passed") == 17
            and data.get("provenance", {}).get("override_rows") == 17
            and data.get("modern_all_covered") is True
            and all(data.get("senior_core_excludes_archaic", {}).values())
        )
        add("upgrade_audit_v158_contract", ok, f"homographs={data.get('homographs', {}).get('passed')}/17, modern_all_covered={data.get('modern_all_covered')}, duplicates_all={data.get('core_content', {}).get('duplicates_all')}")
    else:
        add("upgrade_audit_v158_exists", False, str(audit_path.relative_to(ROOT)))

    report = ROOT / "reports" / "v1.18" / "RELEASE_REPORT_v1.58.0.md"
    if report.exists():
        text = report.read_text(encoding="utf-8")
        miss = [t for t in ("1.58.0", "v1.58.0", "tests/test_v58.py", "没有真实学生数据", "synthetic=true / human_review=false", "17") if t not in text]
        add("release_report_v158", not miss and len(text) > 1000, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")
    else:
        add("release_report_v158_exists", False, str(report.relative_to(ROOT)))

    data_dir = ROOT / "dist_data" / "cijie-1.58.0"
    if data_dir.exists():
        manifest = json.loads((data_dir / "manifest.json").read_text(encoding="utf-8"))
        stage = json.loads((data_dir / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        ok = (
            manifest.get("lexicon_version") == "1.58.0"
            and manifest.get("counts", {}).get("senses_phrases") == 3046
            and manifest.get("counts", {}).get("usage_notes") == 758
            and stage.get("version") == "1.58.0"
            and stage.get("totals", {}).get("rows") == 31100
            and stage.get("totals", {}).get("with_sense") == 7531
            and stage.get("totals", {}).get("with_phrase") == 5320
            and stage.get("totals", {}).get("with_usage") == 4915
        )
        add("data_contract_v158", ok, f"manifest_version={manifest.get('lexicon_version')}, stage_rows={stage.get('totals', {}).get('rows')}")
    else:
        add("data_contract_v158_dir", False, str(data_dir.relative_to(ROOT)))

    return {"ok": not issues, "version": ver, "checks": checks, "base_checks_n": len(base["checks"]), "issues": issues}


def main() -> int:
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
