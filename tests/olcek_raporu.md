# Ölçek testi — statsmodels ile 600 vektör

Üretim: 2026-12-17 23:07 · `python tests/olcek.py` · referans: statsmodels 0.15.0 (scipy 1.18.1).

| Ölçüt | Sonuç |
|---|---|
| post-hoc güç, |fark| ≤ 1e-6 | 520/520 |
| post-hoc en büyük mutlak fark | 9.44e-16 |
| bunlardan statsmodels iki kuyrukta NaN verdiği için yedek referansla (üst kuyruk, α/2) kıyaslanan | 9 |
| a-priori (anova) N = ceil(N_statsmodels / k)·k | 80/80 |
| a-priori (anova) G*Power kuralının saf ceil(N)'den farklı olduğu vektör | 58/80 |

| aile | post-hoc uyum |
|---|---|
| anova-oneway | 120/120 |
| chi2-contingency | 100/100 |
| multireg-r2 | 80/80 |
| t-paired | 100/100 |
| t2-indep | 120/120 |

## Bulgu: kütüphaneler N'yi kesirli verir, G*Power yukarı yuvarlar

statsmodels `solve_power` toplam N'yi sürekli bir kök olarak döndürür. G*Power aynı kökü (Brent, LEDGER L-07) bulur ama tek yönlü ANOVA'da onu **grup sayısının katına** yukarı yuvarlar (L-10); saf `ceil(N)` çoğu zaman grup başına eşit olmayan, G*Power'ın asla vermeyeceği bir N'dir. Aşağıda saf yuvarlamanın yanlış N verdiği örnekler:

| girdi | statsmodels N (kesirli) | saf ceil | G*Power kuralı | bizim CLI |
|---|---|---|---|---|
| f=0.113 k=3 α=0.1 güç=0.85 | 697.629 | 698 | 699 | 699 |
| f=0.588 k=8 α=0.01 güç=0.85 | 72.342 | 73 | 80 | 80 |
| f=0.55 k=4 α=0.05 güç=0.95 | 60.839 | 61 | 64 | 64 |
| f=0.557 k=7 α=0.05 güç=0.95 | 73.815 | 74 | 77 | 77 |
| f=0.298 k=3 α=0.1 güç=0.85 | 102.334 | 103 | 105 | 105 |
| f=0.442 k=3 α=0.1 güç=0.95 | 69.051 | 70 | 72 | 72 |
| f=0.409 k=6 α=0.05 güç=0.85 | 91.729 | 92 | 96 | 96 |
| f=0.103 k=7 α=0.01 güç=0.9 | 2193.525 | 2194 | 2198 | 2198 |

## Bulgu: kâhin kütüphanesinin kendi tuzakları

1. **`FTestPower` df sırası.** statsmodels'in eski `FTestPower.power(effect_size, df_num, df_denom)` sınıfında pay/payda serbestlik dereceleri ters işlenir; ilk üretimde multireg post-hoc 0/80 uyum verdi. `FTestPowerF2` (λ = f²·(df_num + df_denom + 1) = f²·N) ile 80/80. Hata bizde değil referans üretecindeydi.
2. **İki kuyruklu t gücünde NaN.** `TTestPower`/`TTestIndPower` `alternative='two-sided'` iken güç ≈ 1 bölgesinde NaN döndürdü (scipy `nct` uzak kuyruğu); motorumuz aynı sorunu simetri + Boost çekirdeğiyle çözüyor. Bu vektörlerde yedek referans: üst kuyruk gücü α/2'de (alt kuyruk katkısı ihmal edilebilir).
