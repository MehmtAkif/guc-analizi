"""Kok bulma: aralik kurma (SPEC 3.1/3, 3.3, 3.5) ve Brent (xtol 1e-10)."""
from __future__ import annotations

import math
from typing import Callable

from scipy.optimize import brentq

XTOL = 1e-10
GROW = 1.6
MAX_GROW_STEPS = 200          # 1.6**200 ~ 1e40: buna ulasan aralik "cozum yok" sayilir
ALPHA_FLOOR = 1e-99


class NoSolution(Exception):
    """Girdiler gecerli ama hesap yapilamadi (NO_SOLUTION, cikis 1)."""


def _finite(v: float, what: str) -> float:
    if v is None or math.isnan(v):
        raise NoSolution(f"{what} hesaplanamadi (NaN)")
    return v


def brent(g: Callable[[float], float], lo: float, hi: float, maxiter: int) -> float:
    try:
        return float(brentq(g, lo, hi, xtol=XTOL, maxiter=maxiter))
    except (RuntimeError, ValueError) as exc:  # yakinsamadi / isaret degisimi yok
        raise NoSolution(f"cozucu yakinsamadi: {exc}") from exc


def grow_upper(g: Callable[[float], float], lo: float, hi: float) -> tuple[float, float]:
    """g(hi) < 0 oldukca lo <- hi, hi <- hi*1.6 (SPEC 3.1/3)."""
    for _ in range(MAX_GROW_STEPS):
        if _finite(g(hi), "guc") >= 0:
            return lo, hi
        lo, hi = hi, hi * GROW
    raise NoSolution("aralik genisletilerek kok bulunamadi")


def solve_increasing(g: Callable[[float], float], lo: float, hi: float, maxiter: int) -> float | None:
    """Artan g icin g(x)=0 kokunu [lo, ...) uzerinde bulur.

    g(lo) >= 0 ise kok yoktur (en kucuk degerde bile yeterli): None doner; cagiran SPEC'e gore
    karar verir (a-priori: N = lo, sensitivity: es = 0).
    """
    lo, hi = grow_upper(g, lo, hi)
    g_lo = _finite(g(lo), "guc")
    if g_lo >= 0:
        return None
    return brent(g, lo, hi, maxiter)


def solve_alpha(h: Callable[[float], float], maxiter: int) -> float:
    """α'da artan h icin h(α)=0 (SPEC 3.3 aralik kurali), α ∈ (1e-99, 1]."""
    if _finite(h(0.5), "guc") <= 0:
        lo, hi = 0.5, 0.75
        while _finite(h(hi), "guc") < 0:
            if hi >= 1.0:
                raise NoSolution("α icin kok bulunamadi (ust uc 1)")
            lo, hi = hi, min((hi + 1.0) / 2.0, 1.0)
    else:
        lo, hi = 0.25, 0.5
        while _finite(h(lo), "guc") > 0:
            if lo <= ALPHA_FLOOR:
                raise NoSolution("α icin kok bulunamadi (alt uc 1e-99)")
            lo, hi = max(lo / 2.0, ALPHA_FLOOR), lo
    if h(lo) == 0:
        return lo
    if h(hi) == 0:
        return hi
    return brent(h, lo, hi, maxiter)
