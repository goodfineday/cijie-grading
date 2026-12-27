"""导出 v1.54 稳定数据契约（JSONL + manifest + JSON Schema），供小程序/资料管线使用。

用法：
    python scripts/export_data_contract_v140.py --out-dir dist_data/cijie-1.54.0
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

from cijie import __version__ as LEXICON_VERSION
from cijie.evidence import evidence_profile
from cijie.grade_alignment import gai_level_posterior

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSION = "cijie-data-contract-1.1"

FLOAT_FIELDS = {"zipf", "cji", "cji_low", "cji_high", "gai", "gai_ease", "gai_margin", "l2_zh_load", "child_score"}
INT_FIELDS = {"grade_rank", "syllable_count", "phoneme_count", "family_size"}
BOOL_STR_FIELDS = {"child_eligible"}

FIELD_DOC = {
    "word": "lowercase English lemma entry",
    "ipa": "IPA pronunciation string (source noted in ipa_source)",
    "ipa_source": "cmudict_ipa | misaki_lexicon_ipa | cijie_manual_ipa | cmudict_spelling_variant | cijie_morph_ipa | cijie_rule_ipa",
    "pos": "primary part of speech",
    "register": "register label or empty if unavailable",
    "concreteness": "optional concreteness score",
    "opacity": "optional opacity score",
    "zipf": "frequency value on log10(count/total*1e6)+3 scale",
    "zipf_source": "own_profile | own_modern_supplement | own_morph_backoff | fallback_1",
    "frequency_evidence": "corpus_measured | supplemental_corpus | morphological_backoff | missing",
    "zipf_confidence": "high | medium | low | none",
    "cji": "CGF-1.4 difficulty score 0-100",
    "gai": "grade alignment index",
    "gai_margin": "absolute distance from GAI to nearest LEVEL_CUTS boundary",
    "grade_band": "G1-G7 (own grade adaptation band, not official curriculum mapping)",
    "topics": "list of 0+ original curriculum topic keys (v1.40 multi-label index; see word_topics.jsonl)",
    "review_status": "auto_assisted_unreviewed | curated_overrides_unreviewed; AI precheck is separate and never labeled human_reviewed",
    "usage_notes": "v1.54 original usage layer: collocation + collocation_zh + l1_pitfall_zh + register + grade_band + example_original + example_zh (v1.63); synthetic=true, human_review=false",
    "example_zh": "v1.63 original Chinese translation of the original example sentence (example_original); synthetic=true, human_review=false",
    "content_provenance": "v1.53 per-word core content provenance: source_module + batch_version + origin + ai_assisted + human_review + license",
}


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def typed_row(row: Dict[str, str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in row.items():
        if v is None:
            out[k] = None
        elif k in FLOAT_FIELDS:
            out[k] = float(v) if str(v).strip() else None
        elif k in INT_FIELDS:
            out[k] = int(float(v)) if str(v).strip() else None
        else:
            out[k] = v
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=ROOT / "dist_data" / f"cijie-{LEXICON_VERSION}")
    args = ap.parse_args()
    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    sp = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    topic_rows = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
    usage_rows = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    provenance_rows = read_tsv(ROOT / "data" / "cijie_core_provenance.tsv")
    core_by_word = {r["word"]: r for r in core}
    topics_by_word: Dict[str, List[str]] = {}
    for tr in topic_rows:
        w = str(tr.get("word", "")).strip().lower()
        t = str(tr.get("topic", "")).strip()
        if w and t and t not in topics_by_word.setdefault(w, []):
            topics_by_word[w].append(t)

    lex_path = out_dir / "lexicon.jsonl"
    with lex_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in lex:
            item = typed_row(r)
            if item.get("gai") is not None:
                item["gai_level_posterior"] = gai_level_posterior(item["gai"], 2.0)
            item["topics"] = topics_by_word.get(str(r["word"]).strip().lower(), [])
            c = core_by_word.get(r["word"])
            item["content"] = {
                "meaning_zh": c["meaning_zh"],
                "example_original": c["example_original"],
                "example_zh": c.get("example_zh", ""),
                "grade_band": c["grade_band"],
            } if c else None
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")

    clean_lex = read_tsv(ROOT / "data" / "cijie_lexicon_clean.tsv")
    clean_path = out_dir / "lexicon_clean.jsonl"
    with clean_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in clean_lex:
            item = typed_row(r)
            if item.get("gai") is not None:
                item["gai_level_posterior"] = gai_level_posterior(item["gai"], 2.0)
            item["topics"] = topics_by_word.get(str(r["word"]).strip().lower(), [])
            c = core_by_word.get(r["word"])
            item["content"] = {
                "meaning_zh": c["meaning_zh"],
                "example_original": c["example_original"],
                "example_zh": c.get("example_zh", ""),
                "grade_band": c["grade_band"],
            } if c else None
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")

    core_path = out_dir / "core_content.jsonl"
    with core_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in core:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    sp_path = out_dir / "senses_phrases.jsonl"
    with sp_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in sp:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    topics_path = out_dir / "word_topics.jsonl"
    with topics_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in topic_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    usage_path = out_dir / "usage_notes.jsonl"
    with usage_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in usage_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    provenance_path = out_dir / "content_provenance.jsonl"
    with provenance_path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in provenance_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"cijie-lexicon-{LEXICON_VERSION}.schema.json",
        "title": "CiJie lexicon entry",
        "type": "object",
        "required": ["word", "ipa", "pos", "zipf", "zipf_source", "frequency_evidence", "zipf_confidence", "cji", "gai", "gai_margin", "grade_band"],
        "properties": {
            "word": {"type": "string"},
            "ipa": {"type": "string"},
            "zipf": {"type": "number"},
            "zipf_source": {"type": "string", "enum": ["own_profile", "own_modern_supplement", "own_morph_backoff", "fallback_1"]},
            "frequency_evidence": {"type": "string", "enum": ["corpus_measured", "supplemental_corpus", "morphological_backoff", "missing"]},
            "zipf_confidence": {"type": "string", "enum": ["high", "medium", "low", "none"]},
            "cji": {"type": "number"},
            "gai": {"type": "number"},
            "gai_margin": {"type": "number"},
            "grade_band": {"type": "string", "enum": ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]},
            "gai_level_posterior": {"type": "object", "description": "L1-L7 soft level probabilities at sigma=2.0"},
            "topics": {"type": "array", "items": {"type": "string"}, "description": "v1.40 original curriculum topic keys (multi-label)"},
            "content": {"type": ["object", "null"], "properties": {"meaning_zh": {"type": "string"}, "example_original": {"type": "string"}, "example_zh": {"type": "string"}, "grade_band": {"type": "string"}}},
        },
    }
    schema_path = out_dir / "schema.json"
    schema_path.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")

    notice_src = ROOT / "NOTICE"
    if notice_src.exists():
        shutil.copy2(notice_src, out_dir / "NOTICE")

    evidence = evidence_profile()
    evidence_path = out_dir / "evidence_profile.json"
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "lexicon_version": LEXICON_VERSION,
        "algorithm_version": "CGF-1.4",
        "grade_framework": "GAI-1.2",
        "generated_for": "CiJie mini-program / material pipeline data contract",
        "evidence_profile": evidence,
        "counts": {
            "lexicon": len(lex),
            "lexicon_clean": len(clean_lex),
            "core_content": len(core),
            "senses_phrases": len(sp),
            "word_topics": len(topic_rows),
            "words_tagged": len(topics_by_word),
            "usage_notes": len(usage_rows),
            "content_provenance": len(provenance_rows),
        },
        "files": {},
        "fields": FIELD_DOC,
        "source_and_license": {
            "original_content_license": "CiJie content license (see NOTICE in repository root)",
            "frequency": "self-computed own profile (Project Gutenberg public-domain aggregated counts + CiJie original corpus); no third-party frequency table",
            "ipa": "CMUdict-derived and Misaki-derived entries remain under their own terms; see NOTICE",
            "notice_included": notice_src.exists(),
        },
        "stability": "schema_version 仅在破坏性字段变更时递增；新增字段保持向后兼容。",
    }
    manifest["files"] = {
        p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
        for p in (lex_path, clean_path, core_path, sp_path, topics_path, usage_path, provenance_path, schema_path, evidence_path)
    }
    stage_dir = out_dir / "stage_packs"
    if stage_dir.exists():
        manifest["stage_packs"] = {
            "dir": "stage_packs",
            "files_n": sum(1 for p in stage_dir.iterdir() if p.is_file()),
            "files": {
                p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
                for p in sorted(stage_dir.iterdir()) if p.is_file()
            },
        }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out_dir": str(out_dir), "counts": manifest["counts"], "files": manifest["files"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
