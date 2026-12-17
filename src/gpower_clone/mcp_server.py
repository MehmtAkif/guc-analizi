"""MCP sunucusu (SPEC 6, sozlesme Bolum 7): tek arac `power_analysis`.

Motoru dogrudan (ayni surecte, ayni fonksiyonla) cagirir; arac ciktisi CLI'nin stdout JSON'u ile
birebir ayni metindir (hata JSON'u dahil). Calistirma: `gpower-clone-mcp` (stdio).
"""
from __future__ import annotations

from typing import Any

from .engine import dumps, run_text

TOOL_NAME = "power_analysis"

TOOL_DESCRIPTION = (
    "G*Power 3.1.9.7 davranisini hedefleyen istatistiksel guc analizi (sozlesme 1.0.0). "
    "Dort buyuklukten (alpha, power, orneklem, etki buyuklugu) ucunu verip dorduncusunu hesaplar. "
    "test: t2-indep (iki bagimsiz grup ortalamasi, etki d, n1/n2, a-priori'de ratio=N2/N1), "
    "t-paired (eslestirilmis/once-sonra, etki dz, n_total=cift sayisi), "
    "anova-oneway (tek yonlu ANOVA, etki f, groups), chi2-contingency (capraz tablo ki-kare, etki w, df), "
    "multireg-r2 (coklu regresyon R2, etki f2, predictors). "
    "mode: a-priori (gerekli N; alanlar: etki, alpha, power [+ratio/groups/df/predictors]), "
    "post-hoc (ulasilan guc; etki, alpha, orneklem), compromise (beta_alpha_ratio ile alpha ve guc), "
    "criterion (gerekli alpha; etki, power, orneklem), sensitivity (saptanabilir en kucuk etki; alpha, power, orneklem). "
    "t testlerinde tails (1 ya da 2) zorunlu. Varsayilan deger yoktur: modun her alani acikca verilmeli; "
    "modla ilgisiz alan hatadir. Cikti tek satir JSON metnidir; hata durumunda {error, code, field}."
)

_NUM = {"type": ["number", "string"]}
_INT = {"type": ["integer", "string"]}

INPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "test": {"type": "string", "enum": ["t2-indep", "t-paired", "anova-oneway", "chi2-contingency", "multireg-r2"]},
        "mode": {"type": "string", "enum": ["a-priori", "post-hoc", "compromise", "criterion", "sensitivity"]},
        "tails": {**_INT, "description": "1 (yonlu hipotez) ya da 2 (yalnizca fark); yalnizca t testleri"},
        "alpha": {**_NUM, "description": "I. tip hata olasiligi, 0-1"},
        "power": {**_NUM, "description": "hedef guc (1-beta), 0-1"},
        "beta_alpha_ratio": {**_NUM, "description": "yalnizca compromise: beta/alpha orani"},
        "d": {**_NUM, "description": "t2-indep etki buyuklugu (Cohen d)"},
        "dz": {**_NUM, "description": "t-paired etki buyuklugu (dz)"},
        "f": {**_NUM, "description": "anova-oneway etki buyuklugu (Cohen f)"},
        "w": {**_NUM, "description": "chi2-contingency etki buyuklugu (Cohen w)"},
        "f2": {**_NUM, "description": "multireg-r2 etki buyuklugu (Cohen f2)"},
        "ratio": {**_NUM, "description": "t2-indep a-priori: N2/N1 dagitim orani"},
        "n1": {**_INT, "description": "t2-indep grup 1 orneklemi"},
        "n2": {**_INT, "description": "t2-indep grup 2 orneklemi"},
        "n_total": {**_INT, "description": "toplam orneklem (t-paired: cift sayisi)"},
        "groups": {**_INT, "description": "anova-oneway grup sayisi"},
        "df": {**_INT, "description": "chi2-contingency serbestlik derecesi (girdi)"},
        "predictors": {**_INT, "description": "multireg-r2 yordayici sayisi"},
    },
    "required": ["test", "mode"],
    "additionalProperties": True,  # bilinmeyen alanlari motor UNKNOWN_PARAM ile reddeder
}


def call_tool_text(args: dict | None) -> str:
    """`power_analysis` aracinin metin ciktisi (CLI stdout'u ile ayni JSON metni, satir sonu haric)."""
    text, _code = run_text(dict(args or {}))
    return text


def build_server():
    import mcp.types as types
    from mcp.server.lowlevel import Server

    from . import __version__

    tool = types.Tool(name=TOOL_NAME, description=TOOL_DESCRIPTION, input_schema=INPUT_SCHEMA)

    async def on_list_tools(ctx, params):
        return types.ListToolsResult(tools=[tool])

    async def on_call_tool(ctx, params):
        if params.name != TOOL_NAME:
            text = dumps({"error": f"bilinmeyen arac: {params.name}", "code": "UNSUPPORTED", "field": "name"})
            return types.CallToolResult(content=[types.TextContent(type="text", text=text)], is_error=True)
        text, code = run_text(dict(params.arguments or {}))
        return types.CallToolResult(content=[types.TextContent(type="text", text=text)], is_error=code != 0)

    return Server(
        "gpower-clone",
        version=__version__,
        instructions="Tek arac: power_analysis. Hesap motoru gpower-clone CLI ile ayni; cikti ayni JSON metni.",
        on_list_tools=on_list_tools,
        on_call_tool=on_call_tool,
    )


async def _serve() -> None:
    from mcp.server.stdio import stdio_server

    server = build_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> None:
    import anyio

    anyio.run(_serve)


if __name__ == "__main__":  # pragma: no cover
    main()
