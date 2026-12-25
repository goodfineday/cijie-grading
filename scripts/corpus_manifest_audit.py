"""自有语料扩展包清单审计（v1.25）。

用途：在任何外部/授权英文文本进入自有语料前，先核对许可、来源类型、文件哈希与词数。
默认只放行四类许可：ORIGINAL、PUBLIC-DOMAIN、CC0-1.0、CC-BY-4.0；
教材、词典、试题、来源不明的网页文本一律拒绝，避免把侵权语料带进词频。

用法：
    python scripts/corpus_manifest_audit.py \
        --manifest data/own_corpus/manifest.tsv \
        --text-root data/own_corpus/texts \
        --out reports/v1.18/corpus_manifest_audit.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ALLOWED_LICENSES = {"ORIGINAL", "PUBLIC-DOMAIN", "CC0-1.0", "CC-BY-4.0"}
ALLOWED_SOURCE_TYPES = {"original", "original_modern_supplement", "public_domain", "licensed"}
FORBIDDEN_SOURCE_TYPES = {"textbook", "dictionary", "exam", "scrape", "unknown"}
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def audit_manifest(manifest: Path, text_root: Path) -> Dict[str, Any]:
    if not manifest.exists():
        return {
            "framework": "CorpusManifestAudit-1.0",
            "manifest": str(manifest),
            "n_docs": 0,
            "n_eligible": 0,
            "total_words": 0,
            "issues": [],
            "eligible": False,
            "note": "清单不存在：当前没有可纳入的外部/授权文本，自有语料仍只有项目原创文本。",
        }
    with manifest.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    issues: List[Dict[str, Any]] = []
    seen_ids: set = set()
    seen_hashes: set = set()
    eligible_words = 0
    eligible_docs = 0
    for i, row in enumerate(rows, start=2):
        doc_id = (row.get("doc_id") or "").strip()
        lic = (row.get("license") or "").strip().upper()
        stype = (row.get("source_type") or "").strip().lower()
        rel = (row.get("file_path") or "").strip()
        claimed_hash = (row.get("sha256") or "").strip().lower()
        claimed_words = int((row.get("word_count") or "0").strip() or 0)
        row_ok = True
        if not doc_id:
            issues.append({"row": i, "issue": "missing_doc_id"})
            row_ok = False
        elif doc_id in seen_ids:
            issues.append({"row": i, "doc_id": doc_id, "issue": "duplicate_doc_id"})
            row_ok = False
        seen_ids.add(doc_id)
        if lic not in ALLOWED_LICENSES:
            issues.append({"row": i, "doc_id": doc_id, "issue": "license_not_allowed", "value": lic})
            row_ok = False
        if stype in FORBIDDEN_SOURCE_TYPES or stype not in ALLOWED_SOURCE_TYPES:
            issues.append({"row": i, "doc_id": doc_id, "issue": "source_type_not_allowed", "value": stype})
            row_ok = False
        path = (text_root / rel).resolve() if rel else None
        if path is None or not path.is_file():
            issues.append({"row": i, "doc_id": doc_id, "issue": "file_missing", "value": rel})
            row_ok = False
            continue
        # 哈希按 LF 规范化后的文本计算，避免 Windows/Linux 检出换行差异导致审计误报。
        data = path.read_bytes().replace(b"\r\n", b"\n")
        real_hash = hashlib.sha256(data).hexdigest()
        if real_hash != claimed_hash:
            issues.append({"row": i, "doc_id": doc_id, "issue": "sha256_mismatch", "actual": real_hash})
            row_ok = False
        if real_hash in seen_hashes:
            issues.append({"row": i, "doc_id": doc_id, "issue": "duplicate_file_hash"})
            row_ok = False
        seen_hashes.add(real_hash)
        text = data.decode("utf-8", errors="replace")
        real_words = len(WORD_RE.findall(text))
        if claimed_words != real_words:
            issues.append({"row": i, "doc_id": doc_id, "issue": "word_count_mismatch", "actual": real_words})
            row_ok = False
        if row_ok:
            eligible_docs += 1
            eligible_words += real_words
    return {
        "framework": "CorpusManifestAudit-1.0",
        "manifest": str(manifest),
        "n_docs": len(rows),
        "n_eligible": eligible_docs,
        "total_words": eligible_words,
        "issues": issues,
        "eligible": (len(issues) == 0 and eligible_docs > 0),
        "allowed_licenses": sorted(ALLOWED_LICENSES),
        "allowed_source_types": sorted(ALLOWED_SOURCE_TYPES),
        "note": "清单审计通过只说明该批文本许可与哈希可核；是否达到替换门槛仍由 own_corpus_gate.py 判定。",
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, default=Path("data/own_corpus/manifest.tsv"))
    ap.add_argument("--text-root", type=Path, default=Path("data/own_corpus/texts"))
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/corpus_manifest_audit.json"))
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    result = audit_manifest(args.manifest, args.text_root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("n_docs", "n_eligible", "total_words", "eligible")}, ensure_ascii=False, indent=2))
    if args.strict and result["issues"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()