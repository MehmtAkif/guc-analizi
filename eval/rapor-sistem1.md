# Ajan değerlendirmesi — qwen/qwen3.7-flash + Sistem 1 kapısı

Üretim: 2026-12-17 23:40 · `python eval/degerlendir.py --sistem1 --etiket sistem1` · sorular: `eval/sorular.jsonl` (10 kurgusal senaryo, TR + EN) · doğru değerler: G*Power 3.1.9.7 kâhini (`ajan/Sxx`).

| Ölçüt | TR | EN | Toplam |
|---|---|---|---|
| doğru test ailesi | 10/10 | 10/10 | 20/20 |
| doğru analiz modu | 10/10 | 10/10 | 20/20 |
| doğru parametreler | 10/10 | 10/10 | 20/20 |
| sonuç G*Power ile aynı | 10/10 | 10/10 | 20/20 |
| S08: varsayılan etki açıkça yazıldı | 1/1 | 1/1 | 2/2 |
| ortalama token (girdi + çıktı) / soru | 6674 | 6570 | 6622 |
| ortalama süre / soru (s) | 25.2 | 24.3 | 24.8 |

Toplam token: 94325 girdi + 38118 çıktı = 132443. Araç çağrılarının tamamı `logs/agent_calls.jsonl`'da.

| soru | dil | seçilen test / mod | parametreler | araç çıktısı (ana) | aile | mod | param | sonuç | token | s |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | tr | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 7254 | 30.7 |
| S01 | en | anova-oneway / a-priori | `{"f": 0.25, "alpha": 0.05, "power": 0.8, "groups": 3}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 6824 | 24.09 |
| S02 | tr | t2-indep / a-priori | `{"tails": 2, "d": 0.5, "alpha": 0.05, "power": 0.9, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 7601 | 28.66 |
| S02 | en | t2-indep / a-priori | `{"tails": 2, "d": 0.5, "alpha": 0.05, "power": 0.9, "ratio": 1}` | `{"n1": 86, "n2": 86, "n_total": 172}` | ✓ | ✓ | ✓ | ✓ | 7826 | 30.78 |
| S03 | tr | t-paired / a-priori | `{"tails": 1, "dz": 0.4, "alpha": 0.05, "power": 0.95}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 6433 | 19.24 |
| S03 | en | t-paired / a-priori | `{"tails": 1, "dz": 0.4, "alpha": 0.05, "power": 0.95}` | `{"n_total": 70}` | ✓ | ✓ | ✓ | ✓ | 6851 | 22.96 |
| S04 | tr | anova-oneway / post-hoc | `{"f": 0.3, "groups": 4, "n_total": 80, "alpha": 0.05}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 7744 | 29.78 |
| S04 | en | anova-oneway / post-hoc | `{"f": 0.3, "alpha": 0.05, "groups": 4, "n_total": 80}` | `{"power": 0.5785956354964177}` | ✓ | ✓ | ✓ | ✓ | 7855 | 32.87 |
| S05 | tr | chi2-contingency / a-priori | `{"w": 0.3, "alpha": 0.05, "power": 0.8, "df": 2}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 7145 | 23.96 |
| S05 | en | chi2-contingency / a-priori | `{"w": 0.3, "alpha": 0.05, "power": 0.8, "df": 2}` | `{"n_total": 108}` | ✓ | ✓ | ✓ | ✓ | 6826 | 21.64 |
| S06 | tr | multireg-r2 / a-priori | `{"f2": 0.15, "alpha": 0.05, "power": 0.8, "predictors": 5}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 7474 | 27.16 |
| S06 | en | multireg-r2 / a-priori | `{"f2": 0.15, "predictors": 5, "alpha": 0.05, "power": 0.8}` | `{"n_total": 92}` | ✓ | ✓ | ✓ | ✓ | 6396 | 18.7 |
| S07 | tr | t2-indep / a-priori | `{"d": 0.5, "tails": 2, "alpha": 0.05, "power": 0.8, "ratio": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 7639 | 30.38 |
| S07 | en | t2-indep / a-priori | `{"tails": 2, "alpha": 0.05, "power": 0.8, "d": 0.5, "ratio": 2}` | `{"n1": 48, "n2": 96, "n_total": 144}` | ✓ | ✓ | ✓ | ✓ | 7183 | 25.38 |
| S08 | tr | anova-oneway / a-priori | `{"f": 0.25, "groups": 3, "alpha": 0.05, "power": 0.8}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 7081 | 27.52 |
| S08 | en | anova-oneway / a-priori | `{"f": 0.25, "groups": 3, "alpha": 0.05, "power": 0.8}` | `{"n_total": 159}` | ✓ | ✓ | ✓ | ✓ | 7090 | 26.11 |
| S09 | tr | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "groups": 3, "n_total": 90}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 7353 | 27.83 |
| S09 | en | anova-oneway / sensitivity | `{"alpha": 0.05, "power": 0.8, "groups": 3, "n_total": 90}` | `{"f": 0.3329047799787257}` | ✓ | ✓ | ✓ | ✓ | 7407 | 29.3 |
| S10 | tr | None / None | `{}` | `{}` | ✓ | ✓ | ✓ | ✓ | 1019 | 7.27 |
| S10 | en | None / None | `{}` | `{}` | ✓ | ✓ | ✓ | ✓ | 1442 | 11.47 |
