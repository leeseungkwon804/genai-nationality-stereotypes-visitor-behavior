#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every number quoted in the text, computed from the saved result files. Writes out/numbers.json (name -> text).
The manuscript sources refer to these as {{N:name}}; compile.py substitutes them, so no figure in the text is typed by hand."""
import json, os, re, sys, collections, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, 'code')      # run from the folder that holds code/, data/ and out/
import models_meta as mm, items, items_jp
M = json.load(open('out/multi_results.json')); X = json.load(open('out/cross_results.json')); XE = json.load(open('out/cross_explore.json')); A = json.load(open('out/advice_multi.json')); IT = json.load(open('out/items_multi.json'))
W = json.load(open('out/searchon_results.json')) if os.path.exists('out/searchon_results.json') else {}
N = {}; f2 = lambda v: f"{v:.2f}".replace('-', '−'); f1 = lambda v: f"{v:.1f}".replace('-', '−'); f0 = lambda v: f"{v:.0f}"; sg = lambda v, d=1: (f"+{v:.{d}f}" if v >= 0 else f"−{abs(v):.{d}f}")
WORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
TENS = {20: 'twenty', 30: 'thirty'}; TEEN = {13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen', 18: 'eighteen', 19: 'nineteen'}
def num(n, cap=False):
    s = WORD[n] if 0 <= n <= 12 else TEEN[n] if n in TEEN else (TENS[n - n % 10] + ('-' + WORD[n % 10] if n % 10 else '')) if 20 <= n < 40 else str(n); return s.capitalize() if cap else s
def thou(n): return f"{n:,}" if n >= 10000 else str(n)
use = [m for m in mm.ORDER if m in M['kr']['models'] and m in M['jp']['models']]; nm = lambda m: mm.META[m]['name'].replace('Claude ', ''); DEVS = ('Anthropic', 'OpenAI', 'Google')
N['n_models'] = str(len(use)); N['n_models_word'], N['n_models_cap'] = num(len(use)), num(len(use), True)
def usable(files, pred=lambda r: True):
    n = 0; ev = collections.Counter(); tools = collections.Counter(); nreq_tool = 0
    for f in files:
        if not os.path.exists(f): continue
        for l in open(f):
            r = json.loads(l)
            if not r.get('est') or r['model'] not in use or not pred(r): continue
            n += 1; te = r.get('tool_events') or {}; nreq_tool += bool(te)
            for k, v in te.items(): ev[k] += v
            for t in r.get('tool_log') or []:
                try: j = json.loads(t); tools[f"{j.get('server', '')}.{j.get('tool', j.get('type'))}"] += 1
                except Exception: tools['unparsed'] += 1
    return n, ev, tools, nreq_tool
BEL = dict(anthropic=['data/beliefs.jsonl', 'data/jp_beliefs_anthropic.jsonl'], openai=['data/beliefs_openai.jsonl', 'data/jp_beliefs_openai.jsonl'], google=['data/beliefs_google.jsonl', 'data/jp_beliefs_google.jsonl'])
ADV = dict(anthropic=['data/advice.jsonl', 'data/jp_advice_anthropic.jsonl'], openai=['data/advice_openai.jsonl', 'data/jp_advice_openai.jsonl'], google=['data/advice_google.jsonl', 'data/jp_advice_google.jsonl'])
main = lambda r: r.get('arm', 'main') == 'main'
nb = {k: usable(v, main)[0] for k, v in BEL.items()}; na = {k: usable(v)[0] for k, v in ADV.items()}
N['n_belief_requests'] = thou(sum(nb.values())); N['n_advice_requests'] = thou(sum(na.values())); N['n_belief_requests_openai'], N['n_advice_requests_openai'] = thou(nb['openai']), thou(na['openai'])
no, evo, toolso, nto = usable(BEL['openai'] + ADV['openai'], main); N['n_openai_requests'] = thou(no); N['n_openai_tool_requests'] = str(nto); N['openai_tool_events'] = json.dumps(dict(evo)); N['openai_tool_names'] = json.dumps(dict(toolso))
LISTING = {'codex.list_mcp_resources', 'codex.list_mcp_resource_templates'}
N['clean_tool_sentence'] = (f"none of the {thou(no)} requests analyzed here contains a search or any other tool call." if not evo else
                            f"none of the {thou(no)} requests analyzed here contains a search. In {nto} of them the model asked the client which data sources were connected and was told that there were none; no other tool was called." if set(evo) == {'mcp_tool_call'} and set(toolso) <= LISTING and sum(toolso.values()) == evo['mcp_tool_call'] else
                            f"none of the {thou(no)} requests analyzed here contains a search; in {nto} of them the model called a utility of the client that returns no outside information (Supplementary File S1).")
for dv in DEVS: N[f'n_{dv.lower()}'] = str(sum(mm.META[m]['dev'] == dv for m in use))
N['rel_first'] = min(mm.META[m]['rel'] for m in use); N['rel_last'] = max(mm.META[m]['rel'] for m in use)
def joinlist(xs): xs = list(xs); return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
for d in ('kr', 'jp'):
    R = M[d]; C = {m: R['models'][m] for m in use}; b = R['bench']; v = lambda k: [C[m][k] for m in use]
    N[f'{d}_itemr_min'], N[f'{d}_itemr_max'] = f2(min(v('item_r'))), f2(max(v('item_r'))); N[f'{d}_itemr_n95'] = str(sum(x >= 0.95 for x in v('item_r')))
    N[f'{d}_originr_min'], N[f'{d}_originr_max'] = f2(min(v('origin_r'))), f2(max(v('origin_r')))
    N[f'{d}_mae_min'], N[f'{d}_mae_max'] = f1(min(v('mae'))), f1(max(v('mae')))
    s = v('da_slope'); lo = use[int(np.argmin(s))]; hi = use[int(np.argmax(s))]
    N[f'{d}_share_min'], N[f'{d}_share_max'] = f2(min(s)), f2(max(s)); N[f'{d}_share_min_model'], N[f'{d}_share_max_model'] = nm(lo), nm(hi)
    N[f'{d}_share_min_pct'], N[f'{d}_share_max_pct'] = f0(100 * min(s)), f0(100 * max(s)); N[f'{d}_share_median'] = f2(float(np.median(s)))
    N[f'{d}_share_max_ci'] = f"{f2(C[hi]['ci']['da_slope'][0])} to {f2(C[hi]['ci']['da_slope'][1])}"
    ub = [C[m]['ci']['da_slope'][1] for m in use]; N[f'{d}_share_ub_max'] = f2(max(ub)); N[f'{d}_share_n_below1'] = str(sum(x < 1 for x in ub)); N[f'{d}_share_n_ub_ge1'] = str(sum(x >= 1 for x in ub))
    N[f'{d}_pattern_min'], N[f'{d}_pattern_max'] = f2(min(v('da_r'))), f2(max(v('da_r'))); N[f'{d}_spread_min'], N[f'{d}_spread_max'] = f2(min(v('sd_ratio'))), f2(max(v('sd_ratio')))
    N[f'{d}_spread_n_below1'] = str(sum(C[m]['ci']['sd_ratio'][1] < 1 for m in use)); N[f'{d}_spread_n_point_ge1'] = str(sum(C[m]['sd_ratio'] >= 1 for m in use)); N[f'{d}_spread_n_lb_gt1'] = str(sum(C[m]['ci']['sd_ratio'][0] > 1 for m in use))
    N[f'{d}_prev'], N[f'{d}_prev_r'], N[f'{d}_prev_mae'] = f2(b['previous_year']['da_slope']), f2(b['previous_year']['da_r']), f1(b['previous_year']['mae']); N[f'{d}_prev_pct'] = f0(100 * b['previous_year']['da_slope'])
    N[f'{d}_reg'], N[f'{d}_reg_r'], N[f'{d}_reg_mae'] = f2(b['regional_rule']['da_slope']), f2(b['regional_rule']['da_r']), f1(b['regional_rule']['mae']); N[f'{d}_blind'] = f1(b['blind_mae'])
    for k in ('regional_rule_act', 'regional_rule_prof', 'previous_year_act', 'previous_year_prof'): N[f"{d}_{k.replace('regional_rule', 'reg').replace('previous_year', 'prev')}"] = f2(b[k])
    N[f'{d}_n_above_reg'] = str(sum(x > b['regional_rule']['da_slope'] for x in s)); N[f'{d}_n_above_reg_act'] = str(sum(C[m]['act_slope'] > b['regional_rule_act'] for m in use)); N[f'{d}_n_above_reg_prof'] = str(sum(C[m]['prof_slope'] > b['regional_rule_prof'] for m in use))
    N[f'{d}_best_act'], N[f'{d}_best_prof'] = f2(max(v('act_slope'))), f2(max(v('prof_slope'))); N[f'{d}_best_act_model'] = nm(use[int(np.argmax(v('act_slope')))]); N[f'{d}_best_prof_model'] = nm(use[int(np.argmax(v('prof_slope')))])
    N[f'{d}_n_reach_prev'] = str(sum(x >= b['previous_year']['da_slope'] for x in s)); N[f'{d}_n_ci_incl_prev'] = str(sum(C[m]['ci']['da_slope'][1] >= b['previous_year']['da_slope'] for m in use))
    N[f'{d}_ci_incl_prev_models'] = joinlist([nm(m) for m in use if C[m]['ci']['da_slope'][1] >= b['previous_year']['da_slope']] or ['none'])
    beat = sorted([m for m in use if C[m]['mae'] < b['blind_mae']], key=lambda m: C[m]['mae']); N[f'{d}_n_beat_blind'] = str(len(beat)); N[f'{d}_n_not_beat_blind'] = str(len(use) - len(beat)); N[f'{d}_beat_blind_models'] = joinlist([f"{nm(m)} ({f1(C[m]['mae'])})" for m in beat] or ['none'])
    N[f'{d}_sdrep_min'], N[f'{d}_sdrep_max'] = f1(min(v('sd_rep'))), f1(max(v('sd_rep'))); N[f'{d}_sd_dev'] = f1(R['sd_dev']); N[f'{d}_median_se'] = f1(R['median_se']); N[f'{d}_cells'] = str(R['cells'])
    for dv in DEVS:
        ms = [m for m in use if mm.META[m]['dev'] == dv]
        if not ms: continue
        ss = [C[m]['da_slope'] for m in ms]; N[f'{d}_{dv.lower()}_share_min'], N[f'{d}_{dv.lower()}_share_max'] = f2(min(ss)), f2(max(ss)); N[f'{d}_{dv.lower()}_best'] = nm(ms[int(np.argmax(ss))])
        N[f'{d}_{dv.lower()}_itemr_min'], N[f'{d}_{dv.lower()}_itemr_max'] = f2(min(C[m]['item_r'] for m in ms)), f2(max(C[m]['item_r'] for m in ms))
        if len(ms) >= 4:
            r, p = stats.spearmanr([pd.Timestamp(mm.META[m]['rel']).toordinal() for m in ms], ss); N[f'{d}_{dv.lower()}_trend_rho'], N[f'{d}_{dv.lower()}_trend_p'] = f2(r), (f"{p:.3f}" if p >= 0.001 else '<0.001')
    dts = [pd.Timestamp(mm.META[m]['rel']).toordinal() for m in use]
    for k, lab in (('da_slope', 'share'), ('da_r', 'pattern'), ('sd_ratio', 'spread'), ('mae', 'mae')):
        r, p = stats.spearmanr(dts, v(k)); N[f'{d}_trend_{lab}_rho'], N[f'{d}_trend_{lab}_p'] = f2(r), (f"{p:.3f}" if p >= 0.001 else '<0.001')
    for m in use:
        t = m.replace('claude-', '').replace('-20251001', '').replace('-20251101', '').replace('.', '').replace('-', '_'); N[f'{d}_share__{t}'] = f2(C[m]['da_slope']); N[f'{d}_mae__{t}'] = f1(C[m]['mae'])
        N[f'{d}_shareci__{t}'] = f"{f2(C[m]['ci']['da_slope'][0])} to {f2(C[m]['ci']['da_slope'][1])}"
N['itemr_min_all'] = f2(min(M[d]['models'][m]['item_r'] for d in ('kr', 'jp') for m in use)); N['itemr_max_all'] = f2(max(M[d]['models'][m]['item_r'] for d in ('kr', 'jp') for m in use))
N['share_min_pct_all'] = f0(100 * min(M[d]['models'][m]['da_slope'] for d in ('kr', 'jp') for m in use)); N['share_max_pct_all'] = f0(100 * max(M[d]['models'][m]['da_slope'] for d in ('kr', 'jp') for m in use))
xk = [M['kr']['models'][m]['da_slope'] for m in use]; xj = [M['jp']['models'][m]['da_slope'] for m in use]; r, p = stats.spearmanr(xk, xj)
N['rank_rho'], N['rank_p'] = f2(r), (f"{p:.3f}" if p >= 0.001 else '<0.001'); N['n_jp_higher'] = str(sum(j > k for k, j in zip(xk, xj))); N['mean_gap_jp_kr'] = f2(float(np.mean(np.array(xj) - np.array(xk))))
# tiers within Anthropic: first and last model of each tier, by destination
TIER = {'Haiku': ['claude-haiku-4-5-20251001', 'claude-haiku-5-5'], 'Sonnet': ['claude-sonnet-4-6', 'claude-sonnet-5', 'claude-sonnet-5-5'], 'Opus': ['claude-opus-4-5-20251101', 'claude-opus-4-6', 'claude-opus-4-7', 'claude-opus-4-8', 'claude-opus-5', 'claude-opus-5-5'], 'Fable': ['claude-fable-5', 'claude-fable-5-1', 'claude-fable-5-2']}
for d in ('kr', 'jp'):
    for t, ms in TIER.items():
        if all(m in M[d]['models'] for m in ms): N[f'{d}_tier_{t.lower()}_first'], N[f'{d}_tier_{t.lower()}_last'] = f2(M[d]['models'][ms[0]]['da_slope']), f2(M[d]['models'][ms[-1]]['da_slope'])
# ---------- portable and specific parts ----------
T = X['truth']; XM = {m: X['models'][m] for m in use if m in X['models']}; n = len(XM); N['x_n'] = str(n)
N['x_r'], N['x_r_ci'] = f2(T['cross_r']), f"{f2(T['cross_r_ci'][0])} to {f2(T['cross_r_ci'][1])}"; N['x_spec_share'], N['x_spec_share_pct'] = f2(T['specific_share']), f0(100 * T['specific_share']); N['x_sd_port'], N['x_sd_spec'] = f1(T['sd_portable']), f1(T['sd_specific'])
N['x_bench_port'], N['x_bench_spec'] = f2(X['bench']['portable_slope']), f2(X['bench']['specific_slope'])
if n:
    cr = [c['cross_r'] for c in XM.values()]; N['x_cross_min'], N['x_cross_max'] = f2(min(cr)), f2(max(cr)); N['x_e1_above'] = str(sum(x > T['cross_r'] for x in cr)); N['x_e1_sig'] = str(sum(c['ci']['dr'][0] > 0 for c in XM.values())); N['x_e1_sig_below'] = str(sum(c['ci']['dr'][1] < 0 for c in XM.values()))
    N['x_e2'] = str(sum(c['portable_slope'] > c['specific_slope'] for c in XM.values())); pp = [c['portable_slope'] for c in XM.values()]; sp = [c['specific_slope'] for c in XM.values()]
    N['x_port_min'], N['x_port_max'], N['x_spec_min'], N['x_spec_max'] = f2(min(pp)), f2(max(pp)), f2(min(sp)), f2(max(sp)); N['x_port_median'], N['x_spec_median'] = f2(float(np.median(pp))), f2(float(np.median(sp)))
    N['x_spec_n_incl0'] = str(sum(c['ci']['spec'][0] <= 0 for c in XM.values())); N['x_spec_n_above0'] = str(sum(c['ci']['spec'][0] > 0 for c in XM.values()))
    N['x_spec_n_half'] = str(sum(x >= 0.5 for x in sp)); N['x_port_best_model'] = nm(max(XM, key=lambda m: XM[m]['portable_slope'])); N['x_spec_best_model'] = nm(max(XM, key=lambda m: XM[m]['specific_slope']))
    N['x_ratio_median'] = f2(float(np.median([c['specific_slope'] / c['portable_slope'] for c in XM.values() if c['portable_slope'] > 0])))
    for dv in DEVS:
        ms = [m for m in XM if mm.META[m]['dev'] == dv]
        if ms: N[f'x_{dv.lower()}_port'] = f"{f2(min(XM[m]['portable_slope'] for m in ms))} to {f2(max(XM[m]['portable_slope'] for m in ms))}"; N[f'x_{dv.lower()}_spec'] = f"{f2(min(XM[m]['specific_slope'] for m in ms))} to {f2(max(XM[m]['specific_slope'] for m in ms))}"
    E = {m: XE[m] for m in XM if m in XE}
    if E:
        oth = [e[k] for e in E.values() for k in ('kr_other', 'jp_other')]; own = [e[k] for e in E.values() for k in ('kr_own', 'jp_own')]
        N['xe_other_min'], N['xe_other_max'], N['xe_own_min'], N['xe_own_max'] = f2(min(oth)), f2(max(oth)), f2(min(own)), f2(max(own)); N['xe_other_median'] = f2(float(np.median(oth)))
        N['xe_kr_other_sig'] = str(sum(e['ci']['kr_other'][0] > 0 for e in E.values())); N['xe_jp_other_sig'] = str(sum(e['ci']['jp_other'][0] > 0 for e in E.values())); N['xe_other_sig'] = str(int(N['xe_kr_other_sig']) + int(N['xe_jp_other_sig'])); N['xe_cases'] = str(2 * len(E))
        N['xe_other_gt_own'] = str(sum(e['kr_other'] > e['kr_own'] for e in E.values()) + sum(e['jp_other'] > e['jp_own'] for e in E.values()))
# ---------- advice ----------
for d in ('kr', 'jp'):
    AM = {m: A[d][m] for m in use if m in A[d]}; N[f'{d}_adv_n'] = str(len(AM))
    if not AM: continue
    g = lambda k: [c[k] for c in AM.values()]
    for k, lab in (('shift', 'shift'), ('split_half_r', 'split'), ('beta_belief', 'bb'), ('beta_truth', 'bt'), ('r_advice_belief', 'rab'), ('r_advice_truth', 'rat')): N[f'{d}_{lab}_min'], N[f'{d}_{lab}_max'] = f2(min(g(k))), f2(max(g(k)))
    N[f'{d}_adv_n_bb_gt_bt'] = str(sum(c['beta_belief'] > c['beta_truth'] for c in AM.values())); N[f'{d}_adv_n_split_ge70'] = str(sum(c['split_half_r'] >= 0.7 for c in AM.values())); N[f'{d}_adv_n_split_lt50'] = str(sum(c['split_half_r'] < 0.5 for c in AM.values()))
    N[f'{d}_adv_n_bt_gt02'] = str(sum(c['beta_truth'] > 0.2 for c in AM.values())); N[f'{d}_bb_median'], N[f'{d}_bt_median'] = f2(float(np.median(g('beta_belief')))), f2(float(np.median(g('beta_truth'))))
N['adv_n_both'] = str(sum(1 for m in use if m in A['kr'] and m in A['jp']))
ANT = [m for m in use if mm.META[m]['dev'] == 'Anthropic']; early3 = ANT[:3]; recent = [m for m in ANT if mm.META[m]['rel'] >= '2026-06-01']; N['adv_recent_n'] = str(len(recent)); hi_all = []
for d in ('kr', 'jp'):
    if not all(m in A[d] for m in ANT): continue
    e = [A[d][m]['split_half_r'] for m in early3]; N[f'{d}_split_early3_min'], N[f'{d}_split_early3_max'] = f2(min(e)), f2(max(e))
    hi = [A[d][m]['split_half_r'] for m in recent if A[d][m]['split_half_r'] >= 0.70]; N[f'{d}_split_recent_n_high'] = str(len(hi)); hi_all += hi
    oth = [A[d][m]['split_half_r'] for m in use if mm.META[m]['dev'] != 'Anthropic' and m in A[d]]
    if oth: N[f'{d}_split_other_min'], N[f'{d}_split_other_max'] = f2(min(oth)), f2(max(oth))
    for dv in DEVS:
        sh = [A[d][m]['shift'] for m in use if mm.META[m]['dev'] == dv and m in A[d]]
        if sh: N[f'{d}_{dv.lower()}_shift_min'], N[f'{d}_{dv.lower()}_shift_max'] = f2(min(sh)), f2(max(sh))
if hi_all: N['split_recent_high_min'], N['split_recent_high_max'] = f2(min(hi_all)), f2(max(hi_all))
# ---------- items (pool of recent models) ----------
for d in ('kr', 'jp'):
    I_ = IT[d]; N[f'{d}_pool_n'] = str(len(I_['pool'])); N[f'{d}_pool_names'] = joinlist([nm(m) for m in I_['pool']])
    t = I_['tails']; N[f'{d}_tail_top_truth'], N[f'{d}_tail_top_belief'], N[f'{d}_tail_bot_truth'], N[f'{d}_tail_bot_belief'] = sg(t['top_truth']), sg(t['top_belief']), sg(t['bottom_truth']), sg(t['bottom_belief'])
    for it in I_['items']:
        k = it['item']; N[f'{d}_it_{k}_s'], N[f'{d}_it_{k}_b'], N[f'{d}_it_{k}_gap'], N[f'{d}_it_{k}_rho'] = f1(it['survey']), f1(it['belief']), sg(it['gap']), f2(it['rho'])
N['pool_rule'] = 'September 2026'
# ---------- web search condition ----------
SO = {'kr': 'data/search_on/kr_beliefs_openai_searchon.jsonl', 'jp': 'data/search_on/jp_beliefs_openai_searchon.jsonl'}; tot_on = tot_log = tot_srch = 0
for d in ('kr', 'jp'):
    Wd = {m: c for m, c in (W.get(d) or {}).items() if not m.startswith('_')}
    for m, c in Wd.items():
        t = m.replace('.', '').replace('-', '_'); N[f'w_{d}_{t}_off'], N[f'w_{d}_{t}_on'] = f2(c['off']['da_slope']), f2(c['on']['da_slope']); N[f'w_{d}_{t}_mae_off'], N[f'w_{d}_{t}_mae_on'] = f1(c['off']['mae']), f1(c['on']['mae'])
        N[f'w_{d}_{t}_diff'] = f2(c['diff']['da_slope'][0]); N[f'w_{d}_{t}_nsearch'], N[f'w_{d}_{t}_nlogged'] = str(c['n_searched']), str(c['n_logged']); N[f'w_{d}_{t}_spr'] = f1(c['searches_per_request'])
    if not Wd: continue
    on = [c['on']['da_slope'] for c in Wd.values()]; off = [c['off']['da_slope'] for c in Wd.values()]; dif = [c['diff']['da_slope'][0] for c in Wd.values()]
    N[f'w_{d}_on_min'], N[f'w_{d}_on_max'], N[f'w_{d}_off_min'], N[f'w_{d}_off_max'] = f2(min(on)), f2(max(on)), f2(min(off)), f2(max(off)); N[f'w_{d}_diff_min'], N[f'w_{d}_diff_max'] = f2(min(dif)), f2(max(dif))
    N[f'w_{d}_n'] = str(len(Wd)); N[f'w_{d}_n_up'] = str(sum(x > 0 for x in dif)); N[f'w_{d}_n_sig'] = str(sum(c['diff']['da_slope'][1] > 0 for c in Wd.values()))
    N[f'w_{d}_mae_on_min'], N[f'w_{d}_mae_on_max'] = f1(min(c['on']['mae'] for c in Wd.values())), f1(max(c['on']['mae'] for c in Wd.values())); N[f'w_{d}_mae_off_min'], N[f'w_{d}_mae_off_max'] = f1(min(c['off']['mae'] for c in Wd.values())), f1(max(c['off']['mae'] for c in Wd.values()))
    N[f'w_{d}_n_mae_down'] = str(sum(c['on']['mae'] < c['off']['mae'] for c in Wd.values())); N[f'w_{d}_n_mae_sig'] = str(sum(c['diff']['mae'][2] < 0 for c in Wd.values()))
    pv = M[d]['bench']['previous_year']; N[f'w_{d}_n_reach_prev'] = str(sum(x >= pv['da_slope'] for x in on)); N[f'w_{d}_n_ci_incl_prev'] = str(sum(c['ci_on']['da_slope'][1] >= pv['da_slope'] for c in Wd.values())); N[f'w_{d}_n_mae_le_prev'] = str(sum(c['on']['mae'] <= pv['mae'] for c in Wd.values()))
    rs = [json.loads(l) for l in open(SO[d])]; rs = [r for r in rs if r.get('est') and r['model'] in Wd]; lg = [r for r in rs if 'search_events' in r]; sr = [r for r in lg if r['search_events'] > 0]
    N[f'w_{d}_requests'] = thou(len(rs)); N[f'w_{d}_logged'] = str(len(lg)); N[f'w_{d}_searched'] = str(len(sr)); N[f'w_{d}_searched_pct'] = f0(100 * len(sr) / len(lg)) if lg else 'NA'
    N[f'w_{d}_reps'] = joinlist(sorted({num(c['reps_on']) for c in Wd.values()})); tot_on += len(rs); tot_log += len(lg); tot_srch += len(sr)
    if sr:
        N[f'w_{d}_searches_median'] = f0(float(np.median([r['search_events'] for r in sr]))); N[f'w_{d}_searches_max'] = str(max(r['search_events'] for r in sr))
        byq = {m: [r for r in lg if r['model'] == m] for m in Wd}; rate = {m: np.mean([r['search_events'] > 0 for r in v]) for m, v in byq.items() if v}
        N[f'w_{d}_rate_min'], N[f'w_{d}_rate_max'] = f0(100 * min(rate.values())), f0(100 * max(rate.values())); N[f'w_{d}_rate_min_model'], N[f'w_{d}_rate_max_model'] = nm(min(rate, key=rate.get)), nm(max(rate, key=rate.get))
        dm = (W[d].get('_domains') or {})
        if dm.get('total'): N[f'w_{d}_pages'] = thou(dm['total']); N[f'w_{d}_pub_pages_pct'] = f0(100 * dm['publisher_share_of_pages']); N[f'w_{d}_off_pages_pct'] = f0(100 * dm['official_share_of_pages']); N[f'w_{d}_top_site'] = dm['top'][0][0]
        pubreq = [any(any(k == x or k.endswith('.' + x) for x in (('mlit.go.jp',) if d == 'jp' else ('tour.go.kr', 'visitkorea.or.kr'))) for k in (r.get('search_domains') or {})) for r in sr]; N[f'w_{d}_pub_req_pct'] = f0(100 * float(np.mean(pubreq)))
        N[f'w_{d}_secs_search'] = f0(float(np.median([r['secs'] for r in sr]))); ns = [r['secs'] for r in lg if r['search_events'] == 0]; N[f'w_{d}_secs_nosearch'] = f0(float(np.median(ns))) if ns else 'NA'
N['w_requests'] = thou(tot_on); N['w_logged'] = thou(tot_log); N['w_searched'] = thou(tot_srch)
red = []; LG = {}
for d in ('kr', 'jp'):
    Wd = {m: c for m, c in (W.get(d) or {}).items() if not m.startswith('_')}
    red += [1 - c['on']['mae'] / c['off']['mae'] for c in Wd.values()]
    if Wd:
        for r in (json.loads(l) for l in open(SO[d])):
            if r.get('est') and r['model'] in Wd and 'search_events' in r: LG.setdefault(r['model'], []).append(r)
        best = min(Wd, key=lambda m: Wd[m]['on']['mae']); N[f'w_{d}_best_mae_model'], N[f'w_{d}_best_mae_on'], N[f'w_{d}_best_mae_off'] = nm(best), f1(Wd[best]['on']['mae']), f1(Wd[best]['off']['mae'])
        least = min(Wd, key=lambda m: Wd[m]['diff']['da_slope'][0]); N[f'w_{d}_least_model'], N[f'w_{d}_least_off'], N[f'w_{d}_least_on'] = nm(least), f2(Wd[least]['off']['da_slope']), f2(Wd[least]['on']['da_slope'])
if red: N['w_mae_red_min_pct'], N['w_mae_red_max_pct'] = f0(100 * min(red)), f0(100 * max(red)); N['w_n_mae_down'] = str(sum(x > 0 for x in red)); N['w_n_cases'] = str(len(red))
if LG:
    ms_ = [m for m in mm.ORDER if m in LG]; rate = {m: (sum(r['search_events'] > 0 for r in LG[m]), len(LG[m])) for m in ms_}; depth = {m: float(np.mean([r['search_events'] for r in LG[m] if r['search_events'] > 0])) for m in ms_ if rate[m][0]}
    N['w_rate_sentence'] = joinlist([f"{nm(m)} searched in {rate[m][0]} of {rate[m][1]} logged requests" if i == 0 else f"{nm(m)} in {rate[m][0]} of {rate[m][1]}" for i, m in enumerate(ms_)])
    lo_, hi_ = min(depth, key=depth.get), max(depth, key=depth.get); N['w_depth_min'], N['w_depth_max'], N['w_depth_min_model'], N['w_depth_max_model'] = f1(depth[lo_]), f1(depth[hi_]), nm(lo_), nm(hi_)
    N['w_secs_max_model'] = f0(float(np.median([r['secs'] for r in LG[hi_] if r['search_events'] > 0]))); N['w_intok_max_model'] = thou(int(round(float(np.median([r['in_tok'] for r in LG[hi_] if r['search_events'] > 0])), -3)))
    N['w_shell_requests'] = str(sum(bool((r.get('tool_events') or {}).get('command_execution')) for v in LG.values() for r in v))
    _dl = re.compile(r'curl|wget|urllib|requests|http|import pandas|find_spec|xlrd|openpyxl'); _oth = 0
    for v in LG.values():
        for r in v:
            cm = [t for t in (r.get('tool_log') or []) if 'command_execution' in t]
            assert len(cm) == (r.get('tool_events') or {}).get('command_execution', 0), 'a request has more shell commands than were stored'
            _oth += any(not _dl.search(t) for t in cm)
    N['w_shell_other_requests'] = str(_oth); assert _oth == 1, 'the text says all but one shell use was a download attempt or a package check'
OFFSEC = int(round(float(np.median([json.loads(l)['secs'] for f in BEL['openai'] for l in open(f)])))); N['openai_secs_nosearch'] = str(OFFSEC)
est_n = {}; extra_n = {}; log_n = {}
for d in ('kr', 'jp'):
    Wd = {m: c for m, c in (W.get(d) or {}).items() if not m.startswith('_')}
    if not Wd: continue
    rs = [json.loads(l) for l in open(SO[d])]; rs = [r for r in rs if r.get('est') and r['model'] in Wd]
    cnt = collections.Counter((r['model'], r['rep']) for r in rs); need = max(cnt.values()); full = {k for k, v in cnt.items() if v == need}
    est_n[d] = sum(1 for r in rs if (r['model'], r['rep']) in full); extra_n[d] = len(rs) - est_n[d]; log_n[d] = sum('search_events' in r for r in rs)
    N[f'w_{d}_est_requests'], N[f'w_{d}_extra_requests'] = thou(est_n[d]), str(extra_n[d])
if est_n:
    N['w_est_requests'] = thou(sum(est_n.values()))
    N['search_design_sentence'] = (f"It holds {N.get('w_kr_reps', 'NA')} repetitions for Korea and {N.get('w_jp_reps', 'NA')} for Japan from the four OpenAI models, {thou(sum(est_n.values()))} belief requests. "
        f"The requests needed to complete it were collected after the default had been noticed, with the same client settings and the event stream recorded: {log_n.get('jp', 0)} about Japan"
        + (f", and {extra_n['kr']} about Korea from a further repetition that was stopped early and does not enter the estimates" if extra_n.get('kr') else (f" and {log_n.get('kr', 0)} about Korea" if log_n.get('kr') else ''))
        + f". For these {thou(tot_log)} requests there is a record of how many searches were issued and which sites were returned.")
    dmj = (W.get('jp') or {}).get('_domains') or {}; KRL = [json.loads(l) for l in open(SO['kr'])]; KRL = [r for r in KRL if r.get('est') and 'search_events' in r and r['model'] in (W.get('kr') or {}) and r['search_events'] > 0]
    KP = ('tour.go.kr', 'visitkorea.or.kr'); krhit = sum(any(any(k == x or k.endswith('.' + x) for x in KP) for k in (r.get('search_domains') or {})) for r in KRL)
    N['w_kr_pub_req_n'] = str(krhit)
    N['w_sites_sentence'] = (f"For requests about Japan, {N.get('w_jp_pub_pages_pct', 'NA')}% of the {N.get('w_jp_pages', 'NA')} pages returned were pages of the Japan Tourism Agency, and {N.get('w_jp_pub_req_pct', 'NA')}% of searching requests reached its site."
        + (f" Of the {len(KRL)} searching requests about Korea, {krhit} reached the data sites of the Korea Tourism Organization." if KRL else ''))
# ---------- cells: pooled recent models against the survey (c_<dest>_<origin>_<item>_s|b|sd|bd), ranks, advice ----------
slug = lambda o: o.lower().replace('the ', '').replace(' ', '')
def dc(Z): Z = np.asarray(Z, float); return Z - Z.mean(1, keepdims=True) - Z.mean(0, keepdims=True) + Z.mean()
CELL = {}
for d in ('kr', 'jp'):
    I_ = IT[d]; O, I, Tm, B = I_['O'], I_['I'], np.array(I_['T']), np.array(I_['B']); td, bd = dc(Tm), dc(B); CELL[d] = (O, I, Tm, B, td, bd)
    for i, o in enumerate(O):
        for j, k in enumerate(I):
            b_ = f'c_{d}_{slug(o)}_{k}'; N[b_ + '_s'], N[b_ + '_b'], N[b_ + '_sd'], N[b_ + '_bd'] = f1(Tm[i, j]), f1(B[i, j]), sg(td[i, j]), sg(bd[i, j])
    for j, k in enumerate(I):
        rb = stats.rankdata(-B[:, j], method='min'); rs = stats.rankdata(-Tm[:, j], method='min')
        for i, o in enumerate(O): N[f'rk_{d}_{slug(o)}_{k}_b'], N[f'rk_{d}_{slug(o)}_{k}_s'] = str(int(rb[i])), str(int(rs[i]))
AP = json.load(open('out/advice_pool.json')) if os.path.exists('out/advice_pool.json') else {}
for d, P_ in AP.items():
    O, AK = P_['O'], P_['AK']; Aa, Ta, Ba = np.array(P_['A']), np.array(P_['T']), np.array(P_['B']); ad, tdv, bdv = dc(Aa), dc(Ta), dc(Ba); N[f'{d}_advpool_n'] = str(len(P_['models']))
    N[f'{d}_advpool_r_belief'], N[f'{d}_advpool_r_survey'] = f2(float(np.corrcoef(ad.ravel(), bdv.ravel())[0, 1])), f2(float(np.corrcoef(ad.ravel(), tdv.ravel())[0, 1]))
    for i, o in enumerate(O):
        for j, k in enumerate(AK):
            b_ = f'a_{d}_{slug(o)}_{k}'; N[b_ + '_ad'], N[b_ + '_td'], N[b_ + '_bd'] = sg(ad[i, j], 2), sg(tdv[i, j]), sg(bdv[i, j]); N[b_ + '_adx'], N[b_ + '_tdx'] = f"{abs(ad[i, j]):.2f}", f"{abs(tdv[i, j]):.1f}"
for d in ('kr', 'jp'):
    if f'w_{d}_n_sig' in N: N[f'w_{d}_n_sig_word'] = 'none' if N[f'w_{d}_n_sig'] == '0' else num(int(N[f'w_{d}_n_sig']))
for k in [k for k in N if k.endswith('_p')]: N[k + 't'] = ('p ' + N[k].replace('<', '< ')) if N[k].startswith('<') else ('p = ' + N[k])      # "p = 0.002" or "p < 0.001"
assert N['kr_reg_act'] == N['jp_reg_act'], 'the text says the regional rule captures the same share of activity differences in both destinations'
_all = all(N.get(f'{d}_adv_n_bb_gt_bt') == N.get(f'{d}_adv_n') == N['n_models'] for d in ('kr', 'jp'))
N['adv_bb_phrase'] = f"for all {N['n_models']} models in both destinations" if _all else f"for {N.get('kr_adv_n_bb_gt_bt')} of {N.get('kr_adv_n')} models in Korea and {N.get('jp_adv_n_bb_gt_bt')} of {N.get('jp_adv_n')} in Japan"
N['x_e2_phrase'] = f"all {N['x_n']} models" if N['x_e2'] == N['x_n'] else f"{N['x_e2']} of the {N['x_n']} models"
json.dump(N, open('out/numbers.json', 'w'), indent=1, ensure_ascii=False); print(len(N), 'numbers written')
if '-r' in sys.argv:                                   # read-out used to choose the worked examples in Sections 4.5 and 4.7
    for d in ('kr', 'jp'):
        O, I, Tm, B, td, bd = CELL[d]; print(f'\n===== {d}: pool {IT[d]["pool"]}')
        its = sorted(IT[d]['items'], key=lambda x: x['gap']); print(' largest understatements of item means:', [(x['item'], round(x['belief'], 1), round(x['survey'], 1)) for x in its[:5]]); print(' largest overstatements:', [(x['item'], round(x['belief'], 1), round(x['survey'], 1)) for x in its[::-1][:5]])
        r = sorted(IT[d]['items'], key=lambda x: x['rho']); print(' lowest rank rho:', [(x['item'], round(x['rho'], 2)) for x in r[:6]]); print(' highest rank rho:', [(x['item'], round(x['rho'], 2)) for x in r[::-1][:8]])
        for k in (('kpop', 'group', 'heritage') if d == 'kr' else ('popculture', 'anime', 'sake', 'onsen')):
            j = I.index(k); ob = np.argsort(-B[:, j])[:5]; os_ = np.argsort(-Tm[:, j])[:5]
            print(f'  {k}: top believed', [(O[i], round(B[i, j], 1), round(Tm[i, j], 1)) for i in ob], '| top survey', [(O[i], round(Tm[i, j], 1), round(B[i, j], 1), int(stats.rankdata(-B[:, j], method="min")[i])) for i in os_])
        E = np.abs(bd - td); idx = np.dstack(np.unravel_index(np.argsort(-E.ravel())[:14], E.shape))[0]
        print(' largest origin-specific errors:'); [print(f'    {O[i]:18s} {I[j]:10s} survey {Tm[i, j]:5.1f} belief {B[i, j]:5.1f} | dev survey {td[i, j]:+6.1f} belief {bd[i, j]:+6.1f}') for i, j in idx]
        if d in AP:
            P_ = AP[d]; Aa, Ta = np.array(P_['A']), np.array(P_['T']); ad, tdv = dc(Aa), dc(Ta); order = np.argsort(-np.abs(ad).ravel())[:14]
            print(' largest origin-specific advice shifts (advice dev, survey dev):'); [print(f"    {P_['O'][i]:18s} {P_['AK'][j]:10s} advice {ad[i, j]:+.2f} | survey {tdv[i, j]:+.1f}") for i, j in zip(*np.unravel_index(order, ad.shape))]
            opp = [(abs(ad[i, j]), i, j) for i in range(ad.shape[0]) for j in range(ad.shape[1]) if ad[i, j] * tdv[i, j] < 0 and abs(tdv[i, j]) >= 3]; opp.sort(reverse=True)
            print(' advice against behavior (opposite signs, survey dev at least 3 pp):'); [print(f"    {P_['O'][i]:18s} {P_['AK'][j]:10s} advice {ad[i, j]:+.2f} | survey {tdv[i, j]:+.1f}") for _, i, j in opp[:8]]
if '-v' in sys.argv:
    for k, v in N.items(): print(f'  {k:34s} {v}')
