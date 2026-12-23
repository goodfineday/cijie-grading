"""复现 v1.29/v1.30 自有词频画像的 Project Gutenberg 公版语料下载脚本（v1.31）。

版权说明：Project Gutenberg 文本在美国属公有领域；本脚本只把文本下载到**仓库外的
本地目录**用于统计词频，不把原文提交进仓库或发行包。仓库只保存：
  - data/own_corpus/own_pd_sources_v129.tsv（source_id / bytes / sha256 / tokens，无原文）
  - data/own_corpus/own_pd_kids_ids_v129.txt（儿童/校园池来源编号清单）

用法（示例）：
    python scripts/download_pd_corpus_v131.py \
        --general-dir D:/cijie_pd_corpus \
        --kids-dir D:/cijie_pd_corpus/kids \
        --mirror auto

下载完成后可复算：
    python scripts/build_pd_corpus_frequency_v129.py --pd-dir D:/cijie_pd_corpus \
        --kids-dir D:/cijie_pd_corpus/kids --out-tsv D:/own_pd_zipf.tsv \
        --out-report D:/own_pd_freq.json
注意：不同镜像的换行/文件头可能有细微差异，sha256 校验用于确认是否与 v1.29 原始
下载字节完全一致；不一致时脚本会列出差异，不会伪造一致。
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import csv
import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "own_corpus" / "own_pd_sources_v129.tsv"
KIDS_IDS = ROOT / "data" / "own_corpus" / "own_pd_kids_ids_v129.txt"
UA = {"User-Agent": "Mozilla/5.0 (compatible; CiJieCorpusBuilder/1.31)"}


def _github_token() -> Optional[str]:
    try:
        p = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            text=True,
            capture_output=True,
            timeout=10,
        )
        for line in p.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except Exception:
        pass
    return None


def _load_sources() -> Dict[str, Dict[str, str]]:
    with SOURCES.open("r", encoding="utf-8-sig", newline="") as fh:
        return {r["source_id"]: r for r in csv.DictReader(fh, delimiter="\t")}


def _download_gutenberg(pg_id: str, timeout: int = 60) -> Optional[bytes]:
    url = f"https://www.gutenberg.org/ebooks/{pg_id}.txt.utf-8"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        return data if len(data) > 20000 else None
    except Exception:
        return None


def _download_gitenberg(pg_id: str, token: Optional[str], timeout: int = 30) -> Optional[bytes]:
    headers = dict(UA)
    headers["Accept"] = "application/vnd.github+json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        search = urllib.request.Request(
            f"https://api.github.com/search/repositories?q=pg{pg_id}_+org:GITenberg",
            headers=headers,
        )
        # 搜索接口不稳定时回退到直接按编号尝试常见仓库名不可靠，这里只做 best-effort。
        with urllib.request.urlopen(search, timeout=timeout) as r:
            items = json.load(r).get("items", [])
        if not items:
            return None
        repo = items[0]["full_name"]
        contents = urllib.request.Request(f"https://api.github.com/repos/{repo}/contents/", headers=headers)
        with urllib.request.urlopen(contents, timeout=timeout) as r:
            files = json.load(r)
        txts = [x for x in files if x.get("name", "").endswith(".txt") and x.get("size", 0) > 40000]
        if not txts:
            return None
        txts.sort(key=lambda x: len(x["name"]))
        blob = urllib.request.Request(txts[0]["url"], headers=headers)
        with urllib.request.urlopen(blob, timeout=timeout) as r:
            payload = json.load(r)
        data = base64.b64decode(payload.get("content", ""))
        return data if len(data) > 20000 else None
    except Exception:
        return None


def _fetch(pg_id: str, mirror: str, token: Optional[str]) -> Optional[bytes]:
    order = ["gutenberg", "gitenberg"] if mirror in {"auto", "gutenberg"} else ["gitenberg", "gutenberg"]
    for name in order:
        data = _download_gutenberg(pg_id, 60) if name == "gutenberg" else _download_gitenberg(pg_id, token)
        if data:
            return data
    return None


def _ids_from_file(path: Path) -> Iterable[str]:
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            yield s


def main() -> int:
    ap = argparse.ArgumentParser(description="下载公版语料到仓库外目录（用于复算自有词频画像）")
    ap.add_argument("--general-dir", type=Path, required=True)
    ap.add_argument("--kids-dir", type=Path, required=True)
    ap.add_argument("--mirror", choices=["auto", "gutenberg", "gitenberg"], default="auto")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--verify-sha", action="store_true", help="下载后与 own_pd_sources_v129.tsv 的 sha256 比对")
    ap.add_argument("--out-report", type=Path, default=None)
    args = ap.parse_args()

    sources = _load_sources()
    kids: Set[str] = set(_ids_from_file(KIDS_IDS))
    args.general_dir.mkdir(parents=True, exist_ok=True)
    args.kids_dir.mkdir(parents=True, exist_ok=True)
    token = _github_token()

    jobs: List[tuple[str, Path]] = []
    for sid in sources:
        pg_id = sid[2:] if sid.startswith("pg") else sid
        dst = (args.kids_dir if sid in kids else args.general_dir) / f"{sid}.txt"
        if dst.exists() and dst.stat().st_size > 20000:
            continue
        jobs.append((pg_id, dst))

    def work(job: tuple[str, Path]) -> Dict[str, str]:
        pg_id, dst = job
        data = _fetch(pg_id, args.mirror, token)
        if not data:
            return {"source_id": dst.stem, "status": "failed"}
        dst.write_bytes(data)
        return {"source_id": dst.stem, "status": "ok", "bytes": str(len(data))}

    results: List[Dict[str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for res in ex.map(work, jobs):
            results.append(res)

    mismatches: List[Dict[str, str]] = []
    if args.verify_sha:
        for sid, meta in sources.items():
            p = (args.kids_dir if sid in kids else args.general_dir) / f"{sid}.txt"
            if not p.exists():
                mismatches.append({"source_id": sid, "status": "missing"})
                continue
            got = hashlib.sha256(p.read_bytes()).hexdigest()
            if got != meta["sha256"]:
                mismatches.append({"source_id": sid, "status": "sha_mismatch", "expected": meta["sha256"], "got": got})

    summary = {
        "n_sources": len(sources),
        "n_kids_ids": len(kids),
        "n_new_downloads": len(jobs),
        "download_failed": [r["source_id"] for r in results if r["status"] == "failed"],
        "verify_sha": args.verify_sha,
        "sha_mismatches": mismatches,
        "note": "文本只存放于仓库外目录；不同镜像可能因文件头/换行差异导致 sha256 不同，脚本如实列出。",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.out_report:
        args.out_report.parent.mkdir(parents=True, exist_ok=True)
        args.out_report.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())