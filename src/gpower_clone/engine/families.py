"""Test aileleri: guc fonksiyonlari (SPEC Bolum 2) ve aileye ozgu a-priori kurallari (SPEC 3.1).

Her aile ayni arayuzu saglar; modlar (modes.py) yalnizca hangi buyuklugun cozulecegini degistirir.
"Boyut" (size): t2-indep icin (n1, n2) ikilisi, diger aileler icin toplam N (sayi).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from . import dist

INT_MAX_N = 2**31 - 2  # G*Power'in tam sayi orneklem ust siniri (2147483646)


@dataclass
class Evaluation:
    power: float
    ncp: float
    critical: float
    dfs: dict[str, float]  # cikti sirasiyla df adlari -> deger


def ceil10(x: float) -> float:
    """SPEC 1: once 10 ondaliga yuvarla, sonra yukari."""
    return float(math.ceil(math.floor(x * 1e10 + 0.5) / 1e10))


def round_half_up(x: float) -> float:
    return float(math.floor(x + 0.5))


class Family:
    id: str
    effect: str               # etki alani adi
    critical_name: str        # critical_f / critical_t / critical_chi2
    size_fields: tuple[str, ...] = ("n_total",)
    design_fields: tuple[str, ...] = ()   # tails, ratio, groups, df, predictors (mod girdisi olanlar)
    apriori_extra: tuple[str, ...] = ()   # yalnizca a-priori'de istenen tasarim alanlari (ratio)
    sens_hi: float = 0.3

    # --- guc fonksiyonu ---------------------------------------------------
    def evaluate(self, es: float, alpha: float, size: Any, p: dict) -> Evaluation:  # pragma: no cover
        raise NotImplementedError

    def power(self, es: float, alpha: float, size: Any, p: dict) -> float:
        return self.evaluate(es, alpha, size, p).power

    # --- boyut yardimcilari -------------------------------------------------
    def size_from_params(self, p: dict) -> Any:
        return float(p["n_total"])

    def apriori_bounds(self, p: dict) -> tuple[float, float]:  # pragma: no cover
        raise NotImplementedError

    def continuous_size(self, n: float, p: dict) -> Any:
        return n

    def apriori_round(self, n_cont: float, lo: float, p: dict) -> tuple[Any, dict[str, int]]:
        """Varsayilan (t-paired, chi2, multireg): N = ceil10(N_surekli), en az lo'nun yuvarlanmisi."""
        n = max(ceil10(n_cont), ceil10(lo))
        return n, {"n_total": int(n)}


# ------------------------------------------------------------------------------
class AnovaOneway(Family):
    id = "anova-oneway"
    effect = "f"
    critical_name = "critical_f"
    design_fields = ("groups",)

    def evaluate(self, es, alpha, size, p):
        k = p["groups"]
        n = size
        df1, df2 = k - 1.0, n - k
        lam = es * es * n
        crit = dist.f_upper(alpha, df1, df2)
        power = alpha if lam == 0 else dist.ncf_sf(crit, df1, df2, lam)
        return Evaluation(power, lam, crit, {"df1": df1, "df2": df2})

    def apriori_bounds(self, p):
        k = p["groups"]
        return k + 1.0, k + 100.0

    def apriori_round(self, n_cont, lo, p):
        k = p["groups"]
        n = math.ceil(n_cont / k) * k          # 10-ondalik korumasi YOK (SPEC 3.1/5)
        if n < lo:
            n = math.ceil(lo / k) * k
        return float(n), {"n_total": int(n)}


class MultiregR2(Family):
    id = "multireg-r2"
    effect = "f2"
    critical_name = "critical_f"
    design_fields = ("predictors",)

    def evaluate(self, es, alpha, size, p):
        q = p["predictors"]
        n = size
        df1, df2 = float(q), n - q - 1.0
        lam = es * n
        crit = dist.f_upper(alpha, df1, df2)
        power = alpha if lam == 0 else dist.ncf_sf(crit, df1, df2, lam)
        return Evaluation(power, lam, crit, {"df1": df1, "df2": df2})

    def apriori_bounds(self, p):
        q = p["predictors"]
        return q + 2.0, q + 100.0


class Chi2Contingency(Family):
    id = "chi2-contingency"
    effect = "w"
    critical_name = "critical_chi2"
    design_fields = ("df",)
    sens_hi = 0.5

    def evaluate(self, es, alpha, size, p):
        df = float(p["df"])
        n = size
        lam = es * es * n
        crit = dist.chi2_upper(alpha, df)
        power = alpha if lam == 0 else dist.ncx2_sf(crit, df, lam)
        return Evaluation(power, lam, crit, {})  # df bu ailede cikti degil

    def apriori_bounds(self, p):
        return 1.0, 100.0


def _t_power(delta: float, df: float, alpha: float, tails: int) -> tuple[float, float]:
    if tails == 1:
        crit = dist.t_upper(alpha, df)
        power = alpha if delta == 0 else dist.nct_sf(crit, df, delta)
    else:
        crit = dist.t_upper(alpha / 2.0, df)
        power = alpha if delta == 0 else dist.nct_sf(crit, df, delta) + dist.nct_cdf(-crit, df, delta)
    return min(power, 1.0), crit


class TPaired(Family):
    id = "t-paired"
    effect = "dz"
    critical_name = "critical_t"
    design_fields = ("tails",)

    def evaluate(self, es, alpha, size, p):
        n = size
        df = n - 1.0
        delta = es * math.sqrt(n)
        power, crit = _t_power(delta, df, alpha, p["tails"])
        return Evaluation(power, delta, crit, {"df": df})

    def apriori_bounds(self, p):
        return 2.0, 100.0


class T2Indep(Family):
    id = "t2-indep"
    effect = "d"
    critical_name = "critical_t"
    size_fields = ("n1", "n2")
    design_fields = ("tails",)
    apriori_extra = ("ratio",)

    def evaluate(self, es, alpha, size, p):
        n1, n2 = size
        df = n1 + n2 - 2.0
        delta = es * math.sqrt(n1 * n2 / (n1 + n2))
        power, crit = _t_power(delta, df, alpha, p["tails"])
        return Evaluation(power, delta, crit, {"df": df})

    def size_from_params(self, p):
        return float(p["n1"]), float(p["n2"])

    def apriori_bounds(self, p):
        return 3.0, 100.0

    def continuous_size(self, n, p):
        n1 = n / (p["ratio"] + 1.0)
        return n1, n - n1

    def apriori_round(self, n_cont, lo, p):
        r = p["ratio"]
        n = 2.0 * ceil10(n_cont / 2.0)            # toplam N her zaman cift
        n = max(n, 2.0 * ceil10(lo / 2.0))
        n1 = round_half_up(n / (r + 1.0))
        n2 = float(math.ceil(n - n1))
        if abs(r - 1.0) < 1e-8 and n1 != n2:
            if n1 < n2:
                n1 += 1.0
            else:
                n2 += 1.0
        return (n1, n2), {"n1": int(n1), "n2": int(n2), "n_total": int(n1 + n2)}


FAMILIES: dict[str, Family] = {
    f.id: f for f in (T2Indep(), TPaired(), AnovaOneway(), Chi2Contingency(), MultiregR2())
}
