"""v1.55 文档一致性检查：防止当前状态文档与真实数据/版本号脱节。"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _version() -> str:
    text = (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return m.group(1) if m else "unknown"


def _counts() -> Dict[str, int]:
    with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        lexicon = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))
    core = sum(1 for _ in (ROOT / "data" / "cijie_core_content.tsv").open("r", encoding="utf-8-sig")) - 1
    sp = sum(1 for _ in (ROOT / "data" / "cijie_senses_phrases.tsv").open("r", encoding="utf-8-sig")) - 1
    usage = sum(1 for _ in (ROOT / "data" / "cijie_usage_notes.tsv").open("r", encoding="utf-8-sig")) - 1
    stage = 0
    sp_manifest = ROOT / "dist_data" / f"cijie-{_version()}" / "stage_packs" / "manifest.json"
    if not sp_manifest.exists():
        sp_manifest = ROOT / "dist_data" / "cijie-1.54.0" / "stage_packs" / "manifest.json"
    if sp_manifest.exists():
        stage = int(json.loads(sp_manifest.read_text(encoding="utf-8")).get("totals", {}).get("rows", 0))
    return {"lexicon": lexicon, "core": core, "senses_phrases": sp, "usage": usage, "stage_rows": stage}


def _fmt(n: int) -> str:
    return f"{n:,}"


def check() -> Dict[str, Any]:
    issues: List[Dict[str, str]] = []
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    counts = _counts()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    needed = {
        "lexicon": _fmt(counts["lexicon"]),
        "core": _fmt(counts["core"]),
        "senses_phrases": _fmt(counts["senses_phrases"]),
        "usage": _fmt(counts["usage"]),
        "stage_rows": _fmt(counts["stage_rows"]),
        "senses": "1,331",
        "phrases": "1,715",
    }
    missing = [f"{k}={v}" for k, v in needed.items() if v not in readme]
    add("readme_counts", not missing, "missing: " + ", ".join(missing) if missing else "all current counts present")

    # 只检查非历史块（以 `> **v1.` 开头的版本历史行允许出现历史数字）
    stale_phrases = ["15,745 词", "678 条原创", "15,433 词", "41 个原创", "eSpeak NG 1,104"]
    stale_hits: List[str] = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in stale_phrases:
            if phrase in line:
                stale_hits.append(f"README:{idx}:{phrase}")
        if "wordfreq" in line.lower():
            allowed = any(k in line for k in ("兼容", "不使用", "无 `wordfreq`", "历史", "旧工作流", "退出"))
            if not allowed:
                stale_hits.append(f"README:{idx}:wordfreq")
    add("readme_no_stale_current_claims", not stale_hits, "; ".join(stale_hits[:8]) if stale_hits else "no stale current-state phrases")

    # README 相对链接存在性
    broken: List[str] = []
    for m in re.finditer(r"\]\(([^)#]+)\)", readme):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (ROOT / target).exists():
            broken.append(target)
    add("readme_links_exist", not broken, "broken: " + ", ".join(sorted(set(broken))[:8]) if broken else "all relative links exist")

    lic = (ROOT / "LICENSE-DOCS.md").read_text(encoding="utf-8")
    ok = "wordfreq、eSpeak NG 等第三方组件" not in lic and "本项目默认路径不使用 wordfreq" in lic
    add("license_docs_no_stale_third_party", ok, "license third-party clause current" if ok else "LICENSE-DOCS still lists removed components")

    prov = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
    current = prov.split("## 7. 历史声明存档")[0]
    bad = [p for p in ("wordfreq 3.1.1", "15,745", "wordfreq、eSpeak") if p in current]
    add("provenance_current_matrix", not bad, "stale in current matrix: " + ", ".join(bad) if bad else "current matrix clean")

    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    cver = re.search(r"^version:\s*([^\s]+)", citation, re.M)
    cver_ok = bool(cver and cver.group(1).strip('"') == ver)
    abst = citation.split("abstract:", 1)[-1]
    abst_bad = [p for p in ("8,193", "G5 60.04%", "41 themes", "18 original") if p in abst]
    add("citation_version_and_abstract", cver_ok and not abst_bad, f"citation version={cver.group(1) if cver else 'missing'}, package={ver}; stale_abstract={abst_bad}")

    notice_ok = (ROOT / "NOTICE").read_bytes() == (ROOT / "src" / "cijie" / "NOTICE").read_bytes()
    add("notice_dual_copy_identical", notice_ok, "root and package NOTICE identical" if notice_ok else "NOTICE copies differ")

    for name in ("MODEL_CARD.md", "DATA_CARD.md", "REAL_VALIDATION_PLAYBOOK.md", "ROADMAP.md"):
        p = ROOT / "docs" / name
        add(f"doc_exists_{name}", p.exists() and p.stat().st_size > 500, str(p.relative_to(ROOT)))

    mc = (ROOT / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8") if (ROOT / "docs" / "MODEL_CARD.md").exists() else ""
    mc_ok = all(k in mc for k in ("不是官方课标", "synthetic=true", "高利害", "35.8%"))
    add("model_card_boundaries", mc_ok, "model card contains required boundary statements" if mc_ok else "model card missing boundary statements")

    zen = ROOT / ".zenodo.json"
    if zen.exists():
        try:
            z = json.loads(zen.read_text(encoding="utf-8"))
            z_ok = bool(z.get("title")) and bool(z.get("creators")) and str(z.get("version", "")) == ver
            add("zenodo_metadata", z_ok, f"zenodo version={z.get('version')} package={ver}")
        except json.JSONDecodeError as exc:
            add("zenodo_metadata", False, f"invalid json: {exc}")
    else:
        add("zenodo_metadata", False, ".zenodo.json missing")

    return {"ok": not issues, "version": ver, "counts": counts, "checks": checks, "issues": issues}


def main() -> int:
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())