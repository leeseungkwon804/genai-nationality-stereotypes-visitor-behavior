#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advice experiment read-out. Does stating the traveler's origin change what the advisor recommends, in which
direction, and how does that compare with what the same model believes and with what visitors actually do?
All comparisons use double-centered origin x activity matrices; scales differ (ratings 0-10, shares 0-100), so
magnitudes are expressed relative to the spread of the item means on the same scale."""
import json, sys, os, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, ACT
os.environ['NBOOT'] = '2'      # point estimates only; nothing here uses the bootstrap
from analyze import cube, dc, T, MODELS, CUR, NAME, REL, ORIG, AK
A = [json.loads(l) for l in open('data/advice.jsonl')]; A = [a for a in A if a.get('est')]
Ta = T[AK].values; RES = {}
def acube(m):
    recs = [a for a in A if a['model'] == m and a['nation'] != 0]; reps = sorted({a['rep'] for a in recs}); C = np.full((len(reps), len(ORIG), len(AK)), np.nan)
    for a in recs:
        for k, v in a['est'].items(): C[reps.index(a['rep']), ORIG.index(a['nation']), AK.index(k)] = v
    base = np.array([[a['est'][k] for k in AK] for a in A if a['model'] == m and a['nation'] == 0])
    return C, base
rows = []
for m in MODELS:
    C, base = acube(m)
    if C.shape[0] < 2 or np.isnan(np.nanmean(C, 0)).any() or len(base) < 2: continue
    Am = np.nanmean(C, 0); Bm = np.nanmean(cube('main', m, AK), 0)
    if np.isnan(Bm).any(): continue
    a_dc, b_dc, t_dc = dc(Am), dc(Bm), dc(Ta)
    # share of rating variance (around item means) that is origin-specific signal rather than run-to-run noise
    resid = C - Am[None]; noise_var = np.nanvar(resid, ddof=0) * C.shape[0] / (C.shape[0] - 1); sig_var = max(a_dc.var() - noise_var / C.shape[0], 0)
    half = [np.nanmean(C[i::2], 0) for i in (0, 1)]; rel = np.corrcoef(dc(half[0]).ravel(), dc(half[1]).ravel())[0, 1]
    r_at, r_ab, r_bt = (np.corrcoef(a_dc.ravel(), t_dc.ravel())[0, 1], np.corrcoef(a_dc.ravel(), b_dc.ravel())[0, 1], np.corrcoef(b_dc.ravel(), t_dc.ravel())[0, 1])
    X = np.column_stack([stats.zscore(b_dc.ravel()), stats.zscore(t_dc.ravel())]); beta = np.linalg.lstsq(X, stats.zscore(a_dc.ravel()), rcond=None)[0]
    d = dict(model=NAME[m], released=REL[m], reps=C.shape[0], rating_mean=round(Am.mean(), 2), item_sd=round(Am.mean(0).std(), 2), origin_dc_sd=round(a_dc.std(), 3),
             diff_ratio_advice=round(a_dc.std() / Am.mean(0).std(), 3), diff_ratio_belief=round(b_dc.std() / Bm.mean(0).std(), 3), diff_ratio_truth=round(t_dc.std() / Ta.mean(0).std(), 3),
             split_half_r=round(rel, 2), r_advice_truth=round(r_at, 2), r_advice_belief=round(r_ab, 2), r_belief_truth=round(r_bt, 2), beta_belief=round(beta[0], 2), beta_truth=round(beta[1], 2),
             shift_from_baseline=round(np.abs(Am - base.mean(0)[None]).mean(), 2), baseline_rep_sd=round(base.std(0, ddof=1).mean(), 2))
    rows.append(d); RES[m] = d
D = pd.DataFrame(rows).set_index('model'); pd.set_option('display.width', 250)
print('=== advice: how much does the stated origin move the recommendation, and toward what? ===')
print(D[['released', 'reps', 'rating_mean', 'item_sd', 'origin_dc_sd', 'shift_from_baseline', 'baseline_rep_sd', 'split_half_r']].to_string())
print('\n=== differentiation relative to the spread of item means (truth vs belief vs advice), and whose pattern advice follows ===')
print(D[['diff_ratio_truth', 'diff_ratio_belief', 'diff_ratio_advice', 'r_belief_truth', 'r_advice_truth', 'r_advice_belief', 'beta_belief', 'beta_truth']].to_string())
Cs = [acube(m)[0] for m in CUR if m in RES]
if Cs:
    Ap = np.nanmean(np.concatenate(Cs, 0), 0); base = np.concatenate([acube(m)[1] for m in CUR if m in RES], 0).mean(0)
    Bp = np.nanmean(np.concatenate([cube('main', m, AK) for m in CUR], 0), 0)
    print('\n=== four current models pooled: baseline rating, and the largest origin-specific shifts (rating points, double-centered) ===')
    print(pd.Series(base, index=AK).round(1).to_string())
    S = pd.DataFrame(dc(Ap), index=[NAT[o] for o in ORIG], columns=AK).stack().rename('advice_dev').reset_index(); S.columns = ['origin', 'activity', 'advice_dev']
    S['truth_dev_pp'] = dc(Ta).ravel(); S['belief_dev_pp'] = dc(Bp).ravel()
    print(S.reindex(S.advice_dev.abs().sort_values(ascending=False).index).head(16).round(2).to_string(index=False))
    print('\n by activity: does advice rank origins the way behaviour does? (Spearman across 20 origins)')
    print(pd.DataFrame({'advice_vs_truth': [stats.spearmanr(Ap[:, j], Ta[:, j])[0] for j in range(len(AK))], 'advice_vs_belief': [stats.spearmanr(Ap[:, j], Bp[:, j])[0] for j in range(len(AK))],
                        'advice_sd_across_origins': Ap.std(0)}, index=AK).round(2).to_string())
    pd.DataFrame(Ap, index=[NAT[o] for o in ORIG], columns=AK).round(2).to_csv('out/advice_matrix_current4.csv')
json.dump(RES, open('out/advice_results.json', 'w'), indent=1); print('\nusable advice calls', len(A))
