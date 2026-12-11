#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures 1-5 for the two-destination, three-developer version. Arial, 600 dpi, no em dashes.
Reads out/multi_results.json, out/cross_results.json, out/advice_multi.json and the belief files (for Figure 2)."""
import json, sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items, items_jp, models_meta as mm
plt.rcParams.update({'font.family': 'Arial', 'font.size': 8, 'axes.linewidth': 0.6, 'axes.spines.top': False, 'axes.spines.right': False,
                     'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'pdf.fonttype': 42, 'svg.fonttype': 'none'})
INK, MUTE, GRID, RED = '#1a1a1a', '#6b6b6b', '#e3e3e3', '#c0392b'
DEV = {'Anthropic': ('#2a78b5', 'o'), 'OpenAI': ('#2e9d6c', 's'), 'Google': ('#d9822b', '^')}
M = json.load(open('out/multi_results.json')); X = json.load(open('out/cross_results.json')); A = json.load(open('out/advice_multi.json'))
OUT = 'figs_v2'; os.makedirs(OUT, exist_ok=True)
def save(fig, name):
    p = f'{OUT}/{name}.png'; fig.savefig(p, dpi=600); plt.close(fig); im = Image.open(p)
    if im.mode != 'RGB': bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1] if im.mode == 'RGBA' else None); bg.save(p, dpi=(600, 600))
    print(name, 'written', Image.open(p).size)
both = [m for m in mm.ORDER if m in M['kr']['models'] and m in M['jp']['models']]; anyd = [m for m in mm.ORDER if m in M['kr']['models'] or m in M['jp']['models']]
def devlegend(ax, **kw):
    hs = [ax.scatter([], [], s=24, color=c, marker=mk, label=d) for d, (c, mk) in DEV.items() if any(mm.META[m]['dev'] == d for m in anyd)]; ax.legend(handles=hs, frameon=False, fontsize=7, **kw)

# ---------- Figure 1: share captured by model, two destinations ----------
ms = anyd[::-1]; fig, axes = plt.subplots(1, 2, figsize=(7.0, 0.215 * len(ms) + 1.05), sharey=True)
for ax, key in zip(axes, ('kr', 'jp')):
    R = M[key]; b = R['bench']
    for xv, txt, tier in ((1.0, 'Accurate', 0), (b['previous_year']['da_slope'], "Previous year's survey", 1), (b['regional_rule']['da_slope'], 'Regional rule', 0)):
        ax.plot([xv, xv], [-0.7, len(ms) - 0.35 + 0.75 * tier], color=MUTE, lw=0.7, ls=(0, (4, 3)), zorder=1); ax.text(xv, len(ms) - 0.3 + 0.75 * tier, txt, fontsize=6.2, color=MUTE, ha='center', va='bottom')
    for y, m in enumerate(ms):
        if m not in R['models']: continue
        c = R['models'][m]; col, mk = DEV[mm.META[m]['dev']]
        ax.plot(c['ci']['da_slope'], [y, y], color=col, lw=1.2, zorder=2, solid_capstyle='round'); ax.scatter([c['da_slope']], [y], s=22, color=col, marker=mk, zorder=3, edgecolor='white', lw=0.5)
    ax.set_xlim(0, 1.12); ax.set_ylim(-0.7, len(ms) + 1.25); ax.set_yticks(range(len(ms))); ax.set_yticklabels([mm.META[m]['name'] for m in ms], fontsize=7)
    ax.set_xlabel('Share of real origin differences captured'); ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
    ax.set_title(f"({'ab'[key == 'jp']}) Visitors to {R['name']}", fontsize=8.5, loc='left', color=INK, pad=4)
def figlegend(fig, handles, ncol): fig.legend(handles=handles, frameon=False, fontsize=7, loc='lower center', ncol=ncol, handletextpad=0.2, columnspacing=1.6, bbox_to_anchor=(0.5, 0.0))
def devhandles(ax): return [ax.scatter([], [], s=24, color=c, marker=mk, label=d) for d, (c, mk) in DEV.items() if any(mm.META[m]['dev'] == d for m in anyd)]
fig.tight_layout(w_pad=1.2, rect=(0, 0.045, 1, 1)); figlegend(fig, devhandles(axes[0]), 3); save(fig, 'Figure1')

# ---------- Figure 3: consistency across destinations and release date ----------
fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.65))
ax = axes[0]; ax.plot([0, 1], [0, 1], color=MUTE, lw=0.7, ls=(0, (4, 3)), zorder=1)
for m in both:
    col, mk = DEV[mm.META[m]['dev']]; ax.scatter([M['kr']['models'][m]['da_slope']], [M['jp']['models'][m]['da_slope']], s=22, color=col, marker=mk, zorder=3, edgecolor='white', lw=0.5)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect('equal'); ax.set_xlabel('Share captured, visitors to Korea'); ax.set_ylabel('Share captured, visitors to Japan'); ax.set_title('(a) Same models, two destinations', fontsize=8.5, loc='left')
ax.text(0.97, 0.93, 'Equal', fontsize=6.3, color=MUTE, ha='right', va='top', rotation=45, rotation_mode='anchor'); devlegend(ax, loc='lower right', handletextpad=0.2, borderaxespad=0.1)
for ax, key, lab in ((axes[1], 'kr', '(b) Korea, by release date'), (axes[2], 'jp', '(c) Japan, by release date')):
    R = M[key]
    for m in mm.ORDER:
        if m not in R['models']: continue
        col, mk = DEV[mm.META[m]['dev']]; d = pd.Timestamp(mm.META[m]['rel']); c = R['models'][m]
        ax.plot([d, d], c['ci']['da_slope'], color=col, lw=0.9, zorder=2, alpha=0.8); ax.scatter([d], [c['da_slope']], s=20, color=col, marker=mk, zorder=3, edgecolor='white', lw=0.5)
    ax.axhline(1, color=MUTE, lw=0.7, ls=(0, (4, 3))); ax.set_ylim(0, 1.08); ax.set_xlim(pd.Timestamp('2025-09-15'), pd.Timestamp('2026-12-15'))
    ax.set_xticks([pd.Timestamp(x) for x in ('2025-10-01', '2026-02-01', '2026-06-01', '2026-10-01')]); ax.set_xticklabels(['Oct\n2025', 'Feb\n2026', 'Jun\n2026', 'Oct\n2026'], fontsize=7)
    ax.set_ylabel('Share captured'); ax.set_title(lab, fontsize=8.5, loc='left'); ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(w_pad=1.0); save(fig, 'Figure3')

# ---------- Figure 4: portable versus destination-specific part ----------
ms = [m for m in mm.ORDER if m in X['models']][::-1]; fig, ax = plt.subplots(figsize=(5.4, 0.215 * (len(ms) + 1) + 1.0))
ax.axvline(0, color=INK, lw=0.6); yb = len(ms) + 0.35
ax.plot([X['bench']['specific_slope'], X['bench']['portable_slope']], [yb, yb], color=GRID, lw=2.0, zorder=1, solid_capstyle='round')
ax.scatter([X['bench']['portable_slope']], [yb], s=22, color=INK, zorder=3, edgecolor='white', lw=0.5); ax.scatter([X['bench']['specific_slope']], [yb], s=20, facecolor='white', edgecolor=INK, lw=1.0, zorder=3)
ax.axhline(len(ms) - 0.32, color=MUTE, lw=0.5)
for y, m in enumerate(ms):
    c = X['models'][m]; col, mk = DEV[mm.META[m]['dev']]
    ax.plot([c['specific_slope'], c['portable_slope']], [y, y], color=GRID, lw=2.0, zorder=1, solid_capstyle='round')
    ax.plot(c['ci']['spec'], [y - 0.13, y - 0.13], color=col, lw=0.8, alpha=0.75, zorder=2); ax.plot(c['ci']['port'], [y + 0.13, y + 0.13], color=col, lw=0.8, alpha=0.75, zorder=2)
    ax.scatter([c['portable_slope']], [y + 0.13], s=22, color=col, marker=mk, zorder=3, edgecolor='white', lw=0.5); ax.scatter([c['specific_slope']], [y - 0.13], s=20, facecolor='white', edgecolor=col, marker=mk, lw=1.0, zorder=3)
hs = [ax.scatter([], [], s=22, color=MUTE, label='Portable part (same in both destinations)'), ax.scatter([], [], s=20, facecolor='white', edgecolor=MUTE, lw=1.0, label='Destination-specific part')]
ax.set_yticks(list(range(len(ms))) + [yb]); ax.set_yticklabels([mm.META[m]['name'] for m in ms] + ["Previous year's survey"], fontsize=7)
ax.set_xlim(-0.15, 1.05); ax.set_ylim(-0.7, len(ms) + 0.95); ax.set_xlabel("Share of the survey's origin differences captured"); ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.legend(handles=hs, frameon=False, fontsize=7, loc='lower center', ncol=2, handletextpad=0.2, columnspacing=1.6, bbox_to_anchor=(0.5, 0.0)); save(fig, 'Figure4')

# ---------- Figure 2: believed against actual deviations, pooled recent models ----------
POOL = json.load(open('out/items_multi.json'))
def dc(Z): return Z - Z.mean(1, keepdims=True) - Z.mean(0, keepdims=True) + Z.mean()
def mats(key):
    if key == 'kr':
        O, I, na = list(items.NAT.values()), list(items.ACT) + list(items.PROF), len(items.ACT); T = pd.read_csv('data/truth_cells.csv'); T['country'] = T.nation.map(items.NAT)
        files = ['data/beliefs.jsonl', 'data/beliefs_openai.jsonl', 'data/beliefs_google.jsonl']; get = lambda d: (d['model'], items.NAT[int(d['target'])], d['rep'], d['est']) if d.get('est') and d.get('arm') == 'main' else None
    else:
        O, I, na = list(items_jp.NAT.values()), list(items_jp.ACT) + list(items_jp.PROF), len(items_jp.ACT); T = pd.read_csv('data/jp_truth_cells.csv')
        files = ['data/jp_beliefs_anthropic.jsonl', 'data/jp_beliefs_openai.jsonl', 'data/jp_beliefs_google.jsonl']; get = lambda d: (d['model'], d['target'], d['rep'], d['est']) if d.get('est') and d.get('kind') == 'beliefs' else None
    Tm = T[T['sample'] == 'all'].pivot(index='country', columns='item', values='truth').reindex(index=O, columns=I).values; cube = {}
    for f in files:
        if not os.path.exists(f): continue
        for l in open(f):
            g = get(json.loads(l))
            if g is None or g[0] not in POOL[key]['pool']: continue
            m, o, rep, est = g; Z = cube.setdefault(m, {}).setdefault(rep, np.full((len(O), len(I)), np.nan))
            for k, v in est.items():
                if k in I: Z[O.index(o), I.index(k)] = v
    B = np.mean([np.mean([v for v in reps.values() if not np.isnan(v).any()], 0) for reps in cube.values()], 0); return O, I, na, Tm, B
fig, axes = plt.subplots(2, 2, figsize=(7.0, 6.9)); n = 0
for r, key in enumerate(('kr', 'jp')):
    O, I, na, Tm, B = mats(key)
    for c, (sl, ttl, lim) in enumerate(((slice(0, na), 'activities', 32), (slice(na, None), 'trip profile', 58))):
        ax = axes[r, c]; x, y = dc(Tm[:, sl]), dc(B[:, sl]); b = float((x * y).sum() / (x * x).sum())
        ax.axhline(0, color=GRID, lw=0.8, zorder=0); ax.axvline(0, color=GRID, lw=0.8, zorder=0); ax.plot([-lim, lim], [-lim, lim], color=MUTE, lw=0.8, ls=(0, (4, 3)), label='Accurate (slope 1)')
        ax.plot([-lim, lim], [-lim * b, lim * b], color=RED, lw=1.2, label=f'Fitted (slope {b:.2f})'); ax.scatter(x.ravel(), y.ravel(), s=7, color='#2a78b5', alpha=0.5, lw=0, zorder=3)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect('equal'); ax.set_title(f"({'abcd'[n]}) {M[key]['name']}, {ttl}, {x.shape[1]} items", fontsize=8.5, loc='left', color=INK); n += 1
        ax.set_xlabel('Survey: origin-specific deviation (pp)'); ax.set_ylabel('Model belief: origin-specific deviation (pp)'); ax.legend(frameon=False, fontsize=7, loc='upper left', handlelength=1.6)
fig.tight_layout(w_pad=1.5, h_pad=1.2); save(fig, 'Figure2')

# ---------- Figure 5: advice follows beliefs ----------
ms = [m for m in mm.ORDER if m in A['kr'] or m in A['jp']][::-1]; fig, axes = plt.subplots(1, 2, figsize=(7.0, 0.215 * len(ms) + 0.95), sharey=True)
for ax, key in zip(axes, ('kr', 'jp')):
    ax.axvline(0, color=INK, lw=0.6)
    for y, m in enumerate(ms):
        if m not in A[key]: continue
        c = A[key][m]; col, mk = DEV[mm.META[m]['dev']]; ax.plot([c['beta_truth'], c['beta_belief']], [y, y], color=GRID, lw=2.0, zorder=1, solid_capstyle='round')
        ax.scatter([c['beta_belief']], [y], s=22, color=col, marker=mk, zorder=3, edgecolor='white', lw=0.5); ax.scatter([c['beta_truth']], [y], s=20, facecolor='white', edgecolor=col, marker=mk, lw=1.0, zorder=3)
    ax.set_xlim(-0.3, 0.9); ax.set_ylim(-0.7, len(ms) - 0.3); ax.set_yticks(range(len(ms))); ax.set_yticklabels([mm.META[m]['name'] for m in ms], fontsize=7); ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
    ax.set_xlabel('Standardized regression coefficient'); ax.set_title(f"({'ab'[key == 'jp']}) Advice on {M[key]['name']}", fontsize=8.5, loc='left', color=INK)
hs = [axes[1].scatter([], [], s=22, color=MUTE, label="Coefficient on the model's own beliefs"), axes[1].scatter([], [], s=20, facecolor='white', edgecolor=MUTE, lw=1.0, label='Coefficient on the survey')]
fig.tight_layout(w_pad=1.2, rect=(0, 0.05, 1, 1)); fig.legend(handles=hs, frameon=False, fontsize=7, loc='lower center', ncol=2, handletextpad=0.2, columnspacing=1.6, bbox_to_anchor=(0.5, 0.0)); save(fig, 'Figure5')
