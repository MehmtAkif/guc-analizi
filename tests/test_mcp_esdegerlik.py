"""MCP esdegerligi (sozlesme Bolum 7): 25 acik vektorun her biri icin CLI stdout'u ile MCP power_analysis
metin ciktisi ayni JSON olmali. MCP sunucusu stdio uzerinden gercek bir MCP istemcisiyle cagrilir."""
import asyncio, json, os, shutil, subprocess, sys
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(KOK, '.venv', 'Scripts')
CLI = os.path.join(SCR, 'gpower-clone.exe') if os.path.exists(os.path.join(SCR, 'gpower-clone.exe')) else shutil.which('gpower-clone')
MCP = os.path.join(SCR, 'gpower-clone-mcp.exe') if os.path.exists(os.path.join(SCR, 'gpower-clone-mcp.exe')) else shutil.which('gpower-clone-mcp')
VEK = [json.loads(l) for l in open(os.path.join(KOK, 'tests', 'public_vectors.jsonl'), encoding='utf-8')]
EK = [  # hata yollari da ayni olmali
    {'id': 'hata/eksik', 'input': {'test': 'anova-oneway', 'mode': 'a-priori', 'f': 0.25, 'alpha': 0.05, 'groups': 3}},
    {'id': 'hata/aralik', 'input': {'test': 'anova-oneway', 'mode': 'a-priori', 'f': 0.25, 'alpha': 0.05, 'power': 0.04, 'groups': 3}},
    {'id': 'hata/test', 'input': {'test': 'kruskal', 'mode': 'a-priori'}},
    {'id': 'uyari/kat', 'input': {'test': 'anova-oneway', 'mode': 'post-hoc', 'f': 0.25, 'alpha': 0.05, 'n_total': 101, 'groups': 5}},
]


def cli(inp):
    a = [CLI, '--test', inp['test'], '--mode', inp['mode']]
    for k, v in inp.items():
        if k not in ('test', 'mode'):
            a += ['--' + k, str(v)]
    return json.loads(subprocess.run(a, capture_output=True, text=True, encoding='utf-8').stdout)


async def mcp_hepsi(girdiler):
    params = StdioServerParameters(command=MCP, args=[])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            araclar = [t.name for t in (await s.list_tools()).tools]
            assert araclar == ['power_analysis'], araclar
            out = []
            for inp in girdiler:
                res = await s.call_tool('power_analysis', inp)
                out.append(json.loads(res.content[0].text))
            return out


@pytest.fixture(scope='module')
def mcp_sonuclari():
    return asyncio.run(mcp_hepsi([v['input'] for v in VEK + EK]))


@pytest.mark.parametrize('i', range(len(VEK) + len(EK)), ids=[v['id'] for v in VEK + EK])
def test_cli_mcp_ayni(i, mcp_sonuclari):
    v = (VEK + EK)[i]
    assert cli(v['input']) == mcp_sonuclari[i]
