"""Diferansiyel test: ayni girdiyi G*Power kahin kayitlarina ve `gpower-clone` CLI'sine verir, farki olcer.

Kara kutu: motoru import etmez, sozlesmedeki CLI'yi alt surec olarak cagirir (gizli duzenek gibi).
Cikti: tests/uyum_raporu.md + tests/uyum_sonuclari.csv
Kullanim: python tests/diferansiyel.py [--cmd gpower-clone] [--j 8]
"""
import json, os, sys, csv, subprocess, time, shutil
from concurrent.futures import ThreadPoolExecutor

# Windows'ta stdout yonlendirilince (pytest, boru) varsayilan kod sayfasi cp1254 olur ve rapordaki
# "≤" gibi karakterlerde UnicodeEncodeError verir. Ortamdan bagimsiz olsun diye UTF-8'e sabitle.
for _akis in (sys.stdout, sys.stderr):
    if hasattr(_akis, 'reconfigure'):
        _akis.reconfigure(encoding='utf-8')

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INT = {'n1', 'n2', 'n_total', 'df', 'df1', 'df2'}
N_ALAN = ('n_total', 'n1', 'n2')


def cli_cmd():
    if '--cmd' in sys.argv:
        return [sys.argv[sys.argv.index('--cmd') + 1]]
    exe = os.path.join(KOK, '.venv', 'Scripts', 'gpower-clone.exe')
    return [exe] if os.path.exists(exe) else [shutil.which('gpower-clone') or 'gpower-clone']


def argv(inp):
    a = ['--test', str(inp['test']), '--mode', str(inp['mode'])]
    for k, v in inp.items():
        if k in ('test', 'mode'):
            continue
        a += ['--' + k, repr(v) if isinstance(v, float) else str(v)]
    return a


def calistir(cmd, inp):
    t0 = time.perf_counter()
    p = subprocess.run(cmd + argv(inp), capture_output=True, text=True, encoding='utf-8')
    dt = time.perf_counter() - t0
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {}
        tek_satir = len(p.stdout.strip().splitlines()) == 1
    except Exception:
        out, tek_satir = {'_parse_error': p.stdout[:200]}, False
    return out, p.returncode, dt, tek_satir


def sozlesme_farki(inp):
    """G*Power'in kabul ettigi ama sozlesmenin (Bolum 5) reddettigi girdiler."""
    for k in ('n1', 'n2', 'n_total', 'groups', 'df', 'predictors', 'tails'):
        v = inp.get(k)
        if v is None:
            continue
        if not isinstance(v, int) or isinstance(v, bool):
            return f'{k}={v!r} tam sayi degil (G*Power yuvarlar/0 sayar; sozlesme INVALID_VALUE)'
    for k in ('d', 'dz'):
        if k in inp and isinstance(inp[k], (int, float)) and inp[k] <= 0:
            return f'{k}={inp[k]} <= 0 (G*Power kabul eder; sozlesme d>0 der)'
    for k in ('n1', 'n2', 'n_total'):
        if k in inp and isinstance(inp[k], int) and inp[k] < 2:
            return f'{k}={inp[k]} < 2 (G*Power kabul eder; sozlesme >=2 der)'
    for k in ('f', 'w', 'f2'):
        if k in inp and isinstance(inp[k], (int, float)) and inp[k] == 0 and inp['mode'] != 'a-priori':
            return f'{k}=0 (G*Power post-hoc/compromise/criterion modunda kabul eder; sozlesme >0 der)'
    return None


def ondalik_esit(a, b):
    if isinstance(b, str):  # ekranda us gosterimi ("7.8554e+12") -> gosterilen hassasiyetle
        try:
            bv = float(b)
        except ValueError:
            return False
        return a is not None and abs(a - bv) <= 1e-4 * max(1.0, abs(bv))
    return a is not None and (abs(a - b) <= 1e-6 or abs(a - b) <= 1e-6 * abs(b))


def karsilastir(rec, out, rc):
    g = rec['gpower']
    if 'error' in g:
        ok = 'error' in out and rc != 0
        return ('hata_beklenen', ok, '' if ok else f'hata bekleniyordu, cikti {out} rc={rc}')
    if 'error' in out:
        return ('basarili', False, f"G*Power sonuc verdi, biz hata: {out.get('code')} {out.get('error')}")
    farklar = []
    n_ok = True
    for k, v in g.items():
        if k in ('warning',):
            continue
        b = out.get(k)
        if k in INT:
            if isinstance(v, str):  # ekran us gosterimi; tam eslesme denetlenemez
                if not ondalik_esit(b, v):
                    farklar.append(f'{k}: gp={v} biz={b}')
                continue
            if b != v or not isinstance(b, int):
                farklar.append(f'{k}: gp={v} biz={b}')
                if k in N_ALAN:
                    n_ok = False
        else:
            if not ondalik_esit(b, v):
                farklar.append(f'{k}: gp={v} biz={b}')
    if 'warning' in g and 'warning' not in out:
        farklar.append('G*Power uyari verdi, biz vermedik')
    return ('basarili', not farklar, '; '.join(farklar), n_ok)


def main():
    cmd = cli_cmd()
    j = int(sys.argv[sys.argv.index('--j') + 1]) if '--j' in sys.argv else 8
    kayitlar = [json.loads(l) for l in open(os.path.join(KOK, 'oracle', 'gpower_vectors.jsonl'), encoding='utf-8') if l.strip()]
    for l in open(os.path.join(KOK, 'tests', 'public_vectors.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        kayitlar.append({'id': 'contract:' + r['id'], 'input': r['input'], 'gpower': r['expected'], 'note': 'CONTRACT.md Bolum 9'})
    with ThreadPoolExecutor(j) as ex:
        sonuc = list(ex.map(lambda r: (r, *calistir(cmd, r['input'])), kayitlar))
    satirlar = []
    for r, out, rc, dt, tek in sonuc:
        sf = sozlesme_farki(r['input'])
        if sf and 'error' not in r['gpower']:
            durum = 'sozlesme_karari'
            ok = 'error' in out and rc == 2
            aciklama = sf + ('' if ok else f' | beklenen INVALID/OUT_OF_RANGE, bulunan {out}')
            n_ok = None
        else:
            k = karsilastir(r, out, rc)
            durum, ok, aciklama = k[0], k[1], k[2]
            n_ok = k[3] if len(k) > 3 else None
        satirlar.append(dict(id=r['id'], test=r['input']['test'], mode=r['input']['mode'], durum=durum, uyum=ok,
                             n_tam=n_ok, rc=rc, sure_s=round(dt, 3), tek_satir=tek, code=out.get('code', ''),
                             aciklama=aciklama, not_=r.get('note', '')))
    with open(os.path.join(KOK, 'tests', 'uyum_sonuclari.csv'), 'w', newline='', encoding='utf-8') as fo:
        w = csv.DictWriter(fo, fieldnames=list(satirlar[0].keys()))
        w.writeheader(); w.writerows(satirlar)
    rapor(satirlar)


def oran(a, b):
    return f'{a}/{b} (%{100 * a / b:.1f})' if b else '—'


def rapor(S):
    bas = [s for s in S if s['durum'] == 'basarili']
    hata = [s for s in S if s['durum'] == 'hata_beklenen']
    soz = [s for s in S if s['durum'] == 'sozlesme_karari']
    apr = [s for s in bas if s['mode'] == 'a-priori' and s['n_tam'] is not None]
    k3 = [s for s in apr if s['test'] == 'anova-oneway']
    L = ['# Diferansiyel test — uyum raporu', '',
         f'Üretim: {time.strftime("%Y-%m-%d %H:%M")} · `python tests/diferansiyel.py` · karşılaştırma: tam sayılar tam eşleşme, ondalıklar |fark| ≤ 1e-6 ya da göreli ≤ 1e-6 (sözleşme Bölüm 6).', '',
         '| Ölçüt | Sonuç |', '|---|---|',
         f'| Toplam vektör (kâhin {len(S) - 25} + sözleşme açık 25) | {len(S)} |',
         f'| Başarılı vektörlerde tam uyum | {oran(sum(s["uyum"] for s in bas), len(bas))} |',
         f'| **a-priori N tam eşleşme (kapı, tüm aileler)** | **{oran(sum(bool(s["n_tam"]) for s in apr), len(apr))}** |',
         f'| a-priori N tam eşleşme, K3 anova-oneway | {oran(sum(bool(s["n_tam"]) for s in k3), len(k3))} |',
         f'| Hata beklenen vektörlerde hata + sıfırdan farklı çıkış | {oran(sum(s["uyum"] for s in hata), len(hata))} |',
         f'| Sözleşme kararı (G*Power kabul eder, sözleşme reddeder) doğru reddedildi | {oran(sum(s["uyum"] for s in soz), len(soz))} |',
         f'| stdout tek satır JSON | {oran(sum(s["tek_satir"] for s in S), len(S))} |',
         f'| En uzun çağrı süresi (paralel yük altında) | {max(s["sure_s"] for s in S):.2f} s |', '',
         '## Aile × mod uyumu (başarılı vektörler)', '', '| aile | mod | uyum |', '|---|---|---|']
    grup = {}
    for s in bas:
        grup.setdefault((s['test'], s['mode']), []).append(s['uyum'])
    for (t, m), v in sorted(grup.items()):
        L.append(f'| {t} | {m} | {oran(sum(v), len(v))} |')
    L += ['', '## Uyuşmazlıklar ve açıklamaları', '']
    yanlis = [s for s in S if not s['uyum']]
    if not yanlis:
        L.append('Uyuşmazlık yok.')
    else:
        L += ['| id | durum | fark | not |', '|---|---|---|---|']
        for s in yanlis:
            L.append(f"| `{s['id']}` | {s['durum']} | {s['aciklama']} | {s['not_']} |")
    L += ['', '## Sözleşme kararları (bilinçli farklar)', '', '| id | G*Power davranışı / bizim kararımız | bizim kod |', '|---|---|---|']
    for s in soz:
        L.append(f"| `{s['id']}` | {s['aciklama']} | {s['code']} |")
    L += ['', '## Hata kodları (hata beklenen vektörler)', '', '| id | bizim kod | not |', '|---|---|---|']
    for s in hata:
        L.append(f"| `{s['id']}` | {s['code']} | {s['not_']} |")
    open(os.path.join(KOK, 'tests', 'uyum_raporu.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:16]))


if __name__ == '__main__':
    main()
