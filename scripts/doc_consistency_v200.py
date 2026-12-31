# -*- coding: utf-8 -*-
"""兼容入口：旧版文档一致性检查委派到当前版本 v2.1（历史报告保留不变）。"""
from __future__ import annotations
try:
    from doc_consistency_v220 import check as _check
except Exception:  # pragma: no cover
    from scripts.doc_consistency_v210 import check as _check

def check():
    return _check()

if __name__ == "__main__":
    import json, sys
    res = check()
    print(json.dumps({"passed": res.get("passed"), "failed": res.get("failed")}, ensure_ascii=False))
    sys.exit(0 if res.get("all_passed") else 1)
