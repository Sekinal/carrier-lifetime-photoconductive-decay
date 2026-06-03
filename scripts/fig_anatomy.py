"""Annotated anatomy of one decay: explains why the curve is NOT a clean exponential
(finite chopper turn-off = shoulder) and where tau is measured."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fit_decay import prep, extract, U_HI, U_LO

import polars as pl
i = 24
Tc = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/temperatures.csv").filter(
    pl.col("idx") == i)["T_C"][0]
t, v = prep(i)
m = extract(i)
m["T_C"] = Tc
v1, S, tau = m["v1"], m["S"], m["tau"]
u = (v - v1) / S
t_hi, t_lo = m["t_hi"], m["t_lo"]
t95 = t_hi - m["shoulder_us"]

fig, ax = plt.subplots(figsize=(9, 5.2))
ax.plot(t, v, "-", color="0.45", lw=1.4, label="measured CH1 trace")
# fit line (body)
tt = np.linspace(t_hi, t.max(), 200)
ax.plot(tt, v1 + U_HI * S * np.exp(-(tt - t_hi) / tau), "r-", lw=2,
        label=f"exponential fit  τ = {tau:.0f} µs")
# what an IDEAL instantaneous-turn-off exponential would look like (from t95)
tti = np.linspace(t95, t.max(), 200)
ax.plot(tti, v1 + S * np.exp(-(tti - t95) / tau), "r--", lw=1.2, alpha=0.7,
        label="ideal: instant light-off (no shoulder)")
# shade shoulder
ax.axvspan(t95, t_hi, color="orange", alpha=0.18)
ax.annotate("chopper turn-off\n(~160 µs shoulder)",
            xy=((t95 + t_hi) / 2, v1 + 0.85 * S), ha="center", fontsize=9,
            color="darkorange")
ax.axhline(v1, color="0.7", ls=":", lw=1)
ax.text(t.max(), v1 + 0.02 * S, "  baseline V₁ (light off)", va="bottom", fontsize=8,
        color="0.4")
ax.text(t[3], v1 + 0.95 * S, "plateau: light ON (V₁+ΔV)", fontsize=9, color="0.3")
ax.annotate("exponential recombination\n(carrier lifetime τ)",
            xy=(t_hi + 350, v1 + 0.3 * S), xytext=(t_hi + 550, v1 + 0.55 * S),
            arrowprops=dict(arrowstyle="->", color="red"), fontsize=9, color="red")
ax.set_xlabel("time (µs)"); ax.set_ylabel("CH1 voltage ∝ photoconductivity (V)")
ax.set_title(f"Anatomy of one photoconductive-decay trace (idx {i:02d}, "
             f"T={m['T_C']:.1f} °C)")
ax.legend(fontsize=8, loc="center right"); ax.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/decay_anatomy.png", dpi=115)
print("saved figures/decay_anatomy.png")
