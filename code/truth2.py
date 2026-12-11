#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ground truth from the raw International Visitor Survey files, 2023-2025 (Korea Tourism Organization).
Activity items are located by LABEL in every wave: the 2023 questionnaire has 19 activity items and no
wellness item, the 2024 and 2025 questionnaires have 20, so the same variable name is a different activity
across waves. Wellness therefore uses 2024-2025 only (it is missing, not zero, in 2023).
Output: data/resp.parquet (respondent level) and data/truth_cells.csv (origin x item, weighted share, n, SE)."""
import zipfile, tempfile, shutil, sys, os, numpy as np, pandas as pd, pyreadstat
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, ACT, PROF
out = []
for yr in (2023, 2024, 2025):
    z = zipfile.ZipFile(f'data_raw/{yr}.zip'); sav = [n for n in z.namelist() if n.lower().endswith('.sav')][0]
    td = tempfile.mkdtemp(); p = z.extract(sav, td); df, m = pyreadstat.read_sav(p); shutil.rmtree(td)
    L = m.column_names_to_labels; d = {}
    for key, (frag, _, _) in ACT.items():
        c = [k for k, v in L.items() if v and v.startswith('문8. 참여한 활동(') and frag in v]
        assert len(c) <= 1, (yr, key, c)
        d[key] = df[c[0]].notna().astype(float) if c else pd.Series(np.nan, index=df.index)
        print(yr, f'{key:10s}', (c[0] + ' ' + L[c[0]][10:40]) if c else 'NOT IN THIS WAVE')
    d['leisure'] = (df['D_MOK'] == 1).astype(float); d['business'] = (df['D_MOK'] == 3).astype(float)
    d['firsttime'] = (df['D_NUM'] == 1).astype(float); d['group'] = (df['D_GUB'] == 3).astype(float)
    d['female'] = (df['D_SEX'] == 2).astype(float); d['under30'] = df['D_AGE'].isin([1, 2]).astype(float); d['over50'] = df['D_AGE'].isin([5, 6]).astype(float)
    d['week'] = (df['M박HAP'] >= 7).astype(float)
    d['verysat'] = np.where(df['Q11'].notna(), (df['Q11'] == 5).astype(float), np.nan)
    d['revisit'] = np.where(df['Q13'].notna(), (df['Q13'] == 5).astype(float), np.nan)
    d['nation'] = df['D_NAT']; d['weight'] = df['weight']; d['year'] = yr; d['fit'] = (df['D_GUB'] == 1).astype(float)
    out.append(pd.DataFrame(d))
R = pd.concat(out, ignore_index=True); R = R[R.nation.isin(NAT)].copy(); R['nation'] = R.nation.astype(int)
R.to_parquet('data/resp.parquet'); print('\nrespondents', len(R), R.groupby('year').size().to_dict())
ITEMS = list(ACT) + list(PROF)
def cells(S, tag):
    rows = []
    for g, s in S.groupby('nation'):
        for k in ITEMS:
            v = s[[k, 'weight']].dropna()
            if len(v) < 30: continue
            w = v['weight'].values / v['weight'].sum(); pbar = float((w * v[k].values).sum()); neff = 1 / (w ** 2).sum()
            rows.append(dict(sample=tag, nation=g, country=NAT[g], item=k, kind='activity' if k in ACT else 'profile', n=len(v), n_eff=round(neff, 1),
                             truth=100 * pbar, se=100 * np.sqrt(max(pbar * (1 - pbar), 1e-9) / neff)))
    return rows
allrows = cells(R, 'all')
for yr in (2023, 2024, 2025): allrows += cells(R[R.year == yr], f'y{yr}')
allrows += cells(R[R.leisure == 1], 'leisure') + cells(R[R.firsttime == 1], 'firsttime') + cells(R[R.fit == 1], 'fit')
T = pd.DataFrame(allrows); T.to_csv('data/truth_cells.csv', index=False)
A = T[T['sample'] == 'all']
print('\n=== weighted share (%) by origin, all visitors ==='); print(A.pivot(index='country', columns='item', values='truth')[ITEMS].round(0).astype(int).to_string())
print('\nmedian SE of a cell (pp):', round(A.se.median(), 2), '| max:', round(A.se.max(), 2), '| min n:', A.n.min())
