"""Kahin girdi setlerini uretir: oracle/inputs/*.jsonl (deterministik)."""
import json, itertools, os, random
OUT = os.path.join(os.path.dirname(__file__), '..', 'oracle', 'inputs')

def w(name, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(name, len(rows))

def V(i, test, mode, note='', **kw):
    return {'id': f'{test}/{mode}/{i}', 'input': {'test': test, 'mode': mode, **kw}, 'note': note}

# ---- K3 anova-oneway (derin) ----
k3 = []; A = 'anova-oneway'
i = 0
for f, a, p, g in [(0.25,0.05,0.8,3),(0.25,0.05,0.8,4),(0.25,0.05,0.9,3),(0.1,0.05,0.8,3),(0.4,0.05,0.8,3),(0.25,0.01,0.8,2),
                   (0.25,0.05,0.8,2),(0.25,0.05,0.95,7),(0.25,0.05,0.95,10),(0.4,0.01,0.99,6),(0.1,0.001,0.95,4),(0.33,0.05,0.85,3),
                   (0.18,0.05,0.8,5),(0.5,0.05,0.8,3),(0.75,0.05,0.8,3),(1.0,0.05,0.8,3),(1.5,0.05,0.8,3),(2.0,0.05,0.95,4),
                   (5.0,0.05,0.95,3),(10.0,0.05,0.95,2),(0.01,0.05,0.8,3),(0.02,0.05,0.95,5),(0.05,0.01,0.9,2),(0.25,0.05,0.5,3),
                   (0.25,0.05,0.06,3),(0.25,0.05,0.05,3),(0.25,0.05,0.04,3),(0.25,0.2,0.8,3),(0.25,0.5,0.8,3),(0.25,0.05,0.999,3),
                   (0.25,1e-6,0.8,3),(0.3,0.05,0.8,11),(0.3,0.05,0.8,20),(0.8,0.05,0.8,20),(3.0,0.05,0.99,10),(0.2,0.05,0.8,2),
                   (0.6,0.05,0.9,2),(0.123456,0.05,0.8,3),(0.25,0.0499,0.8,3),(0.25,0.05,0.80001,3)]:
    k3.append(V(i, A, 'a-priori', f=f, alpha=a, power=p, groups=g)); i += 1
for f, a, n, g in [(0.25,0.05,100,5),(0.25,0.05,101,5),(0.25,0.05,99,5),(0.25,0.05,6,5),(0.25,0.05,5,5),(0.25,0.05,4,5),
                   (0.25,0.05,3,2),(0.25,0.05,2,2),(0.1,0.05,1000,3),(0.4,0.01,30,3),(0.25,0.05,1000000,3),(2.0,0.05,12,4),
                   (0.25,0.05,7,3),(0.25,0.05,40,2),(0.01,0.05,500,4),(0.25,0.5,50,3)]:
    k3.append(V(i, A, 'post-hoc', f=f, alpha=a, n_total=n, groups=g)); i += 1
for f, q, n, g in [(0.25,1,100,5),(0.25,2,100,5),(0.25,0.5,60,3),(0.1,4,200,3),(0.4,1,30,2),(0.25,1,6,5)]:
    k3.append(V(i, A, 'compromise', f=f, beta_alpha_ratio=q, n_total=n, groups=g)); i += 1
for f, p, n, g in [(0.25,0.95,100,5),(0.25,0.8,60,3),(0.4,0.9,45,3),(0.1,0.8,1000,4),(0.25,0.8,10,2),(1.0,0.99,20,4)]:
    k3.append(V(i, A, 'criterion', f=f, power=p, n_total=n, groups=g)); i += 1
for a, p, n, g in [(0.05,0.95,100,5),(0.05,0.8,60,3),(0.01,0.9,30,2),(0.05,0.8,1000,4),(0.05,0.8,7,3),(0.05,0.05,60,3),(0.05,0.8,6,5)]:
    k3.append(V(i, A, 'sensitivity', alpha=a, power=p, n_total=n, groups=g)); i += 1
# gecersiz / sinir girdiler
for mode, kw, note in [
    ('a-priori', dict(f=0, alpha=0.05, power=0.8, groups=3), 'f=0'),
    ('a-priori', dict(f=-0.25, alpha=0.05, power=0.8, groups=3), 'negatif f'),
    ('a-priori', dict(f=0.25, alpha=0, power=0.8, groups=3), 'alpha=0'),
    ('a-priori', dict(f=0.25, alpha=1, power=0.8, groups=3), 'alpha=1'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=1, groups=3), 'power=1'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0, groups=3), 'power=0'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0.8, groups=1), 'groups=1'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0.8, groups=0), 'groups=0'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0.8, groups=2.5), 'groups ondalik'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0.8, groups=1000), 'cok grup'),
    ('a-priori', dict(f=0.0001, alpha=0.05, power=0.8, groups=3), 'cok kucuk f'),
    ('a-priori', dict(f=0.25, alpha=0.05, power=0.8, groups='abc'), 'sayi degil'),
    ('post-hoc', dict(f=0.25, alpha=0.05, n_total=3, groups=5), 'N<k'),
    ('post-hoc', dict(f=0.25, alpha=0.05, n_total=100.5, groups=5), 'N ondalik'),
    ('post-hoc', dict(f=0, alpha=0.05, n_total=100, groups=5), 'post-hoc f=0'),
    ('compromise', dict(f=0.25, beta_alpha_ratio=0, n_total=100, groups=5), 'q=0'),
    ('criterion', dict(f=0.25, power=0.999999, n_total=10, groups=5), 'criterion uc'),
    ('sensitivity', dict(alpha=0.05, power=0.04, n_total=60, groups=3), 'power<alpha'),
]:
    k3.append(V(i, A, mode, note, **kw)); i += 1
w('10-k3.jsonl', k3)

# ---- diger aileler (orta) ----
o = []; j = 0
T2 = 't2-indep'
for t, d, a, p, r in [(2,0.5,0.05,0.95,1),(2,0.5,0.05,0.8,1),(1,0.5,0.05,0.8,2),(2,0.5,0.05,0.8,2),(2,0.5,0.05,0.8,0.5),(2,0.3,0.05,0.9,3),
                      (1,0.8,0.01,0.95,1.5),(2,0.2,0.05,0.8,0.25),(2,2.0,0.05,0.95,1),(2,5.0,0.05,0.95,1),(2,0.5,0.05,0.8,0.33),
                      (1,0.5,0.05,0.95,10),(2,1.0,0.05,0.8,7),(2,0.5,0.05,0.8,1.37),(2,10.0,0.05,0.8,1),(1,0.5,0.05,0.05,1)]:
    o.append(V(j, T2, 'a-priori', tails=t, d=d, alpha=a, power=p, ratio=r)); j += 1
for t, d, a, n1, n2 in [(2,0.5,0.05,50,50),(2,0.5,0.05,30,60),(1,0.3,0.01,100,80),(2,0.5,0.05,2,2),(2,-0.5,0.05,50,50),(2,0.5,0.05,1,5)]:
    o.append(V(j, T2, 'post-hoc', tails=t, d=d, alpha=a, n1=n1, n2=n2)); j += 1
o.append(V(j, T2, 'compromise', tails=2, d=0.5, beta_alpha_ratio=4, n1=40, n2=60)); j += 1
o.append(V(j, T2, 'criterion', tails=2, d=0.5, power=0.8, n1=40, n2=60)); j += 1
o.append(V(j, T2, 'sensitivity', tails=2, alpha=0.05, power=0.8, n1=40, n2=60)); j += 1
TP = 't-paired'
for t, dz, a, p in [(2,0.5,0.05,0.95),(2,0.5,0.05,0.8),(1,0.2,0.05,0.8),(2,1.5,0.05,0.95),(2,5.0,0.05,0.95),(2,0.1,0.01,0.9)]:
    o.append(V(j, TP, 'a-priori', tails=t, dz=dz, alpha=a, power=p)); j += 1
for t, dz, a, n in [(2,0.5,0.05,30),(1,0.4,0.05,2),(2,0.5,0.05,1)]:
    o.append(V(j, TP, 'post-hoc', tails=t, dz=dz, alpha=a, n_total=n)); j += 1
o.append(V(j, TP, 'compromise', tails=2, dz=0.5, beta_alpha_ratio=2, n_total=30)); j += 1
o.append(V(j, TP, 'criterion', tails=2, dz=0.5, power=0.8, n_total=30)); j += 1
o.append(V(j, TP, 'sensitivity', tails=2, alpha=0.05, power=0.8, n_total=30)); j += 1
C = 'chi2-contingency'
for wv, a, p, df in [(0.3,0.05,0.8,1),(0.1,0.05,0.8,4),(0.5,0.01,0.95,2),(2.0,0.05,0.95,3),(0.3,0.05,0.8,20),(0.05,0.05,0.9,1)]:
    o.append(V(j, C, 'a-priori', w=wv, alpha=a, power=p, df=df)); j += 1
for wv, a, n, df in [(0.3,0.05,50,2),(0.3,0.05,1,1)]:
    o.append(V(j, C, 'post-hoc', w=wv, alpha=a, n_total=n, df=df)); j += 1
o.append(V(j, C, 'compromise', w=0.3, beta_alpha_ratio=2, n_total=80, df=3)); j += 1
o.append(V(j, C, 'criterion', w=0.3, power=0.8, n_total=80, df=3)); j += 1
o.append(V(j, C, 'sensitivity', alpha=0.05, power=0.8, n_total=80, df=3)); j += 1
M = 'multireg-r2'
for f2, a, p, k in [(0.15,0.05,0.8,5),(0.02,0.05,0.8,3),(0.35,0.01,0.9,10),(1.0,0.05,0.95,1),(0.15,0.05,0.8,30)]:
    o.append(V(j, M, 'a-priori', f2=f2, alpha=a, power=p, predictors=k)); j += 1
o.append(V(j, M, 'post-hoc', f2=0.15, alpha=0.05, n_total=50, predictors=5)); j += 1
o.append(V(j, M, 'post-hoc', f2=0.15, alpha=0.05, n_total=6, predictors=5)); j += 1
o.append(V(j, M, 'compromise', f2=0.15, beta_alpha_ratio=2, n_total=60, predictors=4)); j += 1
o.append(V(j, M, 'criterion', f2=0.15, power=0.8, n_total=60, predictors=4)); j += 1
o.append(V(j, M, 'sensitivity', alpha=0.05, power=0.8, n_total=60, predictors=4)); j += 1
w('20-others.jsonl', o)

# ---- REA bulgularini dogrulayan sinir vektorleri ----
s = []; n = 0
def S(test, mode, note, **kw):
    global n
    s.append({'id': f'sinir/{test}/{mode}/{n}', 'input': {'test': test, 'mode': mode, **kw}, 'note': note}); n += 1
S(A, 'post-hoc', 'alpha ust sinir 0.9999999 kabul', f=0.25, alpha=0.9999999, n_total=30, groups=3)
S(A, 'post-hoc', 'alpha 0.99999995 red (mesaj 1 der)', f=0.25, alpha=0.99999995, n_total=30, groups=3)
S(A, 'post-hoc', 'alpha alt sinir 1e-7 kabul', f=0.25, alpha=1e-7, n_total=30, groups=3)
S(A, 'post-hoc', 'alpha 9.9e-8 red', f=0.25, alpha=9.9e-8, n_total=30, groups=3)
S(A, 'post-hoc', 'f=50 kabul', f=50, alpha=0.05, n_total=30, groups=3)
S(A, 'post-hoc', 'f=50.0001 red', f=50.0001, alpha=0.05, n_total=30, groups=3)
S(A, 'a-priori', 'f=1e-6 a priori kabul mu', f=0.000001, alpha=0.05, power=0.8, groups=2)
S(A, 'a-priori', 'f=9e-7 a priori red', f=0.0000009, alpha=0.05, power=0.8, groups=2)
S(A, 'a-priori', 'power 0.9999999 kabul', f=0.25, alpha=0.05, power=0.9999999, groups=3)
S(A, 'compromise', 'q=0.01 kabul', f=0.25, beta_alpha_ratio=0.01, n_total=60, groups=3)
S(A, 'compromise', 'q=100 kabul', f=0.25, beta_alpha_ratio=100, n_total=60, groups=3)
S(A, 'compromise', 'q=100.01 red', f=0.25, beta_alpha_ratio=100.01, n_total=60, groups=3)
S(A, 'a-priori', 'groups 2.4 -> 2 mi', f=0.25, alpha=0.05, power=0.8, groups=2.4)
S(A, 'post-hoc', 'N 100.4 -> 100 mu', f=0.25, alpha=0.05, n_total=100.4, groups=5)
S(A, 'sensitivity', 'N=k+1 uyari', alpha=0.05, power=0.8, n_total=4, groups=3)
S(A, 'criterion', 'kriter, N kat degil', f=0.25, power=0.8, n_total=61, groups=3)
S(A, 'a-priori', 'f=0.005 cok buyuk N', f=0.005, alpha=0.05, power=0.8, groups=3)
S(A, 'a-priori', 'f=0.001', f=0.001, alpha=0.05, power=0.9, groups=4)
S(A, 'a-priori', 'k=50', f=0.25, alpha=0.05, power=0.8, groups=50)
S(A, 'a-priori', 'k=2 alpha cok kucuk', f=0.5, alpha=1e-7, power=0.9999999, groups=2)
T2 = 't2-indep'
S(T2, 'a-priori', 'oran 0.01 kabul', tails=2, d=0.5, alpha=0.05, power=0.8, ratio=0.01)
S(T2, 'a-priori', 'oran 100 kabul', tails=2, d=0.5, alpha=0.05, power=0.8, ratio=100)
S(T2, 'a-priori', 'oran 0.0099 red', tails=2, d=0.5, alpha=0.05, power=0.8, ratio=0.0099)
S(T2, 'a-priori', 'oran 100.01 red', tails=2, d=0.5, alpha=0.05, power=0.8, ratio=100.01)
S(T2, 'a-priori', 'd=1e-5 red', tails=2, d=0.00001, alpha=0.05, power=0.8, ratio=1)
S(T2, 'a-priori', 'negatif d a priori', tails=2, d=-0.5, alpha=0.05, power=0.8, ratio=1)
S(T2, 'a-priori', 'negatif d tek kuyruk', tails=1, d=-0.5, alpha=0.05, power=0.8, ratio=2)
S(T2, 'post-hoc', 'negatif d tek kuyruk', tails=1, d=-0.5, alpha=0.05, n1=50, n2=50)
S(T2, 'post-hoc', 'd=20 kabul', tails=2, d=20, alpha=0.05, n1=3, n2=3)
S(T2, 'post-hoc', 'd=20.01 red', tails=2, d=20.01, alpha=0.05, n1=3, n2=3)
S(T2, 'a-priori', 'oran 3 ', tails=1, d=0.35, alpha=0.05, power=0.9, ratio=3)
S(T2, 'a-priori', 'oran 0.6', tails=2, d=0.4, alpha=0.01, power=0.85, ratio=0.6)
S(T2, 'a-priori', 'oran 1.5 cift', tails=2, d=0.6, alpha=0.05, power=0.9, ratio=1.5)
S(T2, 'a-priori', 'oran 2.5', tails=2, d=0.25, alpha=0.05, power=0.8, ratio=2.5)
S(T2, 'a-priori', 'kucuk d', tails=2, d=0.01, alpha=0.05, power=0.8, ratio=1)
S(T2, 'sensitivity', 'tek kuyruk esitsiz', tails=1, alpha=0.05, power=0.9, n1=20, n2=35)
TP = 't-paired'
S(TP, 'post-hoc', 'N=3 kabul', tails=2, dz=0.5, alpha=0.05, n_total=3)
S(TP, 'a-priori', 'negatif dz', tails=2, dz=-0.5, alpha=0.05, power=0.8)
S(TP, 'a-priori', 'dz 1e-5 red', tails=2, dz=0.00001, alpha=0.05, power=0.8)
S(TP, 'post-hoc', 'dz 10', tails=1, dz=10, alpha=0.05, n_total=3)
S(TP, 'post-hoc', 'dz 10.01', tails=1, dz=10.01, alpha=0.05, n_total=3)
S(TP, 'a-priori', 'kucuk dz', tails=1, dz=0.02, alpha=0.05, power=0.95)
C = 'chi2-contingency'
S(C, 'post-hoc', 'w=0', w=0, alpha=0.05, n_total=50, df=2)
S(C, 'a-priori', 'w=1e-6', w=0.000001, alpha=0.05, power=0.8, df=2)
S(C, 'post-hoc', 'w=100', w=100, alpha=0.05, n_total=5, df=2)
S(C, 'post-hoc', 'w=100.1', w=100.1, alpha=0.05, n_total=5, df=2)
S(C, 'a-priori', 'df=0', w=0.3, alpha=0.05, power=0.8, df=0)
S(C, 'a-priori', 'df=100', w=0.3, alpha=0.05, power=0.8, df=100)
S(C, 'a-priori', 'kucuk w', w=0.01, alpha=0.05, power=0.8, df=3)
M = 'multireg-r2'
S(M, 'post-hoc', 'N=p+2 kabul mu', f2=0.15, alpha=0.05, n_total=7, predictors=5)
S(M, 'post-hoc', 'N=p+1 red', f2=0.15, alpha=0.05, n_total=6, predictors=5)
S(M, 'a-priori', 'predictors 0', f2=0.15, alpha=0.05, power=0.8, predictors=0)
S(M, 'post-hoc', 'f2=0', f2=0, alpha=0.05, n_total=50, predictors=2)
S(M, 'post-hoc', 'f2 buyuk', f2=100, alpha=0.05, n_total=10, predictors=2)
S(M, 'a-priori', 'kucuk f2', f2=0.001, alpha=0.05, power=0.8, predictors=3)
S(M, 'a-priori', 'p=1 buyuk f2', f2=5, alpha=0.05, power=0.95, predictors=1)
w('30-sinir.jsonl', s)
