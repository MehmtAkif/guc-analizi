# Ajan değerlendirmesi — qwen/qwen3.7-flash

Üretim: 2026-12-17 23:34 · `python eval/degerlendir.py` · sorular: `eval/sorular.jsonl` (10 kurgusal senaryo, TR + EN) · doğru değerler: G*Power 3.1.9.7 kâhini (`ajan/Sxx`).

| Ölçüt | TR | EN | Toplam |
|---|---|---|---|
| doğru test ailesi | 10/10 | 10/10 | 20/20 |
| doğru analiz modu | 10/10 | 10/10 | 20/20 |
| doğru parametreler | 10/10 | 10/10 | 20/20 |
| sonuç G*Power ile aynı | 10/10 | 10/10 | 20/20 |
| S08: varsayılan etki açıkça yazıldı | 1/1 | 1/1 | 2/2 |
| ortalama token (girdi + çıktı) / soru | 5617 | 5839 | 5728 |
| ortalama süre / soru (s) | 17.1 | 19.8 | 18.4 |

Toplam token: 90154 girdi + 24415 çıktı = 114569. Araç çağrılarının tamamı `logs/agent_calls.jsonl`'da.

| soru | dil | seçilen test / mod | parametreler | araç çıktısı (ana) | aile | mod | param | sonuç | token | s |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | tr | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5909 | 18.72 |
| S01 | en | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5454 | 13.01 |
| S02 | tr | t2-indep / a-priori | `{"tails": 2, "d": 0.5, "alpha": 0.05, "power": 0.9, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 5823 | 15.82 |
| S02 | en | t2-indep / a-priori | `{"tails": 2, "alpha": 0.05, "power": 0.9, "d": 0.5, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 6194 | 19.54 |
| S03 | tr | t-paired / a-priori | `{"tails": 1, "dz": 0.4, "alpha": 0.05, "power": 0.95}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 5428 | 13.18 |
| S03 | en | t-paired / a-priori | `{"dz": 0.4, "alpha": 0.05, "power": 0.95, "tails": 1}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 5468 | 13.17 |
| S04 | tr | anova-oneway / post-hoc | `{"f": 0.3, "alpha": 0.05, "groups": 4, "n_total": 80}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 6447 | 23.07 |
| S04 | en | anova-oneway / post-hoc | `{"f": 0.3, "alpha": 0.05, "groups": 4, "n_total": 80}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 7293 | 32.43 |
| S05 | tr | chi2-contingency / a-priori | `{"w": 0.3, "alpha": 0.05, "power": 0.8, "df": 2}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 5488 | 12.22 |
| S05 | en | chi2-contingency / a-priori | `{"w": 0.3, "alpha": 0.05, "power": 0.8, "df": 2}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 5325 | 11.49 |
| S06 | tr | multireg-r2 / a-priori | `{"predictors": 5, "f2": 0.15, "alpha": 0.05, "power": 0.8}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 5573 | 13.17 |
| S06 | en | multireg-r2 / a-priori | `{"f2": 0.15, "alpha": 0.05, "power": 0.8, "predictors": 5}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 5710 | 14.16 |
| S07 | tr | t2-indep / a-priori | `{"d": 0.5, "tails": 2, "alpha": 0.05, "power": 0.8, "ratio": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 5722 | 14.88 |
| S07 | en | t2-indep / a-priori | `{"d": 0.5, "alpha": 0.05, "power": 0.8, "ratio": 2, "tails": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 6293 | 18.8 |
| S08 | tr | anova-oneway / a-priori | `{"groups": 3, "f": 0.25, "alpha": 0.05, "power": 0.8}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5316 | 12.11 |
| S08 | en | anova-oneway / a-priori | `{"f": 0.25, "groups": 3, "alpha": 0.05, "power": 0.8}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 5548 | 14.44 |
| S09 | tr | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "groups": 3, "n_total": 90}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 6636 | 25.05 |
| S09 | en | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "n_total": 90, "groups": 3}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 5955 | 19.86 |
| S10 | tr | None / None | `{}` | `{}` | ✓ | ✓ | ✓ | ✓ | 3833 | 22.91 |
| S10 | en | None / None | `{}` | `{}` | ✓ | ✓ | ✓ | ✓ | 5154 | 40.91 |
