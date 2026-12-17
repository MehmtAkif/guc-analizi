# AGENT_COST.md — Ajan maliyet ve süreç günlüğü

Tüm sayılar **ölçüldü**, tahmin değil. Claude Code oturumlarının sayıları oturum transkriptlerindeki API yanıtlarının `usage`
alanlarının toplamı; her yanıt kimliği bir kez sayıldı. OpenRouter sayıları ise her isteğin döndürdüğü `usage` değerlerinden geliyor
(`eval/*.jsonl`, `logs/agent_calls.jsonl`).

## Hangi ajan, ne iş

| Ajan | Model | Ne yaptı |
|---|---|---|
| Oturum 1: inceleme | Claude Opus 5.5 (Claude Code masaüstü) | ödev metni, G\*Power kurulumu, REA + Ghidra ile sökme, G\*Power arayüzünü süren kâhin (241 vektör), `SPEC.md`, `LEDGER.md`, doğrulama, değerlendirme, dokümanlar |
| Oturum 2: temiz oda yazımı | Claude Opus 5.5 (Claude Code alt ajanı, yeni bağlam) | yalnızca `SPEC.md` ve sözleşmeden motor, CLI, MCP sunucusu, ajan, birim testleri |
| AI ajanı + Sistem 1 | qwen/qwen3.7-flash (OpenRouter) | klinik soruda test, mod ve parametre seçimi; etiket sınıflandırması |
| GUI yolu ölçümü | meta-llama/llama-4-scout ve qwen/qwen3.7-flash (OpenRouter) | G\*Power ekranından sonuç okuma |

## Token ve maliyet

Claude Code abonelik planıyla kullanıldı; token başına ücret ödenmedi. Karşılaştırma için **API fiyatıyla karşılığı** hesaplandı:
Opus 5.5 için girdi $4, çıktı $20, önbellek okuma $0.20 ve önbellek yazma $8 / 1M token (1 saatlik önbellek, girdi fiyatının 2 katı).

| Oturum | API çağrısı | Araç çağrısı | Girdi (önbelleksiz) | Önbellek yazma | Önbellek okuma | Çıktı | API karşılığı |
|---|---|---|---|---|---|---|---|
| 1: inceleme (bu dosya yazılırken) | 216 | 232 | 440 | 880 800 | 41 076 810 | 232 683 | **≈ $19.9** |
| 2: temiz oda yazımı | 64 | 68 | 128 | 221 373 | 9 507 744 | 93 542 | **≈ $5.5** |

| OpenRouter (kayıtlı bütün koşular) | İstek (yaklaşık) | Girdi | Çıktı | Ücret |
|---|---|---|---|---|
| qwen/qwen3.7-flash: ajan değerlendirmeleri (3 koşu × 20 soru), Sistem 1 kalibrasyonu (60), GUI ölçümü (18) | ~140 + ajan turları | ~302k | ~202k | **≈ $0.035** |
| meta-llama/llama-4-scout: GUI ölçümü | 18 | ~11.7k | 80 | **≈ $0.001** |

Toplam OpenRouter harcaması ≈ 3.6 sent ($0.036). Asıl maliyet inceleme oturumunda. Token'ların **%97'si önbellek okuması**, çünkü uzun
bir oturumda her tur bütün bağlamı yeniden okuyor. Maliyet ise şöyle dağılıyor: önbellek okuma ≈ $8.2 (%41), önbellek yazma ≈ $7.0 (%35),
çıktı ≈ $4.7 (%23).

## Süre ve iterasyonlar

Transkript zaman damgalarına göre (UTC, 17.12.2026):

- **Oturum 1.** 16:35'te başladı. 17:23–19:41 arası kullanım sınırı nedeniyle bekledi, 19:41'de devam etti. Bağlam bir kez doldu ve özetlenerek sürdü.
- **Oturum 2.** 17:04'te başlatıldı, 17:22'de bitti: **18 dakika**, 64 API çağrısı, yaklaşık 6 iterasyon.

İterasyon özeti (her biri "yaz → test et → kâhinle karşılaştır → düzelt" döngüsü):

| # | Oturum | Ne değişti | Tetikleyen |
|---|---|---|---|
| 1 | 1 | Kâhin düzeneği uyarı diyaloğunu hata sanıyordu; diyaloğu kapatıp sonucu okuyacak hale getirildi | ekran görüntüsünde çıktılar doluydu (H-1) |
| 2 | 1 | t2 n1/n2 hipotezi çürütüldü, dağıtım binary'den okundu | r = 7 vektörü (H-2) |
| 3 | 1 | Sınırlar mesaj dizesinden değil, karşılaştırma kodundan alındı | H-3, H-4 |
| 4–9 | 2 | nct uzak kuyruk NaN, 1 − α yuvarlaması, ncx2 taşması, sensitivity zaman aşımı, ajan istemi | birim testleri ve kâhin vektörleri (H-7, H-8) |
| 10 | 1 | Kâhindeki 25 zaman aşımı kaydı temizlendi ve yeniden toplandı; alan eşleyici mutlak koordinat yerine "Output Parameters" çerçevesine göre ayrıldı | `TIMEOUT` kayıtları, `StopIteration` |
| 11 | 1 | Ölçek referansı `FTestPower` → `FTestPowerF2`; NaN referans için yedek | multireg 0/80, "en büyük fark 1e-15 ama 9 hata" (H-5, H-6) |
| 12 | 1 | Ajanda token tavanı ve boş yanıtta yeniden deneme; Sistem 1 kapısı | S10-en 65 536 token (H-10) |
| 13 | 1 | Puanlayıcının ret sözcükleri genişletildi, yeniden puanlama eklendi | S10-en yanlış negatif (H-11) |

## Neyi farklı yapardık

1. **Kâhini en başta ve sakin bir makinede toplardık.** Zaman aşımlarının hepsi, yazım alt ajanı yoğun CPU kullanırken G\*Power arayüzünü sürmeye
   çalışmaktan çıktı. Kâhin toplama ile ağır işleri aynı anda çalıştırmak yerine sıraya koymak bir yeniden toplama turunu kurtarırdı.
2. **Mesajdan değil koddan kural çıkarmayı baştan kural yapardık.** H-3 ve H-4'ün ikisi de G\*Power'ın hata mesajına güvenmekten doğdu.
   "Kanıtı hangi fonksiyonda?" sorusunu her sınır için en başta sormak iki iterasyon kazandırırdı.
3. **Referans kütüphaneyi de test ederdik.** statsmodels'in `FTestPower` df sırası ve iki kuyruklu NaN sorunu (H-5, H-6) ancak uyuşmazlık
   görülünce ortaya çıktı. Ölçek düzeneğine kâhinle referansı birkaç vektörde çapraz denetleyen bir ön adım eklemek daha ucuz olurdu.
4. **Uzun inceleme oturumunu bölerdik.** Token'ın %97'si ve maliyetin %76'sı önbellekle ilgili (okuma + yazma). Sökme, kâhin ve doküman yazımı ayrı, kısa oturumlarda yapılsaydı
   her tur daha küçük bir bağlam taşırdı. Notlar dosyalarda (LEDGER, SPEC) zaten tutuluyordu.
5. **Ajan değerlendirmesinde her soruyu birden çok kez koşardık.** S10-en aynı modelle üç koşuda üç farklı sonuç verdi (H-10). Tek koşuluk
   "20/20" bir başarı oranı değil, bir örnek. Soru başına en az 3 koşu ve oran raporlamak daha dürüst olurdu.
6. **Temiz oda yazımını gerçekten ayrı bir oturumda yapardık.** Uygulama o anda yeni oturum açmayı reddettiği için yazım bir alt ajan oldu.
   Ayrım istemle ve transkript denetimiyle korundu, ama ayrı bir oturum ve ayrı bir çalışma klasörü daha güçlü bir güvence olurdu.
