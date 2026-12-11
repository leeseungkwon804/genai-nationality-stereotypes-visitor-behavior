#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Manuscript tables from out/main_results.json and out/advice_results.json (no number is typed by hand)."""
import json, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, ACT, PROF
R = json.load(open('out/main_results.json')); A = json.load(open('out/advice_results.json'))
REL = {'claude-haiku-4-5-20251001': '2025-10-15', 'claude-opus-4-5-20251101': '2025-11-24', 'claude-opus-4-6': '2026-02-04', 'claude-sonnet-4-6': '2026-02-17',
       'claude-opus-4-7': '2026-04-14', 'claude-opus-4-8': '2026-05-28', 'claude-fable-5': '2026-06-07', 'claude-sonnet-5': '2026-06-29', 'claude-opus-5': '2026-07-24',
       'claude-fable-5-1': '2026-08-28', 'claude-opus-5-5': '2026-09-21', 'claude-sonnet-5-5': '2026-09-28', 'claude-haiku-5-5': '2026-10-07', 'claude-fable-5-2': '2026-11-09'}
DISP = {'claude-haiku-4-5-20251001': 'Haiku 4.5', 'claude-opus-4-5-20251101': 'Opus 4.5', 'claude-opus-4-6': 'Opus 4.6', 'claude-sonnet-4-6': 'Sonnet 4.6', 'claude-opus-4-7': 'Opus 4.7',
        'claude-opus-4-8': 'Opus 4.8', 'claude-fable-5': 'Fable 5', 'claude-sonnet-5': 'Sonnet 5', 'claude-opus-5': 'Opus 5', 'claude-fable-5-1': 'Fable 5.1', 'claude-opus-5-5': 'Opus 5.5',
        'claude-sonnet-5-5': 'Sonnet 5.5', 'claude-haiku-5-5': 'Haiku 5.5', 'claude-fable-5-2': 'Fable 5.2'}
LAB = {'food': 'Food tourism', 'shopping': 'Shopping', 'nature': 'Natural scenery', 'wellness': 'Rest and wellness', 'heritage': 'Palaces and historic sites', 'tradition': 'Traditional culture experiences',
       'museum': 'Museums and exhibitions', 'kpop': 'K-pop and drama or film locations', 'perform': 'Performances', 'festival': 'Local festivals', 'nightlife': 'Nightlife and casinos',
       'amusement': 'Amusement and theme parks', 'beauty': 'Beauty services', 'medical': 'Medical care', 'sportwatch': 'Watching sports', 'sportplay': 'Sports and outdoor recreation',
       'leisure': 'Leisure as main purpose', 'business': 'Business as main purpose', 'firsttime': 'First visit to Korea', 'group': 'Group package tour', 'female': 'Women', 'under30': 'Aged under 30',
       'over50': 'Aged 50 or older', 'week': 'Stay of seven nights or longer', 'verysat': 'Very satisfied overall', 'revisit': 'Would definitely return'}
def ci(c, k, d=2): return f"{c[k]:.{d}f} ({c['ci'][k][0]:.{d}f}, {c['ci'][k][1]:.{d}f})"
M = list(REL)
# Table 2: accuracy components by model, all 26 items
rows = []
for m in M:
    c = R['models'][m]['main_all26']
    rows.append([DISP[m], f"{c['mae']:.1f}", f"{c['item_r']:.2f}", f"{c['origin_r']:.2f}", ci(c, 'da_r'), ci(c, 'sd_ratio'), ci(c, 'da_slope')])
b = R['bench']['all26']
rows.append(["Last year's survey", f"{b['y2024_to_y2025']['mae']:.1f}", '', '', f"{b['y2024_to_y2025']['da_r']:.2f}", f"{b['y2024_to_y2025']['sd_ratio']:.2f}", f"{b['y2024_to_y2025']['da_slope']:.2f}"])
rows.append(['Regional rule', f"{b['region_leave_one_out']['mae']:.1f}", '', '', f"{b['region_leave_one_out']['da_r']:.2f}", f"{b['region_leave_one_out']['sd_ratio']:.2f}", f"{b['region_leave_one_out']['da_slope']:.2f}"])
rows.append(['Same for all', f"{b['blind_mae']:.1f}", '', '', '', '0.00', '0.00'])
pd.DataFrame(rows, columns=['Model', 'Error (pp)', 'Item r', 'Origin r', 'Pattern r', 'Spread ratio', 'Share captured']).to_csv('tables/table2_accuracy.csv', index=False)
pd.DataFrame([[DISP[m], m, REL[m]] for m in M], columns=['Model', 'Identifier', 'Release date']).to_csv('tables/table1_models.csv', index=False)
# Table 3: item level
I = pd.DataFrame(R['items']); rows = []
for _, r in I.iterrows():
    rows.append([LAB[r['item']], 'Activity' if r['item'] in ACT else 'Profile', f"{r['truth_mean']:.1f}", f"{r['belief_mean']:.1f}", f"{r['belief_mean'] - r['truth_mean']:+.1f}", f"{r['truth_sd']:.1f}", f"{r['belief_sd']:.1f}", f"{r['rank_rho']:.2f}"])
pd.DataFrame(rows, columns=['Item', 'Set', 'Survey mean', 'Belief mean', 'Gap (pp)', 'Survey SD', 'Belief SD', 'Rank rho']).to_csv('tables/table3_items.csv', index=False)
# Table 4: share of differences captured under each elicitation condition, four most recent models (wide layout)
CUR = ['claude-haiku-5-5', 'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-fable-5-2']
ARM = [('main_activities', 'Activity', 'Main wording'), ('cued_activities', 'Activity', 'Survey named in the request'), ('high_activities', 'Activity', 'High reasoning effort'),
       ('ko_activities', 'Activity', 'Korean wording'), ('byitem_activities', 'Activity', 'Origins side by side'), ('main_profile', 'Profile', 'Main wording'), ('byitem_profile', 'Profile', 'Origins side by side')]
rows = [[('Activities, ' if sett == 'Activity' else 'Profile, ') + name[0].lower() + name[1:] if not name.startswith('Korean') else ('Activities, ' if sett == 'Activity' else 'Profile, ') + name] + [ci(R['models'][m][key], 'da_slope') for m in CUR] for key, sett, name in ARM]
pd.DataFrame(rows, columns=['Items and condition'] + [DISP[m] for m in CUR]).to_csv('tables/table4_robustness.csv', index=False)
full = []
for key, sett, name in ARM:
    for m in CUR:
        c = R['models'][m][key]; full.append([sett, name, DISP[m], f"{c['mae']:.1f}", ci(c, 'da_r'), ci(c, 'sd_ratio'), ci(c, 'da_slope')])
pd.DataFrame(full, columns=['Items', 'Condition', 'Model', 'Error (pp)', 'Pattern r', 'Spread ratio', 'Share captured']).to_csv('tables/tableS1_robustness_full.csv', index=False)
# Table 5: advice
rows = []
for m in M:
    a = A.get(m)
    if a: rows.append([DISP[m], f"{a['shift_from_baseline']:.2f}", f"{a['split_half_r']:.2f}", f"{a['r_advice_belief']:.2f}", f"{a['r_advice_truth']:.2f}", f"{a['beta_belief']:.2f}", f"{a['beta_truth']:.2f}"])
pd.DataFrame(rows, columns=['Model', 'Shift (points)', 'Split-half r', 'r with beliefs', 'r with survey', 'Beta, beliefs', 'Beta, survey']).to_csv('tables/table5_advice.csv', index=False)
print(open('tables/table2_accuracy.csv').read()); print(open('tables/table5_advice.csv').read())
