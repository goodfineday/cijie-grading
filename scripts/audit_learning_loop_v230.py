# -*- coding: utf-8 -*-
"""v2.3 八学段（含大学四级/六级）课程包、词量口径、阅读预检、状态契约、HTML/PWA 与历史守卫审计。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie import learning_loop_v184 as v184  # noqa: E402
from cijie import learning_loop_v230 as v230  # noqa: E402

R = ROOT / "reports" / "v1.18"
checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    pack = json.loads((R / "learning_pack_v230.json").read_text(encoding="utf-8"))
    vol = pack["curriculum_volume_v230"]
    build = json.loads((R / "learning_app_build_v230.json").read_text(encoding="utf-8"))
    e2e = json.loads((R / "pwa_e2e_v230.json").read_text(encoding="utf-8"))
    lex = v184._lexicon_by_word()
    order = list(v230.STAGE_ORDER_v230)

    chk("01 version", pack["version"] == "2.3.0" and cijie.__version__ == "2.3.0" and build["version"] == "2.3.0", pack["version"])
    chk("02 schemas", pack["schema"] == "cijie-learning-pack-v230-1.0" and pack["app_schema"] == "cijie-learning-app-v230-1.0"
        and vol["schema"] == "cijie-curriculum-volume-v230-1.0", [pack["schema"], vol["schema"]])
    chk("02b eight stage order", order == ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"]
        and list(v230.STAGE_SPECS_v230) == order and len(pack["stage_paths"]) == 8, order)

    core = pack["stage_course_packs"]
    adv = pack["stage_advanced_packs"]
    targets = {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140, "junior": 1020, "senior": 1400, "cet4": 900, "cet6": 1500}
    core_n = {"primary_low": 100, "primary_mid": 144, "primary_high": 150, "bridge": 80, "junior": 600, "senior": 700, "cet4": 500, "cet6": 750}
    adv_n = {"primary_low": 50, "primary_mid": 96, "primary_high": 100, "bridge": 60, "junior": 420, "senior": 700, "cet4": 400, "cet6": 750}
    core_w = {"primary_low": 10, "primary_mid": 12, "primary_high": 15, "bridge": 8, "junior": 30, "senior": 28, "cet4": 20, "cet6": 25}
    adv_w = {"primary_low": 5, "primary_mid": 8, "primary_high": 10, "bridge": 6, "junior": 21, "senior": 28, "cet4": 16, "cet6": 25}
    ww = {"primary_low": 10, "primary_mid": 12, "primary_high": 10, "bridge": 10, "junior": 20, "senior": 25, "cet4": 25, "cet6": 30}
    cum = {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780, "junior": 1800, "senior": 3200, "cet4": 4100, "cet6": 5600}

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
    chk("04 unique 5600", len(all_words) == 5600 and len(set(all_words)) == 5600, {"rows": len(all_words), "unique": len(set(all_words))})
    chk("05 core+advanced total", pack["course_summary"]["core_words_total"] == 3024 and pack["course_summary"]["advanced_words_total"] == 2576
        and pack["course_summary"]["total_course_words"] == 5600, pack["course_summary"]["core_words_total"])
    chk("06 cumulative", {x["stage"]: x["cumulative_words"] for x in vol["cumulative"]} == cum and vol["total_words"] == 5600
        and vol["unique_words"] == 5600, {x["stage"]: x["cumulative_words"] for x in vol["cumulative"]})
    chk("07 week totals", vol["total_weeks"] == 267 == sum(core_w[s] + adv_w[s] for s in order)
        and pack["course_summary"]["total_weeks"] == 267 and pack["course_summary"]["core_weeks_total"] == 148
        and pack["course_summary"]["advanced_weeks_total"] == 119, vol["total_weeks"])
    chk("07b placement items summary", pack["course_summary"].get("placement_items") == 54, pack["course_summary"].get("placement_items"))

    leaks = [(w, v230._excluded_reason_v230(w, lex.get(w) or {})) for w in all_words if v230._excluded_reason_v230(w, lex.get(w) or {})]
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
    chk("16a cet4 band profile", sum(bands["cet4"].values()) == 900 and bands["cet4"].get("G3", 0) <= 200
        and bands["cet4"].get("G7", 0) <= 180 and sum(bands["cet4"].get(k, 0) for k in ("G4", "G5")) >= 450, bands["cet4"])
    chk("16b cet6 advanced profile", sum(bands["cet6"].values()) == 1500 and sum(bands["cet6"].get(k, 0) for k in ("G5", "G6", "G7")) >= 900
        and bands["cet6"].get("G7", 0) >= 300 and bands["cet6"].get("G4", 0) >= 350, bands["cet6"])

    pos = {x["stage"]: x["pos"] for x in vol["stages"]}
    chk("17 POS balance primary", pos["primary_low"].get("verb", 0) == 28 and pos["primary_low"].get("adj", 0) == 28
        and pos["primary_low"].get("noun", 0) == 94 and pos["primary_mid"].get("verb", 0) == 42
        and pos["primary_mid"].get("adj", 0) == 43 and pos["primary_mid"].get("noun", 0) == 155
        and pos["primary_high"].get("verb", 0) >= 30 and pos["primary_high"].get("noun", 0) <= 175,
        {k: pos[k] for k in ("primary_low", "primary_mid", "primary_high")})
    chk("18 POS balance secondary", all(pos[s].get("verb", 0) >= 100 and pos[s].get("noun", 0) >= 400 for s in ("junior", "senior")),
        {k: pos[k] for k in ("junior", "senior")})
    chk("18a POS balance CET", pos["cet4"].get("verb", 0) >= 120 and pos["cet4"].get("noun", 0) >= 500
        and pos["cet6"].get("verb", 0) >= 180 and pos["cet6"].get("noun", 0) >= 800,
        {k: pos[k] for k in ("cet4", "cet6")})
    zipf = {x["stage"]: x["avg_zipf"] for x in vol["stages"]}
    chk("19 primary zipf sanity", zipf["primary_low"] >= 4.5 and zipf["primary_mid"] >= 4.5 and zipf["primary_high"] >= 4.2, zipf)
    chk("19a CET zipf sanity", 3.85 <= zipf["cet4"] <= 4.10 and 3.55 <= zipf["cet6"] <= 3.85 and zipf["cet6"] < zipf["cet4"],
        {k: zipf[k] for k in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6")})

    pa = vol["preset_alignment"]
    chk("20 primary_high vs primary_core", pa["primary_high_vs_primary_core"]["overlap_all_pct"] >= 94.0
        and pa["primary_high_vs_primary_core"]["eligible_coverage_pct"] == 100.0, pa["primary_high_vs_primary_core"])
    chk("21 junior vs junior_core", pa["junior_vs_junior_core"]["overlap_all_pct"] >= 85.0
        and pa["junior_vs_junior_core"]["eligible_coverage_pct"] == 100.0, pa["junior_vs_junior_core"])
    chk("22 senior vs senior_core", pa["senior_vs_senior_core"]["overlap_all_pct"] >= 98.5
        and pa["senior_vs_senior_core"]["eligible_coverage_pct"] == 100.0, pa["senior_vs_senior_core"])
    chk("23 senior inside senior_elective", pa["senior_vs_senior_elective"]["overlap_all_pct"] == 100.0, pa["senior_vs_senior_elective"])
    chk("24 senior vs senior_selective", pa["senior_vs_senior_selective"]["overlap_all_pct"] >= 85.0, pa["senior_vs_senior_selective"])
    c4 = pa["cet4_vs_cet4_core"]
    c6 = pa["cet6_vs_cet6_core"]
    sc4 = pa["senior_vs_cet4_core"]
    c6c4 = pa["cet6_vs_cet4_core"]
    chk("25 senior inside cet4_core", sc4["overlap_all_pct"] == 100.0 and sc4["eligible_coverage_pct"] >= 75.0, sc4)
    chk("25a cet4 vs cet4_core", c4["prefix_words"] == 4100 and c4["overlap_all_pct"] == 100.0
        and c4["eligible_coverage_pct"] >= 98.0, c4)
    chk("25b cet6 vs cet4_core", c6c4["prefix_words"] == 5600 and c6c4["overlap_all_pct"] >= 70.0
        and c6c4["eligible_coverage_pct"] == 100.0, c6c4)
    chk("25c cet6 vs cet6_core", c6["prefix_words"] == 5600 and c6["overlap_all_pct"] == 100.0
        and c6["eligible_coverage_pct"] >= 99.0, c6)
    chk("25d no excluded word residue", not vol["excluded_word_checks"], vol["excluded_word_checks"])
    chk("25e CET boundaries", vol.get("not_official_curriculum") is True and len(vol["benchmarks"]) == 6
        and {"cet4", "cet6"}.issubset({b.get("key") for b in vol["benchmarks"]}), [b.get("key") for b in vol["benchmarks"]])

    pre = pack["reader_precheck_summary"]
    chk("26 reader precheck", pre.get("flagged") == 0 and pre.get("passed", 0) > 0 and pre.get("schema") == "cijie-reader-audit-v230-1.0",
        {"total": pre.get("total"), "flagged": pre.get("flagged")})
    chk("27 weekly readers 267", pack["course_summary"]["weekly_reader_rows"] == 267 and pack["course_summary"]["unique_weekly_readers"] == 267,
        pack["course_summary"]["weekly_reader_rows"])
    rid_ok = True
    rid_sample = []
    for s in order:
        for w in core[s]["weeks"] + adv[s]["weeks"]:
            rid = str((w.get("passage") or {}).get("id") or "")
            if not rid.startswith("wr192_"):
                rid_ok = False
            rid_sample.append(rid)
    chk("28 reader ids wr192", rid_ok and len(set(rid_sample)) >= 267, rid_sample[:3])
    chk("29 anchor stories", pack["course_summary"]["anchor_stories_unique"] == 16 and pack["course_summary"]["anchor_story_assignments"] == 32
        and all(core[s]["anchor_story_count"] == 2 for s in order), pack["course_summary"]["anchor_story_assignments"])
    am = pack["audio_manifest_summary"]
    chk("30 audio manifest", am["version"] == "2.3.0" and am["rows"] == 11483 and am["word_rows"] == 5600 and am["sentence_rows"] == 5600
        and am["passage_rows"] == 267 and am["anchor_story_rows"] == 16 and am["bundled_audio_files"] == 0, am)
    asa = pack["anchor_story_audit_summary"]
    chk("30a anchor story audit", asa.get("stories") == 16 and asa.get("unique_ids") == 16 and asa.get("flagged") == 0
        and asa.get("passed") is True, asa)

    pl = pack["placement"]
    chk("30b placement 54 items", pl["schema"] == "cijie-placement-v230-1.0" and pl["item_count"] == 54 and len(pl["items"]) == 54
        and pl["scoring_thresholds"].get("cet4") == 44 and pl["scoring_thresholds"].get("cet6") == 50
        and {"CET4", "CET6"}.issubset(set(pl["bands"])), {"count": pl["item_count"], "thresholds": pl["scoring_thresholds"]})
    chk("30c placement band items", all(sum(1 for x in pl["items"] if x.get("band") == b) == 6 for b in pl["bands"]), pl["bands"])
    sp_codes = [x.get("code") for x in pack["stage_paths"]]
    chk("30d stage paths & task plan", sp_codes == order and all(x in pack["stage_task_plan"] for x in order)
        and pack["stage_task_plan"]["cet4"]["minutes"] == 25 and pack["stage_task_plan"]["cet6"]["minutes"] == 30, sp_codes)
    routes = {x.get("code"): x.get("entry_stage") for x in pack["entry_routes"]}
    chk("30e entry routes", len(pack["entry_routes"]) >= 6 and routes.get("cet4_start") == "cet4" and routes.get("cet6_start") == "cet6", routes)
    chk("30f capability map", [x.get("stage") for x in pack["capability_map"]] == order, [x.get("stage") for x in pack["capability_map"]])
    gs = pack["grammar_scope"]
    chk("30g grammar scope CET", isinstance(gs, dict) and all(x in gs.get("stages", {}) for x in order)
        and len(gs["stages"]["cet4"]) >= 1 and len(gs["stages"]["cet6"]) >= 1,
        {k: len(v) for k, v in (gs.get("stages") or {}).items() if k in ("cet4", "cet6")})

    st = v230.new_learning_state_v230()
    st2 = v230.record_practice_v230(st, stage_words["cet4"][0], True, "dictation", "2026-12-28")
    ins = v230.build_learning_insights_v230(st2)
    chk("31 state/insights contract", st["schema"] == "cijie-learning-state-v230-1.0" and st["version"] == "2.3.0"
        and st2["schema"] == "cijie-learning-state-v230-1.0" and ins["schema"] == "cijie-learning-insights-v230-1.0"
        and st2["rev"] >= 1 and bool(st2["history"]), [st["schema"], ins["schema"], st2.get("rev")])
    chk("32 storage contract", pack["storage_contract"]["schema"] == "cijie-storage-contract-v230-1.0"
        and "cijie_learning_loop_v230_state_" in json.dumps(pack["storage_contract"], ensure_ascii=False), pack["storage_contract"].get("schema"))
    chk("33 PWA contract", pack["pwa_contract"]["cache_name"] == "cijie-pwa-v2.3.0", pack["pwa_contract"]["cache_name"])

    html_path = ROOT / "dist" / "cijie-learning-loop-v2.3.html"
    html = html_path.read_text(encoding="utf-8")
    chk("34 html hash matches build", html_path.stat().st_size == build["html_bytes"] and sha(html_path) == build["html_sha256"],
        {"bytes": html_path.stat().st_size, "sha": sha(html_path)})
    chk("35 html no placeholders", "__CIJIE_DATA__" not in html and "__VOLUME_PANEL__" not in html and "__VERSION__" not in html, "")
    chk("36 html content markers", "v2.3.0" in html and "学段词量口径面板" in html and "5,600" in html and "267 个" in html
        and "54 题起点诊断" in html and "大学四级（CET-4）" in html and "大学六级（CET-6）" in html
        and "课程走完 ≠ 学段达标" in html and "四层口径" in html and "词族等效" in html and "动态参考达标线" in html and "AI 模拟教研面板" in html and "647 词" in html and "4,072" in html and "3,791" in html,
        {"v230": html.count("2.3.0"), "panel": "学段词量口径面板" in html})
    chk("36a track labels & completion", vol["track_labels"]["core"]["name_zh"] == "基础段"
        and vol["track_labels"]["advanced"]["name_zh"] == "提升段"
        and all(s.get("completion_rule") == "stage_target_requires_core_plus_advanced" for s in vol["stages"]), vol["track_labels"])
    chk("36b core-only cumulative exposed", {x["stage"]: x["cumulative_words_if_core_only"] for x in vol["cumulative"]} ==
        {"primary_low": 100, "primary_mid": 244, "primary_high": 394, "bridge": 474,
         "junior": 1074, "senior": 1774, "cet4": 2274, "cet6": 3024},
        {x["stage"]: x["cumulative_words_if_core_only"] for x in vol["cumulative"]})
    chk("36c senior milestones & optional branch", any(m["cumulative_words"] == 2750 and m["stage_week"] == 38 for m in vol["stages"][5]["milestones"])
        and any(m["cumulative_words"] == 2950 and m["stage_week"] == 46 for m in vol["stages"][5]["milestones"])
        and any(m["cumulative_words"] == 3200 for m in vol["stages"][5]["milestones"])
        and not any(m["cumulative_words"] == 2100 for m in vol["stages"][5]["milestones"])
        and len(vol.get("optional_branches") or []) == 1
        and vol["optional_branches"][0]["additional_words"] == 647
        and vol["optional_branches"][0]["week_words"] == 13.0 and vol["optional_branches"][0]["weeks"] == 50
        and vol["optional_branches"][0]["accelerated_weeks"] == 26,
        vol.get("optional_branches"))
    chk("36d preset accounting & pace", len(vol.get("preset_accounting") or []) == 11
        and vol["preset_accounting"][-2]["preset_total_words"] == 4500 and vol["preset_accounting"][-2]["eligible_content_words"] == 4143
        and vol["preset_accounting"][-1]["preset_total_words"] == 6000 and vol["preset_accounting"][-1]["eligible_content_words"] == 5625
        and vol["pace_policy"]["weeks_are_course_weeks"] is True
        and vol["stages"][4]["school_weeks_reference"] == 108 and vol["stages"][4]["sync_week_words"] == 9.4,
        {"preset": vol["preset_accounting"][-1], "pace": vol["pace_policy"]["note"]})
    chk("36e placement policy & CET official note", vol["placement_policy"]["not_vocabulary_size_estimate"] is True
        and "5,418" in vol["official_cet_note"] and "未复制" in vol["official_cet_note"]
        and "不代表官方大纲覆盖率" in vol["official_cet_note"], vol["placement_policy"]["title"])
    chk("37 html no stale versions", "181 周" not in html and "54 题诊断定级" not in html and "六学段" not in html
        and "学习应用 5.0" not in html and "128 篇读本朗读脚本" not in html and "12 篇原创连续叙事锚定故事" not in html, "")
    pwa = build["pwa"]
    chk("38 pwa files", (ROOT / pwa["index"]).is_file() and sha(ROOT / pwa["index"]) == pwa["index_sha256"]
        and pwa["index_sha256"] != build["html_sha256"] and pwa["cache_name"] == "cijie-pwa-v2.3.0", pwa["index_sha256"])
    sw = (ROOT / pwa["dir"] / "sw.js").read_text(encoding="utf-8")
    man = json.loads((ROOT / pwa["dir"] / "manifest.webmanifest").read_text(encoding="utf-8"))
    chk("39 pwa sw/manifest", "cijie-pwa-v2.3.0" in sw and man["name"].find("学习闭环 7.3") >= 0 and man["start_url"] == "./index.html",
        man["name"])
    chk("40 browser e2e 20/20", e2e.get("all_passed") is True and e2e.get("passed") == 20 and e2e.get("failed") == 0,
        {"passed": e2e.get("passed"), "total": e2e.get("total")})

    frozen = {
        "cijie-learning-loop-v1.83.html": (343858, "ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7"),
        "cijie-learning-loop-v1.84.html": (1475768, "145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97"),
        "cijie-learning-loop-v1.85.html": (2726763, "00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f"),
        "cijie-learning-loop-v1.86.html": (3416368, "56cef176d265ccfa770f2f63d0801d22b3ad48f90da9649e29a14d574e58f0d6"),
        "cijie-learning-loop-v1.87.html": (3591254, "fddeabfbd3b39f2dc87f79d1cc484cf06696a7f84c7df3b766be4cfe4d3f4c94"),
        "cijie-learning-loop-v1.88.html": (3613357, "df6f0cbbcbec3aa171370d3568a6b9f699493e2bd69bf237453a434b5f1f8fdb"),
        "cijie-learning-loop-v1.89.html": (3879625, "bb54686c91fa3f9c83309e7540fbd35317a75a131e4efccda4206e9a5bf4b40d"),
        "cijie-learning-loop-v1.90.html": (5643558, "b954c9c785ee58c90399048addd527efeee26c27f8cc0f664bcf8f79db468cd4"),
        "cijie-learning-loop-v1.91.html": (5704500, "e4d17930a47199b57223e1354efe405759052db2fff3f6fdf40651a64d9825f0"),
        "cijie-learning-loop-v1.92.html": (5763262, "9c6d1cf4b84c3d9eae26af208cff7a785fe883eda6f1952eb6253d2392906182"),
    }
    bad = []
    for name, (size, digest) in frozen.items():
        p = ROOT / "dist" / name
        if not p.is_file() or p.stat().st_size != size or sha(p) != digest:
            bad.append(name)
    chk("41 frozen history guard", not bad, bad)

    eq_targets = {"primary_low": 205, "primary_mid": 490, "primary_high": 777, "bridge": 935,
                  "junior": 2005, "senior": 3425, "cet4": 4343, "cet6": 5858}
    chk("42 equivalent total targets", {x["stage"]: x["total_equivalent_words"] for x in vol["stages"]} == eq_targets
        and vol["total_equivalent_words"] == 5858
        and {x["stage"]: x["cumulative_total_equivalent_words"] for x in vol["cumulative"]} == eq_targets,
        {x["stage"]: x["total_equivalent_words"] for x in vol["stages"]})
    chk("43 function word inventory", vol["function_word_inventory"]["total_unique_words"] == 258
        and len(vol["function_word_inventory"]["words"]) == 258
        and vol["phrase_inventory"]["total_phrase_entries"] == 1094
        and vol["phrase_inventory"]["unique_phrases"] == vol["phrase_inventory"]["total_phrase_entries"]
        and vol["phrase_inventory"]["unique_phrases_with_supplement"] == 1475
        and vol["phrase_inventory"]["supplement_phrases_added"] == 381,
        {"function_words": vol["function_word_inventory"]["total_unique_words"],
         "phrases": vol["phrase_inventory"]["total_phrase_entries"]})
    chk("44 grade pathways 4", len(vol["grade_pathways"]) == 4
        and {p["code"] for p in vol["grade_pathways"]} == {"six_three_first_grade", "six_three_third_grade", "five_four_first_grade", "five_four_third_grade"}
        and next(p for p in vol["grade_pathways"] if p["code"] == "six_three_third_grade")["primary_exit_content_words"] == 490
        and next(p for p in vol["grade_pathways"] if p["code"] == "six_three_third_grade")["primary_exit_total_equivalent_words"] == 627
        and next(p for p in vol["grade_pathways"] if p["code"] == "six_three_third_grade")["primary_exit_family_equivalent_words"] == 621,
        [(p["code"], p["primary_exit_content_words"], p["primary_exit_total_equivalent_words"]) for p in vol["grade_pathways"]])
    chk("45 school systems & weekly load policy", set(vol["school_systems"]) == {"6-3", "5-4"}
        and vol["school_systems"]["5-4"]["school_weeks"]["primary_low"] == 60
        and vol["school_systems"]["5-4"]["school_weeks"]["junior"] == 144
        and vol["pace_policy"]["weekly_load_policy"]["default_mode"] == "school_sync"
        and "54 周约 9.5 词/周" in vol["pace_policy"]["weekly_load_policy"]["cet6_note"] and "约 12.5 词/周" in vol["pace_policy"]["weekly_load_policy"]["cet6_note"],
        {"systems": list(vol["school_systems"]), "default_mode": vol["pace_policy"]["weekly_load_policy"].get("default_mode")})
    chk("46 junior milestones", any(m["cumulative_words"] == 1360 and m["cumulative_total_equivalent_words"] == 1545 for m in vol["stages"][4]["milestones"])
        and any(m["cumulative_words"] == 1540 and m["cumulative_total_equivalent_words"] == 1725 for m in vol["stages"][4]["milestones"]),
        vol["stages"][4]["milestones"])
    chk("47 mastery adjusted targets", all(s.get("mastery_adjusted_target", {}).get("stable_content_words_target") == round(s["cumulative_words"] * 0.85)
        for s in vol["stages"]) and vol["mastery_policy"]["retention_assumption"] == 0.85
        and ins.get("mastery_adjusted", {}).get("current_stable_words") == 0
        and ins.get("mastery_adjusted", {}).get("stable_content_words_target") == 544,
        {s["stage"]: s["mastery_adjusted_target"]["stable_content_words_target"] for s in vol["stages"]})
    chk("48 first-week POS diversity & ordering", all(s.get("first_week_pos_count", 0) >= 3 for s in vol["stages"])
        and all(v >= 2 for v in vol["ordering_policy"]["first_week_pos"]["cet4"].values())
        and all(len(v) >= 3 for v in vol["ordering_policy"]["first_week_pos"].values())
        and vol["ordering_policy"]["first_week_preview"]["cet4"][0] not in ("sheriff", "dashing", "vanity", "victor", "specimen")
        and vol["ordering_policy"]["first_week_preview"]["cet6"][0] not in ("resident", "collapse", "reliable"),
        {k: vol["ordering_policy"]["first_week_preview"][k][:5] for k in ("primary_low", "cet4", "cet6")})
    chk("49 position labels & attainment", len(vol["attainment_positions"]) == 5
        and all(s.get("position_label") and s.get("school_grades_default") and s.get("school_grades_third_grade_start")
                for s in vol["stages"])
        and all(s.get("attainment_position") for s in vol["stages"] if s["stage"] in vol["attainment_positions"]),
        {s["stage"]: s.get("position_label") for s in vol["stages"]})
    chk("50 boundaries stay synthetic", vol.get("synthetic") is True and vol.get("human_review") is False
        and vol.get("real_student_data") is False and pack.get("synthetic") is True and pack.get("human_review") is False,
        {"vol_synthetic": vol.get("synthetic"), "pack_synthetic": pack.get("synthetic")})

    # ---- v2.3 governance checks ----
    fam_targets = {"primary_low": 150, "primary_mid": 387, "primary_high": 632, "bridge": 767,
                   "junior": 1728, "senior": 2979, "cet4": 3793, "cet6": 5083}
    feq_targets = {"primary_low": 205, "primary_mid": 487, "primary_high": 769, "bridge": 922,
                   "junior": 1933, "senior": 3204, "cet4": 4036, "cet6": 5341}
    wfa = vol["word_family_accounting"]
    chk("51 word family accounting", vol["total_words"] == 5600 and vol["total_word_families"] == 5083
        and vol["total_family_equivalent_words"] == 5341 and vol["total_equivalent_words"] == 5858
        and wfa["total_content_headwords"] == 5600 and wfa["total_word_families"] == 5083
        and wfa["total_base_headwords"] == 5005 and wfa["total_derivation_headwords"] == 595
        and wfa["derivation_reduction_vs_headwords"] == 517
        and {x["stage"]: x.get("word_families_cumulative") for x in vol["stages"]} == fam_targets
        and {x["stage"]: x.get("family_equivalent_total") for x in vol["stages"]} == feq_targets
        and {x["stage"]: x.get("cumulative_word_families") for x in vol["cumulative"]} == fam_targets
        and {x["stage"]: x.get("cumulative_family_equivalent_words") for x in vol["cumulative"]} == feq_targets,
        {"families": vol["total_word_families"], "family_eq": vol["total_family_equivalent_words"]})
    chk("52 function word spiral quotas", vol["function_word_spiral"]["policy"]["introduce_quota_by_stage"] ==
        {"primary_low": 55, "primary_mid": 45, "primary_high": 37, "bridge": 18, "junior": 50, "senior": 20, "cet4": 18, "cet6": 15}
        and [x["function_words_cumulative"] for x in vol["stages"]] == [55, 100, 137, 155, 205, 225, 243, 258]
        and vol["function_word_spiral"]["total_unique_words"] == 258
        and all(len(v.get("word_list") or []) == v.get("quota") for v in vol["function_word_spiral"]["by_stage"].values())
        and vol["function_word_spiral"]["grade_band_alignment"]["late_beyond_window_count"] == 0
        and vol["function_word_spiral"]["by_stage"]["primary_low"]["word_list"][:6] == ["hello", "hi", "goodbye", "please", "thank", "thanks"],
        vol["function_word_spiral"]["policy"]["introduce_quota_by_stage"])
    ref = vol["reference_attainment_v230"]
    targets = {t["key"]: t for t in ref["targets"]}
    def _reach(t, k):
        r = t.get(k) or {}
        return (r.get("stage"), r.get("track"), r.get("stage_week"))
    chk("53 dynamic reference attainment", len(ref["targets"]) == 10
        and _reach(targets["primary_2_lower"], "reached_headword_equivalent") == ("primary_high", "core", 8)
        and _reach(targets["primary_2_lower"], "reached_family_equivalent") == ("primary_high", "core", 9)
        and _reach(targets["primary_2_upper"], "reached_headword_equivalent") == ("bridge", "core", 1)
        and _reach(targets["primary_2_upper"], "reached_family_equivalent") == ("bridge", "core", 2)
        and _reach(targets["junior_3"], "reached_headword_equivalent") == ("junior", "advanced", 31)
        and _reach(targets["junior_3plus_base"], "reached_headword_equivalent") == ("junior", "advanced", 41)
        and _reach(targets["senior_selective_low"], "reached_headword_equivalent") == ("senior", "advanced", 39)
        and _reach(targets["cet4_official"], "reached_headword_equivalent") == ("cet4", "advanced", 29)
        and _reach(targets["cet6_official"], "reached_headword_equivalent") == ("cet6", "advanced", 36)
        and targets["cet6_official"].get("family_reached_within_course") is False
        and targets["cet6_official"].get("family_gap_at_course_end") == 77,
        {k: (_reach(v, "reached_headword_equivalent"), _reach(v, "reached_family_equivalent")) for k, v in targets.items()})
    dual = vol["dual_target_policy"]["stage_targets"]
    chk("54 dual targets recognition/production", dual["primary_low"] == {"recognition_cumulative": 150, "production_range": [60, 90]}
        and dual["primary_high"]["production_range"] == [300, 400] and dual["junior"]["production_range"] == [900, 1100]
        and dual["cet4"]["production_range"] == [2200, 2500] and dual["cet6"]["production_range"] == [2800, 3200]
        and all(s.get("dual_targets") for s in vol["stages"]), dual["cet6"])
    pq = vol["phrase_quota_policy"]
    chk("55 phrase quota", pq["total_required_target"] == 1000 and pq["total_actual_entries"] == 1094
        and pq["total_supplement_added"] == 381 and pq["total_unique_available"] == 1475
        and pq["policy"]["required_target_by_stage"] == {"primary_low": 30, "primary_mid": 40, "primary_high": 50, "bridge": 30, "junior": 150, "senior": 240, "cet4": 220, "cet6": 240}
        and all(x.get("fits_actual_inventory") for x in pq["by_stage"].values())
        and vol["phrase_supplement_v230"]["all_required_targets_fit"] is True
        and {k: v.get("supplement_phrases_added") for k, v in pq["by_stage"].items()} ==
            {"primary_low": 0, "primary_mid": 0, "primary_high": 0, "bridge": 0, "junior": 0, "senior": 73, "cet4": 140, "cet6": 168},
        pq["total_required_target"])
    lp = vol["learning_load_policy"]; ag = vol["age_gate_policy"]
    chk("56 load caps & age gate", lp["daily_minutes_cap_by_stage"] == {"primary_low": 15, "primary_mid": 20, "primary_high": 25, "bridge": 25, "junior": 30, "senior": 35, "cet4": 35, "cet6": 40}
        and lp["accelerated_mode_default"] is False and lp["early_primary_acceleration_requires_guardian"] is True
        and lp.get("default_mode") == "school_sync" and lp.get("accelerated_mode_opt_in") is True
        and ag["recommended_min_age_by_stage"] == {"primary_low": 5, "primary_mid": 8, "primary_high": 10, "bridge": 11, "junior": 12, "senior": 15, "cet4": 16, "cet6": 18}
        and all(s.get("learning_load_cap") and s.get("age_gate") for s in vol["stages"]), lp["daily_minutes_cap_by_stage"])
    tm = vol["theme_matrix_v230"]["by_stage"]
    gen_share = round(100 * sum(x["general_or_unlabeled"] for x in tm.values()) / 5600, 1)
    lex_share = round(sum(x["lexicon_general_share_pct"] * s["total_words"] for s, x in zip(vol["stages"], tm.values())) / 5600, 1)
    chk("57 theme matrix audit", abs(gen_share - 60.4) <= 0.5 and abs(lex_share - 68.1) <= 0.5
        and "七成" in vol["theme_matrix_v230"]["policy"]["backlog"]
        and all(x.get("avg_syllables") is not None and x.get("avg_concreteness") is not None for x in tm.values())
        and tm["cet6"]["general_share_pct"] <= 70.0 and tm["primary_low"]["general_share_pct"] <= 32.0
        and vol["theme_matrix_v230"]["policy"]["synthetic"] is True and vol["theme_matrix_v230"]["policy"]["human_review"] is False,
        {"general_share_pct": gen_share, "lexicon_share_pct": lex_share, "cet6": tm["cet6"]["general_share_pct"]})
    pp = vol["pathway_planner"]["sample_plans"]
    chk("58 pathway planner", len(pp) == 8 and all(x.get("total_weeks", 0) > 0 for x in pp.values())
        and pp["junior_to_cet6_with_300_known_words"]["known_content_words_credit"] == 300
        and pp["six_three_first_grade_to_cet6_standard_sustainable"]["mode"] == "standard_sustainable"
        and pp["six_three_first_grade_to_cet6_standard_sustainable"]["total_weeks"] == 466
        and pp["six_three_first_grade_to_cet6_accelerated"]["total_weeks"] == 267
        and pp["senior_to_cet6_school_sync_with_800_known_words"]["mode"] == "school_sync"
        and pp["six_three_first_grade_to_cet6_school_sync"]["total_weeks"] == 522,
        {k: v.get("total_weeks") for k, v in pp.items()})
    panel = vol["synthetic_teacher_panel"]
    chk("59 synthetic teacher panel", panel["reviewer_count"] == 6 and len(panel["reviewers"]) == 6
        and all("AI 模拟" in r["role"] for r in panel["reviewers"])
        and panel.get("synthetic") is True and panel.get("human_review") is False and bool(panel.get("open_items_requiring_human_review")),
        [r["role"] for r in panel["reviewers"]])
    sc = pack["storage_contract"]
    html_tpl = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v230.html").read_text(encoding="utf-8")
    chk("60 storage migration safety", sc["local_storage_prefix"] == "cijie_learning_loop_v230_state_"
        and sc["profiles_key"] == "cijie_learning_loop_v192_profiles"
        and sc["current_profile_key"] == "cijie_learning_loop_v192_current_profile"
        and "cijie_learning_loop_v192_state_" in sc["legacy_prefixes"]
        and 'var PROFILES_KEY = "cijie_learning_loop_v192_profiles";' in html_tpl
        and 'var STATE_PREFIX = "cijie_learning_loop_v230_state_";' in html_tpl,
        {"prefix": sc["local_storage_prefix"], "profiles_key": sc["profiles_key"]})
    chk("61 v230 html markers", "学段词量口径面板（v2.3）" in html and "四层口径" in html and "词族等效总词目" in html
        and "动态参考达标线" in html and "认读 / 产出双目标" in html and "AI 模拟教研面板" in html
        and "三层口径" not in html and "学段达标 = 基础段 + 提升段" not in html,
        {"v230_panel": "学段词量口径面板（v2.3）" in html})
    chk("62 insights v230 fields", all(k in ins for k in ("dual_targets", "attainment_reference", "dynamic_pathway"))
        and ins["dual_targets"]["recognition_cumulative_target"] == 640
        and ins["dynamic_pathway"]["total_weeks"] > 0, list(ins.get("dual_targets", {}).keys()))

    # ---- v2.3 specific checks ----
    spell = vol["spelling_variant_accounting_v230"]
    variants = {g["variant"] for g in spell["policy"]["groups"]}
    preferred = {g["preferred"] for g in spell["policy"]["groups"]}
    course_words = set()
    for s in pack.get("stages", []):
        for w in s.get("core_words_data", []):
            course_words.add(w.get("word"))
    carrier_cards = [c for s in order for c in core[s]["cards"] + adv[s]["cards"] if c.get("spelling_variants")]
    chk("63 spelling variants merged", spell["groups_total"] == 30
        and spell["variants_removed_from_course_pools"] == 26
        and set(spell.get("removed_words") or []) <= variants and len(spell.get("removed_words") or []) == 26
        and not (variants & set(all_words)) and not (preferred & variants)
        and len(carrier_cards) >= 9
        and any(c["w"] == "theater" and "theatre" in c["spelling_variants"] for c in carrier_cards),
        {"variants_removed": spell["variants_removed_from_course_pools"], "carrier_cards": len(carrier_cards),
         "variants_left_in_course": sorted(variants & set(all_words))})
    fo = vol["family_ordering_v230"]
    chk("64 family ordering base before derivation", fo["remaining_violations"] == 36
        and fo["families_reordered"] == 44 and fo["within_stage_position_fixes"] == 44
        and fo["cross_stage_deferred_count"] == 35
        and fo["whole_word_first_only_family_count"] == 78
        and any(x["family_id"] == "paint" and x["after"] == ["paint", "painter"] for x in fo["example_swaps"])
        and any(x["family_id"] == "teach" and x["derivative"] == "teacher" for x in fo["cross_stage_deferred_examples"]),
        {k: fo.get(k) for k in ("families_reordered", "remaining_violations", "cross_stage_deferred_count", "whole_word_first_only_family_count")})
    ls = vol["load_simulation_v230"]
    chk("65 interval review load simulation", ls["all_fit_daily_cap"] is True and ls["all_fit_weekly_cap"] is True
        and ls["synthetic"] is True and ls["human_review"] is False
        and {k: v["steady_peak_daily_minutes"] for k, v in ls["by_stage"].items()} ==
            {"primary_low": 12.7, "primary_mid": 14.04, "primary_high": 13.7, "bridge": 13.7, "junior": 23.4, "senior": 28.75, "cet4": 28.75, "cet6": 34.1}
        and all(v["fits_daily_cap"] for v in ls["by_stage"].values()),
        {k: (v["steady_peak_daily_minutes"], v["daily_minutes_cap"]) for k, v in ls["by_stage"].items()})
    jd = vol["junior_exit_dual_track_v230"]; br = vol["primary_start_bridge_pack_v230"]
    chk("66 junior dual-track exit and grade-3 starter bridge", jd["enriched_exit"]["content_words"] == 1800
        and jd["enriched_exit"]["word_families"] == 1728 and jd["enriched_exit"]["headword_equivalent"] == 2005
        and jd["enriched_exit"]["family_equivalent"] == 1933 and jd["enriched_exit"]["vs_2000_family_gap"] == 67
        and jd["standard_exit"]["content_words"] == 1600 and jd["standard_exit"]["headword_equivalent"] == 1805
        and jd["standard_exit"]["family_equivalent"] == 1744
        and jd["standard_exit"]["meets_1600_headword_equivalent"] is True
        and jd["standard_exit"]["meets_1800_family_equivalent"] is False
        and jd["junior_exit_vs_senior_compulsory_2100"]["gap_headword_equivalent"] == 95
        and br["word_count"] == 150 and len(br["words"]) == 150
        and br["before_bridge"]["headword_equivalent"] == 627 and br["after_bridge"]["headword_equivalent"] == 777
        and br["after_bridge"]["family_equivalent"] == 769,
        {"junior": jd["enriched_exit"], "standard": jd.get("standard_exit"), "bridge": (br["before_bridge"], br["after_bridge"])})
    ob = vol["optional_branches"][0]["four_layer"]
    chk("67 optional advanced branch four-layer accounting", ob["content_words"]["target"] == 3847
        and ob["word_families"]["target"] == 3566 and ob["headword_equivalent"]["target"] == 4072
        and ob["family_equivalent"]["target"] == 3791
        and ob["delta_vs_4000_4200"]["headword_equivalent_delta_vs_4000"] == 72
        and ob["delta_vs_4000_4200"]["family_equivalent_delta_vs_4000"] == -209
        and ob["benchmark_interpretation"]["headword_equivalent_status"] == "within_range"
        and ob["benchmark_interpretation"]["family_equivalent_status"] == "below_range"
        and ob["benchmark_interpretation"]["family_equivalent_gap_to_4000"] == 209
        and vol["optional_branches"][0]["week_words"] == 13.0 and vol["optional_branches"][0]["weeks"] == 50,
        {k: ob[k] for k in ("content_words", "word_families", "headword_equivalent", "family_equivalent")})
    sp_by = {p["code"]: p for p in pack["stage_paths"]}
    chk("68 stage_paths grade bands consistent with spec",
        sp_by["primary_low"]["grade_bands"] == ["1–2 年级（预备/启航）"] and sp_by["primary_low"]["lexicon_grade_bands"] == ["G1"]
        and sp_by["primary_mid"]["grade_bands"] == ["3–4 年级"] and sp_by["primary_mid"]["lexicon_grade_bands"] == ["G2"]
        and sp_by["primary_high"]["grade_bands"] == ["5–6 年级"] and sp_by["primary_high"]["lexicon_grade_bands"] == ["G1", "G2", "G3"]
        and all(isinstance(s["school_grades_default"], str) and s["school_grades_default"] for s in vol["stages"]),
        {k: (v["grade_bands"], v["lexicon_grade_bands"]) for k, v in sp_by.items()})

    # ---- v2.3 新增治理检查 ----
    cet4_note = vol["stages"][6]["milestones"][0]["note"]
    cet6_note = vol["stages"][7]["milestones"][0]["note"]
    chk("69 milestone stale numbers fixed", "低 118" not in cet4_note and "低 72" not in cet6_note
        and "低 111" in cet4_note and "低 77" in cet6_note and "低 118" not in html and "低 72" not in html, cet4_note[:80])
    fw_weeks = sum(len(w.get("function_words") or []) for s in order for w in core[s]["weeks"] + adv[s]["weeks"])
    fw_packs = sum(int(core[s].get("function_word_pack", {}).get("count", 0)) for s in order)
    chk("70 function words learnable", fw_packs == 258 and fw_weeks == 258
        and all(x.get("word") and x.get("zh") and x.get("example") for s in order for x in core[s]["function_word_pack"]["words"])
        and core["primary_low"]["function_word_pack"]["words"][0]["word"] == "hello",
        {"packs": fw_packs, "weeks": fw_weeks})
    ph_weeks = sum(len(w.get("phrase_supplement") or []) for s in order for w in core[s]["weeks"] + adv[s]["weeks"])
    ph_packs = sum(int(core[s].get("phrase_supplement_pack", {}).get("count", 0)) for s in order)
    chk("71 supplement phrases learnable", ph_packs == 381 and ph_weeks == 381
        and {s: core[s]["phrase_supplement_pack"]["count"] for s in ("senior", "cet4", "cet6")} == {"senior": 73, "cet4": 140, "cet6": 168}
        and all(x.get("p") and x.get("zh") and x.get("ex") for s in ("senior", "cet4", "cet6") for x in core[s]["phrase_supplement_pack"]["items"]),
        {"packs": ph_packs, "weeks": ph_weeks})
    diag = vol["ordering_policy"]["diagnostics"]
    chk("72 week ordering diagnostics", diag["total_adjacent_later_easier_pairs"] == 0
        and all(not r["first_week_below_stage_avg"] for r in diag["by_stage"].values())
        and diag["by_stage"]["cet6"]["first_week_avg_zipf"] >= diag["by_stage"]["cet6"]["stage_avg_zipf"],
        {k: (v["first_week_avg_zipf"], v["stage_avg_zipf"]) for k, v in diag["by_stage"].items()})
    cbp = {b["code"]: b for b in vol["cet_bridge_packs_v230"]}
    chk("73 CET bridge packs disclosed and repositioned", len(cbp) == 2 and sum(b["new_word_count"] for b in cbp.values()) == 17
        and cbp["cet4_bridge_optional"]["new_word_count"] == 9 and cbp["cet6_bridge_optional"]["new_word_count"] == 8
        and "衔接复习包" in cbp["cet4_bridge_optional"]["name_zh"] and "参考线附近" in cbp["cet4_bridge_optional"]["name_zh"]
        and "衔接复习包" in cbp["cet6_bridge_optional"]["name_zh"]
        and cbp["cet4_bridge_optional"]["reference_line_positioning"] == "near_reference_line_not_full_coverage"
        and cbp["cet4_bridge_optional"]["edge_words_excluded_count"] == 8
        and not (set(cbp["cet4_bridge_optional"]["new_words"]) & {"lizard", "emerald", "lavender", "slit"})
        and not (set(cbp["cet6_bridge_optional"]["new_words"]) & {"calmness", "darkly", "fanciful", "nameless"})
        and cbp["cet4_bridge_optional"]["family_review_count"] == 111
        and cbp["cet6_bridge_optional"]["family_review_count"] == 77
        and cbp["cet4_bridge_optional"]["after_bridge"]["residual_family_gap"] == 103
        and cbp["cet6_bridge_optional"]["after_bridge"]["residual_family_gap"] == 70
        and cbp["cet4_bridge_optional"]["after_bridge"]["residual_family_gap"] < cbp["cet4_bridge_optional"]["strict_family_gap"]
        and cbp["cet6_bridge_optional"]["after_bridge"]["residual_family_gap"] < cbp["cet6_bridge_optional"]["strict_family_gap"],
        {k: (v["new_word_count"], v["family_review_count"], v["after_bridge"]) for k, v in cbp.items()})
    chk("74 full learning load simulation", all("full_learning" in v for v in ls["by_stage"].values())
        and ls["all_fit_full_daily_cap"] is False
        and all(v["full_learning"]["steady_peak_daily_minutes"] >= v["steady_peak_daily_minutes"] for v in ls["by_stage"].values())
        and all(v["full_learning"]["recommended_weekly_new_words_for_full_cap"] <= v["weekly_new_words"] for v in ls["by_stage"].values()),
        {k: (v["full_learning"]["steady_peak_daily_minutes"], v["daily_minutes_cap"], v["full_learning"]["recommended_weekly_new_words_for_full_cap"]) for k, v in ls["by_stage"].items()})
    chk("75 new spelling variants removed", all(v in spell.get("removed_words", []) for v in ("mould", "plough", "catalogue"))
        and vol["spelling_variant_policy"]["groups_count"] == 30, spell.get("removed_words", [])[-8:])
    chk("76 template renders support modules", "function_words" in html_tpl and "phrase_supplement" in html_tpl
        and "本周功能词螺旋" in html and "本周必学短语" in html and "配套学习模块" in html,
        {"tpl": "function_words" in html_tpl, "built": "本周功能词螺旋" in html})
    # ---- v2.3 学段结构治理新增检查 ----
    purity = {s["stage"]: s for s in vol["stages"]}
    chk("77 learning role and stage band purity disclosed", all(
            s["learning_role_counts_v230"]["first_time"] + s["learning_role_counts_v230"]["enrichment"]
            + s["learning_role_counts_v230"]["gap_fill"] + s["learning_role_counts_v230"]["review"] == s["total_words"]
            for s in vol["stages"])
        and purity["primary_low"]["stage_band_purity_pct"] == 100.0
        and purity["junior"]["stage_band_purity_pct"] == 35.7
        and purity["senior"]["stage_band_purity_pct"] == 44.1
        and purity["cet4"]["stage_band_purity_pct"] == 31.1
        and purity["cet6"]["stage_band_purity_pct"] == 25.8
        and purity["junior"]["learning_role_counts_v230"] == {"first_time": 314, "enrichment": 50, "gap_fill": 656, "review": 0}
        and purity["senior"]["learning_role_counts_v230"] == {"first_time": 556, "enrichment": 61, "gap_fill": 283, "review": 500}
        and set(vol["learning_role_policy_v230"]["low_purity_stages_below_50pct"]) == {"junior", "senior", "cet4", "cet6"}
        and all(c.get("learning_role_v230") in ("first_time", "enrichment", "gap_fill", "review") for s in order for c in core[s]["cards"] + adv[s]["cards"]),
        {k: (v["stage_band_purity_pct"], v["learning_role_counts_v230"]) for k, v in purity.items()})
    pm = vol["pacing_modes_v230"]
    chk("78 three pacing modes and 522-week school calendar", pm["default_mode"] == "school_sync"
        and pm["self_study_default_mode"] == "standard_sustainable" and pm["accelerated_mode_default"] is False
        and pm["total_weeks_by_mode"] == {"school_sync": 522, "standard_sustainable": 466, "accelerated_sprint": 267}
        and pm["modes"]["school_sync"]["by_stage"]["bridge"]["weeks"] == 0
        and pm["modes"]["school_sync"]["by_stage"]["bridge"]["delivery_weeks"] == 18
        and pm["modes"]["school_sync"]["by_stage"]["cet4"]["weeks"] == 36
        and pm["modes"]["school_sync"]["by_stage"]["cet6"]["weeks"] == 54
        and pm["modes"]["school_sync"]["by_stage"]["cet4"]["weekly_new_words"] == 10.8
        and pm["modes"]["school_sync"]["by_stage"]["cet6"]["weekly_new_words"] == 9.5
        and all(v["weekly_new_not_above_sustainable_recommendation"] for v in pm["modes"]["school_sync"]["by_stage"].values())
        and all(v["fits_daily_cap_by_model"] for v in pm["modes"]["standard_sustainable"]["by_stage"].values())
        and pm["modes"]["accelerated_sprint"]["by_stage"]["junior"]["fits_daily_cap_by_model"] is False
        and pm["modes"]["accelerated_sprint"]["by_stage"]["cet6"]["fits_daily_cap_by_model"] is False
        and vol["pace_policy"]["default_mode"] == "school_sync"
        and vol["pace_policy"]["school_weeks_reference"]["bridge"] == 0
        and vol["pace_policy"]["school_weeks_reference"]["cet4"] == 36
        and vol["pace_policy"]["school_weeks_reference"]["cet6"] == 54
        and vol["school_systems"]["6-3"]["total_school_weeks"] == 522
        and vol["school_systems"]["5-4"]["school_weeks"]["cet4"] == 36
        and vol["school_systems"]["5-4"]["school_weeks"]["cet6"] == 54
        and vol["school_systems"]["5-4"]["total_school_weeks"] == 522,
        {"weeks": pm["total_weeks_by_mode"], "sync": {k: (v["weeks"], v["weekly_new_words"]) for k, v in pm["modes"]["school_sync"]["by_stage"].items()}})
    tm = vol["theme_matrix_v230"]["by_stage"]
    chk("79 theme and child eligibility audit fields", all("non_child_eligible_count" in v and "non_child_eligible_pct" in v for v in tm.values())
        and tm["primary_high"]["child_eligible_pct"] == 87.2 and tm["primary_high"]["non_child_eligible_count"] == 32
        and len(tm["primary_high"]["non_child_eligible_examples"]) == 12
        and "early_stage_child_eligible_below_95pct(87.2%)" in tm["primary_high"]["audit_flags"]
        and tm["primary_low"]["audit_flags"] == [] and tm["primary_mid"]["audit_flags"] == []
        and any("general_share_above_55pct" in f for f in tm["junior"]["audit_flags"]),
        {k: (v["child_eligible_pct"], v["non_child_eligible_count"], v["audit_flags"]) for k, v in tm.items()})
    chk("80 v1.97 panel and card template markers", all(x in html for x in (
            "学段新增词学习角色与带位纯度（v2.3 新增）", "三档学习节奏：学校同步 / 标准可持续 / 加速冲刺（v2.3 新增）",
            "初中标准出口（默认）", "衔接复习包（可选，参考线附近）", "默认按可持续节奏约每周 13.0 词"))
        and "学段带位纯度" in html_tpl and "learning_role_v230" in html_tpl
        and "learning_role_summary" in html_tpl and "pacing_modes_v230" in html,
        {"role_panel": "学段新增词学习角色与带位纯度（v2.3 新增）" in html, "template_role": "learning_role_v230" in html_tpl})
    chk("81 standard sustainable plan and v230 pathway policy", any(
            p.get("mode") == "standard_sustainable" and p.get("total_weeks") == 466
            for p in (vol.get("pathway_planner", {}).get("sample_plans") or {}).values())
        and any(p.get("mode") == "school_sync" and p.get("total_weeks") == 522
                for p in (vol.get("pathway_planner", {}).get("sample_plans") or {}).values())
        and "standard_sustainable" in vol.get("pathway_planner", {}).get("policy", "")
        and all(k in (vol.get("pathway_planner", {}).get("sample_plans") or {}) for k in (
            "six_three_first_grade_to_cet6_standard_sustainable", "senior_to_cet6_school_sync_with_800_known_words",
            "six_three_first_grade_to_cet6_school_sync")),
        {"sample_modes": sorted({p.get("mode") for p in (vol.get("pathway_planner", {}).get("sample_plans") or {}).values()}),
         "school_total": (vol.get("pathway_planner", {}).get("sample_plans", {}).get("six_three_first_grade_to_cet6_school_sync", {}) or {}).get("total_weeks")})
    chk("82 v230 storage fallback reads v197/v196/v195 states", "cijie_learning_loop_v197_state_" in sc["legacy_prefixes"]
        and "cijie_learning_loop_v196_state_" in sc["legacy_prefixes"]
        and "cijie_learning_loop_v195_state_" in sc["legacy_prefixes"]
        and "var STATE_PREFIX = \"cijie_learning_loop_v230_state_\";" in html_tpl,
        {"legacy_prefixes": sc["legacy_prefixes"][:4]})

    ssr = vol.get("stage_structure_report_v230") or {}
    sst = ssr.get("totals") or {}
    chk("83 stage structure four-book accounting and descriptive purity", sst.get("course_covered_words") == 5600
        and sst.get("band_new_words") == 2428 and sst.get("gap_fill_words") == 1526 and sst.get("review_words") == 1646
        and sst.get("band_new_pct") == 43.4
        and sst.get("kpi_mode") == "descriptive_only" and sst.get("hard_kpi_active") is False
        and set(sst.get("stages_below_legacy_kpi") or []) == {"junior", "senior", "cet4", "cet6"}
        and all(st.get("stage_structure_v230", {}).get("kpi_status") == "descriptive_only"
                and st["stage_structure_v230"]["band_new_words"] + st["stage_structure_v230"]["counts"]["gap_fill"]
                + st["stage_structure_v230"]["counts"]["review"] == st["total_words"] for st in vol["stages"])
        and vol["stages"][4]["stage_structure_v230"]["legacy_kpi_status"] == "below_legacy_target"
        and vol["stages"][4]["stage_structure_v230"]["display_aliases"]["gap_fill"] == "below_band_1"
        and len(vol["stages"][4]["stage_structure_v230"]["remediation_pack"]["sample_words"]) == 24
        and all(x in html for x in ("学段结构四本账：覆盖 / 带位新增 / 前置补漏 / 循环复习（v2.3 新增）",)),
        sst)
    cal = vol.get("calendar_normalization_v230") or {}
    ca = cal.get("school_sync_calendar_audit") or {}
    chk("84 calendar normalization and 522-week school-sync audit", cal.get("modes", {}).get("school_sync", {}).get("years_by_base", {}).get("school_calendar_36") == 14.5
        and cal.get("modes", {}).get("school_sync", {}).get("years_by_base", {}).get("self_study_48") == 10.88
        and cal.get("modes", {}).get("standard_sustainable", {}).get("years_by_base", {}).get("self_study_48") == 9.71
        and cal.get("modes", {}).get("accelerated_sprint", {}).get("years_by_base", {}).get("all_year_52") == 5.13
        and ca.get("real_school_college_weeks_reference") == 522 and ca.get("school_sync_weeks") == 522
        and ca.get("excess_weeks_vs_reference") == 0 and ca.get("exceeds_real_school_calendar") is False
        and ca.get("aligned_with_real_school_calendar") is True
        and ca.get("bridge_weeks_counted") == 0 and ca.get("bridge_optional_weeks") == 18 and ca.get("college_weeks") == 90
        and "522 周校准版" in ca.get("label_recommended", "")
        and "学年口径折算与学校同步审计（v2.3 新增）" in html,
        {"modes": cal.get("modes"), "audit": ca})
    tm7 = (vol.get("topic_multilabel_v230") or {}).get("by_stage") or {}
    chk("85 topic multilabel and general target disclosure", tm7.get("junior", {}).get("general_primary_share_pct") == 58.2
        and tm7.get("junior", {}).get("general_target_status") == "needs_manual_review"
        and tm7.get("junior", {}).get("multi_label_word_count", 0) > 0
        and tm7.get("primary_low", {}).get("multi_label_share_pct") is not None
        and (vol.get("topic_multilabel_v230") or {}).get("policy", {}).get("general_share_target_pct") == 50.0
        and "主题多标签初筛与 general 目标（v2.3 新增）" in html,
        {k: (v.get("multi_label_word_count"), v.get("general_primary_share_pct"), v.get("general_target_status")) for k, v in tm7.items()})
    phc = vol.get("primary_high_cleanup_v230") or {}
    chk("86 primary high cleanup raw fields retained", phc.get("child_eligible_pct") == 87.2 and phc.get("child_eligible_target_pct") == 95.0
        and phc.get("minimum_replacements_for_95pct") == 20 and len(phc.get("words_for_review") or []) == 32
        and phc.get("academic_or_formal_target_pct") == 2.0
        and "小学高适龄性清理清单（v2.3 新增）" in html,
        {"cleanup": phc.get("minimum_replacements_for_95pct"), "words": len(phc.get("words_for_review") or [])})
    # ---- v2.3 新增检查 ----
    dp = (vol.get("diagnostic_entry_plans_v230") or {}).get("by_stage") or {}
    chk("87 diagnostic entry plans", dp.get("junior", {}).get("profiles", {}).get("zero_prior", {}).get("effective_new_words") == 1020
        and dp.get("junior", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 626
        and dp.get("junior", {}).get("profiles", {}).get("school_baseline", {}).get("known_skip_words") == 394
        and dp.get("junior", {}).get("profiles", {}).get("school_baseline", {}).get("weekly_effective_new_words") == 5.8
        and dp.get("cet4", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 387
        and dp.get("cet4", {}).get("profiles", {}).get("school_baseline", {}).get("weekly_effective_new_words") == 10.8
        and dp.get("cet6", {}).get("profiles", {}).get("school_baseline", {}).get("effective_new_words") == 515
        and dp.get("cet6", {}).get("profiles", {}).get("school_baseline", {}).get("weekly_effective_new_words") == 9.5
        and dp.get("bridge", {}).get("school_sync_weeks") == 0 and dp.get("bridge", {}).get("optional_delivery_weeks") == 18
        and "v2.3 诊断入口" in html,
        {k: v.get("profiles", {}).get("school_baseline", {}).get("effective_new_words") for k, v in dp.items()})
    bf = vol.get("band_purity_feasibility_v230") or {}
    bfst = bf.get("by_stage") or {}
    chk("88 band purity feasibility ceiling and KPI downgrade", bf.get("cet6_g7_supply_words") == 588
        and bf.get("cet6_supply_only_ceiling_pct") == 39.2
        and bfst.get("cet6", {}).get("ceiling_band_purity_pct") == 39.2
        and bfst.get("cet6", {}).get("legacy_kpi_feasible_under_ceiling") is False
        and bfst.get("junior", {}).get("ceiling_band_purity_pct") == 100.0
        and bfst.get("senior", {}).get("ceiling_band_purity_pct") == 75.1
        and bfst.get("cet4", {}).get("ceiling_band_purity_pct") == 87.6
        and bf.get("total_ceiling_band_new_words") == 4227 and bf.get("total_ceiling_pct") == 75.5
        and bf.get("infeasible_legacy_kpis") == ["cet6"]
        and bf.get("policy", {}).get("mode") == "descriptive_only"
        and "39.2%" in bf.get("conclusion", "") and "数学上界" in html,
        {"cet6": bfst.get("cet6"), "total": bf.get("total_ceiling_pct"), "infeasible": bf.get("infeasible_legacy_kpis")})
    tc = (vol.get("text_coverage_v230") or {}).get("by_stage") or {}
    chk("89 text coverage audit and support glossary", tc.get("primary_low", {}).get("coverage_pct") == 69.9
        and tc.get("primary_mid", {}).get("coverage_pct") == 81.6
        and tc.get("primary_high", {}).get("coverage_pct") == 90.6
        and tc.get("bridge", {}).get("coverage_pct") == 91.9
        and tc.get("junior", {}).get("coverage_pct") == 96.5
        and tc.get("senior", {}).get("coverage_pct") == 97.2
        and tc.get("cet4", {}).get("coverage_pct") == 97.7
        and tc.get("cet6", {}).get("coverage_pct") == 98.0
        and set((vol.get("text_coverage_v230") or {}).get("stages_below_target") or []) == set()
        and all(v.get("meets_instructional_target") for v in tc.values())
        and tc.get("primary_low", {}).get("instructional_coverage_pct") == 87.0
        and all("support_glossary_v230" in wk for s in order for wk in core[s]["weeks"] + adv[s]["weeks"])
        and "读前支撑词" in html and "文本覆盖率" in html,
        {k: v.get("coverage_pct") for k, v in tc.items()})
    pht = vol.get("primary_high_tier_v230") or {}
    chk("90 primary high three-tier and register override", pht.get("productive_core_count") == 218
        and pht.get("receptive_only_count") == 27 and pht.get("defer_to_bridge_count") == 5
        and pht.get("register_override_count") == 10
        and pht.get("recognition_age_appropriate_pct") == 98.0
        and pht.get("productive_age_eligible_pct") == 100.0
        and pht.get("academic_or_formal_effective_pct") == 0.0
        and pht.get("meets_productive_target") is True and pht.get("meets_recognition_target") is True
        and pht.get("meets_academic_target") is True
        and set(pht.get("defer_to_bridge_words") or []) == {"quite", "whole", "perhaps", "rather", "however"}
        and "三层处理" in html,
        {k: pht.get(k) for k in ("productive_core_count", "receptive_only_count", "defer_to_bridge_count", "register_override_count", "academic_or_formal_effective_pct")})
    chk("91 v2.3 panel and guide markers", all(x in html for x in (
            "v2.3 诊断入口 / 校历校准 / 带位纯度天花板 / 文本覆盖率", "基准诊断后新学", "数学上界", "平均每周支撑词",
            "小学高 250 词三层处理"))
        and "support_glossary_v230" in html_tpl and "support_glossary_v230" in html
        and "读前支撑词（" in html_tpl,
        {"panel": "v2.3 诊断入口 / 校历校准 / 带位纯度天花板 / 文本覆盖率" in html, "glossary_tpl": "support_glossary_v230" in html_tpl})
    sp = (vol.get("pathway_planner") or {}).get("sample_plans") or {}
    school_plan = sp.get("six_three_first_grade_to_cet6_school_sync") or {}
    bridge_row = next((x for x in school_plan.get("stages", []) if x.get("stage") == "bridge"), {})
    chk("92 school-sync pathway 522 weeks and bridge embedded", school_plan.get("total_weeks") == 522
        and school_plan.get("total_remaining_words") == 5600
        and bridge_row.get("weeks") == 0 and bridge_row.get("weekly_new_words") == 7.78
        and "小初衔接不占正式校历" in (bridge_row.get("school_sync_note") or "")
        and "cijie_learning_loop_v197_state_" in sc["legacy_prefixes"],
        {"total_weeks": school_plan.get("total_weeks"), "bridge": bridge_row})
    tl = vol.get("three_line_targets_v230") or {}
    tls = tl.get("by_stage") or {}
    chk("93 three-line targets", tls.get("primary_high", {}).get("floor") == 605
        and tls.get("primary_high", {}).get("standard") == 705
        and tls.get("primary_high", {}).get("extension") == 805
        and tls.get("junior", {}).get("standard") == 1800
        and tls.get("senior", {}).get("standard") == 3100
        and tls.get("cet4", {}).get("standard") == 4100
        and tls.get("cet6", {}).get("standard") == 5418
        and tls.get("cet4", {}).get("meets_standard_within_tolerance") is True
        and tls.get("cet6", {}).get("meets_standard_within_tolerance") is True
        and tl.get("third_grade_start", {}).get("compact_bridge_word_count") == 84
        and tl.get("third_grade_start", {}).get("after_compact_bridge_family_equivalent") == 705
        and tl.get("third_grade_start", {}).get("compact_bridge_reaches_standard") is True,
        {"cet4": tls.get("cet4", {}).get("level"), "cet6": tls.get("cet6", {}).get("level"), "third": tl.get("third_grade_start", {}).get("compact_bridge_word_count")})
    cdg = vol.get("continuous_diagnostic_v230") or {}
    csum = cdg.get("summary") or {}
    chk("94 continuous diagnostic sensitivity", csum.get("zero_prior_weeks") == 604
        and csum.get("school_baseline_weeks") == 522 and csum.get("strong_self_weeks") == 522
        and csum.get("rate_95_weeks") == 522 and csum.get("weeks_at_40_pct") == 538
        and len(cdg.get("scenarios") or []) == 8,
        csum)
    gm = vol.get("grade_term_load_matrix_v230") or {}
    gmp = gm.get("by_profile") or {}
    chk("95 grade-term load matrix", gmp.get("school_baseline", {}).get("total_terms") == 29
        and gmp.get("school_baseline", {}).get("all_school_terms_fit_cap") is True
        and gmp.get("school_baseline", {}).get("peak_weekly_engaged") == 12.72
        and gmp.get("strong_self_learner", {}).get("all_school_terms_fit_cap") is True
        and gmp.get("zero_prior", {}).get("all_school_terms_fit_cap") is False
        and "高三下" in (gmp.get("school_baseline", {}).get("review_only_terms") or []),
        {k: (v.get("peak_weekly_engaged"), v.get("all_school_terms_fit_cap")) for k, v in gmp.items()})
    dq = vol.get("depth_priority_queue_v230") or {}
    bp = dq.get("batch_plan") or {}
    chk("96 depth priority queue", (dq.get("current") or {}).get("words") == 5600
        and set((dq.get("by_stage") or {}).keys()) == {"cet4", "cet6", "senior", "junior"}
        and bp.get("next_batch_size") == 200 and bp.get("predicted_complete_after_batch") == 716
        and bp.get("predicted_pct_after_batch") == 12.8 and bp.get("gap_to_30_pct_words") == 1164
        and sum(len(v) for v in (bp.get("batch_words_by_stage") or {}).values()) == 200,
        {"current": (dq.get("current") or {}).get("three_layer_complete_pct"), "batch": bp.get("next_batch_size")})
    rq = vol.get("reader_rewrite_queue_v230") or {}
    chk("97 reader rewrite queue early stages only", set(rq.get("stages_below_target") or []) == set()
        and (rq.get("queue") or {}) == {}
        and rq.get("summary", {}).get("below_target_count") == 0
        and tc.get("primary_low", {}).get("target_pct") == 69.0
        and tc.get("bridge", {}).get("target_pct") == 91.0,
        {"stages": rq.get("stages_below_target"), "queue": list((rq.get("queue") or {}).keys())})
    ap = vol.get("adult_path_v230") or {}
    ac = ap.get("adult_cet_path") or {}
    chk("98 adult CET path", ap.get("k12_full_path_weeks") == 604 and ac.get("school_baseline_weeks") == 90
        and ac.get("zero_prior_cet_only_weeks") == 172,
        {"k12": ap.get("k12_full_path_weeks"), "cet": ac.get("school_baseline_weeks")})
    chk("99 v2.3 six-line panel markers", all(x in html for x in (
            "三线目标：保底 / 标准 / 拓展", "连续已会率诊断敏感性", "年级—学期负荷矩阵",
            "高学段内容深度补齐队列", "低龄读本改写队列", "K-12 与成人 CET 路径分离")),
        {"panel_markers": [x for x in ("三线目标：保底 / 标准 / 拓展", "连续已会率诊断敏感性", "年级—学期负荷矩阵", "高学段内容深度补齐队列", "低龄读本改写队列", "K-12 与成人 CET 路径分离") if x in html]})
    passed = sum(1 for c in checks if c["ok"])
    report = {
        "schema": "cijie-learning-app-audit-v230-1.0", "version": "2.3.0", "kind": "learning_app_audit_v230",
        "passed": passed, "failed": len(checks) - passed, "total": len(checks), "all_passed": passed == len(checks),
        "synthetic": True, "human_review": False, "real_student_data": False,
        "checks": checks,
    }
    (R / "learning_app_audit_v230.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"learning_app_audit_v230: {passed}/{len(checks)} passed (failed={len(checks)-passed})")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"][:300])
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())