# -*- coding: utf-8 -*-
"""兼容入口：v1.83 历史守卫委派到当前版本 v1.84（历史报告 history_guard_v183.json 保留不变）。"""
from __future__ import annotations

try:
    import history_guard_v184 as _g
except Exception:  # pragma: no cover
    from scripts import history_guard_v184 as _g


def main() -> int:
    return _g.main()


if __name__ == "__main__":
    raise SystemExit(main())
