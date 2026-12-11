#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Behavioral record for Japan from the Japan Tourism Agency calendar-year tables, 2023-2025.
Every row and column is located by its printed label (never by position): 表1-1 gives respondent attributes and trip
characteristics by nationality or region, 参考3 gives activities done on this trip, overall satisfaction and
intention to return. Shares are the survey's weighted percentages; n is the number of respondents in the block.
Run with `python -I` (the spreadsheets are downloaded files)."""
import os, sys, numpy as np, pandas as pd, openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items_jp import NAT, ACT, PROF
FILES = {2023: 'data_raw_jp/converted/002020300.xlsx', 2024: 'data_raw_jp/converted/002022649.xlsx', 2025: 'data_raw_jp/converted/002025515.xlsx'}
def norm(c): return '' if c is None else str(c).replace('\n', '').replace(' ', '').replace('　', '').strip()
def load(ws):
    R = [list(r) for r in ws.iter_rows(values_only=True)]
    h = next(i for i, r in enumerate(R) if any(norm(c) == '韓国' for c in r)); col = {norm(c): j for j, c in enumerate(R[h]) if norm(c) in NAT}
    assert len(col) == len(NAT), (len(col), sorted(set(NAT) - set(col)))
    lab = next(j for j, c in enumerate(R[h]) if norm(c) == '調査項目'); return R, col, lab
def rows_where(R, lab, pred): return [i for i, r in enumerate(R) if pred(norm(r[lab]), norm(r[lab + 1]), norm(r[lab + 2]) if lab + 2 < len(r) else '')]
out = []
for yr, f in FILES.items():
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    title = norm(next(r for r in wb['表1-1'].iter_rows(min_row=1, max_row=6, values_only=True) if any('暦年' in norm(c) for c in r))[1]); assert str(yr) in title, (yr, title)
    # ---- 表1-1 : attributes and trip characteristics (count at col j, share at col j+1) ----
    R, col, lab = load(wb['表1-1'])
    tot = rows_where(R, lab, lambda a, b, c: a.startswith('全体') and 'A1' in a); assert len(tot) >= 1
    n_all = {k: float(R[tot[0]][j]) for k, j in col.items()}
    def share(pred, expect=None):
        idx = rows_where(R, lab, pred)
        if expect is not None: assert len(idx) == expect, (yr, expect, len(idx), [ (norm(R[i][lab+1]), norm(R[i][lab+2])) for i in idx])
        return {k: sum(float(R[i][j + 1] or 0) for i in idx) for k, j in col.items()}
    a1_end = rows_where(R, lab, lambda a, b, c: a.startswith('全体') and 'B1' in a); end = a1_end[0] if a1_end else len(R)
    A1 = lambda pred: (lambda a, b, c, _i=[0]: pred(a, b, c))
    P = {}
    P['leisure'] = share(lambda a, b, c: b == '観光・レジャー', 1)
    P['business'] = share(lambda a, b, c: b in ('展示会・見本市', '国際会議', '企業ミーティング', '研修', 'その他ビジネス'), 5)
    P['firsttime'] = share(lambda a, b, c: b == '1回目', 1)
    P['group'] = share(lambda a, b, c: b == '団体ツアーに参加', 1)
    P['female'] = share(lambda a, b, c: b == '女性' and c == '', 1)
    sex_rows = rows_where(R, lab, lambda a, b, c: b in ('男性', '女性') and c == ''); assert len(sex_rows) == 2
    age_rows = [i for i in range(sex_rows[0], sex_rows[1] + 8) if norm(R[i][lab + 2]).endswith('歳') or norm(R[i][lab + 2]).endswith('歳以上')]; assert len(age_rows) == 14, len(age_rows)
    P['under30'] = {k: sum(float(R[i][j + 1] or 0) for i in age_rows if norm(R[i][lab + 2]) in ('15～19歳', '20～29歳')) for k, j in col.items()}
    P['over50'] = {k: sum(float(R[i][j + 1] or 0) for i in age_rows if norm(R[i][lab + 2]) in ('50～59歳', '60～69歳', '70歳以上')) for k, j in col.items()}
    P['week'] = share(lambda a, b, c: b in ('7～13日間', '14～20日間', '21～27日間', '28～90日間', '91日間以上1年未満'), 5)
    # ---- 参考3 : activities, satisfaction, intention to return ----
    R, col, lab = load(wb['参考3'])
    def block(start_label):
        s = rows_where(R, lab, lambda a, b, c: a == start_label); assert len(s) == 1, (yr, start_label, len(s))
        e = next(i for i in range(s[0], len(R)) if norm(R[i][lab + 1]).startswith('回答者数および選択率')); return s[0], e
    s, e = block('今回したこと'); n_act = {k: float(R[e][j]) for k, j in col.items()}
    for key, (ja, _) in ACT.items():
        idx = [i for i in range(s, e) if norm(R[i][lab + 1]) == norm(ja)]; assert len(idx) == 1, (yr, key, ja, len(idx))
        for k, j in col.items(): out.append(dict(year=yr, nat_ja=k, country=NAT[k], item=key, kind='activity', truth=float(R[idx[0]][j + 1]), n=n_act[k]))
    s, e = block('訪日旅行全体'); n_sat = {k: float(R[e][j]) for k, j in col.items()}; i = next(i for i in range(s, e) if norm(R[i][lab + 1]) == '大変満足'); P['verysat'] = {k: float(R[i][j + 1]) for k, j in col.items()}
    s, e = block('日本再訪意向'); i = next(i for i in range(s, e) if norm(R[i][lab + 1]) == '必ず来たい'); P['revisit'] = {k: float(R[i][j + 1]) for k, j in col.items()}
    for key in PROF:
        for k in col: out.append(dict(year=yr, nat_ja=k, country=NAT[k], item=key, kind='profile', truth=P[key][k], n=n_sat[k] if key in ('verysat', 'revisit') else n_all[k]))
    print(yr, 'ok | respondents (named origins):', int(sum(n_all.values())), '| smallest origin:', min(n_all, key=n_all.get), int(min(n_all.values())))
D = pd.DataFrame(out); D['se'] = 100 * np.sqrt(np.clip(D.truth / 100 * (1 - D.truth / 100), 1e-9, None) / D.n)
rows = []
for (c, it, kind), g in D.groupby(['country', 'item', 'kind'], sort=False):
    w = g.n / g.n.sum(); p = float((w * g.truth).sum()); n = float(g.n.sum())
    rows.append(dict(sample='all', country=c, item=it, kind=kind, truth=p, n=n, se=100 * np.sqrt(max(p / 100 * (1 - p / 100), 1e-9) / n)))
for _, r in D.iterrows(): rows.append(dict(sample=f'y{r.year}', country=r.country, item=r['item'], kind=r.kind, truth=r.truth, n=r.n, se=r.se))
T = pd.DataFrame(rows); T.to_csv('data/jp_truth_cells.csv', index=False)
A = T[T['sample'] == 'all']; ITEMS = list(ACT) + list(PROF); pd.set_option('display.width', 280)
print('\n=== pooled 2023-2025 share (%) by origin ==='); print(A.pivot(index='country', columns='item', values='truth')[ITEMS].reindex(list(NAT.values())).round(0).astype(int).to_string())
print('\ncells', len(A), '| median SE', round(A.se.median(), 2), '| max SE', round(A.se.max(), 2), '| n range per origin (pooled, attributes):', int(A[A['item'] == 'female'].n.min()), 'to', int(A[A['item'] == 'female'].n.max()), '| total', int(A[A['item'] == 'female'].n.sum()))
