"""CLI bicimi (sozlesme Bolum 2) ve MCP esdegerligi (sozlesme Bolum 7)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

import pytest

from conftest import assert_matches
from gpower_clone import cli
from gpower_clone.mcp_server import call_tool_text


def argv_of(inp: dict) -> list[str]:
    out = []
    for k, v in inp.items():
        out += [f"--{k}", str(v)]
    return out


def run_cli(capsys, argv):
    code = cli.main(argv)
    out = capsys.readouterr().out
    return out, code


def test_sozlesme_ornegi(capsys):
    out, code = run_cli(
        capsys, "--test t2-indep --mode a-priori --tails 1 --d 0.5 --alpha 0.05 --power 0.95 --ratio 1".split()
    )
    assert code == 0
    assert out.count("\n") == 1 and out.endswith("\n")
    res = json.loads(out)
    assert_matches(
        res,
        {"ncp": 3.3166248, "critical_t": 1.6536580, "df": 174, "n1": 88, "n2": 88, "n_total": 176, "actual_power": 0.9514254},
    )


def test_hata_cikisi(capsys):
    out, code = run_cli(capsys, "--test anova-oneway --mode a-priori --f 0.25 --alpha 0.05 --power 0.04 --groups 3".split())
    assert code == 2
    res = json.loads(out)
    assert res["code"] == "INCONSISTENT" and res["field"] == "power" and res["error"]


def test_cli_ham_deger_motorda_dogrulanir(capsys):
    out, code = run_cli(capsys, "--test anova-oneway --mode a-priori --f 0.25 --alpha 0.05 --power 0.8 --groups abc".split())
    assert code == 2 and json.loads(out)["code"] == "INVALID_VALUE"


def test_cli_degersiz_bayrak_ve_esittir(capsys):
    out, code = run_cli(capsys, ["--test=anova-oneway", "--mode=post-hoc", "--f=0.25", "--alpha", "0.05", "--n_total", "100", "--groups", "5"])
    assert code == 0 and json.loads(out)["df2"] == 95
    out, code = run_cli(capsys, ["--test", "anova-oneway", "--mode", "post-hoc", "--f", "0.25", "--alpha"])
    assert code == 2 and "error" in json.loads(out)


def test_cli_negatif_deger_bayrak_sanilmaz(capsys):
    out, code = run_cli(capsys, "--test t2-indep --mode post-hoc --tails 1 --d -0.5 --alpha 0.05 --n1 50 --n2 50".split())
    res = json.loads(out)
    assert code == 2 and res["code"] == "OUT_OF_RANGE" and res["field"] == "d"


def test_version(capsys):
    out, code = run_cli(capsys, ["--version"])
    res = json.loads(out)
    assert code == 0 and res["contract_version"] == "1.0.0" and "scipy" in res["engine"]


def test_mcp_esdegerligi_25_vektor(capsys, public_vectors):
    for vec in public_vectors:
        out, code = run_cli(capsys, argv_of(vec["input"]))
        mcp_text = call_tool_text(dict(vec["input"]))
        assert out.rstrip("\n") == mcp_text, vec["id"]
        assert json.loads(out) == json.loads(mcp_text)


def test_mcp_hata_ayni_metin(capsys):
    inp = {"test": "anova-oneway", "mode": "post-hoc", "f": 0.25, "alpha": 0.05, "n_total": 5, "groups": 5}
    out, code = run_cli(capsys, argv_of(inp))
    assert out.rstrip("\n") == call_tool_text(inp)


def _exe(name: str) -> str:
    scripts = os.path.dirname(sys.executable)
    for cand in (name + ".exe", name):
        p = os.path.join(scripts, cand)
        if os.path.exists(p):
            return p
    pytest.skip(f"{name} kurulu degil (pip install -e .)")


def test_gercek_calistirilabilir_ve_sure():
    exe = _exe("gpower-clone")
    t0 = time.perf_counter()
    p = subprocess.run(
        [exe, "--test", "chi2-contingency", "--mode", "a-priori", "--w", "0.3", "--alpha", "0.05", "--power", "0.95", "--df", "5"],
        capture_output=True, text=True, timeout=30,
    )
    dt = time.perf_counter() - t0
    assert p.returncode == 0, p.stderr
    lines = p.stdout.splitlines()
    assert len(lines) == 1
    res = json.loads(lines[0])
    assert res["n_total"] == 220
    assert dt < 2.0, f"cagri {dt:.2f} s surdu"


def test_mcp_stdio_protokolu():
    """MCP sunucusunu gercek stdio istemcisiyle cagir (alt surec)."""
    import anyio
    from mcp import ClientSession, StdioServerParameters, stdio_client

    inp = {"test": "t-paired", "mode": "a-priori", "tails": 1, "dz": 0.5, "alpha": 0.05, "power": 0.95}

    async def go():
        params = StdioServerParameters(command=sys.executable, args=["-m", "gpower_clone.mcp_server"])
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                tools = await s.list_tools()
                assert [t.name for t in tools.tools] == ["power_analysis"]
                res = await s.call_tool("power_analysis", inp)
                return res.content[0].text

    text = anyio.run(go)
    assert text == call_tool_text(inp)
    assert json.loads(text)["n_total"] == 45
