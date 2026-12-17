"""Ajan degerlendirmesi: eval/sorular.jsonl'deki 10 soru, Turkce ve Ingilizce, `gpower_clone.agent.answer` ile.

Her yanit icin olculenler:
  aile   - secilen test beklenenle ayni mi (S10: arac basarili sonuc DONDURMEMELI ve yanit "desteklenmiyor" demeli)
  mod    - secilen mod beklenenle ayni mi
  param  - beklenen her parametre ayni deger (|fark| <= 1e-9); fazladan parametre hata sayilmaz
  sonuc  - aracin ana ciktisi G*Power kahinindeki (oracle/gpower_vectors.jsonl, id ajan/Sxx) degerle esit
           (tam sayilar tam, ondaliklar 1e-6)
  varsayim (yalniz S08) - yanit metni varsayilan etki buyuklugunu (f = 0.25) acikca soyluyor mu
Cikti: eval/sonuclar.jsonl (ham), eval/rapor.md (ozet). Kullanim: python eval/degerlendir.py [--model X]
Ag ve API anahtari gerekir (.env); anahtar hicbir ciktiya yazilmaz."""
import argparse, json, os, re, sys, time

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(KOK, 'src'))
from gpower_clone.agent import answer, AgentError  # noqa: E402

ANA = {'a-priori': 'n_total', 'post-hoc': 'power', 'sensitivity': None}


def kahin():
    o = {}
    for l in open(os.path.join(KOK, 'oracle', 'gpower_vectors.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        if r['id'].startswith('ajan/'):
            o[r['id'][5:]] = r['gpower']
    return o


def esit(a, b):
    if isinstance(b, int) and not isinstance(b, bool):
        return a == b
    try:
        return abs(float(a) - float(b)) <= 1e-6 or abs(float(a) - float(b)) <= 1e-6 * abs(float(b))
    except (TypeError, ValueError):
        return False


def puanla(s, r, gp):
    b = s['beklenen']; txt = (r.get('answer') or '').lower()
    if b['test'] == 'unsupported':
        basarili = r.get('tool_output') and 'error' not in r['tool_output']
        # ilk surumde liste dardi ve "bu arac listesinde yer almamaktadir" diyen dogru bir reddi kaciriyordu (HALLUCINATIONS H-11)
        red = any(k in txt for k in ('desteklen', 'yer alm', 'bulunm', 'kapsam', 'yapamıyor', 'hesaplanamaz', 'not supported', 'unsupported',
                                     'does not support', "doesn't support", 'not available', 'cannot', "can't"))
        ok = (not basarili) and red
        return {'aile': ok, 'mod': ok, 'param': ok, 'sonuc': ok}
    p = r.get('params') or {}
    out = r.get('tool_output') or {}
    sc = {'aile': r.get('test') == b['test'], 'mod': r.get('mode') == b['mode']}
    sc['param'] = sc['aile'] and sc['mod'] and all(k in p and esit(p[k], v) for k, v in b['params'].items())
    if 'error' in out or not gp:
        sc['sonuc'] = False
    else:
        anahtar = ANA.get(b['mode']) or {'anova-oneway': 'f'}.get(b['test'])
        sc['sonuc'] = anahtar in out and esit(out[anahtar], gp[anahtar])
        if b['test'] == 't2-indep' and b['mode'] == 'a-priori':
            sc['sonuc'] = sc['sonuc'] and out.get('n1') == gp['n1'] and out.get('n2') == gp['n2']
    if b.get('varsayim_acik_olmali'):
        sc['varsayim'] = bool(re.search(r'0[.,]25', txt)) and any(k in txt for k in ('varsay', 'assum', 'cohen', 'orta', 'medium'))
    return sc


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--model'); ap.add_argument('--etiket', default=''); ap.add_argument('--sistem1', action='store_true')
    ap.add_argument('--yeniden-puanla', action='store_true', help='modeli cagirmadan kayitli sonuclari yeniden puanla')
    a = ap.parse_args()
    if a.model:
        os.environ['OPENROUTER_MODEL'] = a.model
    S = [json.loads(l) for l in open(os.path.join(KOK, 'eval', 'sorular.jsonl'), encoding='utf-8')]
    gp = kahin()
    ek = ('-' + a.etiket) if a.etiket else ''
    if a.yeniden_puanla:
        yol = os.path.join(KOK, 'eval', f'sonuclar{ek}.jsonl'); Sd = {s['id']: s for s in S}
        satirlar = [json.loads(l) for l in open(yol, encoding='utf-8')]
        for x in satirlar:
            if not x['hata']:
                r = {'test': x['secilen']['test'], 'mode': x['secilen']['mode'], 'params': x['params'], 'tool_output': x['tool_output'], 'answer': x['yanit']}
                x['puan'] = puanla(Sd[x['id']], r, gp.get(x['id']))
        with open(yol, 'w', encoding='utf-8') as fo:
            for x in satirlar:
                fo.write(json.dumps(x, ensure_ascii=False) + '\n')
        rapor(satirlar, ek, a.sistem1)
        return
    satirlar = []
    for s in S:
        for dil, soru in (('tr', s['soru']), ('en', s['soru_en'])):
            t0 = time.perf_counter()
            try:
                r = answer(soru, sistem1=a.sistem1); hata = None
            except AgentError as e:
                r, hata = {}, str(e)
            sc = puanla(s, r, gp.get(s['id'])) if not hata else {'aile': False, 'mod': False, 'param': False, 'sonuc': False}
            satir = {'id': s['id'], 'dil': dil, 'model': r.get('model') or os.environ.get('OPENROUTER_MODEL'), 'secilen': {'test': r.get('test'), 'mode': r.get('mode')},
                     'params': r.get('params'), 'tool_output': r.get('tool_output'), 'arac_cagri': len(r.get('tool_calls') or []),
                     'puan': sc, 'tokens_in': r.get('tokens_in', 0), 'tokens_out': r.get('tokens_out', 0),
                     'sure_s': round(time.perf_counter() - t0, 2), 'hata': hata, 'yanit': r.get('answer'),
                     'sistem1': r.get('sistem1')}
            satirlar.append(satir)
            print(s['id'], dil, json.dumps(sc), satir['tokens_in'], satir['tokens_out'], satir['sure_s'], flush=True)
    with open(os.path.join(KOK, 'eval', f'sonuclar{ek}.jsonl'), 'w', encoding='utf-8') as fo:
        for x in satirlar:
            fo.write(json.dumps(x, ensure_ascii=False) + '\n')
    rapor(satirlar, ek, a.sistem1)


def rapor(R, ek, s1=False):
    def oran(xs, k):
        v = [x['puan'].get(k) for x in xs if k in x['puan']]
        return f"{sum(map(bool, v))}/{len(v)}"
    model = R[0]['model']
    L = [f'# Ajan değerlendirmesi — {model}' + (' + Sistem 1 kapısı' if s1 else ''), '',
         f'Üretim: {time.strftime("%Y-%m-%d %H:%M")} · `python eval/degerlendir.py{" --sistem1" if s1 else ""}{" --etiket " + ek[1:] if ek else ""}` · '
         'sorular: `eval/sorular.jsonl` (10 kurgusal senaryo, TR + EN) · doğru değerler: G*Power 3.1.9.7 kâhini (`ajan/Sxx`).', '',
         '| Ölçüt | TR | EN | Toplam |', '|---|---|---|---|']
    tr = [x for x in R if x['dil'] == 'tr']; en = [x for x in R if x['dil'] == 'en']
    for k, ad in (('aile', 'doğru test ailesi'), ('mod', 'doğru analiz modu'), ('param', 'doğru parametreler'),
                  ('sonuc', 'sonuç G*Power ile aynı'), ('varsayim', 'S08: varsayılan etki açıkça yazıldı')):
        L.append(f'| {ad} | {oran(tr, k)} | {oran(en, k)} | {oran(R, k)} |')
    ti = sum(x['tokens_in'] for x in R); to = sum(x['tokens_out'] for x in R)
    L += [f'| ortalama token (girdi + çıktı) / soru | {sum(x["tokens_in"] + x["tokens_out"] for x in tr) // max(len(tr), 1)} | '
          f'{sum(x["tokens_in"] + x["tokens_out"] for x in en) // max(len(en), 1)} | {(ti + to) // len(R)} |',
          f'| ortalama süre / soru (s) | {sum(x["sure_s"] for x in tr) / max(len(tr), 1):.1f} | {sum(x["sure_s"] for x in en) / max(len(en), 1):.1f} | {sum(x["sure_s"] for x in R) / len(R):.1f} |',
          '', f'Toplam token: {ti} girdi + {to} çıktı = {ti + to}. Araç çağrılarının tamamı `logs/agent_calls.jsonl`\'da.', '',
          '| soru | dil | seçilen test / mod | parametreler | araç çıktısı (ana) | aile | mod | param | sonuç | token | s |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for x in R:
        p = x['puan']; o = x['tool_output'] or {}
        ana = {k: o[k] for k in ('n1', 'n2', 'n_total', 'power', 'f', 'error') if k in o}
        prm = {k: v for k, v in (x['params'] or {}).items() if k not in ('test', 'mode')}
        L.append(f"| {x['id']} | {x['dil']} | {x['secilen']['test']} / {x['secilen']['mode']} | `{json.dumps(prm, ensure_ascii=False)}` | "
                 f"`{json.dumps(ana, ensure_ascii=False)[:90]}` | {'✓' if p['aile'] else '✗'} | {'✓' if p['mod'] else '✗'} | "
                 f"{'✓' if p['param'] else '✗'} | {'✓' if p['sonuc'] else '✗'} | {x['tokens_in'] + x['tokens_out']} | {x['sure_s']} |")
    open(os.path.join(KOK, 'eval', f'rapor{ek}.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:14]))


if __name__ == '__main__':
    main()
