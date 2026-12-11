# -*- coding: utf-8 -*-
"""Shared definitions (identical to analyze_multi.py): double centering, accuracy components, pigeonhole bootstrap."""
import numpy as np
def dc(M): return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
def comps(Bm, Tm):
    x, y = dc(Tm).ravel(), dc(Bm).ravel(); r = np.corrcoef(x, y)[0, 1]; sdr = y.std() / x.std()
    return dict(mae=float(np.abs(Bm - Tm).mean()), elev=float(Bm.mean() - Tm.mean()), item_r=float(np.corrcoef(Bm.mean(0), Tm.mean(0))[0, 1]), origin_r=float(np.corrcoef(Bm.mean(1), Tm.mean(1))[0, 1]), da_r=float(r), sd_ratio=float(sdr), da_slope=float(r * sdr))
def boot(C, Tm, Sm, NB, RNG):
    R_, O, K = C.shape; out = {k: [] for k in ('da_r', 'sd_ratio', 'da_slope', 'mae')}
    for _ in range(NB):
        oi, ki, ri = RNG.integers(0, O, O), RNG.integers(0, K, K), RNG.integers(0, R_, R_)
        if len(set(oi)) < 4 or len(set(ki)) < 4: continue
        c = comps(C[ri][:, oi][:, :, ki].mean(0), (Tm + RNG.normal(0, 1, Tm.shape) * Sm)[oi][:, ki])
        for k in out: out[k].append(c[k])
    return {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in out.items()}
def boot_diff(Ca, Cb, Tm, Sm, NB, RNG):
    """Difference a minus b in each component, with the same resampled origins, items and survey draw for both."""
    O, K = Tm.shape; out = {k: [] for k in ('da_r', 'sd_ratio', 'da_slope', 'mae')}
    for _ in range(NB):
        oi, ki = RNG.integers(0, O, O), RNG.integers(0, K, K)
        if len(set(oi)) < 4 or len(set(ki)) < 4: continue
        Tt = (Tm + RNG.normal(0, 1, Tm.shape) * Sm)[oi][:, ki]
        a = comps(Ca[RNG.integers(0, len(Ca), len(Ca))][:, oi][:, :, ki].mean(0), Tt); b = comps(Cb[RNG.integers(0, len(Cb), len(Cb))][:, oi][:, :, ki].mean(0), Tt)
        for k in out: out[k].append(a[k] - b[k])
    pa, pb = comps(Ca.mean(0), Tm), comps(Cb.mean(0), Tm)
    return {k: (float(pa[k] - pb[k]), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in out.items()}
