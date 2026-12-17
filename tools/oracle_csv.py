"""oracle/gpower_vectors.jsonl -> oracle/gpower_vectors.csv (genis tablo)."""
import json, csv, os
B = os.path.join(os.path.dirname(__file__), '..', 'oracle')
rows = [json.loads(l) for l in open(os.path.join(B, 'gpower_vectors.jsonl'), encoding='utf-8') if l.strip()]
IN = ['test', 'mode', 'tails', 'd', 'dz', 'f', 'w', 'f2', 'alpha', 'power', 'beta_alpha_ratio', 'ratio', 'n1', 'n2', 'n_total', 'groups', 'df', 'predictors']
OUT = ['ncp', 'critical_t', 'critical_f', 'critical_chi2', 'df', 'df1', 'df2', 'n1', 'n2', 'n_total', 'actual_power', 'power', 'alpha', 'beta', 'd', 'dz', 'f', 'w', 'f2', 'warning', 'error']
with open(os.path.join(B, 'gpower_vectors.csv'), 'w', newline='', encoding='utf-8') as fo:
    w = csv.writer(fo)
    w.writerow(['id'] + ['in_' + k for k in IN] + ['gp_' + k for k in OUT] + ['screenshot', 'note', 'ts'])
    for r in rows:
        g = r['gpower']
        w.writerow([r['id']] + [r['input'].get(k, '') for k in IN] + [str(g.get(k, '')).replace('\n', ' ') for k in OUT] + [r.get('screenshot') or '', r.get('note', ''), r.get('ts', '')])
print(len(rows), 'satir')
