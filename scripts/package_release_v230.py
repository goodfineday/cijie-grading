# -*- coding: utf-8 -*-
"""v2.3.0 发布资产打包：数据契约、阶段包、证据包与 SHA256SUMS。"""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = "2.3.0"
DIST = ROOT / "dist"
DC = ROOT / "dist_data" / f"cijie-{V}"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def add_zip(z: zipfile.ZipFile, src: Path, arc: str) -> None:
    if src.is_file():
        z.write(src, arc)
    elif src.is_dir():
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, f"{arc}/{p.relative_to(src).as_posix()}")
    else:
        raise FileNotFoundError(src)


def make_tree_zip(out: Path, src: Path, prefix: str = "") -> None:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                arc = p.relative_to(src).as_posix()
                z.write(p, f"{prefix}{arc}" if prefix else arc)


def evidence_files() -> list[Path]:
    files: list[Path] = []
    def add(path: Path) -> None:
        if path.is_file():
            files.append(path)

    for rel in ("README.md", "CHANGELOG.md", "CITATION.cff", ".zenodo.json", "pyproject.toml",
                "NOTICE", "LICENSE", "LICENSE-CONTENT.md", "LICENSE-DOCS.md",
                ".github/workflows/ci.yml", "out/v173/make_assets_v188.py"):
        add(ROOT / rel)

    for rel in ("cijie_core_content.tsv", "cijie_usage_notes.tsv", "cijie_senses_phrases.tsv",
                "cijie_word_topics.tsv", "cijie_review_status_v177.tsv"):
        add(ROOT / "data" / rel)

    src = ROOT / "src" / "cijie"
    for rel in ("NOTICE", "__init__.py", "core_content.py", "usage_notes.py", "senses_phrases.py",
                "teacher_pack.py", "evidence.py", "cli.py", "lexical_overrides.py",
                "teaching_tiers_v177.py", "review_status.py", "sdk.py"):
        add(src / rel)
    for p in sorted(src.glob("learning_loop_v1*.py")):
        if int(p.stem.split("_v")[1]) >= 178:
            add(p)
    add(src / "learning_loop_v230.py")
    add(src / "governance_v230.py")
    add(src / "depth_supplement_v230.py")
    for p in sorted((src / "templates").glob("learning_loop_v1*.html")):
        if int(p.stem.split("_v")[1]) >= 178:
            add(p)
    add(src / "templates" / "learning_loop_v230.html")
    add(src / "templates" / "stage_paths_v182.html")
    add(src / "data" / "cijie_example_zh.tsv")
    add(src / "data" / "cijie_review_status_v177.tsv")
    add(src / "data" / "launch_depth_supplement_v179.tsv")
    add(src / "data" / "course_depth_supplement_v185.tsv")
    add(src / "data" / "anchor_stories_v187.json")
    add(src / "data" / "synthetic_depth_supplement_v230.json") if (src / "data" / "synthetic_depth_supplement_v230.json").exists() else None

    for p in sorted((ROOT / "scripts").glob("*.py")):
        name = p.name
        if any(name.startswith(x) for x in ("export_", "package_release_v230")):
            add(p)
        elif "_v" in name:
            try:
                n = int(name.rsplit("_v", 1)[1].split(".")[0])
            except ValueError:
                continue
            if 181 <= n <= 230:
                add(p)

    for p in sorted((ROOT / "tests").glob("test_v*.py")):
        try:
            n = int(p.stem.split("_v")[1])
        except ValueError:
            continue
        if 81 <= n <= 103:
            add(p)

    for name in ("MODEL_CARD.md", "DATA_CARD.md", "SDK_AND_API.md", "LEXICON.md",
                 "GRADE_ALIGNMENT.md", "ROADMAP.md"):
        add(ROOT / "docs" / name)
    for p in sorted((ROOT / "docs").glob("*_v1*.md")):
        stem = p.stem
        if "_v1.8" in stem or "_v1.9" in stem:
            add(p)
    for rel in ("LEARNING_LOOP_v2.3.md", "UPGRADE_NOTES_v2.3.md", "PROJECT_HEALTH_v2.3.md"):
        add(ROOT / "docs" / rel)
    for p in sorted((ROOT / "docs" / "legal").glob("*")):
        if p.is_file():
            add(p)

    for p in sorted((ROOT / "reports" / "v1.18").glob("*")):
        if not p.is_file():
            continue
        if p.name.startswith("_tmp"):
            continue
        if "v18" in p.name or "v19" in p.name or "v20" in p.name or "v21" in p.name or "v2.3" in p.name or "RELEASE_REPORT_v1.81" <= p.name <= "RELEASE_REPORT_v2.3.0.md":
            add(p)

    for p in sorted(DIST.glob("*")):
        name = p.name
        if p.is_file() and p.suffix in (".html", ".md") and ("v1.8" in name or "v1.9" in name or "v2.3" in name):
            add(p)
    for ver in ("1.88", "1.89", "1.90", "1.91", "1.92", "1.93", "1.94", "1.95", "1.96", "1.97", "1.98", "1.99", "2.0", "2.1", "2.2", "2.3"):
        pwa = DIST / f"cijie-pwa-v{ver}"
        for rel in ("index.html", "manifest.webmanifest", "sw.js", "icons/icon-192.png",
                    "icons/icon-512.png", "安装说明.txt"):
            add(pwa / rel)
    return files


def main() -> None:
    assert DC.is_dir(), DC
    dc_zip = DIST / f"cijie-{V}-data-contract.zip"
    sp_zip = DIST / f"cijie-{V}-stage-packs.zip"
    ev_zip = DIST / f"cijie-{V}-evidence-pack.zip"
    make_tree_zip(dc_zip, DC)
    make_tree_zip(sp_zip, DC / "stage_packs")

    prefix = f"cijie-{V}-evidence/"
    files = evidence_files()
    with zipfile.ZipFile(ev_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            z.write(p, prefix + p.relative_to(ROOT).as_posix())
        sums = []
        for p in files:
            sums.append(f"{sha(p)}  {p.relative_to(ROOT).as_posix()}")
        z.writestr(prefix + "SHA256SUMS.txt", "\n".join(sums) + "\n")

    assets = [
        DIST / f"cijie_grading-{V}-py3-none-any.whl",
        DIST / f"cijie_grading-{V}.tar.gz",
        dc_zip,
        sp_zip,
        ev_zip,
    ]
    lines = [f"{sha(p)}  {p.name}" for p in assets]
    (DIST / f"SHA256SUMS_v{V}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    for p in assets:
        print(f"{p.name}  {p.stat().st_size}  {sha(p)}")
    print(f"evidence files: {len(files)} (+ internal SHA256SUMS.txt)")
    print(f"wrote {DIST / f'SHA256SUMS_v{V}.txt'}")


if __name__ == "__main__":
    main()