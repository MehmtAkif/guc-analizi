# LEDGER.md — Kanıt defteri

Hedef: **G*Power 3.1.9.7 (Windows)**, resmi sayfadan indirilen `GPowerWin_3.1.9.7.zip` içindeki
`GPowerNT.exe` — SHA-256 `c63e6a133eb6372932f810c08cc33dc35a06d1ddb658f897bd6c34a754efc812`
(zip SHA-256 `3bb7f1f2478d74ee5ba701ae7f849373cf2b8a11f6b6216c7c6b236db7861199`). PE32 x86, MFC 14.0 (C++).

Araçlar: REA 7.2.0 (`rea decompile-all --provider ghidra`), Ghidra 12.2 + Temurin JDK 25, sanal tablo ve
sabitler için küçük bir PE okuyucu, G*Power arayüzünü Win32 mesajlarıyla süren kâhin (`tools/gpgui.py`).
Adresler Ghidra'nın varsayılan görüntü tabanına (0x400000) göredir. Decompile çıktısı repoda **yoktur**;
aşağıdaki alıntılar tek satırlık özet/sabittir.

Etiketler: **[REA]** binary'den kanıt (fonksiyon adresi / dize referansı / sabit) · **[DOK]** kılavuz ya da
makale · **[AJAN]** ajan çıkarımı, kanıtı yok → diferansiyel testle sınandı · **[GUI]** arayüz gözlemi
(kâhin vektörü; `oracle/gpower_vectors.jsonl` kimliğiyle).

## A. Haritalama (sınıf ve sanal tablo)

| # | Etiket | Bulgu | Kanıt |
|---|---|---|---|
| L-00a | [REA] | "ANOVA: Fixed effects, omnibus, one-way" sınıfının ad fonksiyonu `FUN_004ba550`; sanal tablosu `0x5c8538` (RTTI COL işaretçisi `0x5c8534`), ad yuvası +0x78. | `builtin_strncpy(…,"ANOVA: Fixed effects, omnibus, one-way",0x27)` @0x4ba550; işaretçi @0x5c85b0 |
| L-00b | [REA] | Diğer sınıfların sanal tabloları: t2-indep `0x5ca40c` (ad `0x4d9a00`), t-paired `0x5cac60` (`0x4dcf10`), χ² olumsallık `0x5c6b14` (`0x498990`), çoklu regresyon R² `0x5c8b60` (`0x4c1460`). Beş tablo aynı taban sınıftan türer: yuva +0x48 (a-priori sürücü `0x496aa0`), +0x28 sensitivity `0x496670`, +0x38 criterion `0x4960b0`, +0x40 compromise `0x496570` hepsinde ortak. | `python pe.py vt <tablo>` karşılaştırması |
| L-00c | [REA] | ANOVA giriş/doğrulama işleyicisi `FUN_004ba6b0` (yuva +0xc8): mod numarasına göre switch → 0 a-priori, 1 sensitivity, 2 post-hoc, 3 criterion, 4 compromise. | switch dalları ve çağırdıkları yuvalar |

## B. anova-oneway (K3) — hesap

| # | Etiket | Bulgu | Kanıt |
|---|---|---|---|
| L-03 | [REA] | Merkezsizlik `λ = f² · N`: yuva +0x50 `FUN_004ba340` = `FUN_00572840(f) * N`; `FUN_00572840(x) = x*x`. | @0x4ba340, @0x572840 |
| L-04 | [REA] | `df1 = k − 1`, `df2 = N − k` ve **N süreklidir** (double): yuva +0x120 `FUN_004b9e40`: `df1 = k − 1.0; df2 = N − k`; +0x130 `FUN_004ba660` k'yi yazar ve `df1 = k − 1`. | @0x4b9e40, @0x4ba660 |
| L-04b | [DOK] | Tek yönlü ANOVA güç analizi merkezsiz F ile, λ = f²N (Faul vd. 2007, Cohen 1988). | G*Power kılavuzu, "ANOVA: Fixed effects, omnibus" |
| L-05 | [REA] | N grup sayısının katı değilse **hata değil uyarı**: `FUN_00488970`: `if (N % k == 0) ok; else "The total sample size (…) is not a multiple of … based on the average group size."`; işleyici bu durumda −2 döner ama sonucu yazmıştır. N ≤ k ise hata: `FUN_00488800`: `if (k < N) ok; else "Sample size must be greater than the number of groups ("`. | @0x488970 (dize @0x5c6435), @0x488800; [GUI] `anova-oneway/post-hoc/41` (N=101,k=5 → df2=96, güç 0.4708495 + uyarı), `…/post-hoc/44` (N=5,k=5 → hata) |
| L-06 | [REA] | A-priori sürücü `FUN_00496aa0`: sürekli N için kök bulur, sonra yuva +0x74 ile yuvarlar, alt sınırın altındaysa alt sınıra çeker, son olarak gücü (+0x30) yeniden hesaplar (`actual_power`). | @0x496aa0 |
| L-07 | [REA] | Kök bulucu `FUN_004f9bb0` Brent yöntemi: ters ikinci derece/sekant adımı + ikiye bölme, makine epsilonu `1.1102230246251565e-16`, çağrıda tolerans `1e-10` (`0x3ddb7cdfd9d7bdbb`) ve en çok **300** iterasyon (a-priori, criterion) / **100** (sensitivity, compromise). Aralığın iki ucu aynı işaretliyse durum=1, sonuç 0 döner. | @0x4f9bb0; çağrılar @0x496aa0, @0x4960b0, @0x496670, @0x496570 |
| L-08 | [REA] | Aralık bulucu `FUN_004962d0(lo, hi)`: `g(hi) < 0` ise `hi ← hi·1.6` ile genişletir (lo ← eski hi); `g(hi) ≥ 0` ise orta noktaya iner (`(a+lo)/2 − lo` ile hızla daralan tuhaf bir adım); alt uç `lo`'nun altına inerse `lo`'ya kırpılır. | @0x4962d0 (sabit 1.6) |
| L-08b | [REA] | ANOVA başlangıç aralığı `[k+1, k+100]`: yuva +0x64 `FUN_004bae20`. | @0x4bae20 |
| L-09 | [REA] | En küçük N = **2k**: kök yoksa (sonuç 0) ya da alt sınırın altındaysa N = alt sınır (k+1), yuvarlanınca `ceil((k+1)/k)·k = 2k`. | @0x496aa0 karşılaştırma dalı; [GUI] `anova-oneway/a-priori/19` (f=10,k=2 → N=4), `…/18` (f=5,k=3 → 6), `…/25` (güç=α → 6) |
| L-10 | [REA] | **ANOVA yuvarlaması**: yuva +0x74 `FUN_004badb0`: `N = ceil(N / k) * k` — grup sayısının katına yukarı. Taban sınıfın 10-ondalık koruması (L-12) burada **kullanılmaz**. | @0x4badb0; [GUI] 40 a-priori vektörün hepsinde `n_total % k = 0` (159, 180, 207, 969, 2996 …) |
| L-11 | [REA] | Güç = α **kabul**, güç < α ret: `FUN_004880e0`: `if (alpha <= power) ok; else "Power must be greater than or equal to alpha."`. | @0x4880e0 (dize @0x5c6220); [GUI] `anova-oneway/a-priori/25` (0.05=0.05 → N=6), `…/26` (0.04 → hata) |
| L-11b | [DOK] | Kılavuz `power ≥ α` koşulunu açıkça yazmaz; sözleşme örnek hata metni "Power, alpha değerinden büyük olmalı" der (eşitliği dışlar gibi). Biz binary'ye uyduk. | CONTRACT.md 2.4 |
| L-13 | [REA] | Criterion: `FUN_004960b0` α'yı çözer; amaç `FUN_00496730`: `power(f, α, N) − hedef`. Aralık `FUN_00496bc0`: `g(0.5)` işaretine göre `[0.5,0.75]` yukarı ya da `[0.25,0.5]` aşağı, alt uç `1e-99`'a kadar. | @0x4960b0, @0x496730, @0x496bc0 |
| L-14 | [GUI] | Criterion uç değeri: f=0.25, güç=0.999999, N=10, k=5 → α=0.9999986. | `anova-oneway/criterion/91` |
| L-15 | [REA] | Compromise amaç fonksiyonu `FUN_00496770`: `1 − (1 − power(α)) / (α · q)` = 0 → β = q·α. β/α aralığı `[0.01, 100]`: `FUN_004873e0(q, 0.01, 100)` (sabitler `0x3f847ae147ae147b`, `0x4059000000000000`). | @0x496770, işleyici @0x4ba6b0 dal 4; [GUI] `sinir/…/compromise/9,10` kabul, `…/11` (100.01) ret |
| L-16 | [REA] | Sensitivity: `FUN_00496670` etkiyi çözer (amaç `FUN_004967f0`: `power(es) − hedef`), aralık +0x68 `FUN_004bae00` = `[1e-6, 0.3]`; χ² sınıfında `FUN_00499130` = `[1e-6, 0.5]`. | @0x496670, @0x4967f0, @0x4bae00, @0x499130 |
| L-17 | [GUI] | Sensitivity'de güç = α → etki **0**, ncp 0 (kök yok dalı, L-07). | `anova-oneway/sensitivity/73` |

## C. anova-oneway — girdi aralıkları

| # | Etiket | Bulgu | Kanıt |
|---|---|---|---|
| L-01 | [REA] | α ve güç kabul aralığı **[1e-7, 0.9999999]** (dahil): `FUN_00487530` / `FUN_00488110`: `if (1e-07 <= x && x <= 0.9999999)`. Mesaj `setprecision(6)` ile basıldığından **"(1e-07, 1)"** görünür — mesaj gerçek sınırı yanlış gösterir. | @0x487530 (dize @0x5c6100), @0x488110 (@0x5c60d8), sabit `0x3fefffffca501acb`; [GUI] `sinir/anova-oneway/post-hoc/0` (0.9999999 kabul), `…/1` (0.99999995 ret), `…/2` (1e-7 kabul), `…/3` (9.9e-8 ret) |
| L-02 | [REA] | f aralığı a-priori **[1e-6, 50]**, diğer modlarda **[0, 50]**: işleyicide `FUN_00487b70(…, f, 1e-6, 50)` (dal 0) ve `(…, f, 0, 50)` (dal 2–4). | @0x4ba6b0, sabitler `0x3eb0c6f7a0b5ed8d`, `0x4049000000000000`; [GUI] `sinir/…/post-hoc/4,5`, `sinir/…/a-priori/6,7`, `anova-oneway/post-hoc/89` (f=0 kabul) |
| L-18 | [REA] | Grup sayısı ≥ 2: `FUN_00487cb0`: `if (k < 2) "There must be at least 2 groups."`. | @0x487cb0 (dize @0x5c6594); [GUI] `anova-oneway/a-priori/81,82,86` |
| L-25 | [GUI] | Tam sayı alanına ondalık yazılırsa G*Power **yarım-yukarı yuvarlar**: N=100.5 → 101, N=100.4 → 100, k=2.5 → 3, k=2.4 → 2; harf (`abc`) → 0 sayılır. (Ayrıştırıcı `FUN_0048ab70` → `FUN_0048b8d0`; yuvarlama satırı decompile'da net ayrışmadı, bu yüzden [GUI].) | `anova-oneway/post-hoc/88`, `sinir/…/post-hoc/13`, `anova-oneway/a-priori/83`, `sinir/…/a-priori/12`, `anova-oneway/a-priori/86` |

## D. Diğer aileler

| # | Etiket | Bulgu | Kanıt |
|---|---|---|---|
| L-12 | [REA] | Taban yuvarlama (t-paired, χ², çoklu regresyon) yuva +0x74 `FUN_00496a20`: `ceil( floor(N·1e10 + 0.5) / 1e10 )` — önce 10 ondalığa yuvarla, sonra yukarı (159.00000000001 gibi bir kayan nokta artığını 160'a değil 159'a yuvarlar). | @0x496a20 |
| L-20 | [REA] | t2-indep a-priori amacı `FUN_004bde70`: toplam N'den **sürekli** `n1 = N/(r+1)`, `n2 = N − n1`. Başlangıç aralığı `FUN_004ac4c0` = `[3, 100]`. | @0x4bde70, @0x4ac4c0 |
| L-21 | [REA] | t2-indep toplam N **çift sayıya** yuvarlanır: yuva +0x74 `FUN_004d64c0` = `2 · FUN_00496a20(N/2)`. | @0x4d64c0; [GUI] tüm t2-indep a-priori vektörlerinde `n_total` çift (74, 114, 132, 172, 626, 1230 …) |
| L-22 | [REA] | n1/n2 dağıtımı (işleyici `FUN_004d9ba0` dal 0): `n1 = FUN_005727d0(N/(r+1), 0)` = `floor(x + 0.5)` (yarım-yukarı), `n2 = ceil(N − n1)`; `|r−1| < 1e-8` ve `|n1−n2| > 1e-8` ise küçük olan +1. Güç tam sayı n1,n2 ile yeniden hesaplanır. | @0x4d9ba0, @0x5727d0 |
| L-23 | [GUI] | Sonuç: eşit olmayan oranda `actual_power` hedefin **altında** kalabilir — d=1, r=7, güç 0.80 → n1=9, n2=65, actual 0.7921802. Kılavuz bunu yazmaz. | `t2-indep/a-priori/12` |
| L-24 | [AJAN] → [REA] | İlk hipotez "n1 = ceil(n1_sürekli), n2 = ceil(r·n1_sürekli)" idi; L-23 verisi çelişti (r=7'de 9/65 ≠ 9/63), binary L-22'yi gösterdi. Bkz. HALLUCINATIONS.md H-2. | — |
| L-26 | [REA] | t2-indep d: `|d| ≤ 20`; a-priori'de ayrıca `|d| > 1e-5` (tam 1e-5 **kabul**, sınır dışlayıcı): yuva +0x104 `FUN_004d9260`. Negatif d kabul edilir; `ncp` ve `critical_t` d'nin işaretini alır. | @0x4d9260 (dize @0x5cb24c), sabitler ±20 (`0xc034…`, `0x4034…`); [GUI] `sinir/t2-indep/post-hoc/28,29`, `sinir/t2-indep/a-priori/24,25`, `t2-indep/post-hoc/20` |
| L-27 | [REA] | Oran aralığı `[0.01, 100]`: `FUN_00487300(r, 0.01)` → `0.01 ≤ r ≤ 1/0.01`. | @0x487300 (dize @0x5c679c); [GUI] `sinir/t2-indep/a-priori/20–23` |
| L-28 | [REA] | t2-indep post-hoc: `n1 ≥ 1`, `n2 ≥ 1` (`FUN_00488700(n,1)`) ve `n1+n2 ∈ [3, 2147483646]` (`FUN_00488a10`). G*Power n1=1'i kabul eder (sözleşme ≥2 der). | @0x488700, @0x488a10; [GUI] `t2-indep/post-hoc/21` (n1=1 kabul) |
| L-30 | [REA] | Çoklu regresyon: `df1 = p`, `df2 = N − p − 1`, aralık `[p+2, p+100]` (`FUN_004c1bf0`); f² a-priori `[1e-6, 50]`, diğer modlar `[0, 50]` (`FUN_004c0db0`). | @0x4c1bf0, @0x4c0db0; [GUI] `sinir/multireg-r2/post-hoc/52,53` |
| L-31 | [REA] | χ² olumsallık: aralık `[1, 100]` (`FUN_00499150`); w a-priori `≥ 1e-6`, diğer modlar `≥ 0`, **üst sınır yok** (`FUN_004982a0` yalnızca alt sınır çağırır); df ≥ 1 ("Degrees of Freedom must be greater or equal one."). | @0x499150, @0x4982a0 (dize @0x5c615c); [GUI] `sinir/chi2-contingency/post-hoc/45` (w=100.1 kabul), `…/a-priori/46` |
| L-32 | [REA] | t-paired: N ∈ `[3, 2147483646]` (`FUN_00488a10(N,3,…)`), aralık `[2, 100]` (`FUN_0049a210`); dz `|dz| ≤ 20`, a-priori `> 1e-5` (`FUN_004db990`). | @0x4dc2a0, @0x49a210, @0x4db990; [GUI] `t-paired/post-hoc/32,33` (N=2,1 ret), `sinir/t-paired/post-hoc/36,40` |
| L-33 | [REA] | Çoklu regresyon N alt sınırı: `FUN_00488840`: `if (N < p + 2) hata` → **N = p+2 kabul** (df2=1); ama mesaj "Sample size must be greater than the number of predictors (p) + 2." der — mesaj ile kod çelişir. | @0x488840 (dize @0x5c6300); [GUI] `sinir/multireg-r2/post-hoc/49` (N=7,p=5 kabul), `…/50` (N=6 ret) |

## E. Ajan çıkarımları (kanıtsız; diferansiyel testle sınanır)

| # | Etiket | İddia | Sınama |
|---|---|---|---|
| L-40 | [AJAN] | G*Power'ın merkezsiz F/t/χ² dağılımları ile scipy.stats (Boost) sonuçları 7. basamağa kadar aynıdır. | `tests/test_diferansiyel.py`; 44 post-hoc vektörde 1e-6 içinde (ondalık-N yuvarlaması olan 2 vektör hariç) |
| L-41 | [AJAN] | Çok küçük etkilerde (f=1e-4, N≈9.6·10⁸) `actual_power` 0.7999999 < 0.80 çıkması, Brent'in sürekli kökü ile G*Power'ın dağılım kodunun dev df2'deki sayısal hatasından kaynaklanır; tam sayı aramasında görülmez. | `anova-oneway/a-priori/85`; bizim motorla fark raporda |
| L-42 | [AJAN] | `FUN_004962d0`'daki `(a+lo)/2 − lo` adımı bir kodlama hatasıdır ama sonucu etkilemez (Brent yine işaret değişimini bulur). | Kâhin vektörlerinde N tam eşleşmesi |
