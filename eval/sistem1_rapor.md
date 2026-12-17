# Sistem 1 — etiket setine kısıtlı LLM (qwen/qwen3.7-flash)

Üretim: 2026-12-17 23:22 · `python eval/sistem1_kalibrasyon.py` · 30 kurgusal soru × 2 dil. Jev erişimi olmadığından ödevin izin verdiği yol kullanıldı: aynı yedi etikete kısıtlanmış bir LLM (`src/gpower_clone/sistem1.py`). Model sayı üretmez; set dışı yanıt `ambiguous` sayılır. Güven, modelin **kendi bildirdiği** olasılıktır (logprob değil).

| Ölçüt | TR | EN | Toplam |
|---|---|---|---|
| etiket doğruluğu | 29/30 (%97) | 29/30 (%97) | 58/60 (%97) |
| kapıdan geçen (otomatik) kararların doğruluğu | 22/23 (%96) | 22/22 (%100) | 44/45 (%98) |
| araştırmacıya sorulan | 7 | 8 | 15 |
| … bunlardan gerçekten sorulması gereken (ambiguous/unsupported ya da yanlış etiket) | 7 | 8 | 15 |
| ECE (beklenen kalibrasyon hatası, 4 kova) | 0.066 | 0.016 | 0.041 |
| ortalama token / karar | 1208 | 1262 | 1235 |
| ortalama süre / karar (s) | 9.24 | 9.51 | 9.38 |

## Kalibrasyon: "%X güven" dediği seçimlerin gerçekte yüzde kaçı doğru?

| güven kovası | TR: n · ort. güven · gerçek doğruluk | EN: n · ort. güven · gerçek doğruluk |
|---|---|---|
| [0.00, 0.75) | 0 · — · — | 0 · — · — |
| [0.75, 0.90) | 1 · 0.80 · %0 | 0 · — · — |
| [0.90, 0.95) | 0 · — · — | 2 · 0.90 · %100 |
| [0.95, 1.00] | 29 · 0.96 · %100 | 28 · 0.95 · %96 |

## Kararlar

| soru | beklenen | TR → güven | EN → güven |
|---|---|---|---|
| S01 | anova-oneway | ✓ anova-oneway · 0.95 | ✓ anova-oneway · 0.95 |
| S02 | t2-indep | ✓ t2-indep · 1.00 | ✓ t2-indep · 0.99 |
| S03 | t-paired | ✓ t-paired · 0.98 | ✓ t-paired · 0.95 |
| S04 | anova-oneway | ✓ anova-oneway · 0.95 | ✓ anova-oneway · 0.95 |
| S05 | chi2-contingency | ✓ chi2-contingency · 0.95 | ✓ chi2-contingency · 0.99 |
| S06 | multireg-r2 | ✓ multireg-r2 · 0.95 | ✓ multireg-r2 · 0.98 |
| S07 | t2-indep | ✓ t2-indep · 0.95 | ✓ t2-indep · 0.95 |
| S08 | anova-oneway | ✓ anova-oneway · 0.95 | ✓ anova-oneway · 0.95 |
| S09 | anova-oneway | ✓ anova-oneway · 0.95 | ✓ anova-oneway · 0.95 |
| S10 | unsupported | ✓ unsupported · 1.00 · sor | ✓ unsupported · 0.95 · sor |
| C01 | t2-indep | ✓ t2-indep · 0.95 | ✓ t2-indep · 0.95 |
| C02 | t-paired | ✓ t-paired · 0.95 | ✓ t-paired · 0.95 |
| C03 | anova-oneway | ✓ anova-oneway · 0.95 | ✓ anova-oneway · 0.95 |
| C04 | chi2-contingency | ✓ chi2-contingency · 0.95 | ✓ chi2-contingency · 0.95 |
| C05 | multireg-r2 | ✓ multireg-r2 · 0.95 | ✓ multireg-r2 · 0.95 |
| C06 | t-paired | ✓ t-paired · 0.95 | ✓ t-paired · 0.95 |
| C07 | t2-indep | ✓ t2-indep · 0.95 | ✓ t2-indep · 0.95 |
| C08 | anova-oneway | ✓ anova-oneway · 1.00 | ✓ anova-oneway · 0.95 |
| C09 | chi2-contingency | ✓ chi2-contingency · 0.95 | ✓ chi2-contingency · 0.95 |
| C10 | multireg-r2 | ✓ multireg-r2 · 0.95 | ✓ multireg-r2 · 0.95 |
| C11 | unsupported | ✓ unsupported · 1.00 · sor | ✓ unsupported · 0.95 · sor |
| C12 | unsupported | ✓ unsupported · 0.95 · sor | ✓ unsupported · 0.95 · sor |
| C13 | unsupported | ✓ unsupported · 1.00 · sor | ✓ unsupported · 0.95 · sor |
| C14 | unsupported | ✓ unsupported · 0.95 · sor | ✓ unsupported · 0.95 · sor |
| C15 | ambiguous | ✗ t2-indep · 0.80 | ✓ ambiguous · 0.90 · sor |
| C16 | ambiguous | ✓ ambiguous · 0.95 · sor | ✓ ambiguous · 0.90 · sor |
| C17 | ambiguous | ✓ ambiguous · 0.95 · sor | ✗ unsupported · 0.95 · sor |
| C18 | t-paired | ✓ t-paired · 0.95 | ✓ t-paired · 0.95 |
| C19 | chi2-contingency | ✓ chi2-contingency · 0.95 | ✓ chi2-contingency · 0.95 |
| C20 | t2-indep | ✓ t2-indep · 0.95 | ✓ t2-indep · 0.95 |
