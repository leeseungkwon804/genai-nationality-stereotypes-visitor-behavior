#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unplanned condition: the same belief requests answered by the OpenAI models with the client's web search active.
The first collection round used the client defaults (search on) and is kept in data/search_on/; requests added
later to complete that condition carry an event log (number of searches and the domains returned).
Compares accuracy components with search available against the main, search-disabled answers of the same models.
Definitions are those of analyze_multi.py. Writes out/searchon_results.json and tables/tableW_search.csv."""
import json, os, sys, glob, collections, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp, analyze_multi_lib as L
NB = int(os.environ.get('NBOOT', '2000')); RNG = np.random.default_rng(20261212)
D = {'kr': dict(name='Korea', TC=pd.read_csv('data/truth_cells.csv').assign(country=lambda d: d.nation.map(items.NAT)), O=list(items.NAT.values()), I=list(items.ACT) + list(items.PROF), act=list(items.ACT),
                on=sorted(glob.glob('data/search_on/kr_beliefs_openai_searchon*.jsonl')), off='data/beliefs_openai.jsonl', origin=lambda d: items.NAT[int(d['target'])]),
     'jp': dict(name='Japan', TC=pd.read_csv('data/jp_truth_cells.csv'), O=list(items_jp.NAT.values()), I=list(items_jp.ACT) + list(items_jp.PROF), act=list(items_jp.ACT),
                on=sorted(glob.glob('data/search_on/jp_beliefs_openai_searchon*.jsonl')), off='data/jp_beliefs_openai.jsonl', origin=lambda d: d['target'])}
def cube(files, d, usable=lambda r: True):
    C = {}
    for f in files:
        if not os.path.exists(f): continue
        for l in open(f):
            r = json.loads(l)
            if not r.get('est') or not usable(r): continue
            M = C.setdefault(r['model'], {}).setdefault(r['rep'], np.full((len(d['O']), len(d['I'])), np.nan))
            for k, v in r['est'].items():
                if k in d['I']: M[d['O'].index(d['origin'](r)), d['I'].index(k)] = v
    return {m: np.stack([reps[k] for k in sorted(reps) if not np.isnan(reps[k]).any()]) for m, reps in C.items() if sum(not np.isnan(v).any() for v in reps.values()) >= 1}
# sites of the survey publisher and of the national tourism and statistics bodies that carry its tables
OFFICIAL = {'kr': ('tour.go.kr', 'visitkorea.or.kr', 'kosis.kr', 'mcst.go.kr', 'kcti.re.kr'), 'jp': ('mlit.go.jp', 'jnto.go.jp', 'e-stat.go.jp')}
PUBLISHER = {'kr': ('tour.go.kr', 'visitkorea.or.kr'), 'jp': ('mlit.go.jp',)}
def hit(r, doms): return any(any(d == x or d.endswith('.' + x) for x in doms) for d in (r.get('search_domains') or {}))
RES = {}; rows = []; DOM = {}
for key, d in D.items():
    TC = d['TC']; mat = lambda col: TC[TC['sample'] == 'all'].pivot(index='country', columns='item', values=col).reindex(index=d['O'], columns=d['I']).values
    T, S = mat('truth'), mat('se'); on, off = cube(d['on'], d), cube([d['off']], d); RES[key] = {}
    logs = [json.loads(l) for f in d['on'] for l in open(f)]; logged = [r for r in logs if 'search_events' in r and r.get('est')]; DOM[key] = collections.Counter()
    for r in logged:
        for dm, n in (r.get('search_domains') or {}).items(): DOM[key][dm] += n
    for m in sorted(on):
        if m not in off or len(on[m]) < 2 or len(off[m]) < 2: print(f"  {d['name']} {m}: search-on reps {len(on.get(m, []))}, search-off reps {len(off.get(m, []))} (need 2 each)"); continue
        a, b = L.comps(on[m].mean(0), T), L.comps(off[m].mean(0), T); ca, cb = L.boot(on[m], T, S, NB, RNG), L.boot(off[m], T, S, NB, RNG)
        dif = L.boot_diff(on[m], off[m], T, S, NB, RNG)
        mine = [r for r in logged if r['model'] == m]; srch = [r for r in mine if r['search_events'] > 0]
        RES[key][m] = dict(on=a, off=b, ci_on=ca, ci_off=cb, diff=dif, reps_on=int(len(on[m])), reps_off=int(len(off[m])), n_logged=len(mine), n_searched=len(srch),
                           searches_per_request=float(np.mean([r['search_events'] for r in srch])) if srch else 0.0,
                           publisher_share=float(np.mean([hit(r, PUBLISHER[key]) for r in srch])) if srch else None, official_share=float(np.mean([hit(r, OFFICIAL[key]) for r in srch])) if srch else None,
                           secs_search=float(np.median([r['secs'] for r in srch])) if srch else None, secs_nosearch=float(np.median([r['secs'] for r in mine if r['search_events'] == 0])) if len(mine) > len(srch) else None,
                           shell_requests=int(sum(bool((r.get('tool_events') or {}).get('command_execution')) for r in mine)))
        f2 = lambda c, ci, k: f"{c[k]:.2f} ({ci[k][0]:.2f}, {ci[k][1]:.2f})"
        rows.append([d['name'], m, len(on[m]), f"{b['mae']:.1f}", f"{a['mae']:.1f}", f2(b, cb, 'da_slope'), f2(a, ca, 'da_slope'), f"{dif['da_slope'][0]:+.2f} ({dif['da_slope'][1]:+.2f}, {dif['da_slope'][2]:+.2f})",
                     f"{len(srch)}/{len(mine)}" if mine else '', f"{RES[key][m]['searches_per_request']:.1f}" if srch else '', f"{RES[key][m]['publisher_share']:.0%}" if srch else ''])
Dt = pd.DataFrame(rows, columns=['Destination', 'Model', 'Reps (search on)', 'Error off (pp)', 'Error on (pp)', 'Share captured, search off', 'Share captured, search on', 'Difference', 'Requests with a search / logged', 'Searches per searching request', 'Reached the survey publisher'])
for key in DOM:
    tot = sum(DOM[key].values()); print(f"\n{D[key]['name']}: pages returned to logged requests, by site ({tot} in all):", [(k, v) for k, v in DOM[key].most_common(12)])
    RES[key]['_domains'] = dict(total=int(tot), top=DOM[key].most_common(25), official_share_of_pages=float(sum(v for k, v in DOM[key].items() if any(k == x or k.endswith('.' + x) for x in OFFICIAL[key])) / tot) if tot else None,
                                publisher_share_of_pages=float(sum(v for k, v in DOM[key].items() if any(k == x or k.endswith('.' + x) for x in PUBLISHER[key])) / tot) if tot else None)
    lg = [json.loads(l) for f in D[key]['on'] for l in open(f)]; lg = [r for r in lg if 'search_events' in r and r.get('est') and r['model'] in RES[key]]
    RES[key]['_logged'] = dict(n=len(lg), searched=int(sum(r['search_events'] > 0 for r in lg)), searches=int(sum(r['search_events'] for r in lg)))
pd.set_option('display.width', 300); print(Dt.to_string(index=False)); Dt.to_csv('tables/tableW_search.csv', index=False); json.dump(RES, open('out/searchon_results.json', 'w'), indent=1); print('saved out/searchon_results.json')
