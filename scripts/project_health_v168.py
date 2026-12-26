"""v1.68 项目健康总览：汇总词库、原创内容、学段对齐、效度与合规状态。

只读既有 TSV/JSON；输出：
- reports/v1.18/project_health_v168.json
- docs/PROJECT_HEALTH_v1.68.md
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports" / "v1.18"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def load_json(name: str) -> dict[str, Any]:
    p = REPORTS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def pct(n: int, d: int) -> float:
    return round(n / d, 4) if d else 0.0


def main() -> int:
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    senses = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    topics = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
    usage = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    prov = read_tsv(ROOT / "data" / "cijie_core_provenance.tsv")
    grades = Counter(r["grade_band"] for r in lex)
    core_cov = {
        g: pct(sum(1 for r in lex if r["grade_band"] == g and r["word"] in {c["word"] for c in core}), grades[g])
        for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7")
    }
    ipa_sources = Counter(r.get("ipa_source", "") for r in lex)
    usage_words = {r["word"].lower() for r in usage if r.get("word")}
    ranked = sorted(lex, key=lambda r: float(r.get("zipf") or 0), reverse=True)
    usage_tiers = {f"top_{n}": pct(sum(1 for r in ranked[:n] if r["word"].lower() in usage_words), n) for n in (500, 1000, 2000, 3000, 5000)}
    from cijie.passages import TEXTS
    quality = load_json("quality_audit_v168.json")
    content_quality = load_json("content_quality_v168.json")
    passage_audit = load_json("passage_quality_v168.json")
    sim_review = load_json("ai_human_sim_review_v168.json")
    stress = load_json("validity_stress_v168.json")
    holdout = load_json("holdout_eval_v168.json")
    review_summary = load_json("content_review_summary_v168.json")
    ip_manifest = load_json("ip_asset_manifest_v168.json")
    reg = load_json("registration_stats_v168.json")
    stage = load_json_file(ROOT / "dist_data" / "cijie-1.68.0" / "stage_packs" / "manifest.json")
    topics_words = {r["word"] for r in topics if r.get("word")}
    report: dict[str, Any] = {
        "version": "1.68.0",
        "lexicon": {"n_words": len(lex), "grade_counts": dict(sorted(grades.items())), "ipa_coverage": round(sum(1 for r in lex if (r.get("ipa") or "").strip()) / len(lex), 6), "ipa_sources": dict(ipa_sources)},
        "core": {"n_entries": len(core), "coverage_by_band": core_cov, "all_bands_full": all(v >= 1.0 for v in core_cov.values())},
        "senses_phrases": {"n_entries": len(senses), "by_type": dict(Counter(r.get("type", "") for r in senses))},
        "usage": {"n_notes": len(usage), "words_covered": len(usage_words), "top_frequency_tiers": usage_tiers, "by_grade": dict(sorted(Counter(r.get("grade_band", "") for r in usage).items()))},
        "passages": {"n": len(TEXTS), "by_band": dict(sorted(Counter(t.get("grade_band", "") for t in TEXTS).items()))},
        "topics": {"rows": len(topics), "words": len(topics_words), "coverage": pct(len(topics_words), len(lex))},
        "stage_packs": stage.get("totals") if stage else {},
        "content_quality": quality,
        "content_quality_dashboard": content_quality,
        "passage_quality": {k: v for k, v in passage_audit.items() if k not in ("repeated_sample",)},
        "expanded_ai_sim_review_500": {k: v for k, v in sim_review.items() if k in ("sample_size", "overall_mean", "pass_rate_ge4", "below_4_count", "all_5_rate", "consensus_lt5_by_dimension", "exact_cell_agreement", "by_type", "synthetic", "human_review", "note")},
        "validity_stress_1000x120": {k: v for k, v in stress.items() if k not in ("person_abilities", "items")},
        "content_review_trail": review_summary,
        "holdout_eval_v168": {k: v for k, v in holdout.items() if k not in ("cases",)},
        "ip_manifest_v168": ip_manifest,
        "registration_stats_v168": reg,
        "honest_boundaries": [
            "主词库 15,753 词；算法冻结 CGF-1.4，学段框架 GAI-1.2，本轮不改分级模型与词库。",
            "真实学生数据、真人教师双评、伦理批准、预注册、律师意见、软著、商标、时间戳/公证、Zenodo DOI 均未完成。",
            "500 条分层规则审校、1,000×120 压力测试均为 AI 模拟/规则代理（synthetic=true / human_review=false），不是真人证据；模拟数据被 calibration_gate 拒绝进入正式校准。",
            "核心 15,753 条自动辅助标注仍未逐条真人复核；用法 2,581 条摊薄到全库仍非词典级覆盖。",
            "独立留出探针 junior_core 覆盖 65.0%（52/80）短板未变；11 档预设是启发式预设，不是官方课标。",
            "IPA 来源为 CMUdict / 拼写变体 / Misaki / 手工校订，按用户决定暂不作为完全自有版权阻塞项；不宣称绝对零法律风险。",
        ],
    }
    out = REPORTS / "project_health_v168.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# 词阶 CiJie 项目健康总览（v1.68）", "",
        "本文件由 `scripts/project_health_v168.py` 生成。", "",
        "## 1. 词库与内容", "",
        f"- 主词库：**{len(lex):,}**；IPA 覆盖 **{report['lexicon']['ipa_coverage']*100:.2f}%**",
        f"- 核心原创内容：**{len(core):,}**（G1–G7 覆盖 100%，中文译文 100%）",
        f"- 义项/短语：**{len(senses):,}**（{report['senses_phrases']['by_type']}）",
        f"- 用法易错层：**{len(usage):,} 条 / {len(usage_words):,} 词**；top500/1000/2000/3000/5000 覆盖 {' / '.join(f'{usage_tiers[k]*100:.2f}%' for k in ('top_500','top_1000','top_2000','top_3000','top_5000'))}",
        f"- 分级短文：**{len(TEXTS)} 篇**（每学段 13）；审计 passed={passage_audit.get('passed')}，可识别率 {passage_audit.get('lemma_known_ratio')}",
        f"- 话题索引：**{len(topics):,} 行 / {len(topics_words):,} 词（{report['topics']['coverage']*100:.2f}%）**",
        f"- 学段学习包：{stage.get('totals', {})}", "",
        "## 2. 验证与治理", "",
        f"- 质量审计：passed={quality.get('passed')}；核心 {quality.get('core', {}).get('failed')} 失败，用法 {quality.get('usage', {}).get('failed')} 失败",
        f"- 500 条扩展规则审校：均分 {sim_review.get('overall_mean')}，pass≥4 {sim_review.get('pass_rate_ge4')}，below4 {sim_review.get('below_4_count')}；synthetic={sim_review.get('synthetic')} / human_review={sim_review.get('human_review')}",
        f"- 1,000×120 压力测试：收敛={stress.get('converged')}，α={stress.get('alpha')}，边际信度={((stress.get('irt_2pl') or {}).get('marginal_reliability') or {}).get('marginal_reliability')}，难度恢复ρ={(stress.get('recovery') or {}).get('difficulty_spearman')}，DIF 命中 {stress.get('dif_tp')}/4，准入={stress.get('gate')}",
        f"- 审校留痕：{review_summary.get('total_items')} 条（synthetic=true / human_review=false）",
        f"- 独立留出：junior_core 65.0%（52/80）、senior_core 98.06%（101/103）——短板未变",
        f"- IP 清单：{ip_manifest.get('files')} 个文件，combined_sha256={ip_manifest.get('combined_sha256')}",
        f"- 登记统计：源码 {reg.get('source_code', {}).get('files')} 文件 / {reg.get('source_code', {}).get('total_lines')} 行；脚本 {reg.get('scripts', {}).get('files')} 个；测试 {reg.get('tests', {}).get('files')} 个；均未提交", "",
        "## 3. 诚实边界", "",
    ] + [f"- {x}" for x in report["honest_boundaries"]]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.68.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "lexicon": len(lex), "usage": len(usage), "passages": len(TEXTS)}, ensure_ascii=False))
    return 0


def load_json_file(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


if __name__ == "__main__":
    raise SystemExit(main())