# -*- coding: utf-8 -*-
"""兼容入口：v1.83 文档一致性检查委派到当前版本 v1.84（历史报告 doc_consistency_v183.json 保留不变）。"""
from __future__ import annotations

try:
    from doc_consistency_v184 import check as _check
except Exception:  # pragma: no cover
    from scripts.doc_consistency_v184 import check as _check


def check() -> dict:
    return _check()


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)
