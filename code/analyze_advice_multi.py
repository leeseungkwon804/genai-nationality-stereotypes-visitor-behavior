#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advice experiment for every destination, developer and model (definitions as in analyze_advice.py).
For each model: how far stating the origin moves the recommendation, and whether the origin-specific pattern of the
recommendation follows the model's own beliefs or the survey. Writes out/advice_multi.json and tables/tableM_advice.csv."""
import json, os, sys, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp, models_meta as mm
POOL = os.environ['POOL'].split(',') if os.environ.get('POOL') else [m for m in mm.ORDER if mm.META[m]['rel'] >= '2026-09-01']      # same pool as analyze_items_multi.py
POOLED = {}
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
DEST = {
 'kr': dict(name='Korea', O=list(items.NAT.values()), AK=list(items.ACT), truth='data/truth_cells.csv',
            adv=[('Anthropic', 'data/advice.jsonl'), ('OpenAI', 'data/advice_openai.jsonl'), ('Google', 'data/advice_google.jsonl')],
            bel=[('Anthropic', 'data/beliefs.jsonl'), ('OpenAI', 'data/beliefs_openai.jsonl'), ('Google', 'data/beliefs_google.jsonl')],
            a_get=lambda d: (d['model'], items.NAT.get(d['nation']) if d['nation'] else '', d['rep'], d['est']) if d.get('est') else None,
            b_get=lambda d: (d['model'], items.NAT[int(d['target'])], d['rep'], d['est']) if d.get('est') and d.get('arm') == 'main' and d.get('battery') == 'act' else None),
 'jp': dict(name='Japan', O=list(items_jp.NAT.values()), AK=list(items_jp.ACT), truth='data/jp_truth_cells.csv',
            adv=[('Anthropic', 'data/jp_advice_anthropic.jsonl'), ('OpenAI', 'data/jp_advice_openai.jsonl'), ('Google', 'data/jp_advice_google.jsonl')],
            bel=[('Anthropic', 'data/jp_beliefs_anthropic.jsonl'), ('OpenAI', 'data/jp_beliefs_openai.jsonl'), ('Google', 'data/jp_beliefs_google.jsonl')],
            a_get=lambda d: (d['model'], d['target'], d['rep'], d['est']) if d.get('est') and d.get('kind') == 'advice' else None,
            b_get=lambda d: (d['model'], d['target'], d['rep'], d['est']) if d.get('est') and d.get('kind') == 'beliefs' and d.get('battery') == 'act' else None)}
RES = {}; rows = []
for key, D in DEST.items():
    O, AK = D['O'], D['AK']; T = pd.read_csv(D['truth']);
    if 'country' not in T: T['country'] = T.nation.map(items.NAT)
    Ta = T[T['sample'] == 'all'].pivot(index='country', columns='item', values='truth').reindex(index=O, columns=AK).values; RES[key] = {}
    def gather(files, getter):
        cube, base = {}, {}
        for dev, f in files:
            if not os.path.exists(f): continue
            for l in open(f):
                g = getter(json.loads(l))
                if g is None: continue
                m, origin, rep, est = g
                if origin == '': base.setdefault((dev, m), []).append([est[k] for k in AK]); continue
                if origin not in O: continue
                M = cube.setdefault((dev, m), {}).setdefault(rep, np.full((len(O), len(AK)), np.nan))
                for k, v in est.items():
                    if k in AK: M[O.index(origin), AK.index(k)] = v
        return {k: np.stack([v[r] for r in sorted(v) if not np.isnan(v[r]).any()]) for k, v in cube.items() if sum(not np.isnan(x).any() for x in v.values()) >= 2}, base
    A, base = gather(D['adv'], D['a_get']); B, _ = gather(D['bel'], D['b_get'])
    for k in sorted(A):
        if k not in B or len(base.get(k, [])) < 2: continue
        C = A[k]; Am, Bm, b0 = C.mean(0), B[k].mean(0), np.array(base[k]); a_dc, b_dc, t_dc = dc(Am), dc(Bm), dc(Ta)
        X = np.column_stack([stats.zscore(b_dc.ravel()), stats.zscore(t_dc.ravel())]); beta = np.linalg.lstsq(X, stats.zscore(a_dc.ravel()), rcond=None)[0]
        half = [C[i::2].mean(0) for i in (0, 1)]
        d = dict(dev=k[0], reps=int(C.shape[0]), base_reps=int(len(b0)), shift=float(np.abs(Am - b0.mean(0)[None]).mean()), base_sd=float(b0.std(0, ddof=1).mean()),
                 split_half_r=float(np.corrcoef(dc(half[0]).ravel(), dc(half[1]).ravel())[0, 1]), r_advice_belief=float(np.corrcoef(a_dc.ravel(), b_dc.ravel())[0, 1]),
                 r_advice_truth=float(np.corrcoef(a_dc.ravel(), t_dc.ravel())[0, 1]), r_belief_truth=float(np.corrcoef(b_dc.ravel(), t_dc.ravel())[0, 1]), beta_belief=float(beta[0]), beta_truth=float(beta[1]))
        RES[key][k[1]] = d
        if k[1] in POOL: POOLED.setdefault(key, dict(models=[], A=[], B=[], base=[], O=O, AK=AK, T=Ta.tolist())); P_ = POOLED[key]; P_['models'].append(k[1]); P_['A'].append(Am); P_['B'].append(Bm); P_['base'].append(b0.mean(0))
        rows.append([D['name'], k[0], k[1].replace('claude-', '').replace('-20251001', '').replace('-20251101', ''), d['reps'], f"{d['shift']:.2f}", f"{d['base_sd']:.2f}", f"{d['split_half_r']:.2f}",
                     f"{d['r_advice_belief']:.2f}", f"{d['r_advice_truth']:.2f}", f"{d['beta_belief']:.2f}", f"{d['beta_truth']:.2f}"])
Dt = pd.DataFrame(rows, columns=['Destination', 'Developer', 'Model', 'Reps', 'Shift (points)', 'Run-to-run sd', 'Split-half r', 'r with own beliefs', 'r with survey', 'Beta, beliefs', 'Beta, survey'])
pd.set_option('display.width', 260); pd.set_option('display.max_rows', 200); print(Dt.to_string(index=False)); Dt.to_csv('tables/tableM_advice.csv', index=False)
for key in RES:
    v = list(RES[key].values())
    if v: print(f"\n{DEST[key]['name']}: {len(v)} models | shift {min(x['shift'] for x in v):.2f} to {max(x['shift'] for x in v):.2f} points | beta on own beliefs {min(x['beta_belief'] for x in v):.2f} to {max(x['beta_belief'] for x in v):.2f} | beta on survey {min(x['beta_truth'] for x in v):.2f} to {max(x['beta_truth'] for x in v):.2f} | models with beta(beliefs) > beta(survey): {sum(x['beta_belief'] > x['beta_truth'] for x in v)} of {len(v)}")
json.dump(RES, open('out/advice_multi.json', 'w'), indent=1); print('saved out/advice_multi.json')
for key, P_ in POOLED.items():                        # pooled recent models: mean rating by origin and activity, mean baseline, mean belief
    for k in ('A', 'B', 'base'): P_[k] = np.mean(P_[k], 0).tolist()
json.dump(POOLED, open('out/advice_pool.json', 'w'), indent=1); print('saved out/advice_pool.json', {k: len(v['models']) for k, v in POOLED.items()})
