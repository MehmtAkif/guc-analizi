"""Girdi dogrulama ve hata eslemesi (SPEC Bolum 4, sozlesme Bolum 2.4 ve 5).

Sira: (1) test/mode -> (2) alan adlari -> (3) eksik alan -> (4) tur -> (5) sozlesme araligi ->
(6) G*Power kabul araligi -> (7) tutarlilik. Ilk hata doner.
"""
from __future__ import annotations

import math
import re
from typing import Any

from .families import FAMILIES, INT_MAX_N, Family

MODES = ("a-priori", "post-hoc", "compromise", "criterion", "sensitivity")
INT_FIELDS = {"tails", "n1", "n2", "n_total", "groups", "df", "predictors"}
EFFECT_FIELDS = {"d", "dz", "f", "w", "f2"}

GP_PROB_MIN, GP_PROB_MAX = 1e-7, 0.9999999   # SPEC 4 (L-01): her iki uc dahil

_NUM_RE = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
_INT_RE = re.compile(r"^[+-]?\d+$")


class InputError(Exception):
    def __init__(self, code: str, field: str | None, message: str, exit_code: int = 2):
        super().__init__(message)
        self.code = code
        self.field = field
        self.message = message
        self.exit_code = exit_code

    def to_dict(self) -> dict:
        d: dict[str, Any] = {"error": self.message, "code": self.code}
        if self.field is not None:
            d["field"] = self.field
        return d


def mode_fields(fam: Family, mode: str) -> list[str]:
    """Sozlesme Bolum 4 tablolarindaki girdi alanlari, tablodaki sirayla."""
    lead = [f for f in fam.design_fields if f == "tails"]
    tail = [f for f in fam.design_fields if f != "tails"]
    sizes = list(fam.size_fields)
    es = fam.effect
    if mode == "a-priori":
        return lead + [es, "alpha", "power"] + list(fam.apriori_extra) + tail
    if mode == "post-hoc":
        return lead + [es, "alpha"] + sizes + tail
    if mode == "compromise":
        return lead + [es, "beta_alpha_ratio"] + sizes + tail
    if mode == "criterion":
        return lead + [es, "power"] + sizes + tail
    if mode == "sensitivity":
        return lead + ["alpha", "power"] + sizes + tail
    raise AssertionError(mode)


# --- (4) tur -----------------------------------------------------------------------
def _parse(field: str, raw: Any) -> float | int:
    is_int = field in INT_FIELDS
    kind = "tam sayi" if is_int else "sayi"
    if isinstance(raw, bool):
        raise InputError("INVALID_VALUE", field, f"'{field}' bir {kind} olmali (verilen: {raw!r})")
    if isinstance(raw, int):
        return int(raw) if is_int else float(raw)
    if isinstance(raw, float):
        val = raw
    elif isinstance(raw, str):
        s = raw.strip()
        if is_int and _INT_RE.match(s):
            return int(s)
        if not _NUM_RE.match(s):
            raise InputError("INVALID_VALUE", field, f"'{field}' bir {kind} olmali (verilen: {raw!r}; ondalik ayirici nokta)")
        val = float(s)
    else:
        raise InputError("INVALID_VALUE", field, f"'{field}' bir {kind} olmali (verilen tur: {type(raw).__name__})")
    if not math.isfinite(val):
        raise InputError("INVALID_VALUE", field, f"'{field}' sonlu bir sayi olmali (verilen: {raw!r})")
    if is_int:
        if not val.is_integer():
            raise InputError("INVALID_VALUE", field, f"'{field}' tam sayi olmali; ondalik deger kabul edilmez (verilen: {raw!r})")
        return int(val)
    return float(val)


def _oor(field: str, msg: str) -> InputError:
    return InputError("OUT_OF_RANGE", field, msg)


# --- (5) sozlesme araligi (Bolum 5) ----------------------------------------------------------
def _contract_range(field: str, v: float | int) -> None:
    if field == "tails" and v not in (1, 2):
        raise _oor(field, "tails 1 ya da 2 olmali")
    if field in ("alpha", "power") and not (0 < v < 1):
        raise _oor(field, f"{field} 0 ile 1 arasinda (uclar haric) olmali")
    if field in EFFECT_FIELDS | {"beta_alpha_ratio", "ratio"} and not v > 0:
        raise _oor(field, f"{field} 0'dan buyuk olmali")
    if field in ("n1", "n2", "n_total", "groups") and v < 2:
        raise _oor(field, f"{field} en az 2 olmali")
    if field in ("df", "predictors") and v < 1:
        raise _oor(field, f"{field} en az 1 olmali")


# --- (6) G*Power kabul araligi ----------------------------------------------------------
def _gpower_range(fam: Family, mode: str, field: str, v: float | int) -> None:
    apriori = mode == "a-priori"
    if field in ("alpha", "power") and not (GP_PROB_MIN <= v <= GP_PROB_MAX):
        raise _oor(field, f"{field} kabul edilebilir aralik [1e-07, 0.9999999] disinda")
    if field in ("f", "f2"):
        if v > 50:
            raise _oor(field, f"etki buyuklugu {field} en fazla 50 olabilir")
        if apriori and v < 1e-6:
            raise _oor(field, f"a-priori modunda {field} en az 1e-06 olmali")
    if field == "w" and apriori and v < 1e-6:
        raise _oor(field, "a-priori modunda w en az 1e-06 olmali")
    if field in ("d", "dz"):
        if v > 20:
            raise _oor(field, f"etki buyuklugu {field} en fazla 20 olabilir")
        if apriori and v < 1e-5:
            raise _oor(field, f"a-priori modunda {field} en az 1e-05 olmali")
    if field == "ratio" and not (0.01 <= v <= 100):
        raise _oor(field, "ratio (N2/N1) [0.01, 100] araliginda olmali")
    if field == "beta_alpha_ratio" and not (0.01 <= v <= 100):
        raise _oor(field, "beta_alpha_ratio (β/α) [0.01, 100] araliginda olmali")
    if fam.id == "t-paired" and field == "n_total" and v < 3:
        raise _oor(field, "t-paired icin n_total (cift sayisi) en az 3 olmali")


# --- (7) tutarlilik -------------------------------------------------------------------------
def _consistency(fam: Family, p: dict) -> None:
    if "power" in p and "alpha" in p and p["power"] < p["alpha"]:
        raise InputError("INCONSISTENT", "power", "power, alpha degerinden kucuk olamaz (power >= alpha olmali)")
    if fam.id == "anova-oneway" and "n_total" in p and p["n_total"] <= p["groups"]:
        raise InputError("INCONSISTENT", "n_total", f"n_total grup sayisindan ({p['groups']}) buyuk olmali")
    if fam.id == "multireg-r2" and "n_total" in p and p["n_total"] < p["predictors"] + 2:
        raise InputError(
            "INCONSISTENT", "n_total", f"n_total en az yordayici sayisi + 2 ({p['predictors'] + 2}) olmali"
        )


def validate(params: dict) -> tuple[Family, str, dict]:
    """Dogrulanmis (aile, mod, tipli parametreler) dondurur; hata varsa InputError firlatir."""
    if not isinstance(params, dict):
        raise InputError("INVALID_VALUE", None, "parametreler bir nesne (sozluk) olmali")
    # (1) test / mode
    for key, choices in (("test", FAMILIES), ("mode", MODES)):
        val = params.get(key)
        if val is None:
            raise InputError("MISSING_PARAM", key, f"'{key}' alani zorunlu")
        if not isinstance(val, str) or val not in choices:
            raise InputError("UNSUPPORTED", key, f"desteklenmeyen {key}: {val!r} (gecerli: {', '.join(choices)})")
    fam = FAMILIES[params["test"]]
    mode = params["mode"]
    fields = mode_fields(fam, mode)
    # (2) alan adlari
    for key in params:
        if key not in ("test", "mode") and key not in fields:
            raise InputError("UNKNOWN_PARAM", str(key), f"'{key}' alani {fam.id} / {mode} icin tanimli degil")
    # (3) eksik alan
    for f in fields:
        if params.get(f) is None:
            raise InputError("MISSING_PARAM", f, f"'{f}' alani {mode} modunda zorunlu")
    # (4) tur
    typed = {f: _parse(f, params[f]) for f in fields}
    # (5) sozlesme araligi, (6) G*Power araligi
    for f in fields:
        _contract_range(f, typed[f])
    for f in fields:
        _gpower_range(fam, mode, f, typed[f])
    # (7) tutarlilik
    _consistency(fam, typed)
    # hesap yapilamaz: G*Power'in tam sayi orneklem ust siniri
    for f in ("n1", "n2", "n_total"):
        if f in typed and typed[f] > INT_MAX_N:
            raise InputError("NO_SOLUTION", f, f"{f} en fazla {INT_MAX_N} olabilir; hesap yapilamadi", exit_code=1)
    return fam, mode, typed
