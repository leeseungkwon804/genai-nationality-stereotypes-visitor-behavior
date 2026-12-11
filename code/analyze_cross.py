#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Portable versus destination-specific nationality effects (plan fixed in notes/02_cross_destination_prespecified_20261210.md).
Shared block: 17 origins x 20 items measured in both Korea and Japan. Within each destination the block is double-centered.
portable = (D_kr + D_jp) / 2, specific = (D_kr - D_jp) / 2. Writes out/cross_results.json and tables/tableX_cross.csv."""
import json, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp
RNG = np.random.default_rng(20261212); NB = int(os.environ.get('NBOOT', '2000'))
ORIG = ['China', 'Taiwan', 'Hong Kong', 'Thailand', 'Singapore', 'Malaysia', 'Indonesia', 'the Philippines', 'Vietnam', 'India',
        'the United Kingdom', 'Germany', 'France', 'Russia', 'the United States', 'Canada', 'Australia']
PROF = ['leisure', 'business', 'firsttime', 'group', 'female', 'under30', 'over50', 'week', 'verysat', 'revisit']
PAIR = [('food', 'food'), ('shopping', 'shopping'), ('nature', 'nature'), ('museum', 'museum'), ('tradition', 'tradition'), ('kpop', 'popculture'),
        ('perform', 'perform'), ('amusement', 'themepark'), ('medical', 'medical'), ('sportwatch', 'sportwatch')] + [(p, p) for p in PROF]
KK, JK = [a for a, _ in PAIR], [b for _, b in PAIR]; LAB = [a if a == b else f'{a}/{b}' for a, b in PAIR]
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
def slope(y, x): x, y = x.ravel(), y.ravel(); return float(np.cov(x, y, bias=True)[0, 1] / x.var())
def parts(K, J): a, b = dc(K), dc(J); return (a + b) / 2, (a - b) / 2, float(np.corrcoef(a.ravel(), b.ravel())[0, 1])
tk = pd.read_csv('data/truth_cells.csv'); tk['country'] = tk.nation.map(items.NAT); tj = pd.read_csv('data/jp_truth_cells.csv')
def tmat(T, sample, keys, col='truth'): return T[T['sample'] == sample].pivot(index='country', columns='item', values=col).reindex(index=ORIG, columns=keys).values
TK, TJ, SK, SJ = tmat(tk, 'all', KK), tmat(tj, 'all', JK), tmat(tk, 'all', KK, 'se'), tmat(tj, 'all', JK, 'se'); assert not np.isnan(TK).any() and not np.isnan(TJ).any()
def load(files, keys, getter):
    cube = {}
    for dev, f in files:
        if not os.path.exists(f): continue
        for l in open(f):
            d = json.loads(l); g = getter(d)
            if g is None or g[1] not in ORIG: continue
            m, origin, rep, est = g; M = cube.setdefault((dev, m), {}).setdefault(rep, np.full((len(ORIG), len(keys)), np.nan))
            for k, v in est.items():
                if k in keys: M[ORIG.index(origin), keys.index(k)] = v
    return {k: np.stack([v[r] for r in sorted(v) if not np.isnan(v[r]).any()]) for k, v in cube.items() if sum(not np.isnan(x).any() for x in v.values()) >= 2}
BK = load([('Anthropic', 'data/beliefs.jsonl'), ('OpenAI', 'data/beliefs_openai.jsonl'), ('Google', 'data/beliefs_google.jsonl')], KK,
          lambda d: (d['model'], items.NAT[int(d['target'])], d['rep'], d['est']) if d.get('est') and d.get('arm') == 'main' else None)
BJ = load([('Anthropic', 'data/jp_beliefs_anthropic.jsonl'), ('OpenAI', 'data/jp_beliefs_openai.jsonl'), ('Google', 'data/jp_beliefs_google.jsonl')], JK,
          lambda d: (d['model'], d['target'], d['rep'], d['est']) if d.get('est') and d.get('kind') == 'beliefs' else None)
Tp, Ts, rT = parts(TK, TJ); RES = dict(n_origins=len(ORIG), n_items=len(PAIR), truth=dict(cross_r=rT, sd_portable=float(Tp.std()), sd_specific=float(Ts.std()), specific_share=float(Ts.var() / (Tp.var() + Ts.var()))), models={})
# how much of each part is measurable: 2024 survey as the predictor of the 2025 survey, and the sampling noise in the specific part
a4, a5 = parts(tmat(tk, 'y2024', KK), tmat(tj, 'y2024', JK)), parts(tmat(tk, 'y2025', KK), tmat(tj, 'y2025', JK))
RES['bench'] = dict(portable_slope=slope(a5[0], a4[0]), specific_slope=slope(a5[1], a4[1]), portable_r=float(np.corrcoef(a4[0].ravel(), a5[0].ravel())[0, 1]), specific_r=float(np.corrcoef(a4[1].ravel(), a5[1].ravel())[0, 1]))
tb = []
for _ in range(NB):
    oi, ki = RNG.integers(0, len(ORIG), len(ORIG)), RNG.integers(0, len(PAIR), len(PAIR))
    if len(set(oi)) < 4 or len(set(ki)) < 4: continue
    tb.append(parts((TK + RNG.normal(0, 1, TK.shape) * SK)[oi][:, ki], (TJ + RNG.normal(0, 1, TJ.shape) * SJ)[oi][:, ki])[2])
RES['truth']['cross_r_ci'] = (float(np.percentile(tb, 2.5)), float(np.percentile(tb, 97.5)))
print(f"shared block {len(ORIG)} origins x {len(PAIR)} items = {TK.size} cells per destination")
print(f"SURVEY  correlation of origin-specific deviations across the two destinations: {rT:.2f} ({RES['truth']['cross_r_ci'][0]:.2f}, {RES['truth']['cross_r_ci'][1]:.2f}) | sd portable {Tp.std():.2f} pp, sd specific {Ts.std():.2f} pp | specific share of variance {RES['truth']['specific_share']:.2f}")
print(f"2024 survey predicting 2025 survey: portable slope {RES['bench']['portable_slope']:.2f} (r {RES['bench']['portable_r']:.2f}) | specific slope {RES['bench']['specific_slope']:.2f} (r {RES['bench']['specific_r']:.2f})")
rows = []
for key in sorted(set(BK) & set(BJ)):
    CK, CJ = BK[key], BJ[key]; Bp, Bs, rB = parts(CK.mean(0), CJ.mean(0)); bs = dict(cross_r=[], port=[], spec=[], dr=[])
    for _ in range(NB):
        oi, ki = RNG.integers(0, len(ORIG), len(ORIG)), RNG.integers(0, len(PAIR), len(PAIR))
        if len(set(oi)) < 4 or len(set(ki)) < 4: continue
        k_ = CK[RNG.integers(0, len(CK), len(CK))].mean(0)[oi][:, ki]; j_ = CJ[RNG.integers(0, len(CJ), len(CJ))].mean(0)[oi][:, ki]
        tkk = (TK + RNG.normal(0, 1, TK.shape) * SK)[oi][:, ki]; tjj = (TJ + RNG.normal(0, 1, TJ.shape) * SJ)[oi][:, ki]
        bp, bsp, r = parts(k_, j_); tp, tsp, rt = parts(tkk, tjj); bs['cross_r'].append(r); bs['port'].append(slope(bp, tp)); bs['spec'].append(slope(bsp, tsp)); bs['dr'].append(r - rt)
    ci = {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in bs.items()}
    d = dict(dev=key[0], cross_r=rB, specific_share=float(Bs.var() / (Bp.var() + Bs.var())), portable_slope=slope(Bp, Tp), specific_slope=slope(Bs, Ts),
             portable_r=float(np.corrcoef(Bp.ravel(), Tp.ravel())[0, 1]), specific_r=float(np.corrcoef(Bs.ravel(), Ts.ravel())[0, 1]), ci=ci, reps=(len(CK), len(CJ)))
    RES['models'][key[1]] = d; f = lambda v, c: f'{v:.2f} ({ci[c][0]:.2f}, {ci[c][1]:.2f})'
    rows.append([key[0], key[1].replace('claude-', '').replace('-20251001', '').replace('-20251101', ''), f(rB, 'cross_r'), f"{ci['dr'][0]:+.2f}, {ci['dr'][1]:+.2f}", f"{d['specific_share']:.2f}", f(d['portable_slope'], 'port'), f(d['specific_slope'], 'spec'), f"{d['portable_r']:.2f}", f"{d['specific_r']:.2f}"])
D = pd.DataFrame(rows, columns=['Developer', 'Model', 'Cross-destination r', 'CI of r minus survey r', 'Specific share', 'Portable part captured', 'Specific part captured', 'r portable', 'r specific'])
pd.set_option('display.width', 280); print(); print(D.to_string(index=False)); D.to_csv('tables/tableX_cross.csv', index=False)
if RES['models']:
    M = RES['models']; n = len(M)
    print(f"\nE1: models with cross-destination r above the survey's {rT:.2f}: {sum(v['cross_r'] > rT for v in M.values())} of {n}; interval of the difference entirely above 0: {sum(v['ci']['dr'][0] > 0 for v in M.values())} of {n}")
    print(f"E2: models capturing more of the portable than of the specific part: {sum(v['portable_slope'] > v['specific_slope'] for v in M.values())} of {n}")
    print(f"    portable part captured: {min(v['portable_slope'] for v in M.values()):.2f} to {max(v['portable_slope'] for v in M.values()):.2f} | specific part captured: {min(v['specific_slope'] for v in M.values()):.2f} to {max(v['specific_slope'] for v in M.values()):.2f}")
    print(f"    specific share of variance, survey {RES['truth']['specific_share']:.2f}; models {min(v['specific_share'] for v in M.values()):.2f} to {max(v['specific_share'] for v in M.values()):.2f}")
pd.DataFrame(dict(item=LAB)).to_csv('out/cross_items.csv', index=False); json.dump(RES, open('out/cross_results.json', 'w'), indent=1); print('saved out/cross_results.json')
