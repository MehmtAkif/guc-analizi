# SPEC.md — `gpower-clone` güç analizi motoru (temiz oda spesifikasyonu)

> Bu belge, temiz oda yazım oturumunun (Oturum 2) **tek** davranış kaynağıdır.
> Arayüz (komut, alan adları, JSON biçimi) `docs/CONTRACT.md` (sözleşme 1.0.0) ile sabittir; bu SPEC
> sözleşmenin **yazmadığı davranışı** (yuvarlama, n1/n2 dağıtımı, çözücü, aralıklar, hata eşlemesi) tanımlar.
> Her kural, kanıt defterindeki (`LEDGER.md`) bir satıra bağlıdır: `(L-xx)`. Yazım oturumu LEDGER'ı okumaz;
> numaralar yalnızca izlenebilirlik içindir.
>
> Referans davranış: G*Power 3.1.9.7 (Windows). Kabul verisi: `oracle/gpower_vectors.jsonl` (G*Power
> arayüzünden toplanmış 232 vektör) ve `tests/public_vectors.jsonl` (sözleşmedeki 25 açık vektör).

---

## 0. Uygulama kısıtları

- Dil: Python ≥ 3.12. Dağılım fonksiyonları için **scipy.stats** serbesttir (`f`, `ncf`, `t`, `nct`,
  `chi2`, `ncx2`). Kök bulma için Brent yöntemi (`scipy.optimize.brentq` ya da kendi Brent'iniz).
- **Tek motor**: hesap mantığı `src/gpower_clone/engine/` altındadır. CLI, MCP sunucusu ve ajan bu motoru
  çağıran ince katmanlardır; hesap/doğrulama kopyalanmaz.
- Çalıştırılabilir ad: `gpower-clone` (pyproject `console_scripts`). Ağ yok, deterministik, her çağrı < 2 s.
- stdout'a yalnızca tek satır JSON; log/uyarı stderr'e. Ondalık ayırıcı her zaman nokta.

## 1. Ortak tanımlar

| Sembol | Anlam |
|---|---|
| `Fq(p; d1, d2)` | merkezi F dağılımının p-kantili |
| `ncF_sf(x; d1, d2, λ)` | merkezi olmayan F'nin sağ kuyruğu `1 − CDF` |
| `tq`, `nct_cdf`, `nct_sf` | merkezi t kantili, merkezi olmayan t CDF / sağ kuyruk |
| `χq`, `ncχ_sf` | merkezi χ² kantili, merkezi olmayan χ² sağ kuyruk |
| `ceil10(x)` | `ceil( floor(x·1e10 + 0.5) / 1e10 )` — önce 10 ondalığa yuvarla, sonra yukarı (L-12) |
| `round_half_up(x)` | `floor(x + 0.5)` (L-21) |

λ = 0 olduğunda güç = α kabul edilir (merkezi dağılım).

## 2. Güç fonksiyonları (her aile)

Tüm modlar aşağıdaki **güç fonksiyonunu** kullanır; modlar yalnızca hangi büyüklüğün çözüleceğini değiştirir.

### 2.1 anova-oneway (K3)  (L-03, L-04, L-05)
- `df1 = k − 1`, `df2 = N − k` (N sürekli olabilir; a-priori çözümünde kesirlidir), `λ = f² · N`
- `critical_f = Fq(1 − α; df1, df2)`, `power = ncF_sf(critical_f; df1, df2, λ)`
- Çıktı: `ncp = λ`, `critical_f`, `df1`, `df2` (tam sayı), …

### 2.2 multireg-r2  (L-30)
- `df1 = p` (predictors), `df2 = N − p − 1`, `λ = f2 · N`; kritik değer ve güç 2.1 ile aynı biçimde.

### 2.3 chi2-contingency  (L-31)
- `λ = w² · N`, `critical_chi2 = χq(1 − α; df)`, `power = ncχ_sf(critical_chi2; df, λ)`.

### 2.4 t2-indep  (L-20)
- `df = n1 + n2 − 2`, `δ = d · sqrt(n1·n2 / (n1 + n2))`
- Tek kuyruk: `critical_t = tq(1 − α; df)`, `power = nct_sf(critical_t; df, δ)`
- Çift kuyruk: `critical_t = tq(1 − α/2; df)`, `power = nct_sf(critical_t; df, δ) + nct_cdf(−critical_t; df, δ)`
- a-priori çözümünde n1, n2 süreklidir: `n1 = N/(r+1)`, `n2 = N − n1` (r = ratio). (L-22)

### 2.5 t-paired  (L-32)
- `df = N − 1`, `δ = dz · sqrt(N)`; kritik değer ve güç 2.4 ile aynı (tek/çift kuyruk).

## 3. Modlar

### 3.1 a-priori — gerekli N  (L-06 … L-12, L-20 … L-24)
1. Hedef: `g(N) = power(N) − hedef_güç`, N **sürekli** bir değişken.
2. Başlangıç aralığı `[lo, hi]` aileye göre:

   | aile | lo | hi |
   |---|---|---|
   | anova-oneway | k + 1 | k + 100 |
   | multireg-r2 | p + 2 | p + 100 |
   | t2-indep (toplam N) | 3 | 100 |
   | t-paired | 2 | 100 |
   | chi2-contingency | 1 | 100 |

3. Aralık düzeltme (L-08):
   - `g(hi) < 0` ise: `lo ← hi`, `hi ← hi·1.6`; `g(hi) ≥ 0` olana dek tekrarla.
   - `g(hi) ≥ 0` ise: üst sınır `hi`'de kalır; alt uç için orta noktalara inilir, alt uç hiçbir zaman ilk `lo`'nun altına düşmez.
4. Kök: Brent, `xtol = 1e-10`, en çok 300 iterasyon (L-07). Aralığın iki ucunda `g` aynı işaretliyse
   (ör. `g(lo) ≥ 0`: güç daha en küçük N'de bile yeterli) kök yoktur → `N_sürekli = lo` alınır (L-09).
5. Yuvarlama (aileye özgü):
   - **anova-oneway**: `N = ceil(N_sürekli / k) · k` — grup sayısının katına yukarı (10-ondalık koruması **yok**) (L-10).
     Sonuç `lo`'nun altındaysa `N = ceil(lo / k)·k` → en küçük N **2k** (grup başına 2) (L-09).
   - **t-paired, chi2-contingency, multireg-r2**: `N = ceil10(N_sürekli)` (L-12); en az `lo`'nun yuvarlanmışı.
   - **t2-indep** (L-21 … L-24): `N = 2 · ceil10(N_sürekli / 2)` (toplam N her zaman **çift**), sonra
     `n1 = round_half_up(N / (r + 1))`, `n2 = ceil(N − n1)`; `|r − 1| < 1e-8` ve `n1 ≠ n2` ise küçük olan 1 artırılır.
     `n_total = n1 + n2`. Bu kural yüzünden eşit olmayan oranda `actual_power` hedefin **altında** kalabilir
     (ör. d=1, r=7 → n1=9, n2=65, actual_power=0.7921802); bu G*Power davranışıdır, düzeltmeyin.
6. `actual_power = power(N tam sayı)` (t2-indep'te tam sayı n1, n2 ile).
7. Çıktı: aile tablosundaki alanlar; `df`, `df2` yuvarlanmış N ile hesaplanır.

### 3.2 post-hoc — ulaşılan güç
Verilen N (ya da n1, n2) ile Bölüm 2 güç fonksiyonu. Çıktı alanı `power`.

### 3.3 criterion — gerekli α  (L-13, L-14)
- `power(α) = hedef_güç` denklemini α için çöz (Brent, xtol 1e-10, ≤ 300 iterasyon).
- Başlangıç aralığı: `g(0.5) ≤ 0` ise `[0.5, 0.75]` ve üst uç `(üst+1)/2` ile 1'e doğru büyütülür;
  değilse `[0.25, 0.5]` ve alt uç yarıya bölünerek `1e-99`'a doğru küçültülür; aralık `(1e-99, 1]` içinde kırpılır.
- Çıktı `alpha`; `critical_*` bu α ile hesaplanır.

### 3.4 compromise — β/α oranından α ve güç  (L-15)
- q = `beta_alpha_ratio`. Çözülen denklem: `h(α) = 1 − (1 − power(α)) / (q · α) = 0` (Brent, xtol 1e-10, ≤ 100 iterasyon),
  aralık 3.3 ile aynı yöntem.
- Çıktı: `alpha`, `beta = 1 − power`, `power`, kritik değer bu α ile.

### 3.5 sensitivity — saptanabilir en küçük etki  (L-16, L-17)
- `power(es) = hedef_güç` denklemini etki büyüklüğü için çöz (Brent, xtol 1e-10, ≤ 100 iterasyon).
- Başlangıç aralığı `[1e-6, 0.3]` (chi2: `[1e-6, 0.5]`), 3.1/3 adımındaki genişletme (×1.6) kuralıyla.
- Kök yoksa (`power(1e-6) ≥ hedef`, ör. `power == alpha`) sonuç **0** (L-17): `es = 0`, `ncp = 0`.
- t testlerinde yalnızca pozitif yön (es ≥ 0) hesaplanır.
- Çıktı: etki alanı (`f`, `f2`, `w`, `d`, `dz`), `ncp` bulunan etkiyle.

## 4. Girdi doğrulama ve hata eşlemesi

Sıra: (1) `--test`/`--mode` → (2) alan adları → (3) eksik alan → (4) tür → (5) sözleşme aralığı (Bölüm 5) →
(6) G*Power kabul aralığı → (7) tutarlılık. İlk hata döner. Hata: stdout tek satır
`{"error": "...", "code": "...", "field": "..."}`, çıkış kodu **2**; `NO_SOLUTION` ve beklenmeyen iç hata için **1**.

| Durum | code | Kaynak |
|---|---|---|
| bilinmeyen `--test` / `--mode` | UNSUPPORTED | sözleşme |
| tanınmayan ya da modla ilgisiz alan | UNKNOWN_PARAM | sözleşme |
| gerekli alan yok | MISSING_PARAM | sözleşme |
| sayı değil; tam sayı alanında ondalık (`100.5`) | INVALID_VALUE | sözleşme (G*Power ondalık N'yi yarım-yukarı yuvarlar, L-25; biz reddederiz) |
| Bölüm 5 dışı (`alpha ≤ 0`, `d ≤ 0`, `n1 < 2`, `groups < 2`, `df < 1`, `predictors < 1` …) | OUT_OF_RANGE | sözleşme |
| α veya güç `[1e-7, 0.9999999]` dışında | OUT_OF_RANGE | L-01 (mesaj "(1e-07, 1)" der ama üst sınır 0.9999999, dahil) |
| anova f: a-priori `[1e-6, 50]`, diğer modlar `≤ 50` | OUT_OF_RANGE | L-02 |
| multireg f2: a-priori `[1e-6, 50]`, diğer modlar `≤ 50` | OUT_OF_RANGE | L-30 |
| chi2 w: a-priori `≥ 1e-6`; üst sınır yok | OUT_OF_RANGE | L-31 |
| t2 d / t-paired dz: `≤ 20`; a-priori'de ayrıca `> 1e-5` (tam 1e-5 kabul) | OUT_OF_RANGE | L-26, L-32 |
| t2 ratio `[0.01, 100]` | OUT_OF_RANGE | L-27 |
| β/α oranı `[0.01, 100]` | OUT_OF_RANGE | L-15 |
| t-paired N < 3 | OUT_OF_RANGE | L-32 |
| güç < α (eşitlik **kabul**) | INCONSISTENT (field `power`) | L-11 |
| anova: N ≤ k | INCONSISTENT (field `n_total`) | L-05 |
| multireg: N < p + 2 (N = p + 2 **kabul**) | INCONSISTENT (field `n_total`) | L-33 |
| hesap yapılamadı (çözücü yakınsamadı, N > 2³¹−2 vb.) | NO_SOLUTION (çıkış 1) | — |

**Uyarılar (hata değil)**: anova'da a-priori dışı modlarda `N % k ≠ 0` ise hesap **normal yapılır**
(`df2 = N − k`, `λ = f²N`) ve başarılı JSON'a ek alan `"warning": "N grup sayısının katı değil; ortalama grup büyüklüğü kullanıldı"` eklenir (L-05).

## 5. Çıktı biçimi
- Sözleşme Bölüm 4 alanları; sayılar tam double, tam sayı alanları JSON integer.
- `--version` → `{"contract_version":"1.0.0","name":"<takım-adı>","engine":"python <sürüm> + scipy <sürüm>"}`.

## 6. MCP ve ajan (bonus)
- MCP: tek araç `power_analysis`; girdi şeması CLI alan adlarıyla aynı (`test`, `mode` zorunlu); çıktı CLI'nin
  stdout JSON'u ile **aynı metin**; hata JSON'u aynı. MCP motoru doğrudan çağırır (alt süreç değil, aynı fonksiyon).
- Ajan: Türkçe klinik soruyu alır, LLM'e yalnızca **araç seçimi ve parametre çıkarımı** yaptırır, sayıyı daima MCP
  aracından alır. "Orta etki" gibi kategorik ifadeyi sessizce sayıya çevirmez; varsayımı yanıtında açıkça yazar
  ya da sorar. Her araç çağrısı `logs/agent_calls.jsonl`'a sözleşme Bölüm 8 biçiminde bir satır yazılır.

## 7. Kabul kriterleri (Gherkin)

```gherkin
Feature: anova-oneway a-priori örneklem büyüklüğü
  Scenario: Açık vektör
    Given test "anova-oneway" ve mode "a-priori"
    When f=0.25 alpha=0.05 power=0.95 groups=5 verilir
    Then n_total = 305, df1 = 4, df2 = 300 ve actual_power ≈ 0.9521313 (±1e-6)

  Scenario: N grup sayısının katına yukarı yuvarlanır
    When f=0.25 alpha=0.05 power=0.80 groups=3 verilir
    Then n_total = 159 ve n_total % 3 = 0

  Scenario: En küçük N grup başına 2'dir
    When f=10 alpha=0.05 power=0.95 groups=2 verilir
    Then n_total = 4 ve df2 = 2

  Scenario: Güç alfaya eşit olabilir
    When f=0.25 alpha=0.05 power=0.05 groups=3 verilir
    Then n_total = 6 ve actual_power ≈ 0.0622405

  Scenario: Güç alfadan küçük
    When f=0.25 alpha=0.05 power=0.04 groups=3 verilir
    Then code = "INCONSISTENT", field = "power", çıkış kodu 2

  Scenario Outline: G*Power kabul aralığı
    When <alan>=<değer> verilir
    Then code = "OUT_OF_RANGE"
    Examples:
      | alan  | değer      |
      | f     | 50.0001    |
      | alpha | 0.99999995 |
      | alpha | 9.9e-8     |
      | beta_alpha_ratio | 100.01 |

Feature: anova-oneway diğer modlar
  Scenario: N grup sayısının katı değilse uyarıyla hesaplanır
    Given mode "post-hoc", f=0.25 alpha=0.05 n_total=101 groups=5
    Then power ≈ 0.4708495, df2 = 96, ncp = 6.3125 ve "warning" alanı vardır, çıkış kodu 0

  Scenario: N grup sayısından büyük olmalı
    Given mode "post-hoc", n_total=5 groups=5
    Then code = "INCONSISTENT", field = "n_total"

  Scenario: Sensitivity'de güç = alfa ise etki 0
    Given mode "sensitivity", alpha=0.05 power=0.05 n_total=60 groups=3
    Then f = 0 ve ncp = 0

  Scenario: Compromise β = q·α
    Given mode "compromise", f=0.25 beta_alpha_ratio=2 n_total=100 groups=5
    Then alpha ≈ 0.1559352, beta ≈ 0.3118703, power ≈ 0.6881297

Feature: t2-indep eşit olmayan oran
  Scenario: Toplam çift, n1 yarım-yukarı yuvarlanır, n2 kalan
    Given mode "a-priori", tails=2 d=1.0 alpha=0.05 power=0.8 ratio=7
    Then n1 = 9, n2 = 65, n_total = 74 ve actual_power ≈ 0.7921802

  Scenario: Oran 1'de gruplar eşit
    Given tails=2 d=0.5 alpha=0.05 power=0.95 ratio=1
    Then n1 = 105, n2 = 105, n_total = 210

Feature: Sözleşme biçimi
  Scenario: Başarılı çıktı tek satır JSON, tam sayılar integer
    When geçerli bir çağrı yapılır
    Then stdout tek satır JSON'dur, çıkış kodu 0, n_total bir JSON integer'dır

  Scenario: Kabul verisi
    Then oracle/gpower_vectors.jsonl ve tests/public_vectors.jsonl'deki her başarılı vektörde
      tam sayı alanları tam eşleşir, ondalıklar |fark| ≤ 1e-6 ya da göreli ≤ 1e-6
      (G*Power'ın ondalık N'yi yuvarladığı ve sözleşmenin reddettiği vektörler hariç; bkz. Bölüm 4)
    And hata beklenen vektörlerde "error" alanı vardır ve çıkış kodu 0 değildir

Feature: MCP eşdeğerliği
  Scenario: Aynı girdi aynı çıktı
    Given tests/public_vectors.jsonl'deki 25 vektör
    Then CLI stdout metni ile MCP power_analysis metin çıktısı JSON olarak eşittir
```
