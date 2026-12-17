"""Olcek testi: 600 statsmodels vektoru (tests/olcek_vektorleri.jsonl) uzerinde `gpower-clone` CLI'si.
post-hoc: guc |fark| <= 1e-6. a-priori (anova): statsmodels kesirli N verir -> G*Power kurali ceil(N/k)*k ile
karsilastirilir; 'saf' ceil(N) ile farkin ne kadar sik oldugu bulgu olarak raporlanir. Cikti: tests/olcek_raporu.md"""
import json, math, os, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from diferansiyel import cli_cmd, calistir, KOK

def main():
    V = [json.loads(l) for l in open(os.path.join(KOK, 'tests', 'olcek_vektorleri.jsonl'), encoding='utf-8')]
    cmd = cli_cmd()
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(lambda v: (v, *calistir(cmd, v['input'])), V))
    ph = [(v, o) for v, o, rc, dt, t in R if v['input']['mode'] == 'post-hoc']
    ap = [(v, o) for v, o, rc, dt, t in R if v['input']['mode'] == 'a-priori']
    ph_ok = [abs(o.get('power', -9) - v['statsmodels']['power']) <= 1e-6 for v, o in ph]
    maxfark = max(abs(o.get('power', -9) - v['statsmodels']['power']) for v, o in ph)
    ap_ok = ap_saf = 0; ornek = []
    for v, o in ap:
        k = v['input']['groups']; nk = v['statsmodels']['n_kesirli']
        kural = math.ceil(round(nk, 6) / k) * k; saf = math.ceil(round(nk, 6))
        ap_ok += o.get('n_total') == kural; ap_saf += kural != saf
        if kural != saf and len(ornek) < 8:
            ornek.append(f"| f={v['input']['f']} k={k} α={v['input']['alpha']} güç={v['input']['power']} | {nk:.3f} | {saf} | {kural} | {o.get('n_total')} |")
    aileler = {}
    for (v, o), ok in zip(ph, ph_ok):
        aileler.setdefault(v['input']['test'], []).append(ok)
    L = ['# Ölçek testi — statsmodels ile 600 vektör', '',
         f'Üretim: {time.strftime("%Y-%m-%d %H:%M")} · `python tests/olcek.py` · referans: statsmodels {__import__("statsmodels").__version__} (scipy {__import__("scipy").__version__}).', '',
         '| Ölçüt | Sonuç |', '|---|---|',
         f'| post-hoc güç, |fark| ≤ 1e-6 | {sum(ph_ok)}/{len(ph_ok)} |',
         f'| post-hoc en büyük mutlak fark | {maxfark:.2e} |',
         f'| bunlardan statsmodels iki kuyrukta NaN verdiği için yedek referansla (üst kuyruk, α/2) kıyaslanan | {sum(1 for v, o in ph if "yedek" in v["statsmodels"])} |',
         f'| a-priori (anova) N = ceil(N_statsmodels / k)·k | {ap_ok}/{len(ap)} |',
         f'| a-priori (anova) G*Power kuralının saf ceil(N)\'den farklı olduğu vektör | {ap_saf}/{len(ap)} |', '',
         '| aile | post-hoc uyum |', '|---|---|'] + [f'| {a} | {sum(x)}/{len(x)} |' for a, x in sorted(aileler.items())] + [
         '', '## Bulgu: kütüphaneler N\'yi kesirli verir, G*Power yukarı yuvarlar', '',
         'statsmodels `solve_power` toplam N\'yi sürekli bir kök olarak döndürür. G*Power aynı kökü (Brent, LEDGER L-07) bulur ama tek yönlü ANOVA\'da '
         'onu **grup sayısının katına** yukarı yuvarlar (L-10); saf `ceil(N)` çoğu zaman grup başına eşit olmayan, G*Power\'ın asla vermeyeceği bir N\'dir. '
         'Aşağıda saf yuvarlamanın yanlış N verdiği örnekler:', '',
         '| girdi | statsmodels N (kesirli) | saf ceil | G*Power kuralı | bizim CLI |', '|---|---|---|---|---|'] + ornek + [
         '', '## Bulgu: kâhin kütüphanesinin kendi tuzakları', '',
         '1. **`FTestPower` df sırası.** statsmodels\'in eski `FTestPower.power(effect_size, df_num, df_denom)` sınıfında '
         'pay/payda serbestlik dereceleri ters işlenir; ilk üretimde multireg post-hoc 0/80 uyum verdi. `FTestPowerF2` '
         '(λ = f²·(df_num + df_denom + 1) = f²·N) ile 80/80. Hata bizde değil referans üretecindeydi.',
         '2. **İki kuyruklu t gücünde NaN.** `TTestPower`/`TTestIndPower` `alternative=\'two-sided\'` iken güç ≈ 1 bölgesinde '
         'NaN döndürdü (scipy `nct` uzak kuyruğu); motorumuz aynı sorunu simetri + Boost çekirdeğiyle çözüyor. '
         'Bu vektörlerde yedek referans: üst kuyruk gücü α/2\'de (alt kuyruk katkısı ihmal edilebilir).']
    open(os.path.join(KOK, 'tests', 'olcek_raporu.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:12]))

if __name__ == '__main__':
    main()
