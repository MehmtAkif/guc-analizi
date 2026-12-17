"""Olcek vektorleri: statsmodels ile 600 vektor (kahin degil, ikinci referans).
statsmodels N'yi kesirli verir; G*Power yukari yuvarlar (ANOVA: grup sayisinin katina; t2: cift toplama)."""
import json, os, random, math
from statsmodels.stats.power import FTestAnovaPower, TTestIndPower, TTestPower, GofChisquarePower, FTestPowerF2
rnd = random.Random(20261017)
OUT = os.path.join(os.path.dirname(__file__), '..', 'tests', 'olcek_vektorleri.jsonl')
rows = []
def add(test, mode, inp, sm):
    rows.append({'id': f'olcek/{test}/{mode}/{len(rows)}', 'input': {'test': test, 'mode': mode, **inp}, 'statsmodels': sm})
an, ti, tp, gc, fp2 = FTestAnovaPower(), TTestIndPower(), TTestPower(), GofChisquarePower(), FTestPowerF2()
def tpow(f, t, a):
    """statsmodels iki kuyruklu gucte uzak kuyrukta NaN donebilir (scipy nct). O zaman yedek referans:
    ust kuyruk alpha/2'de 'larger' gucu (alt kuyruk ~0); kayitta 'yedek' isaretlenir."""
    p = float(f('two-sided' if t == 2 else 'larger', a))
    if p == p: return {'power': p}
    return {'power': float(f('larger', a / 2)), 'yedek': 'statsmodels two-sided NaN; larger @ alpha/2'}
A = [0.01, 0.05, 0.1]; P = [0.8, 0.85, 0.9, 0.95]
for _ in range(200):  # K3 anova: 120 post-hoc + 80 a-priori
    f = round(rnd.uniform(0.1, 0.8), 3); k = rnd.randint(2, 8); a = rnd.choice(A)
    if len(rows) < 120:
        N = k * rnd.randint(3, 60)
        add('anova-oneway', 'post-hoc', {'f': f, 'alpha': a, 'n_total': N, 'groups': k}, {'power': an.power(f, N, a, k)})
    else:
        p = rnd.choice(P)
        add('anova-oneway', 'a-priori', {'f': f, 'alpha': a, 'power': p, 'groups': k}, {'n_kesirli': an.solve_power(f, None, a, p, k)})
for i in range(120):
    d = round(rnd.uniform(0.2, 1.2), 3); a = rnd.choice(A); t = rnd.choice([1, 2])
    n1 = rnd.randint(5, 120); n2 = rnd.randint(5, 120)
    add('t2-indep', 'post-hoc', {'tails': t, 'd': d, 'alpha': a, 'n1': n1, 'n2': n2},
        tpow(lambda alt, al: ti.power(d, n1, al, n2 / n1, alternative=alt), t, a))
for i in range(100):
    dz = round(rnd.uniform(0.2, 1.2), 3); a = rnd.choice(A); t = rnd.choice([1, 2]); N = rnd.randint(4, 150)
    add('t-paired', 'post-hoc', {'tails': t, 'dz': dz, 'alpha': a, 'n_total': N},
        tpow(lambda alt, al: tp.power(dz, N, al, alternative=alt), t, a))
for i in range(100):
    w = round(rnd.uniform(0.1, 0.6), 3); a = rnd.choice(A); df = rnd.randint(1, 10); N = rnd.randint(10, 400)
    add('chi2-contingency', 'post-hoc', {'w': w, 'alpha': a, 'n_total': N, 'df': df}, {'power': gc.power(w, N, a, n_bins=df + 1)})
for i in range(80):
    f2 = round(rnd.uniform(0.02, 0.5), 3); a = rnd.choice(A); p = rnd.randint(1, 10); N = rnd.randint(p + 5, 300)
    add('multireg-r2', 'post-hoc', {'f2': f2, 'alpha': a, 'n_total': N, 'predictors': p},
        {'power': fp2.power(f2, df_num=p, df_denom=N - p - 1, alpha=a, ncc=1)})
with open(OUT, 'w', encoding='utf-8') as fo:
    for r in rows: fo.write(json.dumps(r) + '\n')
print(len(rows), 'olcek vektoru')
