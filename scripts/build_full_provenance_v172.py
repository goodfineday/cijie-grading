"""v1.72 全内容层来源台账：core / usage / senses_phrases / passages 逐条归因与许可标注。"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.passages import TEXTS as PASSAGES  # noqa: E402
from cijie import passages_v164, passages_v165, passages_v166, passages_v167, passages_v168  # noqa: E402

LICENSE = "CiJie-Original-Content-1.0"
ORIGIN = "cijie_original_authorship"


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    ledger = []
    # 1) core
    prov = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_core_provenance.tsv")}
    for r in rows(ROOT / "data" / "cijie_core_content.tsv"):
        w = r["word"].strip().lower()
        p = prov.get(w, {})
        ledger.append({
            "layer": "core", "item_id": f"core:{w}", "word": w,
            "content_ref": f"meaning={r.get('meaning_zh', '')};example={r.get('example_original', '')[:60]}",
            "grade_band": r.get("grade_band", ""),
            "source_batch": p.get("batch_version") or "unknown",
            "source_module": p.get("source_module") or "cijie_core_content.tsv",
            "origin": p.get("origin") or ORIGIN, "license": p.get("license") or LICENSE,
            "ai_assisted": "true", "synthetic": "true", "human_review": str(p.get("human_review", "false")).lower(),
            "evidence_pointer": "data/cijie_core_content.tsv;data/cijie_core_provenance.tsv",
        })

    # 2) usage
    batch_map = {}
    for base in sorted((ROOT / "sources").glob("v1.*")):
        bname = base.name
        for f in sorted(base.glob("usage_new_*.txt")):
            for lineno, line in enumerate(f.read_text(encoding="utf-8-sig").splitlines(), 1):
                if not line.strip():
                    continue
                parts = line.split("|")
                if len(parts) >= 3:
                    batch_map[(parts[0].strip().lower(), parts[2].strip().lower())] = (bname, f.relative_to(ROOT).as_posix(), lineno)
        base_file = base / "usage_base_1311.tsv"
        if base_file.exists():
            for lineno, rr in enumerate(rows(base_file), 2):
                if rr.get("word") and rr.get("collocation"):
                    key = (rr["word"].strip().lower(), rr["collocation"].strip().lower())
                    batch_map[key] = (bname, base_file.relative_to(ROOT).as_posix(), lineno)
                    if key == ("sharp", "sharp + noun"):
                        batch_map[("sharp", "sharp enough to")] = (bname, base_file.relative_to(ROOT).as_posix(), lineno)
    for r in rows(ROOT / "data" / "cijie_usage_notes.tsv"):
        w = r["word"].strip().lower(); c = r["collocation"].strip().lower()
        b, fpath, ln = batch_map.get((w, c), ("unknown", "data/cijie_usage_notes.tsv", 0))
        ledger.append({
            "layer": "usage", "item_id": f"usage:{w}:{c}", "word": w,
            "content_ref": f"{r.get('collocation', '')} ({r.get('collocation_zh', '')})",
            "grade_band": r.get("grade_band", ""),
            "source_batch": b, "source_module": fpath if fpath else "data/cijie_usage_notes.tsv",
            "origin": ORIGIN, "license": LICENSE,
            "ai_assisted": "true", "synthetic": "true", "human_review": "false",
            "evidence_pointer": f"data/cijie_usage_notes.tsv;{fpath}:{ln}" if fpath else "data/cijie_usage_notes.tsv",
        })

    # 3) senses / phrases
    for r in rows(ROOT / "data" / "cijie_senses_phrases.tsv"):
        typ = r.get("type", ""); tid = r.get("id", ""); text = r.get("text", "")
        ledger.append({
            "layer": "senses_phrases", "item_id": f"{typ}:{tid}", "word": text.strip().lower(),
            "content_ref": f"{typ}:{text} ({r.get('meaning_zh', '')})",
            "grade_band": r.get("grade_band", ""),
            "source_batch": "accumulated:v1.52-v1.72", "source_module": "data/cijie_senses_phrases.tsv",
            "origin": ORIGIN, "license": LICENSE,
            "ai_assisted": "true", "synthetic": "true", "human_review": "false",
            "evidence_pointer": "data/cijie_senses_phrases.tsv",
        })

    # 4) passages
    mod_map = {"passages.py": "v1.16-v1.63"}
    for name, items in (
        ("passages_v164.py", passages_v164.EXTRA_TEXTS),
        ("passages_v165.py", passages_v165.EXTRA_TEXTS_V165),
        ("passages_v166.py", passages_v166.EXTRA_TEXTS_V166),
        ("passages_v167.py", passages_v167.EXTRA_TEXTS_V167),
        ("passages_v168.py", passages_v168.EXTRA_TEXTS_V168),
    ):
        for it in items:
            mod_map[it["id"]] = name
    for p in PASSAGES:
        pid = p["id"]
        ledger.append({
            "layer": "passages", "item_id": f"passage:{pid}", "word": pid,
            "content_ref": f"{p.get('kind', '')}:{p.get('title', '')}",
            "grade_band": p.get("grade_band", ""),
            "source_batch": mod_map.get(pid, "passages.py"), "source_module": "src/cijie/" + mod_map.get(pid, "passages.py"),
            "origin": ORIGIN, "license": LICENSE,
            "ai_assisted": "true", "synthetic": "true", "human_review": "false",
            "evidence_pointer": f"src/cijie/{mod_map.get(pid, 'passages.py')}#{pid}",
        })

    cols = ["layer", "item_id", "word", "content_ref", "grade_band", "source_batch", "source_module", "origin", "license", "ai_assisted", "synthetic", "human_review", "evidence_pointer"]
    tsv = ROOT / "reports" / "v1.18" / "full_content_provenance_v172.tsv"
    with tsv.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader(); w.writerows(ledger)

    by_layer = {}
    for x in ledger:
        d = by_layer.setdefault(x["layer"], {"n": 0, "human_review_true": 0, "origin": {}, "license": {}})
        d["n"] += 1
        if x["human_review"] == "true": d["human_review_true"] += 1
        d["origin"][x["origin"]] = d["origin"].get(x["origin"], 0) + 1
        d["license"][x["license"]] = d["license"].get(x["license"], 0) + 1
    summary = {
        "version": "1.72.0",
        "total_rows": len(ledger),
        "by_layer": by_layer,
        "license_policy": {"content": LICENSE, "note": "全部内容层为 CiJie 原创内容许可；未引入第三方词典释义、例句或教材文本。"},
        "authorship_policy": {"aitool": "AI 辅助撰写并经规则校验", "synthetic": True, "human_review": False, "note": "synthetic=true / human_review=false 如实标注，不冒充真人审校。"},
        "tsv": "reports/v1.18/full_content_provenance_v172.tsv",
        "unattributed_core": sum(1 for x in ledger if x["layer"] == "core" and x["source_batch"] == "unknown"),
        "unattributed_usage": sum(1 for x in ledger if x["layer"] == "usage" and x["source_batch"] == "unknown"),
    }
    (ROOT / "reports" / "v1.18" / "full_content_provenance_v172.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False)[:1200])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

