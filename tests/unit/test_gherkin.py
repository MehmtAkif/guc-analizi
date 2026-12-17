"""SPEC.md Bolum 7 Gherkin senaryolari (birebir)."""
from __future__ import annotations

import pytest

from conftest import calc, close, err, ok

ANOVA_AP = dict(test="anova-oneway", mode="a-priori")


# Feature: anova-oneway a-priori orneklem buyuklugu
def test_anova_apriori_acik_vektor():
    r = ok(**ANOVA_AP, f=0.25, alpha=0.05, power=0.95, groups=5)
    assert r["n_total"] == 305 and r["df1"] == 4 and r["df2"] == 300
    assert close(r["actual_power"], 0.9521313)


def test_anova_apriori_grup_katina_yukari():
    r = ok(**ANOVA_AP, f=0.25, alpha=0.05, power=0.80, groups=3)
    assert r["n_total"] == 159 and r["n_total"] % 3 == 0


def test_anova_apriori_en_kucuk_n_grup_basina_2():
    r = ok(**ANOVA_AP, f=10, alpha=0.05, power=0.95, groups=2)
    assert r["n_total"] == 4 and r["df2"] == 2


def test_anova_apriori_guc_alfaya_esit_olabilir():
    r = ok(**ANOVA_AP, f=0.25, alpha=0.05, power=0.05, groups=3)
    assert r["n_total"] == 6
    assert close(r["actual_power"], 0.0622405)


def test_anova_apriori_guc_alfadan_kucuk():
    r, code = err(**ANOVA_AP, f=0.25, alpha=0.05, power=0.04, groups=3)
    assert r["code"] == "INCONSISTENT" and r["field"] == "power" and code == 2


@pytest.mark.parametrize(
    "mode,params",
    [
        ("a-priori", dict(f=50.0001, alpha=0.05, power=0.8, groups=3)),
        ("post-hoc", dict(f=50.0001, alpha=0.05, n_total=30, groups=3)),
        ("post-hoc", dict(f=0.25, alpha=0.99999995, n_total=30, groups=3)),
        ("post-hoc", dict(f=0.25, alpha=9.9e-8, n_total=30, groups=3)),
        ("compromise", dict(f=0.25, beta_alpha_ratio=100.01, n_total=60, groups=3)),
    ],
)
def test_anova_gpower_kabul_araligi(mode, params):
    r, code = err(test="anova-oneway", mode=mode, **params)
    assert r["code"] == "OUT_OF_RANGE" and code == 2


# Feature: anova-oneway diger modlar
def test_anova_posthoc_kat_degil_uyari():
    r, code = calc(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.05, n_total=101, groups=5)
    assert code == 0
    assert close(r["power"], 0.4708495)
    assert r["df2"] == 96 and close(r["ncp"], 6.3125)
    assert "warning" in r


def test_anova_posthoc_n_grup_sayisindan_buyuk_olmali():
    r, code = err(test="anova-oneway", mode="post-hoc", f=0.25, alpha=0.05, n_total=5, groups=5)
    assert r["code"] == "INCONSISTENT" and r["field"] == "n_total" and code == 2


def test_anova_sensitivity_guc_alfa_ise_etki_sifir():
    r = ok(test="anova-oneway", mode="sensitivity", alpha=0.05, power=0.05, n_total=60, groups=3)
    assert r["f"] == 0 and r["ncp"] == 0


def test_anova_compromise_beta_q_alfa():
    r = ok(test="anova-oneway", mode="compromise", f=0.25, beta_alpha_ratio=2, n_total=100, groups=5)
    assert close(r["alpha"], 0.1559352)
    assert close(r["beta"], 0.3118703)
    assert close(r["power"], 0.6881297)


# Feature: t2-indep esit olmayan oran
def test_t2_esitsiz_oran():
    r = ok(test="t2-indep", mode="a-priori", tails=2, d=1.0, alpha=0.05, power=0.8, ratio=7)
    assert (r["n1"], r["n2"], r["n_total"]) == (9, 65, 74)
    assert close(r["actual_power"], 0.7921802)


def test_t2_oran_bir_esit_gruplar():
    r = ok(test="t2-indep", mode="a-priori", tails=2, d=0.5, alpha=0.05, power=0.95, ratio=1)
    assert (r["n1"], r["n2"], r["n_total"]) == (105, 105, 210)


# Feature: Sozlesme bicimi
def test_tam_sayilar_json_integer():
    from gpower_clone.engine import dumps

    r = ok(test="t2-indep", mode="a-priori", tails=1, d=0.5, alpha=0.05, power=0.95, ratio=1)
    text = dumps(r)
    assert "\n" not in text
    assert '"n_total": 176' in text and '"n_total": 176.0' not in text
