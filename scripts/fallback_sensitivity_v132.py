"""v1.32 词频证据敏感性分析（不改 CGF-1.4 公式，只量化低证据词对 F 维的依赖）。

对 v1.32 之前未覆盖的 1,010 个词（现分为 own_modern_supplement / own_morph_backoff /
fallback_1）固定 IPA 与自动标注，只改变 zipf，比较 CJI 与阶段变化。
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from cijie.scoring import analyze

ROOT = Path(__file__).resolve().parent.parent
COHORT = {"own_modern_supplement", "own_morph_backoff", "fallback_1"}


def _num(v: str):
    v = (v or "").strip()
    if not v:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def main() -> None:
    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    cohort = [r for r in rows if r["zipf_source"] in COHORT]
    stats = defaultdict(lambda: {"n": 0, "abs_delta": [], "stage_changed": 0, "examples": []})
    for r in cohort:
        kwargs = {
            "ipa": r["ipa"] or None,
            "pos": r["pos"] or None,
            "register": r["register"] or None,
            "concreteness": _num(r.get("concreteness", "")),
            "opacity": _num(r.get("opacity", "")),
        }
        actual_zipf = float(r["zipf"])
        base = analyze(r["word"], zipf=actual_zipf, **kwargs)
        # 反事实：若按 v1.31 的保守回退 zipf=1.0 处理
        counter = analyze(r["word"], zipf=1.0, **kwargs)
        delta = round(base["cji"] - counter["cji"], 1)
        s = stats[r["zipf_source"]]
        s["n"] += 1
        s["abs_delta"].append(abs(delta))
        if base["stage"]["code"] != counter["stage"]["code"]:
            s["stage_changed"] += 1
        if len(s["examples"]) < 10:
            s["examples"].append({
                "word": r["word"], "zipf": actual_zipf,
                "cji_actual": round(base["cji"], 1), "cji_if_zipf_1": round(counter["cji"], 1),
                "stage_actual": base["stage"]["code"], "stage_if_zipf_1": counter["stage"]["code"],
            })
    out = {"framework": "FallbackSensitivity-1.0", "cohort_size": len(cohort), "by_source": {}}
    for src, s in sorted(stats.items()):
        out["by_source"][src] = {
            "n": s["n"],
            "median_abs_delta_cji": round(median(s["abs_delta"]), 2) if s["abs_delta"] else 0.0,
            "max_abs_delta_cji": max(s["abs_delta"]) if s["abs_delta"] else 0.0,
            "stage_changed_vs_zipf_1": s["stage_changed"],
            "stage_changed_ratio": round(s["stage_changed"] / s["n"], 4) if s["n"] else 0.0,
            "examples": s["examples"],
        }
    out["note"] = (
        "本分析固定 IPA 与自动标注，只改变 zipf，用于量化低证据词对 F 维的敏感性；"
        "不是对真实词频的重新测量，也不改变 CGF-1.4 冻结公式。"
    )
    path = ROOT / "reports" / "v1.18" / "fallback_sensitivity_v132.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "examples"} for k, v in out["by_source"].items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()