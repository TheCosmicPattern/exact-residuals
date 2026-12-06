#!/usr/bin/env python3
"""Top-level alias package module for `exact-residuals` (`import exact_residuals`).

Provides identical access to every everyday function, research API, and legacy compatibility
symbol exported by `relative_perspectives`, plus `python3 -m exact_residuals` CLI execution.
"""
from __future__ import annotations

import relative_perspectives as _rp

__version__ = _rp.__version__
__all__ = list(_rp.__all__)


def __getattr__(name: str):
    """Forward lazy submodule and compatibility exports identically from `relative_perspectives`."""
    return getattr(_rp, name)


def __dir__() -> list[str]:
    """Expose curated exports without leaking private stdlib symbols."""
    return sorted(set(_rp.__dir__()) | {"__version__"})


if __name__ == "__main__":
    raise SystemExit(_rp.cli_main())
