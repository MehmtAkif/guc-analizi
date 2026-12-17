"""Dagilim fonksiyonlari (SPEC Bolum 1).

`scipy.stats` yerine dogrudan `scipy.special` ufunc'lari kullanilir: ayni (Boost tabanli) sayisal
cekirdek, ama import suresi ~0.3 s daha kisa (her CLI cagrisi < 2 s kurali). `scipy.stats.ncf.sf`
vb. de ayni `_ncf_sf` cekirdegini cagirir; ozel ufunc bulunamazsa `scipy.stats`'a dusulur.
"""
from __future__ import annotations

import math

from scipy import special as _sp

try:  # scipy.stats'in kullandigi ayni cekirdekler
    from scipy.special._ufuncs import _ncf_sf, _nct_sf, _ncx2_sf  # type: ignore[attr-defined]
except ImportError:  # pragma: no cover - eski/yeni scipy surumleri icin yedek
    def _ncf_sf(x, d1, d2, nc):
        from scipy.stats import ncf
        return float(ncf.sf(x, d1, d2, nc))

    def _nct_sf(x, df, nc):
        from scipy.stats import nct
        return float(nct.sf(x, df, nc))

    def _ncx2_sf(x, df, nc):
        from scipy.stats import ncx2
        return float(ncx2.sf(x, df, nc))


def _clip01(p: float) -> float:
    p = float(p)
    if math.isnan(p):
        return p
    return 0.0 if p < 0.0 else 1.0 if p > 1.0 else p


# --- merkezi kantiller -------------------------------------------------------
# SPEC: kritik deger = Fq(1 − α), tq(1 − α), χq(1 − α). α cok kucukken (criterion/compromise
# cozuculeri α'yi 1e-99'a kadar indirebilir) 1 − α double'da 1'e yuvarlanir ve kantil sonsuz olur;
# bu durumda ayni degeri sag kuyruktan (α'dan) dogrudan hesaplayan esdeger formul kullanilir.
_SMALL_ALPHA = 1e-10


def f_upper(alpha: float, d1: float, d2: float) -> float:
    """Fq(1 − α; d1, d2)."""
    if alpha >= _SMALL_ALPHA:
        return float(_sp.fdtri(d1, d2, 1.0 - alpha))
    y = float(_sp.betaincinv(d2 / 2.0, d1 / 2.0, alpha))  # 1 − X, X ~ Beta(d1/2, d2/2)
    return (d2 / d1) * (1.0 - y) / y


def t_upper(alpha: float, df: float) -> float:
    """tq(1 − α; df)."""
    if alpha >= _SMALL_ALPHA:
        return float(_sp.stdtrit(df, 1.0 - alpha))
    return -float(_sp.stdtrit(df, alpha))


def chi2_upper(alpha: float, df: float) -> float:
    """χq(1 − α; df) = sag kuyruk olasiligi α olan nokta."""
    return float(_sp.chdtri(df, alpha))


def _safe(primary, fallback, *args) -> float:
    """Boost cekirdegi asiri uclarda (ör. λ=1e4, x~1e-14) NaN/OverflowError verebilir."""
    try:
        v = _clip01(primary(*args))
    except (OverflowError, ArithmeticError, ValueError):
        v = float("nan")
    if math.isnan(v):
        try:
            v = _clip01(fallback(*args))
        except (OverflowError, ArithmeticError, ValueError):
            v = float("nan")
    return v


# --- merkezi olmayan kuyruklar ------------------------------------------------
def f_sf(x: float, d1: float, d2: float) -> float:
    return _clip01(_sp.fdtrc(d1, d2, x))


def ncf_sf(x: float, d1: float, d2: float, nc: float) -> float:
    if nc == 0.0:
        return f_sf(x, d1, d2)
    return _safe(_ncf_sf, lambda x, a, b, c: 1.0 - _sp.ncfdtr(a, b, c, x), x, d1, d2, nc)


def nct_sf(x: float, df: float, nc: float) -> float:
    if nc == 0.0:
        return _clip01(_sp.stdtr(df, -x))
    return _safe(_nct_sf, lambda x, d, c: 1.0 - _sp.nctdtr(d, c, x), x, df, nc)


def nct_cdf(x: float, df: float, nc: float) -> float:
    """P(T <= x) = P(-T >= -x), -T ~ nct(df, -nc).

    `nctdtr` uzak kuyrukta (ör. df=98, nc=14, x=-2) NaN dondurur; simetri ozdesligiyle Boost'un
    sag kuyruk cekirdegi kullanilir (gercek deger ~1e-48, 0'a kirpilir).
    """
    if nc == 0.0:
        return _clip01(_sp.stdtr(df, x))
    return _safe(lambda x, d, c: _nct_sf(-x, d, -c), lambda x, d, c: _sp.nctdtr(d, c, x), x, df, nc)


def ncx2_sf(x: float, df: float, nc: float) -> float:
    if nc == 0.0:
        return _clip01(_sp.chdtrc(df, x))
    return _safe(_ncx2_sf, lambda x, d, c: 1.0 - _sp.chndtr(x, d, c), x, df, nc)
