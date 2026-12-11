#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tables for the two-destination version, from the saved result files. Writes tables_v2/*.csv."""
import json, os, sys, shutil, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models_meta as mm
M = json.load(open('out/multi_results.json')); X = json.load(open('out/cross_results.json')); A = json.load(open('out/advice_multi.json')); os.makedirs('tables_v2', exist_ok=True)
use = [m for m in mm.ORDER if m in M['kr']['models'] and m in M['jp']['models']]; part = [m for m in mm.ORDER if (m in M['kr']['models']) != (m in M['jp']['models'])]
if part: print('NOTE models complete in only one destination (left out of the tables):', part)
nm = lambda m: mm.META[m]['name']; ci = lambda c, k: f"{c[k]:.2f} ({c['ci'][k][0]:.2f}, {c['ci'][k][1]:.2f})"
# Table 1
pd.DataFrame([[mm.META[m]['dev'], nm(m), m, mm.META[m]['rel'], M['kr']['models'][m]['reps']] for m in use], columns=['Developer', 'Model', 'Identifier', 'Release date', 'Repetitions']).to_csv('tables_v2/table1_models.csv', index=False)
# Table 2
rows = []
for m in use:
    k, j = M['kr']['models'][m], M['jp']['models'][m]; rows.append([nm(m), f"{k['mae']:.1f}", f"{k['item_r']:.2f}", ci(k, 'da_slope'), f"{j['mae']:.1f}", f"{j['item_r']:.2f}", ci(j, 'da_slope')])
bk, bj = M['kr']['bench'], M['jp']['bench']
rows.append(["Previous year's survey", f"{bk['previous_year']['mae']:.1f}", f"{bk['previous_year']['item_r']:.2f}", f"{bk['previous_year']['da_slope']:.2f}", f"{bj['previous_year']['mae']:.1f}", f"{bj['previous_year']['item_r']:.2f}", f"{bj['previous_year']['da_slope']:.2f}"])
rows.append(['Regional rule', f"{bk['regional_rule']['mae']:.1f}", f"{bk['regional_rule']['item_r']:.2f}", f"{bk['regional_rule']['da_slope']:.2f}", f"{bj['regional_rule']['mae']:.1f}", f"{bj['regional_rule']['item_r']:.2f}", f"{bj['regional_rule']['da_slope']:.2f}"])
rows.append(['Same answer for all origins', f"{bk['blind_mae']:.1f}", '1.00', '0.00', f"{bj['blind_mae']:.1f}", '1.00', '0.00'])
pd.DataFrame(rows, columns=['Model', 'Korea: error (pp)', 'Korea: item r', 'Korea: share captured', 'Japan: error (pp)', 'Japan: item r', 'Japan: share captured']).to_csv('tables_v2/table2_accuracy.csv', index=False)
# Table 3
rows = [['Survey', f"{X['truth']['cross_r']:.2f} ({X['truth']['cross_r_ci'][0]:.2f}, {X['truth']['cross_r_ci'][1]:.2f})", '', ''], ["Previous year's survey", '', f"{X['bench']['portable_slope']:.2f}", f"{X['bench']['specific_slope']:.2f}"]]
for m in [m for m in mm.ORDER if m in X['models']]:
    c = X['models'][m]; f = lambda v, k: f"{v:.2f} ({c['ci'][k][0]:.2f}, {c['ci'][k][1]:.2f})"; rows.append([nm(m), f(c['cross_r'], 'cross_r'), f(c['portable_slope'], 'port'), f(c['specific_slope'], 'spec')])
pd.DataFrame(rows, columns=['Model', 'Correlation between destinations', 'Portable part captured', 'Specific part captured']).to_csv('tables_v2/table3_cross.csv', index=False)
# Table 4: robustness, unchanged from the Korean arms
T4 = pd.read_csv('tables/table4_robustness.csv', dtype=str).fillna(''); T4.to_csv('tables_v2/table4_robustness.csv', index=False)
# Table 5: advice
rows = []
for m in [m for m in mm.ORDER if m in A['kr'] and m in A['jp']]:
    k, j = A['kr'][m], A['jp'][m]; rows.append([nm(m)] + [f"{d[x]:.2f}" for d in (k, j) for x in ('shift', 'beta_belief', 'beta_truth')])
pd.DataFrame(rows, columns=['Model', 'Korea: shift', 'Korea: beta, beliefs', 'Korea: beta, survey', 'Japan: shift', 'Japan: beta, beliefs', 'Japan: beta, survey']).to_csv('tables_v2/table5_advice.csv', index=False)
# Supplementary: full components
rows = []
for key in ('kr', 'jp'):
    for m in mm.ORDER:
        if m not in M[key]['models']: continue
        c = M[key]['models'][m]; rows.append([M[key]['name'], mm.META[m]['dev'], nm(m), c['reps'], f"{c['elev']:+.1f}", f"{c['mae']:.1f}", f"{c['item_r']:.2f}", f"{c['origin_r']:.2f}", ci(c, 'da_r'), ci(c, 'sd_ratio'), ci(c, 'da_slope'), f"{c['act_slope']:.2f}", f"{c['prof_slope']:.2f}", f"{c['sd_rep']:.1f}"])
pd.DataFrame(rows, columns=['Destination', 'Developer', 'Model', 'Repetitions', 'Elevation (pp)', 'Error (pp)', 'Item r', 'Origin r', 'Pattern r', 'Spread ratio', 'Share captured', 'Share captured, activities', 'Share captured, profile', 'SD across repetitions (pp)']).to_csv('tables_v2/tableS1_components.csv', index=False)
for f in ('tableM_items.csv', 'tableM_advice.csv', 'tableX_cross_explore.csv', 'tableS1_robustness_full.csv'):
    if os.path.exists(f'tables/{f}'): shutil.copy(f'tables/{f}', f"tables_v2/{f.replace('tableM_items', 'tableS2_items').replace('tableM_advice', 'tableS3_advice').replace('tableX_cross_explore', 'tableS4_cross_exploratory').replace('tableS1_robustness_full', 'tableS5_robustness_full')}")
# Table 6 and Supplementary Table S6: the web search condition
if os.path.exists('out/searchon_results.json'):
    W = json.load(open('out/searchon_results.json')); rows = []; srows = []
    for key in ('kr', 'jp'):
        if any(m in W.get(key, {}) for m in mm.ORDER): rows.append([f"Visitors to {M[key]['name']}", '', '', '', '', ''])
        for m in [m for m in mm.ORDER if m in W.get(key, {})]:
            c = W[key][m]; g = lambda a, ci: f"{a['da_slope']:.2f} ({ci['da_slope'][0]:.2f}, {ci['da_slope'][1]:.2f})"; dif = c['diff']['da_slope']
            off = M[key]['models'][m]; assert abs(off['da_slope'] - c['off']['da_slope']) < 1e-9 and abs(off['mae'] - c['off']['mae']) < 1e-9      # the search-disabled column repeats Table 2, interval included
            rows.append([nm(m), f"{off['mae']:.1f}", f"{c['on']['mae']:.1f}", ci(off, 'da_slope'), g(c['on'], c['ci_on']), f"{dif[0]:+.2f} ({dif[1]:+.2f}, {dif[2]:+.2f})"])
            srows.append([M[key]['name'], nm(m), c['reps_off'], c['reps_on'], f"{c['off']['item_r']:.2f}", f"{c['on']['item_r']:.2f}", f"{c['off']['da_r']:.2f}", f"{c['on']['da_r']:.2f}", f"{c['off']['sd_ratio']:.2f}", f"{c['on']['sd_ratio']:.2f}",
                          c['n_logged'], c['n_searched'], f"{c['searches_per_request']:.1f}" if c['n_searched'] else '', f"{100 * c['publisher_share']:.0f}" if c.get('publisher_share') is not None else '', f"{100 * c['official_share']:.0f}" if c.get('official_share') is not None else '',
                          f"{c['secs_search']:.0f}" if c.get('secs_search') else '', f"{c['secs_nosearch']:.0f}" if c.get('secs_nosearch') else ''])
    pd.DataFrame(rows, columns=['Model', 'Error, search disabled (pp)', 'Error, search available (pp)', 'Share captured, search disabled', 'Share captured, search available', 'Difference']).to_csv('tables_v2/table6_search.csv', index=False)
    pd.DataFrame(srows, columns=['Destination', 'Model', 'Repetitions, disabled', 'Repetitions, available', 'Item r, disabled', 'Item r, available', 'Pattern r, disabled', 'Pattern r, available', 'Spread ratio, disabled', 'Spread ratio, available',
                                 'Requests with event log', 'Logged requests with a search', 'Searches per searching request', "Searching requests that reached the survey publisher's site (%)", 'Searching requests that reached an official tourism or statistics site (%)',
                                 'Median seconds, with search', 'Median seconds, without search']).to_csv('tables_v2/tableS6_search.csv', index=False)
    dr = []
    for key in ('kr', 'jp'):
        for dom, n in (W.get(key, {}).get('_domains') or {}).get('top', []): dr.append([M[key]['name'], dom, n])
    pd.DataFrame(dr, columns=['Destination', 'Site', 'Pages returned']).to_csv('tables_v2/tableS7_search_sites.csv', index=False)
import re as _re
SHORT = {m.replace('claude-', '').replace('-20251001', '').replace('-20251101', ''): mm.META[m]['name'] for m in mm.META}      # display names in the supplementary tables as well
for f in ('tableS3_advice.csv', 'tableS4_cross_exploratory.csv'):
    if os.path.exists(f'tables_v2/{f}'):
        t = pd.read_csv(f'tables_v2/{f}', dtype=str).fillna(''); t['Model'] = t['Model'].map(lambda x: SHORT.get(x, x)); t = t[t['Model'].isin([mm.META[m]['name'] for m in use])]; t.to_csv(f'tables_v2/{f}', index=False)
for f in os.listdir('tables_v2'):                      # no negative zero in any table
    t = open(f'tables_v2/{f}').read(); t2 = _re.sub(r'(?<![\d.])-0\.00(?!\d)', '0.00', t)
    if t2 != t: open(f'tables_v2/{f}', 'w').write(t2)
print('tables written:', sorted(os.listdir('tables_v2')))
