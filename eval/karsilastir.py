"""MCP yolu ve GUI yolu karsilastirmasi -> eval/mcp_vs_gui.md

MCP yolu: eval/sonuclar.jsonl (degerlendir.py, ajan + MCP araci, gercek uctan uca kosu), S01-S09, TR.
GUI yolu: eval/gui_yolu-<model>.jsonl (gui_yolu.py). Olculen: tek G*Power ekraninin token maliyeti ve ekrandan
okuma dogrulugu. Uctan uca bir GUI ajani calistirilMADI; adim sayisi bizim GUI surucumuzun gercek adimlarindan
turetilir ve iki sinir verilir:
  alt sinir      = adim x ekran + metin + cikti            (her adimda yalniz o anki ekran gonderilir)
  gecmisli sinir = sum_{i=1..adim} i x ekran + metin + cikti (her adim onceki ekranlari da tasir; tipik ajan dongusu)
Fiyatlar: OpenRouter /api/v1/models (2026-12-17): qwen3.7-flash $0.03 / $0.13, llama-4-scout $0.10 / $0.30 (1M token)."""
import json, os

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIYAT = {'qwen/qwen3.7-flash': (0.03, 0.13), 'meta-llama/llama-4-scout': (0.10, 0.30)}


def yukle(ad):
    p = os.path.join(KOK, 'eval', ad)
    return [json.loads(l) for l in open(p, encoding='utf-8')] if os.path.exists(p) else []


def usd(model, tin, tout):
    a, b = FIYAT[model]
    return (tin * a + tout * b) / 1e6


def main():
    mcp = [x for x in yukle('sonuclar.jsonl') if x['dil'] == 'tr' and x['id'] != 'S10']
    L = ['# MCP yolu ile GUI yolu: token, süre, doğruluk', '',
         'Üretim: `python eval/karsilastir.py`. Aynı 9 soru (S01–S09, Türkçe; S10 desteklenmeyen test olduğu için G*Power ekranı yok).', '',
         '**Ne ölçüldü, ne tahmin edildi.** MCP yolu uçtan uca gerçekten çalıştırıldı (ajan → `power_analysis` → yanıt). '
         'GUI yolunda ise her sorunun G*Power sonuç ekranı (kâhinin gerçek G*Power\'dan aldığı 620×743 PNG) ve soru, görsel destekli bir modele '
         'gönderildi. Ölçülenler: ekran başına token, ekrandan okuma doğruluğu ve süre. Bir GUI ajanının kaç ekran görmesi gerektiği '
         'bizim Win32 sürücümüzün (`tools/gpgui.py`) gerçek adımlarından **türetildi** (aile + test + mod seçimi 3, her girdi alanı 1, '
         'Calculate 1, sonucu okuma 1 = 9–10 adım). İki sınır veriliyor: geçmişsiz alt sınır ve her adımın önceki ekranları da taşıdığı geçmişli sınır.', '']
    n = len(mcp)
    m_in = sum(x['tokens_in'] for x in mcp) / n; m_out = sum(x['tokens_out'] for x in mcp) / n
    m_t = sum(x['sure_s'] for x in mcp) / n; m_ok = sum(x['puan']['sonuc'] for x in mcp)
    m_model = mcp[0]['model']
    L += ['| yol | model | doğruluk | ort. token / soru | ort. süre / soru | ort. maliyet / soru |', '|---|---|---|---|---|---|',
          f'| **MCP (ölçülen, uçtan uca)** | {m_model} | {m_ok}/{n} sonuç G*Power ile aynı | {m_in + m_out:.0f} ({m_in:.0f} girdi + {m_out:.0f} çıktı) | {m_t:.1f} s | ${usd(m_model, m_in, m_out):.6f} |']
    for ad in sorted(os.listdir(os.path.join(KOK, 'eval'))):
        if not (ad.startswith('gui_yolu-') and ad.endswith('.jsonl')):
            continue
        G = yukle(ad); k = len(G); model = G[0]['model']; ekran = sum(x['ekran_token'] for x in G) / k
        metin = sum(x['tokens_in_gorselsiz'] for x in G) / k; out = sum(x['tokens_out'] for x in G) / k
        adim = sum(x['en_az_adim'] for x in G) / k
        alt = sum(x['en_az_adim'] * x['ekran_token'] + x['tokens_in_gorselsiz'] + x['tokens_out'] for x in G) / k
        gec = sum(x['en_az_adim'] * (x['en_az_adim'] + 1) // 2 * x['ekran_token'] + x['tokens_in_gorselsiz'] + x['tokens_out'] for x in G) / k
        ok = sum(x['dogru'] for x in G); t = sum(x['sure_s'] for x in G) / k
        L += [f'| GUI — tek sonuç ekranı (ölçülen) | {model} | {ok}/{k} ekrandan doğru okundu | {ekran + metin + out:.0f} (ekran {ekran:.0f}) | {t:.1f} s | ${usd(model, ekran + metin, out):.6f} |',
              f'| GUI — {adim:.1f} adım, alt sınır (türetilen) | {model} | — | {alt:.0f} | ≥ {adim * t:.0f} s | ${usd(model, alt - out, out):.6f} |',
              f'| GUI — {adim:.1f} adım, geçmişli (türetilen) | {model} | — | {gec:.0f} | ≥ {adim * t:.0f} s | ${usd(model, gec - out, out):.6f} |']
    L += ['', '## Yorum', '',
          '- **Token tek başına MCP\'yi kazandırmıyor.** qwen3.7-flash bir G*Power ekranını yaklaşık 439 token olarak sayıyor. 9 adımlık geçmişsiz '
          'GUI alt sınırı (~4.4k), ölçülen MCP yolundan (~5.8k) daha düşük. MCP yolunda token\'ın çoğu sistem istemi ve araç şeması '
          '(~2.25k token × 2 tur; araç çağırmayan S10 tek turda 2250 girdi token). Geçmişli GUI döngüsü ise MCP\'nin ~3.6 katına çıkıyor. Gerçek bir ekran ajanı ayrıca tıklama koordinatı '
          'üretmek için akıl yürütme token\'ı harcar, bu tabloda yok.',
          '- **Fark doğrulukta ve belirlenimcilikte.** MCP yolunda sayı motordan ve şemalı JSON olarak geliyor; 25 açık vektörde CLI ile birebir aynı '
          '(`tests/test_mcp_esdegerlik.py`). GUI yolunda okuma bu 9 ekranda doğruydu, ama girdiyi doğru alana yazmak, açılır listeden doğru '
          'testi seçmek ve uyarı diyaloğunu kapatmak gibi adımların her biri ayrı bir hata noktası. Bu adımlar burada ölçülmedi.',
          '- **Süre.** Tek ekran okuma 1–4 s; GUI\'nin 9 adımlık alt sınırı 9–40 s, buna G*Power\'ın kendi hesap süresi ve pencere beklemeleri eklenir. '
          'MCP yolunun ölçülen süresinin büyük kısmı ajanın iki LLM turu; motorun kendisi ~0.5 s (`tests/uyum_raporu.md`).',
          '- **Sınırlılık.** Uçtan uca bir GUI ajanı (bilgisayar kullanımı) çalıştırılmadı; satırlardaki "türetilen" değerler ölçülen ekran maliyetinden '
          'hesaplanan tahminlerdir. Bunu README\'de de belirttik.']
    open(os.path.join(KOK, 'eval', 'mcp_vs_gui.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[6:14]))


if __name__ == '__main__':
    main()
