"""Ortak yardimcilar: motoru cagir, toleransla karsilastir."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from gpower_clone.engine import run

ROOT = Path(__file__).resolve().parents[2]
INT_FIELDS = {"n1", "n2", "n_total", "df", "df1", "df2"}


def close(a: float, b: float, tol: float = 1e-6) -> bool:
    """Sozlesme Bolum 6: |fark| <= 1e-6 ya da goreli fark <= 1e-6."""
    if a == b:
        return True
    diff = abs(a - b)
    return diff <= tol or diff <= tol * max(abs(a), abs(b))


def calc(**params):
    """Motoru cagirir; (sonuc, cikis_kodu) dondurur."""
    return run(params)


def ok(**params) -> dict:
    res, code = run(params)
    assert code == 0, res
    assert "error" not in res, res
    return res


def err(**params) -> tuple[dict, int]:
    res, code = run(params)
    assert "error" in res, res
    assert code != 0
    return res, code


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def assert_matches(res: dict, expected: dict):
    for key, exp in expected.items():
        assert key in res, f"{key} eksik: {res}"
        got = res[key]
        if key in INT_FIELDS:
            assert isinstance(got, int) and not isinstance(got, bool), f"{key} tam sayi degil: {got!r}"
            assert got == exp, f"{key}: beklenen {exp}, bulunan {got}"
        else:
            assert isinstance(got, (int, float)) and math.isfinite(got)
            assert close(got, exp), f"{key}: beklenen {exp}, bulunan {got}"


@pytest.fixture(scope="session")
def public_vectors() -> list[dict]:
    return load_jsonl(ROOT / "tests" / "public_vectors.jsonl")
