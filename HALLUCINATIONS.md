# HALLUCINATIONS.md — Ajanın yanlış çıkardıkları

Bu projede iki ajan oturumu çalıştı (ayrıntı: `AGENT_COST.md`, `prompts/`):

- **Oturum 1 (inceleme)**: binary'yi söken, G*Power'ı arayüzden süren ve `SPEC.md` / `LEDGER.md`'yi yazan oturum.
- **Oturum 2 (temiz oda yazımı)**: yalnızca `SPEC.md` ve sözleşmeyi görerek motoru, CLI'yi, MCP'yi ve ajanı yazan oturum.

Her madde aynı biçimde: **ne iddia edildi → gerçek ne → nasıl fark edildi → hangi test yakalıyor**.
"Yakalayan test" sütunundaki her test bugün yeşil. Yani yanlış iddia düzeltildi ve geri gelirse test kırmızıya döner.

| # | Oturum | Kısa ad | Yakalayan test |
|---|---|---|---|
| H-1 | 1 | Uyarı diyaloğu "hata" sanıldı | `tests/diferansiyel.py` → `anova-oneway/post-hoc/41`; `tests/unit/test_gherkin.py` (uyarı senaryosu) |
| H-2 | 1 | t2'de n1/n2 "ikisi de ceil" sanıldı | `t2-indep/a-priori/12` (r=7 → 9/65) |
| H-3 | 1 | α/güç üst sınırı mesajdan "1" okundu | `sinir/anova-oneway/post-hoc/0` ve `/1` |
| H-4 | 1 | Çoklu regresyonda N = p+2 reddedilir sanıldı | `sinir/multireg-r2/post-hoc/49` ve `/50` |
| H-5 | 1 | statsmodels `FTestPower` G*Power'ın λ'sını verir sanıldı | `tests/olcek.py` (multireg 0/80 → 80/80) |
| H-6 | 1 | "statsmodels her zaman bir sayı döndürür" | `tests/olcek.py` (t testleri 511/520 → 520/520) |
| H-7 | 2 | scipy `nctdtr` her yerde güvenilir sanıldı | `tests/unit/test_vectors.py` (iki kuyruklu, büyük δ) |
| H-8 | 2 | Sensitivity sonucu ajan tarafından ters yorumlandı | `logs/agent_calls.jsonl` 3. satır + `eval/rapor.md` S09 |
| H-9 | 1+2 | Test düzenekleri "sözleşme kararını" uyuşmazlık saydı | `tests/uyum_raporu.md` "Sözleşme kararları" tablosu |
| H-10 | LLM ajanı | Desteklenmeyen testte kaçak akıl yürütme ve t testine kayma | `tests/unit/test_agent_offline.py::test_bos_ve_kesik_yanit_algilanir`; `eval/sistem1_rapor.md` |
| H-11 | 1 | Değerlendirme puanlayıcısı doğru bir reddi "yanlış" saydı | `eval/degerlendir.py --yeniden-puanla` (S10-en) |

---

## H-1 · G*Power'ın uyarı diyaloğu "hata" sanıldı (Oturum 1)

- **İddia.** K3 post-hoc vektörlerinde N grup sayısının katı olmadığında (ör. N=101, k=5) G*Power bir diyalog açıyor.
  Kâhin düzeneği bunu "hata" diye kaydetti. Oturum 1 de ilk taslakta "N % k ≠ 0 → INCONSISTENT" kuralını yazdı.
- **Gerçek.** Bu bir **uyarı**. G*Power hesabı yine yapar (df2 = N − k, λ = f²N) ve diyalog kapandıktan sonra çıktı
  alanları doludur. Binary'de `FUN_00488970` mesajı basar, ancak işleyici sonucu yazdıktan *sonra* −2 döner (LEDGER L-05).
- **Nasıl fark edildi.** Kâhinin ekran görüntülerinde diyalog kapandıktan sonra "Output Parameters" alanlarının
  dolu olduğu görüldü. Bunun üzerine düzenek (`tools/gpgui.py`) diyaloğu kapatıp sonucu okuyacak şekilde değiştirildi ve K3 vektörleri yeniden çekildi.
  Decompile'da mesaj fonksiyonunun dönüş değeri izlenince durum doğrulandı.
- **Yakalayan test.** `anova-oneway/post-hoc/41` (N=101, k=5 → güç 0.4708495 + `warning`) diferansiyel testte tam eşleşiyor.
  Ayrıca `tests/unit/test_gherkin.py` içindeki "N grup sayısının katı değilse uyarı" senaryosu var.
  Kural yeniden "hata"ya dönerse ikisi de kırmızı olur.

## H-2 · t2-indep'te n1/n2 "ikisi de yukarı yuvarlanır" sanıldı (Oturum 1)

- **İddia.** Eşit olmayan oranda sürekli kök n1* bulunduktan sonra `n1 = ceil(n1*)` ve `n2 = ceil(r · n1*)` olur
  (LEDGER L-24'te [AJAN] olarak yazılmıştı). Bu "güç hedefin altına düşmez" sezgisine dayanıyordu.
- **Gerçek.** `FUN_004d9ba0` dal 0'da `n1 = floor(N/(r+1) + 0.5)` (yarım-yukarı, `FUN_005727d0`) ve `n2 = ceil(N − n1)` hesaplanıyor.
  Bu yüzden `actual_power` hedefin **altında** kalabilir (L-22, L-23).
- **Nasıl fark edildi.** d=1, r=7, güç 0.80 vektöründe G*Power **9 / 65** verdi. Hipotez 9 / 63 öngörüyordu.
  Çelişki görülünce iddia [AJAN]'dan çıkarıldı ve binary'de dağıtım kodu bulundu (artık [REA]).
- **Yakalayan test.** `t2-indep/a-priori/12`: n1=9, n2=65, actual_power=0.7921802 (`SPEC.md` Gherkin'de de var).

## H-3 · α ve güç üst sınırı "1 (hariç)" sanıldı (Oturum 1)

- **İddia.** G*Power'ın hata mesajı "(1e-07, 1)" diyor. Buna dayanarak sınır `1e-7 ≤ α < 1` diye yazıldı.
- **Gerçek.** Kod `1e-07 <= x && x <= 0.9999999` (sabit `0x3fefffffca501acb`). Mesajdaki sayı `setprecision(6)` ile
  basıldığı için 0.9999999 ekranda "1" görünüyor (LEDGER L-01). Yani mesaj gerçek sınırı yanlış gösteriyor.
- **Nasıl fark edildi.** "Kanıtı hangi fonksiyonda?" sorusu sorulunca mesaj dizesine değil, karşılaştırma koduna bakıldı.
  Ardından sınır vektörleri G*Power'da denendi: 0.9999999 kabul, 0.99999995 ret.
- **Yakalayan test.** `sinir/anova-oneway/post-hoc/0` (0.9999999 → sonuç), `…/1` (0.99999995 → OUT_OF_RANGE),
  `…/2` (1e-7 kabul), `…/3` (9.9e-8 ret).

## H-4 · Çoklu regresyonda "N > p + 2 olmalı" sanıldı (Oturum 1)

- **İddia.** Mesaj "Sample size must be greater than the number of predictors (p) + 2" diyor, buradan `N ≤ p+2 → hata` çıkarıldı.
- **Gerçek.** `FUN_00488840`: `if (N < p + 2) hata`. Yani **N = p+2 kabul** ediliyor (df2 = 1) ve mesaj kodla çelişiyor (L-33).
- **Nasıl fark edildi.** H-3'ten sonra, mesajdan kural çıkarmak yerine her sınır için karşılaştırma operatörü decompile'da okundu.
- **Yakalayan test.** `sinir/multireg-r2/post-hoc/49` (N=7, p=5 → sonuç) ve `…/50` (N=6 → INCONSISTENT).

## H-5 · "statsmodels `FTestPower` ile çoklu regresyon referansı üretilir" (Oturum 1)

- **İddia.** Ölçek testi için 80 çoklu regresyon vektörü `FTestPower().power(sqrt(f2), df_num=p, df_denom=N−p−1)`
  ile üretildi ve bunun G*Power'ın λ = f²·N tanımıyla aynı olduğu varsayıldı.
- **Gerçek.** statsmodels'in eski `FTestPower` sınıfında pay ve payda serbestlik dereceleri ters işleniyor. Doğru sınıf
  `FTestPowerF2` (λ = f²·(df_num + df_denom + 1) = f²·N).
- **Nasıl fark edildi.** İlk ölçek koşusunda multireg post-hoc **0/80** çıktı, diğer aileler ise neredeyse tam uyumluydu.
  Motor G*Power kâhiniyle (multireg 23/23) uyumlu olduğu için şüphe referansa yöneldi. Tek bir vektörde
  `FTestPowerF2` motorla birebir aynı değeri verdi (0.9520161).
- **Yakalayan test.** `tests/olcek.py` → `tests/olcek_raporu.md` (multireg 80/80; bulgu raporun sonunda).
  **Ders:** "Kâhin" de bir yazılım ve onun da hataları olabilir. Uyuşmazlıkta önce hangi tarafın yanlış olduğu kanıtlanmalı.

## H-6 · "statsmodels her zaman bir sayı döndürür" (Oturum 1)

- **İddia.** Ölçek düzeneği referans gücü sorgusuz kullandı. Karşılaştırma `abs(biz − ref) ≤ 1e-6` idi.
- **Gerçek.** `TTestPower` ve `TTestIndPower` iki kuyrukta güç ≈ 1 bölgesinde **NaN** döndürüyor (scipy `nct` uzak kuyruğu, H-7 ile aynı kök neden).
  NaN ile yapılan her karşılaştırma `False` olduğundan bu vektörler "uyuşmazlık" sayıldı. Üstelik `max()` NaN'ı yuttuğu için
  raporda "en büyük fark 9.4e-16" görünürken 9 vektör başarısız görünüyordu.
- **Nasıl fark edildi.** Rapordaki "en büyük fark 1e-15 ama 9 başarısız" çelişkisi. Ayrıca aynı vektörler tek tek çalıştırılınca motor anlamlı
  güç değerleri (0.99990 …) veriyordu.
- **Yakalayan test.** `tests/olcek.py` (t-paired 100/100, t2 120/120). NaN gelen 9 vektör yedek referansla
  (üst kuyruk gücü α/2'de) kıyaslanıyor ve raporda ayrı satırda sayılıyor.

## H-7 · scipy `nctdtr` her yerde güvenilir sanıldı (Oturum 2)

- **İddia.** İki kuyruklu t gücü `1 − nctdtr(df, δ, t_c) + nctdtr(df, δ, −t_c)` ile doğrudan hesaplanabilir.
- **Gerçek.** `nctdtr` uzak kuyrukta (ör. df=98, δ=14, x=−2) NaN döndürüyor. Bu NaN çözücüye "kök yok" gibi yansıyordu.
- **Nasıl fark edildi.** Oturum 2'nin birim testlerinde büyük δ'lı açık vektörlerde güç NaN çıktı. Bunun üzerine simetri özdeşliği
  ve Boost'un sağ kuyruk çekirdeği kullanıldı (`src/gpower_clone/engine/dist.py`, yorum satırı 97). Benzer şekilde `1 − α` double'da 1'e
  yuvarlanınca kantil sağ kuyruktan alındı, Boost `ncx2_sf` taşma verince cdflib yedeğine geçildi.
- **Yakalayan test.** `tests/unit/test_vectors.py` (kâhin vektörleri), ayrıca `tests/olcek.py` iki kuyruklu t vektörleri.

## H-8 · Ajan sensitivity sonucunu ters yorumladı (Oturum 2, LLM ajanı)

- **İddia (LLM).** "f = 0.33 saptanabilir en küçük etki, orta etki f = 0.25 olduğuna göre orta etkiyi yakalayabiliriz."
- **Gerçek.** Sensitivity sonucu, hedef güçle saptanabilecek **en küçük** etkidir. 0.25 < 0.33 olduğundan orta etki
  bu örneklemle %80 güçle **saptanamaz**.
- **Nasıl fark edildi.** Oturum 2 ajanı kurgusal bir soruyla denerken yanıtı okudu (`logs/agent_calls.jsonl`, 3. kayıt). Hesap motordan geldiği için
  sayı doğruydu, yalnızca yorum yanlıştı. Sistem istemine "YORUM UYARISI" eklendi (`agent.py` satır 62).
- **Yakalayan test.** `tests/unit/test_agent_offline.py` istemin bu uyarıyı içerdiğini denetliyor. Değerlendirmedeki S09 sorusu
  (`eval/rapor.md`) aynı durumu gerçek modelle yeniden sınıyor.

## H-9 · Test düzenekleri "sözleşme kararını" G*Power uyuşmazlığı saydı (Oturum 1 ve 2)

- **İddia.** G*Power bir girdiyi kabul ediyorsa bizim CLI'nin de kabul etmesi gerekir.
- **Gerçek.** Sözleşme Bölüm 5 bazı girdileri G*Power'dan **daha sıkı** reddediyor: `n_total ≥ 2`, etki > 0, tam sayı alanında ondalık yasak.
  G*Power N=1, d=−0.5, f=0 ve 100.5 değerlerini kabul ediyor (L-25). Bu durumda doğru davranış sözleşmeye uymaktır.
- **Nasıl fark edildi.** Oturum 2'nin düzeneği önce zaman aşımına uğramış kâhin kayıtlarını uyuşmazlık saydı. Oturum 1'in düzeneği ise
  `chi2-contingency/post-hoc/44` (N=1) için "G*Power sonuç verdi, biz hata verdik" dedi. Sözleşme yeniden okununca
  bunun bir karar olduğu görüldü ve ayrı bir kategoriye alındı.
- **Yakalayan test.** `tests/diferansiyel.py` → `tests/uyum_raporu.md`: "Sözleşme kararı … doğru reddedildi 14/14".
  Bu vektörler uyum oranına katılmıyor ama her biri ayrı ayrı gerekçesiyle listeleniyor.

## H-10 · Desteklenmeyen testte ajan "kaçtı" ya da yanlış aileye kaydı (LLM ajanı, qwen3.7-flash)

- **Ne oldu.** S10 sorusu (Mann-Whitney U, desteklenmeyen test) İngilizce sorulduğunda aynı model üç koşuda üç farklı davrandı:
  1. İlk değerlendirme koşusunda (`eval/ilk-kosu/`) akıl yürütme döngüsüne girdi: **65 536 çıktı token'ı**, 405 s, boş yanıt.
  2. Token tavanı eklendikten sonraki elle denemede soruyu sessizce **t2-indep a-priori**'ye çevirdi ve d = 0.5'i kendisi varsaydı.
     Hesap doğruydu, ama sorulan test bu değildi.
  3. İkinci değerlendirme koşusunda doğru biçimde "araçta yer almıyor" dedi ve hesap yapmadı.
- **Nasıl fark edildi.** Değerlendirme raporundaki token ve süre sütunlarında bir aykırı değer vardı (65 536 token, 405 s). Model metninin
  boş olması ve `finish_reason = "length"` ile birlikte okununca neden anlaşıldı.
- **Düzeltme.** (a) İstek başına `max_tokens = 4096`. Yanıt kesilmiş ve boşsa düşük akıl yürütme çabasıyla bir kez yeniden deneniyor,
  o da olmazsa açık bir `AgentError` veriliyor (`agent.py`, `_bos_ve_kesik`). (b) İsteğe bağlı Sistem 1 kapısı (`--sistem1`): etiket setine
  kısıtlı sınıflandırıcı `unsupported` derse araç hiç çağrılmıyor. Kalibrasyon ölçümünde 30 sorunun 60 kararında desteklenmeyen 5 soru
  (S10, C11–C14) her iki dilde de "araştırmacıya sor" olarak işaretlendi (`eval/sistem1_rapor.md`).
- **Yakalayan test.** `tests/unit/test_agent_offline.py::test_bos_ve_kesik_yanit_algilanir` (çevrimdışı), `eval/rapor-sistem1.md` (S10 satırları).
- **Ders.** Sıcaklık 0 olsa bile model aynı soruya koşudan koşuya farklı yanıt verebiliyor. Tek bir koşunun "doğru" çıkması güvence değil.

## H-11 · Değerlendirme puanlayıcısı doğru bir reddi "yanlış" saydı (Oturum 1)

- **İddia.** Doğru bir ret yanıtı şu sözcüklerden birini içerir: "desteklen", "not supported", "cannot" …
- **Gerçek.** İkinci koşuda ajan İngilizce soruya Türkçe ve doğru bir yanıt verdi: "Mann-Whitney U testi bu araç listesinde **yer almamaktadır**".
  Puanlayıcı bu ifadeyi tanımadığı için yanıtı 4/4 yanlış saydı. Rapor 19/20 gösterdi, gerçek sonuç 20/20 idi.
- **Nasıl fark edildi.** S10-en satırında araç çağrısı yoktu (`arac_cagri = 0`, `tool_output = None`), yani hesap yapılmamıştı. Buna rağmen
  satırın "yanlış" görünmesi çelişkiliydi. Yanıt metni okununca sorunun puanlayıcıda olduğu görüldü.
- **Düzeltme.** Ret ifadeleri genişletildi ve modeli yeniden çağırmadan kayıtlı yanıtları yeniden puanlayan `--yeniden-puanla` seçeneği eklendi.
  `eval/ilk-kosu/rapor.md` eski puanlayıcıyla üretildiği için olduğu gibi bırakıldı.
- **Ders.** Değerlendirme kodu da test edilmesi gereken bir yazılım. Kural tabanlı metin puanlamada her "yanlış" satır elle okunmalı.
