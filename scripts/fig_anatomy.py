"""Annotated anatomy of one decay: why the curve is NOT a clean exponential
(finite chopper turn-off = shoulder) and where tau is measured."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import polars as pl
import style
style.use()
from fit_decay import prep, extract, U_HI

i = 24
Tc = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/temperatures.csv").filter(
    pl.col("idx") == i)["T_C"][0]
t, v = prep(i)
m = extract(i)
v1, S, tau = m["v1"], m["S"], m["tau"]
t_hi = m["t_hi"]
t95 = t_hi - m["shoulder_us"]

fig, ax = plt.subplots(figsize=(10, 5.8))
fig.subplots_adjust(top=0.80, bottom=0.12, left=0.085, right=0.965)

# shade the chopper-shoulder region
ax.axvspan(t95, t_hi, color=style.ORANGE, alpha=0.12, zorder=0)
# baseline
ax.axhline(v1, color=style.FAINT, ls=(0, (4, 3)), lw=1, zorder=1)

# measured trace
ax.plot(t, v, "-", color=style.MUTED, lw=1.6, label="measured CH1 trace", zorder=2)
# ideal instantaneous turn-off
tti = np.linspace(t95, t.max(), 200)
ax.plot(tti, v1 + S * np.exp(-(tti - t95) / tau), ls=(0, (5, 3)), color=style.WARM,
        lw=1.6, alpha=0.65, zorder=3, label="ideal: instant light-off (no shoulder)")
# fitted exponential body
tt = np.linspace(t_hi, t.max(), 200)
ax.plot(tt, v1 + U_HI * S * np.exp(-(tt - t_hi) / tau), color=style.WARM, lw=2.8,
        zorder=4, label=f"exponential fit · τ = {tau:.0f} µs")

# annotations
ax.annotate("light ON — plateau (V₁ + ΔV)", xy=(t[5], v1 + 0.96 * S),
            color=style.INK, fontsize=10.5, va="center")
ax.annotate(f"chopper turn-off\n≈ {m['shoulder_us']:.0f} µs shoulder",
            xy=((t95 + t_hi) / 2, v1 + 0.55 * S),
            xytext=(t95 - 250, v1 + 0.30 * S), ha="center", fontsize=10,
            color=style.ORANGE, fontweight="medium",
            arrowprops=dict(arrowstyle="->", color=style.ORANGE, lw=1.2))
ax.annotate("exponential recombination\n→ carrier lifetime τ",
            xy=(t_hi + 320, v1 + 0.33 * S), xytext=(t_hi + 470, v1 + 0.62 * S),
            arrowprops=dict(arrowstyle="->", color=style.WARM, lw=1.3),
            fontsize=10.5, color=style.WARM)
ax.text(t.max(), v1 + 0.025 * S, "baseline V₁ (light off)  ", va="bottom", ha="right",
        fontsize=9.5, color=style.FAINT)

ax.set_xlabel("time  (µs)")
ax.set_ylabel("CH1 voltage  ∝  photoconductivity  (V)")
ax.set_xlim(t.min() - 30, t.max() + 30)
ax.set_ylim(v1 - 0.15 * S, v1 + 1.12 * S)
ax.legend(loc="center right", fontsize=10)

style.titles(fig, "Why the decay isn’t a clean exponential",
             f"One trace (idx {i:02d}, T = {Tc:.1f} °C): a finite mechanical-chopper turn-off rounds the top into a shoulder")
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/decay_anatomy.png")
print("saved figures/decay_anatomy.png")
