# guc-analizi — `gpower-clone`

YZM301 Yazılım Gerçekleme ve Test · **Ödev 5: G\*Power'ı Sök, Kanıtla, Yeniden Yaz** · Mehmet Akif (241478037), bireysel, **K3: `anova-oneway`**

## Yapılan katmanlar

| Katman | Durum | Kanıt |
|---|---|---|
| **Temel: CLI** (85) | ✅ beş aile × beş mod, K3 derinlemesine | `tests/uyum_raporu.md` |
| **Kapı**: a-priori N tam eşleşme ≥ %90 | ✅ **109/112 (%97.3)**, K3'te 50/51 | `tests/uyum_raporu.md` |
| **+15 MCP sunucusu** | ✅ tek araç `power_analysis`, motoru çağıran ince adaptör | `tests/test_mcp_esdegerlik.py` |
| **+10 AI ajanı** | ✅ Türkçe klinik soru → MCP aracı; 10 soruluk set TR + EN; araç çağrı logları; MCP ve GUI token ölçümü | `eval/`, `logs/agent_calls.jsonl` |
| İsteğe bağlı: Sistem 1 | ✅ **Jev yerine** etiket setine kısıtlı LLM; kalibrasyon ve TR/EN karşılaştırması | `eval/sistem1_rapor.md` |

> Bu proje G\*Power **değildir** ve G\*Power olarak sunulmaz. G\*Power'ı değiştirmez ve dağıtmaz. Repoda `GPower.exe`,
> decompile çıktısı veya G\*Power kaynak kodu **yoktur**. Hesap, yayımlanmış yöntemlerden ve gözlenen davranıştan bağımsız
> olarak yeniden yazıldı. Çalıştırılabilir dosyanın `gpower-clone` adını arayüz sözleşmesi zorunlu kılıyor.
>
> G\*Power'ın yazarlarına atıf:
> - Faul, F., Erdfelder, E., Lang, A.-G., & Buchner, A. (2007). G\*Power 3: A flexible statistical power analysis program for the
>   social, behavioral, and biomedical sciences. *Behavior Research Methods, 39*(2), 175–191.
> - Faul, F., Erdfelder, E., Buchner, A., & Lang, A.-G. (2009). Statistical power analyses using G\*Power 3.1: Tests for correlation
>   and regression analyses. *Behavior Research Methods, 41*(4), 1149–1160.

## Hedef sürüm

- **G\*Power 3.1.9.7 (Windows)**, resmi sayfadan (psychologie.hhu.de) indirilen `GPowerWin_3.1.9.7.zip`.
- `GPowerNT.exe` SHA-256: **`c63e6a133eb6372932f810c08cc33dc35a06d1ddb658f897bd6c34a754efc812`**
- Zip SHA-256: `3bb7f1f2478d74ee5ba701ae7f849373cf2b8a11f6b6216c7c6b236db7861199`
- Arayüz sözleşmesi: `CONTRACT.md` **1.0.0**. Sözleşme öğretmenin Classroom'da paylaştığı bağlantıdadır; kopyası bu repoya konmadı.

## Kurulum (tek komut)

Python ≥ 3.12 gerekir. Proje klasöründe:

```powershell
python -m venv .venv; .venv\Scripts\pip install -e ".[test,demo]"
```

Bu komut `gpower-clone`, `gpower-clone-mcp` ve `gpower-clone-ajan` komutlarını `.venv\Scripts` altına kurar. Yalnızca CLI için
`pip install -e .` yeterli (bağımlılıklar: scipy, mcp).

## Çalıştırma

```powershell
.venv\Scripts\gpower-clone --test anova-oneway --mode a-priori --f 0.25 --alpha 0.05 --power 0.95 --groups 5
```

```
{"ncp": 19.0625, "critical_f": 2.40173969632139, "df1": 4, "df2": 300, "n_total": 305, "actual_power": 0.952131327414356}
```

- Geçersiz girdide stdout'a tek satır `{"error": "...", "code": "MISSING_PARAM|UNKNOWN_PARAM|INVALID_VALUE|OUT_OF_RANGE|INCONSISTENT|UNSUPPORTED|NO_SOLUTION", "field": "..."}` yazılır.
  Çıkış kodu geçersiz girdide `2`, iç hatada `1` olur.
- `gpower-clone --version` → `{"contract_version": "1.0.0", "name": "guc-analizi", "engine": "python 3.12.10 + scipy 1.18.1"}`
- MCP sunucusu (stdio): `.venv\Scripts\gpower-clone-mcp`
- Ajan: `.venv\Scripts\gpower-clone-ajan [--json] [--sistem1] "kurgusal klinik soru"`. `.env` dosyasında `OPENROUTER_API_KEY` ve
  `OPENROUTER_MODEL` gerekir (`.env` git'e girmez).

## Demo videosu

**YouTube (1920x1080):** https://youtu.be/f4J_M9iJL5k

**[docs/demo.mp4](docs/demo.mp4)** (54 s). İçinde sürüm bilgisi, K3 a-priori, N grup sayısının katı olmadığında uyarı, r = 7 iken
n1/n2 dağıtımı, geçersiz girdi (çıkış kodu 2), MCP üzerinden ajan ve diferansiyel test özeti var.
Video `tools/demo_video.py` ile üretildi: komutlar **gerçekten çalıştırılıyor**, çıktıları terminal görüntüsü olarak çiziliyor ve
ffmpeg ile videoya çevriliyor. Hiçbir çıktı elle yazılmadı.

## Sonuçlar

| Ne | Sonuç | Rapor |
|---|---|---|
| Kâhin vektörleri (G\*Power 3.1.9.7 arayüzünden, ekran görüntüleriyle) | 241 vektör, 241 PNG | `oracle/gpower_vectors.csv`, `oracle/screenshots/` |
| Diferansiyel test: başarılı vektörlerde tam uyum | 217/221 (%98.2) | `tests/uyum_raporu.md` |
| a-priori N tam eşleşme (kapı) | 109/112 (%97.3); K3 50/51 | 〃 |
| Hata beklenen vektörler (hata + sıfırdan farklı çıkış) | 31/31 | 〃 |
| Sözleşme kararı (G\*Power kabul eder, sözleşme reddeder) | 14/14 doğru reddedildi | 〃 |
| Sözleşmedeki 25 açık vektör | 25/25 | `tests/test_diferansiyel.py` |
| Ölçek testi (statsmodels, 600 vektör) | post-hoc 520/520, a-priori K3 80/80 | `tests/olcek_raporu.md` |
| CLI ile MCP eşdeğerliği | 29/29 vektör aynı çıktı, araç listesi yalnızca `power_analysis` | `tests/test_mcp_esdegerlik.py` |
| Birim testleri | 348 geçti, 4 xfail (aşağıda) | `tests/unit/` |
| Ajan: 10 soru × TR/EN | 20/20 doğru aile, mod, parametre ve G\*Power ile aynı sonuç | `eval/rapor.md` |
| Ajan + Sistem 1 kapısı | 20/20; S10 kapıda durdu (araç çağrısı yok, soru başına 1.0–1.4k token); ortalama 6.6k token, 25 s | `eval/rapor-sistem1.md` |
| Sistem 1 kalibrasyonu (30 soru × 2 dil) | etiket %97; kapıdan geçen kararlar %98; ECE 0.041 | `eval/sistem1_rapor.md` |
| MCP ve GUI yolu | token, süre, doğruluk tablosu | `eval/mcp_vs_gui.md` |

**Uyuşmazlıklar.** Tam uyum dışında kalan 4 vektörün hepsinde N ≈ 10⁹–10¹² (f = 1e-4, f = 1e-6, d = dz = 1e-5).
Bu ölçekte G\*Power'ın kendi dağılım kodu dev serbestlik derecelerinde sayısal hata veriyor: `actual_power` 0.8000796'da kalıyor,
bizim kök ise 0.8000000000. Ayrıntı ve tek tek açıklamalar `tests/uyum_raporu.md` → "Uyuşmazlıklar" bölümünde, gerekçe
LEDGER L-41'de. Bu dört vektör birim testlerinde `xfail` olarak işaretli.

**G\*Power N'yi yuvarlar.** Kütüphaneler (R `pwr`, statsmodels) gerekli N'yi kesirli bir kök olarak verir. G\*Power ise aynı kökü (Brent)
bulduktan sonra yukarı yuvarlar. Tek yönlü ANOVA'da yuvarlama **grup sayısının katına** yapılır: `N = ceil(N*/k)·k` (LEDGER L-10).
Diğer ailelerde önce 10 ondalığa yuvarlanır, sonra `ceil` uygulanır (L-12). t2-indep'te ise `n1 = round_half_up(N/(r+1))`,
`n2 = ceil(N − n1)` (L-22). Ölçek testinde 80 K3 a-priori vektörünün 58'inde saf `ceil(N)` G\*Power'ın asla vermeyeceği bir N üretiyor
(örnek: f = 0.588, k = 8 → statsmodels 72.34 → saf 73, G\*Power 80). Bizim CLI 80/80 G\*Power kuralını izliyor.

## Belirsizlik kararları

Sözleşme arayüzü tanımlar, davranışı tanımlamaz. Davranışı G\*Power'dan çıkardık; G\*Power'ın da sözleşmenin de bir şey söylemediği
yerlerde aşağıdaki kararları verdik. Her kararın testi var.

| Durum | G\*Power | Kararımız | Neden |
|---|---|---|---|
| Tam sayı alanında ondalık (`--n_total 100.5`) | yarım-yukarı yuvarlar (L-25) | `INVALID_VALUE` | sözleşme: tam sayı alanı tam sayıdır |
| Tam sayı alanında `100.0` | 100 | kabul (100) | değer tam sayı, yazım biçimi önemsiz |
| `d ≤ 0`, `f = 0`, `n < 2` | kabul eder (işaretli ya da sıfır sonuç) | `OUT_OF_RANGE` | sözleşme Bölüm 5 |
| ANOVA'da N % k ≠ 0 (a-priori dışı) | uyarı diyaloğu + sonuç (L-05) | sonuç + `"warning"` alanı, çıkış 0 | G\*Power hesabı yapıyor; hata değil |
| α / güç sınırı | kod [1e-7, 0.9999999], mesaj "(1e-07, 1)" der (L-01) | kod sınırı | mesaj yanıltıcı, karşılaştırma kodu esas |
| Çoklu regresyonda N = p + 2 | mesaj reddeder gibi der, kod kabul eder (L-33) | kabul | kod esas |
| a-priori t2/t-paired `d = 1e-5` (tam) | kabul, `< 1e-5` ret (L-26) | aynı | sınır vektörüyle doğrulandı |
| a-priori'de çok büyük N (10¹² gibi) | sonuç verir | sonuç verir, üst sınır yok | G\*Power da vermiyor |
| criterion'da α kökü yok | — | `NO_SOLUTION`, çıkış 1 | hesap yapılamadı |
| sensitivity'de λ > 10¹² | çok yavaş | `NO_SOLUTION`, çıkış 1 | 14 s'lik aramayı keser; G\*Power'da da anlamsız |
| Ondalık virgül (`0,05`) | sistem diline bağlı | `INVALID_VALUE` | sözleşme: ayırıcı her zaman nokta |
| Çıktı hassasiyeti | ekranda 7 ondalık | tam double | sözleşme Bölüm 6 toleransı 1e-6; yuvarlama bilgi kaybı |

## MCP araç şeması

Tek araç: **`power_analysis`**. Aracın girdisi CLI bayraklarıyla birebir aynı JSON nesnesi; çıktısı da CLI'nin stdout'undaki JSON'un aynısı
(aynı motor: `src/gpower_clone/engine/core.py::run`). MCP katmanında hesap ya da doğrulama yok.

| Girdi alanı | Tür | Açıklama |
|---|---|---|
| `test` | string, zorunlu | `t2-indep`, `t-paired`, `anova-oneway`, `chi2-contingency`, `multireg-r2` |
| `mode` | string, zorunlu | `a-priori`, `post-hoc`, `compromise`, `criterion`, `sensitivity` |
| `tails` | integer | 1 ya da 2 (yalnızca t testleri) |
| `alpha`, `power` | number | 0–1 |
| `beta_alpha_ratio` | number | yalnızca compromise |
| `d`, `dz`, `f`, `w`, `f2` | number | ailenin etki büyüklüğü |
| `ratio` | number | t2-indep a-priori, N2/N1 |
| `n1`, `n2`, `n_total` | integer | örneklem (t-paired'de `n_total` = çift sayısı) |
| `groups`, `df`, `predictors` | integer | ANOVA grup sayısı, χ² serbestlik derecesi, regresyon yordayıcı sayısı |

| Çıktı alanı | Ne zaman |
|---|---|
| `ncp`, `critical_t` / `critical_f` / `critical_chi2`, `df` / `df1` / `df2` | her başarılı sonuçta (aileye göre) |
| `n_total`, `n1`, `n2`, `actual_power` | a-priori |
| `power` | post-hoc, compromise |
| `alpha`, `beta` | criterion (`alpha`), compromise (`alpha`, `beta`) |
| `d` / `dz` / `f` / `w` / `f2` | sensitivity |
| `warning` | ANOVA'da N % k ≠ 0 |
| `error`, `code`, `field` | geçersiz girdi ya da hesap yapılamadığında (araç sonucu `isError`) |

Modlara göre hangi alanların zorunlu olduğu sözleşme Bölüm 4'teki tablolarla aynı; modla ilgisiz alan `UNKNOWN_PARAM` verir.

## AI ajanı

- **Akış.** Soru → LLM (OpenRouter, `qwen/qwen3.7-flash`) yalnızca test, mod ve parametreleri seçer → MCP istemcisi `gpower-clone-mcp`
  alt sürecindeki `power_analysis` aracını çağırır → yanıt. **Ajan hesap yapmaz**; sayılar daima motordan gelir.
  Her araç çağrısı `logs/agent_calls.jsonl`'a (`ts, question, tool_input, tool_output, tokens_in, tokens_out`) yazılır.
- **Değerlendirme seti.** `eval/sorular.jsonl`: 10 kurgusal klinik senaryo, Türkçe ve İngilizce. Her biri için beklenen aile, mod ve
  parametreler var; beklenen N ve güç değerleri G\*Power'dan alındı (`oracle/inputs/40-ajan.jsonl` → kâhin `ajan/Sxx`).
  S08 kategorik bir "orta etki" sorusu: ajanın varsayımı (f = 0.25) açıkça yazması bekleniyor. S10 Mann-Whitney sorusu: desteklenmiyor,
  hesap yapılmamalı.
- **Sonuç** (`eval/rapor.md`): 20/20. Ortalama 5.7k token ve 18 s. Aynı modelin S10-en'de koşudan koşuya farklı davrandığı
  (bir kez 65 536 token'lık kaçak üretim, bir kez t testine kayma) `HALLUCINATIONS.md` H-10'da anlatılıyor; ilk koşu `eval/ilk-kosu/`'da duruyor.
- **MCP ve GUI** (`eval/mcp_vs_gui.md`). MCP yolu uçtan uca ölçüldü. GUI yolunda G\*Power sonuç ekranı ve soru görsel modele gönderildi
  ve ekran başına token ölçüldü (qwen 439, llama-4-scout 1017 token). Ekranlar her iki modelde de 9/9 doğru okundu. 9–10 adımlık bir
  ekran ajanının maliyeti bu ölçümden **türetildi** (uçtan uca bir GUI ajanı çalıştırılmadı). Sonuç: geçmişsiz alt sınırda GUI daha az
  token harcıyor (4.5k ve 5.8k), geçmişli döngüde 3.6 kat daha fazla. MCP'nin asıl kazancı token değil, belirlenimcilik: sayı motordan
  ve şemalı JSON olarak geliyor.
- **Sistem 1 (isteğe bağlı).** Jev erişimimiz olmadığı için ödevin izin verdiği yolu izledik: `src/gpower_clone/sistem1.py` yedi etikete
  (`t2-indep, t-paired, anova-oneway, chi2-contingency, multireg-r2, ambiguous, unsupported`) **kısıtlı bir LLM** (qwen3.7-flash).
  Sayı üretmez; set dışı yanıt `ambiguous` sayılır. Güven < 0.75 ise ya da etiket `ambiguous`/`unsupported` ise karar araştırmacıya
  bırakılır ve araç çağrılmaz (`--sistem1`). Güven, modelin **kendi bildirdiği** olasılık (logprob değil).
  Kalibrasyon (`eval/sistem1_rapor.md`, 60 karar): "0.95 ve üstü" dediği 57 kararın 56'sı (%98) doğru. Yanlış iki karar var.
  Birincisi C17-en: belirsiz anket sorusuna 0.95 ile `unsupported` dedi. Karar yine araştırmacıya bırakıldığı için zararsız.
  İkincisi C15-tr, tek zararlı hata: "İki grubu karşılaştırmak istiyoruz, kaç kişi lazım?" sorusuna 0.80 ile `t2-indep` dedi ve
  kapıdan geçti. Aynı sorunun İngilizcesi doğru biçimde `ambiguous` çıktı. ECE Türkçede 0.066, İngilizcede 0.016; model Türkçede biraz
  daha aşırı güvenli. Eşik 0.85 olsaydı bu hata da yakalanırdı (ölçülen veride başka hiçbir doğru karar 0.85'in altında değil).

## REA ve kanıt

- `LEDGER.md`: 40 kanıt satırı. Dağılım: **30 [REA]** (fonksiyon adresi, dize referansı, sabit), 2 [DOK], 4 [AJAN], 4 [GUI]. Her satırda
  adres ve doğrulayan kâhin vektörünün kimliği var. Puan yalnızca [REA] satırlarına.
- Araçlar: REA 7.2.0 (`rea decompile-all --provider ghidra`), Ghidra 12.2 + Temurin JDK 25, taşınabilir Node 24.24.0.
- **"REA araçları ve Ghidra sağlayıcısı bu oturumda kullanılabilir mi?"** kontrolü:
  - `rea doctor --client claude_code --provider ghidra --skill` → **`healthy: true`** (Node 24.24.0, Ghidra 12.2 headless, Claude Code
    kaydı uyumlu, skill sürüm 64). Tam çıktı: [docs/rea-doctor.txt](docs/rea-doctor.txt). Kullanıcı yolları maskelendi.
    `environment_healthy: false` yalnızca kurulmamış diğer sağlayıcılardan (IDA, JADX, Hopper) geliyor.
  - Claude Code oturumunda sorunun ekran görüntüsü: [docs/rea-kontrol.png](docs/rea-kontrol.png). Yeni oturumda `rea` MCP araçları
    (`open_binary`, `procedure_pseudo_code`, `decompile_all`, `xrefs` …) ve `reverse-engineer-anything` skill'i yüklü görünüyor.
    Ajan Ghidra'yı "yapılandırılmış ama çalıştığı gözlemlenmedi" diye niteliyor. Çalıştığının kanıtı yukarıdaki `rea doctor` çıktısı
    (Ghidra 12.2 headless sağlıklı) ve bu ödevde GPowerNT.exe üzerinde gerçekten yapılan `rea decompile-all --provider ghidra`
    (8064 fonksiyon; LEDGER'daki bütün [REA] adresleri bu çıktıdan).
- Temiz oda: inceleme (oturum 1) ve yazım (oturum 2) ayrı ajan oturumları. İlk istemler `prompts/` altında. Yazım oturumu LEDGER'ı,
  decompile çıktısını ve `tools/`'u görmedi; transkriptinde bu dosyalara hiç erişim yok.
- `HALLUCINATIONS.md`: 11 madde (ne iddia edildi, gerçek ne, nasıl fark edildi, hangi test yakalıyor).
- `AGENT_COST.md`: hangi ajan, ölçülmüş token ve maliyet, iterasyonlar, neyi farklı yapardık.

## Neden Python

Önceki ödevler JS/Node ile yazıldı; bu ödevde **bilinçli olarak Python 3.12 + scipy** seçildi. Sözleşme dili serbest bırakıyor ve ödev
dağılım fonksiyonları için scipy'ye açıkça izin veriyor. Merkezsiz F, t ve χ² dağılımlarının ve kantillerinin uç kuyruklarda doğru
olması işin özü. Bunları JS'de sıfırdan yazmak, sınanması gereken ikinci bir sayısal kod tabanı demekti. Ölçek referansı statsmodels
ve resmi MCP SDK'sı da Python'da hazırdı.

## Repo haritası

```
SPEC.md              temiz oda spesifikasyonu (Gherkin kabul senaryolarıyla)
LEDGER.md            kanıt defteri ([REA]/[DOK]/[AJAN]/[GUI])
HALLUCINATIONS.md    ajanın yanlış çıkardıkları
AGENT_COST.md        ajan maliyet ve süreç günlüğü
prompts/             iki oturumun ilk istemleri
oracle/              kâhin: inputs/*.jsonl, gpower_vectors.{jsonl,csv}, screenshots/*.png (G*Power ekranları)
src/gpower_clone/    engine/ (tek motor), cli.py, mcp_server.py, agent.py, sistem1.py
tests/               diferansiyel.py + uyum_raporu.md, olcek.py + olcek_raporu.md, test_*.py, unit/
eval/                ajan değerlendirmesi, Sistem 1 kalibrasyonu, MCP ve GUI karşılaştırması
logs/                agent_calls.jsonl
tools/               G*Power arayüz sürücüsü (gpgui.py), kâhin toplayıcı, vektör üreticileri, demo videosu
docs/                demo.mp4, rea-doctor.txt
```

Testleri çalıştırmak için: `.venv\Scripts\python -m pytest` (birim), `.venv\Scripts\python tests\diferansiyel.py` (uyum raporu),
`.venv\Scripts\python -m pytest tests\test_diferansiyel.py tests\test_mcp_esdegerlik.py`, `.venv\Scripts\python tests\olcek.py`.
Kâhini yeniden toplamak için Windows'ta G\*Power 3.1.9.7 kurulu olmalı: `python tools\oracle_run.py oracle\inputs\<dosya>.jsonl --shots`.

## Yapay zekâ kullanım beyanı

Bu ödevde yapay zekâ yoğun biçimde ve ödevin istediği şekilde kullanıldı:

- **Claude Code (Claude Opus 5.5)**, inceleme oturumu: Classroom'daki ödev metnini okuma, G\*Power'ı kurma, REA/Ghidra ile sökme, G\*Power
  arayüzünü süren kâhin düzeneğini yazma, `SPEC.md`, `LEDGER.md`, test düzenekleri, değerlendirme betikleri ve dokümanlar.
- **Claude Code alt ajanı (Claude Opus 5.5)**, temiz oda yazım oturumu: yalnızca `SPEC.md` ve sözleşmeden motor, CLI, MCP sunucusu,
  ajan ve birim testleri.
- **OpenRouter üzerinden qwen/qwen3.7-flash**: AI ajanı ve Sistem 1. **meta-llama/llama-4-scout**: GUI yolu ekran okuma ölçümü.
- Kararları ben verdim (bireysel çalışma, K3, kapsam, kurulumlar, REA kaydı). Ajanın her iddiası test ya da kâhin vektörüyle sınandı;
  sınanamayanlar `[AJAN]` etiketiyle işaretlendi. Ajanın yanlışları `HALLUCINATIONS.md`'de.
- Ajan sorularındaki bütün klinik senaryolar **kurgusal**; gerçek hasta verisi kullanılmadı. API anahtarı `.env`'de, repoda yok.
