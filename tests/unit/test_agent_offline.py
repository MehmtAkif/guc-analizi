"""Ajanin ag gerektirmeyen parcalari (LLM cagrisi yapilmaz, gercek anahtar kullanilmaz)."""
from __future__ import annotations

import pytest

from gpower_clone import agent
from gpower_clone.mcp_server import INPUT_SCHEMA, TOOL_NAME


class _Tool:
    name = TOOL_NAME
    description = "x"
    input_schema = INPUT_SCHEMA


def test_llm_arac_tanimi():
    t = agent._llm_tool(_Tool)
    assert t["type"] == "function" and t["function"]["name"] == "power_analysis"
    props = t["function"]["parameters"]["properties"]
    assert props["alpha"]["type"] == "number" and props["n_total"]["type"] == "integer"
    assert t["function"]["parameters"]["required"] == ["test", "mode"]
    assert INPUT_SCHEMA["properties"]["alpha"]["type"] == ["number", "string"]  # orijinal sema degismedi


def test_kategorik_etki_varsayim_notu():
    q = "Orta etki bekliyoruz, kaç hasta gerekir?"
    note = agent._assumption_note(q, {"test": "t2-indep", "mode": "a-priori", "d": 0.5})
    assert note and "Varsayım" in note and "orta" in note and "d = 0.5" in note


def test_sayi_verildiyse_not_yok():
    q = "Orta etki (d = 0.5) bekliyoruz"
    assert agent._assumption_note(q, {"d": 0.5}) is None
    assert agent._assumption_note("d=0.4 ile kaç hasta?", {"d": 0.4}) is None


def test_ag_hatasi_anlamli(monkeypatch):
    monkeypatch.setattr(agent, "API_URL", "http://127.0.0.1:9/v1/chat/completions")
    monkeypatch.setattr(agent.time, "sleep", lambda s: None)
    settings = {"api_key": "sahte-test-anahtari", "model": "m", "log_path": None}
    with pytest.raises(agent.AgentError) as exc:
        agent._chat([{"role": "user", "content": "x"}], [], settings)
    assert "ulaşılamadı" in str(exc.value) or "zaman" in str(exc.value)


def test_bos_soru():
    with pytest.raises(agent.AgentError):
        agent.answer("   ")


def test_istem_sensitivity_yorum_uyarisi():
    # HALLUCINATIONS.md H-8: model "saptanabilir en kucuk etki"yi ters yorumlamisti; istem bunu acikca yasaklar.
    istem = agent.SYSTEM_PROMPT
    assert "EN KUCUK" in istem and "SAPTANAMAZ" in istem


def test_sistem1_etiket_seti_ve_kapi():
    from gpower_clone import sistem1 as s1
    assert s1.cozumle('{"etiket": "anova-oneway", "guven": 0.92}') == ("anova-oneway", 0.92)
    assert s1.cozumle('{"etiket": "mann-whitney", "guven": 0.99}') == ("ambiguous", 0.0)  # set disi -> kisitlanir
    assert s1.cozumle("bozuk yanit") == ("ambiguous", 0.0)
    assert s1.kapi("anova-oneway", 0.75) is False and s1.kapi("anova-oneway", 0.74) is True
    assert s1.kapi("unsupported", 0.99) is True and s1.kapi("ambiguous", 1.0) is True


def test_bos_ve_kesik_yanit_algilanir():
    # HALLUCINATIONS.md H-10: model 65 536 token akil yurutup bos yanit dondurmustu
    kesik = {"choices": [{"finish_reason": "length", "message": {"content": ""}}]}
    assert agent._bos_ve_kesik(kesik) is True
    assert agent._bos_ve_kesik({"choices": [{"finish_reason": "length", "message": {"content": "kismi"}}]}) is False
    assert agent._bos_ve_kesik({"choices": [{"finish_reason": "stop", "message": {"content": ""}}]}) is False
    assert agent.MAX_TOKENS <= 8192
