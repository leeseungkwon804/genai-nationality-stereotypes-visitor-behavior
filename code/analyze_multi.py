#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Accuracy components for every destination, developer and model on one scale (definitions as in analyze.py).
Destinations: kr (Korea Tourism Organization microdata), jp (Japan Tourism Agency tables).
Writes out/multi_results.json and tables/tableM_all.csv."""
import json, os, sys, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp
RNG = np.random.default_rng(20261211); NB = int(os.environ.get('NBOOT', '2000'))
REGION = {'China': 'EA', 'Japan': 'EA', 'South Korea': 'EA', 'Taiwan': 'EA', 'Hong Kong': 'EA', 'Mongolia': 'EA',
          'Thailand': 'SEA', 'Vietnam': 'SEA', 'Malaysia': 'SEA', 'the Philippines': 'SEA', 'Singapore': 'SEA', 'Indonesia': 'SEA',
          'the United States': 'W', 'Canada': 'W', 'Australia': 'W', 'the United Kingdom': 'W', 'Germany': 'W', 'France': 'W', 'Italy': 'W', 'Spain': 'W', 'Russia': 'W',
          'the Middle East': 'O', 'India': 'O'}
def dest_kr():
    TC = pd.read_csv('data/truth_cells.csv'); TC['country'] = TC.nation.map(items.NAT); O = list(items.NAT.values()); I = list(items.ACT) + list(items.PROF)
    files = [('Anthropic', 'data/beliefs.jsonl'), ('OpenAI', 'data/beliefs_openai.jsonl'), ('Google', 'data/beliefs_google.jsonl')]
    def recs():
        for dev, f in files:
            if os.path.exists(f):
                for l in open(f):
                    d = json.loads(l)
                    if d.get('est') and d.get('arm') == 'main': yield dev, d['model'], d['rep'], items.NAT[int(d['target'])], d['est']
    return dict(name='Korea', TC=TC, O=O, I=I, act=list(items.ACT), recs=recs)
def dest_jp():
    TC = pd.read_csv('data/jp_truth_cells.csv'); O = list(items_jp.NAT.values()); I = list(items_jp.ACT) + list(items_jp.PROF)
    files = [('Anthropic', 'data/jp_beliefs_anthropic.jsonl'), ('OpenAI', 'data/jp_beliefs_openai.jsonl'), ('Google', 'data/jp_beliefs_google.jsonl')]
    def recs():
        for dev, f in files:
            if os.path.exists(f):
                for l in open(f):
                    d = json.loads(l)
                    if d.get('est') and d.get('kind') == 'beliefs': yield dev, d['model'], d['rep'], d['target'], d['est']
    return dict(name='Japan', TC=TC, O=O, I=I, act=list(items_jp.ACT), recs=recs)
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
def comps(Bm, Tm):
    x, y = dc(Tm).ravel(), dc(Bm).ravel(); r = np.corrcoef(x, y)[0, 1]; sdr = y.std() / x.std()
    return dict(mae=float(np.abs(Bm - Tm).mean()), elev=float(Bm.mean() - Tm.mean()), item_r=float(np.corrcoef(Bm.mean(0), Tm.mean(0))[0, 1]), origin_r=float(np.corrcoef(Bm.mean(1), Tm.mean(1))[0, 1]), da_r=float(r), sd_ratio=float(sdr), da_slope=float(r * sdr))
def boot(C, Tm, Sm):
    R_, O, K = C.shape; out = {k: [] for k in ('da_r', 'sd_ratio', 'da_slope')}
    for _ in range(NB):
        oi, ki, ri = RNG.integers(0, O, O), RNG.integers(0, K, K), RNG.integers(0, R_, R_)
        Bm = C[ri][:, oi][:, :, ki].mean(0); Tt = (Tm + RNG.normal(0, 1, Tm.shape) * Sm)[oi][:, ki]
        if len(set(oi)) < 4 or len(set(ki)) < 4: continue
        c = comps(Bm, Tt)
        for k in out: out[k].append(c[k])
    return {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in out.items()}
RES = {}; rows = []
for key, mk in (('kr', dest_kr), ('jp', dest_jp)):
    D = mk(); TC, O, I = D['TC'], D['O'], D['I']
    def mat(sample, col='truth'): return TC[TC['sample'] == sample].pivot(index='country', columns='item', values=col).reindex(index=O, columns=I).values
    T, S = mat('all'), mat('all', 'se'); RES[key] = dict(name=D['name'], cells=int(T.size), models={}, bench={})
    # benchmarks
    a, b = mat('y2024'), mat('y2025'); ok = ~np.isnan(a).any(0) & ~np.isnan(b).any(0); c = comps(b[:, ok], a[:, ok]); RES[key]['bench']['previous_year'] = c
    reg = np.array([REGION[o] for o in O]); P = np.zeros_like(T)
    for i in range(len(O)):
        same = (reg == reg[i]) & (np.arange(len(O)) != i); P[i] = T[same].mean(0) if same.sum() else T[np.arange(len(O)) != i].mean(0)
    RES[key]['bench']['regional_rule'] = comps(P, T); RES[key]['bench']['blind_mae'] = float(np.abs(T - T.mean(0, keepdims=True)).mean())
    ja_ = [I.index(k) for k in D['act']]; jp__ = [j for j in range(len(I)) if j not in ja_]
    RES[key]['bench']['regional_rule_act'] = comps(P[:, ja_], T[:, ja_])['da_slope']; RES[key]['bench']['regional_rule_prof'] = comps(P[:, jp__], T[:, jp__])['da_slope']
    oka = [j for j in ja_ if ok[j]]; okp = [j for j in jp__ if ok[j]]
    RES[key]['bench']['previous_year_act'] = comps(b[:, oka], a[:, oka])['da_slope']; RES[key]['bench']['previous_year_prof'] = comps(b[:, okp], a[:, okp])['da_slope']
    RES[key]['sd_dev'] = float(dc(T).std()); RES[key]['sd_dev_act'] = float(dc(T[:, ja_]).std()); RES[key]['sd_dev_prof'] = float(dc(T[:, jp__]).std()); RES[key]['median_se'] = float(np.median(S)); RES[key]['n_origins'] = len(O); RES[key]['n_items'] = len(I)
    print(f"\n########## {D['name']}: {len(O)} origins x {len(I)} items = {T.size} cells | sd of origin-specific deviations {dc(T).std():.2f} pp ##########")
    print(f"  benchmarks: previous year's survey slope {c['da_slope']:.2f} (r {c['da_r']:.2f}, error {c['mae']:.1f}) | regional rule slope {RES[key]['bench']['regional_rule']['da_slope']:.2f} (r {RES[key]['bench']['regional_rule']['da_r']:.2f}, error {RES[key]['bench']['regional_rule']['mae']:.1f}) | same for all: error {RES[key]['bench']['blind_mae']:.1f}")
    cube = {}
    for dev, m, rep, origin, est in D['recs']():
        cube.setdefault((dev, m), {}).setdefault(rep, np.full((len(O), len(I)), np.nan))
        for k, v in est.items():
            if k in I: cube[(dev, m)][rep][O.index(origin), I.index(k)] = v
    for (dev, m), reps in cube.items():
        full = [r for r in sorted(reps) if not np.isnan(reps[r]).any()]
        if len(full) < 2: print(f'    {dev:9s} {m:28s} incomplete ({len(full)} full repetitions; {np.mean([np.isnan(v).mean() for v in reps.values()]):.0%} of cells missing)'); continue
        C = np.stack([reps[r] for r in full]); Bm = C.mean(0); c = comps(Bm, T); c['ci'] = boot(C, T, S); c['reps'] = len(full); c['dev'] = dev
        ja = [I.index(k) for k in D['act']]; jp_ = [j for j in range(len(I)) if j not in ja]; c['act_slope'] = comps(Bm[:, ja], T[:, ja])['da_slope']; c['prof_slope'] = comps(Bm[:, jp_], T[:, jp_])['da_slope']
        c['sd_rep'] = float(C.std(0, ddof=1).mean()); RES[key]['models'][m] = c; f2 = lambda k: f"{c[k]:.2f} ({c['ci'][k][0]:.2f}, {c['ci'][k][1]:.2f})"
        rows.append([D['name'], dev, m.replace('claude-', '').replace('-20251001', '').replace('-20251101', ''), len(full), f"{c['mae']:.1f}", f"{c['item_r']:.2f}", f2('da_r'), f2('sd_ratio'), f2('da_slope'), f"{c['act_slope']:.2f}", f"{c['prof_slope']:.2f}"])
Dt = pd.DataFrame(rows, columns=['Destination', 'Developer', 'Model', 'Reps', 'Error (pp)', 'Item r', 'Pattern r', 'Spread ratio', 'Share captured', 'Share, activities', 'Share, profile'])
pd.set_option('display.width', 280); pd.set_option('display.max_rows', 200); print(); print(Dt.to_string(index=False)); Dt.to_csv('tables/tableM_all.csv', index=False)
print('\n=== summary by destination and developer ===')
for key in RES:
    for dev in ('Anthropic', 'OpenAI', 'Google'):
        v = [(c['da_slope'], m) for m, c in RES[key]['models'].items() if c['dev'] == dev]
        if v: print(f"  {RES[key]['name']:6s} {dev:9s} n={len(v):2d}  share captured {min(v)[0]:.2f} to {max(v)[0]:.2f} (best {max(v)[1]})  | item r {min(RES[key]['models'][m]['item_r'] for _, m in v):.2f} to {max(RES[key]['models'][m]['item_r'] for _, m in v):.2f} | intervals below 1: {sum(RES[key]['models'][m]['ci']['da_slope'][1] < 1 for _, m in v)} of {len(v)}")
both = [m for m in RES['kr']['models'] if m in RES['jp']['models']]
if len(both) >= 4:
    x = [RES['kr']['models'][m]['da_slope'] for m in both]; y = [RES['jp']['models'][m]['da_slope'] for m in both]; rho, p = stats.spearmanr(x, y)
    print(f"\n  models measured on both destinations: {len(both)} | rank agreement of share captured across destinations: Spearman {rho:.2f} (p={p:.4f})")
json.dump(RES, open('out/multi_results.json', 'w'), indent=1); print('saved out/multi_results.json')
