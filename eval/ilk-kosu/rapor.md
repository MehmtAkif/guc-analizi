# Ajan değerlendirmesi — qwen/qwen3.7-flash

Üretim: 2026-12-17 23:19 · `python eval/degerlendir.py` · sorular: `eval/sorular.jsonl` (10 kurgusal senaryo, TR + EN) · doğru değerler: G*Power 3.1.9.7 kâhini (`ajan/Sxx`).

| Ölçüt | TR | EN | Toplam |
|---|---|---|---|
| doğru test ailesi | 10/10 | 9/10 | 19/20 |
| doğru analiz modu | 10/10 | 9/10 | 19/20 |
| doğru parametreler | 10/10 | 9/10 | 19/20 |
| sonuç G*Power ile aynı | 10/10 | 9/10 | 19/20 |
| S08: varsayılan etki açıkça yazıldı | 1/1 | 1/1 | 2/2 |
| ortalama token (girdi + çıktı) / soru | 5492 | 11818 | 8655 |
| ortalama süre / soru (s) | 16.0 | 53.4 | 34.7 |

Toplam token: 90154 girdi + 82958 çıktı = 173112. Araç çağrılarının tamamı `logs/agent_calls.jsonl`'da.

| soru | dil | seçilen test / mod | parametreler | araç çıktısı (ana) | aile | mod | param | sonuç | token | s |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | tr | anova-oneway / a-priori | `{"f": 0.25, "groups": 3, "alpha": 0.05, "power": 0.8}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5436 | 13.88 |
| S01 | en | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5311 | 11.11 |
| S02 | tr | t2-indep / a-priori | `{"tails": 2, "alpha": 0.05, "power": 0.9, "d": 0.5, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 5501 | 12.07 |
| S02 | en | t2-indep / a-priori | `{"d": 0.5, "alpha": 0.05, "power": 0.9, "tails": 2, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 5459 | 12.15 |
| S03 | tr | t-paired / a-priori | `{"dz": 0.4, "alpha": 0.05, "power": 0.95, "tails": 1}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 5921 | 17.25 |
| S03 | en | t-paired / a-priori | `{"dz": 0.4, "alpha": 0.05, "power": 0.95, "tails": 1}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 6152 | 19.64 |
| S04 | tr | anova-oneway / post-hoc | `{"groups": 4, "f": 0.3, "alpha": 0.05, "n_total": 80}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 5724 | 16.13 |
| S04 | en | anova-oneway / post-hoc | `{"f": 0.3, "groups": 4, "n_total": 80, "alpha": 0.05}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 5395 | 13.4 |
| S05 | tr | chi2-contingency / a-priori | `{"w": 0.3, "df": 2, "alpha": 0.05, "power": 0.8}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 5991 | 18.17 |
| S05 | en | chi2-contingency / a-priori | `{"w": 0.3, "df": 2, "alpha": 0.05, "power": 0.8}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 5394 | 11.91 |
| S06 | tr | multireg-r2 / a-priori | `{"f2": 0.15, "alpha": 0.05, "power": 0.8, "predictors": 5}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 5670 | 14.61 |
| S06 | en | multireg-r2 / a-priori | `{"f2": 0.15, "alpha": 0.05, "power": 0.8, "predictors": 5}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 5520 | 13.48 |
| S07 | tr | t2-indep / a-priori | `{"d": 0.5, "tails": 2, "alpha": 0.05, "power": 0.8, "ratio": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 5528 | 13.67 |
| S07 | en | t2-indep / a-priori | `{"tails": 2, "d": 0.5, "alpha": 0.05, "power": 0.8, "ratio": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 5654 | 15.06 |
| S08 | tr | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5312 | 12.83 |
| S08 | en | anova-oneway / a-priori | `{"alpha": 0.05, "power": 0.8, "f": 0.25, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5328 | 11.68 |
| S09 | tr | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "groups": 3, "n_total": 90}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 6371 | 22.84 |
| S09 | en | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "groups": 3, "n_total": 90}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 6192 | 20.87 |
| S10 | tr | None / None | `{}` | `{}` | ✓ | ✓ | ✓ | ✓ | 3473 | 18.61 |
| S10 | en | None / None | `{}` | `{}` | ✗ | ✗ | ✗ | ✗ | 67780 | 404.93 |
