"""Sistem 1 (etiket setine kisitli LLM) dogrulugu ve kalibrasyonu, Turkce ve Ingilizce.

Sorular: eval/sorular.jsonl (10, beklenen etiket = beklenen.test) + eval/siniflandirma.jsonl (20, ambiguous ve
unsupported dahil) = 30 soru x 2 dil = 60 karar. Her kararda modelin bildirdigi guven kaydedilir.
Kalibrasyon: guven kovalari (<0.75, 0.75-0.9, 0.9-0.95, >=0.95) icinde bildirilen ortalama guven ile gercek
dogruluk karsilastirilir; ECE (beklenen kalibrasyon hatasi) hesaplanir. Kapi (guven < 0.75 ya da
ambiguous/unsupported -> arastirmaciya sor) uygulanmis dogruluk da raporlanir.
Cikti: eval/sistem1.jsonl, eval/sistem1_rapor.md. Kullanim: python eval/sistem1_kalibrasyon.py [--model X]"""
import argparse, json, os, sys, time

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(KOK, 'src'))
from gpower_clone.agent import load_settings  # noqa: E402
from gpower_clone import sistem1  # noqa: E402

KOVALAR = [(0.0, 0.75), (0.75, 0.9), (0.9, 0.95), (0.95, 1.0001)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--model')
    a = ap.parse_args()
    st = load_settings(); model = a.model or st['model']
    Q = [{'id': s['id'], 'etiket': s['beklenen']['test'], 'soru': s['soru'], 'soru_en': s['soru_en']}
         for s in map(json.loads, open(os.path.join(KOK, 'eval', 'sorular.jsonl'), encoding='utf-8'))]
    Q += [json.loads(l) for l in open(os.path.join(KOK, 'eval', 'siniflandirma.jsonl'), encoding='utf-8')]
    R = []
    for q in Q:
        for dil, soru in (('tr', q['soru']), ('en', q['soru_en'])):
            r = sistem1.siniflandir(soru, st, model)
            R.append({'id': q['id'], 'dil': dil, 'beklenen': q['etiket'], **r, 'dogru': r['etiket'] == q['etiket']})
            print(q['id'], dil, q['etiket'], '->', r['etiket'], r['guven'], flush=True)
    with open(os.path.join(KOK, 'eval', 'sistem1.jsonl'), 'w', encoding='utf-8') as fo:
        for x in R:
            fo.write(json.dumps(x, ensure_ascii=False) + '\n')
    rapor(R, model)


def ozet(xs):
    n = len(xs); d = sum(x['dogru'] for x in xs)
    # kapi: arastirmaciya sorulanlar "otomatik karar" sayilmaz; otomatik kararlarin dogrulugu + dogru sorulanlar
    oto = [x for x in xs if not x['sor']]
    sorulan = [x for x in xs if x['sor']]
    gerekli = [x for x in sorulan if x['beklenen'] in ('ambiguous', 'unsupported') or not x['dogru']]
    ece = 0.0
    satirlar = []
    for lo, hi in KOVALAR:
        k = [x for x in xs if lo <= x['guven'] < hi]
        if not k:
            satirlar.append((lo, hi, 0, None, None)); continue
        g = sum(x['guven'] for x in k) / len(k); acc = sum(x['dogru'] for x in k) / len(k)
        ece += len(k) / n * abs(g - acc)
        satirlar.append((lo, hi, len(k), g, acc))
    return {'n': n, 'dogru': d, 'oto_n': len(oto), 'oto_dogru': sum(x['dogru'] for x in oto),
            'sorulan': len(sorulan), 'sorulan_gerekli': len(gerekli), 'ece': ece, 'kova': satirlar,
            'tok': sum(x['tokens_in'] + x['tokens_out'] for x in xs) / max(n, 1), 'sure': sum(x['sure_s'] for x in xs) / max(n, 1)}


def rapor(R, model):
    tr = ozet([x for x in R if x['dil'] == 'tr']); en = ozet([x for x in R if x['dil'] == 'en']); tum = ozet(R)
    pct = lambda a, b: f'{a}/{b} (%{100 * a / b:.0f})' if b else '—'
    L = [f'# Sistem 1 — etiket setine kısıtlı LLM ({model})', '',
         f'Üretim: {time.strftime("%Y-%m-%d %H:%M")} · `python eval/sistem1_kalibrasyon.py` · 30 kurgusal soru × 2 dil. '
         'Jev erişimi olmadığından ödevin izin verdiği yol kullanıldı: aynı yedi etikete kısıtlanmış bir LLM (`src/gpower_clone/sistem1.py`). '
         'Model sayı üretmez; set dışı yanıt `ambiguous` sayılır. Güven, modelin **kendi bildirdiği** olasılıktır (logprob değil).', '',
         '| Ölçüt | TR | EN | Toplam |', '|---|---|---|---|',
         f'| etiket doğruluğu | {pct(tr["dogru"], tr["n"])} | {pct(en["dogru"], en["n"])} | {pct(tum["dogru"], tum["n"])} |',
         f'| kapıdan geçen (otomatik) kararların doğruluğu | {pct(tr["oto_dogru"], tr["oto_n"])} | {pct(en["oto_dogru"], en["oto_n"])} | {pct(tum["oto_dogru"], tum["oto_n"])} |',
         f'| araştırmacıya sorulan | {tr["sorulan"]} | {en["sorulan"]} | {tum["sorulan"]} |',
         f'| … bunlardan gerçekten sorulması gereken (ambiguous/unsupported ya da yanlış etiket) | {tr["sorulan_gerekli"]} | {en["sorulan_gerekli"]} | {tum["sorulan_gerekli"]} |',
         f'| ECE (beklenen kalibrasyon hatası, 4 kova) | {tr["ece"]:.3f} | {en["ece"]:.3f} | {tum["ece"]:.3f} |',
         f'| ortalama token / karar | {tr["tok"]:.0f} | {en["tok"]:.0f} | {tum["tok"]:.0f} |',
         f'| ortalama süre / karar (s) | {tr["sure"]:.2f} | {en["sure"]:.2f} | {tum["sure"]:.2f} |', '',
         '## Kalibrasyon: "%X güven" dediği seçimlerin gerçekte yüzde kaçı doğru?', '',
         '| güven kovası | TR: n · ort. güven · gerçek doğruluk | EN: n · ort. güven · gerçek doğruluk |', '|---|---|---|']
    for (lo, hi, n1, g1, a1), (_, _, n2, g2, a2) in zip(tr['kova'], en['kova']):
        f = lambda n, g, a: f'{n} · {g:.2f} · %{100 * a:.0f}' if n else '0 · — · —'
        L.append(f'| [{lo:.2f}, {min(hi, 1):.2f}{")" if hi < 1 else "]"} | {f(n1, g1, a1)} | {f(n2, g2, a2)} |')
    L += ['', '## Kararlar', '', '| soru | beklenen | TR → güven | EN → güven |', '|---|---|---|---|']
    by = {}
    for x in R:
        by.setdefault(x['id'], {})[x['dil']] = x
    for i, d in by.items():
        c = lambda x: f"{'✓' if x['dogru'] else '✗'} {x['etiket']} · {x['guven']:.2f}{' · sor' if x['sor'] else ''}"
        L.append(f"| {i} | {d['tr']['beklenen']} | {c(d['tr'])} | {c(d['en'])} |")
    open(os.path.join(KOK, 'eval', 'sistem1_rapor.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:14]))


if __name__ == '__main__':
    main()
