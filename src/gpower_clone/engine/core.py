"""Tek giris noktasi: `run(params) -> (sonuc_sozlugu, cikis_kodu)` (SPEC Bolum 3).

CLI, MCP sunucusu ve ajan yalnizca bu fonksiyonu (ve `dumps`) kullanir.
"""
from __future__ import annotations

import json
import math
import warnings
from typing import Any

from .families import Evaluation, Family
from .solver import NoSolution, solve_alpha, solve_increasing
from .validate import InputError, validate

ANOVA_WARNING = "N grup sayısının katı değil; ortalama grup büyüklüğü kullanıldı"
SENS_LO = 1e-6
# Sensitivity'de etki buyuklugu araligi x1.6 ile buyurken merkezi olmama parametresi bu sinira
# ulasirsa (ör. df2 = 1, α = 1e-7) "hesap yapilamadi" denir: λ ~ 1e15'te tek bir ncF degerlendirmesi
# ~0.3 s surer ve < 2 s kurali cignenir. Bu sinir SPEC'te yok; bilincli bir muhendislik secimi.
SENS_MAX_NCP = 1e12


def _base_output(fam: Family, ev: Evaluation) -> dict[str, Any]:
    out: dict[str, Any] = {"ncp": float(ev.ncp), fam.critical_name: float(ev.critical)}
    for name, val in ev.dfs.items():
        out[name] = int(round(val))
    return out


# --- modlar --------------------------------------------------------------------------------
def _post_hoc(fam: Family, p: dict) -> dict:
    ev = fam.evaluate(p[fam.effect], p["alpha"], fam.size_from_params(p), p)
    out = _base_output(fam, ev)
    out["power"] = ev.power
    return out


def _a_priori(fam: Family, p: dict) -> dict:
    es, alpha, target = p[fam.effect], p["alpha"], p["power"]

    def g(n: float) -> float:
        return fam.power(es, alpha, fam.continuous_size(n, p), p) - target

    lo, hi = fam.apriori_bounds(p)
    root = solve_increasing(g, lo, hi, maxiter=300)
    n_cont = lo if root is None else root              # kok yoksa N_surekli = lo (SPEC 3.1/4)
    size, n_out = fam.apriori_round(n_cont, lo, p)
    ev = fam.evaluate(es, alpha, size, p)
    out = _base_output(fam, ev)
    out.update(n_out)
    out["actual_power"] = ev.power
    return out


def _criterion(fam: Family, p: dict) -> dict:
    es, target, size = p[fam.effect], p["power"], fam.size_from_params(p)
    alpha = solve_alpha(lambda a: fam.power(es, a, size, p) - target, maxiter=300)
    ev = fam.evaluate(es, alpha, size, p)
    out = _base_output(fam, ev)
    out["alpha"] = alpha
    return out


def _compromise(fam: Family, p: dict) -> dict:
    es, q, size = p[fam.effect], p["beta_alpha_ratio"], fam.size_from_params(p)

    def h(a: float) -> float:
        return 1.0 - (1.0 - fam.power(es, a, size, p)) / (q * a)

    alpha = solve_alpha(h, maxiter=100)
    ev = fam.evaluate(es, alpha, size, p)
    out = _base_output(fam, ev)
    out["alpha"] = alpha
    out["beta"] = 1.0 - ev.power
    out["power"] = ev.power
    return out


def _sensitivity(fam: Family, p: dict) -> dict:
    alpha, target, size = p["alpha"], p["power"], fam.size_from_params(p)

    def g(e: float) -> float:
        ev = fam.evaluate(e, alpha, size, p)
        if abs(ev.ncp) > SENS_MAX_NCP:
            raise NoSolution("saptanabilir etki buyuklugu hesaplanamayacak kadar buyuk (ncp > 1e12)")
        return ev.power - target

    root = solve_increasing(g, SENS_LO, fam.sens_hi, maxiter=100)
    es = 0.0 if root is None else root                 # kok yoksa etki 0 (SPEC 3.5, L-17)
    ev = fam.evaluate(es, alpha, size, p)
    out = _base_output(fam, ev)
    if es == 0.0:
        out["ncp"] = 0.0
    out[fam.effect] = es
    return out


MODE_FUNCS = {
    "a-priori": _a_priori,
    "post-hoc": _post_hoc,
    "compromise": _compromise,
    "criterion": _criterion,
    "sensitivity": _sensitivity,
}


def _check_finite(out: dict) -> None:
    for k, v in out.items():
        if isinstance(v, float) and not math.isfinite(v):
            raise NoSolution(f"{k} sonlu bir deger degil")


def run(params: dict) -> tuple[dict, int]:
    """Parametre sozlugunu (degerler str/int/float olabilir) dogrular ve hesaplar.

    Doner: (sonuc, cikis_kodu). Basarida cikis 0; gecersiz girdide hata JSON'u ve 2;
    NO_SOLUTION ya da beklenmeyen ic hatada 1.
    """
    try:
        fam, mode, p = validate(params)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # scipy sayisal uyarilari stdout'u kirletmesin
            out = MODE_FUNCS[mode](fam, p)
        _check_finite(out)
        if fam.id == "anova-oneway" and mode != "a-priori" and p["n_total"] % p["groups"] != 0:
            out["warning"] = ANOVA_WARNING
        return out, 0
    except InputError as e:
        return e.to_dict(), e.exit_code
    except NoSolution as e:
        return {"error": f"Hesap yapılamadı: {e}", "code": "NO_SOLUTION"}, 1
    except Exception as e:  # beklenmeyen ic hata: yine tek satir JSON
        return {"error": f"Beklenmeyen iç hata: {type(e).__name__}: {e}", "code": "NO_SOLUTION"}, 1


def dumps(result: dict) -> str:
    """Sozlesme Bolum 2.3: tek satir JSON, tam double hassasiyet, ASCII-guvenli."""
    return json.dumps(result, ensure_ascii=True, allow_nan=False)


def run_text(params: dict) -> tuple[str, int]:
    res, code = run(params)
    return dumps(res), code
