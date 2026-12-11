#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Item-level read-out for each destination: survey mean, pooled belief mean, gap, rank agreement across origins,
largest origin-specific errors, attenuation in the tails, and the release-date trend. Pool = models named in POOL.
Writes tables/tableM_items.csv and out/items_multi.json."""
import json, os, sys, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp, models_meta as mm
POOL = os.environ['POOL'].split(',') if os.environ.get('POOL') else [m for m in mm.ORDER if mm.META[m]['rel'] >= '2026-09-01']      # default: every model released since 1 September 2026
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
DEST = {'kr': dict(name='Korea', O=list(items.NAT.values()), I=list(items.ACT) + list(items.PROF), nact=len(items.ACT), truth='data/truth_cells.csv',
                   files=['data/beliefs.jsonl', 'data/beliefs_openai.jsonl', 'data/beliefs_google.jsonl'],
                   get=lambda d: (d['model'], items.NAT[int(d['target'])], d['rep'], d['est']) if d.get('est') and d.get('arm') == 'main' else None),
        'jp': dict(name='Japan', O=list(items_jp.NAT.values()), I=list(items_jp.ACT) + list(items_jp.PROF), nact=len(items_jp.ACT), truth='data/jp_truth_cells.csv',
                   files=['data/jp_beliefs_anthropic.jsonl', 'data/jp_beliefs_openai.jsonl', 'data/jp_beliefs_google.jsonl'],
                   get=lambda d: (d['model'], d['target'], d['rep'], d['est']) if d.get('est') and d.get('kind') == 'beliefs' else None)}
RES = {}; rows = []
for key, D in DEST.items():
    O, I = D['O'], D['I']; T = pd.read_csv(D['truth'])
    if 'country' not in T: T['country'] = T.nation.map(items.NAT)
    Tm = T[T['sample'] == 'all'].pivot(index='country', columns='item', values='truth').reindex(index=O, columns=I).values; cube = {}
    for f in D['files']:
        if not os.path.exists(f): continue
        for l in open(f):
            g = D['get'](json.loads(l))
            if g is None: continue
            m, o, rep, est = g; M = cube.setdefault(m, {}).setdefault(rep, np.full((len(O), len(I)), np.nan))
            for k, v in est.items():
                if k in I: M[O.index(o), I.index(k)] = v
    mean = {m: np.mean([v for v in reps.values() if not np.isnan(v).any()], 0) for m, reps in cube.items() if sum(not np.isnan(v).any() for v in reps.values()) >= 2}
    pool = [m for m in POOL if m in mean]; B = np.mean([mean[m] for m in pool], 0); td, bd = dc(Tm), dc(B)
    print(f"\n########## {D['name']} | pool of {len(pool)} models: {', '.join(mm.META[m]['name'] for m in pool)} ##########")
    it = []
    for j, k in enumerate(I):
        rho = stats.spearmanr(B[:, j], Tm[:, j])[0]; it.append(dict(item=k, kind='activity' if j < D['nact'] else 'profile', survey=Tm[:, j].mean(), belief=B[:, j].mean(), gap=B[:, j].mean() - Tm[:, j].mean(), sd_survey=Tm[:, j].std(), sd_belief=B[:, j].std(), rho=rho))
        rows.append([D['name'], k, it[-1]['kind'], f"{Tm[:, j].mean():.1f}", f"{B[:, j].mean():.1f}", f"{it[-1]['gap']:+.1f}", f"{Tm[:, j].std():.1f}", f"{B[:, j].std():.1f}", f"{rho:.2f}"])
    It = pd.DataFrame(it); pd.set_option('display.width', 220); print(It.round(2).to_string(index=False))
    S = pd.DataFrame(dict(origin=np.repeat(O, len(I)), item=np.tile(I, len(O)), survey=Tm.ravel(), belief=B.ravel(), survey_dev=td.ravel(), belief_dev=bd.ravel())); S['err'] = S.belief - S.survey; S['dev_err'] = S.belief_dev - S.survey_dev
    print('\n largest errors in the origin-specific part (belief deviation minus survey deviation, pp):'); print(S.reindex(S.dev_err.abs().sort_values(ascending=False).index).head(12).round(1).to_string(index=False))
    q = np.quantile(td, [0.1, 0.9]); lo, hi = td <= q[0], td >= q[1]
    print(f"\n tails: where the survey deviation is in the top tenth (mean {td[hi].mean():+.1f} pp) the pooled belief deviation is {bd[hi].mean():+.1f}; bottom tenth {td[lo].mean():+.1f} -> {bd[lo].mean():+.1f}")
    slope = {m: float(np.cov(dc(Tm).ravel(), dc(v).ravel(), bias=True)[0, 1] / dc(Tm).var()) for m, v in mean.items()}
    RES[key] = dict(pool=pool, O=O, I=I, T=Tm.tolist(), B=B.tolist(), items=it, tails=dict(top_truth=float(td[hi].mean()), top_belief=float(bd[hi].mean()), bottom_truth=float(td[lo].mean()), bottom_belief=float(bd[lo].mean())), slope=slope,
                    low_rho=[x['item'] for x in it if x['rho'] < 0.3], top_errors=S.reindex(S.dev_err.abs().sort_values(ascending=False).index).head(12).round(2).to_dict('records'))
    print('\n release-date trend of share captured (Spearman):')
    for dev in ('Anthropic', 'OpenAI', 'Google', 'all'):
        ms = [m for m in slope if m in mm.META and (dev == 'all' or mm.META[m]['dev'] == dev)]
        if len(ms) >= 4: r, p = stats.spearmanr([pd.Timestamp(mm.META[m]['rel']).toordinal() for m in ms], [slope[m] for m in ms]); print(f'   {dev:9s} n={len(ms):2d} rho={r:+.2f} p={p:.4f}'); RES[key][f'trend_{dev}'] = dict(n=len(ms), rho=float(r), p=float(p))
pd.DataFrame(rows, columns=['Destination', 'Item', 'Kind', 'Survey mean', 'Belief mean', 'Gap (pp)', 'SD survey', 'SD belief', 'Rank rho']).to_csv('tables/tableM_items.csv', index=False)
json.dump(RES, open('out/items_multi.json', 'w'), indent=1, default=float); print('\nsaved out/items_multi.json')
