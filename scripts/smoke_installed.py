"""安装后异地冒烟：确认包内数据随 wheel 安装，且 CLI 在仓库外可用。"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        proc = subprocess.run(
            ["cijie", "benchmark", "--json"],
            cwd=td,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode != 0:
            print("benchmark failed:", proc.stderr, file=sys.stderr)
            return 1
        data = json.loads(proc.stdout)
        assert data["n"] == 150, data.get("n")
        assert data["algorithm_version"] == "CGF-1.4", data.get("algorithm_version")

        proc = subprocess.run(
            ["cijie", "simulate", "--reps", "2", "--persons", "30", "--items", "6", "--json"],
            cwd=td,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode != 0:
            print("simulate failed:", proc.stderr, file=sys.stderr)
            return 1
        assert "rasch" in json.loads(proc.stdout)
    print("installed package smoke OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())