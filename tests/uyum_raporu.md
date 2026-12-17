# Diferansiyel test — uyum raporu

Üretim: 2026-12-17 23:32 · `python tests/diferansiyel.py` · karşılaştırma: tam sayılar tam eşleşme, ondalıklar |fark| ≤ 1e-6 ya da göreli ≤ 1e-6 (sözleşme Bölüm 6).

| Ölçüt | Sonuç |
|---|---|
| Toplam vektör (kâhin 241 + sözleşme açık 25) | 266 |
| Başarılı vektörlerde tam uyum | 217/221 (%98.2) |
| **a-priori N tam eşleşme (kapı, tüm aileler)** | **109/112 (%97.3)** |
| a-priori N tam eşleşme, K3 anova-oneway | 50/51 (%98.0) |
| Hata beklenen vektörlerde hata + sıfırdan farklı çıkış | 31/31 (%100.0) |
| Sözleşme kararı (G*Power kabul eder, sözleşme reddeder) doğru reddedildi | 14/14 (%100.0) |
| stdout tek satır JSON | 266/266 (%100.0) |
| En uzun çağrı süresi (paralel yük altında) | 2.37 s |

## Aile × mod uyumu (başarılı vektörler)

| aile | mod | uyum |
|---|---|---|
| anova-oneway | a-priori | 49/51 (%96.1) |
| anova-oneway | compromise | 10/10 (%100.0) |
| anova-oneway | criterion | 10/10 (%100.0) |
| anova-oneway | post-hoc | 19/19 (%100.0) |
| anova-oneway | sensitivity | 11/11 (%100.0) |
| chi2-contingency | a-priori | 12/12 (%100.0) |
| chi2-contingency | compromise | 3/3 (%100.0) |
| chi2-contingency | criterion | 3/3 (%100.0) |
| chi2-contingency | post-hoc | 5/5 (%100.0) |
| chi2-contingency | sensitivity | 3/3 (%100.0) |
| multireg-r2 | a-priori | 10/10 (%100.0) |
| multireg-r2 | compromise | 3/3 (%100.0) |
| multireg-r2 | criterion | 3/3 (%100.0) |
| multireg-r2 | post-hoc | 4/4 (%100.0) |
| multireg-r2 | sensitivity | 3/3 (%100.0) |
| t-paired | a-priori | 10/11 (%90.9) |
| t-paired | compromise | 3/3 (%100.0) |
| t-paired | criterion | 3/3 (%100.0) |
| t-paired | post-hoc | 6/6 (%100.0) |
| t-paired | sensitivity | 3/3 (%100.0) |
| t2-indep | a-priori | 27/28 (%96.4) |
| t2-indep | compromise | 3/3 (%100.0) |
| t2-indep | criterion | 3/3 (%100.0) |
| t2-indep | post-hoc | 7/7 (%100.0) |
| t2-indep | sensitivity | 4/4 (%100.0) |

## Uyuşmazlıklar ve açıklamaları

| id | durum | fark | not |
|---|---|---|---|
| `anova-oneway/a-priori/85` | basarili | df2: gp=963468903 biz=963468888; n_total: gp=963468906 biz=963468891 | cok kucuk f |
| `sinir/anova-oneway/a-priori/6` | basarili | ncp: gp=7.8554414 biz=7.84886050933; df2: gp=7.8554e+12 biz=7848860509328; n_total: gp=7.8554e+12 biz=7848860509330 | f=1e-6 a priori kabul mu |
| `sinir/t2-indep/a-priori/24` | basarili | ncp: gp=2.8014006 biz=2.8015817870267505; df: gp=313913820890 biz=313954420374; n1: gp=156956910446 biz=156977210188; n2: gp=156956910446 biz=156977210188; n_total: gp=313913820892 biz=313954420376; actual_power: gp=0.8000796 biz=0.8000000000012883 | d=1e-5 red |
| `sinir/t-paired/a-priori/38` | basarili | ncp: gp=2.8015758 biz=2.8015817870624447; df: gp=78488272180 biz=78488605095; n_total: gp=78488272181 biz=78488605096; actual_power: gp=0.8000265 biz=0.8000000000040837 | dz 1e-5 red |

## Sözleşme kararları (bilinçli farklar)

| id | G*Power davranışı / bizim kararımız | bizim kod |
|---|---|---|
| `anova-oneway/a-priori/83` | groups=2.5 tam sayi degil (G*Power yuvarlar/0 sayar; sozlesme INVALID_VALUE) | INVALID_VALUE |
| `anova-oneway/post-hoc/89` | f=0 (G*Power post-hoc/compromise/criterion modunda kabul eder; sozlesme >0 der) | OUT_OF_RANGE |
| `anova-oneway/post-hoc/88` | n_total=100.5 tam sayi degil (G*Power yuvarlar/0 sayar; sozlesme INVALID_VALUE) | INVALID_VALUE |
| `t2-indep/post-hoc/20` | d=-0.5 <= 0 (G*Power kabul eder; sozlesme d>0 der) | OUT_OF_RANGE |
| `t2-indep/post-hoc/21` | n1=1 < 2 (G*Power kabul eder; sozlesme >=2 der) | OUT_OF_RANGE |
| `chi2-contingency/post-hoc/44` | n_total=1 < 2 (G*Power kabul eder; sozlesme >=2 der) | OUT_OF_RANGE |
| `sinir/anova-oneway/a-priori/12` | groups=2.4 tam sayi degil (G*Power yuvarlar/0 sayar; sozlesme INVALID_VALUE) | INVALID_VALUE |
| `sinir/anova-oneway/post-hoc/13` | n_total=100.4 tam sayi degil (G*Power yuvarlar/0 sayar; sozlesme INVALID_VALUE) | INVALID_VALUE |
| `sinir/t2-indep/a-priori/25` | d=-0.5 <= 0 (G*Power kabul eder; sozlesme d>0 der) | OUT_OF_RANGE |
| `sinir/t2-indep/a-priori/26` | d=-0.5 <= 0 (G*Power kabul eder; sozlesme d>0 der) | OUT_OF_RANGE |
| `sinir/t2-indep/post-hoc/27` | d=-0.5 <= 0 (G*Power kabul eder; sozlesme d>0 der) | OUT_OF_RANGE |
| `sinir/t-paired/a-priori/37` | dz=-0.5 <= 0 (G*Power kabul eder; sozlesme d>0 der) | OUT_OF_RANGE |
| `sinir/chi2-contingency/post-hoc/42` | w=0 (G*Power post-hoc/compromise/criterion modunda kabul eder; sozlesme >0 der) | OUT_OF_RANGE |
| `sinir/multireg-r2/post-hoc/52` | f2=0 (G*Power post-hoc/compromise/criterion modunda kabul eder; sozlesme >0 der) | OUT_OF_RANGE |

## Hata kodları (hata beklenen vektörler)

| id | bizim kod | not |
|---|---|---|
| `anova-oneway/a-priori/26` | INCONSISTENT |  |
| `anova-oneway/post-hoc/44` | INCONSISTENT |  |
| `anova-oneway/post-hoc/45` | INCONSISTENT |  |
| `anova-oneway/post-hoc/47` | INCONSISTENT |  |
| `anova-oneway/a-priori/75` | OUT_OF_RANGE | f=0 |
| `anova-oneway/a-priori/76` | OUT_OF_RANGE | negatif f |
| `anova-oneway/a-priori/77` | OUT_OF_RANGE | alpha=0 |
| `anova-oneway/a-priori/78` | OUT_OF_RANGE | alpha=1 |
| `anova-oneway/a-priori/79` | OUT_OF_RANGE | power=1 |
| `anova-oneway/a-priori/80` | OUT_OF_RANGE | power=0 |
| `anova-oneway/a-priori/81` | OUT_OF_RANGE | groups=1 |
| `anova-oneway/a-priori/82` | OUT_OF_RANGE | groups=0 |
| `anova-oneway/a-priori/86` | INVALID_VALUE | sayi degil |
| `anova-oneway/post-hoc/87` | INCONSISTENT | N<k |
| `anova-oneway/compromise/90` | OUT_OF_RANGE | q=0 |
| `anova-oneway/sensitivity/92` | INCONSISTENT | power<alpha |
| `t-paired/post-hoc/32` | OUT_OF_RANGE |  |
| `t-paired/post-hoc/33` | OUT_OF_RANGE |  |
| `multireg-r2/post-hoc/54` | INCONSISTENT |  |
| `sinir/anova-oneway/post-hoc/1` | OUT_OF_RANGE | alpha 0.99999995 red (mesaj 1 der) |
| `sinir/anova-oneway/post-hoc/3` | OUT_OF_RANGE | alpha 9.9e-8 red |
| `sinir/anova-oneway/post-hoc/5` | OUT_OF_RANGE | f=50.0001 red |
| `sinir/anova-oneway/a-priori/7` | OUT_OF_RANGE | f=9e-7 a priori red |
| `sinir/anova-oneway/compromise/11` | OUT_OF_RANGE | q=100.01 red |
| `sinir/t2-indep/a-priori/22` | OUT_OF_RANGE | oran 0.0099 red |
| `sinir/t2-indep/a-priori/23` | OUT_OF_RANGE | oran 100.01 red |
| `sinir/t2-indep/post-hoc/29` | OUT_OF_RANGE | d=20.01 red |
| `sinir/chi2-contingency/a-priori/46` | OUT_OF_RANGE | df=0 |
| `sinir/multireg-r2/post-hoc/50` | INCONSISTENT | N=p+1 red |
| `sinir/multireg-r2/a-priori/51` | OUT_OF_RANGE | predictors 0 |
| `sinir/multireg-r2/post-hoc/53` | OUT_OF_RANGE | f2 buyuk |
