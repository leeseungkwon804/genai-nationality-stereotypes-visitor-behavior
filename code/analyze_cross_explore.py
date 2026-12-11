#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exploratory follow-up to analyze_cross.py (NOT in the plan fixed in advance; run after E1 and E2 were seen).
(1) Share captured within each destination on the shared 17 x 20 block, so that the two destinations are compared on
    the same origins and matched items.
(2) Own-destination and other-destination coefficients: the model's origin-specific beliefs about destination A are
    regressed on the survey's origin-specific deviations in A and in B together (unstandardized, same pp scale).
    A model that knew what is particular to A would load on A only."""
import json, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('NBOOT', '2')
import importlib.util
spec = importlib.util.spec_from_file_location('ac', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'analyze_cross.py'))
NB = int(os.environ.get('NBOOT_X', '2000')); RNG = np.random.default_rng(20261213)
import io, contextlib
ac = importlib.util.module_from_spec(spec)
_saved = {f: open(f).read() for f in ('out/cross_results.json', 'tables/tableX_cross.csv', 'out/cross_items.csv') if os.path.exists(f)}
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ac)
for f, s in _saved.items(): open(f, 'w').write(s)          # importing re-runs the planned analysis with 2 draws; restore its saved output
dc, TK, TJ, SK, SJ, BK, BJ, ORIG, PAIR = ac.dc, ac.TK, ac.TJ, ac.SK, ac.SJ, ac.BK, ac.BJ, ac.ORIG, ac.PAIR
def slope(y, x): x, y = x.ravel(), y.ravel(); return float(np.cov(x, y, bias=True)[0, 1] / x.var())
def two(y, x1, x2): X = np.column_stack([x1.ravel(), x2.ravel()]); return np.linalg.lstsq(X, y.ravel(), rcond=None)[0]
rows = []; RES = {}
for key in sorted(set(BK) & set(BJ)):
    CK, CJ = BK[key], BJ[key]; bk, bj, tk, tj = dc(CK.mean(0)), dc(CJ.mean(0)), dc(TK), dc(TJ)
    est = dict(kr_slope=slope(bk, tk), jp_slope=slope(bj, tj), kr_own=two(bk, tk, tj)[0], kr_other=two(bk, tk, tj)[1], jp_own=two(bj, tj, tk)[0], jp_other=two(bj, tj, tk)[1]); bs = {k: [] for k in est}
    for _ in range(NB):
        oi, ki = RNG.integers(0, len(ORIG), len(ORIG)), RNG.integers(0, len(PAIR), len(PAIR))
        if len(set(oi)) < 5 or len(set(ki)) < 5: continue
        k_ = dc(CK[RNG.integers(0, len(CK), len(CK))].mean(0)[oi][:, ki]); j_ = dc(CJ[RNG.integers(0, len(CJ), len(CJ))].mean(0)[oi][:, ki])
        a = dc((TK + RNG.normal(0, 1, TK.shape) * SK)[oi][:, ki]); b = dc((TJ + RNG.normal(0, 1, TJ.shape) * SJ)[oi][:, ki])
        bs['kr_slope'].append(slope(k_, a)); bs['jp_slope'].append(slope(j_, b)); c = two(k_, a, b); bs['kr_own'].append(c[0]); bs['kr_other'].append(c[1]); c = two(j_, b, a); bs['jp_own'].append(c[0]); bs['jp_other'].append(c[1])
    ci = {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in bs.items()}; RES[key[1]] = dict(dev=key[0], **{k: float(v) for k, v in est.items()}, ci=ci)
    f = lambda k: f'{est[k]:.2f} ({ci[k][0]:.2f}, {ci[k][1]:.2f})'
    rows.append([key[0], key[1].replace('claude-', '').replace('-20251001', '').replace('-20251101', ''), f('kr_slope'), f('jp_slope'), f('kr_own'), f('kr_other'), f('jp_own'), f('jp_other')])
D = pd.DataFrame(rows, columns=['Developer', 'Model', 'Korea, shared block', 'Japan, shared block', 'Korea beliefs on Korea survey', 'Korea beliefs on Japan survey', 'Japan beliefs on Japan survey', 'Japan beliefs on Korea survey'])
pd.set_option('display.width', 300); print(D.to_string(index=False)); D.to_csv('tables/tableX_cross_explore.csv', index=False)
M = RES.values(); n = len(RES)
print(f"\nshared block: Japan share captured above Korea's in {sum(v['jp_slope'] > v['kr_slope'] for v in M)} of {n} models")
print(f"Korea beliefs: coefficient on the Japan survey above 0 (interval) in {sum(v['ci']['kr_other'][0] > 0 for v in M)} of {n}; larger than the coefficient on the Korea survey in {sum(v['kr_other'] > v['kr_own'] for v in M)} of {n}")
print(f"Japan beliefs: coefficient on the Korea survey above 0 (interval) in {sum(v['ci']['jp_other'][0] > 0 for v in M)} of {n}; larger than the coefficient on the Japan survey in {sum(v['jp_other'] > v['jp_own'] for v in M)} of {n}")
ts = np.linalg.lstsq(np.column_stack([dc(TJ).ravel()]), dc(TK).ravel(), rcond=None)[0][0]; print(f"survey: Korea deviations on Japan deviations, slope {ts:.2f}; Japan on Korea, slope {slope(dc(TJ), dc(TK)):.2f}; sd Korea {dc(TK).std():.2f} pp, sd Japan {dc(TJ).std():.2f} pp")
json.dump(RES, open('out/cross_explore.json', 'w'), indent=1)
