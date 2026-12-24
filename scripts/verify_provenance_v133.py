"""v1.33 来源与许可自检：把“哪些是自有、哪些是第三方工具/数据”变成可执行断言。

检查项：
1) 默认词库的 zipf 来源仅允许自有来源；IPA 来源仅允许已声明来源；
2) clean-room 词库 ipa 列必须全空、ipa_source 全为 clean_room_none；
3) 原创语料目录与 manifest 数量一致；
4) 仓库源码中不出现 wordfreq 的 import/运行调用；
5) 输出 reports/v1.18/provenance_v133.json。
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_ZIPF_SOURCES = {"own_profile", "own_modern_supplement", "own_morph_backoff", "fallback_1"}
ALLOWED_IPA_SOURCES = {
    "cmudict_ipa",
    "cmudict_spelling_variant",
    "misaki_lexicon_ipa",
    "cijie_morph_ipa",
    "cijie_rule_ipa",
    "cijie_manual_ipa",
    "affix_composed_approx",
}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    zc = Counter(r["zipf_source"] for r in lex)
    ic = Counter(r["ipa_source"] for r in lex)
    add("default_zipf_sources", set(zc) <= ALLOWED_ZIPF_SOURCES, str(dict(zc)))
    add("default_ipa_sources_declared", set(ic) <= ALLOWED_IPA_SOURCES, str(dict(ic)))
    add("default_ipa_coverage", sum(1 for r in lex if r.get("ipa", "").strip()) / max(1, len(lex)) > 0.99, f"{len(lex)} rows")

    clean_path = ROOT / "data" / "cijie_lexicon_clean.tsv"
    if clean_path.exists():
        clean = read_tsv(clean_path)
        ok = all(not r.get("ipa", "").strip() and r.get("ipa_source") == "clean_room_none" for r in clean)
        add("clean_room_no_external_ipa", ok, f"{len(clean)} rows")
        add("clean_room_same_wordset", {r["word"] for r in clean} == {r["word"] for r in lex}, f"{len(clean)} vs {len(lex)}")
    else:
        add("clean_room_no_external_ipa", False, "data/cijie_lexicon_clean.tsv missing")

    manifest = ROOT / "data" / "own_corpus" / "manifest.tsv"
    if manifest.exists():
        mrows = read_tsv(manifest)
        texts = sorted((ROOT / "data" / "own_corpus" / "texts").glob("*.txt"))
        add("own_corpus_manifest_matches_files", len(mrows) == len(texts), f"manifest={len(mrows)} files={len(texts)}")
    else:
        add("own_corpus_manifest_matches_files", False, "manifest.tsv missing")

    offending: list[str] = []
    pat = re.compile(r"^\s*(?:import\s+wordfreq|from\s+wordfreq\b)|wordfreq\.zipf_frequency\s*\(")
    for sub in ("src", "scripts"):
        for p in (ROOT / sub).rglob("*.py"):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for line in txt.splitlines():
                if pat.search(line):
                    offending.append(f"{p.relative_to(ROOT)}: {line.strip()}")
    add("no_wordfreq_runtime_import", not offending, "; ".join(offending) or "clean")

    matrix = ROOT / "data" / "provenance_matrix.json"
    add("provenance_matrix_present", matrix.exists(), str(matrix))
    report = {"version": "1.33.0", "all_ok": all(c["ok"] for c in checks), "checks": checks}
    out = ROOT / "reports" / "v1.18" / "provenance_v133.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for c in checks:
        print(("PASS " if c["ok"] else "FAIL ") + c["name"] + " :: " + c["detail"])
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())