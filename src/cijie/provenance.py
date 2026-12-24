"""来源台账、许可与发布前合规审计。

只审计本仓库可观察的数据与字段，不提供法律意见。目标是把“哪些是原创、
哪些来自第三方工具、哪些尚未人工复核”说清楚，方便商业发布前逐项确认。
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Mapping

CONTENT_LICENSE = "CiJie-Original-Content-1.0"
CODE_LICENSE = "MIT"

SOURCE_LEDGER = [
    {
        "id": "original_selection",
        "used_in": "data/lexicon_src/** (part1–part38), data/cijie_lexicon.tsv (word, stage, CJI, GAI, annotations)",
        "origin": "本项目原创选词、规则、标注与计算",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "cmudict_ipa",
        "used_in": "cijie_lexicon.tsv ipa where ipa_source in (cmudict_ipa, cmudict_spelling_variant)",
        "origin": "CMU Pronouncing Dictionary via eng-to-ipa build-time conversion",
        "license": "CMUdict BSD-style notice; raw dictionary not redistributed",
        "commercial_use": "verify_current_terms_and_retain_acknowledgment",
    },
    {
        "id": "misaki_lexicon_ipa",
        "used_in": "cijie_lexicon.tsv ipa where ipa_source == misaki_lexicon_ipa",
        "origin": "Misaki English gold/silver pronunciation lexicon (Apache-2.0), consulted at build time only; raw lexicon not redistributed",
        "license": "Apache-2.0; generated IPA strings are factual phonetic output",
        "commercial_use": "allowed_subject_to_upstream_terms_and_notice",
    },
    {
        "id": "cijie_morph_rule_ipa",
        "used_in": "cijie_lexicon.tsv ipa where ipa_source in (cijie_manual_ipa, cijie_morph_ipa, cijie_rule_ipa)",
        "origin": "本项目原创拼写变体、词缀组合、复合词与手工校订的标准美式 IPA 例外表（v1.41 共 89 词由人工逐词校订）",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "own_frequency_profile",
        "used_in": "cijie_lexicon.tsv zipf (all rows; v1.30+ default)",
        "origin": "CiJie-Original-Frequency-1.4：本项目自建词频画像（Project Gutenberg 公版英文文本 977 本 + 儿童/校园题材加权 + 本项目 65 篇原创语料（约 10,700 词）；现代独有词经验贝叶斯收缩，全部词条均有实测/实证；自写分词/计数/zipf 转换脚本；文本与原始计数不随包再分发）",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "user_supplied",
        "used_in": "cijie batch / grade-map / profile-text inputs",
        "origin": "user-provided data; algorithm performs computation only",
        "license": "user must ensure input rights",
        "commercial_use": "depends_on_user_input_rights",
    },
    {
        "id": "original_core_content",
        "used_in": "src/cijie/core_content.py, src/cijie/core_content_g1.py, src/cijie/core_content_g1_plus.py, src/cijie/senses_phrases.py, generated materials",
        "origin": "本项目独立撰写的种子释义、原创例句、多义项与短语示例；v1.18 共 1,100 条，G1 400 词与 G2 283 词的释义与例句全部覆盖，并持续扩充核心层",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "original_passages",
        "used_in": "src/cijie/passages.py, reports/v1.17/passages/**",
        "origin": "本项目独立创作的 G1–G6 分级短文、对话与听力脚本，不对应任何教材单元或课文",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "external_l2aoa_norm",
        "used_in": "reports/v1.17/external_aoa_validation.json (aggregate statistics only)",
        "origin": "Wang & Chen (2020), Frontiers in Psychology 11:554785, DOI 10.3389/fpsyg.2020.554785, CC BY 4.0",
        "license": "CC BY 4.0; raw supplementary data not redistributed in this repository",
        "commercial_use": "allowed_with_attribution",
    },
    {
        "id": "ai_simulated_validation",
        "used_in": "reports/v1.15/ai_*.csv, reports/v1.15/ai_validation.json",
        "origin": "本项目代码生成的合成 AI 评分者与合成学生作答",
        "license": CONTENT_LICENSE,
        "commercial_use": "allowed_as_internal_prevalidation_only_not_human_evidence",
    },
]

THIRD_PARTY_NOTICES = [
    "CMU Pronouncing Dictionary (Carnegie Mellon University) — IPA conversion source; raw dictionary not redistributed.",
    "Misaki English pronunciation lexicon (Apache-2.0) — build-time IPA reference for a subset of entries; raw lexicon not redistributed.",
    "CiJie-Original-Frequency-1.4 — zipf column is computed by this project from public-domain Project Gutenberg texts (public domain in the US) plus CiJie original corpus; no third-party frequency table is used or redistributed.",
    "Wang & Chen (2020), Frontiers in Psychology, 11, 554785, DOI 10.3389/fpsyg.2020.554785 — L2 AoA/familiarity norm, CC BY 4.0; aggregate validation statistics only, raw data not redistributed.",
    "完整版权声明见仓库根目录及发行包内的 NOTICE 文件。",
]


def audit_lexicon(path: str | Path) -> Dict[str, Any]:
    """审计分级词库的来源字段、复核状态与商用提醒。"""
    file_path = Path(path)
    if not file_path.exists():
        return {"ok": False, "errors": [f"文件不存在：{file_path}"]}
    with file_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    errors: List[str] = []
    warnings: List[str] = []
    ipa_sources = Counter((r.get("ipa_source") or "missing").strip() or "missing" for r in rows)
    review = Counter((r.get("review_status") or "missing").strip() or "missing" for r in rows)
    bands = Counter((r.get("grade_band") or "missing").strip() or "missing" for r in rows)
    stage = Counter((r.get("stage_code") or "missing").strip() or "missing" for r in rows)
    required = ["word", "ipa", "ipa_source", "pos", "register", "concreteness", "opacity", "zipf", "stage_code", "cji", "review_status"]
    missing = [c for c in required if c not in fieldnames]
    if missing:
        errors.append(f"缺少列：{missing}")
    if "grade_band" not in fieldnames:
        warnings.append("缺少 grade_band 列：尚未运行 grade-map / 新版 build_lexicon")
    if "gai" not in fieldnames:
        warnings.append("缺少 gai 列：尚未运行 grade-map / 新版 build_lexicon")
    if ipa_sources.get("espeak_ng_ipa", 0):
        warnings.append(
            f"{ipa_sources['espeak_ng_ipa']} 个 espeak_ng_ipa 音标为机器 G2P，未逐词人工听审"
        )
    unreviewed = sum(v for k, v in review.items() if k.endswith("_unreviewed"))
    if unreviewed:
        warnings.append(f"{unreviewed} 个词条仍为未复核状态（auto_assisted_unreviewed / curated_overrides_unreviewed）")
    if not rows:
        errors.append("词库为空")
    zipf_sources = Counter((r.get("zipf_source") or "unspecified").strip() or "unspecified" for r in rows)
    notice_path = Path(__file__).with_name("NOTICE")
    return {
        "ok": not errors,
        "file": str(file_path),
        "n_rows": len(rows),
        "fieldnames": fieldnames,
        "ipa_sources": dict(sorted(ipa_sources.items())),
        "zipf_sources": dict(sorted(zipf_sources.items())),
        "notice_present": notice_path.exists(),
        "notice_path": str(notice_path),
        "review_status": dict(sorted(review.items())),
        "stage_counts": dict(sorted(stage.items())),
        "grade_counts": dict(sorted(bands.items())),
        "content_license": CONTENT_LICENSE,
        "code_license": CODE_LICENSE,
        "commercial_use": "permitted_for_original_content_with_attribution; third-party components remain under their own terms",
        "third_party_notices": THIRD_PARTY_NOTICES,
        "source_ledger": SOURCE_LEDGER,
        "errors": errors,
        "warnings": warnings,
        "note": "这是工程审计，不构成法律意见；正式商业发布前请核对第三方许可原文并保留署名。",
    }


def audit_materials(out_dir: str | Path) -> Dict[str, Any]:
    """检查学习资料目录的 manifest 与版权声明字段。"""
    import json

    out = Path(out_dir)
    manifest_path = out / "manifest.json"
    if not manifest_path.exists():
        return {"ok": False, "errors": ["缺少 manifest.json"]}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"ok": False, "errors": [f"manifest.json 解析失败：{exc}"]}
    errors: List[str] = []
    required = ["framework", "n_words", "files", "originality", "source_license", "review_notice"]
    for key in required:
        if key not in manifest:
            errors.append(f"manifest 缺少字段：{key}")
    return {
        "ok": not errors,
        "manifest": manifest,
        "errors": errors,
        "note": "模板与中文指令为原创；词库复核状态仍需按 manifest 的 review_notice 处理。",
    }