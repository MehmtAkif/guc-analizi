"""MCP yolu ile GUI yolu karsilastirmasi icin GUI tarafinin OLCULEN maliyeti.

GUI yolu = bir ajanin G*Power penceresini ekran goruntusuyle gorup okumasi. Burada olculen:
  1. Her soru (S01-S09) icin G*Power'in SONUC ekrani (oracle/screenshots/ajan__Sxx.png, 620x743 PNG,
     kahin toplayicinin gercek G*Power'dan aldigi goruntu) + soru, gorsel destekli bir modele gonderilir;
     model ekrandan ana sonucu okur. Ayni metin gorselsiz de gonderilir: fark = TEK ekran goruntusunun token maliyeti.
  2. Okunan deger kahinle karsilastirilir (ekran okuma dogrulugu).
  3. Bir ekran-goruntusu ajaninin en az kac ekran gormesi gerektigi, bizim GUI surucumuzun (tools/gpgui.py)
     gercek adim sayisindan turetilir: aile + test + mod secimi (3) + her girdi alani (1'er) + Calculate (1) + sonucu okuma (1).
     Her adim "gor -> tikla/yaz" dongusu = en az bir ekran goruntusu. Bu bir ALT SINIR TAHMINIDIR; raporda oyle etiketlenir.
Cikti: eval/gui_yolu-<model>.jsonl (ozet: eval/mcp_vs_gui.md). Kullanim: python eval/gui_yolu.py [--model meta-llama/llama-4-scout]"""
import argparse, base64, json, os, re, sys, time, urllib.error, urllib.request

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(KOK, 'src'))
from gpower_clone.agent import load_settings, API_URL  # noqa: E402

ANA = {'a-priori': 'n_total', 'post-hoc': 'power', 'sensitivity': 'f'}
ISTEM = ('Aşağıda bir güç analizi sorusu ve G*Power programının bu soru için hesapladığı sonuç ekranı var. '
         'Ekrandaki "Output Parameters" bölümünden soruyu yanıtlayan ana değeri oku ({hedef}). '
         'Yalnızca JSON döndür: {{"deger": <sayı>}}\n\nSoru: {soru}')


def cagir(settings, model, icerik):
    body = json.dumps({'model': model, 'temperature': 0, 'messages': [{'role': 'user', 'content': icerik}]}).encode()
    req = urllib.request.Request(API_URL, data=body, method='POST', headers={
        'Authorization': f"Bearer {settings['api_key']}", 'Content-Type': 'application/json', 'X-Title': 'gpower-clone-gui-olcum'})
    for deneme in range(5):  # 429 (saglayici hiz siniri) icin geri cekilmeli yeniden deneme
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read().decode('utf-8'))
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or deneme == 4:
                raise
            time.sleep(5 * (deneme + 1))
    if 'choices' not in d:
        raise RuntimeError(str(d.get('error'))[:200])
    u = d.get('usage') or {}
    return d['choices'][0]['message'].get('content') or '', int(u.get('prompt_tokens') or 0), int(u.get('completion_tokens') or 0), time.perf_counter() - t0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--model', default='meta-llama/llama-4-scout')
    a = ap.parse_args()
    st = load_settings()
    S = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(KOK, 'eval', 'sorular.jsonl'), encoding='utf-8')}
    gp = {}
    for l in open(os.path.join(KOK, 'oracle', 'gpower_vectors.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        if r['id'].startswith('ajan/'):
            gp[r['id'][5:]] = r
    R = []
    for sid, rec in sorted(gp.items()):
        s = S[sid]; mode = rec['input']['mode']; hedef = ANA[mode]
        metin = ISTEM.format(hedef={'n_total': 'Total sample size', 'power': 'Power (1-β err prob)', 'f': 'Effect size f'}[hedef], soru=s['soru'])
        png = base64.b64encode(open(os.path.join(KOK, 'oracle', rec['screenshot']), 'rb').read()).decode()
        g_txt, g_in, g_out, g_dt = cagir(st, a.model, [{'type': 'text', 'text': metin},
                                                      {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + png}}])
        _, t_in, _, _ = cagir(st, a.model, [{'type': 'text', 'text': metin}])
        m = re.search(r'-?\d+(?:[.,]\d+)?', g_txt.split('deger')[-1] if 'deger' in g_txt else g_txt)
        okunan = float(m.group().replace(',', '.')) if m else None
        dogru = okunan is not None and abs(okunan - float(rec['gpower'][hedef])) <= 1e-6 * max(1, abs(float(rec['gpower'][hedef])))
        girdi_sayisi = len([k for k in rec['input'] if k not in ('test', 'mode')])
        adim = 3 + girdi_sayisi + 1 + 1
        R.append({'id': sid, 'model': a.model, 'hedef': hedef, 'kahin': rec['gpower'][hedef], 'okunan': okunan, 'dogru': dogru,
                  'tokens_in_gorselli': g_in, 'tokens_in_gorselsiz': t_in, 'ekran_token': g_in - t_in, 'tokens_out': g_out,
                  'sure_s': round(g_dt, 2), 'en_az_adim': adim, 'gui_token_alt_sinir': adim * (g_in - t_in) + g_in - (g_in - t_in) + g_out})
        print(json.dumps(R[-1], ensure_ascii=False), flush=True)
    with open(os.path.join(KOK, 'eval', f"gui_yolu-{a.model.split('/')[-1]}.jsonl"), 'w', encoding='utf-8') as fo:
        for x in R:
            fo.write(json.dumps(x, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
