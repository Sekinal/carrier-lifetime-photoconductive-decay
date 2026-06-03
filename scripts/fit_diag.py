"""Diagnostic: overlay the body fit on data (linear + semilog) for several traces."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
from fit_decay import prep, extract, U_HI, U_LO

idxs = [int(a) for a in sys.argv[1:]] or [0, 13, 14, 15, 16, 26, 40, 48]
n = len(idxs)
fig, axes = plt.subplots(2, n, figsize=(2.9 * n, 6.6))
for j, i in enumerate(idxs):
    t, v = prep(i)
    m = extract(i)
    ax, ax2 = axes[0, j], axes[1, j]
    if m is None:
        ax.set_title(f"idx {i:02d} FAIL"); continue
    v1, S, tau = m["v1"], m["S"], m["tau"]
    u = (v - v1) / S
    win = (t >= m["t_hi"]) & (t <= m["t_lo"]) & (u > 0.04)
    # reconstruct fit line
    tt = np.linspace(m["t_hi"], m["t_lo"], 100)
    u0 = U_HI  # at t_hi u~U_HI
    ufit = u0 * np.exp(-(tt - m["t_hi"]) / tau)
    ax.plot(t, u, ".", ms=2.5, color="0.6")
    ax.plot(t[win], u[win], ".", ms=3, color="tab:blue")
    ax.plot(tt, ufit, "r-", lw=1.5)
    ax.axhline(U_HI, color="g", ls=":", lw=0.6); ax.axhline(U_LO, color="g", ls=":", lw=0.6)
    ax.set_title(f"idx {i:02d}  τ={tau:.0f}µs R²={m['tau_r2']:.3f}", fontsize=9)
    ax.set_ylim(-0.05, 1.1); ax.set_xlabel("t (µs)")
    y = u
    good = y > 0.03
    ax2.semilogy(t[good], y[good], ".", ms=2.5, color="0.6")
    ax2.semilogy(t[win], u[win], ".", ms=3, color="tab:blue")
    ax2.semilogy(tt, ufit, "r-", lw=1.3)
    ax2.set_xlabel("t (µs)"); ax2.set_ylabel("u=(V-V1)/S")
plt.tight_layout()
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/fit_diag.png", dpi=92)
print("saved")
