"""oracle/inputs/*.jsonl -> G*Power GUI -> oracle/gpower_vectors.jsonl + .csv + screenshots.
Kullanim: python tools/oracle_run.py oracle/inputs/k3.jsonl [--shots]"""
import sys, json, os, csv, time
sys.path.insert(0, os.path.dirname(__file__))
from gpgui import GPower

TEST = {
    't2-indep': ('t tests', 'Means: Difference between two independent means (two groups)'),
    't-paired': ('t tests', 'Means: Difference between two dependent means (matched pairs)'),
    'anova-oneway': ('F tests', 'ANOVA: Fixed effects, omnibus, one-way'),
    'chi2-contingency': ('χ² tests', 'Goodness-of-fit tests: Contingency tables'),
    'multireg-r2': ('F tests', 'Linear multiple regression: Fixed model, R² deviation from zero'),
}
MODE = {'a-priori': 'A priori', 'post-hoc': 'Post hoc', 'compromise': 'Compromise', 'criterion': 'Criterion', 'sensitivity': 'Sensitivity'}
IN_LABEL = {
    'tails': ['Tail(s)'], 'd': ['Effect size d'], 'dz': ['Effect size dz'], 'f': ['Effect size f'], 'w': ['Effect size w'],
    'f2': ['Effect size f²'], 'alpha': ['α err prob'], 'power': ['Power (1-β err prob)'], 'ratio': ['Allocation ratio N2/N1'],
    'n1': ['Sample size group 1'], 'n2': ['Sample size group 2'], 'n_total': ['Total sample size'], 'groups': ['Number of groups'],
    'df': ['Df'], 'predictors': ['Number of predictors'], 'beta_alpha_ratio': ['β/α ratio'],
}
OUT_LABEL = {
    'Noncentrality parameter δ': 'ncp', 'Noncentrality parameter λ': 'ncp', 'Critical t': 'critical_t', 'Critical F': 'critical_f',
    'Critical χ²': 'critical_chi2', 'Df': 'df', 'Numerator df': 'df1', 'Denominator df': 'df2', 'Sample size group 1': 'n1',
    'Sample size group 2': 'n2', 'Total sample size': 'n_total', 'Actual power': 'actual_power', 'Power (1-β err prob)': 'power',
    'α err prob': 'alpha', 'β err prob': 'beta', 'Effect size d': 'd', 'Effect size dz': 'dz', 'Effect size f': 'f',
    'Effect size w': 'w', 'Effect size f²': 'f2',
}
INT = {'n1', 'n2', 'n_total', 'df', 'df1', 'df2'}

def num(k, s):
    try:
        return int(s) if k in INT else float(s)
    except ValueError:
        return s

def main():
    src = sys.argv[1]; shots = '--shots' in sys.argv
    base = os.path.join(os.path.dirname(__file__), '..', 'oracle')
    os.makedirs(os.path.join(base, 'screenshots'), exist_ok=True)
    rows = [json.loads(l) for l in open(src, encoding='utf-8') if l.strip()]
    outp = os.path.join(base, 'gpower_vectors.jsonl')
    done = set()
    if os.path.exists(outp):
        done = {json.loads(l)['id'] for l in open(outp, encoding='utf-8') if l.strip()}
    g = GPower(); cur = None
    try:
        with open(outp, 'a', encoding='utf-8') as fo:
            for r in rows:
                if r['id'] in done: continue
                inp = r['input']; key = (inp['test'], inp['mode'])
                if key != cur:
                    fam, tst = TEST[inp['test']]; g.setup(fam, tst, MODE[inp['mode']]); cur = key
                for k, v in inp.items():
                    if k in ('test', 'mode'): continue
                    labels = IN_LABEL[k]
                    if k == 'tails': v = 'One' if int(v) == 1 else 'Two'
                    g.set_input(labels[0], v, exact=True)
                vals, msgs = g.calculate()
                shot = None
                if shots:
                    shot = f"screenshots/{r['id'].replace('/', '__').replace(':', '_')}.png"; g.screenshot(os.path.join(base, shot))  # pencere kapandiktan sonra
                g.dismiss()
                computed = vals and all(v not in ('~', '?', '') for v in vals.values())
                if computed:
                    exp = {OUT_LABEL.get(k, k): num(OUT_LABEL.get(k, k), v) for k, v in vals.items()}
                    if msgs: exp['warning'] = ' | '.join(msgs)
                else:
                    exp = {'error': ' | '.join(msgs) or 'NO_OUTPUT'}
                rec = {'id': r['id'], 'input': inp, 'gpower': exp, 'raw': vals, 'screenshot': shot,
                       'note': r.get('note', ''), 'ts': time.strftime('%Y-%m-%dT%H:%M:%S')}
                fo.write(json.dumps(rec, ensure_ascii=False) + '\n'); fo.flush()
                print(r['id'], json.dumps(exp, ensure_ascii=False))
    finally:
        g.close()

if __name__ == '__main__':
    main()
