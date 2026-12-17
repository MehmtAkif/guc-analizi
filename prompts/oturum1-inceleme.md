# Oturum 1 — İnceleme (REA + Ghidra) · ilk prompt

Ajan: Claude Code (Claude Opus 5.5), masaüstü uygulaması, Windows 11. Bu oturum ana öğrenci oturumundan
başlatılan bir yan oturumdur; aşağıdaki görev metni oturuma ilk mesaj olarak verildi (öğrenci bilgileri kısaltıldı).

```
YZM301 "Ödev 5: G*Power'ı Sök, Kanıtla, Yeniden Yaz" ödevini yap. Önce ödev metnini Google Classroom'dan oku
("YZM301 Test" sınıfı). Ödev 5 ile "5-form" ayrı ödevler; 5-form'u öğrenci kendisi dolduracak, ona dokunma.
Teslim edilecekleri, puanlamayı ve teknik kısıtları çıkar, belirsiz bir seçim varsa öğrenciye sor (LLM gerekiyorsa
Ödev 8'in OpenRouter anahtarı .env içinde). Projeyi bu klasörde yeni bir alt klasörde kur, test et, README yaz.
İş bitince "bitti" sayılan şey: ödev metnindeki her teslim kalemi yerelde hazır ve doğrulanmış; GitHub'a
yüklemeden önce öğrenciden açık onay al. Classroom'da "Teslim et"e ASLA basma; teslimi öğrenci kendisi yapar.
```

Öğrencinin bu oturumda verdiği kararlar: bireysel çalışma, aile K3 (anova-oneway) derin + diğer 4 aile;
kapsam CLI + MCP + ajan (110); G*Power 3.1.9.7, Ghidra 12.2, JDK 25, REA 7.2.0 kurulumu onaylandı;
REA Claude Code'a MCP olarak kaydedildi.

Bu oturumun ürettikleri: `LEDGER.md`, `SPEC.md`, `oracle/` (G*Power arayüz kâhini), `tests/` (diferansiyel
düzenek), `HALLUCINATIONS.md`, `AGENT_COST.md`. Bu oturum `src/` altına kod **yazmaz**.
