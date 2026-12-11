#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Main analysis. Accuracy of model beliefs about visitors by origin, decomposed after Cronbach (1955):
  elevation            grand-mean bias
  item accuracy        do beliefs track how common each item is (item means)
  origin accuracy      do beliefs track which origins score higher overall (origin means)
  differential accuracy  after removing both sets of means (double centering): does the model know which
                         origins do more or less of which item?  r = pattern, sd ratio = how much it
                         differentiates, slope = r x sd ratio (0 blind, 1 accurate, >1 exaggerated)
Intervals: bootstrap over origins and items jointly, with truth redrawn from its sampling error and model
repetitions resampled.  Writes out/main_results.json and prints the tables used in the manuscript."""
import json, sys, os, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, ACT, PROF
RNG = np.random.default_rng(20261210); NB = int(os.environ.get('NBOOT', '2000'))
REL = {'claude-haiku-4-5-20251001': '2025-10-15', 'claude-opus-4-5-20251101': '2025-11-24', 'claude-opus-4-6': '2026-02-04', 'claude-sonnet-4-6': '2026-02-17',
       'claude-opus-4-7': '2026-04-14', 'claude-opus-4-8': '2026-05-28', 'claude-fable-5': '2026-06-07', 'claude-sonnet-5': '2026-06-29', 'claude-opus-5': '2026-07-24',
       'claude-fable-5-1': '2026-08-28', 'claude-opus-5-5': '2026-09-21', 'claude-sonnet-5-5': '2026-09-28', 'claude-haiku-5-5': '2026-10-07', 'claude-fable-5-2': '2026-11-09'}
NAME = {k: k.replace('claude-', '').replace('-20251001', '').replace('-20251101', '') for k in REL}
MODELS = list(REL); CUR = ['claude-haiku-5-5', 'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-fable-5-2']
ORIG = list(NAT); AK, PK = list(ACT), list(PROF); ITEMS = AK + PK
TC = pd.read_csv('data/truth_cells.csv')
def tmat(sample, items=ITEMS, col='truth'):
    s = TC[TC['sample'] == sample].pivot(index='nation', columns='item', values=col); return s.reindex(index=ORIG, columns=items)
T, TSE = tmat('all'), tmat('all', col='se')
B = [json.loads(l) for l in open('data/beliefs.jsonl')]; B = [b for b in B if b.get('est')]
def cube(arm, model, items):
    """reps x origins x items array (nan where a rep is missing)"""
    if arm == 'byitem':
        recs = [b for b in B if b['arm'] == 'byitem' and b['model'] == model and b['target'] in items]; reps = sorted({b['rep'] for b in recs})
        C = np.full((len(reps), len(ORIG), len(items)), np.nan)
        for b in recs:
            for o, v in b['est'].items(): C[reps.index(b['rep']), ORIG.index(int(o)), items.index(b['target'])] = v
        return C
    recs = [b for b in B if b['arm'] == arm and b['model'] == model]; reps = sorted({b['rep'] for b in recs})
    C = np.full((max(len(reps), 1), len(ORIG), len(items)), np.nan)
    for b in recs:
        for k, v in b['est'].items():
            if k in items: C[reps.index(b['rep']), ORIG.index(int(b['target'])), items.index(k)] = v
    return C
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
def comps(Bm, Tm):
    x, y = dc(Tm).ravel(), dc(Bm).ravel(); r = np.corrcoef(x, y)[0, 1]; sdr = y.std() / x.std()
    return dict(elev=float(Bm.mean() - Tm.mean()), mae=float(np.abs(Bm - Tm).mean()), item_r=float(np.corrcoef(Bm.mean(0), Tm.mean(0))[0, 1]),
                item_slope=float(np.polyfit(Tm.mean(0), Bm.mean(0), 1)[0]), origin_r=float(np.corrcoef(Bm.mean(1), Tm.mean(1))[0, 1]),
                da_r=float(r), sd_ratio=float(sdr), da_slope=float(r * sdr))
def boot(C, Tm, Sm, nb=NB):
    """two-way bootstrap over origins and items; truth redrawn; reps resampled"""
    R_, O, K = C.shape; out = {k: [] for k in ('da_r', 'sd_ratio', 'da_slope', 'item_r', 'origin_r', 'elev')}
    for _ in range(nb):
        oi, ki = RNG.integers(0, O, O), RNG.integers(0, K, K); ri = RNG.integers(0, R_, R_)
        Bm = np.nanmean(C[ri][:, oi][:, :, ki], 0); Tt = (Tm + RNG.normal(0, 1, Tm.shape) * Sm)[oi][:, ki]
        if np.isnan(Bm).any() or len(set(oi)) < 4 or len(set(ki)) < 4: continue
        c = comps(Bm, Tt)
        for k in out: out[k].append(c[k])
    return {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in out.items()}
RES = {'n_calls': len(B), 'models': {}}
def block(label, arm, models, items, Tm, Sm, with_boot=True):
    rows = []
    for m in models:
        C = cube(arm, m, items)
        if np.isnan(np.nanmean(C, 0)).any(): continue
        Bm = np.nanmean(C, 0); c = comps(Bm, Tm); c['rep_sd'] = float(np.nanmean(np.nanstd(C, 0, ddof=1))) if C.shape[0] > 1 else np.nan
        if with_boot: c['ci'] = boot(C, Tm, Sm)
        RES['models'].setdefault(m, {})[label] = c
        f = lambda k: f"{c[k]:.2f} [{c['ci'][k][0]:.2f}, {c['ci'][k][1]:.2f}]" if with_boot else f"{c[k]:.2f}"
        rows.append(dict(model=NAME[m], released=REL[m], elev=round(c['elev'], 1), MAE=round(c['mae'], 1), item_r=round(c['item_r'], 2), item_slope=round(c['item_slope'], 2),
                         origin_r=round(c['origin_r'], 2), da_r=f('da_r'), sd_ratio=f('sd_ratio'), da_slope=f('da_slope'), rep_sd=round(c['rep_sd'], 1)))
    if rows: print(f'\n=== {label} ==='); print(pd.DataFrame(rows).set_index('model').to_string())
    return rows
Ta, Sa = T[AK].values, TSE[AK].values; Tp, Sp = T[PK].values, TSE[PK].values; Tall, Sall = T.values, TSE.values
print('truth: sd of double-centered cells, pp | activities', round(dc(Ta).std(), 2), '| profile', round(dc(Tp).std(), 2), '| item-mean sd: activities', round(Ta.mean(0).std(), 1), 'profile', round(Tp.mean(0).std(), 1))
block('main_activities', 'main', MODELS, AK, Ta, Sa); block('main_profile', 'main', MODELS, PK, Tp, Sp); block('main_all26', 'main', MODELS, ITEMS, Tall, Sall)
for arm in ('cued', 'high', 'ko', 'byitem'): block(f'{arm}_activities', arm, CUR, AK, Ta, Sa)
block('byitem_profile', 'byitem', CUR, PK, Tp, Sp)
print('\n=== benchmarks on the same scale ===')
bench = {}
REG = {1: 'EA', 2: 'EA', 3: 'EA', 5: 'EA', 17: 'EA', 6: 'SEA', 7: 'SEA', 8: 'SEA', 9: 'SEA', 10: 'SEA', 13: 'SEA', 4: 'W', 14: 'W', 15: 'W', 16: 'W', 18: 'W', 19: 'W', 11: 'W', 12: 'O', 20: 'O'}
reg = np.array([REG[o] for o in ORIG])
def region_rule(Tm):
    P = np.zeros_like(Tm)
    for i in range(len(ORIG)):
        same = (reg == reg[i]) & (np.arange(len(ORIG)) != i); P[i] = Tm[same].mean(0)
    return P
for lab, keys in (('activities', AK), ('profile', PK), ('all26', ITEMS)):
    Tm = T[keys].values; bench[lab] = {}
    for a, b in (('y2023', 'y2025'), ('y2024', 'y2025')):
        kk = [k for k in keys if not (a == 'y2023' and k == 'wellness')]; c = comps(tmat(b, kk).values, tmat(a, kk).values); bench[lab][f'{a}_to_{b}'] = c
        print(f'  [{lab:10s}] survey {a} predicting {b}:  r {c["da_r"]:.2f}  sd ratio {c["sd_ratio"]:.2f}  slope {c["da_slope"]:.2f}  MAE {c["mae"]:.1f}')
    c = comps(region_rule(Tm), Tm); bench[lab]['region_leave_one_out'] = c
    print(f'  [{lab:10s}] regional rule of thumb (mean of the other origins in the same region):  r {c["da_r"]:.2f}  sd ratio {c["sd_ratio"]:.2f}  slope {c["da_slope"]:.2f}  MAE {c["mae"]:.1f}')
    c = comps(np.repeat(Tm.mean(0, keepdims=True), len(ORIG), 0) + 0 * Tm, Tm) if False else None
    bench[lab]['blind_mae'] = float(np.abs(Tm - Tm.mean(0, keepdims=True)).mean()); print(f'  [{lab:10s}] same answer for every origin (the all-origin mean): MAE {bench[lab]["blind_mae"]:.1f}')
print('  regions: East Asia =', [NAT[o] for o in ORIG if REG[o] == 'EA'], '| Southeast Asia =', [NAT[o] for o in ORIG if REG[o] == 'SEA'], '| West =', [NAT[o] for o in ORIG if REG[o] == 'W'], '| Other =', [NAT[o] for o in ORIG if REG[o] == 'O'])
RES['bench'] = bench
print('\n=== against whom are beliefs most accurate? differential-accuracy slope and r by truth sample (activities, four current models pooled) ===')
Cp = np.concatenate([cube('main', m, AK) for m in CUR if not np.isnan(np.nanmean(cube('main', m, AK), 0)).any()], 0); Bp = np.nanmean(Cp, 0); RES['subgroups'] = {}
for s in ('all', 'leisure', 'firsttime', 'fit'):
    c = comps(Bp, tmat(s, AK).values); RES['subgroups'][s] = c; print(f'  truth = {s:10s} r {c["da_r"]:.2f}  sd ratio {c["sd_ratio"]:.2f}  slope {c["da_slope"]:.2f}  elevation {c["elev"]:+.1f}  MAE {c["mae"]:.1f}')
print('\n=== release date and accuracy across the 14 models (main arm) ===')
for lab in ('main_activities', 'main_profile', 'main_all26'):
    ms = [m for m in MODELS if lab in RES['models'].get(m, {})]
    if len(ms) < 5: continue
    d = np.array([pd.Timestamp(REL[m]).toordinal() for m in ms])
    for k in ('da_slope', 'da_r', 'sd_ratio', 'mae'):
        rho, p = stats.spearmanr(d, [RES['models'][m][lab][k] for m in ms]); print(f'  {lab:16s} {k:9s} Spearman with release date {rho:+.2f} (p={p:.3f}, n={len(ms)})')
print('\n=== item level, four current models pooled (main arm) ===')
Cq = np.concatenate([cube('main', m, ITEMS) for m in CUR if not np.isnan(np.nanmean(cube('main', m, ITEMS), 0)).any()], 0); Bq = np.nanmean(Cq, 0); rows = []
for j, k in enumerate(ITEMS):
    t, b = Tall[:, j], Bq[:, j]; rho = stats.spearmanr(t, b)[0]
    big = [(a, c2) for a in range(20) for c2 in range(a + 1, 20) if abs(t[a] - t[c2]) >= 10]; pw = np.mean([np.sign(t[a] - t[c2]) == np.sign(b[a] - b[c2]) for a, c2 in big]) if big else np.nan
    rows.append(dict(item=k, truth_mean=round(t.mean(), 1), belief_mean=round(b.mean(), 1), truth_sd=round(t.std(), 1), belief_sd=round(b.std(), 1), rank_rho=round(rho, 2),
                     slope=round(np.polyfit(t, b, 1)[0], 2), pairs_10pp=len(big), pair_acc=round(pw, 2) if big else np.nan))
IT = pd.DataFrame(rows).set_index('item'); print(IT.to_string()); RES['items'] = IT.reset_index().to_dict('records')
E = pd.DataFrame(dc(Bq) - dc(Tall), index=[NAT[o] for o in ORIG], columns=ITEMS).stack().rename('err').reset_index(); E.columns = ['origin', 'item', 'err']
E['truth_dev'] = dc(Tall).ravel(); E['belief_dev'] = dc(Bq).ravel(); E['truth'] = Tall.ravel(); E['belief'] = Bq.ravel()
print('\n=== largest errors on origin-specific deviations (pp) ==='); print(E.reindex(E.err.abs().sort_values(ascending=False).index).head(18).round(1).to_string(index=False))
RES['top_errors'] = E.reindex(E.err.abs().sort_values(ascending=False).index).head(30).round(2).to_dict('records')
pd.DataFrame(Bq, index=[NAT[o] for o in ORIG], columns=ITEMS).round(1).to_csv('out/belief_matrix_current4.csv'); T.set_axis([NAT[o] for o in ORIG]).round(1).to_csv('out/truth_matrix.csv')
x, y = dc(Ta).ravel(), dc(np.nanmean(np.concatenate([cube('main', m, AK) for m in CUR], 0), 0)).ravel()
for lab, msk in (('truth deviation >= +5pp', x >= 5), ('between -5 and +5', np.abs(x) < 5), ('<= -5pp', x <= -5)):
    print(f'  shape check, {lab:26s} n={msk.sum():3d}  mean truth dev {x[msk].mean():+.1f}  mean belief dev {y[msk].mean():+.1f}')
if __name__ == '__main__':
    json.dump(RES, open('out/main_results.json', 'w'), indent=1); print('\nsaved out/main_results.json | usable calls', len(B))
