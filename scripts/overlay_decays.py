"""Overlay all normalized decays aligned at the shoulder onset (t_hi), colored by T,
to see whether the tau step at -42C is a continuous trend or a discrete jump."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
from fit_decay import prep, extract

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
import polars as pl
T = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/temperatures.csv")
tmin, tmax = -50, -26
for i in range(49):
    m = extract(i)
    if m is None:
        continue
    t, v = prep(i)
    u = (v - m["v1"]) / m["S"]
    td = t - m["t_hi"]
    Tc = T.filter(pl.col("idx") == i)["T_C"][0]
    c = cm.coolwarm((Tc - tmin) / (tmax - tmin))
    sel = (td >= -100) & (td <= 1400)
    axes[0].plot(td[sel], u[sel], "-", color=c, lw=0.8, alpha=0.8)
    axes[1].semilogy(td[sel], np.clip(u[sel], 1e-2, None), "-", color=c, lw=0.8, alpha=0.8)

for a in axes:
    a.set_xlabel("t − t_shoulder (µs)"); a.grid(alpha=0.3)
    a.axhline(0.7, color="g", ls=":", lw=0.6); a.axhline(0.1, color="g", ls=":", lw=0.6)
axes[0].set_ylabel("u = (V−V1)/S"); axes[0].set_ylim(-0.05, 1.1)
axes[1].set_ylabel("u (log)"); axes[1].set_ylim(2e-2, 1.2)
axes[0].set_title("All decays aligned at shoulder onset (blue=cold −50°C, red=warm −26°C)")
axes[1].set_title("Semilog")
sm = cm.ScalarMappable(cmap="coolwarm",
                       norm=plt.Normalize(tmin, tmax))
fig.colorbar(sm, ax=axes, label="T (°C)", fraction=0.03)
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/overlay_decays.png", dpi=110,
            bbox_inches="tight")
print("saved figures/overlay_decays.png")
