"""AI ajani (SPEC 6, sozlesme Bolum 8): Turkce klinik soru -> MCP `power_analysis` araci.

- LLM (OpenRouter, OpenAI uyumlu chat/completions + function calling) yalnizca test/mod secer ve
  parametre cikarir; sayilar daima MCP aracindan gelir (ajan hesap yapmaz).
- MCP sunucusu stdio uzerinden alt surec olarak calistirilir ve MCP istemcisiyle cagrilir.
- Her arac cagrisi `logs/agent_calls.jsonl`'a bir satir olarak yazilir (sozlesme Bolum 8).
- Yalnizca kurgusal arastirma senaryolari icindir; gercek hasta verisi girilmemelidir.

Kullanim: `gpower-clone-ajan "soru"` ya da Python'dan `answer(soru) -> dict`.
Anahtar `.env` dosyasindan (OPENROUTER_API_KEY, OPENROUTER_MODEL) okunur; hicbir yere yazilmaz.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_ROUNDS = 6
HTTP_TIMEOUT = 90
# Istek basina cikti tavani: bir degerlendirme kosusunda model akil yurutme dongusune girip 65 536 token
# uretmis ve bos yanit dondurmustu (eval/rapor.md S10-en, HALLUCINATIONS.md H-10).
MAX_TOKENS = 4096

SYSTEM_PROMPT = """Sen klinik arastirmacilara istatistiksel guc analizi konusunda yardim eden bir asistansin.
Yalnizca kurgusal/planlama asamasindaki arastirma senaryolariyla calisirsin.

KESIN KURALLAR
1. Hicbir sayiyi kendin HESAPLAMA. Orneklem buyuklugu, guc, alfa, kritik deger, etki buyuklugu gibi her
   sonucu `power_analysis` aracini cagirarak al ve yanitinda yalnizca aracin dondurdugu sayilari kullan.
2. Arac girdisinde yalnizca secilen test ve modun gerektirdigi alanlari ver (varsayilan yok; fazla alan hatadir).
3. Kullanici etki buyuklugunu yalnizca kategoriyle soylediyse ("kucuk/orta/buyuk etki") bunu SESSIZCE sayiya
   cevirme. Cohen (1988) geleneksel esigini kullanabilirsin ama yanitinda acikca "Varsayim: 'orta etki' Cohen'in
   geleneksel esigine gore d = 0.5 alindi" gibi yaz ve kullanicinin kendi literatur degerini vermesini oner.
   Esikler: d, dz: 0.2/0.5/0.8; f: 0.10/0.25/0.40; w: 0.1/0.3/0.5; f2: 0.02/0.15/0.35.
4. Kullanici alfa, guc ya da hipotez yonunu (tails) belirtmediyse geleneksel deger (alpha=0.05, power=0.80) ya da
   cift kuyruk (tails=2, "fark var" hipotezi) secebilirsin; ama her varsayimi yanitinda acikca listele.
   Yonlu iddia ("daha iyi", "daha dusuk") varsa tails=1.
5. Arac hata JSON'u dondururse (error/code/field) hatayi oku; duzeltilebilir bir girdi hatasiysa duzeltip yeniden
   dene, degilse hatayi kullaniciya acikla.

TEST SECIMI
- t2-indep: iki bagimsiz grup ortalamasi (ilac vs plasebo). Etki d. a-priori: tails, d, alpha, power, ratio (N2/N1; esit gruplar icin 1).
  Diger modlarda n1, n2.
- t-paired: ayni hastalarda once-sonra / eslestirilmis olcum. Etki dz. n_total = cift sayisi.
- anova-oneway: 3+ bagimsiz grup (tedavi kollari) ortalamalari. Etki f, groups.
- chi2-contingency: oranlar/kategorik yanit, capraz tablo. Etki w, df (ör. 2x3 tablo icin df=(2-1)(3-1)=2; bu
  basit bir tasarim bilgisi, hesap degil).
- multireg-r2: coklu regresyonda yordayicilarin acikladigi varyans. Etki f2, predictors.

MOD SECIMI
- a-priori: "kac hasta/katilimci gerekir" (etki, alpha, power verilir).
- post-hoc: "elimizde N kisi var, gucumuz ne" (etki, alpha, orneklem).
- sensitivity: "bu N ile saptayabilecegimiz en kucuk etki ne" (alpha, power, orneklem).
- criterion: "bu N ve guc icin hangi alfa gerekir" (etki, power, orneklem).
- compromise: beta/alpha orani verildiginde alfa ve guc (etki, beta_alpha_ratio, orneklem).

YORUM UYARISI: sensitivity sonucu, hedef guçle saptanabilecek EN KUCUK etkidir. Bundan kucuk etkiler (ör. sonuc
f = 0.33 iken "orta" f = 0.25) hedef guçle SAPTANAMAZ; daha buyuk etkiler saptanabilir. Kategori karsilastirmasini
buna gore yap.

YANIT BICIMI (Turkce, kisa): secilen test ve mod; kullanilan parametreler; varsayimlar (varsa, acikca);
aracin sonucu (ör. toplam N, grup basina n, gercek guc); bir-iki cumlelik klinik yorum."""

CATEGORY_RE = re.compile(r"\b(k[uü][cç][uü]k|orta|b[uü]y[uü]k|small|medium|large)\b[^.?!]{0,20}\betki", re.IGNORECASE)
COHEN = {
    "d": {0.2: "küçük", 0.5: "orta", 0.8: "büyük"},
    "dz": {0.2: "küçük", 0.5: "orta", 0.8: "büyük"},
    "f": {0.1: "küçük", 0.25: "orta", 0.4: "büyük"},
    "w": {0.1: "küçük", 0.3: "orta", 0.5: "büyük"},
    "f2": {0.02: "küçük", 0.15: "orta", 0.35: "büyük"},
}


class AgentError(RuntimeError):
    """Ajan calisamadi (ag, kimlik, model yaniti)."""


# --- ortam ---------------------------------------------------------------------------------
def _find_env_file() -> Path | None:
    seen = []
    for base in (Path.cwd(), Path(__file__).resolve().parent):
        for d in (base, *base.parents):
            if d in seen:
                continue
            seen.append(d)
            if (d / ".env").is_file():
                return d / ".env"
    return None


def load_settings() -> dict:
    env_file = _find_env_file()
    values: dict[str, str] = {}
    if env_file is not None:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            values[k.strip()] = v.strip().strip('"').strip("'")
    key = os.environ.get("OPENROUTER_API_KEY") or values.get("OPENROUTER_API_KEY")
    model = os.environ.get("OPENROUTER_MODEL") or values.get("OPENROUTER_MODEL")
    if not key:
        raise AgentError("OPENROUTER_API_KEY bulunamadı (.env ya da ortam değişkeni).")
    if not model:
        raise AgentError("OPENROUTER_MODEL bulunamadı (.env ya da ortam değişkeni).")
    root = env_file.parent if env_file is not None else Path.cwd()
    log_path = Path(os.environ.get("GPOWER_AGENT_LOG") or root / "logs" / "agent_calls.jsonl")
    return {"api_key": key, "model": model, "log_path": log_path}


# --- OpenRouter ----------------------------------------------------------------------------
def _chat(messages: list[dict], tools: list[dict], settings: dict, extra: dict | None = None) -> dict:
    body = json.dumps(
        {"model": settings["model"], "messages": messages, "tools": tools, "tool_choice": "auto", "temperature": 0,
         "max_tokens": MAX_TOKENS, **(extra or {})},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {settings['api_key']}",
            "Content-Type": "application/json",
            "X-Title": "gpower-clone-ajan",
        },
    )
    last: Exception | None = None
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if "error" in data and "choices" not in data:
                msg = data["error"].get("message") if isinstance(data["error"], dict) else data["error"]
                raise AgentError(f"OpenRouter hata döndürdü: {msg}")
            if not data.get("choices"):
                raise AgentError("OpenRouter yanıtında 'choices' yok.")
            return data
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                err = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
                detail = err.get("message", "") if isinstance(err, dict) else str(err)
            except Exception:
                pass
            if e.code in (401, 403):
                raise AgentError(f"OpenRouter kimlik doğrulaması reddedildi (HTTP {e.code}). Anahtarı kontrol edin.") from None
            last = AgentError(f"OpenRouter HTTP {e.code}: {detail[:200]}")
            if e.code not in (429, 500, 502, 503, 504):
                raise last from None
        except urllib.error.URLError as e:
            last = AgentError(f"OpenRouter'a ulaşılamadı (ağ hatası): {e.reason}")
        except TimeoutError:
            last = AgentError(f"OpenRouter {HTTP_TIMEOUT} s içinde yanıt vermedi (zaman aşımı).")
        time.sleep(1.5 * (attempt + 1))
    raise last  # type: ignore[misc]


def _bos_ve_kesik(data: dict) -> bool:
    """Yanit token tavanina takilmis ve kullanilabilir hicbir sey (metin / arac cagrisi) icermiyor mu?"""
    ch = (data.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    return ch.get("finish_reason") == "length" and not (msg.get("content") or "").strip() and not msg.get("tool_calls")


def _llm_tool(tool) -> dict:
    """MCP arac tanimini OpenAI 'tools' bicimine cevirir (tip listeleri modele sade gosterilir)."""
    schema = json.loads(json.dumps(tool.input_schema))
    for prop in schema.get("properties", {}).values():
        if isinstance(prop.get("type"), list):
            prop["type"] = prop["type"][0]
    schema.pop("additionalProperties", None)
    return {"type": "function", "function": {"name": tool.name, "description": tool.description or "", "parameters": schema}}


def _write_log(path: Path, line: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")


def _assumption_note(question: str, tool_input: dict | None) -> str | None:
    """Soru kategorik etki ifadesi iceriyor ve yanit varsayimi soylemiyorsa eklenecek acik not."""
    if not tool_input or not CATEGORY_RE.search(question):
        return None
    for field, table in COHEN.items():
        if field in tool_input:
            try:
                val = float(tool_input[field])
            except (TypeError, ValueError):
                return None
            if str(tool_input[field]) in question:
                return None  # kullanici sayiyi kendisi vermis
            label = next((lab for k, lab in table.items() if abs(k - val) < 1e-12), None)
            if label:
                return (f"Varsayım: soruda etki büyüklüğü yalnızca kategori olarak verildiği için Cohen'in (1988) "
                        f"geleneksel '{label}' eşiği {field} = {tool_input[field]} kullanıldı. Kendi çalışmanıza ait "
                        f"literatür değeri varsa onunla yeniden hesaplatın.")
            return (f"Varsayım: kategorik etki ifadesi {field} = {tool_input[field]} olarak sayıya çevrildi; "
                    f"bu değeri literatürle doğrulayın.")
    return None


# --- ana dongu -------------------------------------------------------------------------------
async def _answer_async(question: str, settings: dict, aile: str | None = None) -> dict:
    from mcp import ClientSession, StdioServerParameters, stdio_client

    t0 = time.perf_counter()
    params = StdioServerParameters(command=sys.executable, args=["-m", "gpower_clone.mcp_server"])
    calls: list[dict] = []
    tokens_in = tokens_out = 0
    final_text = ""
    try:
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listed = await session.list_tools()
                tools = [_llm_tool(t) for t in listed.tools]
                messages: list[dict] = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                ]
                if aile:  # Sistem 1 aileyi secti; LLM yalnizca mod ve parametreleri cikarir
                    messages.insert(1, {"role": "system", "content": f"Test ailesi Sistem 1 tarafindan secildi: test=\"{aile}\". Bu aileyi kullan; mod ve parametreleri sorudan cikar."})
                import anyio

                for _round in range(MAX_ROUNDS):
                    data = await anyio.to_thread.run_sync(_chat, messages, tools, settings)
                    usage = data.get("usage") or {}
                    u_in, u_out = int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0)
                    tokens_in += u_in
                    tokens_out += u_out
                    msg = data["choices"][0].get("message") or {}
                    if _bos_ve_kesik(data):
                        # tavana takildi, ne metin ne arac cagrisi var: bir kez dusuk akil yurutme cabasiyla yeniden dene
                        data = await anyio.to_thread.run_sync(_chat, messages, tools, settings, {"reasoning": {"effort": "low"}})
                        usage = data.get("usage") or {}
                        u_in, u_out = int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0)
                        tokens_in += u_in
                        tokens_out += u_out
                        msg = data["choices"][0].get("message") or {}
                        if _bos_ve_kesik(data):
                            raise AgentError("Model yanıt üretmeden çıktı token sınırına ulaştı (iki deneme).")
                    tool_calls = msg.get("tool_calls") or []
                    if not tool_calls:
                        final_text = (msg.get("content") or "").strip()
                        break
                    messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": tool_calls})
                    for i, tc in enumerate(tool_calls):
                        fn = tc.get("function") or {}
                        raw_args = fn.get("arguments") or "{}"
                        try:
                            args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                            if not isinstance(args, dict):
                                raise ValueError("argumanlar nesne degil")
                        except (ValueError, TypeError) as e:
                            text = json.dumps({"error": f"arac argumanlari JSON olarak cozulemedi: {e}", "code": "INVALID_VALUE"})
                            messages.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": text})
                            continue
                        result = await session.call_tool(fn.get("name") or "power_analysis", args)
                        text = "".join(getattr(c, "text", "") for c in result.content)
                        try:
                            output = json.loads(text)
                        except ValueError:
                            output = {"raw": text}
                        line = {
                            "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
                            "question": question,
                            "tool_input": args,
                            "tool_output": output,
                            # bu arac cagrisini ureten API yanitinin gercek usage'i (ayni yanittaki
                            # sonraki cagrilarda 0: ayni tokenlar iki kez sayilmasin)
                            "tokens_in": u_in if i == 0 else 0,
                            "tokens_out": u_out if i == 0 else 0,
                        }
                        _write_log(settings["log_path"], line)
                        calls.append({"tool_input": args, "tool_output": output})
                        messages.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": text})
                else:
                    final_text = final_text or "Ajan en fazla tur sayısına ulaştı; kesin bir yanıt üretilemedi."
    except AgentError:
        raise
    except Exception as e:  # MCP alt sureci vb.
        raise AgentError(f"Ajan çalıştırılamadı: {type(e).__name__}: {e}") from e

    ok_calls = [c for c in calls if "error" not in c["tool_output"]]
    last = ok_calls[-1] if ok_calls else (calls[-1] if calls else None)
    tool_input = last["tool_input"] if last else None
    note = _assumption_note(question, tool_input)
    if note and "varsay" not in final_text.lower():
        final_text = (final_text + "\n\n" + note).strip()
    return {
        "question": question,
        "model": settings["model"],
        "test": tool_input.get("test") if tool_input else None,
        "mode": tool_input.get("mode") if tool_input else None,
        "params": tool_input,
        "tool_output": last["tool_output"] if last else None,
        "tool_calls": calls,
        "answer": final_text,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "tokens_total": tokens_in + tokens_out,
        "duration_s": round(time.perf_counter() - t0, 3),
    }


def answer(question: str, sistem1: bool = False) -> dict:
    """Soruyu yanitlar; secilen test/mod, parametreler, arac ciktisi, yanit metni, token ve sure dondurur.

    sistem1=True: once etiket setine kisitli siniflandirici (sistem1.py) test ailesini secer. Guven < 0.75 ya da
    ambiguous/unsupported ise arac cagrilmaz, karar arastirmaciya sorulur."""
    import anyio

    if not question or not question.strip():
        raise AgentError("Soru boş olamaz.")
    settings = load_settings()
    if not sistem1:
        return anyio.run(_answer_async, question.strip(), settings)
    from . import sistem1 as s1mod

    try:
        s1 = s1mod.siniflandir(question.strip(), settings)
    except Exception as e:  # ag/model hatasi
        raise AgentError(f"Sistem 1 sınıflandırıcısı çalışmadı: {type(e).__name__}: {e}") from e
    if s1["sor"]:
        neden = {"unsupported": "Bu soru desteklenen beş test ailesinin (iki bağımsız grup t, eşleştirilmiş t, tek yönlü ANOVA, "
                                "χ² olumsallık, çoklu regresyon R²) hiçbirine uymuyor; bu araçla hesaplanamaz.",
                 "ambiguous": "Sorudan hangi test ailesinin uygun olduğu anlaşılmıyor."}.get(
            s1["etiket"], f"Test ailesi seçimine güven düşük ({s1['guven']:.2f} < {s1mod.ESIK}).")
        return {"question": question.strip(), "model": settings["model"], "test": None, "mode": None, "params": None,
                "tool_output": None, "tool_calls": [], "sistem1": s1,
                "answer": f"{neden} Karar araştırmacıya bırakılıyor: tasarımı (bağımsız/eşleştirilmiş gruplar, grup sayısı, "
                          f"sonuç değişkeninin türü) netleştirip yeniden sorun. Hesap yapılmadı.",
                "tokens_in": s1["tokens_in"], "tokens_out": s1["tokens_out"],
                "tokens_total": s1["tokens_in"] + s1["tokens_out"], "duration_s": s1["sure_s"]}
    r = anyio.run(_answer_async, question.strip(), settings, s1["etiket"])
    r["sistem1"] = s1
    r["tokens_in"] += s1["tokens_in"]; r["tokens_out"] += s1["tokens_out"]
    r["tokens_total"] = r["tokens_in"] + r["tokens_out"]; r["duration_s"] = round(r["duration_s"] + s1["sure_s"], 3)
    return r


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    as_json = "--json" in argv
    s1 = "--sistem1" in argv
    words = [a for a in argv if a not in ("--json", "--sistem1")]
    if not words:
        sys.stderr.write('Kullanım: gpower-clone-ajan [--json] [--sistem1] "kurgusal klinik soru"\n')
        return 2
    try:
        res = answer(" ".join(words), sistem1=s1)
    except AgentError as e:
        sys.stderr.write(f"Hata: {e}\n")
        return 1
    out = json.dumps(res, ensure_ascii=False) if as_json else res["answer"]
    sys.stdout.buffer.write((out + "\n").encode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
