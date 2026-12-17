"""Sistem 1: test ailesi siniflandiricisi (odev "dogru ise dogru model" secenegi).

Jev erisimimiz olmadigi icin, odevin izin verdigi gibi, ETIKET SETINE KISITLANMIS bir LLM kullanilir:
model yalnizca asagidaki yedi etiketten birini ve 0-1 arasi bir guven degeri dondurur. Hicbir sayi
(N, guc, etki buyuklugu) uretmez; bunlar yalnizca motordan gelir.

Kapi kurali: guven < 0.75 ya da etiket `ambiguous` / `unsupported` ise karar arastirmaciya sorulur ve
ajan arac CAGIRMAZ. Aksi halde etiket ajana "secilmis test ailesi" olarak verilir.
"""
from __future__ import annotations

import json
import re
import time
import urllib.request

ETIKETLER = ("t2-indep", "t-paired", "anova-oneway", "chi2-contingency", "multireg-r2", "ambiguous", "unsupported")
ESIK = 0.75

ISTEM = """Bir istatistiksel guc analizi sorusunun hangi test ailesine ait oldugunu sinifla. Yalnizca su etiketlerden birini sec:
- t2-indep: iki BAGIMSIZ grubun ortalamalari (farkli kisiler)
- t-paired: ayni kisilerde once-sonra ya da eslestirilmis olcumlerin ortalama farki
- anova-oneway: 3 veya daha fazla BAGIMSIZ grubun ortalamalari (her kisi tek grupta)
- chi2-contingency: kategorik degiskenler arasi iliski / oranlar (capraz tablo)
- multireg-r2: coklu regresyonda yordayicilarin acikladigi varyans (R²)
- ambiguous: soru bu ailelerden birine ait olabilir ama hangisi oldugu sorudan anlasilmiyor
- unsupported: soru bu bes ailenin hicbirine ait degil (ör. sagkalim, lojistik regresyon, tekrarli olcumler ANOVA, parametrik olmayan testler)
Sayi hesaplama. Yalnizca JSON dondur: {"etiket": "<etiket>", "guven": <0 ile 1 arasi, bu etiketin dogru olma olasiligi>}"""


def siniflandir(soru: str, settings: dict, model: str | None = None) -> dict:
    """{'etiket', 'guven', 'sor': bool, 'tokens_in', 'tokens_out', 'sure_s'}; ag hatasinda istisna."""
    from .agent import API_URL, HTTP_TIMEOUT

    body = json.dumps({"model": model or settings["model"], "temperature": 0,
                       "messages": [{"role": "system", "content": ISTEM}, {"role": "user", "content": soru}]},
                      ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {settings['api_key']}", "Content-Type": "application/json", "X-Title": "gpower-clone-sistem1"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
        d = json.loads(r.read().decode("utf-8"))
    metin = (d.get("choices") or [{}])[0].get("message", {}).get("content") or ""
    u = d.get("usage") or {}
    etiket, guven = cozumle(metin)
    return {"etiket": etiket, "guven": guven, "sor": kapi(etiket, guven),
            "tokens_in": int(u.get("prompt_tokens") or 0), "tokens_out": int(u.get("completion_tokens") or 0),
            "sure_s": round(time.perf_counter() - t0, 3)}


def cozumle(metin: str) -> tuple[str, float]:
    """Model ciktisini etiket setine kisitlar: set disi etiket -> 'ambiguous', guven 0."""
    m = re.search(r"\{.*\}", metin, re.S)
    try:
        j = json.loads(m.group()) if m else {}
    except json.JSONDecodeError:
        j = {}
    etiket = str(j.get("etiket", "")).strip()
    try:
        guven = min(1.0, max(0.0, float(j.get("guven"))))
    except (TypeError, ValueError):
        guven = 0.0
    if etiket not in ETIKETLER:
        return "ambiguous", 0.0
    return etiket, guven


def kapi(etiket: str, guven: float) -> bool:
    """True -> karar arastirmaciya sorulur (arac cagrilmaz)."""
    return etiket in ("ambiguous", "unsupported") or guven < ESIK
