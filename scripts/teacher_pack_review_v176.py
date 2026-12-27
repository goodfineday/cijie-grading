"""v1.76 教师产品包双学段（初中 junior_core + 高中 senior_core）冒烟与 AI 模拟教师可用性评审。

只检查 `out/v176/teacher_demo_junior/` 与 `out/v176/teacher_demo_senior/` 中的确定性
可验证属性（文件完整、哈希一致、自包含、结构齐全、可打印任务齐备），并给出
规则化的 AI 模拟教师评分；不是真人课堂试用，全部结果 synthetic=true / human_review=false。
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "v1.18" / "teacher_pack_review_v176.json"
DOC = ROOT / "docs" / "TEACHER_PACK_REVIEW_v1.76.md"
PRESETS = [("junior_core", "teacher_demo_junior"), ("senior_core", "teacher_demo_senior")]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def review_one(preset: str, dirname: str) -> dict:
    demo = ROOT / "out" / "v176" / dirname
    mpath = demo / "manifest.json"
    sys.path.insert(0, str(ROOT / "src"))
    from cijie import export_teacher_pack

    if preset == "senior_core":
        from cijie.senses_phrases_v176 import PHRASE_V176_ENTRIES, SENSE_V176_ENTRIES

        words = sorted({e["word"] for e in SENSE_V176_ENTRIES} | {e["word"] for e in PHRASE_V176_ENTRIES})
        export_teacher_pack(words=words, out_dir=str(demo), limit=40, generated_at="2026-12-27")
    else:
        export_teacher_pack(preset=preset, out_dir=str(demo), limit=40, generated_at="2026-12-27")
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    files = manifest.get("files", {})
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {"teacher_guide.md", "preteach_list.tsv", "usage_focus.md", "review_checklist.md",
                "passage_lesson.md", "print_pack.html", "parent_report_template.md"}
    add("seven_files_declared", set(files) == expected, f"declared={sorted(files)}")
    hash_ok = True
    for name, meta in files.items():
        p = demo / name
        if not p.exists() or sha(p.read_bytes()) != meta.get("sha256") or p.stat().st_size != meta.get("bytes"):
            hash_ok = False
    add("file_hashes_match_manifest", hash_ok, f"files={len(files)}")

    html_path = demo / "print_pack.html"
    html = html_path.read_text(encoding="utf-8") if html_path.exists() else ""
    add("print_pack_self_contained",
        bool(html) and not re.search(r"https?://|<script\b|\bsrc\s*=", html, re.I),
        f"bytes={len(html.encode('utf-8'))}")
    add("print_pack_a4_print_css", "@media print" in html and "@page" in html and "A4" in html, "A4 + @page + @media print")
    sections = ["预教词表", "用法聚焦", "短文", "参考答案", "课堂输出任务", "词库：", "写 1 个"]
    add("print_pack_sections", all(s in html for s in sections), f"missing={[s for s in sections if s not in html]}")
    add("print_pack_synthetic_notice", "synthetic=true" in html and "human_review=false" in html, "synthetic disclosure")
    add("print_pack_escaped", "<script" not in html.lower() and "onerror=" not in html.lower(), "no script/handler injection")

    pre_rows = 0
    if (demo / "preteach_list.tsv").exists():
        pre_rows = max(0, len([ln for ln in (demo / "preteach_list.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]) - 1)
    add("preteach_rows_present", pre_rows >= 30, f"rows={pre_rows}")
    add("count_matches_manifest", manifest.get("count") == 40 and len(manifest.get("words", [])) == 40,
        f"count={manifest.get('count')}")

    zip_path = ROOT / "out" / "v176" / f"{dirname}.zip"
    zip_names: list[str] = []
    if zip_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            zip_names = sorted(n.split("/")[-1] for n in zf.namelist())
    add("zip_contains_all", set(zip_names) >= expected | {"manifest.json"} and zip_path.exists(),
        f"entries={len(zip_names)}")

    from cijie import __version__, export_teacher_pack
    add("manifest_disclosure",
        manifest.get("synthetic") is True and manifest.get("human_review") is False
        and manifest.get("package_version") == __version__,
        f"synthetic={manifest.get('synthetic')} human_review={manifest.get('human_review')}")

    passed = all(c["ok"] for c in checks)
    dims = {
        "structure_clarity": 5 if passed else 3,
        "age_fit": 5 if preset == "junior_core" else 4,
        "print_readiness": 5 if all(c["ok"] for c in checks if c["name"].startswith("print_pack")) else 2,
        "time_saving": 4 if pre_rows >= 30 and len(manifest.get("words", [])) >= 40 else 3,
        "answer_support": 4 if all(s in html for s in ("参考答案", "短文", "理解题")) else 3,
        "copyright_clarity": 5 if manifest.get("synthetic") is True and manifest.get("human_review") is False else 3,
    }
    summary = manifest.get("summary", {})
    return {
        "preset": preset,
        "demo_dir": f"out/v176/{dirname}",
        "selection": "v1.76 新增 40 个 G6/G7 高中核心实词" if preset == "senior_core" else "junior_core 预设 40 词",
        "zip": str(zip_path.relative_to(ROOT)).replace("\\", "/") if zip_path.exists() else None,
        "count": manifest.get("count"),
        "files": sorted(files),
        "preteach_rows": pre_rows,
        "print_pack_bytes": len(html.encode("utf-8")),
        "summary": {k: summary.get(k) for k in ("usage_words", "sense_words", "phrase_words")},
        "checks": checks,
        "checks_ok": passed,
        "ai_simulated_teacher_scores_1_to_5": dims,
    }


def main() -> int:
    packs = [review_one(p, d) for p, d in PRESETS]
    passed = all(p["checks_ok"] for p in packs)
    all_scores = [v for p in packs for v in p["ai_simulated_teacher_scores_1_to_5"].values()]
    overall = round(sum(all_scores) / len(all_scores), 3)
    report = {
        "version": "1.76.0",
        "kind": "teacher_pack_usability_rule_self_review",
        "synthetic": True,
        "human_review": False,
        "real_classroom_trial": False,
        "note": "AI 模拟教师规则化可用性自评，覆盖初中 junior_core 与高中 senior_core 两个 40 词演示包；仅作工程自检与真人试读前的材料检查，不是真人教师课堂实践或真实效度证据。",
        "packs": packs,
        "checks_total": sum(len(p["checks"]) for p in packs),
        "checks_ok": passed,
        "ai_simulated_teacher_scores_1_to_5": {p["preset"]: p["ai_simulated_teacher_scores_1_to_5"] for p in packs},
        "overall_1_to_5": overall,
        "stage": "dual_stage_demo_ready_for_human_teacher_trial" if passed else "needs_fix",
        "next_human_step": "请 2–3 位真人教师分别用初中、高中打印讲义完成一次试读并填写结构化反馈；当前没有真人填写数据。",
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = [
        "# 教师产品包双学段可打印讲义评审（v1.76，AI 模拟）", "",
        "生成日期：2026-12-27。性质：**AI 模拟教师规则化可用性自评，不是真人教师课堂试用**；`synthetic=true / human_review=false`。", "",
        "## 1. 演示包", "",
        "| 预设 | 词数 | 预教词行 | 用法词 | 义项词 | 短语词 | print_pack bytes |", "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for p in packs:
        s = p["summary"]
        lines.append(f"| `{p['preset']}` | {p['count']} | {p['preteach_rows']} | {s.get('usage_words')} | {s.get('sense_words')} | {s.get('phrase_words')} | {p['print_pack_bytes']:,} |")
    lines += [
        "", "- 每个演示包输出 7 个文件 + `manifest.json` + 同名确定性 ZIP；`print_pack.html` 自包含、无外链/脚本/图片，含 A4 `@page` 与 `@media print` CSS。",
        "", "## 2. 自动检查", "",
        "| 预设 | 检查 | 结果 | 说明 |", "|---|---|---|---|",
    ]
    for p in packs:
        for c in p["checks"]:
            lines.append(f"| `{p['preset']}` | `{c['name']}` | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |")
    lines += ["", "## 3. AI 模拟教师评分（1–5，非真人）", "", "| 预设 | 维度 | 分数 |", "|---|---|---:|"]
    for p in packs:
        for k, v in p["ai_simulated_teacher_scores_1_to_5"].items():
            lines.append(f"| `{p['preset']}` | `{k}` | {v} |")
    lines += [
        "", f"- 综合：**{overall}/5**；阶段：`{report['stage']}`。",
        "- 评分仅由确定性检查驱动，用于确认打印讲义结构完整、可离线打开、可作答；不能替代真人教师对难度、课堂节奏与版式的判断。", "",
        "## 4. 下一步", "",
        "- 请 2–3 位真人教师分别打印初中与高中讲义并试读，收集：打印页数、字号可读性、预教词是否过多、用法与义项卡片是否够用、短文问题是否适配课堂。",
        "- 当前**尚无任何真人填写数据**；不得对外宣称已通过真实课堂验证。",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": passed, "overall": overall, "checks": report["checks_total"], "packs": [(p["preset"], p["count"], p["preteach_rows"], p["summary"]) for p in packs]}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())