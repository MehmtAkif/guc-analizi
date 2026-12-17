"""Kabul verisi: sozlesme Bolum 9 acik vektorleri ve oracle/gpower_vectors.jsonl."""
from __future__ import annotations

import pytest

from conftest import ROOT, assert_matches, calc, load_jsonl

PUBLIC = load_jsonl(ROOT / "tests" / "public_vectors.jsonl")
ORACLE = load_jsonl(ROOT / "oracle" / "gpower_vectors.jsonl")

INT_INPUTS = {"tails", "n1", "n2", "n_total", "groups", "df", "predictors"}
EFFECTS = {"d", "dz", "f", "w", "f2"}


def contract_rejects(inp: dict) -> bool:
    """Sozlesme Bolum 5'in (G*Power'dan bagimsiz olarak) reddettigi girdiler.

    G*Power bunlari yuvarlayip/kabul edip hesaplar; sozlesme reddeder (SPEC Bolum 4, Bolum 7 'haric').
    """
    for k, v in inp.items():
        if k in INT_INPUTS and isinstance(v, float) and not v.is_integer():
            return True
        if k in EFFECTS and isinstance(v, (int, float)) and v <= 0:
            return True
        if k in ("n1", "n2", "n_total") and isinstance(v, (int, float)) and v < 2:
            return True
    return False


# G*Power'in kendi sayisal hassasiyetinin sinirinda (N ~ 1e9 .. 1e12) kalan vektorler: burada guc
# fonksiyonundaki ~1e-8..1e-4'luk farklar N'yi kaydiriyor (bkz. rapor). SPEC bunu belirlemiyor.
KNOWN_EXTREME = {
    "anova-oneway/a-priori/85": "f=1e-4, N~9.6e8: G*Power ncF farki N'yi 15 kaydiriyor",
    "sinir/anova-oneway/a-priori/6": "f=1e-6, N~7.9e12: G*Power ncp 7.8554 (gercek kok 7.8489)",
    "sinir/t2-indep/a-priori/24": "d=1e-5, df~3e11: G*Power nct actual_power 0.80008",
    "sinir/t-paired/a-priori/38": "dz=1e-5, df~8e10: G*Power nct actual_power 0.80003",
}


def oracle_cases():
    for v in ORACLE:
        exp = v["gpower"]
        if exp.get("error") == "TIMEOUT":  # toplayici artigi, G*Power davranisi degil
            continue
        marks = [pytest.mark.xfail(reason=KNOWN_EXTREME[v["id"]], strict=False)] if v["id"] in KNOWN_EXTREME else []
        if "error" in exp:
            yield pytest.param(v["input"], None, id=v["id"])
            continue
        if contract_rejects(v["input"]):
            yield pytest.param(v["input"], "REJECT", id=v["id"])
            continue
        # G*Power'in kisaltilmis bilimsel gosterimi ("7.8554e+12") tam karsilastirilamaz
        exp = {k: x for k, x in exp.items() if k != "warning" and not isinstance(x, str)}
        yield pytest.param(v["input"], exp, id=v["id"], marks=marks)


@pytest.mark.parametrize("vec", PUBLIC, ids=[v["id"] for v in PUBLIC])
def test_public_vector(vec):
    res, code = calc(**vec["input"])
    assert code == 0, res
    assert_matches(res, vec["expected"])


@pytest.mark.parametrize("inp,expected", list(oracle_cases()))
def test_oracle_vector(inp, expected):
    res, code = calc(**inp)
    if expected is None or expected == "REJECT":
        assert "error" in res and code != 0, res
        return
    assert code == 0, res
    assert_matches(res, expected)
