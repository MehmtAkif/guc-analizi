"""`gpower-clone` komutu (sozlesme Bolum 2): argv -> sozluk -> motor -> tek satir JSON.

Ince katman: degerler ham metin olarak motora verilir; tur/aralik dogrulamasi motorda yapilir.
"""
from __future__ import annotations

import re
import sys

_FLAG_RE = re.compile(r"^--([A-Za-z_][A-Za-z0-9_\-]*)$")


def parse_argv(argv: list[str]) -> tuple[dict | None, dict | None]:
    """(params, hata) dondurur. Yalnizca bicimsel ayristirma; anlam motorda."""
    params: dict[str, str | None] = {}
    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok.startswith("--") and "=" in tok:
            key, val = tok[2:].split("=", 1)
            i += 1
        else:
            m = _FLAG_RE.match(tok)
            if not m:
                return None, {"error": f"beklenmeyen arguman: {tok!r} (bicim: --<alan> <deger>)",
                              "code": "UNKNOWN_PARAM", "field": tok}
            key = m.group(1)
            nxt = argv[i + 1] if i + 1 < len(argv) else None
            if nxt is None or _FLAG_RE.match(nxt) or (nxt.startswith("--") and "=" in nxt):
                val = None          # deger verilmedi -> motor MISSING_PARAM verir
                i += 1
            else:
                val = nxt
                i += 2
        if key in params:
            return None, {"error": f"'{key}' alani birden fazla kez verildi", "code": "INVALID_VALUE", "field": key}
        params[key] = val
    return params, None


def _emit(text: str) -> None:
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    from .engine import dumps, run, version_info

    if argv == ["--version"]:
        _emit(dumps(version_info()))
        return 0
    params, error = parse_argv(argv)
    if error is not None:
        _emit(dumps(error))
        return 2
    result, code = run(params)
    _emit(dumps(result))
    return code


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
