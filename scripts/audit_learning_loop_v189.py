# -*- coding: utf-8 -*-
"""v1.89 学段课程包、词量口径、阅读预检、状态契约、HTML/PWA 与历史守卫审计。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie import learning_loop_v184 as v184  # noqa: E402
from cijie import learning_loop_v189 as v189  # noqa: E402

R = ROOT / "reports" / "v1.18"
checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    pack = json.loads((R / "learning_pack_v189.json").read_text(encoding="utf-8"))
    vol = pack["curriculum_volume_v189"]
    build = json.loads((R / "learning_app_build_v189.json").read_text(encoding="utf-8"))
    e2e = json.loads((R / "pwa_e2e_v189.json").read_text(encoding="utf-8"))
    lex = v184._lexicon_by_word()
    specs = v189.STAGE_SPECS_V189
    order = list(v189.STAGE_ORDER_V189)

    chk("01 version", pack["version"] == "1.89.0" and cijie.__version__ == "1.89.0" and build["version"] == "1.89.0", pack["version"])
    chk("02 schemas", pack["schema"] == "cijie-learning-pack-v189-1.0" and pack["app_schema"] == "cijie-learning-app-v189-1.0"
        and vol["schema"] == "cijie-curriculum-volume-v189-1.0", [pack["schema"], vol["schema"]])

    core = pack["stage_course_packs"]
    adv = pack["stage_advanced_packs"]
    targets = {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140, "junior": 1020, "senior": 1400}
    core_n = {"primary_low": 100, "primary_mid": 144, "primary_high": 150, "bridge": 80, "junior": 600, "senior": 700}
    adv_n = {"primary_low": 50, "primary_mid": 96, "primary_high": 100, "bridge": 60, "junior": 420, "senior": 700}
    core_w = {"primary_low": 10, "primary_mid": 12, "primary_high": 15, "bridge": 8, "junior": 30, "senior": 28}
    adv_w = {"primary_low": 5, "primary_mid": 8, "primary_high": 10, "bridge": 6, "junior": 21, "senior": 28}
    ww = {"primary_low": 10, "primary_mid": 12, "primary_high": 10, "bridge": 10, "junior": 20, "senior": 25}
    cum = {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780, "junior": 1800, "senior": 3200}

    all_words = []
    stage_words = {}
    for s in order:
        cw = [c["w"] for c in core[s]["cards"]]
        aw = [c["w"] for c in adv[s]["cards"]]
        stage_words[s] = cw + aw
        all_words.extend(cw + aw)
        chk(f"03a {s} word counts", len(cw) == core_n[s] and len(aw) == adv_n[s] and len(cw) + len(aw) == targets[s],
            {"core": len(cw), "advanced": len(aw)})
        chk(f"03b {s} weeks/load", core[s]["weeks_count"] == core_w[s] and adv[s]["weeks_count"] == adv_w[s]
            and core[s]["week_words"] == ww[s] and adv[s]["week_words"] == ww[s],
            {"core_weeks": core[s]["weeks_count"], "adv_weeks": adv[s]["weeks_count"], "week_words": ww[s]})
    chk("04 unique 3200", len(all_words) == 3200 and len(set(all_words)) == 3200, {"rows": len(all_words), "unique": len(set(all_words))})
    chk("05 core+advanced total", pack["course_summary"]["core_words_total"] == 1774 and pack["course_summary"]["advanced_words_total"] == 1426
        and pack["course_summary"]["total_course_words"] == 3200, pack["course_summary"]["core_words_total"])
    chk("06 cumulative", {x["stage"]: x["cumulative_words"] for x in vol["cumulative"]} == cum and vol["total_words"] == 3200
        and vol["unique_words"] == 3200, {x["stage"]: x["cumulative_words"] for x in vol["cumulative"]})
    chk("07 week totals", vol["total_weeks"] == 181 == sum(ww and (core_w[s] + adv_w[s]) for s in order)
        and pack["course_summary"]["total_weeks"] == 181 and pack["course_summary"]["core_weeks_total"] == 103
        and pack["course_summary"]["advanced_weeks_total"] == 78, vol["total_weeks"])

    leaks = [(w, v189._excluded_reason_v189(w, lex.get(w) or {})) for w in all_words if v189._excluded_reason_v189(w, lex.get(w) or {})]
    chk("08 filter leakage zero", not leaks, leaks[:5])
    chk("09 no duplicate / empty cards", all(c.get("w") and c.get("zh") for s in order for c in core[s]["cards"] + adv[s]["cards"]), "")
    for s in order:
        chk(f"10 {s} weeks nonempty", all(len(w.get("target_words", [])) == ww[s] for w in core[s]["weeks"] + adv[s]["weeks"])
            and len(core[s]["weeks"]) == core_w[s] and len(adv[s]["weeks"]) == adv_w[s],
            {"core": len(core[s]["weeks"]), "advanced": len(adv[s]["weeks"]), "target": ww[s]})

    bands = {x["stage"]: x["bands"] for x in vol["stages"]}
    chk("11 primary_low pure G1", bands["primary_low"] == {"G1": 150}, bands["primary_low"])
    chk("12 primary_mid pure G2", bands["primary_mid"] == {"G2": 240}, bands["primary_mid"])
    chk("13 primary_high no G4+", all(k in ("G1", "G2", "G3") for k in bands["primary_high"]), bands["primary_high"])
    chk("14 bridge G3/G4 only", all(k in ("G3", "G4") for k in bands["bridge"]), bands["bridge"])
    chk("15 junior not G7-heavy", bands["junior"].get("G7", 0) <= 20 and bands["junior"].get("G3", 0) >= 500, bands["junior"])
    chk("16 senior not G7-heavy", bands["senior"].get("G7", 0) <= 100 and bands["senior"].get("G3", 0) >= 400
        and sum(bands["senior"].get(k, 0) for k in ("G5", "G6")) >= 450, bands["senior"])

    pos = {x["stage"]: x["pos"] for x in vol["stages"]}
    chk("17 POS balance primary", pos["primary_low"].get("verb", 0) >= 12 and pos["primary_low"].get("noun", 0) >= 80
        and pos["primary_high"].get("verb", 0) >= 20 and pos["primary_mid"].get("verb", 0) >= 30,
        {k: pos[k] for k in ("primary_low", "primary_mid", "primary_high")})
    chk("18 POS balance secondary", all(pos[s].get("verb", 0) >= 100 and pos[s].get("noun", 0) >= 400 for s in ("junior", "senior")),
        {k: pos[k] for k in ("junior", "senior")})
    zipf = {x["stage"]: x["avg_zipf"] for x in vol["stages"]}
    chk("19 primary zipf sanity", all(zipf[s] >= 4.5 for s in ("primary_low", "primary_mid", "primary_high")), zipf)

    pa = vol["preset_alignment"]
    chk("20 primary_high vs primary_core", pa["primary_high_vs_primary_core"]["overlap_all_pct"] >= 94.0
        and pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0, pa["primary_high_vs_primary_core"])
    chk("21 junior vs junior_core", pa["junior_vs_junior_core"]["overlap_all_pct"] >= 85.0
        and pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0, pa["junior_vs_junior_core"])
    chk("22 senior vs senior_core", pa["senior_vs_senior_core"]["overlap_all_pct"] >= 99.0
        and pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0, pa["senior_vs_senior_core"])
    chk("23 senior inside senior_elective", pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0, pa["senior_vs_senior_elective"])
    chk("24 senior vs senior_selective", pa["senior_vs_senior_selective"]["overlap_all_pct"] >= 85.0, pa["senior_vs_senior_selective"])
    chk("25 no excluded word residue", not vol["excluded_word_checks"], vol["excluded_word_checks"])

    pre = pack["reader_precheck_summary"]
    chk("26 reader precheck", pre.get("flagged") == 0 and pre.get("passed", 0) > 0 and pre.get("schema") == "cijie-reader-audit-v189-1.0",
        {"total": pre.get("total"), "flagged": pre.get("flagged")})
    chk("27 weekly readers 181", pack["course_summary"]["weekly_reader_rows"] == 181 and pack["course_summary"]["unique_weekly_readers"] == 181,
        pack["course_summary"]["weekly_reader_rows"])
    rid_ok = True
    rid_sample = []
    for s in order:
        for w in core[s]["weeks"] + adv[s]["weeks"]:
            rid = str((w.get("passage") or {}).get("id") or "")
            if not rid.startswith("wr189_"):
                rid_ok = False
            rid_sample.append(rid)
    chk("28 reader ids wr189", rid_ok and len(set(rid_sample)) >= 181, rid_sample[:3])
    chk("29 anchor stories", pack["course_summary"]["anchor_stories_unique"] == 12 and pack["course_summary"]["anchor_story_assignments"] == 24
        and all(core[s]["anchor_story_count"] == 2 for s in order), pack["course_summary"]["anchor_story_assignments"])
    am = pack["audio_manifest_summary"]
    chk("30 audio manifest", am["version"] == "1.89.0" and am["rows"] == 6593 and am["word_rows"] == 3200 and am["sentence_rows"] == 3200
        and am["passage_rows"] == 181 and am["anchor_story_rows"] == 12 and am["bundled_audio_files"] == 0, am)

    st = v189.new_learning_state_v189()
    st2 = v189.record_practice_v189(st, stage_words["primary_low"][0], True, "dictation", "2026-12-28")
    ins = v189.build_learning_insights_v189(st2)
    chk("31 state/insights contract", st["schema"] == "cijie-learning-state-v189-1.0" and st["version"] == "1.89.0"
        and st2["schema"] == "cijie-learning-state-v189-1.0" and ins["schema"] == "cijie-learning-insights-v189-1.0"
        and st2["rev"] >= 1 and bool(st2["history"]), [st["schema"], ins["schema"], st2.get("rev")])
    chk("32 storage contract", pack["storage_contract"]["schema"] == "cijie-storage-contract-v189-1.0"
        and "cijie_learning_loop_v189_state_" in json.dumps(pack["storage_contract"], ensure_ascii=False), pack["storage_contract"].get("schema"))
    chk("33 PWA contract", pack["pwa_contract"]["cache_name"] == "cijie-pwa-v1.89.0", pack["pwa_contract"]["cache_name"])

    html_path = ROOT / "dist" / "cijie-learning-loop-v1.89.html"
    html = html_path.read_text(encoding="utf-8")
    chk("34 html hash matches build", html_path.stat().st_size == build["html_bytes"] and sha(html_path) == build["html_sha256"],
        {"bytes": html_path.stat().st_size, "sha": sha(html_path)})
    chk("35 html no placeholders", "__CIJIE_DATA__" not in html and "__VOLUME_PANEL__" not in html and "__VERSION__" not in html, "")
    chk("36 html content markers", "v1.89.0" in html and "学段词量口径面板" in html and "150" in html and "181 周" in html,
        {"v189": html.count("1.89.0"), "panel": "学段词量口径面板" in html})
    chk("37 html no stale 175", "175 周" not in html and "共 175" not in html, "")
    pwa = build["pwa"]
    chk("38 pwa files", (ROOT / pwa["index"]).is_file() and sha(ROOT / pwa["index"]) == pwa["index_sha256"]
        and pwa["index_sha256"] != build["html_sha256"] and pwa["cache_name"] == "cijie-pwa-v1.89.0", pwa["index_sha256"])
    sw = (ROOT / pwa["dir"] / "sw.js").read_text(encoding="utf-8")
    man = json.loads((ROOT / pwa["dir"] / "manifest.webmanifest").read_text(encoding="utf-8"))
    chk("39 pwa sw/manifest", 'cijie-pwa-v1.89.0' in sw and man["name"].find("学习闭环 5.0") >= 0 and man["start_url"] == "./index.html",
        man["name"])
    chk("40 browser e2e 18/18", e2e.get("all_passed") is True and e2e.get("passed") == 18 and e2e.get("failed") == 0,
        {"passed": e2e.get("passed"), "total": e2e.get("total")})

    frozen = {
        "cijie-learning-loop-v1.83.html": (343858, "ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7"),
        "cijie-learning-loop-v1.84.html": (1475768, "145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97"),
        "cijie-learning-loop-v1.85.html": (2726763, "00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f"),
        "cijie-learning-loop-v1.86.html": (3416368, "56cef176d265ccfa770f2f63d0801d22b3ad48f90da9649e29a14d574e58f0d6"),
        "cijie-learning-loop-v1.87.html": (3591254, "fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94"),
        "cijie-learning-loop-v1.88.html": (3613357, "df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb"),
    }
    bad = []
    for name, (size, digest) in frozen.items():
        p = ROOT / "dist" / name
        if not p.is_file() or p.stat().st_size != size or sha(p) != digest:
            bad.append(name)
    chk("41 frozen history guard", not bad, bad)

    passed = sum(1 for c in checks if c["ok"])
    report = {
        "schema": "cijie-learning-app-audit-v189-1.0", "version": "1.89.0", "kind": "learning_app_audit_v189",
        "passed": passed, "failed": len(checks) - passed, "total": len(checks), "all_passed": passed == len(checks),
        "synthetic": True, "human_review": False, "real_student_data": False,
        "checks": checks,
    }
    (R / "learning_app_audit_v189.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"learning_app_audit_v189: {passed}/{len(checks)} passed (failed={len(checks)-passed})")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:300])
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())