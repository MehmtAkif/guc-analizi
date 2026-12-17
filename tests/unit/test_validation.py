"""SPEC Bolum 4: girdi dogrulama sirasi ve hata eslemesi."""
from __future__ import annotations

import pytest

from conftest import calc, err, ok

T2_AP = dict(test="t2-indep", mode="a-priori", tails=2, d=0.5, alpha=0.05, power=0.8, ratio=1)


def code_of(**p):
    res, code = calc(**p)
    return res.get("code"), res.get("field"), code


def test_bilinmeyen_test_ve_mod():
    assert code_of(test="foo", mode="a-priori")[0] == "UNSUPPORTED"
    assert code_of(test="t2-indep", mode="foo")[0] == "UNSUPPORTED"


def test_test_ve_mod_eksik():
    assert code_of(mode="a-priori")[:2] == ("MISSING_PARAM", "test")
    assert code_of(test="t2-indep")[:2] == ("MISSING_PARAM", "mode")


def test_taninmayan_ve_modla_ilgisiz_alan():
    assert code_of(**T2_AP, foo=1)[:2] == ("UNKNOWN_PARAM", "foo")
    p = dict(test="t2-indep", mode="post-hoc", tails=2, d=0.5, alpha=0.05, n1=10, n2=10, power=0.8)
    assert code_of(**p)[:2] == ("UNKNOWN_PARAM", "power")


def test_eksik_alan():
    p = dict(T2_AP)
    del p["ratio"]
    assert code_of(**p)[:3] == ("MISSING_PARAM", "ratio", 2)


def test_sira_bilinmeyen_eksikten_once():
    p = dict(T2_AP, foo=1)
    del p["ratio"]
    assert code_of(**p)[:2] == ("UNKNOWN_PARAM", "foo")


@pytest.mark.parametrize(
    "field,value",
    [("alpha", "abc"), ("alpha", "0,05"), ("d", "nan"), ("d", "inf"), ("tails", 1.5), ("ratio", True), ("tails", "2.5")],
)
def test_tur_hatasi(field, value):
    p = dict(T2_AP)
    p[field] = value
    assert code_of(**p)[:3] == ("INVALID_VALUE", field, 2)


def test_tam_sayi_alaninda_ondalik():
    p = dict(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.05, n_total=100.5, groups=5)
    assert code_of(**p)[:2] == ("INVALID_VALUE", "n_total")
    p = dict(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.05, n_total="100.5", groups=5)
    assert code_of(**p)[:2] == ("INVALID_VALUE", "n_total")


def test_string_sayilar_kabul():
    r = ok(test="anova-oneway", mode="post-hoc", f="0.25", alpha="0.05", n_total="100", groups="5")
    assert r["df2"] == 95


@pytest.mark.parametrize(
    "params,field",
    [
        (dict(T2_AP, tails=3), "tails"),
        (dict(T2_AP, alpha=0), "alpha"),
        (dict(T2_AP, alpha=1), "alpha"),
        (dict(T2_AP, power=0), "power"),
        (dict(T2_AP, power=1), "power"),
        (dict(T2_AP, d=0), "d"),
        (dict(T2_AP, d=-0.5), "d"),
        (dict(T2_AP, ratio=0), "ratio"),
        (dict(T2_AP, ratio=0.0099), "ratio"),
        (dict(T2_AP, ratio=100.01), "ratio"),
        (dict(T2_AP, d=20.01), "d"),
        (dict(T2_AP, d=9e-6), "d"),
        (dict(test="anova-oneway", mode="a-priori", f=0.25, alpha=0.05, power=0.8, groups=1), "groups"),
        (dict(test="anova-oneway", mode="a-priori", f=9e-7, alpha=0.05, power=0.8, groups=2), "f"),
        (dict(test="chi2-contingency", mode="a-priori", w=0.3, alpha=0.05, power=0.8, df=0), "df"),
        (dict(test="chi2-contingency", mode="a-priori", w=9e-7, alpha=0.05, power=0.8, df=2), "w"),
        (dict(test="multireg-r2", mode="a-priori", f2=0.15, alpha=0.05, power=0.8, predictors=0), "predictors"),
        (dict(test="multireg-r2", mode="post-hoc", f2=100, alpha=0.05, n_total=10, predictors=2), "f2"),
        (dict(test="t-paired", mode="post-hoc", tails=1, dz=0.4, alpha=0.05, n_total=2), "n_total"),
        (dict(test="t-paired", mode="post-hoc", tails=1, dz=20.5, alpha=0.05, n_total=10), "dz"),
        (dict(test="anova-oneway", mode="compromise", f=0.25, beta_alpha_ratio=0, n_total=100, groups=5), "beta_alpha_ratio"),
        (dict(test="anova-oneway", mode="compromise", f=0.25, beta_alpha_ratio=0.0099, n_total=100, groups=5), "beta_alpha_ratio"),
        (dict(test="t2-indep", mode="post-hoc", tails=1, d=0.5, alpha=0.05, n1=1, n2=10), "n1"),
    ],
)
def test_aralik_disi(params, field):
    assert code_of(**params)[:3] == ("OUT_OF_RANGE", field, 2)


@pytest.mark.parametrize(
    "params",
    [
        dict(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.9999999, n_total=30, groups=3),
        dict(test="anova-oneway", mode="post-hoc", f=0.25, alpha=1e-7, n_total=30, groups=3),
        dict(test="anova-oneway", mode="post-hoc", f=50, alpha=0.05, n_total=30, groups=3),
        dict(test="anova-oneway", mode="compromise", f=0.25, beta_alpha_ratio=0.01, n_total=60, groups=3),
        dict(test="anova-oneway", mode="compromise", f=0.25, beta_alpha_ratio=100, n_total=60, groups=3),
        dict(test="chi2-contingency", mode="post-hoc", w=100.1, alpha=0.05, n_total=5, df=2),
        dict(T2_AP, ratio=0.01),
        dict(T2_AP, ratio=100),
        dict(test="t-paired", mode="post-hoc", tails=2, dz=0.5, alpha=0.05, n_total=3),
        dict(test="multireg-r2", mode="post-hoc", f2=0.15, alpha=0.05, n_total=7, predictors=5),
    ],
)
def test_sinirda_kabul(params):
    ok(**params)


def test_tutarsizlik():
    p = dict(test="multireg-r2", mode="post-hoc", f2=0.15, alpha=0.05, n_total=6, predictors=5)
    assert code_of(**p)[:3] == ("INCONSISTENT", "n_total", 2)
    p = dict(test="anova-oneway", mode="sensitivity", alpha=0.05, power=0.04, n_total=60, groups=3)
    assert code_of(**p)[:2] == ("INCONSISTENT", "power")


def test_aralik_tutarsizliktan_once():
    p = dict(test="anova-oneway", mode="a-priori", f=0.25, alpha=0.5, power=1, groups=3)
    assert code_of(**p)[:2] == ("OUT_OF_RANGE", "power")


def test_cok_buyuk_girdi_n_no_solution():
    p = dict(test="t-paired", mode="post-hoc", tails=1, dz=0.4, alpha=0.05, n_total=2147483647)
    res, code = err(**p)
    assert res["code"] == "NO_SOLUTION" and code == 1


def test_uyari_yalnizca_kat_degilse():
    r = ok(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.05, n_total=100, groups=5)
    assert "warning" not in r
    r = ok(test="anova-oneway", mode="criterion", f=0.25, power=0.8, n_total=61, groups=3)
    assert "warning" in r
