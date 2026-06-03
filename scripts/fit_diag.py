"""Verification grid: the exponential body fit overlaid on data (linear + semilog)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
import style
style.use()
from fit_decay import prep, extract, U_HI

idxs = [int(a) for a in sys.argv[1:]] or [0, 8, 16, 24, 36, 48]
n = len(idxs)
fig, axes = plt.subplots(2, n, figsize=(2.5 * n, 6.0), sharex=True)
fig.subplots_adjust(top=0.80, bottom=0.10, left=0.06, right=0.985, hspace=0.18, wspace=0.30)

for j, i in enumerate(idxs):
    t, v = prep(i)
    m = extract(i)
    ax, ax2 = axes[0, j], axes[1, j]
    if m is None:
        ax.set_title(f"#{i:02d}  FAIL"); continue
    v1, S, tau = m["v1"], m["S"], m["tau"]
    u = (v - v1) / S
    win = (t >= m["t_hi"]) & (t <= m["t_lo"]) & (u > 0.04)
    tt = np.linspace(m["t_hi"], m["t_lo"], 100)
    ufit = U_HI * np.exp(-(tt - m["t_hi"]) / tau)

    ax.plot(t, u, "-", color=style.GRID, lw=3, zorder=0)
    ax.plot(t, u, ".", ms=2.5, color=style.FAINT, zorder=1)
    ax.plot(t[win], u[win], ".", ms=3.5, color=style.COLD, zorder=2)
    ax.plot(tt, ufit, "-", color=style.WARM, lw=2, zorder=3)
    for lv in (U_HI, 0.10):
        ax.axhline(lv, color=style.GRID, lw=1)
    ax.set_title(f"#{i:02d}   τ={tau:.0f}µs\nR²={m['tau_r2']:.3f}", fontsize=10.5)
    ax.set_ylim(-0.05, 1.1)

    ax2.semilogy(t[u > 0.03], u[u > 0.03], ".", ms=2.5, color=style.FAINT)
    ax2.semilogy(t[win], u[win], ".", ms=3.5, color=style.COLD)
    ax2.semilogy(tt, ufit, "-", color=style.WARM, lw=1.8)
    ax2.set_ylim(3e-2, 1.2)
    ax2.set_xlabel("t (µs)")

axes[0, 0].set_ylabel("u = (V−V₁)/ΔV")
axes[1, 0].set_ylabel("u  (log)")
style.titles(fig, "Fit verification across the temperature range",
             "Blue = fit window · red = single-exponential fit of the recombination body", y=0.985)
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/fit_diag.png")
print("saved")
