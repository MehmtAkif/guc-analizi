"""Tek hesap motoru (SPEC Bolum 2-4). CLI, MCP ve ajan yalnizca buradaki fonksiyonlari cagirir."""
from __future__ import annotations

import platform

from .core import dumps, run, run_text

__all__ = ["run", "run_text", "dumps", "version_info"]


def version_info() -> dict:
    import scipy

    from .. import CONTRACT_VERSION, TEAM_NAME

    return {
        "contract_version": CONTRACT_VERSION,
        "name": TEAM_NAME,
        "engine": f"python {platform.python_version()} + scipy {scipy.__version__}",
    }
