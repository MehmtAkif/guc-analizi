# MCP yolu ile GUI yolu: token, süre, doğruluk

Üretim: `python eval/karsilastir.py`. Aynı 9 soru (S01–S09, Türkçe; S10 desteklenmeyen test olduğu için G*Power ekranı yok).

**Ne ölçüldü, ne tahmin edildi.** MCP yolu uçtan uca gerçekten çalıştırıldı (ajan → `power_analysis` → yanıt). GUI yolunda ise her sorunun G*Power sonuç ekranı (kâhinin gerçek G*Power'dan aldığı 620×743 PNG) ve soru, görsel destekli bir modele gönderildi. Ölçülenler: ekran başına token, ekrandan okuma doğruluğu ve süre. Bir GUI ajanının kaç ekran görmesi gerektiği bizim Win32 sürücümüzün (`tools/gpgui.py`) gerçek adımlarından **türetildi** (aile + test + mod seçimi 3, her girdi alanı 1, Calculate 1, sonucu okuma 1 = 9–10 adım). İki sınır veriliyor: geçmişsiz alt sınır ve her adımın önceki ekranları da taşıdığı geçmişli sınır.

| yol | model | doğruluk | ort. token / soru | ort. süre / soru | ort. maliyet / soru |
|---|---|---|---|---|---|
| **MCP (ölçülen, uçtan uca)** | qwen/qwen3.7-flash | 9/9 sonuç G*Power ile aynı | 5816 (4771 girdi + 1045 çıktı) | 16.5 s | $0.000279 |
| GUI — tek sonuç ekranı (ölçülen) | meta-llama/llama-4-scout | 9/9 ekrandan doğru okundu | 1165 (ekran 1017) | 1.0 s | $0.000118 |
| GUI — 9.2 adım, alt sınır (türetilen) | meta-llama/llama-4-scout | — | 9527 | ≥ 9 s | $0.000954 |
| GUI — 9.2 adım, geçmişli (türetilen) | meta-llama/llama-4-scout | — | 48173 | ≥ 9 s | $0.004819 |
| GUI — tek sonuç ekranı (ölçülen) | qwen/qwen3.7-flash | 9/9 ekrandan doğru okundu | 878 (ekran 439) | 3.6 s | $0.000055 |
| GUI — 9.2 adım, alt sınır (türetilen) | qwen/qwen3.7-flash | — | 4488 | ≥ 33 s | $0.000164 |
| GUI — 9.2 adım, geçmişli (türetilen) | qwen/qwen3.7-flash | — | 21170 | ≥ 33 s | $0.000664 |

## Yorum

- **Token tek başına MCP'yi kazandırmıyor.** qwen3.7-flash bir G*Power ekranını yaklaşık 439 token olarak sayıyor. 9 adımlık geçmişsiz GUI alt sınırı (~4.4k), ölçülen MCP yolundan (~5.8k) daha düşük. MCP yolunda token'ın çoğu sistem istemi ve araç şeması (~2.25k token × 2 tur; araç çağırmayan S10 tek turda 2250 girdi token). Geçmişli GUI döngüsü ise MCP'nin ~3.6 katına çıkıyor. Gerçek bir ekran ajanı ayrıca tıklama koordinatı üretmek için akıl yürütme token'ı harcar, bu tabloda yok.
- **Fark doğrulukta ve belirlenimcilikte.** MCP yolunda sayı motordan ve şemalı JSON olarak geliyor; 25 açık vektörde CLI ile birebir aynı (`tests/test_mcp_esdegerlik.py`). GUI yolunda okuma bu 9 ekranda doğruydu, ama girdiyi doğru alana yazmak, açılır listeden doğru testi seçmek ve uyarı diyaloğunu kapatmak gibi adımların her biri ayrı bir hata noktası. Bu adımlar burada ölçülmedi.
- **Süre.** Tek ekran okuma 1–4 s; GUI'nin 9 adımlık alt sınırı 9–40 s, buna G*Power'ın kendi hesap süresi ve pencere beklemeleri eklenir. MCP yolunun ölçülen süresinin büyük kısmı ajanın iki LLM turu; motorun kendisi ~0.5 s (`tests/uyum_raporu.md`).
- **Sınırlılık.** Uçtan uca bir GUI ajanı (bilgisayar kullanımı) çalıştırılmadı; satırlardaki "türetilen" değerler ölçülen ekran maliyetinden hesaplanan tahminlerdir. Bunu README'de de belirttik.
