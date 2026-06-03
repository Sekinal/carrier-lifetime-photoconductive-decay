"""Overlay all normalized decays aligned at the shoulder onset (t_hi), colored by T,
to show the lifetime trend is continuous (not a discrete artefact)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
import polars as pl
import style
style.use()
from fit_decay import prep, extract

T = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/temperatures.csv")
tmin, tmax = -50.0, -26.0
cmap = matplotlib.colormaps["RdYlBu_r"]

fig, axes = plt.subplots(1, 2, figsize=(13, 5.4))
fig.subplots_adjust(top=0.80, wspace=0.22, left=0.06, right=0.90, bottom=0.13)

for i in range(49):
    m = extract(i)
    if m is None:
        continue
    t, v = prep(i)
    u = (v - m["v1"]) / m["S"]
    td = t - m["t_hi"]
    Tc = T.filter(pl.col("idx") == i)["T_C"][0]
    c = cmap((Tc - tmin) / (tmax - tmin))
    sel = (td >= -120) & (td <= 1250) & (u <= 1.15)
    axes[0].plot(td[sel], u[sel], "-", color=c, lw=1.1, alpha=0.85,
                 solid_capstyle="round")
    axes[1].semilogy(td[sel], np.clip(u[sel], 1.2e-2, None), "-", color=c, lw=1.1,
                     alpha=0.85, solid_capstyle="round")

for a in axes:
    a.set_xlabel("time after shoulder onset  (µs)")
    a.axhline(0.7, color=style.FAINT, ls=(0, (4, 3)), lw=0.9)
    a.axhline(0.1, color=style.FAINT, ls=(0, (4, 3)), lw=0.9)
    a.set_xlim(-120, 1250)
axes[0].set_ylabel("normalized signal   u = (V − V₁) / ΔV"); axes[0].set_ylim(-0.05, 1.12)
axes[0].set_title("Linear")
axes[1].set_ylabel("normalized signal  u  (log)"); axes[1].set_ylim(2e-2, 1.2)
axes[1].set_title("Semilog — exponential body is a straight line")
axes[0].text(0.97, 0.93, "fit window", transform=axes[0].transAxes, ha="right",
             color=style.FAINT, fontsize=9)

sm = cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(tmin, tmax))
cb = fig.colorbar(sm, ax=axes, fraction=0.025, pad=0.02)
cb.set_label("temperature  (°C)", color=style.MUTED)
cb.outline.set_visible(False)

style.titles(fig, "All 49 decays, aligned and normalized",
             "Cold (blue) decays faster than warm (red): the lifetime trend is continuous, not a jump")
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/overlay_decays.png")
print("saved figures/overlay_decays.png")
