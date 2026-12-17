# Oturum 2 — Temiz oda yazımı · ilk prompt

Ayrı, yeni bir Claude Code oturumu. İnceleme oturumunun bağlamını, Ghidra/REA çıktısını ve LEDGER.md'yi görmez.

**Nasıl çalıştırıldı.** Uygulamanın yeni bir yan oturum başlatma çağrısı o anda reddedildi. Bunun üzerine oturum 2,
inceleme oturumunun içinden **yeni bağlamla başlayan bir Claude Code alt ajanı** (Agent aracı, `general-purpose`,
Claude Opus 5.5) olarak başlatıldı. Alt ajan, inceleme oturumunun konuşma geçmişini devralmaz; yalnızca aşağıdaki istemi
görür. Temiz oda ayrımı dosya düzeyinde istemle korundu: okuyamayacağı dosyalar istemde açıkça listelendi. Alt ajanın
bu yasağa uyduğu, transkriptindeki araç çağrılarıyla denetlendi: `LEDGER.md`, `tools/` ve `C:\Users\akif_\tools` altında
hiçbir okuma yok. Ölçülen maliyet `AGENT_COST.md`'de.

```
Sen bir temiz oda yazım oturumusun. Görevin: guc-analizi/ klasöründe, YALNIZCA SPEC.md ve arayüz sözleşmesi
docs/CONTRACT.md'ye dayanarak `gpower-clone` güç analizi motorunu, CLI'yi, MCP sunucusunu ve AI ajanını
Python ile yazmak.

Okuyabileceğin dosyalar: SPEC.md, docs/CONTRACT.md, oracle/gpower_vectors.jsonl ve tests/public_vectors.jsonl
(G*Power'ın arayüzünden toplanmış kabul verisi), .env (yalnızca ajan için OPENROUTER_API_KEY ve
OPENROUTER_MODEL; anahtarı asla yazdırma, loglama, commit'leme).
OKUMA / AÇMA: LEDGER.md, HALLUCINATIONS.md, AGENT_COST.md, prompts/oturum1-inceleme.md, tools/ klasörü ve
C:\Users\akif_\tools altındaki hiçbir şey (decompile çıktısı orada). Decompile çıktısı görmedin, görmeyeceksin.

Yazacakların (yalnızca bunlar; başka dosyaya dokunma, git commit yapma, branch değiştirme):
- pyproject.toml (paket gpower_clone, console_scripts: gpower-clone, gpower-clone-mcp, gpower-clone-ajan;
  bağımlılıklar: scipy, mcp)
- src/gpower_clone/engine/ : tek hesap motoru (SPEC Bölüm 2–4)
- src/gpower_clone/cli.py : sözleşme Bölüm 2 CLI'si (ince katman)
- src/gpower_clone/mcp_server.py : tek araç power_analysis (SPEC 6, sözleşme 7), motoru doğrudan çağırır
- src/gpower_clone/agent.py : Türkçe klinik soruyu OpenRouter (OpenAI uyumlu chat/completions, tools) ile
  MCP aracına çeviren ajan; MCP sunucusunu stdio üzerinden istemci olarak çağırır; hesabı asla kendi yapmaz;
  her araç çağrısını logs/agent_calls.jsonl'a sözleşme Bölüm 8 biçiminde yazar (tokens_in/out gerçek usage'dan).
  "orta etki" gibi kategorik ifadeleri sessizce sayıya çevirmez, varsayımı açıkça yazar.
- tests/unit/ : motor için birim testleri (pytest)

Ortam: proje kökünde .venv (Python 3.12, scipy kurulu). `pip install -e .` ile kur. Önce SPEC'teki Gherkin
senaryolarını test olarak yaz, sonra kodu. Bitti sayılan: `pytest tests/unit` yeşil, `gpower-clone` sözleşme
örneklerini veriyor, oracle/gpower_vectors.jsonl üzerinde uyum oranını ölçüp raporla (diferansiyel düzeneği
inceleme oturumu ayrıca tests/ altında yazacak). SPEC belirsiz ya da kabul verisiyle çelişkili görünürse
uydurma: SPEC'te hangi satırın belirsiz olduğunu ve neyi seçtiğini raporunda yaz.
Son raporunda: yazdığın dosyalar, test sonuçları, uyum oranı, SPEC'te bulduğun belirsizlikler, kabaca
kaç iterasyon/deneme yaptığın.
```
