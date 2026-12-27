"""v1.75 版权存证材料：为核心数据、源码与法律文档生成 SHA-256 资产清单。"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_TSV = ROOT / "reports" / "v1.18" / "ip_asset_manifest_v175.tsv"
OUT_JSON = ROOT / "reports" / "v1.18" / "ip_asset_manifest_v175.json"
INCLUDE_DIRS = ["data", "src/cijie", "docs", "sources", "scripts", "tests"]
INCLUDE_FILES = [
    "LICENSE", "LICENSE-CONTENT.md", "LICENSE-DOCS.md", "NOTICE", "README.md",
    "CHANGELOG.md", "pyproject.toml", "CITATION.cff", ".zenodo.json",
]
EXCLUDE_SUFFIX = {".pyc", ".pyo"}
# 该文档由 project_health_v175.py 动态生成并内嵌本清单摘要，排除以避免哈希自引用循环。
EXCLUDE_FILES = {"docs/PROJECT_HEALTH_v1.75.md"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    files: list[Path] = []
    for rel in INCLUDE_FILES:
        p = ROOT / rel
        if p.exists():
            files.append(p)
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            rel = str(p.relative_to(ROOT)).replace("\\", "/")
            if p.is_file() and p.suffix not in EXCLUDE_SUFFIX and "__pycache__" not in p.parts and rel not in EXCLUDE_FILES:
                files.append(p)
    seen = set()
    rows = []
    for p in sorted(files, key=lambda x: str(x.relative_to(ROOT))):
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        if rel in seen:
            continue
        seen.add(rel)
        rows.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256(p)})
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TSV.open("w", encoding="utf-8", newline="") as fh:
        fh.write("path\tbytes\tsha256\n")
        for r in rows:
            fh.write(f"{r['path']}\t{r['bytes']}\t{r['sha256']}\n")
    summary = {
        "version": "1.75.0",
        "generated_on": date.today().isoformat(),
        "files": len(rows),
        "total_bytes": sum(r["bytes"] for r in rows),
        "combined_sha256": hashlib.sha256(
            "\n".join(f"{r['path']}\t{r['sha256']}" for r in rows).encode("utf-8")
        ).hexdigest(),
        "scope": "核心数据、完整源码与脚本、来源批次、测试、文档与顶层许可/元数据文件；不含 .git、dist、out、报告与缓存临时文件。",
        "purpose": "用于作品登记、时间戳/公证或律师尽调时的文件同一性核验；本清单本身不产生法定登记效力。",
        "not_completed": ["软件著作权登记", "作品自愿登记", "商标注册", "可信时间戳/公证", "律师法律意见书", "真人教师双评", "真人学生试测"],
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
